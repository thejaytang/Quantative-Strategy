"""Monthly, long-only approximation of the jump-adjusted equilibrium policy."""

import json
import math
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import requests
import yaml
import yfinance as yf
from pandas.tseries.holiday import USFederalHolidayCalendar
from scipy.optimize import brentq
from scipy.special import roots_legendre


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"
SESSIONS_PER_YEAR = 252
MONEY_MARKET_YEAR = 360


@dataclass(frozen=True)
class Parameters:
    lookback: int
    jump_sigma: float
    risk_aversion: float
    exploration_weight: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback) is not int or self.lookback < 2:
            raise ValueError("lookback must be an integer of at least two sessions")
        for value in (self.jump_sigma, self.risk_aversion, self.exploration_weight):
            if not math.isfinite(value) or value <= 0:
                raise ValueError("jump_sigma, risk_aversion and exploration_weight must be positive")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.fee_rate < 1):
            raise ValueError("Cost and slippage must be nonnegative and sum to less than 10000 bps")

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def cached_frame(path, fetch):
    if not path.exists():
        frame = fetch()
        fetched_at = datetime.now(timezone.utc)
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(fetched_at.isoformat() + "\n")
                frame.to_csv(output)
                output.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)

    with path.open() as source:
        fetched_at = datetime.fromisoformat(source.readline().strip())
        return pd.read_csv(source, index_col=0, parse_dates=True), fetched_at


def load_inputs(config, price_start, end):
    universe = config["universe"]
    reference = config["sharpe_reference"]
    rate_series = config["cash_rate_series"]
    if (
        not 1 <= len(universe) <= 3
        or len(set(universe)) != len(universe)
        or any(re.fullmatch(r"[A-Z]{1,5}", ticker) is None for ticker in universe)
        or config["benchmark"] not in universe
        or reference != "^IRX"
        or rate_series != "DFF"
    ):
        raise ValueError("Use one to three distinct US ETF symbols, an in-universe benchmark, ^IRX and DFF")

    CACHE.mkdir(exist_ok=True)
    yf.set_tz_cache_location(str(CACHE / "yahoo"))
    rate_start = price_start - pd.Timedelta(days=30)
    yahoo_path = CACHE / f"yahoo_{'-'.join(sorted(universe))}_IRX_{price_start.date()}_{end.date()}.csv"
    fred_path = CACHE / f"fred_{rate_series}_{rate_start.date()}_{end.date()}.csv"

    def download_prices():
        history = yf.download(
            [*universe, reference],
            start=str(price_start.date()),
            end=str((end + pd.Timedelta(days=1)).date()),
            auto_adjust=False,
            threads=False,
            progress=False,
            timeout=15,
        )
        if history.empty:
            raise RuntimeError("Yahoo Finance returned no history")
        quotes = history["Adj Close"][universe].copy()
        quotes[reference] = history["Close"][reference]
        validate_quotes(quotes, universe, reference, price_start, end)
        return quotes

    def download_rates():
        response = requests.get(
            FRED_CSV,
            params={"id": rate_series, "cosd": rate_start.date(), "coed": end.date()},
            timeout=(8, 30),
        )
        response.raise_for_status()
        rates = pd.read_csv(StringIO(response.text), index_col=0, parse_dates=True, na_values=".")
        if rate_series not in rates or rates[rate_series].count() == 0:
            raise RuntimeError(f"FRED returned no {rate_series} observations")
        return rates[[rate_series]]

    quotes, yahoo_at = cached_frame(yahoo_path, download_prices)
    rates, fred_at = cached_frame(fred_path, download_rates)
    prices = validate_quotes(quotes, universe, reference, price_start, end)
    return prices, quotes[reference].dropna() / 100, rates[rate_series] / 100, max(yahoo_at, fred_at)


def validate_quotes(quotes, universe, reference, start, end):
    prices = quotes[universe].dropna(how="all")
    if (
        prices.empty
        or not quotes.index.is_unique
        or not quotes.index.is_monotonic_increasing
        or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] < end - pd.Timedelta(days=7)
        or not np.isfinite(prices.to_numpy()).all()
        or (prices <= 0).any().any()
        or not np.isfinite(quotes[reference].dropna()).all()
        or quotes[reference].count() == 0
    ):
        raise RuntimeError("Yahoo data are incomplete for the configured period or have invalid quotes")
    return prices


def align_rates(sessions, fred, irx, publication_lag):
    federal_days = pd.date_range(
        fred.index[0], sessions[-1], freq=pd.offsets.CustomBusinessDay(calendar=USFederalHolidayCalendar())
    )
    published = fred.reindex(federal_days).shift(publication_lag).dropna()
    tolerance = pd.Timedelta(days=10)
    rate_at_close = published.reindex(sessions, method="ffill", tolerance=tolerance)
    irx_at_close = irx.reindex(sessions, method="ffill", tolerance=tolerance)
    elapsed_days = sessions.to_series().diff().dt.days
    cash_returns = rate_at_close.shift() * elapsed_days / MONEY_MARKET_YEAR
    # ^IRX is a bank discount yield. Approximate a 91-day bill's carry.
    bill_yield = irx_at_close / (1 - irx_at_close * 91 / MONEY_MARKET_YEAR)
    reference_returns = bill_yield.shift() * elapsed_days / MONEY_MARKET_YEAR
    return rate_at_close * (365.25 / MONEY_MARKET_YEAR), cash_returns, reference_returns


def simplex_quadrature(dimensions):
    """Map fixed Gauss-Legendre points to risky weights with residual cash."""
    nodes, mass = roots_legendre(24)
    nodes = (1 + nodes) / 2
    mass = mass / 2
    grid = np.indices((len(nodes),) * dimensions).reshape(dimensions, -1).T
    points = np.empty_like(grid, dtype=float)
    remaining = np.ones(len(grid))
    log_mass = np.log(mass[grid]).sum(axis=1)
    for column in range(dimensions):
        points[:, column] = remaining * nodes[grid[:, column]]
        log_mass += np.log(remaining)
        remaining -= points[:, column]
    return points, log_mass


def target_weights(window, cash_rate, params, quadrature):
    mean = window.mean(axis=0)
    centered = window - mean
    cutoff = -params.jump_sigma * centered.std(axis=0, ddof=1)
    jumps = np.where(centered < cutoff, centered, 0.0)
    diffusion = centered - jumps
    # The jump term is the empirical uncentered second moment, including co-jumps.
    jump_moment = jumps.T @ jumps / len(window)
    risk = SESSIONS_PER_YEAR * (np.atleast_2d(np.cov(diffusion, rowvar=False)) + jump_moment)
    excess = SESSIONS_PER_YEAR * mean - cash_rate
    points, log_mass = quadrature
    gain = np.einsum("ij,j->i", points, excess)
    penalty = 0.5 * params.risk_aversion * np.einsum("ij,jk,ik->i", points, risk, points)
    scores = log_mass + (gain - penalty) / params.exploration_weight
    mass = np.exp(scores - scores.max())
    return np.einsum("i,ij->j", mass / mass.sum(), points)


def monthly_targets(asset_returns, cash_rates, start, lag, params, quadrature):
    sessions = asset_returns.index
    months = sessions.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    values = asset_returns.to_numpy()
    targets = {}
    for signal_idx in month_ends:
        fill_idx = signal_idx + lag
        if fill_idx >= len(sessions) or sessions[fill_idx] < start:
            continue
        first = signal_idx + 1 - params.lookback
        if first < 1 or not math.isfinite(cash_rates.iloc[signal_idx]):
            raise ValueError("Insufficient price or rate warm-up for the first monthly signal")
        targets[sessions[fill_idx]] = target_weights(
            values[first : signal_idx + 1], cash_rates.iloc[signal_idx], params, quadrature
        )
    return targets


def simulate(asset_returns, cash_returns, targets, fee_rate):
    """Earn the old weights' return until the fill close, then move to target."""
    gross_assets = 1 + np.column_stack((asset_returns.to_numpy(), cash_returns.to_numpy()))
    weights = np.zeros(gross_assets.shape[1])
    weights[-1] = 1.0
    returns = []
    turnovers = []
    trade_counts = []
    for date, gross in zip(asset_returns.index, gross_assets):
        grown = weights * gross
        growth = grown.sum()
        weights = grown / growth
        retained, turnover, trades = 1.0, 0.0, 0
        if date in targets:
            target = targets[date]
            before = weights[:-1]
            if fee_rate:
                # After fees, the risky legs have value retained * target.
                def fee_equation(fraction):
                    return fraction + fee_rate * np.abs(fraction * target - before).sum() - 1

                retained = brentq(fee_equation, 0.0, 1.0)
            changes = np.abs(retained * target - before)
            turnover = changes.sum()
            trades = int(np.count_nonzero(changes > 1e-10))
            weights = np.append(target, 1 - target.sum())
        returns.append(growth * retained - 1)
        turnovers.append(turnover)
        trade_counts.append(trades)
    return pd.DataFrame(
        {"returns": returns, "turnover": turnovers, "n_trades": trade_counts}, index=asset_returns.index
    )


def annualized_sharpe(returns):
    volatility = returns.std(ddof=1)
    return float(returns.mean() * math.sqrt(SESSIONS_PER_YEAR) / volatility) if volatility > 0 else None


def metrics(daily_results, reference_returns):
    returns = daily_results["returns"]
    trajectory = (1 + returns).cumprod()
    annualizer = SESSIONS_PER_YEAR / len(trajectory)
    return {
        "cagr": float(trajectory.iloc[-1] ** annualizer - 1),
        "ann_vol": float(returns.std(ddof=1) * math.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(returns - reference_returns.loc[returns.index]),
        "max_drawdown": float((trajectory / trajectory.cummax().clip(lower=1) - 1).min()),
        "total_return": float(trajectory.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def robustness_cases(default, settings):
    cases = {default: "default"}
    for lookback in settings["lookbacks"]:
        cases.setdefault(replace(default, lookback=lookback), f"lookback={lookback}")
    for threshold in settings["jump_sigmas"]:
        cases.setdefault(replace(default, jump_sigma=threshold), f"jump_sigma={threshold:g}")
    multiplier = settings["cost_multiplier"]
    stress = replace(default, cost_bps=default.cost_bps * multiplier, slippage_bps=default.slippage_bps * multiplier)
    cases.setdefault(stress, f"cost_bps={stress.cost_bps:g},slippage_bps={stress.slippage_bps:g}")
    return cases


def main():
    with (ROOT / "config.yaml").open() as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    price_start, start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("price_start", "start", "is_end", "end")
    )
    lag = config["execution"]["lag_sessions"]
    publication_lag = config["execution"]["fred_release_lag_business_days"]
    if not price_start < start <= is_end < end:
        raise ValueError("Expected price_start < start <= is_end < end")
    if type(lag) is not int or lag < 1 or type(publication_lag) is not int or publication_lag < 3:
        raise ValueError("Use at least one session of execution lag and three federal business days of DFF lag")

    default = Parameters(**config["parameters"])
    cases = robustness_cases(default, config["robustness"])
    prices, irx, fred, fetched_at = load_inputs(config, price_start, end)
    rates, cash_returns, reference = align_rates(prices.index, fred, irx, publication_lag)
    asset_returns = prices.pct_change(fill_method=None)
    evaluation = asset_returns.loc[start:end]
    periods = {
        "is": evaluation.loc[:is_end].index,
        "oos": evaluation.index[evaluation.index > is_end],
        "full": evaluation.index,
    }
    if min(map(len, periods.values())) < 2:
        raise ValueError("IS and OOS must each contain at least two sessions")
    cash_eval = cash_returns.loc[evaluation.index]
    reference = reference.loc[evaluation.index]
    if not np.isfinite(pd.concat([evaluation, cash_eval, reference], axis=1)).all().all():
        raise RuntimeError("Missing ETF returns or fresh rate data in the evaluation period")

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance Adj Close total-return for ETFs, unadjusted Close for ^IRX")
    quadrature = simplex_quadrature(prices.shape[1])

    print("ROBUSTNESS (IS only)")
    for params, label in cases.items():
        targets = monthly_targets(asset_returns.loc[:is_end], rates.loc[:is_end], start, lag, params, quadrature)
        daily = simulate(evaluation.loc[:is_end], cash_eval.loc[:is_end], targets, params.fee_rate)
        print(f"  {label} {json.dumps(metrics(daily, reference), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")

    targets = monthly_targets(asset_returns, rates, start, lag, default, quadrature)
    strategy_daily = simulate(evaluation, cash_eval, targets, default.fee_rate)
    benchmark_symbol = config["benchmark"]
    benchmark_target = np.array([float(ticker == benchmark_symbol) for ticker in prices.columns])
    benchmark_daily = simulate(
        evaluation, cash_eval, {evaluation.index[0]: benchmark_target}, default.fee_rate
    )

    performance = {period: metrics(strategy_daily.loc[sessions], reference) for period, sessions in periods.items()}
    benchmark = {period: metrics(benchmark_daily.loc[sessions], reference) for period, sessions in periods.items()}
    for period, sessions in periods.items():
        print(f"{period.upper()} {sessions[0].date()} to {sessions[-1].date()}")
        print("  Strategy " + json.dumps(performance[period], allow_nan=False))
        print(f"  Benchmark {benchmark_symbol} " + json.dumps(benchmark[period], allow_nan=False))
    result = {
        "strategy": config["strategy"],
        "data_range": f"{evaluation.index[0].date()} to {evaluation.index[-1].date()}",
        **performance,
        "benchmark": {"name": benchmark_symbol, **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def stop_on_deadline(signum, frame):
    raise SystemExit("Research run exceeded its 14-minute deadline")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    main()

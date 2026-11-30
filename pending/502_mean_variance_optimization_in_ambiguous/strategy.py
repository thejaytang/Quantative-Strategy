import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
FRED_SERIES = "DGS3MO"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Model:
    prior_days: int
    learning_days: int
    prior_strength_days: float
    horizon_days: int
    covariance_shrinkage: float
    risk_aversion: float
    ambiguity_aversion: float

    def __post_init__(self):
        if self.prior_days < 2 or min(self.learning_days, self.horizon_days) < 1:
            raise ValueError("Invalid model windows")
        if self.prior_strength_days <= 0 or not 0 < self.covariance_shrinkage <= 1:
            raise ValueError("Invalid prior strength or covariance shrinkage")
        if not 0 < self.risk_aversion <= self.ambiguity_aversion:
            raise ValueError("Require 0 < risk_aversion <= ambiguity_aversion")


def cached_frame(source, key, fetch, validate):
    digest = hashlib.sha256(repr(key).encode()).hexdigest()[:16]
    path = CACHE / f"{source}_{digest}.csv"
    if path.exists():
        try:
            with path.open(encoding="utf-8") as stream:
                fetched_at = datetime.fromisoformat(stream.readline().strip())
                if fetched_at.tzinfo is None:
                    raise ValueError("Missing cache timestamp timezone")
                return validate(pd.read_csv(stream, index_col=0)), fetched_at
        except (OSError, ValueError, KeyError) as error:
            print(f"Ignoring unreadable {source} cache: {error}", flush=True)

    for attempt in (1, 2):
        try:
            frame = validate(fetch())
            break
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            if attempt == 2:
                raise RuntimeError(f"Could not load {source}: {error}") from error
            print(f"Retrying {source}: {error}", flush=True)

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(f"{fetched_at.isoformat()}\n")
            frame.to_csv(stream, index_label="date")
            stream.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return frame, fetched_at


def date_indexed(frame, start, end):
    frame.index = pd.DatetimeIndex(pd.to_datetime(frame.index)).normalize()
    if frame.index.has_duplicates:
        raise ValueError("Duplicate dates in source data")
    frame = frame.sort_index().loc[start:end]
    if frame.empty or frame.index[0] > start + pd.Timedelta(days=7):
        raise ValueError(f"Data missing near {start.date()}")
    if frame.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError(f"Data missing near {end.date()}")
    return frame


def load_market_data(symbols, start, end):
    CACHE.mkdir(exist_ok=True)

    def fetch_prices():
        prices = yf.download(
            list(symbols), start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
            interval="1d", auto_adjust=True, multi_level_index=True, ignore_tz=True,
            timeout=12, threads=False, progress=False,
        )
        return prices["Close"]

    def validate_prices(frame):
        frame = date_indexed(frame.loc[:, list(symbols)], start, end)
        if not np.isfinite(frame.to_numpy()).all() or (frame <= 0).any().any():
            raise ValueError("Missing or invalid adjusted ETF closes in the common sample")
        return frame

    def fetch_rates():
        query = urlencode({"id": FRED_SERIES, "cosd": start.date(), "coed": end.date()})
        with urlopen(f"{FRED_URL}?{query}", timeout=15) as response:
            return pd.read_csv(response, index_col=0, na_values=["."])

    def validate_rates(frame):
        frame = frame[[FRED_SERIES]].dropna().astype(float)
        if not np.isfinite(frame.to_numpy()).all():
            raise ValueError("Invalid FRED rates")
        return date_indexed(frame, start, end)

    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as scratch:
        yf.set_tz_cache_location(scratch)
        prices, prices_at = cached_frame("yfinance", (symbols, start, end), fetch_prices, validate_prices)
    rates, rates_at = cached_frame("fred", (FRED_SERIES, start, end), fetch_rates, validate_rates)
    print(f"DATA_FETCHED_AT: {max(prices_at, rates_at).isoformat()}", flush=True)
    print(f"SOURCE_FETCH_TIMES: yfinance={prices_at.isoformat()} FRED={rates_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close total returns")
    return prices, rates[FRED_SERIES]


def daily_cash_returns(dates, rates, fred_lag_sessions):
    # Use the rate known at the previous close for the entire return interval.
    previous_rate = rates.reindex(dates, method="ffill").shift(fred_lag_sessions + 1)
    elapsed_days = dates.to_series().diff().dt.days
    return (previous_rate / 100) * (elapsed_days / 365)


def target_weights(prior, recent, model):
    sample_cov = np.atleast_2d(np.cov(prior, rowvar=False, ddof=1))
    variances = np.diag(sample_cov)
    if (variances <= 0).any():
        raise ValueError("A prior window has a nonpositive sample variance")
    diagonal = np.diag(variances)
    shrinkage = model.covariance_shrinkage
    market_cov = (1 - shrinkage) * sample_cov + shrinkage * diagonal

    identity = np.eye(prior.shape[1])
    prior_precision = np.diag(model.prior_strength_days / variances)
    recent_precision = len(recent) * np.linalg.solve(market_cov, identity)
    precision = prior_precision + recent_precision
    posterior_cov = np.linalg.solve(precision, identity)
    posterior_mean = np.linalg.solve(
        precision, prior_precision @ prior.mean(axis=0) + recent_precision @ recent.mean(axis=0),
    )

    # Over H sessions, conditional market variance scales with H and drift variance with H squared.
    # Divide the objective by H and rescale to annual units for the solver.
    penalty = SESSIONS_PER_YEAR * (
        model.risk_aversion * market_cov + model.ambiguity_aversion * model.horizon_days * posterior_cov
    )
    expected = SESSIONS_PER_YEAR * posterior_mean
    ones = np.ones(len(expected))
    solution = minimize(
        lambda weights: 0.5 * (weights @ penalty @ weights) - expected @ weights,
        np.zeros(len(expected)), jac=lambda weights: penalty @ weights - expected,
        method="SLSQP", bounds=[(0.0, 1.0)] * len(expected),
        constraints=[{"type": "ineq", "fun": lambda weights: 1 - weights.sum(), "jac": lambda _: -ones}],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or solution.x.sum() > 1 + TRADE_TOLERANCE:
        raise RuntimeError(f"Allocation failed: {solution.message}")
    weights = np.clip(solution.x, 0.0, 1.0)
    return weights / max(1.0, weights.sum())


def schedule_targets(excess_returns, start, lag, model):
    dates = excess_returns.index
    first = dates.searchsorted(start)
    month_ends = pd.Series(np.arange(len(dates)), index=dates).groupby(dates.to_period("M")).last()
    values = excess_returns.to_numpy()
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if not first <= fill_row < len(dates):
            continue
        recent_end = signal_row + 1
        prior_end = recent_end - model.learning_days
        prior_start = prior_end - model.prior_days
        if prior_start < 0 or not np.isfinite(values[prior_start:recent_end]).all():
            raise ValueError(f"Insufficient valid history at {dates[signal_row].date()}")
        targets[dates[fill_row]] = target_weights(values[prior_start:prior_end], values[prior_end:recent_end], model)
    return targets


def simulate(risky_returns, cash_returns, targets, friction):
    weights = np.zeros(risky_returns.shape[1])
    results = []
    for date, asset_returns, cash_return in zip(risky_returns.index, risky_returns.to_numpy(), cash_returns):
        risky_values = weights * (1 + asset_returns)
        cash_value = max(0.0, 1 - weights.sum()) * (1 + cash_return)
        gross_factor = risky_values.sum() + cash_value
        weights = risky_values / gross_factor

        turnover = 0.0
        trades = 0
        if date in targets:
            target = targets[date]
            # Target weights refer to the value after fees. Solve for the fee-inclusive fill sizes.
            def cost_residual(remaining):
                return remaining + friction * np.abs(remaining * target - weights).sum() - 1

            remaining = brentq(cost_residual, 0.0, 1.0, xtol=1e-12)
            changes = np.abs(remaining * target - weights)
            turnover = changes.sum()
            trades = np.count_nonzero(changes > TRADE_TOLERANCE)
            gross_factor *= remaining
            weights = target
        results.append((gross_factor - 1, turnover, trades))

    return pd.DataFrame(results, index=risky_returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference_returns, calendar):
    returns = daily_results["return"]
    excess = returns - reference_returns.loc[returns.index]
    curve = (1 + returns.to_numpy()).cumprod()
    peak = np.maximum.accumulate(np.r_[1.0, curve])[1:]
    prior_close = calendar[calendar.get_loc(returns.index[0]) - 1]
    elapsed_years = (returns.index[-1] - prior_close).days / 365.25
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(curve[-1] ** (1 / elapsed_years) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((curve / peak - 1).min()),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, reference_returns, calendar, is_end):
    periods = {
        "is": daily_results.loc[:is_end],
        "oos": daily_results.loc[daily_results.index > is_end],
        "full": daily_results,
    }
    return {name: metrics(period, reference_returns, calendar) for name, period in periods.items()}


def run_strategy(risky_returns, cash_returns, start, end, lag, model, friction):
    risky_returns = risky_returns.loc[:end]
    cash_returns = cash_returns.loc[:end]
    excess_returns = risky_returns.sub(cash_returns, axis=0)
    targets = schedule_targets(excess_returns, start, lag, model)
    return simulate(risky_returns.loc[start:], cash_returns.loc[start:], targets, friction)


def rate_from_bps(cost_bps, slippage_bps):
    rate = (cost_bps + slippage_bps) / 10_000
    if min(cost_bps, slippage_bps) < 0 or not 0 <= rate < 1:
        raise ValueError("Invalid cost or slippage")
    return rate


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    warmup, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start <= is_end < end:
        raise ValueError("Invalid warmup, backtest or split dates")

    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    fred_lag = execution["fred_lag_sessions"]
    if lag < 1 or fred_lag < 2:
        raise ValueError("Use at least one session of signal lag and two sessions of FRED availability lag")
    friction = rate_from_bps(execution["cost_bps"], execution["slippage_bps"])
    model = Model(**config["model"])
    universe = config["universe"]
    benchmark = config["benchmark"]
    reference = config["excess_reference"]
    symbols = tuple(dict.fromkeys([*universe, benchmark, reference]))
    prices, rates = load_market_data(symbols, warmup, end)
    returns = prices.pct_change(fill_method=None)
    cash_returns = daily_cash_returns(prices.index, rates, fred_lag)
    risky_returns = returns[universe]
    reference_returns = returns[reference]
    sample_dates = prices.loc[start:end].index
    if (sample_dates <= is_end).sum() < 2 or (sample_dates > is_end).sum() < 2:
        raise ValueError("Both evaluation periods need at least two sessions")
    if not np.isfinite(cash_returns.loc[sample_dates]).all():
        raise ValueError("Missing lagged cash rates in the evaluation sample")

    robustness = config["robustness"]
    higher_cost = robustness["higher_cost_bps"]
    higher_slippage = robustness["higher_slippage_bps"]
    probes = [
        (f"{key}={value}", replace(model, **{key: value}), friction)
        for key in ("learning_days", "risk_aversion", "ambiguity_aversion")
        for value in robustness[key]
    ]
    probes.append((f"cost_bps={higher_cost}, slippage_bps={higher_slippage}", model,
                   rate_from_bps(higher_cost, higher_slippage)))
    print("ROBUSTNESS (IS ONLY)")
    for label, probe, probe_friction in probes:
        daily_results = run_strategy(risky_returns, cash_returns, start, is_end, lag, probe, probe_friction)
        print(f"  {label}: {json.dumps(metrics(daily_results, reference_returns, prices.index), allow_nan=False)}")

    daily_results = run_strategy(risky_returns, cash_returns, start, end, lag, model, friction)
    benchmark_results = simulate(
        returns[[benchmark]].loc[sample_dates], cash_returns.loc[sample_dates],
        {sample_dates[0]: np.ones(1)}, friction,
    )
    strategy_periods = period_metrics(daily_results, reference_returns, prices.index, is_end)
    benchmark_periods = period_metrics(benchmark_results, reference_returns, prices.index, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()} ({benchmark}): {json.dumps(benchmark_periods[period], allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {1 + len(probes)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(sample_dates[0].date()), "end": str(sample_dates[-1].date())},
        **strategy_periods,
        "benchmark": {"name": f"{benchmark} buy and hold", **benchmark_periods},
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}", flush=True)


def stop_on_timeout(_signum, _frame):
    raise SystemExit("Backtest exceeded its 14-minute time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.alarm(14 * 60)
    main()

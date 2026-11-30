"""Finite-horizon SPY/cash boundary policy for candidate C310.

Li and Qian (2024): https://arxiv.org/abs/2412.13669v1
Related implementations studied, with no code copied:
ballast-bist (Apache-2.0): https://github.com/caganco/ballast-bist/blob/main/scripts/rebalance_band_test.py
portfolio-forecast (MIT): https://pypi.org/project/portfolio-forecast/0.2.0/
https://github.com/YohoCodes/portfolio-forecast/blob/v0.2.0/src/portfolio_forecast/performance/simulate.py
Numerical dynamic programming and quadrature reference: https://arxiv.org/abs/2003.01809
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import StringIO
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from numpy.polynomial.hermite import hermgauss
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
MAX_MONTH_SESSIONS = 31
OPEN_TO_CLOSE_DAYS = 6.5 / 24


@dataclass(frozen=True)
class Policy:
    lookback_sessions: int
    horizon_sessions: int
    weight_grid_points: int
    quadrature_nodes: int
    commission_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


def download_sources(universe, start, end):
    with TemporaryDirectory(prefix="yf-", dir=CACHE) as scratch:
        yf.set_tz_cache_location(scratch)
        prices = {}
        for role in ("risky", "excess_sharpe"):
            prices[role] = yf.Ticker(universe[role]).history(
                start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                auto_adjust=False, actions=True, timeout=20,
            )
            prices[role].index = prices[role].index.tz_localize(None)

    query = urlencode({
        "id": universe["cash_rate"], "cosd": (start - pd.Timedelta(days=30)).date(),
        "coed": end.date(),
    })
    with urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?{query}", timeout=20) as response:
        rates = pd.read_csv(response, index_col=0, parse_dates=True)
    return {**prices, "rate": rates}


def price_columns(frame, ticker, *, require_unsplit=False):
    if frame.empty or not frame.index.is_monotonic_increasing or frame.index.has_duplicates:
        raise ValueError(f"Missing or unordered price history for {ticker}")
    if require_unsplit and frame["Stock Splits"].ne(0).any():
        raise ValueError(f"{ticker} has a split in this window. The size model uses split-free SPY quotes.")
    quotes = frame[["Open", "Close"]].rename(columns={"Open": "open", "Close": "close"})
    quotes["distribution"] = frame["Dividends"] + frame.get("Capital Gains", 0.0)
    if (not np.isfinite(quotes.to_numpy()).all()
            or quotes[["open", "close"]].le(0).any().any()
            or quotes["distribution"].lt(0).any()):
        raise ValueError(f"Invalid price or distribution data for {ticker}")
    return quotes


def load_market(config):
    universe = config["universe"]
    start = pd.Timestamp(config["dates"]["warmup_start"])
    end = pd.Timestamp(config["dates"]["end"])
    cache_name = "_".join([*universe.values(), str(start.date()), str(end.date())])
    CACHE.mkdir(exist_ok=True)
    snapshot = CACHE / f"source_v1_{cache_name}.json"
    if snapshot.exists():
        saved = json.loads(snapshot.read_text(encoding="utf-8"))
        fetched_at = saved["fetched_at"]
        sources = {
            role: pd.read_csv(StringIO(csv), index_col=0, parse_dates=True)
            for role, csv in saved["sources"].items()
        }
    else:
        sources = download_sources(universe, start, end)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    market = price_columns(sources["risky"], universe["risky"], require_unsplit=True)
    bil = price_columns(sources["excess_sharpe"], universe["excess_sharpe"])
    if not market.index.equals(bil.index):
        raise ValueError("SPY and BIL price histories have different session dates")
    if market.index[0] > start + pd.Timedelta(days=7) or market.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Prices do not cover the requested window")

    rates = pd.to_numeric(sources["rate"][universe["cash_rate"]], errors="coerce").dropna().sort_index()
    lag = config["fred_publication_lag_calendar_days"]
    cutoff = market.index - pd.Timedelta(days=lag)
    rate_rows = rates.index.get_indexer(cutoff, method="pad", tolerance=pd.Timedelta(days=10))
    if (rate_rows < 0).any():
        raise ValueError("No sufficiently recent published FRED observation for some sessions")
    market["rate_observation"] = rates.index[rate_rows]
    market["cash_yield"] = rates.to_numpy()[rate_rows] / 100.0
    if not (market["rate_observation"] <= cutoff).all() or market["cash_yield"].le(-1).any():
        raise ValueError("Invalid FRED observation or publication lag")

    # A distribution belongs to the shares brought into the ex-date open.
    market["risky_log_return"] = np.log(total_return_factor(market))
    market["bil_return"] = total_return_factor(bil) - 1.0
    if not snapshot.exists():
        saved = {
            "fetched_at": fetched_at,
            "sources": {role: frame.to_csv() for role, frame in sources.items()},
        }
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as temporary:
            json.dump(saved, temporary)
        Path(temporary.name).replace(snapshot)
    return market, fetched_at


def total_return_factor(quotes):
    return ((quotes["open"] + quotes["distribution"]) / quotes["close"].shift()
            * (quotes["close"] / quotes["open"]))


def solve_boundaries(log_drift, variance, log_cash_rate, policy):
    """Return the first month of buy/sell boundaries from the finite-horizon Bellman recursion."""
    grid = np.linspace(0.0, 1.0, policy.weight_grid_points)
    nodes, weights = hermgauss(policy.quadrature_nodes)
    probabilities = weights / math.sqrt(math.pi)
    risky_factors = np.exp(log_drift / SESSIONS_PER_YEAR
                           + np.sqrt(2.0 * variance / SESSIONS_PER_YEAR) * nodes)
    cash_factor = np.exp(log_cash_rate / SESSIONS_PER_YEAR)
    risky_values = grid[:, None] * risky_factors
    gross_factors = (1.0 - grid[:, None]) * cash_factor + risky_values
    expected_log_growth = np.log(gross_factors) @ probabilities
    next_indices = np.clip(risky_values / gross_factors, 0.0, 1.0) * (len(grid) - 1)
    left = np.minimum(next_indices.astype(int), len(grid) - 2)
    right_mix = next_indices - left
    left_mass = (1.0 - right_mix) * probabilities
    right_mass = right_mix * probabilities

    buy_log = np.log1p(policy.friction * grid)
    sell_log = np.log1p(-policy.friction * grid)
    grid_indices = np.arange(len(grid))
    # Terminal utility includes the cost of immediately selling any risky exposure.
    value = sell_log
    boundaries = np.empty((MAX_MONTH_SESSIONS, 2))
    for step in range(policy.horizon_sessions - 1, -1, -1):
        continuation = expected_log_growth + (
            value[left] * left_mass + value[left + 1] * right_mass
        ).sum(axis=1)
        # Log utility separates the wealth haircut into a function of each weight.
        buy_score = continuation - buy_log
        sell_score = continuation - sell_log
        best_buy = np.maximum.accumulate(buy_score[::-1])[::-1] + buy_log
        best_sell = np.maximum.accumulate(sell_score) + sell_log
        value = np.maximum(best_buy, best_sell)
        if step < MAX_MONTH_SESSIONS:
            lower = int(np.argmax(buy_score))
            upper = len(grid) - 1 - int(np.argmax(sell_score[::-1]))
            clipped = grid_indices.clip(lower, upper)
            implied_value = np.where(grid_indices < lower, buy_score[clipped] + buy_log,
                                     np.where(grid_indices > upper, sell_score[clipped] + sell_log,
                                              continuation))
            if lower > upper or not np.allclose(value, implied_value, rtol=0, atol=1e-12):
                raise ValueError("The grid does not yield a single optimal no-trade interval")
            boundaries[step] = grid[[lower, upper]]
    return boundaries


def monthly_inputs(market, policy, lag):
    returns = market["risky_log_return"].rolling(policy.lookback_sessions)
    drift = (returns.mean() * SESSIONS_PER_YEAR).to_numpy()
    variance = (returns.var(ddof=1) * SESSIONS_PER_YEAR).to_numpy()
    months = market.index.to_period("M")
    first_of_month = np.flatnonzero(months[1:] != months[:-1]) + 1
    signal_for_activation = {int(i + lag - 1): int(i - 1) for i in first_of_month}
    return drift, variance, signal_for_activation


def simulate(market, start, policy, signal_lag, benchmark=False):
    first = market.index.searchsorted(pd.Timestamp(start))
    if first == 0 or first >= len(market):
        raise ValueError("Backtest requires a preceding warmup and at least one evaluation session")
    if not benchmark:
        drift, variance, signals = monthly_inputs(market, policy, signal_lag)
        activation = max(day for day in signals if day <= first)
    opening = market["open"].to_numpy()
    closing = market["close"].to_numpy()
    distributions = market["distribution"].to_numpy()
    log_cash = np.log1p(market["cash_yield"].to_numpy())
    calendar_gap = market.index.to_series().diff().dt.days.to_numpy()
    friction = policy.friction
    cash, units, previous_value = 1.0, 0.0, 1.0
    daily_results = []

    for day in range(first, len(market)):
        if benchmark:
            lower, upper = (1.0, 1.0) if day == first else (0.0, 1.0)
            signal_date = pd.NaT
        else:
            if day in signals or day == first:
                if day in signals:
                    activation = day
                signal = signals[activation]
                if activation - signal != signal_lag or not np.isfinite(drift[signal] + variance[signal]):
                    raise ValueError("Signal is unavailable or lacks the requested warmup")
                boundaries = solve_boundaries(drift[signal], variance[signal], log_cash[signal], policy)
            lower, upper = boundaries[day - activation]
            signal_date = market.index[signal]

        # Previous cash earns the previously available yield through the opening fill.
        rate_per_day = log_cash[day - 1] / 365.0
        cash *= math.exp(rate_per_day * (calendar_gap[day] - OPEN_TO_CLOSE_DAYS))
        open_price = opening[day]
        units *= 1.0 + distributions[day] / open_price
        risky_at_open = units * open_price
        open_value = cash + risky_at_open
        weight = risky_at_open / open_value
        target = min(max(weight, lower), upper)

        # Solve for the boundary weight after fees and cap the fill by available cash or units.
        fill = 0.0
        if target > weight:
            fill = min((target * open_value - risky_at_open) / (1.0 + target * friction),
                       cash / (1.0 + friction))
        elif target < weight:
            fill = max((target * open_value - risky_at_open) / (1.0 - target * friction),
                       -risky_at_open)
        if abs(fill) <= 1e-12 * open_value:
            fill = 0.0
        quantity = fill / open_price
        cash -= fill + abs(fill) * friction
        units += quantity
        if cash < -1e-12 * open_value or units < -1e-12 * open_value / open_price:
            raise ArithmeticError("The opening trade exceeds available funds or units")
        cash = max(cash, 0.0) * math.exp(rate_per_day * OPEN_TO_CLOSE_DAYS)
        units = max(units, 0.0)
        close_value = cash + units * closing[day]
        daily_results.append((close_value / previous_value - 1.0, abs(fill) / open_value,
                              int(fill != 0.0), quantity, signal_date))
        previous_value = close_value

    daily = pd.DataFrame(daily_results, index=market.index[first:], columns=[
        "return", "trade_fraction", "n_trades", "quantity", "signal_date",
    ])
    daily["bil_return"] = market.loc[daily.index, "bil_return"]
    return daily


def metrics(daily):
    returns = daily["return"].to_numpy()
    excess = returns - daily["bil_return"].to_numpy()
    growth = np.append(1.0, np.cumprod(1.0 + returns))
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    years = len(daily) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * math.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * math.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * math.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["trade_fraction"].sum() / years),
        "n_trades": int(daily["n_trades"].sum()),
    }


def validate_config(config, policies):
    if config["universe"] != {"risky": "SPY", "excess_sharpe": "BIL", "cash_rate": "DGS3MO"}:
        raise ValueError("This study is defined on SPY, BIL and DGS3MO")
    dates = config["dates"]
    if not dates["warmup_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Expected warmup, backtest start, IS end, then backtest end")
    if config["signal_lag_sessions"] < 1 or config["fred_publication_lag_calendar_days"] < 2:
        raise ValueError("Expected at least one signal session and two FRED calendar days of lag")
    for policy in policies:
        if (policy.lookback_sessions < 2 or policy.horizon_sessions < MAX_MONTH_SESSIONS
                or policy.weight_grid_points < 3 or policy.quadrature_nodes < 3
                or min(policy.commission_bps, policy.slippage_bps) < 0
                or not policy.friction < 1):
            raise ValueError(f"Invalid policy settings {policy}")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    default = Policy(**config["policy"])
    variants = {name: replace(default, **settings) for name, settings in config["robustness_is_only"].items()}
    policies = {"default": default, **variants}
    validate_config(config, policies.values())

    market, fetched_at = load_market(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized quotes; "
          "ex-date open reinvestment of distributions", flush=True)
    start, split = config["dates"]["start"], pd.Timestamp(config["dates"]["is_end"])
    lag = config["signal_lag_sessions"]
    in_sample_data = market.loc[:split].copy()
    print("ROBUSTNESS (IS only)", flush=True)
    for name, policy in policies.items():
        trial = simulate(in_sample_data, start, policy, lag)
        if name == "default":
            independent_is = trial
        print(f"{name}: {json.dumps(metrics(trial), allow_nan=False)}", flush=True)

    official = simulate(market, start, default, lag)
    pd.testing.assert_frame_equal(independent_is, official.loc[:split], check_exact=True)
    benchmark = simulate(market, start, default, lag, benchmark=True)
    periods = {"is": official.loc[:split], "oos": official.loc[official.index > split], "full": official}
    report = {name: metrics(daily) for name, daily in periods.items()}
    if report["full"]["n_trades"] == 0:
        raise ValueError("The official policy produced no fills")
    comparison = metrics(benchmark)
    window = [date.date().isoformat() for date in (official.index[0], official.index[-1])]
    print("LOOK_AHEAD_CHECK: prior-session signals; FRED observation cutoff; "
          "split-free SPY, split-normalized BIL and ex-date distributions; exact independent IS prefix")
    print(f"PARAM_COMBOS_TRIED: {len(set(policies.values()))}")
    for name, daily in periods.items():
        print(f"{name.upper()} {daily.index[0].date()} to {daily.index[-1].date()}: {json.dumps(report[name])}")
    print(f"BENCHMARK (SPY buy and hold): {json.dumps(comparison)}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"], "data_range": window, **report, "benchmark": comparison,
    }, allow_nan=False))


if __name__ == "__main__":
    main()

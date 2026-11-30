"""Rolling single-period SMMV allocation, independently implemented.

Paper: https://arxiv.org/abs/2412.13523
Paper (v3), sections 2.2–2.3 and 3: https://arxiv.org/html/2412.13523v3
Riskfolio-Lib (BSD-3-Clause), box/ellipsoid robust utility for comparison:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
QuantConnect Research (Apache-2.0), constrained mean-variance example:
https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
https://raw.githubusercontent.com/QuantConnect/Research/master/LICENSE
These references informed the design. Their code was not copied.
"""

import gzip
import hashlib
import json
import os
import re
import signal
import tempfile
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted OHLC (auto_adjust=False), forward total returns "
    "with ex-date distributions reinvested at the open"
)


@dataclass(frozen=True)
class Specification:
    risk_aversion: float
    density_floor: float | None
    costs_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.costs_bps + self.slippage_bps) / 10_000

    def __post_init__(self):
        if not np.isfinite(self.risk_aversion) or self.risk_aversion <= 0:
            raise ValueError("Risk aversion must be positive and finite")
        if self.density_floor is not None and not 0 < self.density_floor < 1:
            raise ValueError("The SMMV density floor must be strictly between 0 and 1")
        if not (self.costs_bps >= 0 and self.slippage_bps >= 0 and self.friction < 1):
            raise ValueError("Costs and slippage must be nonnegative and total less than 10000 bps")


def validate_quotes(quotes, tickers, start, end):
    required = pd.MultiIndex.from_product([PRICE_FIELDS, tickers])
    if not required.isin(quotes.columns).all():
        raise ValueError("Yahoo data is missing required price or action columns")
    if quotes.empty or quotes.index.has_duplicates or not quotes.index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates are empty, duplicated or out of order")
    if not (start <= quotes.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= quotes.index[-1] <= end):
        raise ValueError("Yahoo data does not cover the requested dates")
    quotes = quotes.loc[:, required]
    prices = quotes[["Open", "Close"]]
    bad = (~np.isfinite(prices) | (prices <= 0)).any(axis=1)
    if bad.any():
        date = bad[bad].index[0]
        raise ValueError(f"Yahoo data has a missing or invalid ETF quote on {date.date()}")
    actions = quotes[["Dividends", "Capital Gains", "Stock Splits"]].to_numpy()
    if not np.isfinite(actions).all() or (actions < 0).any():
        raise ValueError("Yahoo data has an invalid corporate action")
    return quotes


def load_quotes(tickers, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    key = hashlib.sha256(repr((tickers, str(start.date()), str(end.date()))).encode()).hexdigest()[:16]
    path = cache / f"yfinance_ohlc_actions_{key}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            quotes = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
                                 float_precision="round_trip")
        return validate_quotes(quotes, tickers, start, end), fetched_at

    # Keep yfinance's transport session in memory and cache only the public quotes.
    yf.set_tz_cache_location(os.devnull)
    for attempt in range(2):
        downloaded = yf.download(
            tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
            auto_adjust=False, back_adjust=False, repair=False, actions=True,
            ignore_tz=True, threads=False, timeout=12, progress=False,
        )
        required = pd.MultiIndex.from_product([PRICE_FIELDS, tickers])
        quotes = downloaded.reindex(columns=required)
        # Yahoo can omit the Capital Gains field for a ticker with no such events.
        for field in PRICE_FIELDS[2:]:
            quotes[field] = quotes[field].fillna(0.0)
        try:
            quotes = validate_quotes(quotes, tickers, start, end)
            break
        except ValueError:
            if attempt == 1:
                raise

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with tempfile.NamedTemporaryFile(dir=cache, prefix=".download_", delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        with gzip.open(staged, "wt", encoding="utf-8") as destination:
            destination.write(f"{fetched_at}\n")
            quotes.to_csv(destination)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
    return quotes, fetched_at


def market_returns(quotes):
    opens = quotes["Open"]
    closes = quotes["Close"]
    distributions = quotes["Dividends"] + quotes["Capital Gains"]
    # Split adjustments are already in the prices. A later split rescales both
    # sides of any earlier return ratio by the same factor.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def smmv_value(payoffs, risk_aversion, density_floor):
    """Value and state density from the paper's Eq. 5 and Theorem 2.9."""
    scaled = risk_aversion * payoffs
    if density_floor is None:
        density = 1 - (scaled - scaled.mean())  # Eq. 3, unrestricted MV comparator.
    else:
        ordered = np.sort(scaled)
        # Find the level with mean(max(level - scaled, 0)) = 1 - density_floor.
        active_counts = np.arange(1, len(ordered) + 1)
        levels = (np.cumsum(ordered) + len(ordered) * (1 - density_floor)) / active_counts
        density = density_floor + np.maximum(levels.min() - scaled, 0)
    value = (density @ payoffs + np.square(density - 1).sum() / (2 * risk_aversion)) / len(payoffs)
    return value, density


def optimal_weights(scenarios, spec):
    asset_count = scenarios.shape[1]

    def loss(weights):
        value, density = smmv_value(scenarios @ weights, spec.risk_aversion, spec.density_floor)
        gradient = scenarios.T @ density / len(scenarios)
        return -100 * value, -100 * gradient

    fit = minimize(
        loss, np.full(asset_count, 1 / asset_count), jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * asset_count,
        constraints=[{"type": "ineq", "fun": lambda w: 1 - w.sum(),
                      "jac": lambda w: -np.ones_like(w)}],
        options={"ftol": 1e-12, "maxiter": 120},
    )
    if not fit.success or not np.isfinite(fit.x).all() or fit.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {fit.message}")
    weights = np.maximum(fit.x, 0.0)
    weights /= max(1.0, weights.sum())
    _, density = smmv_value(scenarios @ weights, spec.risk_aversion, spec.density_floor)
    gradient = scenarios.T @ density / len(scenarios)
    # A concave utility on the simplex is within this gap of its global maximum.
    gap = max(0.0, gradient.max()) - gradient @ weights
    if gap > 3e-7 or not np.isclose(density.mean(), 1.0, rtol=0, atol=1e-10):
        raise RuntimeError(f"Numerical optimality check failed (gap={gap:.3g})")
    floor_binds = spec.density_floor is not None and bool(np.any(density == spec.density_floor))
    return weights, floor_binds


def rebalance_at_open(open_positions, cash, weights, friction):
    opening_value = cash + open_positions.sum()
    old_weights = open_positions / opening_value

    def budget(retained):
        return retained + friction * np.abs(weights * retained - old_weights).sum() - 1

    retained = brentq(budget, 0.0, 1.0, xtol=1e-14)
    open_targets = weights * (retained * opening_value)
    changes = open_targets - open_positions
    gross_traded = np.abs(changes).sum()
    cash_left = cash - changes.sum() - friction * gross_traded
    if cash_left < -1e-12 * opening_value:
        raise RuntimeError("Opening rebalance exceeded available cash")
    trade_count = int(np.count_nonzero(np.abs(changes) > 1e-8 * opening_value))
    return open_targets, max(0.0, cash_left), gross_traded / opening_value, trade_count


def simulate(overnight, intraday, config, spec, *, equal_weight=False):
    dates = overnight.index
    lag = config["signal_lag_sessions"]
    horizon = config["scenario_horizon_sessions"]
    count = config["lookback_sessions"]
    gross = overnight * intraday
    scenarios = np.expm1(np.log(gross).rolling(horizon).sum()).to_numpy()
    month_changes = np.flatnonzero(dates.to_period("M")[1:] != dates.to_period("M")[:-1]) + 1
    signal_rows = {row + lag - 1: row - 1 for row in month_changes if row + lag - 1 < len(dates)}
    first = dates.searchsorted(pd.Timestamp(config["start_date"]))
    first_signal = next((signal_rows[row] for row in signal_rows if row >= first), None)
    if first_signal is None or first_signal + 1 < horizon + count:
        raise ValueError("The first scheduled rebalance needs a complete warm-up window")

    opening_moves = overnight.to_numpy()
    session_moves = intraday.to_numpy()
    asset_count = gross.shape[1]
    uniform = np.full(asset_count, 1 / asset_count)
    positions = np.zeros(asset_count)
    cash, previous_value = 1.0, 1.0
    records = []
    for row in range(first, len(dates)):
        open_positions = positions * opening_moves[row]
        turnover, trades, floor_binds = 0.0, 0, False
        if row in signal_rows:
            signal_row = signal_rows[row]
            if row - signal_row != lag:
                raise RuntimeError("Signal and fill lag mismatch")
            window = scenarios[signal_row - count + 1:signal_row + 1]
            if window.shape[0] != count or not np.isfinite(window).all():
                raise RuntimeError(f"Incomplete scenario window as of {dates[signal_row].date()}")
            weights, floor_binds = (uniform, False) if equal_weight else optimal_weights(window, spec)
            open_positions, cash, turnover, trades = rebalance_at_open(
                open_positions, cash, weights, spec.friction
            )
        positions = open_positions * session_moves[row]
        value = cash + positions.sum()
        if not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid portfolio value on {dates[row].date()}")
        records.append((value / previous_value - 1, turnover, trades, floor_binds, row in signal_rows))
        previous_value = value
    return pd.DataFrame(records, index=dates[first:], columns=[
        "return", "turnover", "trades", "floor_binds", "rebalanced"
    ])


def metrics(daily_results, bil_return):
    returns = daily_results["return"].to_numpy()
    excess = returns - bil_return.loc[daily_results.index].to_numpy()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    growth = np.r_[1.0, np.cumprod(1 + returns)]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(series.mean() * scale / volatility) if volatility > 0 else None

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * scale),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def all_periods(daily_results, bil_return, is_end):
    in_sample = daily_results.index <= is_end
    periods = {"is": daily_results[in_sample], "oos": daily_results[~in_sample], "full": daily_results}
    if any(len(period) < 2 for period in periods.values()):
        raise ValueError("IS and OOS must each contain at least two sessions")
    return {label: metrics(period, bil_return) for label, period in periods.items()}


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe, bil = config["universe"], config["risk_free_ticker"]
    tickers = [*universe, bil]
    if bil != "BIL" or not universe or len(set(tickers)) != len(tickers) or any(
        not re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in tickers
    ):
        raise ValueError("Use distinct US ETF symbols and BIL as the risk-free proxy")
    data_start, start, is_end, end = (pd.Timestamp(config[key]) for key in (
        "data_start", "start_date", "is_end", "end_date"
    ))
    if not data_start < start <= is_end < end:
        raise ValueError("Dates must be in chronological order")
    for key in ("lookback_sessions", "scenario_horizon_sessions", "signal_lag_sessions"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    spec = Specification(**{key: config[key] for key in Specification.__dataclass_fields__})
    checks = config["robustness"]
    friction_multiplier = checks["friction_multiplier"]
    if not np.isfinite(friction_multiplier) or friction_multiplier <= 1:
        raise ValueError("Friction multiplier must be greater than one")
    alternatives = list(dict.fromkeys([
        *(replace(spec, risk_aversion=value) for value in checks["risk_aversion"]),
        *(replace(spec, density_floor=value) for value in checks["density_floor"]),
        replace(spec, costs_bps=spec.costs_bps * friction_multiplier,
                slippage_bps=spec.slippage_bps * friction_multiplier),
        replace(spec, density_floor=None),
    ]))
    quotes, fetched_at = load_quotes(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    overnight, intraday = market_returns(quotes)
    bil_return = overnight[bil] * intraday[bil] - 1
    first = quotes.index.searchsorted(start)
    bil_return.iloc[first] = intraday[bil].iloc[first] - 1
    overnight, intraday = overnight[universe], intraday[universe]

    print("ROBUSTNESS: IS only, fixed official specification")
    count = 1
    for alternative in alternatives:
        if alternative == spec:
            continue
        daily_results = simulate(overnight.loc[:is_end], intraday.loc[:is_end], config, alternative)
        print(json.dumps({"spec": vars(alternative), **metrics(daily_results, bil_return.loc[:is_end])},
                         allow_nan=False))
        count += 1

    daily_results = simulate(overnight, intraday, config, spec)
    official = all_periods(daily_results, bil_return, is_end)
    if any(official[label]["n_trades"] == 0 for label in ("is", "oos")):
        raise RuntimeError("Backtest must have actual fills in both IS and OOS")
    benchmark = simulate(overnight, intraday, config, spec, equal_weight=True)
    benchmark_periods = all_periods(benchmark, bil_return, is_end)
    for label, values in official.items():
        print(f"{label.upper()}: {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK_{label.upper()}: {json.dumps(benchmark_periods[label], allow_nan=False)}")
    print(f"SMMV_FLOOR_BINDS: {int(daily_results['floor_binds'].sum())}/"
          f"{int(daily_results['rebalanced'].sum())} scheduled rebalances")
    print("LOOK_AHEAD_CHECK: past close scenarios, lagged open sizing, ex-date distributions, IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {count}")
    print("STATUS: 已回测（待复核）")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": {"name": "Monthly equal weight, same ETFs and frictions", **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

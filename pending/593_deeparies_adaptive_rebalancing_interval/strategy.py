"""DeepAries-inspired cross-asset ETF backtest.

Paper: https://arxiv.org/abs/2510.14985
Authors' code and demo: https://github.com/dmis-lab/DeepAries
https://deep-aries.github.io/
Risk-budgeting reference (BSD-3-Clause): https://github.com/skfolio/skfolio
https://pypi.org/project/skfolio/
Fixed-schedule comparisons: https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://www.quantconnect.com/forum/discussion/8128/portfolio-optimization-research-amp-algorithm-for-better-workflows/
Data API: https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
The implementation is original. The references informed design choices.
"""

import hashlib
import json
import math
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
BAR_FIELDS = ["Open", "Close", "Distributions", "Stock Splits"]


@dataclass(frozen=True)
class Policy:
    intervals: list[int]
    covariance_sessions: int
    diagonal_shrinkage: float
    fast_vol_sessions: int
    reference_vol_sessions: int
    volatility_ratios: list[float]
    weight_drifts: list[float]

    def validate(self):
        if (len(self.intervals) != 3 or sorted(set(self.intervals)) != self.intervals
                or any(type(value) is not int or value < 1 for value in self.intervals)):
            raise ValueError("Set three distinct positive integer rebalance intervals in order.")
        windows = [self.covariance_sessions, self.fast_vol_sessions, self.reference_vol_sessions]
        if any(type(value) is not int or value < 2 for value in windows):
            raise ValueError("Risk windows need at least two sessions.")
        if not 0 < self.diagonal_shrinkage <= 1:
            raise ValueError("Diagonal shrinkage must be in (0, 1].")
        if (len(self.volatility_ratios) != 2 or len(self.weight_drifts) != 2
                or not 0 < self.volatility_ratios[0] < self.volatility_ratios[1] < math.inf
                or not 0 < self.weight_drifts[0] < self.weight_drifts[1] < 1):
            raise ValueError("Volatility and drift each need two increasing thresholds.")


def validate_bars(bars, tickers, start, end):
    expected = pd.MultiIndex.from_product([BAR_FIELDS, tickers])
    if (not bars.columns.equals(expected) or bars.empty or bars.index.has_duplicates
            or not bars.index.is_monotonic_increasing
            or not np.isfinite(bars.to_numpy()).all()
            or (bars[["Open", "Close"]] <= 0).any().any()
            or (bars[["Distributions", "Stock Splits"]] < 0).any().any()):
        raise ValueError("Yahoo bars must cover all configured ETFs on the same sessions.")
    if not (start <= bars.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= bars.index[-1] < end):
        raise ValueError("Yahoo bars do not cover the requested date range.")
    # Yahoo already expresses both prices and distributions on its split-adjusted basis.
    # A split-sized overnight jump on an action date would invalidate that assumption.
    split_days = bars["Stock Splits"].ne(0)
    overnight = bars["Open"].div(bars["Close"].shift(1))
    if ((overnight.lt(0.67) | overnight.gt(1.5)) & split_days).any().any():
        raise ValueError("Unexpected price discontinuity on a reported split date.")


def load_bars(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    start_str, end_str = start.date().isoformat(), end.date().isoformat()
    key = hashlib.sha256(json.dumps([tickers, start_str, end_str]).encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_daily_v1_{key}.csv"
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as handle:
            fetched_at = datetime.fromisoformat(handle.readline().strip())
            bars = pd.read_csv(handle, header=[0, 1], index_col=0, parse_dates=True,
                               dtype=str).astype(float)
        validate_bars(bars, tickers, start, end)
        return bars, fetched_at

    with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as transient:
        yf.set_tz_cache_location(transient)
        for attempt in range(2):
            quotes = yf.download(tickers, start=start_str, end=end_str, interval="1d",
                                 auto_adjust=False, actions=True, keepna=True,
                                 repair=False, progress=False, threads=True, timeout=15)
            try:
                opens = quotes["Open"][tickers]
                closes = quotes["Close"][tickers]
                distribution = quotes["Dividends"][tickers]
                if "Capital Gains" in quotes.columns.get_level_values(0):
                    distribution = distribution + quotes["Capital Gains"].reindex(
                        columns=tickers, fill_value=0
                    ).fillna(0)
                bars = pd.concat([opens, closes, distribution, quotes["Stock Splits"][tickers]],
                                 axis=1, keys=BAR_FIELDS)
                validate_bars(bars, tickers, start, end)
                break
            except (KeyError, ValueError) as exc:
                if attempt == 1:
                    raise RuntimeError("Could not retrieve complete public Yahoo ETF histories.") from exc

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", dir=cache_dir, encoding="utf-8", delete=False) as handle:
        staged = Path(handle.name)
        try:
            handle.write(f"{fetched_at.isoformat()}\n")
            bars.to_csv(handle)
            handle.flush()
            staged.replace(cache_file)
        finally:
            staged.unlink(missing_ok=True)
    return bars, fetched_at


def equal_risk_weights(covariance):
    """Solve the positive quadratic log-barrier problem by coordinate minimization."""
    variances = np.diag(covariance)
    if np.any(variances <= 0):
        raise ValueError("Equal risk contribution requires positive asset variances.")
    scaled = covariance / variances.mean()
    diagonal = np.diag(scaled)
    budget = 1.0 / len(diagonal)
    weights = np.sqrt(budget / diagonal)
    for _ in range(200):
        for asset, variance in enumerate(diagonal):
            cross = scaled[asset] @ weights - variance * weights[asset]
            root = math.hypot(cross, 2 * math.sqrt(variance * budget))
            weights[asset] = (2 * budget / (root + cross) if cross >= 0
                              else (root - cross) / (2 * variance))
        if np.max(np.abs(weights * (scaled @ weights) - budget)) < 1e-9:
            return weights / weights.sum()
    raise RuntimeError("Equal risk contribution did not converge.")


@dataclass
class Market:
    sessions: pd.DatetimeIndex
    overnight: np.ndarray
    intraday: np.ndarray
    cash_proxy: pd.Series
    targets: np.ndarray
    stress: np.ndarray


def prepare_market(bars, tickers, proxy, start, policy):
    opens, closes = bars["Open"], bars["Close"]
    # Model distribution reinvestment in the same ETF at its ex-date open.
    # This opening relative contains no same-session closing price.
    overnight = (opens + bars["Distributions"]).div(closes.shift(1))
    intraday = closes.div(opens)
    total_returns = overnight.mul(intraday) - 1
    cash_proxy = total_returns[proxy].copy()
    cash_proxy.loc[start] = intraday.at[start, proxy] - 1
    asset_returns = total_returns[tickers].to_numpy()
    basket = total_returns[tickers].mean(axis=1, skipna=False)
    fast = basket.rolling(policy.fast_vol_sessions).std()
    reference = basket.rolling(policy.reference_vol_sessions).std().shift(policy.fast_vol_sessions)
    stress = fast.div(reference).to_numpy()
    targets = np.full_like(asset_returns, np.nan)
    window = policy.covariance_sessions
    for row in range(window, len(bars)):
        sample = asset_returns[row - window + 1:row + 1]
        covariance = np.cov(sample, rowvar=False)
        shrunk = (1 - policy.diagonal_shrinkage) * covariance
        shrunk += policy.diagonal_shrinkage * np.diag(np.diag(covariance))
        targets[row] = equal_risk_weights(shrunk)
    return Market(bars.index, overnight[tickers].to_numpy(), intraday[tickers].to_numpy(),
                  cash_proxy, targets, stress)


def rebalance_at_open(positions, cash, weights, rate):
    opening_value = positions.sum() + cash
    difference = opening_value * weights - positions
    difference[np.abs(difference) <= 1e-12 * opening_value] = 0
    sells = np.maximum(-difference, 0)
    buys = np.maximum(difference, 0)
    available = cash + sells.sum() * (1 - rate)
    if buys.sum() > 0:
        buys *= min(1.0, (available / (1 + rate)) / buys.sum())
    cash = available - buys.sum() * (1 + rate)
    if cash < -1e-12 * opening_value:
        raise AssertionError("Opening purchases exceeded available cash.")
    positions = positions - sells + buys
    turnover = float((sells + buys).sum() / opening_value)
    trades = int(np.count_nonzero(sells + buys))
    return positions, max(cash, 0.0), turnover, trades


def interval_for_close(policy, stress, drift):
    if stress >= policy.volatility_ratios[1] or drift >= policy.weight_drifts[1]:
        return policy.intervals[0]
    if stress >= policy.volatility_ratios[0] or drift >= policy.weight_drifts[0]:
        return policy.intervals[1]
    return policy.intervals[2]


def simulate(market, start, policy, lag, rate, fixed=False):
    first = market.sessions.get_loc(start)
    signal_start = first - lag
    if (signal_start < 0 or not np.isfinite(market.targets[signal_start]).all()
            or not np.isfinite(market.stress[signal_start])):
        raise ValueError("The first signal needs a complete pre-evaluation risk window.")

    positions = np.zeros(market.targets.shape[1])
    cash = prior_close_value = 1.0
    fill_row = first
    pending_weights = market.targets[signal_start]
    last_fill = None
    rows = []
    for row in range(first, len(market.sessions)):
        positions *= market.overnight[row]
        turnover, trades = 0.0, 0
        if row == fill_row:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, pending_weights, rate
            )
            last_fill, fill_row = row, None
        positions *= market.intraday[row]
        close_value = positions.sum() + cash
        rows.append((close_value / prior_close_value - 1, turnover, trades, cash))
        prior_close_value = close_value

        if fill_row is None:
            target = market.targets[row]
            drift = 0.5 * (np.abs(positions / close_value - target).sum() + cash / close_value)
            interval = policy.intervals[-1] if fixed else interval_for_close(
                policy, market.stress[row], drift
            )
            if row + lag - last_fill >= interval:
                pending_weights, fill_row = target, row + lag
    return pd.DataFrame(rows, index=market.sessions[first:],
                        columns=["daily_return", "turnover", "trades", "cash"])


def metrics(daily_results, cash_proxy):
    returns = daily_results["daily_return"].to_numpy()
    excess = returns - cash_proxy.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(growth[-1] ** annualizer - 1),
        "ann_vol": float(volatility * math.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * math.sqrt(SESSIONS_PER_YEAR)),
        "sharpe_excess": float(excess.mean() / excess_volatility * math.sqrt(SESSIONS_PER_YEAR)),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, cash_proxy, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], cash_proxy),
        "oos": metrics(daily_results.loc[daily_results.index >= split], cash_proxy),
        "full": metrics(daily_results, cash_proxy),
    }


def robustness_cases(policy, rate, settings):
    for field, shift_key in (("volatility_ratios", "volatility_ratio_shift"),
                             ("weight_drifts", "weight_drift_shift")):
        shift = settings[shift_key]
        if not 0 < shift < math.inf:
            raise ValueError("Robustness offsets must be positive and finite.")
        for sign in (-1, 1):
            values = [round(value + sign * shift, 10) for value in getattr(policy, field)]
            alternative = replace(policy, **{field: values})
            alternative.validate()
            yield f"{field}={values}", alternative, rate
    multiplier = settings["friction_multiplier"]
    if not 1 < multiplier or not rate * multiplier < 1:
        raise ValueError("The stress rate must exceed the default and remain below 100%.")
    yield f"cost_and_slippage_x{multiplier:g}", policy, rate * multiplier


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    dates = config["dates"]
    start_data, start, split, end = (pd.Timestamp(dates[key]) for key in (
        "download_start", "evaluation_start", "oos_start", "download_end_exclusive"
    ))
    if not start_data < start < split < end:
        raise ValueError("Order the dates as download start, evaluation start, split, download end.")
    tickers, proxy = config["universe"], config["risk_free_proxy"]
    if len(tickers) < 2 or len(tickers) != len(set(tickers)) or proxy != "BIL" or proxy in tickers:
        raise ValueError("Supply distinct allocation ETFs and reserve BIL for excess Sharpe.")
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    rate = (cost + slippage) / 10_000
    if type(lag) is not int or lag < 1 or not (cost >= 0 and slippage >= 0 and 0 < rate < 1):
        raise ValueError("Use a positive integer signal lag and valid execution frictions.")
    policy = Policy(**config["policy"])
    policy.validate()

    bars, fetched_at = load_bars([*tickers, proxy], start_data, end)
    start = bars.index[bars.index.searchsorted(start)]
    is_bars = bars.loc[bars.index < split]
    if (is_bars.index >= start).sum() < 2 or (bars.index >= split).sum() < 2:
        raise ValueError("Both evaluation periods require at least two sessions.")

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distributions reinvested at open")
    is_market = prepare_market(is_bars, tickers, proxy, start, policy)
    is_path = simulate(is_market, start, policy, lag, rate)
    print("ROBUSTNESS (IS only)")
    print("  Default: " + json.dumps(metrics(is_path, is_market.cash_proxy), allow_nan=False))
    trials = 1
    for label, alternative, alternative_rate in robustness_cases(policy, rate, config["robustness"]):
        path = simulate(is_market, start, alternative, lag, alternative_rate)
        print(f"  {label}: " + json.dumps(metrics(path, is_market.cash_proxy), allow_nan=False))
        trials += 1

    market = prepare_market(bars, tickers, proxy, start, policy)
    path = simulate(market, start, policy, lag, rate)
    comparator = simulate(market, start, policy, lag, rate, fixed=True)
    trials += 1
    pd.testing.assert_frame_equal(path.loc[path.index < split], is_path, check_exact=True)
    pd.testing.assert_series_equal(market.cash_proxy.loc[is_bars.index], is_market.cash_proxy,
                                   check_exact=True)
    if min(path["cash"].min(), comparator["cash"].min()) < 0:
        raise AssertionError("The simulation produced a negative cash balance.")

    official = period_metrics(path, market.cash_proxy, split)
    benchmark_name = f"Fixed {policy.intervals[-1]}-session equal risk contribution"
    benchmark = period_metrics(comparator, market.cash_proxy, split)
    fills = np.flatnonzero(path["trades"].to_numpy())
    gaps, counts = np.unique(np.diff(fills), return_counts=True)
    print(f"REBALANCE_GAPS: {dict(zip(gaps.tolist(), counts.tolist()))}")
    print(f"LOOK_AHEAD_CHECK: close signals, {lag}-session lag to opening fills with opening values; "
          "market data only; split continuity checked; exact IS-prefix replay passed")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"BENCHMARK: {benchmark_name}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark[period], allow_nan=False))
    result = {
        "strategy": config["strategy"],
        "data_range": f"{path.index[0].date()} to {path.index[-1].date()}",
        **official,
        "benchmark": {"name": benchmark_name, **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

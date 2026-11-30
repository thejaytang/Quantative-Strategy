"""C217 research backtest on public sector ETF prices.

Paper: Alejandro Rodriguez Dominguez (2026), arXiv:2611.20911v1.
https://arxiv.org/abs/2611.20911
https://arxiv.org/html/2611.20911v1

Open-source references consulted (independent implementation, no copied code):
Stefan Jansen, rolling sector PCA tutorial (MIT):
https://github.com/stefan-jansen/machine-learning-for-trading/blob/main/14_latent_factors/01_pca_equity_sectors.py
https://github.com/stefan-jansen/machine-learning-for-trading/blob/main/LICENSE
pyRiemann, affine-invariant SPD midpoint (BSD-3-Clause):
https://github.com/pyRiemann/pyRiemann/blob/master/pyriemann/geometry/geodesic.py
https://pypi.org/project/pyriemann/
https://github.com/pyRiemann/pyRiemann/blob/master/LICENSE
"""

import json
import signal
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.linalg import solve_triangular
from sklearn.covariance import LedoitWolf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    covariance_sessions: int
    momentum_sessions: int
    momentum_skip_sessions: int
    rank: int
    covariance_ridge: float
    overlap_tolerance: float
    clip_mad: float
    active_vol_target: float
    new_target_weight: float
    transport: str
    rebalance_sessions: int
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def trade_cost(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, n_assets):
        if not 1 <= self.rank < n_assets or self.covariance_sessions <= self.rank:
            raise ValueError("Rank must fit the zero-budget subspace and covariance window.")
        if not 1 <= self.signal_lag_sessions <= self.rebalance_sessions:
            raise ValueError("Execution lag must be positive and fit the rebalance interval.")
        if self.momentum_sessions < 1 or self.momentum_skip_sessions < 0:
            raise ValueError("Invalid momentum windows.")
        if not 0 <= self.new_target_weight <= 1 or self.active_vol_target <= 0:
            raise ValueError("Invalid active target settings.")
        if (
            self.covariance_ridge <= 0
            or not 0 < self.overlap_tolerance < 1
            or self.clip_mad <= 0
        ):
            raise ValueError("Invalid covariance, transport, or clipping tolerance.")
        if self.transport not in {"geometric_mean", "risk_procrustes", "local"}:
            raise ValueError(f"Unknown transport method: {self.transport}")
        if self.cost_bps < 0 or self.slippage_bps < 0 or not 0 <= self.trade_cost < 1:
            raise ValueError("Invalid cost or slippage.")


def load_prices(symbols, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    key = sha256(f"adjusted_open_close_v1|{symbols}|{start}|{end}".encode()).hexdigest()[:16]
    path = cache / f"yf_{key}.csv"
    columns = [f"{field}:{symbol}" for field in ("Open", "Close") for symbol in symbols]

    def check(prices):
        if (
            prices.empty
            or list(prices.columns) != columns
            or not prices.index.is_unique
            or not prices.index.is_monotonic_increasing
            or prices.index[0] != start
            or prices.index[-1] != end
        ):
            raise ValueError("Unexpected price columns, time range, or date ordering.")
        valid = np.isfinite(prices) & (prices > 0)
        if not valid.to_numpy().all():
            bad_dates = valid.index[~valid.all(axis=1)]
            raise ValueError(f"Unavailable or invalid OHLC observations: {bad_dates[:8].date}")

    if path.is_file():
        with path.open(encoding="utf-8") as cached:
            fetched_at = cached.readline().strip().removeprefix("fetched_at=")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(cached, index_col="date", parse_dates=["date"])
        check(prices)
        return prices, fetched_at

    with TemporaryDirectory(prefix="yf_session_", dir=cache) as session_cache:
        yf.set_tz_cache_location(session_cache)
        for attempt in range(3):
            try:
                bars = yf.download(
                    symbols, start=start.strftime("%Y-%m-%d"),
                    end=(end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                    auto_adjust=True, repair=False, interval="1d", threads=True,
                    progress=False, timeout=15,
                )
                if bars.empty:
                    raise ValueError("Yahoo Finance returned no bars.")
                prices = bars.copy()
                prices.columns = [f"{field}:{ticker}" for field, ticker in prices.columns]
                prices = prices.reindex(columns=columns)
                prices.index = prices.index.tz_localize(None).rename("date")
                check(prices)
                break
            except (ValueError, KeyError, OSError):
                if attempt == 2:
                    raise
                time.sleep(1)

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache, delete=False) as out:
        temporary_path = Path(out.name)
        out.write(f"fetched_at={fetched_at}\n")
        prices.to_csv(out)
    temporary_path.replace(path)
    return prices, fetched_at


def spd_power(matrix, power):
    # Roundoff can make algebraically symmetric products slightly asymmetric.
    values, vectors = np.linalg.eigh((matrix + matrix.T) * 0.5)
    if values[0] <= 0:
        raise ValueError("Expected a positive definite risk or frame matrix.")
    return (vectors * values**power) @ vectors.T


def risk_frame(trailing_returns, params):
    metric = LedoitWolf().fit(trailing_returns).covariance_
    metric += params.covariance_ridge * np.eye(len(metric))
    _, eigenvectors = np.linalg.eigh(metric)
    leaders = eigenvectors[:, -params.rank:]
    inverse_ones = np.linalg.solve(metric, np.ones(len(metric)))
    response = np.linalg.solve(metric, leaders)
    response -= np.outer(inverse_ones, response.sum(axis=0) / inverse_ones.sum())
    frame = response @ spd_power(response.T @ metric @ response, -0.5)
    return metric, frame


def transport_rotation(old_metric, old_frame, metric, frame, params):
    if params.transport == "geometric_mean":
        # Cholesky coordinates give the same SPD midpoint as equation (3.28).
        lower = np.linalg.cholesky(old_metric)
        rows = solve_triangular(lower, metric, lower=True)
        relative = solve_triangular(lower, rows.T, lower=True).T
        cross = (lower.T @ frame).T @ spd_power(relative, 0.5) @ (lower.T @ old_frame)
    else:
        # Equation (3.19) normalizes the old frame in the new risk metric.
        adjusted = old_frame @ spd_power(old_frame.T @ metric @ old_frame, -0.5)
        cross = frame.T @ metric @ adjusted
    left, singular_values, right = np.linalg.svd(cross)
    if singular_values[-1] <= params.overlap_tolerance * singular_values[0]:
        return None
    return left @ right


def scale_active(coefficients, annual_target):
    daily_risk = np.linalg.norm(coefficients)
    if daily_risk == 0:
        return coefficients
    return coefficients * (annual_target / (np.sqrt(SESSIONS_PER_YEAR) * daily_risk))


def build_targets(close, first, last, params):
    params.validate(close.shape[1])
    # Row i belongs to the close-to-close return ending at close i.
    returns = np.empty_like(close)
    returns[0] = np.nan
    returns[1:] = close[1:] / close[:-1] - 1
    anchor = np.full(close.shape[1], 1 / close.shape[1])
    targets = {}
    rejected_overlaps = 0
    history_needed = max(params.covariance_sessions,
                         params.momentum_sessions + params.momentum_skip_sessions)
    if first - params.signal_lag_sessions < history_needed:
        raise ValueError("Insufficient pre-start prices for trailing estimation.")

    for fill in range(first, last + 1, params.rebalance_sessions):
        signal_close = fill - params.signal_lag_sessions
        cov_window = returns[signal_close + 1 - params.covariance_sessions:signal_close + 1]
        metric, frame = risk_frame(cov_window, params)
        momentum_close = min(signal_close, fill - params.momentum_skip_sessions)
        momentum = close[momentum_close] / close[momentum_close - params.momentum_sessions] - 1
        median = np.median(momentum)
        width = params.clip_mad * np.median(np.abs(momentum - median))
        score = np.clip(momentum, median - width, median + width)
        local = scale_active(frame.T @ (score - score.mean()), params.active_vol_target)

        if fill == first:
            coefficients = np.zeros(params.rank)
        elif params.transport == "local":
            coefficients = local
        else:
            rotation = transport_rotation(old_metric, old_frame, metric, frame, params)
            if rotation is None:
                rejected_overlaps += 1
                coefficients = local
            else:
                weight = params.new_target_weight
                coefficients = (1 - weight) * (rotation @ coefficients) + weight * local

        coefficients = scale_active(coefficients, params.active_vol_target)
        active = frame @ coefficients
        if active.min() < -anchor[0]:
            coefficients *= anchor[0] / -active.min()
        weights = np.maximum(anchor + frame @ coefficients, 0.0)
        targets[fill] = weights / weights.sum()
        old_metric, old_frame = metric, frame
    return targets, rejected_overlaps


def opening_trade(positions, cash, weights, cost_rate):
    """Use open-marked dollar positions and reserve costs on actual traded notional."""
    available = positions.sum() + cash
    low, high = 0.0, available
    # Target value plus trading fees is monotone in the post-cost budget.
    for _ in range(52):
        budget = (low + high) / 2
        proposed = budget * weights
        fee = np.abs(proposed - positions).sum() * cost_rate
        if proposed.sum() + fee <= available:
            low = budget
        else:
            high = budget
    new_positions = low * weights
    moves = np.abs(new_positions - positions)
    notional = moves.sum()
    remaining = available - (new_positions.sum() + cost_rate * notional)
    if remaining < 0:
        raise ArithmeticError("Opening fill exceeded available cash.")
    traded = int(np.count_nonzero(moves > available * 1e-12))
    return new_positions, remaining, 0.5 * notional / available, traded


def run_backtest(opens, closes, dates, first, last, targets, trade_cost):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, last + 1):
        # The overnight move belongs to the position already owned before the fill.
        positions *= opens[day] / closes[day - 1]
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = opening_trade(
                positions, cash, targets[day], trade_cost
            )
        positions *= closes[day] / opens[day]
        current_value = positions.sum() + cash
        rows.append((current_value / previous_value - 1, turnover, trades, cash))
        previous_value = current_value
    return pd.DataFrame(rows, index=dates[first:last + 1],
                        columns=["return", "turnover", "n_trades", "cash"])


def metrics(daily_results, bil_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reporting window needs at least two observations.")
    excess = returns - bil_returns.loc[returns.index]
    value = np.r_[1.0, (1 + returns).cumprod().to_numpy()]

    def sharpe(series):
        volatility = series.std(ddof=1)
        if volatility == 0:
            return None
        return float(np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility)

    return {
        "cagr": float(value[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((value / np.maximum.accumulate(value) - 1).min()),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    assets, benchmark, proxy = config["universe"], config["benchmark"], config["risk_free_proxy"]
    symbols = [*assets, benchmark, proxy]
    if len(set(symbols)) != len(symbols) or not all(s.isalpha() and s.isupper() for s in symbols):
        raise ValueError("Expected distinct US ETF symbols.")
    params = Parameters(**config["parameters"])
    start = pd.Timestamp(config["data_start"])
    end = pd.Timestamp(config["backtest_end"])
    prices, fetched_at = load_prices(symbols, start, end)
    dates = prices.index
    first = dates.get_loc(pd.Timestamp(config["backtest_start"]))
    split = dates.get_loc(pd.Timestamp(config["is_end"]))
    last = dates.get_loc(end)
    if not 0 < first < split < last - 1:
        raise ValueError("Expected a warm-up and nonempty IS and OOS periods.")
    opens = prices[[f"Open:{symbol}" for symbol in assets]].to_numpy()
    closes = prices[[f"Close:{symbol}" for symbol in assets]].to_numpy()
    bil_returns = prices[f"Close:{proxy}"].pct_change()
    # The first simulated session starts at its open, for both the strategy and SPY.
    bil_returns.iloc[first] = prices[f"Close:{proxy}"].iloc[first] / prices[f"Open:{proxy}"].iloc[first] - 1
    is_end = dates[split]
    oos_start = dates[split + 1]

    def report(daily_results):
        return {
            "is": metrics(daily_results.loc[:is_end], bil_returns),
            "oos": metrics(daily_results.loc[oos_start:], bil_returns),
            "full": metrics(daily_results, bil_returns),
        }

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC (splits and distributions)")
    print(f"IS_DATES: {dates[first].date()} to {is_end.date()}")
    print(f"OOS_DATES: {oos_start.date()} to {dates[last].date()}")

    # Use a physically truncated panel for the robustness runs and leakage check.
    is_opens, is_closes = opens[:split + 1], closes[:split + 1]
    is_targets, _ = build_targets(is_closes, first, split, params)
    is_results = run_backtest(is_opens, is_closes, dates, first, split, is_targets,
                              params.trade_cost)
    print("ROBUSTNESS (IS only)")
    print("ROBUSTNESS official: " + json.dumps(metrics(is_results, bil_returns), allow_nan=False))
    tried = {params}
    for label, overrides in config["robustness"].items():
        variant = replace(params, **overrides)
        if variant in tried:
            raise ValueError(f"Duplicate parameter combination: {label}")
        variant_targets, _ = build_targets(is_closes, first, split, variant)
        variant_results = run_backtest(is_opens, is_closes, dates, first, split,
                                       variant_targets, variant.trade_cost)
        print(f"ROBUSTNESS {label}: {json.dumps(metrics(variant_results, bil_returns), allow_nan=False)}")
        tried.add(variant)

    targets, rejected = build_targets(closes, first, last, params)
    for fill, weights in is_targets.items():
        np.testing.assert_allclose(targets[fill], weights, rtol=0, atol=1e-12)
    daily_results = run_backtest(opens, closes, dates, first, last, targets, params.trade_cost)
    np.testing.assert_allclose(daily_results.loc[:is_end], is_results, rtol=0, atol=1e-12)
    official = report(daily_results)
    if official["full"]["n_trades"] == 0:
        raise RuntimeError("No executions in the official backtest.")

    benchmark_results = run_backtest(
        prices[[f"Open:{benchmark}"]].to_numpy(), prices[[f"Close:{benchmark}"]].to_numpy(),
        dates, first, last, {first: np.ones(1)}, params.trade_cost,
    )
    benchmark_report = report(benchmark_results)
    print(f"EXECUTION_AUDIT: lag={params.signal_lag_sessions} sessions, "
          f"first_signal_close={dates[first - params.signal_lag_sessions].date()}, "
          f"first_fill_open={dates[first].date()}, minimum_cash={daily_results['cash'].min():.12g}, "
          f"rejected_overlaps={rejected}")
    print("LOOKAHEAD_CHECK: prior close signals, open-only sizing, daily ETF bars, "
          "consistent corporate action adjustment, same IS targets and fills without OOS prices")
    for period, summary in official.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {period.upper()}: "
              f"{json.dumps(benchmark_report[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    print("RUN_STATUS: 已回测")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[first].date()), "end": str(dates[last].date())},
        **official,
        "benchmark": {"ticker": benchmark, **benchmark_report["full"]},
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}", flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

"""Annual sector ETF HERC with fixed HRP and global minimum-variance comparisons.

Research sources (independent implementation):
Sen et al. (2023): https://arxiv.org/abs/2310.14748
Raffinot (2018): https://ssrn.com/abstract=3237540
Gap statistic: https://doi.org/10.1111/1467-9868.00293
Riskfolio-Lib (BSD-3-Clause), HERC tree and variance allocation:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/HCPortfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md
PyPortfolioOpt (MIT), HRP leaf ordering and minimum-volatility constraints:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/hierarchical_portfolio.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/MeanVariance.rst
"""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, to_tree
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted quotes, forward total return with ex-date distributions "
    "reinvested at the open"
)


@dataclass(frozen=True)
class Settings:
    strategy: str
    universe: list[str]
    benchmark: str
    risk_free: str
    data_start: str
    evaluation_start: str
    oos_start: str
    end: str
    lookback_sessions: int
    signal_lag_sessions: int
    gap_max_clusters: int
    gap_reference_samples: int
    gap_seed: int
    commission_bps: float
    slippage_bps: float
    robustness: dict


def load_settings():
    with (ROOT / "config.yaml").open(encoding="utf-8") as config_file:
        settings = Settings(**yaml.safe_load(config_file))
    dates = [pd.Timestamp(value) for value in (
        settings.data_start, settings.evaluation_start, settings.oos_start, settings.end
    )]
    symbols = [*settings.universe, settings.benchmark, settings.risk_free]
    if dates != sorted(set(dates)) or len(symbols) != len(set(symbols)):
        raise ValueError("Dates must be strictly increasing and all tickers must be distinct")
    if settings.signal_lag_sessions < 1 or settings.lookback_sessions < 2:
        raise ValueError("Require at least one session of lag and two window returns")
    if not 2 <= settings.gap_max_clusters < len(settings.universe):
        raise ValueError("Gap search must end below the number of assets and include k=2")
    if settings.gap_reference_samples < 2:
        raise ValueError("Gap uncertainty requires at least two reference samples")
    return settings


def market_bars(settings):
    symbols = [*settings.universe, settings.benchmark, settings.risk_free]
    start = pd.Timestamp(settings.data_start)
    end = pd.Timestamp(settings.end)
    CACHE_DIR.mkdir(exist_ok=True)
    cache_key = sha256(repr((symbols, settings.data_start, settings.end)).encode()).hexdigest()[:16]
    cache_path = CACHE_DIR / f"yahoo_daily_actions_{cache_key}.csv.gz"
    if cache_path.is_file():
        with gzip.open(cache_path, "rt", encoding="utf-8") as snapshot:
            fetched_at = snapshot.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=CACHE_DIR) as request_cache:
            yf.set_tz_cache_location(request_cache)
            bars = yf.download(
                symbols, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(), auto_adjust=False,
                actions=True, progress=False, threads=False, timeout=12,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if bars is None or bars.empty:
        raise RuntimeError("Yahoo Finance returned no daily bars")
    index = bars.index.astype("datetime64[ns]")
    bars.index = index
    if (not index.is_monotonic_increasing or not index.is_unique
            or not start <= index[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= index[-1] <= end):
        raise RuntimeError("Price dates are unsorted, duplicated, or do not cover the requested range")

    open_prices = bars["Open"].reindex(columns=symbols)
    close_prices = bars["Close"].reindex(columns=symbols)
    dividends = bars["Dividends"].reindex(columns=symbols)
    gains = (bars["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
             if "Capital Gains" in bars.columns.get_level_values(0) else 0.0)
    distributions = dividends + gains
    for quotes in (open_prices, close_prices):
        values = quotes.to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values <= 0).any():
            raise RuntimeError("Unusable price panel: each asset needs an open and close on every session")
    if not np.isfinite(distributions.to_numpy(dtype=float)).all():
        raise RuntimeError("Incomplete Yahoo Finance distribution history")

    if not cache_path.is_file():
        with TemporaryDirectory(dir=CACHE_DIR) as working_dir:
            staged_path = Path(working_dir) / cache_path.name
            with gzip.open(staged_path, "wt", encoding="utf-8") as snapshot:
                print(fetched_at, file=snapshot)
                bars.to_csv(snapshot)
            staged_path.replace(cache_path)
    return open_prices, close_prices, distributions, fetched_at


def total_return_prices(open_prices, close_prices, distributions):
    # The open value uses the prior close and the ex-date distribution, plus the quoted open.
    overnight = (open_prices + distributions) / close_prices.shift(1)
    intraday = close_prices / open_prices
    gross = overnight * intraday
    close_levels = gross.fillna(1.0).cumprod()
    open_levels = close_levels.shift(1) * overnight
    return open_levels, close_levels, gross - 1.0


def inverse_variance_portfolio(covariance):
    inverse = 1.0 / np.diag(covariance)
    weights = inverse / inverse.sum()
    return weights, float(weights @ covariance @ weights)


def ward_input(daily_returns):
    # Normalized return vectors have Euclidean distances sqrt((1 - rho) / 2).
    vectors = (daily_returns - daily_returns.mean(axis=0)).T
    vectors /= np.sqrt(2.0) * np.linalg.norm(vectors, axis=1, keepdims=True)
    centered = vectors - vectors.mean(axis=0)
    left, singular, _ = np.linalg.svd(centered, full_matrices=False)
    dimension = len(vectors) - 1
    return left[:, :dimension] * singular[:dimension]


def choose_cluster_count(points, tree, settings):
    # Ward height squared is twice the increase in within-cluster sum of squares.
    def log_dispersion(linked):
        within = np.cumsum(0.5 * linked[:, 2] ** 2)
        offsets = len(points) - np.arange(1, settings.gap_max_clusters + 1) - 1
        return np.log(np.maximum(within[offsets], np.finfo(float).tiny))

    rng = np.random.default_rng(settings.gap_seed)
    lower, upper = points.min(axis=0), points.max(axis=0)
    null_dispersion = []
    for _ in range(settings.gap_reference_samples):
        reference = rng.uniform(lower, upper, size=points.shape)
        null_dispersion.append(log_dispersion(linkage(reference, method="ward")))
    gaps = np.mean(null_dispersion, axis=0) - log_dispersion(tree)
    error = np.std(null_dispersion, axis=0, ddof=0) * np.sqrt(1 + 1 / len(null_dispersion))
    eligible = np.flatnonzero(gaps[:-1] >= gaps[1:] - error[1:])
    return int(eligible[0] + 1) if eligible.size else settings.gap_max_clusters


def herc_weights(covariance, tree, cluster_count):
    size = len(covariance)
    cut_after_node = 2 * size - cluster_count - 1

    def subtree(node):
        if node.id <= cut_after_node:
            indices = node.pre_order()
            inner_weights, variance = inverse_variance_portfolio(covariance[np.ix_(indices, indices)])
            weights = np.zeros(size)
            weights[indices] = inner_weights
            return weights, variance
        left, left_risk = subtree(node.left)
        right, right_risk = subtree(node.right)
        combined_risk = left_risk + right_risk
        return (right_risk * left + left_risk * right) / combined_risk, combined_risk

    return subtree(to_tree(tree))[0]


def hrp_weights(covariance, tree):
    weights = np.zeros(len(covariance))

    def bisect(indices, mass):
        if len(indices) == 1:
            weights[indices[0]] = mass
            return
        midpoint = len(indices) // 2
        left, right = indices[:midpoint], indices[midpoint:]
        _, left_risk = inverse_variance_portfolio(covariance[np.ix_(left, left)])
        _, right_risk = inverse_variance_portfolio(covariance[np.ix_(right, right)])
        total_risk = left_risk + right_risk
        bisect(left, mass * right_risk / total_risk)
        bisect(right, mass * left_risk / total_risk)

    # Sequential bisection works on the quasi-diagonal ordering, not the tree branches.
    indices = to_tree(tree).pre_order()
    bisect(np.asarray(indices), 1.0)
    return weights


def min_variance_weights(covariance):
    size = len(covariance)
    scaled = covariance / np.diag(covariance).mean()
    result = minimize(
        lambda weights: (0.5 * weights @ scaled @ weights, scaled @ weights),
        np.full(size, 1.0 / size), jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 300},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Minimum-variance solver failed: {result.message}")
    return np.maximum(result.x, 0.0)


def annual_targets(returns, settings, method):
    targets, cluster_counts = {}, Counter()
    dates = returns.index
    first_sessions = np.flatnonzero(dates.year[1:] != dates.year[:-1]) + 1
    evaluation_start = pd.Timestamp(settings.evaluation_start)
    for first_session in first_sessions:
        signal = first_session - 1
        fill = signal + settings.signal_lag_sessions
        if fill >= len(dates) or dates[fill] < evaluation_start:
            continue

        window_end = signal + 1
        window_start = window_end - settings.lookback_sessions
        if window_start < 1:
            raise RuntimeError(f"Insufficient warm-up at signal close {dates[signal].date()}")
        window = returns.iloc[window_start:window_end].to_numpy(dtype=float)
        covariance = np.cov(window, rowvar=False)
        if not np.isfinite(covariance).all() or (np.diag(covariance) <= 0).any():
            raise RuntimeError(f"Unusable covariance at signal close {dates[signal].date()}")

        if method == "MIN_VARIANCE":
            weights = min_variance_weights(covariance)
        else:
            points = ward_input(window)
            tree = linkage(points, method="ward")
            if method == "HERC":
                count = choose_cluster_count(points, tree, settings)
                weights = herc_weights(covariance, tree, count)
                cluster_counts[count] += 1
            elif method == "HRP":
                weights = hrp_weights(covariance, tree)
            else:
                raise ValueError(f"Unknown method: {method}")

        if not np.isfinite(weights).all() or (weights < 0).any() or weights.sum() <= 0:
            raise RuntimeError(f"Unusable target weights at signal close {dates[signal].date()}")
        targets[dates[fill]] = weights / weights.sum()
    return targets, cluster_counts


def fill_at_open(positions, cash, quotes, weights, commission, slippage):
    current_values = positions * quotes
    start_value = cash + current_values.sum()
    sell_multiplier = (1.0 - slippage) * (1.0 - commission)
    buy_multiplier = (1.0 + slippage) * (1.0 + commission)

    def cash_after(changes):
        sales = -np.minimum(changes, 0.0).sum() * sell_multiplier
        purchases = np.maximum(changes, 0.0).sum() * buy_multiplier
        return cash + sales - purchases

    def available(target_value):
        return cash_after(weights * target_value - current_values)

    # Solve for post-cost exposure. Keep a reserve to absorb quantity rounding error.
    investable = (brentq(available, 0.0, start_value, xtol=1e-14)
                  if available(start_value) < 0.0 else start_value)
    next_positions = weights * (investable * (1.0 - 1e-12)) / quotes
    trades = (next_positions - positions) * quotes
    remaining_cash = cash_after(trades)
    if remaining_cash < 0.0:
        raise RuntimeError("Opening rebalance exceeded available cash")
    absolute_trades = np.abs(trades)
    n_trades = int(np.count_nonzero(absolute_trades > start_value * 1e-10))
    return next_positions, remaining_cash, absolute_trades.sum() / start_value, n_trades


def simulate(open_prices, close_prices, targets, settings):
    commission = settings.commission_bps / 10_000.0
    slippage = settings.slippage_bps / 10_000.0
    if not 0 <= commission < 1 or not 0 <= slippage < 1:
        raise ValueError("Commission and slippage must each be between 0 and 10,000 bps")
    positions, cash, previous_value = np.zeros(len(open_prices.columns)), 1.0, 1.0
    start = pd.Timestamp(settings.evaluation_start)
    opens = open_prices.loc[start:]
    closes = close_prices.loc[start:]
    daily_results = []
    for date, quotes, close_quotes in zip(opens.index, opens.to_numpy(), closes.to_numpy(), strict=True):
        turnover, n_trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, quotes, targets[date], commission, slippage
            )
        end_value = cash + positions @ close_quotes
        daily_results.append((end_value / previous_value - 1.0, turnover, n_trades, cash))
        previous_value = end_value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "n_trades", "cash"])


def period_metrics(daily_results, bil_returns):
    daily_returns = daily_results["return"]
    excess = daily_returns - bil_returns.reindex(daily_returns.index)
    if len(daily_returns) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise RuntimeError("Performance period is too short or missing BIL returns")
    growth = (1 + daily_returns.to_numpy()).cumprod()
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]

    def sharpe(returns):
        volatility = returns.std(ddof=1)
        return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility) if volatility else 0.0

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(growth)) - 1),
        "ann_vol": float(daily_returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(daily_returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def score_periods(daily_results, bil_returns, split):
    return {
        "is": period_metrics(daily_results.loc[daily_results.index < split], bil_returns),
        "oos": period_metrics(daily_results.loc[split:], bil_returns),
        "full": period_metrics(daily_results, bil_returns),
    }


def main():
    settings = load_settings()
    raw_open, raw_close, distributions, fetched_at = market_bars(settings)
    open_prices, close_prices, returns = total_return_prices(raw_open, raw_close, distributions)
    split = pd.Timestamp(settings.oos_start)
    opens, closes = open_prices[settings.universe], close_prices[settings.universe]
    signal_returns = returns[settings.universe]
    bil_returns = returns[settings.risk_free]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    print("ROBUSTNESS (IS only)")
    is_dates = returns.index < split
    variants = [
        (f"HERC lookback {window}", replace(settings, lookback_sessions=window))
        for window in settings.robustness["lookback_sessions"]
    ]
    multiplier = settings.robustness["higher_cost_multiplier"]
    variants.append((f"HERC costs x{multiplier}", replace(
        settings, commission_bps=settings.commission_bps * multiplier,
        slippage_bps=settings.slippage_bps * multiplier,
    )))
    for label, variant in variants:
        targets, _ = annual_targets(signal_returns.loc[is_dates], variant, "HERC")
        daily_results = simulate(opens.loc[is_dates], closes.loc[is_dates], targets, variant)
        print(f"  {label}: {json.dumps(period_metrics(daily_results, bil_returns.loc[is_dates]), allow_nan=False)}")

    print("OFFICIAL AND FIXED COMPARISONS")
    methods = ("HERC", "HRP", "MIN_VARIANCE")
    results = {}
    min_cash = {}
    for method in methods:
        targets, cluster_counts = annual_targets(signal_returns, settings, method)
        daily_results = simulate(opens, closes, targets, settings)
        min_cash[method] = float(daily_results["cash"].min())
        results[method] = score_periods(daily_results, bil_returns, split)
        if method == "HERC":
            print(f"HERC_CLUSTER_COUNTS: {dict(sorted(cluster_counts.items()))}")

    first_day = opens.loc[settings.evaluation_start:].index[0]
    benchmark = settings.benchmark
    benchmark_daily = simulate(
        open_prices[[benchmark]], close_prices[[benchmark]], {first_day: np.ones(1)}, settings
    )
    min_cash[benchmark] = float(benchmark_daily["cash"].min())
    results[benchmark] = score_periods(benchmark_daily, bil_returns, split)

    for name, periods in results.items():
        for period, values in periods.items():
            print(f"{name} {period.upper()}: {json.dumps(values, allow_nan=False)}")

    official = results["HERC"]
    if min(official[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("The official simulation requires fills in both evaluation periods")
    print(f"MIN_CASH: {json.dumps(min_cash, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(methods) + len(variants)}")
    print("已回测，待审阅")
    result = {
        "strategy": settings.strategy,
        "data_range": {"start": first_day.date().isoformat(),
                       "end": opens.index[-1].date().isoformat()},
        **official,
        "benchmark": results[benchmark]["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""Pairwise covariance repair and long-only global minimum variance."""

import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and dividend-adjusted close"


@dataclass(frozen=True)
class Model:
    lookback: int
    min_observations: int
    recent_price_days: int
    shrinkage: float

    def validate(self):
        if not 2 <= self.min_observations <= self.lookback:
            raise ValueError("Require 2 <= min_observations <= lookback")
        if not 2 <= self.recent_price_days <= self.lookback:
            raise ValueError("Require 2 <= recent_price_days <= lookback")
        if not 0 < self.shrinkage <= 1:
            raise ValueError("Require 0 < shrinkage <= 1")


@dataclass(frozen=True)
class Execution:
    rebalance_sessions: int
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self):
        if self.rebalance_sessions < 1 or self.signal_lag_sessions < 1:
            raise ValueError("Rebalance interval and signal lag must be positive")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.rate < 1:
            raise ValueError("Execution costs must be nonnegative and below 100% combined")


def load_prices(tickers, start, end):
    key = hashlib.sha256(json.dumps([tickers, start, end]).encode()).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    snapshot = CACHE / f"adjusted_close_{key}.csv.gz"
    if snapshot.exists():
        cached = pd.read_csv(snapshot, index_col="date", parse_dates=["date"])
        fetched_at = cached.pop("fetched_at").iloc[0]
        return cached.loc[:, tickers], fetched_at

    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as session_cache:
        yf.set_tz_cache_location(session_cache)
        quotes = download_closes(tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temp:
        pending = Path(temp.name)
    try:
        quotes.assign(fetched_at=fetched_at).to_csv(pending, compression="gzip")
        pending.replace(snapshot)
    finally:
        pending.unlink(missing_ok=True)
    return quotes, fetched_at


def download_closes(tickers, start, end):
    exclusive_end = (pd.Timestamp(end) + timedelta(days=1)).date().isoformat()
    options = dict(start=start, end=exclusive_end, auto_adjust=True, keepna=True,
                   progress=False, timeout=12)
    quotes = pd.DataFrame()
    missing = tickers
    for workers in (6, False):
        batch = yf.download(missing, threads=workers, **options)
        if not batch.empty:
            close = batch["Close"].reindex(columns=missing)
            close = close.where(np.isfinite(close) & close.gt(0))
            quotes = pd.concat([quotes, close.dropna(axis="columns", how="all")], axis=1)
        missing = [ticker for ticker in tickers if ticker not in quotes]
        if not missing:
            break
    if missing:
        raise RuntimeError(f"Yahoo Finance returned no adjusted close for {', '.join(missing)}")

    quotes = quotes.loc[:, tickers].sort_index()
    quotes.index = pd.DatetimeIndex(quotes.index).tz_localize(None).normalize()
    quotes.index.name = "date"
    return quotes


def nearest_correlation(matrix):
    """Higham alternating projections with the Dykstra correction."""
    current = matrix.copy()
    correction = np.zeros_like(matrix)
    for _ in range(250):
        residual = current - correction
        eigenvalues, eigenvectors = np.linalg.eigh(residual)
        positive = (eigenvectors * np.maximum(eigenvalues, 0)) @ eigenvectors.T
        correction = positive - residual
        previous = current
        current = (positive + positive.T) / 2
        np.fill_diagonal(current, 1.0)
        scale = np.linalg.norm(current)
        if max(np.linalg.norm(current - previous), np.linalg.norm(current - positive)) <= 1e-8 * scale:
            return current
    raise RuntimeError("Nearest correlation projection did not converge")


def min_variance_weights(covariance):
    size = len(covariance)
    if size == 1:
        return np.ones(1)
    scaled = covariance / np.diag(covariance).mean()
    solution = minimize(
        lambda weights: weights @ scaled @ weights,
        np.full(size, 1.0 / size),
        jac=lambda weights: 2 * (scaled @ weights),
        method="SLSQP",
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 250},
    )
    if not solution.success:
        raise RuntimeError(f"GMV optimization failed: {solution.message}")
    weights = np.maximum(solution.x, 0.0)
    return weights / weights.sum()


def target_weights(sample, recent_quotes, model):
    eligible = (np.isfinite(sample).sum(axis=0) >= model.min_observations) & recent_quotes.all(axis=0)
    columns = np.flatnonzero(eligible)
    subset = sample[:, columns]
    volatility = np.nanstd(subset, axis=0)
    varying = volatility > 1e-8
    columns, subset, volatility = columns[varying], subset[:, varying], volatility[varying]

    weights = np.zeros(sample.shape[1])
    equal_weights = weights.copy()
    if not len(columns):
        return weights, equal_weights

    # Paper equations (1)–(5): standardize each marginal over its full observed history.
    mask = np.isfinite(subset).astype(float)
    standardized = np.nan_to_num((subset - np.nanmean(subset, axis=0)) / volatility)
    overlap = mask.T @ mask
    products = standardized.T @ standardized
    pairwise = np.divide(products, overlap, out=np.zeros_like(products), where=overlap > 0)
    np.fill_diagonal(pairwise, 1.0)
    correlation = (1.0 - model.shrinkage) * nearest_correlation(pairwise)
    correlation += model.shrinkage * np.eye(len(columns))
    covariance = correlation * np.outer(volatility, volatility)

    weights[columns] = min_variance_weights(covariance)
    equal_weights[columns] = 1.0 / len(columns)
    return weights, equal_weights


def build_targets(prices, first, last, model, execution):
    raw_returns = prices.pct_change(fill_method=None).to_numpy()
    quotes = prices.notna().to_numpy()
    if first - execution.signal_lag_sessions < model.lookback:
        raise ValueError(f"Insufficient warm-up for lookback {model.lookback}; download earlier prices")
    strategy_targets, benchmark_targets = {}, {}
    for row in range(first, last + 1, execution.rebalance_sessions):
        stop = row - execution.signal_lag_sessions + 1
        sample = raw_returns[stop - model.lookback:stop]
        recent = quotes[stop - model.recent_price_days:stop]
        strategy_targets[row], benchmark_targets[row] = target_weights(sample, recent, model)
    return strategy_targets, benchmark_targets


def execute_rebalance(weights, target, quoted, rate):
    # Freeze unquoted positions. Unfilled target allocations stay in cash.
    available = max(0.0, 1.0 - weights[~quoted].sum())
    if available <= 1e-14 or not quoted.any():
        return weights, 0.0, 0, 1.0
    current = weights[quoted]
    desired = target[quoted]

    def gross_traded(budget):
        return np.abs(budget * desired - current).sum()

    # Solve for free capital after fees so the rebalance is self-financing.
    budget = brentq(lambda value: value + rate * gross_traded(value) - available,
                    0.0, available, xtol=1e-14)
    updated = weights.copy()
    updated[quoted] = budget * desired
    changes = np.abs(updated[quoted] - current)
    turnover = float(changes.sum())
    trade_count = int(np.count_nonzero(changes > 1e-10))
    cost_factor = 1.0 - rate * turnover
    return updated / cost_factor, turnover, trade_count, cost_factor


def simulate(prices, first, last, targets, execution):
    # Stale marks never enter signal returns and do not permit execution.
    marked_returns = prices.ffill().pct_change(fill_method=None).fillna(0.0).to_numpy()
    quotes = prices.notna().to_numpy()
    weights = np.zeros(prices.shape[1])
    daily_results = []
    for row in range(first, last + 1):
        gross_moves = 1.0 + marked_returns[row]
        growth = 1.0 + weights @ marked_returns[row]
        weights = weights * gross_moves / growth
        turnover, n_trades = 0.0, 0
        if row in targets:
            weights, turnover, n_trades, cost_factor = execute_rebalance(
                weights, targets[row], quotes[row], execution.rate
            )
            growth *= cost_factor
        daily_results.append((growth - 1.0, turnover, n_trades))
    return pd.DataFrame(daily_results, index=prices.index[first:last + 1],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    cumulative_growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR

    def sharpe(values):
        vol = values.std(ddof=1)
        return float(np.sqrt(SESSIONS_PER_YEAR) * values.mean() / vol) if vol > 0 else None

    return {
        "cagr": float(cumulative_growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((cumulative_growth / np.maximum.accumulate(cumulative_growth) - 1.0).min()),
        "total_return": float(cumulative_growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    dates = config["dates"]
    download_start, start, is_end, end = map(pd.Timestamp, (dates["download_start"], dates["start"],
                                                           dates["is_end"], dates["end"]))
    if not download_start < start < is_end < end:
        raise ValueError("Require download_start < start < is_end < end")
    universe = config["universe"]
    reference = config["risk_free_ticker"]
    tickers = [*universe, reference]
    if not universe or len(tickers) != len(set(tickers)):
        raise ValueError("The stock universe and cash reference must contain distinct tickers")

    robustness = config["robustness"]
    alternatives = [(f"lookback_{days}", replace(model, lookback=days), execution)
                    for days in robustness["lookbacks"]]
    alternatives.extend((f"shrinkage_{value}", replace(model, shrinkage=value), execution)
                        for value in robustness["shrinkages"])
    alternatives.append(("higher_slippage", model,
                         replace(execution, slippage_bps=robustness["higher_slippage_bps"])))
    model.validate()
    execution.validate()
    for _, alternative_model, alternative_execution in alternatives:
        alternative_model.validate()
        alternative_execution.validate()

    all_prices, fetched_at = load_prices(tickers, download_start.date().isoformat(), end.date().isoformat())
    reference_prices = all_prices[reference].dropna()
    if reference_prices.empty:
        raise RuntimeError(f"Missing reference prices for {reference}")
    calendar = reference_prices.index
    missing_sessions = all_prices.loc[calendar[0]:end, universe].dropna(how="all").index.difference(calendar)
    if len(missing_sessions) or end - calendar[-1] > pd.Timedelta(days=7):
        raise RuntimeError(f"Incomplete {reference} calendar for the requested period")
    prices = all_prices.loc[calendar, universe]
    risk_free = reference_prices.pct_change(fill_method=None)
    first = int(prices.index.searchsorted(start))
    end_is = int(prices.index.searchsorted(is_end, side="right")) - 1
    last = int(prices.index.searchsorted(end, side="right")) - 1
    if first == 0 or end_is - first < 1 or last - end_is < 2:
        raise RuntimeError("Insufficient prices to report both IS and OOS metrics")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"BENCHMARK: equal weight on the same eligible stocks; excess Sharpe proxy: {reference}")
    print("ROBUSTNESS (IS only; fixed official config)")
    is_prices = prices.iloc[:end_is + 1]
    for label, alternative_model, alternative_execution in alternatives:
        targets, _ = build_targets(is_prices, first, end_is, alternative_model, alternative_execution)
        daily = simulate(is_prices, first, end_is, targets, alternative_execution)
        print(f"  {label}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}")

    targets, equal_targets = build_targets(prices, first, last, model, execution)
    official = split_metrics(simulate(prices, first, last, targets, execution), risk_free, is_end)
    benchmark = split_metrics(simulate(prices, first, last, equal_targets, execution), risk_free, is_end)
    for name, result in (("STRATEGY", official), ("EQUAL_WEIGHT", benchmark)):
        for period, values in result.items():
            print(f"{name} {period.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": prices.index[first].date().isoformat(),
                       "end": prices.index[last].date().isoformat()},
        **official,
        "benchmark": {"name": "equal_weight_same_eligible_stocks", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

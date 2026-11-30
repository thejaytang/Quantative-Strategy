import gzip
import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from curl_cffi.requests import Session
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Adj Close", "Close", "Volume")
SESSIONS_PER_YEAR = 252
WEIGHT_TOL = 1e-8


@dataclass(frozen=True)
class Parameters:
    lookback: int
    tail_fraction: float
    diagonal_shrinkage: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.lookback < 2 or not 0 <= self.tail_fraction < 0.5:
            raise ValueError("Invalid covariance lookback or clipping fraction")
        if not 0 < self.diagonal_shrinkage <= 1:
            raise ValueError("Diagonal shrinkage must be in (0, 1]")
        if self.cost_bps < 0 or self.slippage_bps < 0 or not self.friction < 1:
            raise ValueError("Invalid cost or slippage")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Rebalance:
    weights: np.ndarray
    concentration: float = np.nan
    fitted_condition: float = np.nan
    projected_disagreement: float = np.nan


def download_prices(symbols, start, end):
    def fetch(batch, session):
        data = yf.download(
            batch, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=False, ignore_tz=True, multi_level_index=True,
            progress=False, threads=8, timeout=12, session=session,
        )
        columns = pd.MultiIndex.from_product([FIELDS, batch])
        return data.reindex(columns=columns)

    def missing_recent(data):
        adj = data["Adj Close"]
        return [symbol for symbol in symbols if adj[symbol].last_valid_index() != adj.index.max()]

    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as tmp:
        yf.set_tz_cache_location(tmp)
        with Session(impersonate="chrome", timeout=15) as session:
            data = fetch(symbols, session)
            missing = missing_recent(data)
            if missing:
                data = fetch(missing, session).combine_first(data).reindex(columns=data.columns)

    missing = missing_recent(data)
    if data.empty or missing:
        raise RuntimeError(f"Incomplete Yahoo Finance downloads for {missing or list(symbols)}")
    if data.index.min() - start > pd.Timedelta(days=7) or end - data.index.max() > pd.Timedelta(days=7):
        raise RuntimeError("Yahoo Finance data does not cover the requested date range")
    return data.sort_index()


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(repr((symbols, str(start), str(end), FIELDS)).encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_daily_{cache_key}.csv.gz"
    if path.is_file():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            data = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
        return data, fetched_at

    data = download_prices(symbols, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at + "\n")
            data.to_csv(stream)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return data, fetched_at


def long_only_weights(covariance):
    dimension = len(covariance)
    scaled = covariance / np.trace(covariance) * dimension
    ones = np.ones(dimension)
    result = minimize(
        lambda w: 0.5 * w @ scaled @ w,
        ones / dimension,
        jac=lambda w: scaled @ w,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: ones},
        bounds=[(0, 1)] * dimension,
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 250},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.where(result.x > WEIGHT_TOL, result.x, 0)
    return weights / weights.sum()


def fit_rebalance(window, params):
    raw_covariance = np.cov(window, rowvar=False)
    covariance = raw_covariance.copy()
    if params.tail_fraction:
        low, high = np.quantile(window, [params.tail_fraction, 1 - params.tail_fraction], axis=0)
        covariance = np.cov(np.clip(window, low, high), rowvar=False)
    fitted = (1 - params.diagonal_shrinkage) * covariance
    fitted += params.diagonal_shrinkage * np.diag(np.diag(covariance))
    weights = long_only_weights(fitted)
    support = weights > 0
    difference = ((raw_covariance - fitted) @ weights)[support]
    variance = weights @ fitted @ weights
    return Rebalance(
        weights, float(weights @ weights), float(np.linalg.cond(fitted)),
        float(np.linalg.norm(difference - difference.mean()) / np.sqrt(support.sum()) / variance),
    )


def build_rebalances(prices, dollar_volume, start, lag, pool_size, liquidity_lookback, params):
    index = prices.index
    months = index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    daily_moves = prices.pct_change(fill_method=None).to_numpy()
    dollar_volume = dollar_volume.to_numpy()
    rebalances = {}
    for current in month_ends:
        due = current + lag
        if due >= len(index) or index[due] < start:
            continue
        if current < max(params.lookback, liquidity_lookback - 1):
            raise ValueError(f"Insufficient warm-up before signal on {index[current].date()}")

        window = daily_moves[current - params.lookback + 1:current + 1]
        volumes = dollar_volume[current - liquidity_lookback + 1:current + 1]
        complete = np.isfinite(window).all(axis=0) & (np.ptp(window, axis=0) > 0)
        complete &= np.isfinite(volumes).all(axis=0) & (volumes > 0).all(axis=0)
        eligible = np.flatnonzero(complete)
        if eligible.size < pool_size:
            raise RuntimeError(f"Only {eligible.size} eligible stocks on {index[current].date()}")
        liquidity = np.median(volumes[:, eligible], axis=0)
        chosen = eligible[np.argsort(-liquidity, kind="stable")[:pool_size]]

        fitted = fit_rebalance(window[:, chosen], params)
        weights = np.zeros(prices.shape[1])
        weights[chosen] = fitted.weights
        rebalances[index[due]] = replace(fitted, weights=weights)
    if not rebalances:
        raise RuntimeError("No scheduled rebalances in the requested period")
    return rebalances


def execute(drifted, target, friction):
    def cost_equation(fraction):
        return fraction + friction * np.abs(fraction * target - drifted).sum() - 1

    # The target weights apply to the value remaining after both execution charges.
    fraction = brentq(cost_equation, 0, 1) if friction else 1.0
    changed = np.abs(fraction * target - drifted)
    return fraction, changed.sum(), np.count_nonzero(changed > WEIGHT_TOL)


def simulate(prices, start, rebalances, friction):
    observed = prices.loc[start:]
    daily_moves = prices.ffill().pct_change(fill_method=None).loc[start:].fillna(0).to_numpy()
    weights = np.zeros(prices.shape[1])
    executed = []
    pending = None
    stats = []
    for date, move, quoted in zip(observed.index, daily_moves, observed.notna().to_numpy()):
        pretrade_growth = 1 + weights @ move
        drifted = weights * (1 + move) / pretrade_growth
        pending = rebalances.get(date, pending)
        fraction, turnover, trades = 1.0, 0.0, 0
        weights = drifted
        # A missing close permits carrying the previous mark but cannot fill a rebalance.
        if pending is not None and quoted[(drifted > 0) | (pending.weights > 0)].all():
            fraction, turnover, trades = execute(drifted, pending.weights, friction)
            weights = pending.weights
            executed.append((date, pending))
            pending = None
        stats.append((pretrade_growth * fraction - 1, turnover, trades))
    if not executed:
        raise RuntimeError("No rebalances executed in the requested period")
    return pd.DataFrame(stats, index=observed.index, columns=["return", "turnover", "n_trades"]), executed


def metrics(daily_results, reference):
    daily_returns = daily_results["return"]
    growth = (1 + daily_returns).cumprod().to_numpy()
    years = len(growth) / SESSIONS_PER_YEAR
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    volatility = daily_returns.std(ddof=1)
    excess = daily_returns - reference.loc[daily_results.index]
    excess_volatility = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(daily_returns.mean() / volatility * scale) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, reference, oos_start):
    is_date = daily_results.index < oos_start
    if is_date.sum() < 2 or (~is_date).sum() < 2:
        raise ValueError("IS and OOS each require at least two sessions")
    return {
        "is": metrics(daily_results.loc[is_date], reference),
        "oos": metrics(daily_results.loc[~is_date], reference),
        "full": metrics(daily_results, reference),
    }


def report(label, payload):
    print(f"{label}: {json.dumps(payload, allow_nan=False)}", flush=True)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    dates = config["dates"]
    data_start, start, oos_start, end = (
        pd.Timestamp(dates[key]) for key in ("data_start", "backtest_start", "oos_start", "end")
    )
    if not data_start < start < oos_start <= end:
        raise ValueError("Invalid data and backtest dates")
    lag = config["execution"]["lag_sessions"]
    if lag < 1 or config["execution"]["rebalance"] != "month_end":
        raise ValueError("Execution requires month-end signals and a positive session lag")

    universe = config["universe"]
    tickers = sorted(universe["tickers"].split())
    benchmark, risk_free = universe["benchmark"], universe["risk_free"]
    pool_size, liquidity_lookback = universe["size"], universe["liquidity_lookback"]
    symbols = sorted([*tickers, benchmark, risk_free])
    if len(set(symbols)) != len(symbols) or not 2 <= pool_size <= len(tickers) or liquidity_lookback < 1:
        raise ValueError("Invalid universe or liquidity settings")

    official = Parameters(**config["parameters"])
    variants = [
        (kind, label, replace(official, **overrides))
        for kind, cases in config["robustness"].items()
        for label, overrides in cases.items()
    ]
    combos = {official, *(params for _, _, params in variants)}
    if len(combos) != len(variants) + 1:
        raise ValueError("Robustness cases must be distinct from each other and the official settings")

    data, fetched_at = load_prices(symbols, data_start, end)
    adjusted = data["Adj Close"].where(lambda frame: np.isfinite(frame) & (frame > 0))
    if adjusted[benchmark].isna().any():
        raise RuntimeError(f"Missing {benchmark} session prices")
    prices = adjusted[tickers]
    dollar_volume = data["Close"][tickers] * data["Volume"][tickers]
    reference = adjusted[risk_free].pct_change(fill_method=None)
    if reference.loc[start:].isna().any():
        raise RuntimeError(f"Missing {risk_free} daily returns in the backtest period")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance Adj Close total-return (splits and distributions)", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    is_prices = prices.loc[prices.index < oos_start]
    is_volume = dollar_volume.loc[is_prices.index]
    for kind, label, params in variants:
        plans = build_rebalances(is_prices, is_volume, start, lag, pool_size, liquidity_lookback, params)
        trial, _ = simulate(is_prices, start, plans, params.friction)
        report(f"{kind} {label}", metrics(trial, reference.loc[is_prices.index]))

    plans = build_rebalances(prices, dollar_volume, start, lag, pool_size, liquidity_lookback, official)
    daily_results, executed = simulate(prices, start, plans, official.friction)
    benchmark_plans = {min(plans): Rebalance(np.ones(1))}
    benchmark_results, _ = simulate(adjusted[[benchmark]], start, benchmark_plans, official.friction)
    print(f"PARAM_COMBOS_TRIED: {len(combos)}", flush=True)

    official_metrics = period_metrics(daily_results, reference, oos_start)
    benchmark_metrics = period_metrics(benchmark_results, reference, oos_start)
    for period, values in official_metrics.items():
        report(f"OFFICIAL {period.upper()}", values)
        report(f"BENCHMARK {benchmark} {period.upper()}", benchmark_metrics[period])
    report("DECISION_DIAGNOSTICS full", {
        "executed_rebalances": len(executed),
        "median_weight_concentration": float(np.median([plan.concentration for _, plan in executed])),
        "median_fitted_condition": float(np.median([plan.fitted_condition for _, plan in executed])),
        "median_projected_disagreement": float(np.median([plan.projected_disagreement for _, plan in executed])),
    })
    report("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official_metrics,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    })


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        with threadpool_limits(limits=1, user_api="blas"):
            main()
    finally:
        signal.alarm(0)

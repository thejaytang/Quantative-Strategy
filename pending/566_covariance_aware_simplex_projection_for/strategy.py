import hashlib
import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import Bounds, LinearConstraint, brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10
EIGENVALUE_FLOOR = 1e-8


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    cardinality: int
    min_weight: float
    max_weight: float
    covariance_shrinkage: float
    projection: str

    def check(self, universe_size):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("The lookback must contain at least two sessions.")
        if type(self.cardinality) is not int or not 1 <= self.cardinality <= universe_size:
            raise ValueError("Cardinality must be an integer within the universe size.")
        if not 0 < self.min_weight <= 1 / self.cardinality <= self.max_weight <= 1:
            raise ValueError("The weight bounds must allow a fully invested portfolio.")
        if not 0 <= self.covariance_shrinkage < 1:
            raise ValueError("Covariance shrinkage must be in [0, 1).")
        if self.projection not in {"covariance", "euclidean"}:
            raise ValueError("Unknown simplex projection metric.")


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    query = {
        "symbols": sorted(symbols),
        "start": start.date().isoformat(),
        "end": (end + pd.Timedelta(days=1)).date().isoformat(),
        "auto_adjust": True,
        "interval": "1d",
    }
    key = hashlib.sha256(json.dumps(query, sort_keys=True).encode()).hexdigest()[:16]
    path = CACHE / f"prices_{key}.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip().removeprefix("# ")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
        return prices[symbols], fetched_at

    prices = pd.DataFrame(columns=symbols, dtype=float)
    missing = symbols
    with TemporaryDirectory(dir=CACHE) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        for _ in range(2):
            bars = yf.download(
                missing, start=query["start"], end=query["end"], interval=query["interval"],
                auto_adjust=query["auto_adjust"], progress=False, threads=8, timeout=12,
            )
            if bars is not None and not bars.empty:
                closes = bars["Close"].reindex(columns=missing)
                closes.index = pd.DatetimeIndex(closes.index).tz_localize(None).normalize()
                prices = prices.combine_first(closes)
            missing = prices.columns[prices.isna().all()].tolist()
            if not missing:
                break
    if missing:
        raise RuntimeError(f"Yahoo Finance returned no prices for {', '.join(missing)}.")

    prices = prices.loc[start:end, symbols].rename_axis("Date")
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as destination:
        temp_path = Path(destination.name)
        try:
            destination.write(f"# {fetched_at}\n")
            prices.to_csv(destination)
            destination.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def project(anchor, matrix, lower, upper):
    count = len(anchor)
    equal = np.full(count, 1.0 / count)
    if equal[0] in (lower, upper):
        return equal

    def objective(weights):
        change = weights - anchor
        return 0.5 * (change @ matrix @ change)

    result = minimize(
        objective, equal, method="SLSQP", jac=lambda weights: matrix @ (weights - anchor),
        bounds=Bounds(np.full(count, lower), np.full(count, upper)),
        constraints=LinearConstraint(np.ones((1, count)), 1.0, 1.0),
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = result.x
    if (not result.success or abs(weights.sum() - 1) > 1e-9
            or (weights < lower - 1e-9).any() or (weights > upper + 1e-9).any()):
        raise RuntimeError(f"Constrained projection failed: {result.message}")
    return weights


def target_weights(window, params):
    active = np.flatnonzero(np.isfinite(window).all(axis=0))
    active = active[window[:, active].std(axis=0, ddof=1) > 0]
    if len(active) < params.cardinality:
        raise ValueError(f"Only {len(active)} assets have complete, nonconstant lookbacks.")

    covariance = np.atleast_2d(np.cov(window[:, active], rowvar=False, ddof=1))
    identity = np.eye(len(active))
    shrinkage = params.covariance_shrinkage
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(covariance).mean() * identity
    anchor = np.full(len(active), 1.0 / len(active))
    scores = np.abs(anchor) / np.sqrt(np.diag(covariance))
    selected = np.argsort(-scores, kind="stable")[:params.cardinality]

    matrix = np.eye(params.cardinality)
    if params.projection == "covariance":
        submatrix = covariance[np.ix_(selected, selected)]
        floor_shift = max(0.0, EIGENVALUE_FLOOR - np.linalg.eigvalsh(submatrix)[0])
        submatrix += floor_shift * matrix
        matrix = submatrix / np.diag(submatrix).max()
    weights = np.zeros(window.shape[1])
    weights[active[selected]] = project(anchor[selected], matrix, params.min_weight, params.max_weight)
    return weights


def build_targets(history, start, lag, params):
    dates = history.index
    returns = history.to_numpy()
    targets = {}
    for signal_row in np.flatnonzero(dates[:-1].month != dates[1:].month):
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        left = signal_row + 1 - params.lookback_sessions
        if left < 0:
            raise ValueError(f"Insufficient warmup before {dates[signal_row]:%Y-%m-%d}.")
        try:
            targets[dates[fill_row]] = target_weights(returns[left:signal_row + 1], params)
        except (ValueError, RuntimeError) as exc:
            raise RuntimeError(f"Signal {dates[signal_row]:%Y-%m-%d}: {exc}") from exc
    if not targets:
        raise ValueError("The evaluation interval contains no scheduled fills.")
    return targets


def simulate(prices, returns, targets, fee_rate):
    positions = np.zeros(returns.shape[1])
    daily_results = []
    close_values = prices.to_numpy()
    for row, (date, changes) in enumerate(zip(returns.index, returns.to_numpy(), strict=True)):
        exposed = positions > 0
        if not np.isfinite(changes[exposed]).all():
            raise RuntimeError(f"Missing close-to-close return for an open position on {date:%Y-%m-%d}.")
        gross = 1.0 + positions[exposed] @ changes[exposed]
        positions[exposed] *= 1.0 + changes[exposed]
        positions /= gross
        turnover = 0.0
        trades = 0
        post_fee = 1.0
        if date in targets:
            target = targets[date]
            if not np.isfinite(close_values[row, target > 0]).all():
                raise RuntimeError(f"Missing execution close on {date:%Y-%m-%d}.")

            def funding_gap(value):
                return value + fee_rate * np.abs(value * target - positions).sum() - 1.0

            # Express both trades and fees as fractions of value before the fill.
            post_fee = brentq(funding_gap, 0.0, 1.0, xtol=1e-14)
            changes_in_weight = np.abs(post_fee * target - positions)
            turnover = float(changes_in_weight.sum())
            trades = int(np.count_nonzero(changes_in_weight > TRADE_TOLERANCE))
            positions = target.copy()
        daily_results.append((gross * post_fee - 1.0, turnover, trades))

    return pd.DataFrame(daily_results, index=returns.index, columns=["return", "turnover", "trades"])


def metrics(daily, risk_free):
    returns = daily["return"]
    excess = returns - risk_free.loc[returns.index]
    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annual_scale = SESSIONS_PER_YEAR / len(returns)
    cutoff = 1e-15
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** annual_scale - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / vol) if vol > cutoff else None,
        "sharpe_excess": (
            float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_vol) if excess_vol > cutoff else None
        ),
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1).min()),
        "total_return": float(path[-1] - 1),
        "turnover": float(daily["turnover"].sum() * annual_scale),
        "n_trades": int(daily["trades"].sum()),
    }


def period_metrics(daily, risk_free, is_end):
    return {
        "is": metrics(daily.loc[:is_end], risk_free),
        "oos": metrics(daily.loc[daily.index > is_end], risk_free),
        "full": metrics(daily, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_symbol = config["risk_free"]
    symbols = [*universe, benchmark, risk_free_symbol]
    if len(set(symbols)) != len(symbols) or any(not re.fullmatch(r"[A-Z]{1,5}(?:-[A-Z])?", s) for s in symbols):
        raise ValueError("Use distinct U.S. stock and ETF symbols.")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    lag = config["execution_lag_sessions"]
    if not data_start < start <= is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Use chronological dates and a positive integer execution lag.")
    cost, slippage = (float(config[key]) for key in ("cost_bps", "slippage_bps"))
    fee_rate = (cost + slippage) / 10_000
    if not (cost >= 0 and slippage >= 0 and fee_rate < 1):
        raise ValueError("Costs and slippage must be nonnegative and sum to less than 10000 bps.")

    official = Parameters(**config["parameters"])
    alternatives = [(overrides, replace(official, **overrides)) for overrides in config["robustness"]]
    cases = {official, *(case for _, case in alternatives)}
    if len(cases) != 1 + len(alternatives):
        raise ValueError("Use distinct parameter combinations.")
    for case in cases:
        case.check(len(universe))

    prices, fetched_at = load_prices(symbols, data_start, end)
    prices = prices.where(np.isfinite(prices) & (prices > 0))
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing or prices[benchmark].isna().any():
        raise ValueError("The price calendar has duplicate, unordered, or missing benchmark closes.")

    returns = prices.pct_change(fill_method=None).iloc[1:]
    sample = returns.loc[start:end]
    if len(sample.loc[:is_end]) < 2 or len(sample.loc[sample.index > is_end]) < 2:
        raise ValueError("Both evaluation periods must contain at least two sessions.")
    if sample.index[-1] < end - pd.Timedelta(days=3):
        raise ValueError("The price history ends before the requested sample is covered.")
    risk_free = sample[risk_free_symbol]
    if not np.isfinite(risk_free).all():
        raise ValueError(f"Missing {risk_free_symbol} returns in the evaluation interval.")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes (splits and distributions)")
    print(f"RISK_FREE_PROXY: {risk_free_symbol} adjusted close-to-close returns")

    stock_history = returns[universe]
    stock_sample = sample[universe]
    stock_prices = prices.loc[stock_sample.index, universe]
    print("ROBUSTNESS (IS only)")
    is_history = stock_history.loc[:is_end]
    is_risk_free = risk_free.loc[:is_end]
    for overrides, case in alternatives:
        targets = build_targets(is_history, start, lag, case)
        trial = simulate(stock_prices.loc[:is_end], stock_sample.loc[:is_end], targets, fee_rate)
        print(json.dumps({"override": overrides, "is": metrics(trial, is_risk_free)}, allow_nan=False))

    targets = build_targets(stock_history, start, lag, official)
    daily = simulate(stock_prices, stock_sample, targets, fee_rate)
    benchmark_targets = {next(iter(targets)): np.ones(1)}
    benchmark_daily = simulate(prices.loc[sample.index, [benchmark]], sample[[benchmark]], benchmark_targets, fee_rate)
    results = period_metrics(daily, risk_free, is_end)
    benchmark_results = period_metrics(benchmark_daily, risk_free, is_end)
    for label, values in results.items():
        print(f"{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK: {benchmark} buy and hold from the first official fill")
    for label, values in benchmark_results.items():
        print(f"BENCHMARK_{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": sample.index[0].date().isoformat(), "end": sample.index[-1].date().isoformat()},
        **results,
        "benchmark": {"name": f"{benchmark} buy and hold", **benchmark_results},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

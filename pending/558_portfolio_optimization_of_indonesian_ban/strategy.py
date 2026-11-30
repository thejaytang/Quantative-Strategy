import hashlib
import json
import signal
import sys
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from numpy.lib.stride_tricks import sliding_window_view


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    window_sessions: int
    risk_aversion: float
    execution_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        for value in (self.lookback_sessions, self.window_sessions, self.execution_lag_sessions):
            if type(value) is not int:
                raise ValueError("Lookback, window and execution lag must be integer session counts")
        if not 2 <= self.window_sessions < self.lookback_sessions:
            raise ValueError("Window must be at least two sessions and shorter than lookback")
        if self.execution_lag_sessions < 1:
            raise ValueError("Execution lag must be at least one session")
        if not np.isfinite(self.risk_aversion) or self.risk_aversion <= 0:
            raise ValueError("Risk aversion must be positive and finite")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Costs and slippage must be nonnegative and sum to less than 10000 bps")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, tickers, start, end):
    dates = prices.index
    if not isinstance(dates, pd.DatetimeIndex) or not dates.is_monotonic_increasing or not dates.is_unique:
        raise ValueError("Expected unique daily timestamps in chronological order")
    if prices.empty or dates[0] != start or dates[-1] != end:
        raise ValueError("Price data must cover both configured session endpoints")
    if list(prices.columns) != tickers:
        raise ValueError("Price data has an unexpected ticker set")
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        bad = ~np.isfinite(values) | (values <= 0)
        row, col = np.argwhere(bad)[0]
        raise ValueError(f"Missing or invalid adjusted close for {tickers[col]} on {dates[row].date()}")


def load_prices(tickers, start, end):
    key = repr(("yf-adjusted-daily-v1", tickers, start.date(), end.date()))
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    cache_file = CACHE / f"prices_{digest}.csv"
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            if datetime.fromisoformat(fetched_at).utcoffset() is None:
                raise ValueError("Cached download time must include its UTC offset")
            prices = pd.read_csv(source, index_col="date", parse_dates=["date"])
        check_prices(prices, tickers, start, end)
        return prices, fetched_at

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE) as work_dir:
        # Keep yfinance's temporary session files out of the persistent price cache.
        yf.set_tz_cache_location(str(Path(work_dir) / "yfinance"))
        raw = yf.download(
            tickers, start=start.date().isoformat(), end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=True, ignore_tz=True, progress=False, threads=False, timeout=10,
        )
        if raw.empty or "Close" not in raw.columns.get_level_values(0):
            raise RuntimeError("Yahoo Finance returned no adjusted closes")
        prices = raw["Close"].reindex(columns=tickers).rename_axis("date")
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        check_prices(prices, tickers, start, end)
        pending = Path(work_dir) / cache_file.name
        with pending.open("w", encoding="utf-8") as target:
            target.write(fetched_at + "\n")
            prices.to_csv(target)
        pending.replace(cache_file)
    return prices, fetched_at


def worst_case_inputs(history, window_sessions):
    windows = sliding_window_view(history, window_sessions, axis=0)
    window_means = windows.mean(axis=-1)
    centered = windows - window_means[:, :, None]
    window_covariances = (centered @ centered.swapaxes(1, 2)) / window_sessions
    return window_means.min(axis=0), window_covariances.max(axis=0)


def optimize_weights(history, spec):
    lower_mean, upper_covariance = worst_case_inputs(history, spec.window_sessions)
    # Long-only weights make the lower mean and upper covariance entries the worst case.
    # Scaling the objective improves conditioning without changing the optimizer.
    linear = -10_000 * lower_mean
    quadratic = 10_000 * spec.risk_aversion * upper_covariance
    n_assets = history.shape[1]
    best_weights = None
    best_value = np.inf
    # Entrywise maxima can be indefinite. A simplex minimum is stationary on its face.
    # A singular face with a flat minimizing direction has an equivalent point on its boundary.
    for size in range(1, n_assets + 1):
        for face in combinations(range(n_assets), size):
            columns = list(face)
            face_quadratic = quadratic[np.ix_(columns, columns)]
            face_linear = linear[columns]
            system = np.ones((size + 1, size + 1))
            system[:size, :size] = face_quadratic
            system[-1, -1] = 0
            try:
                weights = np.linalg.solve(system, np.r_[-face_linear, 1.0])[:-1]
            except np.linalg.LinAlgError:
                continue
            if not np.isfinite(weights).all() or (weights < -1e-10).any():
                continue
            weights = weights.clip(min=0)
            weights /= weights.sum()
            value = 0.5 * weights @ face_quadratic @ weights + face_linear @ weights
            if value < best_value:
                best_value = value
                best_weights = np.zeros(n_assets)
                best_weights[columns] = weights
    if best_weights is None:
        raise RuntimeError("No feasible portfolio weights")
    return best_weights


def execution_plan(asset_returns, start, spec):
    months = asset_returns.index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    executions = month_ends + spec.execution_lag_sessions
    first_session = asset_returns.index.searchsorted(start)
    usable = (first_session <= executions) & (executions < len(asset_returns))
    if not usable.any():
        raise ValueError("No monthly executions in the evaluation sample")
    if month_ends[usable][0] + 1 < spec.lookback_sessions:
        raise ValueError("The first signal has fewer past returns than the configured lookback")
    return zip(month_ends[usable], executions[usable] - first_session)


def rebalance(positions, target, friction):
    """Solve for post-cost capital as a fraction of the value before costs."""
    fraction = 1.0
    if friction:
        low, high = 0.0, 1.0
        for _ in range(45):
            fraction = (low + high) / 2
            traded = np.abs(fraction * target - positions).sum()
            if fraction + friction * traded > 1.0:
                high = fraction
            else:
                low = fraction
        fraction = (low + high) / 2
    return fraction, np.abs(fraction * target - positions)


def simulate(asset_returns, start, targets, friction):
    positions = np.zeros(asset_returns.shape[1])
    daily_records = []
    evaluation = asset_returns.loc[start:]
    for row, asset_move in enumerate(evaluation.to_numpy()):
        gross = 1.0 + positions @ asset_move
        positions = positions * (1.0 + asset_move) / gross
        turnover = 0.0
        n_trades = 0
        if row in targets:
            target = targets[row]
            net_fraction, traded = rebalance(positions, target, friction)
            gross *= net_fraction
            turnover = traded.sum()
            n_trades = int(np.count_nonzero(traded > 1e-10))
            positions = target
        daily_records.append((gross - 1.0, turnover, n_trades))
    return pd.DataFrame(daily_records, index=evaluation.index, columns=["return", "turnover", "n_trades"])


def run_strategy(asset_returns, start, spec):
    past_returns = asset_returns.to_numpy()
    targets = {}
    for signal_row, execution_row in execution_plan(asset_returns, start, spec):
        stop = signal_row + 1
        history = past_returns[stop - spec.lookback_sessions:stop]
        targets[execution_row] = optimize_weights(history, spec)
    return simulate(asset_returns, start, targets, spec.friction), targets


def annualized_sharpe(returns):
    volatility = returns.std(ddof=1)
    if volatility == 0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility)


def metrics(daily_results, bil_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period requires at least two sessions")
    excess = returns - bil_returns.loc[daily_results.index].to_numpy()
    curve = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(curve[-1] ** annualizer - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(excess),
        "max_drawdown": float((curve / np.maximum.accumulate(curve) - 1.0).min()),
        "total_return": float(curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def emit(label, data):
    print(f"{label}: {json.dumps(data, allow_nan=False)}", flush=True)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    if risk_free_ticker != "BIL":
        raise ValueError("The risk-free return proxy must be BIL")
    if not 2 <= len(universe) <= 8 or len(set(universe)) != len(universe) or risk_free_ticker in universe:
        raise ValueError("Choose two to eight distinct stocks, with BIL reserved for excess returns")
    if any(not ticker.isascii() or not ticker.isalpha() or not ticker.isupper() for ticker in universe):
        raise ValueError("Use plain uppercase U.S. stock ticker symbols")
    data_start = pd.Timestamp(config["data_start"])
    start = pd.Timestamp(config["backtest_start"])
    split = pd.Timestamp(config["is_end"])
    end = pd.Timestamp(config["backtest_end"])
    if not data_start < start < split < end:
        raise ValueError("Check the chronology of warmup, backtest and split dates")

    official = Specification(**{key: config[key] for key in Specification.__dataclass_fields__})
    sensitivity = config["robustness"]
    alternatives = [
        replace(official, **{key: value})
        for key in ("window_sessions", "risk_aversion")
        for value in sensitivity[key]
    ]
    alternatives.append(replace(official, **sensitivity["higher_friction"]))
    if len(set([official, *alternatives])) != len(alternatives) + 1:
        raise ValueError("Each robustness case must be distinct from the official and other cases")

    prices, fetched_at = load_prices([*universe, risk_free_ticker], data_start, end)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    asset_returns, bil_returns = returns[universe], returns[risk_free_ticker]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and dividend-adjusted closes")
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")

    emit("OFFICIAL_PARAMETERS", asdict(official))
    print("ROBUSTNESS (IS only)")
    for alternative in alternatives:
        daily_results, _ = run_strategy(asset_returns.loc[:split], start, alternative)
        emit("IS_CASE", {"parameters": asdict(alternative), "metrics": metrics(daily_results, bil_returns.loc[:split])})

    daily_results, targets = run_strategy(asset_returns, start, official)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(targets, equal_weights)
    benchmark = simulate(asset_returns, start, benchmark_targets, official.friction)
    is_mask = daily_results.index <= split
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        "is": metrics(daily_results.loc[is_mask], bil_returns),
        "oos": metrics(daily_results.loc[~is_mask], bil_returns),
        "full": metrics(daily_results, bil_returns),
        "benchmark": metrics(benchmark, bil_returns),
    }
    print("OFFICIAL RESULTS")
    emit("IS", results["is"])
    emit("OOS", results["oos"])
    emit("FULL", results["full"])
    print("BENCHMARK (same universe, equal weights, same schedule and friction)")
    emit("BENCHMARK_IS", metrics(benchmark.loc[is_mask], bil_returns))
    emit("BENCHMARK_OOS", metrics(benchmark.loc[~is_mask], bil_returns))
    emit("BENCHMARK_FULL", results["benchmark"])
    emit("RESULTS_JSON", results)


if __name__ == "__main__":
    # Bound the command's runtime even if the price provider hangs.
    signal.alarm(14 * 60)
    main()

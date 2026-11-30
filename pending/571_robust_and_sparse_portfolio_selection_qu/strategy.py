"""Rolling robust and sparse portfolio research using public prices."""

import hashlib
import json
import signal
import sys
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


HERE = Path(__file__).resolve().parent
CACHE_DIR = HERE / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True adjusted close (total return)"
CACHE_TIMESTAMP_PREFIX = "# DATA_FETCHED_AT: "


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    execution_lag_sessions: int
    risk_aversion: float
    uncertainty_radius: float
    position_penalty_bps: float
    penalty_cap_weight: float
    max_weight: float
    cost_bps: float
    slippage_bps: float

    def check(self, universe_size):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least 2")
        if type(self.execution_lag_sessions) is not int or self.execution_lag_sessions < 1:
            raise ValueError("execution_lag_sessions must be a positive integer")
        if not 0 < self.risk_aversion < np.inf or not 0 <= self.uncertainty_radius < np.inf:
            raise ValueError("Invalid risk aversion or uncertainty radius")
        if not 1 / universe_size <= self.max_weight <= 1:
            raise ValueError("max_weight must permit a fully invested portfolio")
        if not 0 < self.penalty_cap_weight <= self.max_weight:
            raise ValueError("penalty_cap_weight must lie between zero and max_weight")
        if not 0 <= self.position_penalty_bps < np.inf or not (
            self.cost_bps >= 0 and self.slippage_bps >= 0 and self.execution_rate < 1
        ):
            raise ValueError("Invalid position penalty or execution costs")

    @property
    def execution_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, symbols, start, end):
    if prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Expected a nonempty and ordered daily price index")
    if not (
        start <= prices.index[0] <= start + pd.Timedelta(days=7)
        and end - pd.Timedelta(days=7) <= prices.index[-1] <= end
    ):
        raise ValueError("Price history does not cover the configured dates")
    panel = prices.reindex(columns=symbols)
    values = panel.to_numpy(dtype=float)
    invalid = (~np.isfinite(values) | (values <= 0)).any(axis=0)
    if invalid.any():
        raise ValueError(f"Missing or invalid daily prices for {', '.join(panel.columns[invalid])}")
    return panel


def load_prices(symbols, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    key = hashlib.sha256(f"{start.date()}|{end.date()}|{' '.join(symbols)}".encode()).hexdigest()[:16]
    cache_file = CACHE_DIR / f"adjusted_close_{key}.csv"
    if cache_file.exists():
        try:
            with cache_file.open(encoding="utf-8") as cached:
                header = cached.readline().rstrip("\n")
                if not header.startswith(CACHE_TIMESTAMP_PREFIX):
                    raise ValueError("Price cache timestamp is missing")
                fetched_at = header.removeprefix(CACHE_TIMESTAMP_PREFIX)
                datetime.fromisoformat(fetched_at)
                panel = pd.read_csv(cached, index_col=0, parse_dates=[0])
            return check_prices(panel, symbols, start, end), fetched_at
        except (ValueError, TypeError, OSError) as error:
            print(f"Refreshing unreadable price cache ({error})", file=sys.stderr)

    end_exclusive = end + pd.Timedelta(days=1)
    with TemporaryDirectory(dir=CACHE_DIR, prefix="yfinance_") as helper_cache:
        yf.set_tz_cache_location(helper_cache)
        pending = symbols.copy()
        closes = pd.DataFrame()
        for _ in range(2):
            downloaded = yf.download(
                pending, start=str(start.date()), end=str(end_exclusive.date()),
                interval="1d", auto_adjust=True, progress=False, threads=8,
                timeout=10, multi_level_index=True,
            )
            if downloaded is not None and not downloaded.empty and "Close" in downloaded:
                batch = downloaded["Close"].dropna(axis=1, how="all")
                closes = closes.combine_first(batch)
            pending = [symbol for symbol in symbols if symbol not in closes]
            if not pending:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    panel = check_prices(closes.sort_index(), symbols, start, end)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE_DIR, delete=False) as staged:
        staged_path = Path(staged.name)
        try:
            staged.write(f"{CACHE_TIMESTAMP_PREFIX}{fetched_at}\n")
            panel.to_csv(staged, index_label="date")
            staged.flush()
            staged_path.replace(cache_file)
        finally:
            staged_path.unlink(missing_ok=True)
    return panel, fetched_at


def fit_weights(window, params):
    """Majorize the capped-L1 penalty and solve each convex subproblem with SLSQP."""
    sample_count, asset_count = window.shape
    daily_mean = window.mean(axis=0)
    mean = SESSIONS_PER_YEAR * daily_mean
    centered = window - daily_mean
    covariance = (SESSIONS_PER_YEAR / (sample_count - 1)) * (centered.T @ centered)
    covariance.flat[::asset_count + 1] += 1e-10

    # The covariance of the annualized sample mean is 252 / T times annualized covariance.
    robust_scale = params.uncertainty_radius * np.sqrt(SESSIONS_PER_YEAR / sample_count)
    bounds = [(0.0, params.max_weight)] * asset_count
    ones = np.ones(asset_count)
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: ones}

    def solve(initial, linear_term):
        def objective(weights):
            cov_times_weights = covariance @ weights
            variance = weights @ cov_times_weights
            volatility = np.sqrt(variance)
            value = params.risk_aversion * variance + robust_scale * volatility + linear_term @ weights
            gradient = (2 * params.risk_aversion + robust_scale / volatility) * cov_times_weights + linear_term
            return value, gradient

        result = minimize(
            objective, initial, method="SLSQP", jac=True, bounds=bounds,
            constraints=budget, options={"ftol": 1e-11, "maxiter": 200},
        )
        if not result.success or abs(result.x.sum() - 1.0) > 1e-7:
            raise RuntimeError(f"SLSQP did not return a feasible solution ({result.message})")
        weights = result.x.clip(0.0, params.max_weight)
        weights[weights < 1e-9] = 0.0
        return weights / weights.sum()

    weights = solve(ones / asset_count, -mean)
    if params.position_penalty_bps == 0:
        return weights

    penalty_slope = params.position_penalty_bps / 10_000 / params.penalty_cap_weight
    below_cap = weights < params.penalty_cap_weight
    for _ in range(40):
        weights = solve(weights, penalty_slope * below_cap - mean)
        next_below_cap = weights < params.penalty_cap_weight
        if np.array_equal(next_below_cap, below_cap):
            return weights
        below_cap = next_below_cap
    raise RuntimeError("Capped-L1 iterations did not settle")


def monthly_targets(asset_returns, start, params):
    dates = asset_returns.index
    month = dates.to_period("M")
    values = asset_returns.to_numpy()
    targets = {}
    for signal_row in np.flatnonzero(month[:-1] != month[1:]):
        execution_row = signal_row + params.execution_lag_sessions
        if execution_row >= len(dates) or dates[execution_row] < start:
            continue
        first_return = signal_row + 1 - params.lookback_sessions
        if first_return < 1:
            raise ValueError(f"Insufficient price history for signal on {dates[signal_row].date()}")
        window = values[first_return:signal_row + 1]
        try:
            targets[dates[execution_row]] = fit_weights(window, params)
        except RuntimeError as error:
            raise RuntimeError(f"Signal on {dates[signal_row].date()} failed ({error})") from error
    if not targets:
        raise ValueError("No monthly signal has an execution date in the evaluation window")
    return targets


def simulate(asset_returns, targets, execution_rate):
    weights = np.zeros(asset_returns.shape[1])
    rows = []
    for date, returns in zip(asset_returns.index, asset_returns.to_numpy(), strict=True):
        # The previous close's weights earn the entire return up to this close.
        growth = 1.0 + weights @ returns
        weights = weights * (1.0 + returns) / growth
        scale, turnover, trade_count, target_count = 1.0, 0.0, 0, np.nan
        target = targets.get(date)
        if target is not None:
            # Targets are fractions of capital after paying the proportional costs.
            def balance(fraction):
                return fraction + execution_rate * np.abs(fraction * target - weights).sum() - 1.0

            scale = brentq(balance, 0.0, 1.0)
            changes = np.abs(scale * target - weights)
            turnover = float(changes.sum())
            trade_count = int(np.count_nonzero(changes > 1e-8))
            target_count = int(np.count_nonzero(target))
            weights = target
        rows.append((growth * scale - 1.0, turnover, trade_count, target_count))
    return pd.DataFrame(rows, index=asset_returns.index, columns=[
        "net_return", "turnover", "n_trades", "target_count",
    ])


def metrics(daily_results, risk_free):
    previous_close = risk_free.index[risk_free.index.get_loc(daily_results.index[0]) - 1]
    years = (daily_results.index[-1] - previous_close).days / 365.2425
    returns = daily_results["net_return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    cumulative = np.r_[1.0, np.cumprod(1.0 + returns)]
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1) * annual_scale
    excess_vol = excess.std(ddof=1) * annual_scale
    return {
        "cagr": float(cumulative[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol),
        "sharpe": float(SESSIONS_PER_YEAR * returns.mean() / vol) if vol > 0.0 else None,
        "sharpe_excess": float(SESSIONS_PER_YEAR * excess.mean() / excess_vol) if excess_vol > 0.0 else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with (HERE / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_symbol = config["risk_free"]
    default = Parameters(**config["parameters"])
    cases = {name: replace(default, **change) for name, change in config["robustness"].items()}
    if not universe or len(universe) != len(set(universe)):
        raise ValueError("The universe must contain unique tickers")
    if len({default, *cases.values()}) != 1 + len(cases):
        raise ValueError("Each robustness case must have distinct parameters")
    for params in (default, *cases.values()):
        params.check(len(universe))

    dates = {name: pd.Timestamp(date) for name, date in config["dates"].items()}
    start, is_end, end = dates["start"], dates["is_end"], dates["end"]
    if not dates["price_start"] < start < is_end < end:
        raise ValueError("Expected price_start < start < is_end < end")
    symbols = list(dict.fromkeys([*universe, benchmark, risk_free_symbol]))
    prices, fetched_at = load_prices(symbols, dates["price_start"], end)
    returns = prices.pct_change(fill_method=None)
    evaluation = returns.loc[start:]
    for period in (evaluation.loc[:is_end], evaluation.loc[evaluation.index > is_end]):
        if len(period) < 2:
            raise ValueError("IS and OOS each need at least two daily returns")
    risk_free = returns[risk_free_symbol]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"RISK_FREE_PROXY: {risk_free_symbol} adjusted close-to-close return")
    print("ROBUSTNESS (IS only)")
    is_returns = returns.loc[:is_end, universe]
    for name, params in cases.items():
        targets = monthly_targets(is_returns, start, params)
        daily = simulate(is_returns.loc[start:], targets, params.execution_rate)
        stats = metrics(daily, risk_free)
        stats["mean_target_positions"] = float(daily["target_count"].mean())
        print(f"ROBUSTNESS {name} {json.dumps(config['robustness'][name])} {json.dumps(stats, allow_nan=False)}")

    targets = monthly_targets(returns[universe], start, default)
    daily_results = simulate(evaluation[universe], targets, default.execution_rate)
    first_execution = min(targets)
    benchmark_results = simulate(evaluation[[benchmark]], {first_execution: np.ones(1)}, default.execution_rate)
    strategy_stats = period_metrics(daily_results, risk_free, is_end)
    benchmark_stats = period_metrics(benchmark_results, risk_free, is_end)
    is_target_count = daily_results.loc[:is_end, "target_count"].mean()
    print(f"DEFAULT_IS_MEAN_TARGET_POSITIONS: {is_target_count:.3f}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_stats[period], allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {period.upper()}: {json.dumps(benchmark_stats[period], allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation.index[0].date()), "end": str(evaluation.index[-1].date())},
        **strategy_stats,
        "benchmark": {"name": benchmark, **benchmark_stats["full"], **benchmark_stats},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def expire(_signum, _frame):
    raise SystemExit("Backtest reached the 14-minute deadline")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, expire)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

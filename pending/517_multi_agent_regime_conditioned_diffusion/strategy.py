#!/usr/bin/env python3
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
WEIGHT_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Execution:
    rebalance: str
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    weight_cap: float
    turnover_cap_l1: float

    def check(self, asset_count):
        if self.rebalance != "monthly" or self.signal_lag_sessions < 1:
            raise ValueError("Use monthly rebalancing with a lag of at least one session.")
        if not (0 < self.weight_cap <= 1 and asset_count * self.weight_cap >= 1):
            raise ValueError("The weight cap must allow a fully invested portfolio.")
        if not 0 < self.turnover_cap_l1 <= 2:
            raise ValueError("The L1 turnover cap must be in (0, 2].")
        if min(self.cost_bps, self.slippage_bps) < 0 or self.cost_bps + self.slippage_bps >= 5000:
            raise ValueError("Costs and slippage must be nonnegative and sum to less than 5000 bps.")


@dataclass(frozen=True)
class Model:
    lookback_days: int
    short_vol_days: int
    vol_ratio: float
    tail_fraction: float
    crisis_tail_multiplier: float
    scenario_count: int
    seed: int
    cvar_alpha: float
    variance_weight: float

    def check(self):
        if not 2 <= self.short_vol_days < self.lookback_days:
            raise ValueError("Volatility windows must satisfy 2 <= short < lookback.")
        if not 0 < self.tail_fraction < 1 or not 0 < self.cvar_alpha < 1:
            raise ValueError("Tail fraction and CVaR confidence must be in (0, 1).")
        if self.crisis_tail_multiplier < 1 or self.vol_ratio <= 0 or self.variance_weight < 0:
            raise ValueError("Invalid regime, tail multiplier, or variance weight.")
        if self.scenario_count < 2 or self.seed < 0:
            raise ValueError("Use at least two scenarios and a nonnegative seed.")


def load_prices(universe, risk_free_symbol, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    columns = [("Open", symbol) for symbol in universe]
    columns += [("Close", symbol) for symbol in [*universe, risk_free_symbol]]
    names = [f"{field}:{symbol}" for field, symbol in columns]
    request = [start.date().isoformat(), end.date().isoformat(), names, "auto_adjust"]
    request_id = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yfinance_{request_id}.csv"

    def check(frame):
        if frame.empty or list(frame.columns) != names or not frame.index.is_unique:
            raise ValueError("Unexpected Yahoo Finance price columns or dates.")
        if not frame.index.is_monotonic_increasing or frame.index.hasnans:
            raise ValueError("Yahoo Finance dates are missing or out of order.")
        if (not start <= frame.index[0] <= start + pd.Timedelta(days=7)
                or not end - pd.Timedelta(days=7) <= frame.index[-1] <= end):
            raise ValueError("Yahoo Finance prices do not cover the requested date range.")
        invalid = ~np.isfinite(frame) | (frame <= 0)
        if invalid.any().any():
            day, column = invalid.stack().loc[lambda values: values].index[0]
            raise ValueError(f"Missing or invalid Yahoo Finance price for {column} on {day.date()}.")

    if cache_path.exists():
        with cache_path.open() as handle:
            fetched_at = json.loads(handle.readline())["fetched_at"]
            frame = pd.read_csv(handle, index_col="Date", parse_dates=True)
        check(frame)
        return frame, fetched_at

    with TemporaryDirectory(prefix=".yfinance-", dir=cache_dir) as metadata_dir:
        yf.set_tz_cache_location(metadata_dir)
        for attempt in range(2):
            try:
                raw = yf.download(
                    [*universe, risk_free_symbol], start=request[0], end=end + pd.Timedelta(days=1),
                    auto_adjust=True, threads=False, progress=False, timeout=8,
                )
                if raw is None or raw.empty or not set(columns).issubset(raw.columns):
                    raise ValueError("Yahoo Finance did not return the requested price fields.")
                frame = raw.loc[:, columns].set_axis(names, axis=1).sort_index()
                frame.index = frame.index.tz_localize(None).normalize().rename("Date")
                check(frame)
                break
            except (ValueError, OSError) as error:
                if attempt == 1:
                    raise RuntimeError(f"Could not load complete yfinance prices: {error}") from error

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=cache_dir, suffix=".tmp", delete=False) as handle:
        temp_path = Path(handle.name)
        try:
            handle.write(json.dumps({"fetched_at": fetched_at}) + "\n")
            frame.to_csv(handle)
            handle.flush()
            temp_path.replace(cache_path)
        finally:
            temp_path.unlink(missing_ok=True)
    return frame, fetched_at


def make_scenarios(history, regime_prices, regime_index, model, day):
    if len(history) != model.lookback_days or len(regime_prices) != model.lookback_days:
        raise ValueError(f"Insufficient history on signal date {day.date()}.")
    regime_returns = history[:, regime_index]
    in_crisis = (
        regime_prices[-1] < regime_prices.mean()
        or regime_returns[-model.short_vol_days:].std(ddof=1)
        > model.vol_ratio * regime_returns.std(ddof=1)
    )
    probabilities = np.ones(len(history))
    if in_crisis:
        worst_asset_returns = history.min(axis=1)
        cutoff = np.quantile(worst_asset_returns, model.tail_fraction)
        probabilities[worst_asset_returns <= cutoff] = model.crisis_tail_multiplier

    rng = np.random.default_rng(np.random.SeedSequence([model.seed, day.toordinal()]))
    draws = rng.choice(len(history), size=model.scenario_count, p=probabilities / probabilities.sum())
    rows, counts = np.unique(draws, return_counts=True)
    return history[rows], counts / model.scenario_count


def nearest_box_weights(weights, weight_cap):
    clipped = np.minimum(weights, weight_cap)
    excess = 1.0 - clipped.sum()
    if excess > WEIGHT_TOLERANCE:
        headroom = weight_cap - clipped
        clipped += excess * headroom / headroom.sum()
    return clipped


def limit_execution(target, prior_weights, execution):
    if prior_weights.sum() == 0:
        return target
    target_turnover = np.abs(target - prior_weights).sum()
    if target_turnover <= execution.turnover_cap_l1:
        return target

    anchor = nearest_box_weights(prior_weights, execution.weight_cap)
    min_turnover = np.abs(anchor - prior_weights).sum()
    remaining = execution.turnover_cap_l1 - min_turnover
    if remaining < -WEIGHT_TOLERANCE:
        raise RuntimeError("Restoring the weight cap requires excess turnover.")
    if remaining <= 0.0:
        return anchor
    fraction = remaining / (target_turnover - min_turnover)
    return anchor + fraction * (target - anchor)


def cvar_plane(scenarios, probabilities, weights, alpha):
    # A linear lower bound that is exact at these weights, with fractional boundary mass.
    losses = -scenarios @ weights
    order = np.argsort(-losses, kind="stable")
    mass = probabilities[order]
    tail_size = 1.0 - alpha
    used = np.minimum(mass, np.maximum(0, tail_size - (np.cumsum(mass) - mass)))
    return -(used @ scenarios[order]) / tail_size


def allocate(scenarios, probabilities, prior_weights, model, execution):
    # Solve the CVaR epigraph QP by adding exact supporting planes as needed.
    scenarios = scenarios * 100.0
    centered = scenarios - probabilities @ scenarios
    quadratic = (model.variance_weight / 100.0) * (centered.T * probabilities) @ centered
    count = scenarios.shape[1]
    turnover_limit = execution.turnover_cap_l1
    if prior_weights.sum() == 0:
        prior_weights = np.full(count, 1.0 / count)
        turnover_limit = 2.0

    identity = np.eye(count)
    ones = np.ones(count)
    zeros = np.zeros(count)
    budget = LinearConstraint(np.r_[ones, zeros, 0.0], 1.0, 1.0)
    moves = LinearConstraint(
        np.vstack((np.c_[identity, -identity, zeros], np.c_[-identity, -identity, zeros],
                   np.r_[zeros, ones, 0.0])),
        -np.inf, np.r_[prior_weights, -prior_weights, turnover_limit],
    )
    bounds = Bounds(np.r_[zeros, zeros, -np.inf], np.r_[ones * execution.weight_cap, ones * 2, np.inf])

    def objective(point):
        weights = point[:count]
        return weights @ quadratic @ weights + point[-1]

    def gradient(point):
        return np.r_[2.0 * quadratic @ point[:count], zeros, 1.0]

    initial = nearest_box_weights(prior_weights, execution.weight_cap)
    initial_move = np.abs(initial - prior_weights)
    if initial_move.sum() > turnover_limit + WEIGHT_TOLERANCE:
        raise RuntimeError("The weight and turnover caps have no common feasible allocation.")
    plane = cvar_plane(scenarios, probabilities, initial, model.cvar_alpha)
    point = np.r_[initial, initial_move, plane @ initial]
    cuts = []
    for _ in range(64):
        cuts.append(np.r_[plane, zeros, -1.0])
        epigraph = LinearConstraint(cuts, -np.inf, 0.0)
        solution = minimize(
            objective, point, jac=gradient, method="SLSQP", bounds=bounds,
            constraints=(budget, moves, epigraph), options={"ftol": 1e-11, "maxiter": 100},
        )
        if not solution.success:
            raise RuntimeError(f"CVaR allocation failed: {solution.message}")
        point = solution.x
        weights = point[:count]
        plane = cvar_plane(scenarios, probabilities, weights, model.cvar_alpha)
        tail_value = plane @ weights
        if tail_value <= point[-1] + 1e-7:
            weights = np.clip(weights, 0.0, execution.weight_cap)
            weights /= weights.sum()
            if (weights.max() > execution.weight_cap + WEIGHT_TOLERANCE
                    or np.abs(weights - prior_weights).sum() > turnover_limit + WEIGHT_TOLERANCE):
                raise RuntimeError("CVaR weights exceed the allocation constraints.")
            return weights
        point[-1] = tail_value
    raise RuntimeError("CVaR epigraph did not converge within 64 supporting planes.")


def simulate(prices, universe, regime_symbol, start, execution, model=None):
    dates = prices.index
    close = prices[[f"Close:{symbol}" for symbol in universe]]
    opening = prices[[f"Open:{symbol}" for symbol in universe]].to_numpy()
    closing = close.to_numpy()
    history = close.pct_change(fill_method=None).to_numpy()
    regime_index = universe.index(regime_symbol)
    regime_prices = closing[:, regime_index]
    overnight = opening[1:] / closing[:-1]
    intraday = closing / opening
    months = dates.to_period("M")
    first_day = dates.searchsorted(start)
    fills = np.flatnonzero(months[:-1] != months[1:]) + execution.signal_lag_sessions
    fills = fills[(fills >= first_day) & (fills < len(dates))]
    if not len(fills):
        raise ValueError("No monthly execution falls in the requested sample.")
    signal_dates = set(fills - execution.signal_lag_sessions)
    if model is not None and min(signal_dates) < model.lookback_days:
        raise ValueError("Increase the price warm-up before the first signal.")

    weights = np.zeros(len(universe))
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    pending = {}
    rows = []
    rate = (execution.cost_bps + execution.slippage_bps) / 10_000.0
    for i in range(min(first_day, min(signal_dates)), len(dates)):
        daily_growth = 1.0
        if weights.sum() > 0:
            drifted = weights * overnight[i - 1]
            daily_growth = drifted.sum()
            weights = drifted / daily_growth

        turnover, trades = 0.0, 0
        if i in pending:
            target = limit_execution(pending.pop(i), weights, execution)
            changes = np.abs(target - weights)
            turnover = changes.sum()
            trades = int(np.count_nonzero(changes > WEIGHT_TOLERANCE))
            daily_growth *= 1.0 - rate * turnover
            weights = target

        if weights.sum() > 0:
            drifted = weights * intraday[i]
            intraday_growth = drifted.sum()
            daily_growth *= intraday_growth
            weights = drifted / intraday_growth

        if i in signal_dates:
            target = equal_weights
            if model is not None:
                window = slice(i + 1 - model.lookback_days, i + 1)
                scenarios, probabilities = make_scenarios(
                    history[window], regime_prices[window], regime_index, model, dates[i],
                )
                try:
                    target = allocate(scenarios, probabilities, weights, model, execution)
                except RuntimeError as error:
                    raise RuntimeError(f"Signal date {dates[i].date()}: {error}") from error
            pending[i + execution.signal_lag_sessions] = target

        if i >= first_day:
            rows.append((daily_growth - 1.0, turnover, trades))
    return pd.DataFrame(rows, index=dates[first_day:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("A reporting period needs at least two daily returns.")
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report_periods(daily_results, cash_returns, is_end):
    return {
        "is": metrics(daily_results.loc[daily_results.index <= is_end], cash_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    with (ROOT / "config.yaml").open() as handle:
        config = yaml.safe_load(handle)
    universe = config["universe"]
    regime_symbol, risk_free_symbol = config["regime_symbol"], config["risk_free_symbol"]
    if (len(set(universe)) != len(universe) or regime_symbol not in universe
            or risk_free_symbol != "BIL" or risk_free_symbol in universe):
        raise ValueError("Use a distinct ETF universe including the regime symbol and excluding BIL.")
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    data_start, start, is_end, end = (dates[key] for key in ("data_start", "start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("Dates must be ordered data_start < start < is_end < end.")

    execution = Execution(**config["execution"])
    model = Model(**config["model"])
    execution.check(len(universe))
    model.check()
    cases = [("official", model, execution)]
    for parameter, values in config["robustness"].items():
        for value in values:
            alt_model, alt_execution = model, execution
            if parameter == "cost_bps":
                alt_execution = replace(execution, cost_bps=value)
            else:
                alt_model = replace(model, **{parameter: value})
            alt_model.check()
            alt_execution.check(len(universe))
            cases.append((f"{parameter}={value}", alt_model, alt_execution))
    if len({(case_model, case_execution) for _, case_model, case_execution in cases}) != len(cases):
        raise ValueError("Use distinct parameter combinations in the robustness block.")

    prices, fetched_at = load_prices(universe, risk_free_symbol, data_start, end)
    cash_returns = prices[f"Close:{risk_free_symbol}"].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True dividend- and split-adjusted Open and Close.", flush=True)
    print(f"RISK_FREE: {risk_free_symbol} daily adjusted-close total return", flush=True)

    is_prices = prices.loc[:is_end]
    print("ROBUSTNESS (IS ONLY)", flush=True)
    for name, case_model, case_execution in cases:
        result = simulate(is_prices, universe, regime_symbol, start, case_execution, case_model)
        print(f"  {name}: {json.dumps(metrics(result, cash_returns), allow_nan=False)}", flush=True)

    daily_results = simulate(prices, universe, regime_symbol, start, execution, model)
    benchmark_daily = simulate(prices, universe, regime_symbol, start, execution)
    official = report_periods(daily_results, cash_returns, is_end)
    benchmark_name = "monthly_equal_weight_same_etfs"
    benchmark = {"name": benchmark_name, **report_periods(benchmark_daily, cash_returns, is_end)}
    data_range = f"{daily_results.index[0].date()} to {daily_results.index[-1].date()}"
    print(f"Date range: {data_range}")
    for label, values in (("STRATEGY", official), (f"BENCHMARK {benchmark_name}", benchmark)):
        for period in ("is", "oos", "full"):
            print(f"{label} {period.upper()}: {json.dumps(values[period], allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": data_range,
        **official,
        "benchmark": benchmark,
    }
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


def stop_after_limit(_signum, _frame):
    raise SystemExit("Backtest reached its 14-minute runtime limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_after_limit)
    signal.setitimer(signal.ITIMER_REAL, 14 * 60)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)

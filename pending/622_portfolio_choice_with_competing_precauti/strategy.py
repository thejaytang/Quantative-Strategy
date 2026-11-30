"""Discrete allocation with competing precautionary and accumulation goals.

Paper: https://arxiv.org/abs/2606.03158
Author supplement: https://ananya-parashar.github.io/assets/pdf/portfolio-choice-online-supplement.pdf
Related research code, ideas only:
https://github.com/matimacazaga/goal_based_wealth_management (license unspecified)
https://github.com/ArturSepp/GoalBasedAllocation (MIT)
https://pypi.org/project/goal-based-allocation/
"""

from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import json
import signal

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def load_prices(settings):
    dates = settings["dates"]
    universe = settings["universe"]
    tickers = [universe[key] for key in ("equity", "defensive", "cash_proxy")]
    start = pd.Timestamp(dates["download_start"])
    end = pd.Timestamp(dates["backtest_end"])
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    snapshot = cache / f"yfinance_adjusted_{'_'.join(tickers)}_{start.date()}_{end.date()}.npz"
    if snapshot.is_file():
        with np.load(snapshot, allow_pickle=False) as stored:
            return (pd.DatetimeIndex(stored["dates"]), stored["opening"], stored["closing"],
                    stored["fetched_at"].item())

    with TemporaryDirectory(dir=cache, prefix="yfinance_") as session_cache:
        yf.set_tz_cache_location(session_cache)
        raw = yf.download(tickers, start=str(start.date()),
                          end=str((end + pd.Timedelta(days=1)).date()),
                          auto_adjust=True, threads=False, progress=False, timeout=15)
    if raw.empty:
        raise RuntimeError("Yahoo Finance returned no daily prices")
    opening = raw["Open"].reindex(columns=tickers)
    closing = raw["Close"].reindex(columns=tickers)
    if not np.isfinite(opening).all().all() or not np.isfinite(closing).all().all():
        raise RuntimeError(f"Yahoo Finance returned an incomplete daily history for {tickers}")
    dates_index = pd.DatetimeIndex(raw.index).tz_localize(None)
    opening, closing = opening.to_numpy(), closing.to_numpy()
    if not dates_index.is_unique or not dates_index.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing")
    if np.any(opening <= 0) or np.any(closing <= 0) or dates_index[-1] > end:
        raise ValueError("Price data contains an invalid observation")
    if (end - dates_index[-1]).days > 4:
        raise RuntimeError(f"Price history ends before the requested sample: {dates_index[-1].date()}")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=cache, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            np.savez_compressed(temporary, dates=dates_index.to_numpy(), opening=opening,
                                closing=closing, fetched_at=fetched_at)
            temporary.flush()
            temporary_path.replace(snapshot)
        finally:
            temporary_path.unlink(missing_ok=True)
    return dates_index, opening, closing, fetched_at


def transition_matrix(wealth_grid, equity_weights, monthly_gross):
    """Expected linear interpolation on the wealth grid, for each weight and state."""
    equity_weights = equity_weights[:, None]
    portfolio_gross = (equity_weights * monthly_gross[:, 0]
                       + (1.0 - equity_weights) * monthly_gross[:, 1])
    n_wealth = wealth_grid.size
    next_grid_points = (wealth_grid[None, :, None] * portfolio_gross[:, None, :]
                        / wealth_grid[1])
    next_grid_points = np.minimum(next_grid_points, n_wealth - 1)
    below = np.minimum(next_grid_points.astype(int), n_wealth - 2).ravel()
    fraction = next_grid_points.ravel() - below
    n_scenarios = len(monthly_gross)
    n_rows = len(equity_weights) * n_wealth
    rows = np.repeat(np.arange(n_rows), n_scenarios)
    return csr_matrix((np.concatenate([1 - fraction, fraction]) / n_scenarios,
                       (np.tile(rows, 2), np.concatenate([below, below + 1]))),
                      shape=(n_rows, n_wealth))


def equity_choice(current_wealth, months_left, monthly_gross, model):
    """Solve precaution only, then the fixed and joint Bellman states."""
    grid = np.linspace(0, model["wealth_grid_max"], model["wealth_grid_points"])
    weights = np.asarray(model["equity_weights"], dtype=float)
    transition = transition_matrix(grid, weights, monthly_gross)
    arrival = -np.expm1(-model["annual_shock_intensity"] / 12)
    fixed_priority = model["accumulation_priority"]
    emergency_priority = 1.0 - fixed_priority

    count = model["goal_quadrature_points"]
    quantiles = (np.arange(count) + 0.5) / count
    emergency_low, emergency_high = model["emergency_bounds"]
    fixed_low, fixed_high = model["accumulation_bounds"]
    after_emergency = grid[:, None] - (emergency_low + quantiles * (emergency_high - emergency_low))
    after_fixed = grid[:, None] - (fixed_low + quantiles * (fixed_high - fixed_low))
    emergency_affordable = after_emergency >= 0
    fixed_affordable = after_fixed >= 0
    emergency_success = emergency_affordable.mean(axis=1)

    # If the shock is still pending at the tail cutoff, resolve it at that wealth.
    reserve = emergency_success
    for _ in range(model["precaution_tail_months"]):
        expected_reserve = (1 - arrival) * reserve + arrival * emergency_success
        reserve = (transition @ expected_reserve).reshape(len(weights), -1).max(axis=0)

    fixed_only = fixed_priority * fixed_affordable.mean(axis=1)
    decline = emergency_priority * reserve[:, None]
    pay = fixed_priority + emergency_priority * np.interp(after_fixed, grid, reserve)
    both_pending = np.where(fixed_affordable, np.maximum(decline, pay), decline).mean(axis=1)

    # An unaffordable emergency leaves the fixed-goal wealth unchanged.
    continued_wealth = np.where(emergency_affordable, after_emergency, grid[:, None])
    for _ in range(months_left):
        after_shock = (emergency_priority * emergency_success
                       + np.interp(continued_wealth, grid, fixed_only).mean(axis=1))
        next_joint = (1 - arrival) * both_pending + arrival * after_shock
        joint_choices = (transition @ next_joint).reshape(len(weights), -1)
        both_pending = joint_choices.max(axis=0)
        fixed_only = (transition @ fixed_only).reshape(len(weights), -1).max(axis=0)

    scores = np.array([np.interp(current_wealth, grid, values) for values in joint_choices])
    # The ascending weight grid gives ties to the more defensive portfolio.
    return weights[np.argmax(scores >= scores.max() - 1e-12)]


def execute(positions, cash, opening, equity_weight, friction):
    """Size at the opening mark with fees and slippage covered by cash and sales."""
    weights = np.array([equity_weight, 1.0 - equity_weight])
    current_values = positions * opening
    gross_value = cash + current_values.sum()
    lower, upper = 0.0, gross_value
    for _ in range(48):
        candidate_value = (lower + upper) / 2
        target_values = candidate_value * weights
        fees = friction * np.abs(target_values - current_values).sum()
        if target_values.sum() + fees <= gross_value:
            lower = candidate_value
        else:
            upper = candidate_value

    target_values = lower * weights
    traded = np.abs(target_values - current_values)
    trades = int(np.count_nonzero(traded > 1e-10 * gross_value))
    if not trades:
        return positions, cash, 0.0, 0
    cash = gross_value - (target_values.sum() + friction * traded.sum())
    if cash < 0:
        raise ArithmeticError("Rebalance exceeds cash and sale proceeds")
    return target_values / opening, cash, traded.sum() / gross_value, trades


def simulate(prices, settings, model, execution, benchmark=False):
    dates_index, opening, closing = prices
    start = pd.Timestamp(settings["dates"]["backtest_start"])
    first_day = dates_index.searchsorted(start)
    if not 0 < first_day < len(dates_index):
        raise ValueError("The evaluation start needs a preceding price and an evaluation session")
    lag = execution["lag_sessions"]
    if lag < 1:
        raise ValueError("Opening execution requires at least one session of signal lag")
    month_number = dates_index.year.to_numpy() * 12 + dates_index.month.to_numpy()
    month_start = np.r_[False, np.diff(month_number) != 0]
    fill_indices = np.flatnonzero(month_start) + lag
    fill_indices = fill_indices[fill_indices < len(dates_index)]
    monthly_open = opening[fill_indices]
    monthly_growth = monthly_open[1:] / monthly_open[:-1]
    monthly_gross = monthly_growth[:, :2] / monthly_growth[:, 2, None]

    positions = np.zeros(2)
    cash = float(execution["initial_capital"])
    previous_value = cash
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    if not 0 <= friction < 1:
        raise ValueError("Combined costs and slippage must be in [0, 10000) bps")
    pending = {}
    rows = []
    anchor_month, anchor_wealth = None, None
    for day in range(first_day, len(dates_index)):
        turnover, trades = 0.0, 0
        if day in pending:
            positions, cash, turnover, trades = execute(
                positions, cash, opening[day, :2], pending.pop(day), friction)

        value = cash + positions @ closing[day, :2]
        cash_proxy_return = closing[day, 2] / closing[day - 1, 2] - 1
        rows.append((value / previous_value - 1, cash_proxy_return, turnover, trades))
        previous_value = value

        if not month_start[day] or day + lag >= len(dates_index):
            continue
        if benchmark:
            weight = execution["benchmark_equity_weight"]
        else:
            cycle_length = model["deadline_months"]
            wealth_in_bills = value / closing[day, 2]
            if anchor_month is None or month_number[day] - anchor_month >= cycle_length:
                anchor_month, anchor_wealth = month_number[day], wealth_in_bills
            months_left = cycle_length - (month_number[day] - anchor_month)
            # Each scenario's ending open is known as of this signal day's close.
            completed = fill_indices.searchsorted(day, side="right") - 1
            lookback = model["lookback_months"]
            if completed < lookback:
                raise ValueError(f"Insufficient completed monthly returns at {dates_index[day].date()}")
            weight = equity_choice(wealth_in_bills / anchor_wealth, months_left,
                                   monthly_gross[completed - lookback:completed], model)
        pending[day + lag] = weight

    return pd.DataFrame(rows, index=dates_index[first_day:],
                        columns=["return", "cash_proxy_return", "turnover", "trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metrics period requires at least two sessions")
    excess = returns - daily_results["cash_proxy_return"].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = SESSIONS_PER_YEAR / len(returns)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    root = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** annualizer - 1),
        "ann_vol": float(root * volatility),
        "sharpe": float(root * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(root * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["trades"].sum()),
    }


def periods(daily_results, split):
    in_sample = daily_results.index < split
    return {"is": metrics(daily_results.loc[in_sample]),
            "oos": metrics(daily_results.loc[~in_sample]),
            "full": metrics(daily_results)}


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        settings = yaml.safe_load(stream)
    dates_index, opening, closing, fetched_at = load_prices(settings)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close", flush=True)
    model = settings["model"]
    execution = settings["execution"]
    split = pd.Timestamp(settings["dates"]["out_of_sample_start"])
    split_index = dates_index.searchsorted(split)
    is_prices = (dates_index[:split_index], opening[:split_index], closing[:split_index])
    robustness = settings["robustness"]
    variants = []
    sensitivity_settings = {"annual_shock_intensity": "annual_shock_intensities",
                            "accumulation_priority": "accumulation_priorities"}
    for parameter, values_key in sensitivity_settings.items():
        for value in robustness[values_key]:
            variants.append((f"{parameter}={value}", model | {parameter: value}, execution))
    multiplier = robustness["execution_cost_multiplier"]
    high_cost = {key: execution[key] * multiplier for key in ("cost_bps", "slippage_bps")}
    variants.append((f"cost_and_slippage_x{multiplier}", model, execution | high_cost))

    print("ROBUSTNESS (IS ONLY)", flush=True)
    for label, variant_model, variant_execution in variants:
        result = metrics(simulate(is_prices, settings, variant_model, variant_execution))
        print(f"  {label}: {json.dumps(result, allow_nan=False)}", flush=True)

    prices = (dates_index, opening, closing)
    daily_results = simulate(prices, settings, model, execution)
    strategy_metrics = periods(daily_results, split)
    if min(strategy_metrics[key]["n_trades"] for key in ("is", "oos")) <= 0:
        raise RuntimeError("Official specification requires actual trades in both periods")
    benchmark_metrics = periods(simulate(prices, settings, model, execution, benchmark=True), split)
    benchmark_name = (f"Monthly {execution['benchmark_equity_weight']:.0%} {settings['universe']['equity']}, "
                      f"{1 - execution['benchmark_equity_weight']:.0%} {settings['universe']['defensive']}")
    for label, result in strategy_metrics.items():
        print(f"{label.upper()}: {json.dumps(result, allow_nan=False)}")
        print(f"BENCHMARK {label.upper()}: {json.dumps(benchmark_metrics[label], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("已回测")
    output = {"strategy": settings["strategy"],
              "data_range": {"start": daily_results.index[0].date().isoformat(),
                             "end": daily_results.index[-1].date().isoformat()},
              **strategy_metrics, "benchmark": {"name": benchmark_name, **benchmark_metrics}}
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(13 * 60)
    main()

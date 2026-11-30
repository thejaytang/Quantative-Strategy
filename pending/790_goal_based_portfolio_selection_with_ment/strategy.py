"""Monthly two-goal portfolio policy and ETF backtest.

Paper: https://arxiv.org/abs/2506.06654
Author's boundary demo (MIT): https://github.com/hanbingyan/goaldemo
Related single-goal recursion (public source, license unspecified):
https://github.com/matimacazaga/goal_based_wealth_management
https://raw.githubusercontent.com/matimacazaga/goal_based_wealth_management/master/main.py
Related wealth-floor model and tutorial (MIT):
https://github.com/ArturSepp/GoalBasedAllocation
https://pypi.org/project/goal-based-allocation/
https://goalbasedallocation.readthedocs.io/en/latest/getting-started.html
Implementation written independently.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from numpy.polynomial.hermite import hermgauss
from scipy.ndimage import map_coordinates
from scipy.special import ndtr
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
ROLES = ("safety", "growth", "reserve")
FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


def read_bars(ticker, start, end):
    cache_file = CACHE / f"{ticker}_{start.date()}_{end.date()}.csv"
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as stream:
            label, fetched_at = stream.readline().strip().split("=", 1)
            if label != "# fetched_at":
                raise ValueError(f"Invalid cache timestamp for {ticker}")
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(
                stream, index_col=0, parse_dates=True, converters=dict.fromkeys(FIELDS, float)
            )
    else:
        bars = yf.Ticker(ticker).history(
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=False,
            actions=True,
            timeout=12,
        )
        if bars.empty:
            raise RuntimeError(f"yfinance returned no daily bars for {ticker}")
        if "Capital Gains" not in bars:
            bars["Capital Gains"] = 0.0
        bars = bars[FIELDS].copy()
        bars.index = bars.index.tz_localize(None)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if (
        not isinstance(bars.index, pd.DatetimeIndex)
        or not bars.index.is_unique
        or not bars.index.is_monotonic_increasing
        or len(bars) < 2
        or not start <= bars.index[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= bars.index[-1] <= end
        or not np.isfinite(bars[FIELDS].to_numpy()).all()
        or (bars[["Open", "Close"]] <= 0).any().any()
        or (bars[["Dividends", "Capital Gains", "Stock Splits"]] < 0).any().any()
    ):
        raise ValueError(f"Incomplete or invalid daily bars for {ticker}")

    if not cache_file.exists():
        with NamedTemporaryFile(mode="w", dir=CACHE, encoding="utf-8", delete=False) as stream:
            stream.write(f"# fetched_at={fetched_at}\n")
            bars.to_csv(stream, index_label="date")
            temporary_path = Path(stream.name)
        temporary_path.replace(cache_file)
    return bars, fetched_at


def total_return_prices(bars):
    # Yahoo's historical Open and Close already use a split-adjusted share basis.
    distribution = bars["Dividends"] + bars["Capital Gains"]
    units = (1.0 + distribution / bars["Open"]).cumprod()
    return bars[["Open", "Close"]].mul(units, axis=0)


def load_market(config, start, end):
    CACHE.mkdir(exist_ok=True)
    opens = {}
    closes = {}
    timestamps = {}
    splits = {}
    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as request_cache:
        yf.set_tz_cache_location(request_cache)
        for role in ROLES:
            ticker = config["universe"][role]
            bars, timestamps[ticker] = read_bars(ticker, start, end)
            prices = total_return_prices(bars)
            opens[role], closes[role] = prices["Open"], prices["Close"]
            splits[ticker] = int(bars["Stock Splits"].ne(0).sum())
    if any(not series.index.equals(opens["safety"].index) for series in opens.values()):
        raise ValueError("ETF trading calendars do not match")
    market = pd.concat({"open": pd.DataFrame(opens), "close": pd.DataFrame(closes)}, axis=1)
    print(f"DATA_FETCHED_AT: {max(timestamps.values())}")
    print("SOURCE_FETCH_TIMES: " + json.dumps(timestamps))
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward total return with ex-date open reinvestment")
    print("SPLIT_EVENTS: " + json.dumps(splits))
    return market


def transfer_choices(safety, growth, targets, fractions):
    # Positive transfers go from growth to safety. The zero action leads ties.
    moves = [np.zeros_like(safety)]
    for fraction in fractions:
        moves.extend((fraction * growth, -fraction * safety))
    moves.extend((
        np.clip(targets[0] - safety, -safety, growth),
        np.clip(growth - targets[1], -safety, growth),
    ))
    return np.stack(moves)


def transfer_penalty(moves, goals):
    return (
        goals["growth_to_safety_penalty"] * np.maximum(moves, 0.0)
        + goals["safety_to_growth_penalty"] * np.maximum(-moves, 0.0)
    )


def terminal_loss(safety, growth, moves, targets, goals, log_growth_mean, log_growth_std):
    safety_shortfall = np.maximum(targets[0] - (safety + moves), 0.0)
    growth_after = np.maximum(growth - moves, 0.0)
    # Expected positive shortfall for a fixed SPY exposure after safety expires.
    distance = np.log(targets[1] / np.maximum(growth_after, 1e-15))
    z = (distance - log_growth_mean) / log_growth_std
    expected_growth = growth_after * np.exp(log_growth_mean + 0.5 * log_growth_std**2)
    growth_shortfall = np.maximum(targets[1] * ndtr(z) - expected_growth * ndtr(z - log_growth_std), 0.0)
    return goals["safety_priority"] * safety_shortfall + growth_shortfall + transfer_penalty(moves, goals)


def choose_transfer(safety, growth, history, months_to_safety, goals, model):
    """Return a signed transfer as a fraction of the source sleeve's value."""
    fractions = model["transfer_fractions"]
    if not fractions:
        return 0.0
    targets = np.array([goals["safety_target"], goals["growth_target"]]) / goals["initial_budget"]
    annual_log_mean = history.mean(axis=0) * SESSIONS_PER_YEAR
    prior = np.array([model["annual_log_drift_prior"][role] for role in ROLES[:2]])
    shrink = model["drift_prior_weight"]
    annual_log_mean = (1.0 - shrink) * annual_log_mean + shrink * prior
    annual_cov = np.cov(history.T) * SESSIONS_PER_YEAR + 1e-12 * np.eye(2)
    remaining_years = (goals["growth_months"] - goals["safety_months"]) / 12.0
    late_mean = remaining_years * annual_log_mean[1]
    late_std = np.sqrt(remaining_years * annual_cov[1, 1])
    moves = transfer_choices(safety, growth, targets, fractions)

    if months_to_safety == 0:
        scores = terminal_loss(safety, growth, moves, targets, goals, late_mean, late_std)
    else:
        steps = model["grid_points"]
        grid = np.linspace(0.0, model["grid_max_budget_multiple"], steps)
        spacing = grid[1]
        grid_safety, grid_growth = np.meshgrid(grid, grid, indexing="ij")
        grid_moves = transfer_choices(grid_safety, grid_growth, targets, fractions)
        continuation = terminal_loss(
            grid_safety, grid_growth, grid_moves, targets, goals, late_mean, late_std
        ).min(axis=0)
        shifted_grid = np.stack((grid_safety + grid_moves, grid_growth - grid_moves)) / spacing
        penalty_grid = transfer_penalty(grid_moves, goals)

        nodes, weights = hermgauss(3)
        joint_nodes = np.array(np.meshgrid(nodes, nodes, indexing="ij")).reshape(2, -1)
        joint_weights = np.outer(weights, weights).ravel() / np.pi
        shocks = np.linalg.cholesky(annual_cov / 12.0) @ (np.sqrt(2.0) * joint_nodes)
        factors = np.exp(annual_log_mean[:, None] / 12.0 + shocks)
        next_grid = np.stack((
            factors[0, :, None, None] * grid_safety,
            factors[1, :, None, None] * grid_growth,
        )) / spacing
        for step in range(months_to_safety):
            after_move = np.average(
                map_coordinates(continuation, next_grid, order=1, mode="nearest", prefilter=False),
                weights=joint_weights,
                axis=0,
            )
            if step + 1 < months_to_safety:
                continuation = (
                    map_coordinates(after_move, shifted_grid, order=1, mode="nearest", prefilter=False)
                    + penalty_grid
                ).min(axis=0)
        states = np.stack((safety + moves, growth - moves)) / spacing
        scores = map_coordinates(after_move, states, order=1, mode="nearest", prefilter=False)
        scores += transfer_penalty(moves, goals)

    best = int(np.argmin(scores))
    if scores[best] >= scores[0] - 1e-12:
        return 0.0
    move = moves[best]
    return float(move / (growth if move > 0 else safety))


def fill(positions, cash, prices, targets, commission, slippage):
    open_values = positions * prices
    open_total = open_values.sum() + cash
    sells = np.maximum(open_values - targets, 0.0)
    buys = np.maximum(targets - open_values, 0.0)
    available_cash = cash + sells.sum() * (1.0 - slippage) * (1.0 - commission)
    buy_multiplier = (1.0 + slippage) * (1.0 + commission)
    requested_cash = buys.sum() * buy_multiplier
    if requested_cash > available_cash:
        buys *= available_cash / requested_cash
    cash_left = available_cash - buys.sum() * buy_multiplier
    if cash_left < -1e-12 * open_total:
        raise AssertionError("A fill exceeded the cash budget")
    new_positions = (open_values - sells + buys) / prices
    gross = sells + buys
    return new_positions, max(cash_left, 0.0), gross.sum() / open_total, np.count_nonzero(gross > 1e-10 * open_total)


def simulate(market, config, start, benchmark=False):
    dates = market.index
    first = dates.searchsorted(start)
    opens = market["open"].to_numpy()
    closes = market["close"].to_numpy()
    log_returns = np.diff(np.log(closes[:, :2]), axis=0)
    month_numbers = dates.year * 12 + dates.month
    first_month = month_numbers[first]
    goals, model, execution = (config[key] for key in ("goals", "model", "execution"))
    commission = execution["commission_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    lag = execution["lag_sessions"]
    lookback = model["lookback_sessions"]
    if first - lag < lookback:
        raise ValueError("Insufficient data before the first signal")
    positions = np.zeros(len(ROLES))
    cash = previous_value = cycle_budget = goals["initial_budget"]
    daily_rows = []
    goal_rows = []
    previous_fill = -1
    for i in range(first, len(dates)):
        turnover = trades = 0
        if i == first or month_numbers[i] != month_numbers[i - 1]:
            target_values = None
            signal_index = i - lag
            if signal_index < previous_fill:
                raise AssertionError("Monthly decisions overlap the configured signal lag")
            open_values = positions * opens[i]
            open_total = open_values.sum() + cash
            age = (month_numbers[i] - first_month) % goals["growth_months"]
            if benchmark:
                growth_weight = config["benchmark"]["growth_weight"]
                target_values = open_total * np.array([1.0 - growth_weight, growth_weight, 0.0])
            elif age <= goals["safety_months"]:
                # No fills intervene between the signal close and this opening.
                close_values = positions * closes[signal_index]
                if age == 0:
                    if i != first:
                        target = cycle_budget * goals["growth_target"] / goals["initial_budget"]
                        goal_rows.append((dates[i], "growth", open_values[1] / target))
                    cycle_budget = close_values.sum() + cash
                    initial_weight = goals["safety_initial_weight"]
                    close_values = cycle_budget * np.array([initial_weight, 1.0 - initial_weight, 0.0])
                    open_values = open_total * np.array([initial_weight, 1.0 - initial_weight, 0.0])
                history = log_returns[signal_index - lookback:signal_index]
                safety, growth = close_values[:2] / cycle_budget
                fraction = choose_transfer(safety, growth, history, goals["safety_months"] - age, goals, model)
                if fraction or age in (0, goals["safety_months"]):
                    move = fraction * (open_values[1] if fraction > 0 else open_values[0])
                    target_values = open_values + np.array([move, -move, 0.0])
                    if age == goals["safety_months"]:
                        target_values[2], target_values[0] = target_values[0], 0.0
            if target_values is not None:
                positions, cash, turnover, trades = fill(
                    positions, cash, opens[i], target_values, commission, slippage
                )
                previous_fill = i
                if not benchmark and age == goals["safety_months"]:
                    target = cycle_budget * goals["safety_target"] / goals["initial_budget"]
                    goal_rows.append((dates[i], "safety", positions[2] * opens[i, 2] / target))

        value = positions @ closes[i] + cash
        daily_rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    daily = pd.DataFrame(daily_rows, index=dates[first:], columns=["return", "turnover", "trades"])
    goal_outcomes = pd.DataFrame(goal_rows, columns=["date", "goal", "funding_ratio"])
    return daily, goal_outcomes


def metrics(daily, reserve_returns):
    returns = daily["return"]
    excess = returns - reserve_returns.loc[returns.index]
    years = len(returns) / SESSIONS_PER_YEAR
    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    daily_sd, excess_sd = returns.std(), excess.std()
    return {
        "cagr": float(path[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(daily_sd * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / daily_sd * np.sqrt(SESSIONS_PER_YEAR)) if daily_sd > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_sd * np.sqrt(SESSIONS_PER_YEAR)) if excess_sd > 0 else None,
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def periods(daily, reserve_returns, oos_start):
    is_mask = daily.index < oos_start
    return {
        "is": metrics(daily.loc[is_mask], reserve_returns),
        "oos": metrics(daily.loc[~is_mask], reserve_returns),
        "full": metrics(daily, reserve_returns),
    }


def goal_diagnostics(outcomes):
    return {
        goal: {
            "due": int(len(group)),
            "met": int((group["funding_ratio"] >= 1.0).sum()),
            "mean_shortfall_fraction": float((1.0 - group["funding_ratio"]).clip(lower=0.0).mean()),
        }
        for goal, group in outcomes.groupby("goal")
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    config_dates = config["dates"]
    data_start, start, oos_start, end = (
        pd.Timestamp(config_dates[key]) for key in ("data_start", "backtest_start", "oos_start", "end")
    )
    goals, execution = config["goals"], config["execution"]
    if not data_start < start < oos_start < end:
        raise ValueError("Use ordered warm-up, sample, OOS and end dates")
    if type(execution["lag_sessions"]) is not int or execution["lag_sessions"] < 1:
        raise ValueError("Execution lag must be a positive number of sessions")
    if not 0 < goals["safety_months"] < goals["growth_months"]:
        raise ValueError("Safety must expire before growth")
    if not all(0.0 <= execution[key] < 10_000.0 for key in ("commission_bps", "slippage_bps")):
        raise ValueError("Costs and slippage must be in [0, 10000) bps")

    market = load_market(config, data_start, end)
    reserve_returns = market["close"]["reserve"].pct_change()
    is_market = market.loc[market.index < oos_start]
    variants = [
        (
            f"growth_to_safety_penalty={penalty:.2f}",
            {**config, "goals": {**goals, "growth_to_safety_penalty": penalty}},
        )
        for penalty in config["robustness"]["growth_to_safety_penalties"]
    ]
    multiplier = config["robustness"]["higher_cost_multiplier"]
    expensive_execution = {
        **execution,
        "commission_bps": multiplier * execution["commission_bps"],
        "slippage_bps": multiplier * execution["slippage_bps"],
    }
    variants.extend((
        (f"commission_and_slippage_x{multiplier:g}", {**config, "execution": expensive_execution}),
        ("no_goal_transfers", {**config, "model": {**config["model"], "transfer_fractions": []}}),
    ))
    print("ROBUSTNESS (IS ONLY)")
    trials = 0
    for label, variant in variants:
        daily, outcomes = simulate(is_market, variant, start)
        trials += 1
        print(f"{label}: " + json.dumps({
            **metrics(daily, reserve_returns), "goals": goal_diagnostics(outcomes)
        }, allow_nan=False), flush=True)

    official_daily, official_goals = simulate(market, config, start)
    trials += 1
    benchmark_daily, _ = simulate(market, config, start, benchmark=True)
    official = periods(official_daily, reserve_returns, oos_start)
    benchmark = periods(benchmark_daily, reserve_returns, oos_start)
    if any(official[key]["n_trades"] == 0 for key in ("is", "oos")):
        raise RuntimeError("Expected at least one strategy fill in each evaluation period")
    benchmark_weight = config["benchmark"]["growth_weight"]
    benchmark_name = (
        f"{benchmark_weight:.0%} {config['universe']['growth']} / "
        f"{1.0 - benchmark_weight:.0%} {config['universe']['safety']} monthly"
    )
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("GOAL_DIAGNOSTICS: " + json.dumps(goal_diagnostics(official_goals), allow_nan=False))
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK {benchmark_name} {period.upper()}: " + json.dumps(benchmark[period], allow_nan=False))
    print("已回测")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {
            "start": official_daily.index[0].date().isoformat(),
            "end": official_daily.index[-1].date().isoformat(),
        },
        **official,
        "benchmark": {"name": benchmark_name, **benchmark},
    }, allow_nan=False))


if __name__ == "__main__":
    main()

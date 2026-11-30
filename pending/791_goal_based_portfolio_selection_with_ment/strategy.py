"""C325, a discrete joint policy for two funding goals.

Paper: https://arxiv.org/abs/2506.06654
Author's MIT policy demonstrations: https://github.com/hanbingyan/goaldemo
License: https://github.com/hanbingyan/goaldemo/blob/main/LICENSE
Single-goal recursion reference (no license listed):
https://github.com/matimacazaga/goal_based_wealth_management/blob/master/main.py
https://srdas.github.io/Papers/GBWM_DP2.pdf
State-feedback comparison (MIT):
https://github.com/ArturSepp/GoalBasedAllocation/blob/main/src/goal_based_allocation/riccati_solver.py
https://pypi.org/project/goal-based-allocation/
https://goalbasedallocation.readthedocs.io/en/latest/getting-started.html
All solver and replay code is original.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

from numba import njit
import numpy as np
from numpy.polynomial.hermite import hermgauss
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
BILL_WEIGHTS = np.array([0.0, 0.0, 1.0])
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-adjusted open/close; "
    "explicit ex-date distributions credited at close"
)


def load_prices(cfg):
    tickers = [cfg["universe"][role] for role in ("equity", "bonds", "bills")]
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(cfg["end"]) + pd.Timedelta(days=1)).date()
    name = f"{'-'.join(tickers)}_{cfg['data_start']}_{end_exclusive}_daily.csv"
    path = cache / name
    fields = ["Open", "Close", "Distribution"]
    columns = pd.MultiIndex.from_product([tickers, fields])
    if path.exists():
        with path.open() as source:
            fetched_at = source.readline().strip().removeprefix("# fetched_at ")
            datetime.fromisoformat(fetched_at)
            frame = pd.read_csv(
                source, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip"
            )
        return check_prices(frame, columns, cfg), fetched_at

    with TemporaryDirectory(dir=cache) as provider_cache:
        yf.set_tz_cache_location(provider_cache)
        yf.config.debug.hide_exceptions = False
        frames = {}
        for ticker in tickers:
            for attempt in range(3):
                try:
                    raw = yf.Ticker(ticker).history(
                        start=cfg["data_start"], end=str(end_exclusive),
                        interval="1d", auto_adjust=False, actions=True, timeout=15,
                    )
                    if raw.empty:
                        raise ValueError(f"No daily prices for {ticker}")
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    sleep(2 ** attempt)
            raw.index = raw.index.tz_localize(None).normalize()
            raw["Distribution"] = raw["Dividends"] + raw.get("Capital Gains", 0.0)
            frames[ticker] = raw[fields]
    frame = check_prices(pd.concat(frames, axis=1), columns, cfg)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=cache, delete=False) as target:
        target.write(f"# fetched_at {fetched_at}\n")
        frame.to_csv(target)
        temp_name = Path(target.name)
    temp_name.replace(path)
    return frame, fetched_at


def check_prices(frame, columns, cfg):
    if frame.empty or not frame.columns.equals(columns):
        raise ValueError("Empty price data or unexpected price columns")
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
        raise ValueError("Daily prices need unique, increasing dates")
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Missing or nonfinite observations in the common ETF calendar")
    if any((frame.xs(field, axis=1, level=1) <= 0).any().any()
           for field in ("Open", "Close")):
        raise ValueError("Open and close prices must be positive")
    if (frame.xs("Distribution", axis=1, level=1) < 0).any().any():
        raise ValueError("Unexpected negative distribution")
    if (frame.index[0] > pd.Timestamp(cfg["data_start"]) + pd.Timedelta(days=7)
            or frame.index[-1] < pd.Timestamp(cfg["end"]) - pd.Timedelta(days=7)):
        raise ValueError("Requested price history is incomplete")
    return frame


def allocation_menu(divisions):
    return np.array([
        [equity / divisions, bonds / divisions, (divisions - equity - bonds) / divisions]
        for equity in range(divisions + 1)
        for bonds in range(divisions + 1 - equity)
    ])


def market_scenarios(history, model):
    """Approximate one-month joint returns in units of BIL."""
    nodes, mass = hermgauss(3)
    pairs = np.stack(np.meshgrid(nodes, nodes, indexing="ij"), axis=-1).reshape(-1, 2)
    probability = np.outer(mass, mass).ravel() / np.pi
    probability /= probability.sum()
    eigenvalues, eigenvectors = np.linalg.eigh(np.cov(history, rowvar=False))
    factor = eigenvectors * np.sqrt(2 * np.maximum(eigenvalues, 0))
    relative_gross = np.exp(pairs @ factor.T)
    fixed_gross = (1 + np.asarray(model["prior_annual_excess"])) ** (1 / 12)
    prior_weight = model["prior_weight"]
    mean_gross = (1 - prior_weight) * np.exp(history).mean(axis=0) + prior_weight * fixed_gross
    relative_gross *= mean_gross / (probability @ relative_gross)
    return np.column_stack([relative_gross, np.ones(len(pairs))]), probability


@njit
def joint_continuation(value, lower, fraction, probability):
    """Minimum expected continuation loss over the two portfolios' allocations."""
    n_choices, n_scenarios, size = lower.shape
    best = np.full((size, size), np.inf)
    for near_choice in range(n_choices):
        for far_choice in range(n_choices):
            for i in range(size):
                for j in range(size):
                    loss = 0.0
                    for scenario in range(n_scenarios):
                        x = lower[near_choice, scenario, i]
                        y = lower[far_choice, scenario, j]
                        a = fraction[near_choice, scenario, i]
                        b = fraction[far_choice, scenario, j]
                        low = (1 - b) * value[x, y] + b * value[x, y + 1]
                        high = (1 - b) * value[x + 1, y] + b * value[x + 1, y + 1]
                        loss += probability[scenario] * ((1 - a) * low + a * high)
                    if loss < best[i, j]:
                        best[i, j] = loss
    return best


@njit
def transfer_envelope(value, cost_into_near, cost_out_of_near):
    """Minimize over fund-preserving transfers along constant-total diagonals."""
    size = value.shape[0]
    result = value.copy()
    for total in range(2 * size - 1):
        first = max(0, total - size + 1)
        last = min(size - 1, total)
        best = np.inf
        for near in range(last, first - 1, -1):
            far = total - near
            best = min(value[near, far], best + cost_into_near)
            result[near, far] = best
        best = np.inf
        for near in range(first, last + 1):
            far = total - near
            best = min(value[near, far], best + cost_out_of_near)
            result[near, far] = min(result[near, far], best)
    return result


def grid_indices(values, step, size):
    location = np.clip(values / step, 0, size - 1)
    lower = np.minimum(location.astype(np.intp), size - 2)
    return lower, location - lower


def joint_action_losses(value, near, far, gross, probability, step):
    size = len(value)
    x, a = grid_indices(near[:, None, None] * gross, step, size)
    y, b = grid_indices(far[:, None, None] * gross, step, size)
    x, a = x[:, :, None, :], a[:, :, None, :]
    y, b = y[:, None, :, :], b[:, None, :, :]
    low = (1 - b) * value[x, y] + b * value[x, y + 1]
    high = (1 - b) * value[x + 1, y] + b * value[x + 1, y + 1]
    return ((1 - a) * low + a * high) @ probability


def goal_policy(near, far, months, history, model, menu):
    """Return the planned transfer in units of cycle wealth and both allocations."""
    near_target, far_target = model["targets"]
    into_near = model["far_to_near_penalty"]
    out_of_near = model["near_to_far_penalty"]
    priority = model["near_priority"]
    near_months, far_months = model["near_months"], model["far_months"]
    grid = np.linspace(0, model["wealth_grid_max"], model["wealth_grid_points"])
    step = grid[1]
    scenarios, probability = market_scenarios(history, model)
    gross = menu @ scenarios.T
    near_left = near_months - months
    far_left = far_months - max(near_months, months)

    far_value = np.maximum(far_target - grid, 0)
    far_next = far_value
    next_wealth = gross[:, :, None] * grid
    for _ in range(far_left):
        far_next = far_value
        projected = np.interp(next_wealth, grid, far_value)
        far_value = (projected * probability[None, :, None]).sum(axis=1).min(axis=0)

    if near_left < 0:
        loss = np.interp(far * gross, grid, far_next) @ probability
        choice = np.flatnonzero(loss <= loss.min() + 1e-12)[0]
        return 0.0, np.stack([BILL_WEIGHTS, menu[choice]])

    total = near + far
    proposed = np.r_[near, 0.0, total, near_target, total - far_target, grid, total - grid]
    near_after = np.clip(proposed, 0, total)
    far_after = total - near_after
    transfer = near_after - near
    penalty = into_near * np.maximum(transfer, 0) + out_of_near * np.maximum(-transfer, 0)

    if near_left == 0:
        settlement = priority * np.maximum(near_target - near_after, 0) + penalty
        projected = np.interp(far_after[:, None, None] * gross, grid, far_next)
        loss = settlement[:, None] + projected @ probability
        index, choice = np.argwhere(loss <= loss.min() + 1e-12)[0]
        return transfer[index], np.stack([BILL_WEIGHTS, menu[choice]])

    boundary = priority * np.maximum(near_target - grid, 0)[:, None] + far_value[None, :]
    value = transfer_envelope(boundary, into_near * step, out_of_near * step)
    lower, fraction = grid_indices(next_wealth, step, len(grid))
    for _ in range(near_left - 1):
        continuation = joint_continuation(value, lower, fraction, probability)
        value = transfer_envelope(continuation, into_near * step, out_of_near * step)
    loss = joint_action_losses(value, near_after, far_after, gross, probability, step)
    loss += penalty[:, None, None]
    index, near_choice, far_choice = np.argwhere(loss <= loss.min() + 1e-12)[0]
    return transfer[index], menu[[near_choice, far_choice]]


@dataclass
class Plan:
    signal: int
    phase: int
    base: float
    transfer_fraction: float
    weights: np.ndarray


def signal_plan(row, phase, closing_values, bill_index, base, history, model, menu):
    if phase == 0:
        total = closing_values.sum()
        base = total / bill_index
        first = model["initial_near_share"]
        closing_values = total * np.array([first, 1 - first, 0.0])
    near, far = closing_values[:2] / (base * bill_index)
    transfer, weights = goal_policy(near, far, phase, history, model, menu)
    donor = far if transfer > 0 else near
    fraction = np.clip(transfer / donor, -1, 1) if donor > 0 else 0.0
    return Plan(row, phase, base, fraction, np.vstack([weights, BILL_WEIGHTS]))


def rebalance(positions, cash, desired, cost_rate):
    """At the open, net asset trades across goals and solve the fee-inclusive budget."""
    total = positions.sum() + cash.sum()
    weights = desired / total
    current = positions.sum(axis=0)
    target_weights = weights.sum(axis=0)
    low, high = total * (1 - 2 * cost_rate), total
    for _ in range(44):
        middle = (low + high) / 2
        volume = np.abs(middle * target_weights - current).sum()
        if middle + cost_rate * volume > total:
            high = middle
        else:
            low = middle
    new_positions = weights * low
    changes = np.abs(new_positions.sum(axis=0) - current)
    spent = new_positions.sum() + cost_rate * changes.sum()
    if spent > total * (1 + 1e-12):
        raise ArithmeticError("Opening rebalance exceeded available funds")
    new_cash = np.maximum(total - spent, 0) * weights.sum(axis=1)
    return new_positions, new_cash, changes.sum() / total, int((changes > total * 1e-10).sum())


def replay(frame, cfg, end, benchmark=False):
    frame = frame.loc[:end]
    dates = frame.index
    opens = frame.xs("Open", axis=1, level=1).to_numpy()
    closes = frame.xs("Close", axis=1, level=1).to_numpy()
    distributions = frame.xs("Distribution", axis=1, level=1).to_numpy()
    prev_close = np.vstack([closes[0], closes[:-1]])
    close_gross = (closes + distributions) / prev_close
    bill_index = np.cumprod(close_gross[:, 2])
    relative_index = np.cumsum(np.log(close_gross[:, :2] / close_gross[:, 2, None]), axis=0)
    months = dates.to_period("M").asi8
    monthly_rows = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    monthly_returns = np.diff(relative_index[monthly_rows], axis=0)
    slot_by_row = dict(zip(monthly_rows, range(len(monthly_rows))))
    first_row = dates.searchsorted(pd.Timestamp(cfg["start"]))
    first_slot = monthly_rows.searchsorted(first_row)
    model = cfg["model"]
    lag = cfg["execution_lag_sessions"]
    cost_rate = (cfg["cost_bps"] + cfg["slippage_bps"]) / 10_000
    lookback = model["lookback_months"]
    menu = allocation_menu(model["allocation_divisions"])
    if not 0 <= cost_rate < 0.5 or lag < 1:
        raise ValueError("Invalid cost rate or execution lag")
    if first_slot == len(monthly_rows) or first_slot < lookback or first_row == 0:
        raise ValueError("Insufficient calendar or past monthly prices for the first signal")
    first_month = months[monthly_rows[first_slot]]

    positions = np.zeros((1 if benchmark else 3, 3))
    cash = np.zeros(len(positions))
    cash[0] = 1.0
    base = 0.0
    plan = None
    previous_value = 1.0
    daily_results = []
    first_share = model["initial_near_share"]

    for row in range(first_row, len(dates)):
        prior_positions = positions
        positions = prior_positions * (opens[row] / prev_close[row])
        opening_values = positions.sum(axis=1) + cash
        turnover, trades, transfer = 0.0, 0, 0.0
        near_gap, far_gap = np.nan, np.nan
        new_cycle, near_expires = False, False
        if plan is not None and row == plan.signal + lag:
            if not benchmark:
                assert plan.signal < row
                new_cycle = plan.phase == 0
                near_expires = plan.phase == model["near_months"]
                bill_open = bill_index[row - 1] * opens[row, 2] / prev_close[row, 2]
                if new_cycle:
                    if base > 0:
                        far_gap = max(model["targets"][1] - opening_values[1] / (base * bill_open), 0)
                    base = plan.base
                    opening_values = opening_values.sum() * np.array([first_share, 1 - first_share, 0.0])
                donor = 1 if plan.transfer_fraction > 0 else 0
                transfer = plan.transfer_fraction * opening_values[donor]
                opening_values[0] += transfer
                opening_values[1] -= transfer
                if near_expires:
                    opening_values[2] += opening_values[0]
                    opening_values[0] = 0.0
            desired = opening_values[:, None] * plan.weights
            positions, cash, turnover, trades = rebalance(positions, cash, desired, cost_rate)
            if near_expires:
                near_gap = max(model["targets"][0] - (positions[2].sum() + cash[2]) / (base * bill_open), 0)
            plan = None

        # Credit ex-date distributions to the sleeve that owned the prior close exposure.
        payout = prior_positions @ (distributions[row] / prev_close[row])
        if new_cycle:
            payout = payout.sum() * np.array([first_share, 1 - first_share, 0.0])
        if near_expires:
            payout[2] += payout[0]
            payout[0] = 0.0
        cash = cash + payout
        positions = positions * (closes[row] / opens[row])
        closing_values = positions.sum(axis=1) + cash
        value = closing_values.sum()
        if value <= 0 or (cash < 0).any() or (positions < 0).any():
            raise ArithmeticError("Replay requires positive wealth and long-only balances")
        daily_results.append((value / previous_value - 1, close_gross[row, 2] - 1,
                              turnover, trades, transfer, near_gap, far_gap))
        previous_value = value

        if row in slot_by_row:
            if plan is not None:
                raise ValueError("Execution lag overlaps two monthly signals")
            if benchmark:
                plan = Plan(row, -1, 0.0, 0.0, np.array([cfg["benchmark_weights"]]))
            else:
                slot = slot_by_row[row]
                history = monthly_returns[slot - lookback:slot]
                phase = (months[row] - first_month) % model["far_months"]
                plan = signal_plan(row, phase, closing_values, bill_index[row], base, history, model, menu)
    return pd.DataFrame(daily_results, index=dates[first_row:], columns=[
        "return", "risk_free", "turnover", "n_trades", "transfer", "near_gap", "far_gap",
    ])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["risk_free"].to_numpy()
    n = len(returns)
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / n) - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None
        ),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_config(cfg):
    model = cfg["model"]
    dates = [pd.Timestamp(cfg[key]) for key in ("data_start", "start", "is_end", "end")]
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Dates must be strictly increasing")
    if (not 0 < model["near_months"] < model["far_months"]
            or model["wealth_grid_points"] < 2 or model["allocation_divisions"] < 1
            or model["lookback_months"] < 2 or not 0 <= model["prior_weight"] <= 1
            or not 0 < model["initial_near_share"] < 1 or len(model["targets"]) != 2
            or model["wealth_grid_max"] <= max(model["targets"])
            or min(model["targets"]) <= 0
            or min(model["far_to_near_penalty"], model["near_to_far_penalty"]) < 0):
        raise ValueError("Invalid model parameters")
    weights = np.asarray(cfg["benchmark_weights"])
    if weights.shape != (3,) or (weights < 0).any() or not np.isclose(weights.sum(), 1):
        raise ValueError("Benchmark weights must be three long-only allocations summing to one")


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    validate_config(cfg)
    frame, fetched_at = load_prices(cfg)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    official = replay(frame, cfg, cfg["end"])
    benchmark = replay(frame, cfg, cfg["end"], benchmark=True)
    split = pd.Timestamp(cfg["is_end"])
    in_sample = official.loc[official.index <= split]
    out_sample = official.loc[official.index > split]
    if min(len(in_sample), len(out_sample)) < 2:
        raise ValueError("Two nonempty evaluation periods are required")
    results = {
        "strategy": cfg["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        "is": metrics(in_sample), "oos": metrics(out_sample),
        "full": metrics(official), "benchmark": metrics(benchmark),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos", "full")) == 0:
        raise RuntimeError("Official replay had a period without trades")
    print("已回测，确有交易，待审查", flush=True)
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}", flush=True)
    goal_outcomes = {
        goal: {"due": int(len(gaps)), "met": int((gaps <= 1e-12).sum()),
               "mean_gap": float(gaps.mean()) if len(gaps) else None}
        for goal in ("near", "far")
        for gaps in [official[f"{goal}_gap"].dropna()]
    }
    goal_outcomes["transfer_to_near"] = int((official["transfer"] > 1e-12).sum())
    goal_outcomes["transfer_to_far"] = int((official["transfer"] < -1e-12).sum())
    print(f"GOAL_DIAGNOSTICS: {json.dumps(goal_outcomes, allow_nan=False)}", flush=True)
    print("ROBUSTNESS (IS only, official configuration fixed)", flush=True)
    trials = 1
    for key in ("far_to_near_penalty", "near_to_far_penalty"):
        for value in cfg["robustness"][f"{key.removesuffix('penalty')}penalties"]:
            variant = {**cfg, "model": {**cfg["model"], key: value}}
            result = metrics(replay(frame, variant, cfg["is_end"]))
            trials += 1
            print(f"  {key}={value}: {json.dumps(result, allow_nan=False)}", flush=True)
    multiplier = cfg["robustness"]["cost_multiplier"]
    variant = {**cfg, "cost_bps": cfg["cost_bps"] * multiplier,
               "slippage_bps": cfg["slippage_bps"] * multiplier}
    result = metrics(replay(frame, variant, cfg["is_end"]))
    trials += 1
    print(f"  cost_and_slippage_x{multiplier}: {json.dumps(result, allow_nan=False)}", flush=True)
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

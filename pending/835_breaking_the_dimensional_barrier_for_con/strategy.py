"""Monthly cross-asset allocation with log-barrier CRRA utility.

Paper: Jeonggyu Huh, Jaegi Jeon, Hyeng Keun Koo, Byung Hwa Lim (2025),
Breaking the Dimensional Barrier for Constrained Dynamic Portfolio Choice.
https://arxiv.org/abs/2501.12600 (v6: https://arxiv.org/html/2501.12600v6).
Paper license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/.

Reference implementations (ideas only):
https://github.com/huhjeonggyu/PGDPO (companion paper, no license identified).
https://github.com/huhjeonggyu/PGDPO/blob/main/main.py (same repository).
https://github.com/huhjeonggyu/PGDPO/blob/main/analytical_solver.py (same repository).
https://github.com/PyPortfolio/PyPortfolioOpt (MIT).
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py (MIT).
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py (MIT).
https://pypi.org/project/pyportfolioopt/ (MIT).
https://www.quantconnect.com/forum/discussion/3216 (read-only, no code license identified).

Data source: Yahoo Finance daily ETF OHLC and distributions via yfinance.
"""

import json
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def load_raw_prices(tickers, data_start, end):
    """Return the untouched yfinance table and the original snapshot timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = sha256(f"yf-daily-actions-v1|{tickers}|{data_start}|{end}".encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_{cache_key}.csv"
    prefix = b"# fetched_at="

    if not cache_path.exists():
        import yfinance as yf

        # Keep yfinance's transient timezone and session metadata in the workspace.
        with TemporaryDirectory(dir=cache_dir) as metadata_dir:
            yf.set_tz_cache_location(metadata_dir)
            raw = yf.download(
                tickers=list(tickers), start=str(data_start), end=str(end + timedelta(days=1)),
                interval="1d", group_by="ticker", auto_adjust=False, actions=True,
                repair=False, keepna=True, ignore_tz=True, multi_level_index=True,
                progress=False, threads=4, timeout=15,
            )
        if raw is None or raw.empty or not isinstance(raw.columns, pd.MultiIndex):
            raise RuntimeError("Yahoo Finance did not return the ETF table")
        for ticker in tickers:
            if (ticker, "Open") not in raw or not raw[ticker, "Open"].notna().any():
                raise RuntimeError(f"Yahoo Finance did not return opens for {ticker}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table, not a CSV response. Preserve its full CSV serialization.
        body = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(prefix + fetched_at.encode("ascii") + b"\n" + body)
                temporary.close()
                temporary_path.replace(cache_path)
            finally:
                temporary_path.unlink(missing_ok=True)

    header, _, body = cache_path.read_bytes().partition(b"\n")
    if not header.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_path}")
    fetched_at = header[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(body), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, data_start, end):
    sessions = raw.index
    if (not isinstance(sessions, pd.DatetimeIndex) or sessions.has_duplicates
            or not sessions.is_monotonic_increasing or sessions.hasnans
            or not sessions.equals(sessions.normalize())):
        raise ValueError("Expected unique, increasing market dates in the Yahoo Finance table")
    if len(sessions) < 2 or sessions[0].date() < data_start or sessions[-1].date() != end:
        raise ValueError("Yahoo Finance table does not cover the configured sample end")

    def field(name):
        return raw.loc[:, [(ticker, name) for ticker in tickers]].to_numpy(dtype=float)

    opens, closes = field("Open"), field("Close")
    distributions = field("Dividends").copy()
    for column, ticker in enumerate(tickers):
        if (ticker, "Capital Gains") in raw:
            distributions[:, column] += raw[ticker, "Capital Gains"].to_numpy(dtype=float)
    if (not np.isfinite(opens).all() or (opens <= 0).any()
            or not np.isfinite(closes).all() or (closes <= 0).any()
            or not np.isfinite(distributions).all() or (distributions < 0).any()):
        raise ValueError("Missing or invalid ETF market data in the common session calendar")
    total_return_logs = np.full_like(closes, np.nan)
    total_return_logs[1:] = np.log((closes[1:] + distributions[1:]) / closes[:-1])
    return sessions, opens, closes, distributions, total_return_logs


def weight_constraints(risky_etfs, model):
    count = len(risky_etfs)
    asset_cap = float(model["asset_cap"])
    if not 0 < asset_cap <= 1:
        raise ValueError("Asset cap must be in (0, 1]")
    identity = np.eye(count)
    matrix = [*identity, *(-identity), -np.ones(count)]
    intercept = [*np.zeros(count), *np.full(count, asset_cap), 1.0]
    equal_weight_limit = min(asset_cap, 1.0 / count)
    for group in model["group_caps"].values():
        members, cap = group["tickers"], float(group["max_weight"])
        if not members or not set(members) <= set(risky_etfs) or not 0 < cap <= 1:
            raise ValueError("Invalid group cap or group members")
        row = -np.isin(risky_etfs, members).astype(float)
        matrix.append(row)
        intercept.append(cap)
        equal_weight_limit = min(equal_weight_limit, cap / -row.sum())
    return np.array(matrix), np.array(intercept), np.full(count, 0.5 * equal_weight_limit)


def solve_target(relative_returns, probabilities, constraints, gamma, barrier, annual_scale):
    """Maximize one-period CRRA utility plus logs of affine constraint slacks."""
    matrix, intercept, interior = constraints
    weights = interior.copy()
    utility_scale = annual_scale * probabilities

    def objective(gross, slacks):
        log_gross = np.log(gross)
        utility = log_gross if gamma == 1.0 else np.expm1((1.0 - gamma) * log_gross) / (1.0 - gamma)
        return utility_scale @ utility + barrier * np.log(slacks).sum()

    for _ in range(80):
        gross = 1.0 + relative_returns @ weights
        slacks = intercept + matrix @ weights
        gradient = relative_returns.T @ (utility_scale * gross ** (-gamma))
        gradient += barrier * (matrix.T @ (1.0 / slacks))
        utility_curvature = gamma * utility_scale * gross ** (-gamma - 1.0)
        curvature = relative_returns.T @ (utility_curvature[:, None] * relative_returns)
        curvature += barrier * (matrix.T @ (matrix / slacks[:, None] ** 2))
        step_direction = np.linalg.solve(curvature, gradient)
        directional_gain = gradient @ step_direction
        if directional_gain < 1e-14:
            return np.append(weights, 1.0 - weights.sum())

        slack_change = matrix @ step_direction
        shrinking = slack_change < 0.0
        max_step = np.min(-0.99 * slacks[shrinking] / slack_change[shrinking], initial=1.0)
        step = min(1.0, max_step)
        current_value = objective(gross, slacks)
        for _ in range(40):
            candidate = weights + step * step_direction
            next_gross = 1.0 + relative_returns @ candidate
            next_slacks = intercept + matrix @ candidate
            if (next_slacks.min() > 0.0 and next_gross.min() > 0.0
                    and objective(next_gross, next_slacks)
                    >= current_value + 1e-4 * step * directional_gain):
                weights = candidate
                break
            step *= 0.5
        else:
            raise RuntimeError("Log-barrier Newton line search did not converge")
    raise RuntimeError("Log-barrier optimizer exceeded the iteration limit")


def monthly_schedule(sessions, first_row, lag):
    months = sessions.to_period("M")
    return [(row - 1, row + lag - 1)
            for row in range(first_row, len(sessions) - lag + 1)
            if months[row] != months[row - 1]]


def build_targets(total_return_logs, schedule, constraints, model):
    lookback = model["lookback_sessions"]
    horizon = model["scenario_horizon_sessions"]
    half_life = model["scenario_half_life_sessions"]
    gamma, barrier = float(model["risk_aversion"]), float(model["barrier"])
    if not 1 <= horizon <= lookback or min(half_life, gamma, barrier) <= 0:
        raise ValueError("Invalid scenario or utility parameters")
    probabilities = np.exp2(-np.arange(lookback - horizon, -1, -1) / half_life)
    probabilities /= probabilities.sum()

    targets = {}
    for signal_row, fill_row in schedule:
        if signal_row < lookback or signal_row >= fill_row:
            raise ValueError("Signal requires a full historical window and a later fill")
        history = total_return_logs[signal_row - lookback + 1:signal_row + 1]
        cumulative = np.vstack((np.zeros(history.shape[1]), np.cumsum(history, axis=0)))
        scenario_logs = cumulative[horizon:] - cumulative[:-horizon]
        relative_returns = np.expm1(scenario_logs[:, :-1] - scenario_logs[:, [-1]])
        targets[fill_row] = solve_target(
            relative_returns, probabilities, constraints, gamma, barrier, SESSIONS_PER_YEAR / horizon,
        )
    return targets


def fill_at_open(values, cash, target, friction):
    """Find a post-cost invested value using only open marks and spendable cash."""
    spendable = cash + values.sum()
    low, high = 0.0, spendable
    for _ in range(48):
        mid = (low + high) / 2.0
        traded = np.abs(target * mid - values).sum()
        if mid + friction * traded <= spendable:
            low = mid
        else:
            high = mid
    new_values = target * low
    changes = new_values - values
    traded = np.abs(changes).sum()
    cash = spendable - (new_values.sum() + friction * traded)
    if cash < -1e-12 * spendable:
        raise RuntimeError("An opening rebalance exceeded the cash budget")
    return new_values, max(0.0, cash), traded, int(np.count_nonzero(np.abs(changes) > 1e-10))


def simulate(sessions, opens, closes, distributions, first_row, targets, friction, cash_lag):
    positions = np.zeros(opens.shape[1])
    cash, pending, previous_value = 1.0, 0.0, 1.0
    cash_due = np.zeros(len(sessions) + cash_lag)
    rows = []
    for row in range(first_row, len(sessions)):
        # Only distributions already accrued on earlier sessions can fund a purchase.
        cash += cash_due[row]
        pending -= cash_due[row]
        carried_positions = positions
        positions = carried_positions * opens[row] / closes[row - 1]
        prefill_value = cash + pending + positions.sum()
        turnover, trades = 0.0, 0
        if row in targets:
            positions, cash, traded, trades = fill_at_open(positions, cash, targets[row], friction)
            turnover = traded / prefill_value
        positions = positions * closes[row] / opens[row]

        # Ex-date entitlement belongs to the shares carried from the preceding close.
        accrued = (carried_positions / closes[row - 1]) @ distributions[row]
        cash_due[row + cash_lag] += accrued
        pending += accrued
        value = cash + pending + positions.sum()
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=sessions[first_row:], columns=["return", "turnover", "trades"])


def metrics(daily, cash_returns):
    returns = daily["return"]
    excess = returns - cash_returns.reindex(daily.index)
    values = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    years = len(returns) / SESSIONS_PER_YEAR
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(values[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1.0).min()),
        "total_return": float(values[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    sample, model, execution = config["sample"], config["model"], config["execution"]
    if not sample["data_start"] < sample["start"] < sample["is_end"] < sample["end"]:
        raise ValueError("Dates must be in warm-up, start, IS end, and sample end order")
    risky_etfs = config["risky_etfs"]
    tickers = (*risky_etfs, config["cash_proxy"])
    if not risky_etfs or len(set(tickers)) != len(tickers):
        raise ValueError("The universe needs distinct risky ETFs and a distinct cash proxy")
    lag, cash_lag = execution["lag_sessions"], execution["distribution_cash_lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost + slippage) / 10_000.0
    multiplier = config["robustness"]["friction_multiplier"]
    if (lag < 1 or cash_lag < 1 or min(cost, slippage) < 0 or multiplier <= 1
            or not 0 <= friction * multiplier < 1):
        raise ValueError("Execution lags or costs are outside their supported bounds")

    raw, fetched_at = load_raw_prices(tickers, sample["data_start"], sample["end"])
    sessions, opens, closes, distributions, total_return_logs = prepare_prices(
        raw, tickers, sample["data_start"], sample["end"],
    )
    first_row = sessions.searchsorted(pd.Timestamp(sample["start"]))
    is_stop = sessions.searchsorted(pd.Timestamp(sample["is_end"]), side="right")
    if not 0 < first_row < is_stop - 1 < len(sessions) - 2:
        raise ValueError("Need a pre-start session and at least two sessions in both periods")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; cash distributions accrued "
          "separately; no backward dividend adjustment", flush=True)
    constraints = weight_constraints(risky_etfs, model)
    cash_returns = pd.Series(np.expm1(total_return_logs[1:, -1]), index=sessions[1:])
    is_sessions = sessions[:is_stop]
    is_schedule = monthly_schedule(is_sessions, first_row, lag)
    trials = 0
    print("ROBUSTNESS (IS ONLY)", flush=True)
    for barrier in config["robustness"]["barriers"]:
        targets = build_targets(total_return_logs[:is_stop], is_schedule, constraints,
                                model | {"barrier": barrier})
        daily = simulate(is_sessions, opens[:is_stop], closes[:is_stop], distributions[:is_stop],
                         first_row, targets, friction, cash_lag)
        trials += 1
        print(f"barrier={barrier}: " + json.dumps(metrics(daily, cash_returns), allow_nan=False))
    is_targets = build_targets(total_return_logs[:is_stop], is_schedule, constraints, model)
    daily = simulate(is_sessions, opens[:is_stop], closes[:is_stop], distributions[:is_stop],
                     first_row, is_targets, friction * multiplier, cash_lag)
    trials += 1
    print(f"friction_multiplier={multiplier}: " + json.dumps(metrics(daily, cash_returns), allow_nan=False))

    schedule = monthly_schedule(sessions, first_row, lag)
    targets = build_targets(total_return_logs, schedule, constraints, model)
    if not all(np.array_equal(targets[row], weights) for row, weights in is_targets.items()):
        raise RuntimeError("Adding OOS data changed an IS target")
    daily_results = simulate(sessions, opens, closes, distributions, first_row, targets, friction, cash_lag)
    trials += 1

    reference = config["benchmark_weights"]
    benchmark_weights = np.array([reference.get(ticker, 0.0) for ticker in tickers])
    if (not set(reference) <= set(tickers) or (benchmark_weights < 0.0).any()
            or not np.isclose(benchmark_weights.sum(), 1.0, rtol=0, atol=1e-12)):
        raise ValueError("Benchmark weights must form a long-only portfolio in the universe")
    benchmark = simulate(sessions, opens, closes, distributions, first_row,
                         dict.fromkeys(targets, benchmark_weights), friction, cash_lag)
    dates = daily_results.index
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[0].date().isoformat(), "end": dates[-1].date().isoformat()},
    }
    split = is_stop - first_row
    for name, period in (("is", slice(None, split)), ("oos", slice(split, None)),
                         ("full", slice(None))):
        daily = daily_results.iloc[period]
        results[name] = metrics(daily, cash_returns)
        comparison = metrics(benchmark.iloc[period], cash_returns)
        print(f"{name.upper()} STRATEGY {daily.index[0].date()} to {daily.index[-1].date()}: "
              + json.dumps(results[name], allow_nan=False))
        print(f"{name.upper()} BENCHMARK: " + json.dumps(comparison, allow_nan=False))
    results["benchmark"] = {"weights": reference, **comparison}
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected executed trades in both IS and OOS")
    print("LOOK_AHEAD_CHECK: Month-end public closes and ex-date distributions only; "
          "lagged open sizing; split-adjusted ratios and delayed distribution cash; "
          "IS-only sensitivity and identical IS targets with and without OOS rows.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测 · 待审")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

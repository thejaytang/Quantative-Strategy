"""Monthly equal volatility risk budgeting with delayed close execution."""

import json
import math
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def load_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    date_keys = ("download_start", "start", "is_end", "end")
    dates = [pd.Timestamp(config[key]) for key in date_keys]
    if not all(before < after for before, after in zip(dates, dates[1:])):
        raise ValueError("Dates must satisfy download_start < start < is_end < end.")
    config.update(zip(date_keys, dates))

    symbols = [*config["universe"], config["risk_free_ticker"]]
    if len(symbols) < 3 or len(set(symbols)) != len(symbols) or any(
        not re.fullmatch(r"[A-Z][A-Z0-9.]{0,9}", symbol) for symbol in symbols
    ):
        raise ValueError("Set distinct US ETF symbols for the universe and BIL proxy.")
    if config["risk_free_ticker"] != "BIL":
        raise ValueError("This strategy uses BIL for excess Sharpe.")
    lag = config["signal_lag_sessions"]
    if config["rebalance"] != "month_end" or type(lag) is not int or lag < 1:
        raise ValueError("Use month_end signals and a lag of at least one session.")
    fees, slippage = config["fees_bps"], config["slippage_bps"]
    stress_fees = config["robustness"]["higher_fees_bps"]
    if not (0 <= fees < stress_fees and 0 <= slippage and stress_fees + slippage < 10_000):
        raise ValueError("Check fees, slippage and the higher-fee case.")
    solver = config["solver"]
    if not (0 < solver["contraction"] < 1 and 0 < solver["relative_tolerance"] < 1):
        raise ValueError("Solver contraction and tolerance must be between zero and one.")
    if type(solver["max_iterations"]) is not int or solver["max_iterations"] < 1:
        raise ValueError("The solver requires a positive iteration limit.")
    lookbacks = [config["lookback_sessions"], *config["robustness"]["lookback_sessions"]]
    if any(type(value) is not int or value <= len(config["universe"]) for value in lookbacks):
        raise ValueError("Each covariance lookback must be an integer exceeding the universe size.")
    if len(lookbacks) < 3 or len(set(lookbacks)) != len(lookbacks):
        raise ValueError("Set at least two distinct sensitivity lookbacks besides the default.")
    return config


def validate_prices(prices, config):
    universe = config["universe"]
    dates = prices.index
    if dates.empty or dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique ascending daily price dates.")
    if dates[0] < config["download_start"] or dates[-1] > config["end"]:
        raise ValueError("Price dates fall outside the requested download window.")
    sample = dates[dates >= config["start"]]
    if (sample.empty or sample[0] - config["start"] > pd.Timedelta(days=7)
            or config["end"] - sample[-1] > pd.Timedelta(days=7)):
        raise ValueError("Price history does not cover the requested backtest.")

    asset_prices = prices[universe].to_numpy(dtype=float)
    first_sample_row = dates.get_loc(sample[0])
    if first_sample_row == 0:
        raise ValueError("The evaluation requires prices before the first return day.")
    cash_prices = prices[config["risk_free_ticker"]].iloc[first_sample_row - 1:]
    for values, label in ((asset_prices, "universe"), (cash_prices.to_numpy(), "BIL")):
        if not np.isfinite(values).all() or np.any(values <= 0):
            raise ValueError(f"Missing or invalid adjusted closes for {label}.")


def load_prices(config):
    tickers = [*config["universe"], config["risk_free_ticker"]]
    start, end = config["download_start"], config["end"]
    cache_name = f"adjusted_close_{start.date()}_{end.date()}_{'-'.join(tickers)}.csv"
    CACHE_DIR.mkdir(exist_ok=True)
    path = CACHE_DIR / cache_name
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            fetched_at = stream.readline().strip().removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, index_col="Date", parse_dates=["Date"])
        prices = prices[tickers]
        validate_prices(prices, config)
        return prices, fetched_at

    with TemporaryDirectory(prefix="yfinance-", dir=CACHE_DIR) as client_cache:
        yf.set_tz_cache_location(client_cache)
        raw = yf.download(
            tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
            interval="1d", auto_adjust=True, ignore_tz=True, actions=False, keepna=True,
            threads=False, progress=False, timeout=10,
        )
    if raw is None or raw.empty or "Close" not in raw.columns.get_level_values(0):
        raise RuntimeError("Yahoo Finance returned no adjusted daily closes.")
    prices = raw["Close"][tickers].rename_axis("Date").sort_index()
    validate_prices(prices, config)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Only expose the completed cache file to later or concurrent readers.
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE_DIR, delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(f"# fetched_at={fetched_at}\n")
            prices.to_csv(stream)
            stream.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def risk_budget_weights(covariance, solver):
    """Solve the paper's simplex fixed point using the feasible residual quartic."""
    volatilities = np.sqrt(np.diag(covariance))
    if not np.isfinite(volatilities).all() or np.any(volatilities <= 0):
        raise ValueError("Risk budgeting requires positive asset volatilities.")
    covariance = covariance / covariance.diagonal().max()
    np.linalg.cholesky(covariance)
    weights = 1 / volatilities
    weights /= weights.sum()
    budget = np.full(len(weights), 1 / len(weights))

    for iteration in range(solver["max_iterations"] + 1):
        marginal = covariance @ weights
        contributions = weights * marginal
        variance = contributions.sum()
        residual = contributions - budget * variance
        norm = np.linalg.norm(residual)
        if norm <= solver["relative_tolerance"] * variance:
            return weights
        if iteration == solver["max_iterations"]:
            break

        # Δ(w + kΔ(w)) / ||Δ(w)|| = direction + k*slope + k²*curvature.
        direction = residual / norm
        marginal_direction = covariance @ direction
        slope = (weights * marginal_direction + direction * marginal
                 - 2 * budget * (weights @ marginal_direction))
        curvature = norm * (direction * marginal_direction
                            - budget * (direction @ marginal_direction))
        # Roots of half the derivative of the squared residual quartic.
        stationary = np.roots([
            2 * (curvature @ curvature),
            3 * (slope @ curvature),
            slope @ slope + 2 * (direction @ curvature),
            direction @ slope,
        ])
        positive = residual > 0
        negative = residual < 0
        lower = -0.995 * np.min(weights[positive] / residual[positive])
        upper = -0.995 * np.min(weights[negative] / residual[negative])
        candidates = [lower, upper, *(
            root.real for root in stationary if abs(root.imag) < 1e-9 and lower < root.real < upper
        )]

        def residual_ratio(step):
            return np.linalg.norm(direction + step * (slope + step * curvature))

        step = min(candidates, key=residual_ratio)
        if residual_ratio(step) >= 1:
            raise RuntimeError("The fixed-point residual did not decrease inside the simplex.")
        # If the requested contraction is feasible, prefer the half-step when it also meets it.
        if residual_ratio(step / 2) <= solver["contraction"]:
            step /= 2
        weights += step * residual
        weights /= weights.sum()

    raise RuntimeError("The fixed-point solver exceeded its iteration limit.")


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    return {
        int(signal_row + lag): int(signal_row)
        for signal_row in month_ends
        if signal_row + lag < len(dates) and dates[signal_row + lag] >= start
    }


def monthly_targets(asset_returns, schedule, lookback, solver):
    targets = {}
    for fill_row, signal_row in schedule.items():
        begin = signal_row - lookback + 1
        signal_date = asset_returns.index[signal_row].date()
        if begin < 1:
            raise ValueError(f"Insufficient warmup for the {signal_date} signal.")
        window = asset_returns.iloc[begin:signal_row + 1].to_numpy()
        try:
            targets[fill_row] = risk_budget_weights(np.cov(window, rowvar=False), solver)
        except (ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
            raise RuntimeError(f"Risk budgeting failed for the {signal_date} signal: {exc}") from exc
    return targets


def rebalance(drifted, target, cost_rate):
    # After costs, target weights apply to the reduced value. Solve the funding equation.
    lower, upper = 0.0, 1.0
    for _ in range(48):
        remaining = (lower + upper) / 2
        turnover = np.abs(remaining * target - drifted).sum()
        if remaining + turnover * cost_rate > 1:
            upper = remaining
        else:
            lower = remaining
    remaining = (lower + upper) / 2
    changes = np.abs(remaining * target - drifted)
    turnover = float(changes.sum())
    n_trades = np.count_nonzero(changes > 1e-12)
    return 1 - cost_rate * turnover, turnover, n_trades


def simulate(asset_returns, start, targets, fees_bps, slippage_bps):
    dates = asset_returns.index
    first_row = dates.searchsorted(start)
    observations = asset_returns.to_numpy()
    weights = np.zeros(asset_returns.shape[1])
    cost_rate = (fees_bps + slippage_bps) / 10_000
    records = []
    for row in range(first_row, len(dates)):
        # Existing weights earn the entire close-to-close move before the fill.
        grown = weights * (1 + observations[row])
        gross_growth = 1 + weights @ observations[row]
        weights = grown / gross_growth
        turnover, n_trades = 0.0, 0
        if row in targets:
            target = targets[row]
            remaining, turnover, n_trades = rebalance(weights, target, cost_rate)
            gross_growth *= remaining
            weights = target
        records.append((gross_growth - 1, turnover, n_trades))
    return pd.DataFrame(records, index=dates[first_row:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reporting period requires at least two return days.")
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    peak = np.maximum.accumulate(growth)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = math.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / peak - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], cash_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def print_metrics(label, stats):
    print(f"{label:<47}" + "".join(
        f"{value:>15}" if value is None or isinstance(value, int) else f"{value:>15.6f}"
        for value in stats.values()
    ))


def main():
    config = load_config()
    prices, fetched_at = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return proxy (dividends and splits)")

    returns = prices.pct_change(fill_method=None)
    asset_returns = returns[config["universe"]]
    cash_returns = returns[config["risk_free_ticker"]]
    start, is_end = config["start"], config["is_end"]
    lag = config["signal_lag_sessions"]
    lookback, solver = config["lookback_sessions"], config["solver"]
    fees, slippage = config["fees_bps"], config["slippage_bps"]
    is_returns = asset_returns.loc[:is_end]
    is_schedule = monthly_schedule(is_returns.index, start, lag)
    if not is_schedule:
        raise ValueError("No eligible month-end execution in the in-sample period.")
    schedule = monthly_schedule(asset_returns.index, start, lag)
    targets = monthly_targets(asset_returns, schedule, lookback, solver)
    official = simulate(asset_returns, start, targets, fees, slippage)
    equal_weight = np.full(asset_returns.shape[1], 1 / asset_returns.shape[1])
    benchmark_targets = dict.fromkeys(schedule, equal_weight)
    benchmark = simulate(asset_returns, start, benchmark_targets, fees, slippage)

    stats = period_metrics(official, cash_returns, is_end)
    stats["benchmark"] = {
        "name": "Monthly equal weight, same ETFs",
        **period_metrics(benchmark, cash_returns, is_end),
    }
    columns = "".join(f"{key:>15}" for key in stats["full"])
    print(f"{'Specification / period':<47}{columns}")
    for period in ("is", "oos", "full"):
        print_metrics(f"Strategy {period.upper()}", stats[period])
        print_metrics(f"Equal-weight benchmark {period.upper()}", stats["benchmark"][period])

    print("ROBUSTNESS (IS only)")
    print_metrics(f"Default ({lookback} sessions, {fees:g}+{slippage:g} bps)", stats["is"])
    combinations = {(lookback, fees, slippage)}
    for other_lookback in config["robustness"]["lookback_sessions"]:
        combinations.add((other_lookback, fees, slippage))
        other_targets = monthly_targets(is_returns, is_schedule, other_lookback, solver)
        result = simulate(is_returns, start, other_targets, fees, slippage)
        print_metrics(f"Lookback sensitivity ({other_lookback} sessions)", metrics(result, cash_returns))
    higher_fees = config["robustness"]["higher_fees_bps"]
    combinations.add((lookback, higher_fees, slippage))
    is_targets = {row: targets[row] for row in is_schedule}
    higher_cost = simulate(is_returns, start, is_targets, higher_fees, slippage)
    print_metrics(f"Higher fees ({higher_fees:g}+{slippage:g} bps)", metrics(higher_cost, cash_returns))
    print(f"PARAM_COMBOS_TRIED: {len(combinations)}")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **stats,
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def time_limit(_signum, _frame):
    raise SystemExit("Backtest exceeded 14 minutes.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

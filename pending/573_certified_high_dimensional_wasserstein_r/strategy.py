"""Monthly Wasserstein robust log-utility allocation for research."""

import signal

if __name__ == "__main__":
    # Bound wall time even if a request or native solver call stalls.
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(840)

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, linprog
from scipy.sparse import block_diag, csr_matrix, eye, hstack, vstack


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
ANNUAL_SESSIONS = 252


def load_closes(tickers, benchmark, start, end):
    """Load a complete panel of adjusted closes on SPY sessions."""
    CACHE.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    key = json.dumps(["yf-adjusted-close-v1", tickers, start_text, end_exclusive])
    cache_path = CACHE / f"closes_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"

    if cache_path.exists():
        with cache_path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip().removeprefix("# ")
            datetime.fromisoformat(fetched_at)
            closes = pd.read_csv(
                source, index_col="Date", parse_dates=["Date"],
                converters=dict.fromkeys(tickers, float),
            )
    else:
        with TemporaryDirectory(dir=CACHE, prefix="yahoo_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            quotes = yf.download(
                tickers, start=start_text, end=end_exclusive, interval="1d",
                auto_adjust=True, actions=False, ignore_tz=True,
                progress=False, threads=4, timeout=10, multi_level_index=True,
            )
        if quotes is None or quotes.empty:
            raise RuntimeError("Yahoo Finance returned no daily price data.")
        closes = quotes["Close"].rename_axis("Date")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    closes = closes.reindex(columns=tickers).sort_index()
    if closes.empty or closes.index.has_duplicates:
        raise RuntimeError("Missing dates or duplicate sessions in the price panel.")
    if not (start <= closes.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= closes.index[-1] <= end):
        raise RuntimeError("Yahoo Finance price coverage does not span the requested dates.")
    values = closes.to_numpy(dtype=float)
    bad_rows, bad_columns = np.where(~np.isfinite(values) | (values <= 0))
    if len(bad_rows):
        date = closes.index[bad_rows[0]].date()
        ticker = tickers[bad_columns[0]]
        raise RuntimeError(f"Invalid or missing adjusted close for {ticker} on {date} in the {benchmark} panel.")

    if not cache_path.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as target:
            temporary_path = Path(target.name)
            try:
                target.write(f"# {fetched_at}\n")
                closes.to_csv(target)
                target.close()
                temporary_path.replace(cache_path)
            finally:
                temporary_path.unlink(missing_ok=True)
    return closes, fetched_at


def robust_weights(scenarios, radius, tolerance):
    """Solve the box-specialized LP in Corollary 3.7, equation (9)."""
    sample_count, asset_count = scenarios.shape
    lower, upper = float(scenarios.min()), float(scenarios.max())
    if lower <= -1.0:
        raise ValueError("Log utility requires all support returns to exceed -100%.")

    # The paper's Lipschitz error bound is L * step**2 / 8, with L = (1 + lower)**-2.
    max_step = np.sqrt(8 * tolerance) * (1 + lower)
    intervals = max(1, int(np.ceil((upper - lower) / max_step)))
    tangent_points = np.linspace(lower, upper, intervals + 1)
    slopes = 1.0 / (1.0 + tangent_points)
    intercepts = np.log1p(tangent_points) - slopes * tangent_points
    plane_count = len(slopes)

    # Decision variables, in order: weights, transport multiplier, sample values, support slacks.
    sample_rows = sample_count * plane_count
    link_rows = asset_count * plane_count
    sample_eye = eye(sample_count, format="csr")
    asset_eye = eye(asset_count, format="csr")
    distances = csr_matrix(scenarios - lower)
    # a_j - slope_m * (w . x_j) + s_m . (x_j - lower) <= intercept_m
    sample_constraints = hstack([
        csr_matrix((-slopes[:, None, None] * scenarios).reshape(sample_rows, asset_count)),
        csr_matrix((sample_rows, 1)),
        vstack([sample_eye] * plane_count),
        block_diag([distances] * plane_count),
    ], format="csr")
    # slope_m * w_i - lambda - s_mi <= 0
    link_constraints = hstack([
        vstack([slope * asset_eye for slope in slopes]),
        csr_matrix(np.full((link_rows, 1), -1.0)),
        csr_matrix((link_rows, sample_count)),
        -eye(link_rows, format="csr"),
    ], format="csr")
    objective = np.r_[np.zeros(asset_count), radius, np.full(sample_count, -1.0 / sample_count), np.zeros(link_rows)]
    simplex = csr_matrix(
        (np.ones(asset_count), (np.zeros(asset_count, dtype=int), np.arange(asset_count))),
        shape=(1, len(objective)),
    )
    result = linprog(
        objective,
        A_ub=vstack([sample_constraints, link_constraints], format="csr"),
        b_ub=np.r_[np.repeat(intercepts, sample_count), np.zeros(link_rows)],
        A_eq=simplex, b_eq=[1.0],
        bounds=[(0, 1)] * asset_count + [(0, None)] + [(None, None)] * sample_count + [(0, None)] * link_rows,
        method="highs", options={"time_limit": 5.0},
    )
    if not result.success:
        raise RuntimeError(f"Wasserstein linear program failed: {result.message}")
    weights = result.x[:asset_count].clip(0.0, 1.0)
    return weights / weights.sum()


def rebalance_targets(asset_returns, start, lookback, radius, tolerance, lag):
    dates = asset_returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        first_row = signal_row - lookback + 1
        if first_row < 0:
            raise ValueError(f"Insufficient warm-up for the {dates[signal_row].date()} signal.")
        scenarios = asset_returns.iloc[first_row:signal_row + 1].to_numpy()
        try:
            targets[dates[fill_row]] = robust_weights(scenarios, radius, tolerance)
        except RuntimeError as error:
            raise RuntimeError(f"Signal on {dates[signal_row].date()}: {error}") from error
    if not targets:
        raise ValueError("No monthly executions in the evaluation window.")
    return targets


def simulate(asset_returns, targets, fee_rate):
    """Apply close-to-close returns using old weights until the execution close."""
    weights = np.zeros(asset_returns.shape[1])
    daily_rows = []
    for date, returns in zip(asset_returns.index, asset_returns.to_numpy()):
        marked_positions = weights * (1.0 + returns)
        gross_growth = 1.0 + float(weights @ returns)
        weights = marked_positions / gross_growth
        turnover, trades, remaining = 0.0, 0, 1.0
        if date in targets:
            target_weights = targets[date]
            if fee_rate:
                # Solve for the fraction left after paying the fee on actual traded notional.
                def fee_balance(fraction):
                    return fraction + fee_rate * np.abs(fraction * target_weights - weights).sum() - 1.0

                remaining = brentq(fee_balance, 0.0, 1.0)
            trades_by_asset = np.abs(remaining * target_weights - weights)
            turnover = float(trades_by_asset.sum())
            trades = int(np.count_nonzero(trades_by_asset > 1e-10))
            weights = target_weights
        daily_rows.append((gross_growth * remaining - 1.0, turnover, trades))
    return pd.DataFrame(daily_rows, index=asset_returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period must have at least two trading sessions.")
    excess = returns - risk_free_returns.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    sqrt_sessions = np.sqrt(ANNUAL_SESSIONS)
    return {
        "cagr": float(growth[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1.0),
        "ann_vol": float(vol * sqrt_sessions),
        "sharpe": float(returns.mean() / vol * sqrt_sessions) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * sqrt_sessions) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run_strategy(asset_returns, start, model, execution):
    targets = rebalance_targets(
        asset_returns, start, model["lookback_sessions"], model["wasserstein_radius"],
        model["utility_tolerance"], execution["lag_sessions"],
    )
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    return simulate(asset_returns.loc[start:], targets, fee_rate)


def period_metrics(daily_results, risk_free_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    start, is_end = dates["start"], dates["is_end"]
    if not dates["price_start"] < start <= is_end < dates["end"]:
        raise ValueError("Dates must follow price_start < start <= is_end < end.")

    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free = config["risk_free_proxy"]
    if len(universe) != len(set(universe)) or benchmark in universe or risk_free not in universe:
        raise ValueError("The universe needs unique assets, including the cash proxy, and a separate benchmark.")

    model, execution, robustness = config["model"], config["execution"], config["robustness"]
    if robustness["high_cost_bps"] <= execution["cost_bps"]:
        raise ValueError("The higher-cost case must raise the transaction cost.")
    cases = [
        (f"radius_{radius}", {**model, "wasserstein_radius": radius}, execution)
        for radius in robustness["wasserstein_radii"]
    ] + [
        (f"lookback_{lookback}", {**model, "lookback_sessions": lookback}, execution)
        for lookback in robustness["lookback_sessions"]
    ] + [("higher_cost", model, {**execution, "cost_bps": robustness["high_cost_bps"]})]
    trials = [("default", model, execution), *cases]
    signatures = set()
    for _, trial_model, trial_execution in trials:
        lookback = trial_model["lookback_sessions"]
        radius = trial_model["wasserstein_radius"]
        tolerance = trial_model["utility_tolerance"]
        lag = trial_execution["lag_sessions"]
        cost, slippage = trial_execution["cost_bps"], trial_execution["slippage_bps"]
        if type(lookback) is not int or lookback < 2 or type(lag) is not int or lag < 1:
            raise ValueError("Lookback must be at least two sessions and execution lag at least one session.")
        if not (np.isfinite(radius) and radius >= 0 and np.isfinite(tolerance) and tolerance > 0
                and cost >= 0 and slippage >= 0 and cost + slippage < 10_000):
            raise ValueError("Radius and fees must be finite and nonnegative, with positive utility tolerance and fees below 100%.")
        signatures.add((lookback, radius, tolerance, lag, cost, slippage))
    if len(signatures) != len(trials):
        raise ValueError("Each configured robustness case must define a distinct strategy specification.")

    closes, fetched_at = load_closes([*universe, benchmark], benchmark, dates["price_start"], dates["end"])
    returns = closes.pct_change(fill_method=None).iloc[1:]
    risk_free_returns = returns[risk_free]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, dividend- and split-adjusted closes (total return)", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    is_returns = returns.loc[:is_end]
    for name, trial_model, trial_execution in cases:
        daily_results = run_strategy(is_returns[universe], start, trial_model, trial_execution)
        summary = metrics(daily_results, is_returns[risk_free])
        print(f"ROBUSTNESS_IS {name}: {json.dumps(summary, allow_nan=False)}", flush=True)

    daily_results = run_strategy(returns[universe], start, model, execution)
    benchmark_returns = returns.loc[start:, [benchmark]]
    benchmark_targets = {benchmark_returns.index[0]: np.ones(1)}
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    benchmark_results = simulate(benchmark_returns, benchmark_targets, fee_rate)
    results = period_metrics(daily_results, risk_free_returns, is_end)
    benchmark_metrics = period_metrics(benchmark_results, risk_free_returns, is_end)
    data_range = {"start": daily_results.index[0].date().isoformat(), "end": daily_results.index[-1].date().isoformat()}
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    for period, summary in results.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {period.upper()}: {json.dumps(benchmark_metrics[period], allow_nan=False)}")
    output = {
        "strategy": config["strategy"], "data_range": data_range,
        **results, "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    main()

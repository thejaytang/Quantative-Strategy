"""Research backtest for sparse, low-frequency index tracking."""

import json
import signal
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import linprog
from scipy.sparse import csc_matrix, eye, hstack, vstack


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Adj Close", "Close", "Volume"]


def load_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    if not dates["data_start"] < dates["start"] < dates["oos_start"] <= dates["end"]:
        raise ValueError("Expected data_start < start < oos_start <= end")
    model = config["model"]
    execution = config["execution"]
    sizes = [model["cardinality"], *config["robustness"]["cardinalities"]]
    fractions = [model["uncertainty_fraction"], *config["robustness"]["uncertainty_fractions"]]
    symbols = [config["benchmark"], config["risk_free_proxy"], *config["universe"]]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Universe, benchmark and risk-free symbols must be distinct")
    if not 2 <= min(sizes) <= max(sizes) <= model["liquidity_top_n"] <= len(config["universe"]):
        raise ValueError("Cardinalities must fit inside the liquidity screen and universe")
    if not 0 < model["min_weight"] <= model["max_weight"] <= 1:
        raise ValueError("Invalid position bounds")
    if max(sizes) * model["min_weight"] > 1 or 2 * model["max_weight"] < 1:
        raise ValueError("Position bounds must permit the two-name seed and final portfolio")
    if not all(0 <= fraction <= 1 for fraction in fractions):
        raise ValueError("Uncertainty fractions must be in [0, 1]")
    if (
        model["correlation_block_days"] < 3
        or model["lookback_days"] < 2 * model["correlation_block_days"]
        or model["liquidity_days"] < 1
        or model["candidates_per_step"] < 1
        or model["tracking_loss_scale"] <= 0
    ):
        raise ValueError("Invalid lookback or search settings")
    if execution["lag_sessions"] < 1 or execution["rebalance_months"] < 1:
        raise ValueError("The execution lag and rebalance interval must be positive")
    if config["robustness"]["high_cost_bps"] <= execution["cost_bps"]:
        raise ValueError("The cost sensitivity must increase the base transaction cost")
    for cost in (execution["cost_bps"], config["robustness"]["high_cost_bps"]):
        slippage = execution["slippage_bps"]
        if not (cost >= 0 and slippage >= 0 and cost + slippage < 10_000):
            raise ValueError("Invalid cost or slippage in basis points")
    return config, dates


def write_cache(path, frame, fetched_at):
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, suffix=".tmp", delete=False) as file:
        temp_path = Path(file.name)
        try:
            frame.assign(FetchedAt=fetched_at).to_csv(file, index_label="Date")
            file.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def load_prices(config, dates):
    start = dates["data_start"].date().isoformat()
    end = (dates["end"] + pd.Timedelta(days=1)).date().isoformat()
    benchmark, proxy = config["benchmark"], config["risk_free_proxy"]
    symbols = [benchmark, proxy, *config["universe"]]
    CACHE_DIR.mkdir(exist_ok=True)
    paths = {symbol: CACHE_DIR / f"yf_daily_{symbol}_{start}_{end}.csv" for symbol in symbols}
    frames, timestamps = {}, {}
    for symbol, path in paths.items():
        if path.exists():
            cached = pd.read_csv(path, index_col="Date", parse_dates=["Date"])
            timestamps[symbol] = cached["FetchedAt"].iloc[0]
            frames[symbol] = cached[PRICE_FIELDS]

    def download_batch(batch):
        if not batch:
            return []
        downloaded = yf.download(
            batch, start=start, end=end, interval="1d", auto_adjust=False,
            group_by="ticker", multi_level_index=True, threads=min(4, len(batch)),
            progress=False, timeout=10,
        )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        missing = []
        for symbol in batch:
            if symbol not in downloaded.columns.get_level_values(0):
                missing.append(symbol)
                continue
            frame = downloaded[symbol].reindex(columns=PRICE_FIELDS).dropna(subset=["Adj Close"])
            if frame.empty:
                missing.append(symbol)
                continue
            write_cache(paths[symbol], frame, fetched_at)
            frames[symbol], timestamps[symbol] = frame, fetched_at
        return missing

    if len(frames) < len(symbols):
        with TemporaryDirectory(dir=CACHE_DIR, prefix="yf_session_") as session_dir:
            yf.set_tz_cache_location(session_dir)
            required = [symbol for symbol in (benchmark, proxy) if symbol not in frames]
            missing = download_batch(required)
            if missing:
                raise RuntimeError(f"Yahoo Finance returned no data for required symbols: {', '.join(missing)}")
            candidates = [symbol for symbol in config["universe"] if symbol not in frames]
            missing = []
            for offset in range(0, len(candidates), 12):
                batch = candidates[offset:offset + 12]
                pending = download_batch(batch)
                if len(pending) == len(batch):
                    raise RuntimeError(f"Yahoo Finance returned no data for: {', '.join(batch)}")
                missing.extend(pending)
            missing = download_batch(missing)
            if missing:
                raise RuntimeError(f"Yahoo Finance returned no data for stocks: {', '.join(missing)}")

    calendar = frames[benchmark].index.sort_values()
    if not calendar.is_unique or calendar[0] > dates["data_start"] + pd.Timedelta(days=7):
        raise RuntimeError("Benchmark data has duplicate dates or insufficient warm-up history")
    if calendar[-1] < dates["end"] - pd.Timedelta(days=7):
        raise RuntimeError("Benchmark data ends before the configured sample")
    closes = pd.DataFrame({symbol: frames[symbol]["Adj Close"] for symbol in symbols}, index=calendar)
    dollar_volume = pd.DataFrame(
        {symbol: frames[symbol]["Close"] * frames[symbol]["Volume"] for symbol in config["universe"]},
        index=calendar,
    )
    references = closes[[benchmark, proxy]].to_numpy()
    if not (np.isfinite(references) & (references > 0)).all():
        raise RuntimeError(f"{benchmark} and {proxy} need positive closes on every benchmark session")
    return closes, dollar_volume, max(timestamps.values())


def fit_weights(returns, benchmark_returns, model):
    """Minimize the mean absolute daily return gap for a fixed set of names."""
    days, names = returns.shape
    identity = eye(days, format="csc")
    budget_row = csc_matrix(np.r_[np.ones(names), np.zeros(2 * days)][None, :])
    equalities = vstack(
        [hstack([csc_matrix(returns), identity, -identity]), budget_row], format="csc"
    )
    result = linprog(
        np.r_[np.zeros(names), np.full(2 * days, 1 / days)],
        A_eq=equalities,
        b_eq=np.r_[benchmark_returns, 1.0],
        bounds=[(model["min_weight"], model["max_weight"])] * names + [(0, None)] * (2 * days),
        method="highs",
        options={"time_limit": 5.0},
    )
    if not result.success:
        raise RuntimeError(f"Tracking weight optimization failed: {result.message}")
    return result.x[:names], float(result.fun)


def choose_portfolio(returns, benchmark_returns, model):
    """Search supports using the paper's robust coverage and return loss."""
    days, names = returns.shape
    block = model["correlation_block_days"]
    correlations = np.corrcoef(returns, rowvar=False)
    block_correlations = np.stack([
        np.corrcoef(returns[end - block:end], rowvar=False)
        for end in range(days, block - 1, -block)
    ])
    deviations = block_correlations.std(axis=0, ddof=1)
    np.fill_diagonal(deviations, 0)
    budget = model["uncertainty_fraction"] * names
    whole = int(budget)
    assignment_scores = correlations - deviations if budget else correlations
    rows = np.arange(names)

    def coverage(support):
        representatives = np.asarray(support)[assignment_scores[:, support].argmax(axis=1)]
        penalties = np.sort(deviations[rows, representatives])[::-1]
        penalty = penalties[:whole].sum()
        if whole < names:
            penalty += (budget - whole) * penalties[whole]
        return (correlations[rows, representatives].sum() - penalty) / names

    selected = [max(range(names), key=lambda name: coverage([name]))]
    for _ in range(1, model["cardinality"]):
        candidates = [
            (coverage([*selected, name]), name)
            for name in range(names)
            if name not in selected
        ]
        candidates.sort(key=lambda candidate: (-candidate[0], candidate[1]))
        best_score = float("inf")
        for robust_score, name in candidates[:model["candidates_per_step"]]:
            trial = [*selected, name]
            weights, loss = fit_weights(returns[:, trial], benchmark_returns, model)
            objective = model["tracking_loss_scale"] * loss - robust_score
            if objective < best_score:
                best_score, best_name, best_weights = objective, name, weights
        selected.append(best_name)
    return selected, best_weights


def make_targets(closes, dollar_volume, sample, benchmark, model, execution):
    base_month = sample[0].year * 12 + sample[0].month
    month_ids = np.asarray(sample.year * 12 + sample.month - base_month)
    month_start = np.r_[True, month_ids[1:] != month_ids[:-1]]
    trade_rows = np.flatnonzero(month_start & (month_ids % execution["rebalance_months"] == 0))
    targets = {}
    lookback = model["lookback_days"]
    block = model["correlation_block_days"]
    stocks = dollar_volume.columns
    for trade_row in trade_rows:
        signal_row = closes.index.get_loc(sample[trade_row]) - execution["lag_sessions"]
        if signal_row < max(lookback, model["liquidity_days"] - 1):
            raise RuntimeError("Not enough prices before the first signal")
        end = signal_row + 1
        window = closes.iloc[end - lookback - 1:end]
        prices = window[stocks].to_numpy()
        returns = prices[1:] / prices[:-1] - 1
        volumes = dollar_volume.iloc[end - model["liquidity_days"]:end].to_numpy()
        eligible = (np.isfinite(prices) & (prices > 0)).all(axis=0)
        eligible &= (np.isfinite(volumes) & (volumes > 0)).all(axis=0)
        for block_end in range(lookback, block - 1, -block):
            eligible &= np.ptp(returns[block_end - block:block_end], axis=0) > 0
        ranks = pd.Series(volumes[:, eligible].mean(axis=0), index=stocks[eligible])
        ranked = ranks.sort_values(ascending=False, kind="stable").head(model["liquidity_top_n"]).index
        if len(ranked) < model["liquidity_top_n"]:
            raise RuntimeError(f"Too few stocks with complete signal data on {window.index[-1].date()}")
        benchmark_prices = window[benchmark].to_numpy()
        relative_returns = benchmark_prices[1:] / benchmark_prices[:-1] - 1
        selected, weights = choose_portfolio(returns[:, stocks.get_indexer(ranked)], relative_returns, model)
        target = pd.Series(0.0, index=stocks)
        target.loc[ranked[selected]] = weights
        targets[trade_row] = target.to_numpy()
    return targets


def simulate(closes, targets, cost_bps, slippage_bps):
    """Mark existing positions at each close before applying a scheduled target."""
    rate = (cost_bps + slippage_bps) / 10_000
    prices = closes.to_numpy()
    positions = np.zeros(prices.shape[1])
    daily_return = np.empty(len(closes))
    turnover = np.zeros(len(closes))
    trades = np.zeros(len(closes), dtype=int)
    for row, date in enumerate(closes.index):
        gross = 1.0
        if row:
            active = positions > 0
            relatives = prices[row, active] / prices[row - 1, active]
            if not (np.isfinite(relatives) & (relatives > 0)).all():
                raise RuntimeError(f"Missing or invalid price for an open position on {date.date()}")
            gross = float(positions[active] @ relatives)
            positions[active] *= relatives / gross
        if row in targets:
            target = targets[row]
            execution_prices = prices[row, target > 0]
            if not (np.isfinite(execution_prices) & (execution_prices > 0)).all():
                raise RuntimeError(f"Missing or invalid scheduled execution price on {date.date()}")
            # The new weights sum to one after costs. Solve for their gross value.
            low, high = 0.0, 1.0
            for _ in range(48):
                midpoint = (low + high) / 2
                if midpoint + rate * np.abs(midpoint * target - positions).sum() > 1:
                    high = midpoint
                else:
                    low = midpoint
            factor = 1.0 if rate == 0 else (low + high) / 2
            changes = np.abs(factor * target - positions)
            gross *= factor
            turnover[row] = changes.sum()
            trades[row] = np.count_nonzero(changes > 1e-8)
            positions = target.copy()
        daily_return[row] = gross - 1
    return pd.DataFrame(
        {"return": daily_return, "turnover": turnover, "trades": trades}, index=closes.index
    )


def period_metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    curve = np.r_[1.0, np.cumprod(1 + returns)]
    annual_periods = SESSIONS_PER_YEAR / len(returns)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(curve[-1] ** annual_periods - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(scale * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((curve / np.maximum.accumulate(curve) - 1).min()),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annual_periods),
        "n_trades": int(daily_results["trades"].sum()),
    }


def tracking_metrics(daily_results, benchmark_results):
    active = daily_results["return"] - benchmark_results.loc[daily_results.index, "return"]
    return {
        "ann_tracking_error": float(active.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "daily_mad_bps": float(active.abs().mean() * 10_000),
    }


def encode(value):
    return json.dumps(value, allow_nan=False)


def main():
    config, dates = load_config()
    closes, dollar_volume, fetched_at = load_prices(config, dates)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance Adj Close total-return proxy (auto_adjust=False)")
    benchmark, proxy = config["benchmark"], config["risk_free_proxy"]
    model, execution = config["model"], config["execution"]
    robustness = config["robustness"]
    sample = closes.loc[dates["start"]:dates["end"]].index
    if len(sample) < 4:
        raise RuntimeError("Too few benchmark sessions in the configured sample")
    periods = {"is": sample[sample < dates["oos_start"]], "oos": sample[sample >= dates["oos_start"]], "full": sample}
    if min(len(periods["is"]), len(periods["oos"])) < 2:
        raise RuntimeError("Both IS and OOS must contain at least two sessions")
    stocks = closes.loc[sample, config["universe"]]
    print("ROBUSTNESS (IS ONLY)")
    is_dates = periods["is"]
    is_closes, is_volume = closes.loc[:is_dates[-1]], dollar_volume.loc[:is_dates[-1]]
    is_benchmark = simulate(is_closes.loc[is_dates, [benchmark]], {0: np.ones(1)}, 0, 0)
    is_risk_free = is_closes.loc[is_dates, proxy].pct_change(fill_method=None).fillna(0.0)
    variants = [
        *(("cardinality", size) for size in robustness["cardinalities"]),
        *(("uncertainty_fraction", fraction) for fraction in robustness["uncertainty_fractions"]),
        ("cost_bps", robustness["high_cost_bps"]),
    ]
    official_is_targets = make_targets(is_closes, is_volume, is_dates, benchmark, model, execution)
    for field, value in [("default", None), *variants]:
        case_model = model | {field: value} if field in model else model
        cost_bps = value if field == "cost_bps" else execution["cost_bps"]
        targets = (
            official_is_targets if case_model is model
            else make_targets(is_closes, is_volume, is_dates, benchmark, case_model, execution)
        )
        is_results = simulate(stocks.loc[is_dates], targets, cost_bps, execution["slippage_bps"])
        label = "default" if value is None else f"{field}={value}"
        print(f"  {label} " + encode(
            period_metrics(is_results, is_risk_free) | tracking_metrics(is_results, is_benchmark)
        ))

    official_targets = make_targets(closes, dollar_volume, sample, benchmark, model, execution)
    official_results = simulate(stocks, official_targets, execution["cost_bps"], execution["slippage_bps"])
    benchmark_results = simulate(closes.loc[sample, [benchmark]], {0: np.ones(1)}, 0, 0)
    risk_free = closes.loc[sample, proxy].pct_change(fill_method=None).fillna(0.0)
    outputs, benchmark_outputs = {}, {"ticker": benchmark}
    for period, index in periods.items():
        outputs[period] = period_metrics(official_results.loc[index], risk_free)
        benchmark_outputs[period] = period_metrics(benchmark_results.loc[index], risk_free)
        print(f"{period.upper()} " + encode(outputs[period]))
        print(f"{benchmark} {period.upper()} " + encode(benchmark_outputs[period]))
        print(f"TRACKING {period.upper()} " + encode(tracking_metrics(official_results.loc[index], benchmark_results)))
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": sample[0].date().isoformat(), "end": sample[-1].date().isoformat()},
        **outputs,
        "benchmark": benchmark_outputs,
    }
    print("RESULTS_JSON: " + encode(result))


def stop_on_deadline(_signal, _frame):
    raise TimeoutError("Backtest reached its 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    except (ValueError, RuntimeError, TimeoutError) as error:
        sys.exit(str(error))

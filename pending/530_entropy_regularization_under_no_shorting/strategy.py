"""Monthly long-only ETF allocation with a penalty on concentrated weights."""

import json
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TIME_LIMIT_SECONDS = 840


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    symbol_key = "-".join(sorted(symbols))
    path = CACHE / f"yfinance_adjusted_close_{start.date()}_{end.date()}_{symbol_key}.csv"
    from_cache = path.is_file()
    if from_cache:
        with path.open(encoding="utf-8") as source:
            header = source.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path.name}")
            fetched_at = header.removeprefix("# fetched_at=")
            if datetime.fromisoformat(fetched_at).tzinfo is None:
                raise ValueError(f"Fetch timestamp in {path.name} needs a timezone")
            prices = pd.read_csv(
                source, index_col="Date", parse_dates=["Date"],
                converters=dict.fromkeys(symbols, float),
            )
    else:
        with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as session_cache:
            yf.set_tz_cache_location(session_cache)
            history = yf.download(
                symbols, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=True, ignore_tz=True, multi_level_index=True,
                progress=False, threads=False, timeout=10,
            )
        if history is None or history.empty or "Close" not in history:
            raise RuntimeError("yfinance returned no adjusted closing prices")
        prices = history["Close"]
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    prices = prices.reindex(columns=symbols).rename_axis(index="Date", columns=None)
    dates = prices.index
    if not isinstance(dates, pd.DatetimeIndex) or dates.empty or dates.hasnans:
        raise ValueError("Expected dated daily prices")
    if not dates.is_monotonic_increasing or not dates.is_unique:
        raise ValueError("Price dates must be unique and in ascending order")
    if not (start <= dates[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError(f"Price coverage {dates[0].date()} to {dates[-1].date()} is incomplete")
    quotes = prices.to_numpy(dtype=float)
    invalid = ~np.isfinite(quotes) | (quotes <= 0)
    if invalid.any():
        idx, column = np.argwhere(invalid)[0]
        raise ValueError(f"Invalid adjusted close for {symbols[column]} on {dates[idx].date()}")

    if not from_cache:
        with NamedTemporaryFile(mode="w", dir=CACHE, encoding="utf-8", delete=False) as output:
            temporary_path = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n")
                prices.to_csv(output)
                output.flush()
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def optimize_weights(window, risk_aversion, entropy_strength):
    mean = window.mean(axis=0) * SESSIONS_PER_YEAR
    covariance = np.cov(window, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    initial = np.full(len(mean), 1.0 / len(mean))
    floor = 1e-12

    def objective(weights):
        log_weights = np.log(np.maximum(weights, floor))
        variance_gradient = risk_aversion * (covariance @ weights)
        loss = 0.5 * weights @ variance_gradient - mean @ weights
        loss += entropy_strength * (weights @ log_weights)
        gradient = variance_gradient - mean + entropy_strength * (1.0 + log_weights)
        return loss, gradient

    result = minimize(
        objective, initial, jac=True, method="SLSQP", bounds=[(floor, 1.0)] * len(mean),
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    weights = result.x
    if (not result.success or not np.isfinite(weights).all()
            or (weights < 0).any() or abs(weights.sum() - 1.0) > 1e-8):
        raise RuntimeError(f"Weight optimization failed: {result.message}")
    return weights / weights.sum()


def execution_targets(returns, start, model, lag):
    if type(lag) is not int or lag < 1:
        raise ValueError("lag_sessions must be a positive number of sessions")
    lookback = model["lookback_days"]
    risk_aversion = model["risk_aversion"]
    entropy_strength = model["entropy_strength"]
    if (type(lookback) is not int or lookback < 2 or not np.isfinite(risk_aversion)
            or risk_aversion < 0 or not np.isfinite(entropy_strength) or entropy_strength <= 0):
        raise ValueError("Invalid lookback, risk aversion, or entropy strength")
    months = returns.index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if fill_row >= len(returns) or returns.index[fill_row] < start:
            continue
        first_row = signal_row - lookback + 1
        if first_row < 0:
            raise ValueError("Price history does not cover the first signal's lookback")
        window = returns.iloc[first_row:signal_row + 1].to_numpy()
        try:
            weights = optimize_weights(window, risk_aversion, entropy_strength)
        except RuntimeError as exc:
            raise RuntimeError(f"Signal on {returns.index[signal_row].date()}: {exc}") from exc
        targets[returns.index[fill_row]] = weights
    if not targets:
        raise ValueError("No scheduled fills in the requested period")
    return targets


def simulate(returns, targets, execution):
    bps = [execution["cost_bps"], execution["slippage_bps"]]
    if not np.isfinite(bps).all() or min(bps) < 0 or sum(bps) >= 10_000:
        raise ValueError("Cost and slippage must be nonnegative and sum to less than 10,000 bps")
    fee_rate = sum(bps) / 10_000
    weights = np.zeros(len(returns.columns))
    rows = []
    for date, asset_returns in zip(returns.index, returns.to_numpy()):
        growth = 1.0 + weights @ asset_returns
        weights = weights * (1.0 + asset_returns) / growth
        traded_fraction = 0.0
        n_trades = 0
        if date in targets:
            target = targets[date]

            def cost_equation(retained):
                return retained + fee_rate * np.abs(retained * target - weights).sum() - 1.0

            # Solve for the fraction left after paying fees on actual buys and sells.
            retained = brentq(cost_equation, 0.0, 1.0, xtol=1e-14)
            legs = np.abs(retained * target - weights)
            traded_fraction = float(legs.sum())
            n_trades = int(np.count_nonzero(legs > 1e-8))
            growth *= retained
            weights = target
        rows.append((growth - 1.0, traded_fraction, n_trades))
    return pd.DataFrame(rows, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reporting period needs at least two sessions")
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    excess_returns = returns - reference.loc[returns.index]
    vol = returns.std(ddof=1)
    excess_vol = excess_returns.std(ddof=1)
    cumulative = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(cumulative[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() * annualizer / vol) if vol > 0 else None,
        "sharpe_excess": float(excess_returns.mean() * annualizer / excess_vol)
        if excess_vol > 0 else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, reference, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], reference),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], reference),
        "full": metrics(daily_results, reference),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    reference_symbol = config["excess_reference"]
    symbols = [*universe, reference_symbol]
    if (len(universe) < 2 or len(set(symbols)) != len(symbols) or reference_symbol != "BIL"
            or any(not re.fullmatch(r"[A-Z]{1,6}", symbol) for symbol in symbols)):
        raise ValueError("Use at least two distinct US ETF symbols and BIL as the reference")
    price_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("price_start", "start", "is_end", "end")
    )
    if not price_start < start < is_end < end:
        raise ValueError("Dates must satisfy price_start < start < is_end < end")
    model = config["model"]
    execution = config["execution"]
    prices, fetched_at = load_prices(symbols, price_start, end)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    asset_returns = returns[universe]
    reference = returns[reference_symbol]

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return adjusted close (USD)")
    print("ROBUSTNESS: fixed in-sample-only alternatives")
    is_returns = asset_returns.loc[:is_end]
    combos_tried = 0
    for case in config["robustness"]:
        case_model = {**model, **case.get("model", {})}
        case_execution = {**execution, **case.get("execution", {})}
        combos_tried += 1
        targets = execution_targets(is_returns, start, case_model, case_execution["lag_sessions"])
        daily_results = simulate(is_returns.loc[start:], targets, case_execution)
        case_metrics = metrics(daily_results, reference.loc[:is_end])
        overrides = {key: case[key] for key in ("model", "execution") if key in case}
        print(f"ROBUSTNESS_IS {case['label']} {json.dumps(overrides)}: "
              + json.dumps(case_metrics, allow_nan=False))

    combos_tried += 1
    targets = execution_targets(asset_returns, start, model, execution["lag_sessions"])
    sample = asset_returns.loc[start:]
    official = period_metrics(simulate(sample, targets, execution), reference, is_end)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(targets, equal_weights)
    benchmark = period_metrics(simulate(sample, benchmark_targets, execution), reference, is_end)
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK EQUAL_WEIGHT {period.upper()}: "
              + json.dumps(benchmark[period], allow_nan=False))

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": sample.index[0].date().isoformat(),
                       "end": sample.index[-1].date().isoformat()},
        **official,
        "benchmark": {"name": "equal_weight_same_etfs_monthly", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_at_deadline(_signum, _frame):
    raise SystemExit(f"Backtest reached its {TIME_LIMIT_SECONDS}-second time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(TIME_LIMIT_SECONDS)
    try:
        main()
    finally:
        signal.alarm(0)

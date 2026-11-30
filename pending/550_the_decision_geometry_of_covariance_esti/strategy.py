"""Research backtest of a robust, long-only minimum-variance portfolio."""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_FIELDS = ["Adj Close", "Close", "Volume"]
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    clip_mad: float | None
    diagonal_shrinkage: float

    def __post_init__(self):
        if self.lookback_sessions < 2:
            raise ValueError("The covariance window needs at least two returns")
        if self.clip_mad is not None and not (0 < self.clip_mad < np.inf):
            raise ValueError("The clipping threshold must be finite and positive")
        if not 0 < self.diagonal_shrinkage <= 1:
            raise ValueError("Diagonal shrinkage must be in (0, 1]")


def fetch_prices(tickers, start, end):
    if any(re.fullmatch(r"[A-Z]{1,5}(?:-[A-Z])?", ticker) is None for ticker in tickers):
        raise ValueError("Use US equity or ETF ticker symbols")
    CACHE.mkdir(exist_ok=True)
    cache_key = sha256(json.dumps([tickers, str(start.date()), str(end.date())]).encode())
    cache_file = CACHE / f"yf_daily_v1_{cache_key.hexdigest()[:20]}.csv.gz"

    if cache_file.exists():
        prices = pd.read_csv(
            cache_file, header=[0, 1], index_col=0, parse_dates=True,
            float_precision="round_trip",
        )
    else:
        yf.set_tz_cache_location(str(CACHE / "yfinance"))
        retrieved = {}
        exclusive_end = (end + pd.Timedelta(days=1)).date().isoformat()
        for attempt in range(2):
            pending = [ticker for ticker in tickers if ticker not in retrieved]
            if not pending:
                break
            for offset in range(0, len(pending), 16):
                batch = yf.download(
                    pending[offset:offset + 16], start=start.date().isoformat(),
                    end=exclusive_end, interval="1d", auto_adjust=False,
                    progress=False, group_by="ticker", threads=4 if attempt == 0 else False,
                    ignore_tz=True, timeout=8,
                )
                if batch is None or batch.empty:
                    continue
                for ticker in batch.columns.get_level_values(0).unique():
                    quotes = batch[ticker].reindex(columns=PRICE_FIELDS)
                    if quotes["Adj Close"].gt(0).any():
                        retrieved[ticker] = quotes

        missing = sorted(set(tickers) - retrieved.keys())
        if missing:
            raise RuntimeError(f"Yahoo returned no adjusted prices for {', '.join(missing)}")
        prices = pd.concat(retrieved, axis=1).sort_index()
        with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temp:
            temp_path = Path(temp.name)
        try:
            prices.to_csv(temp_path, compression="gzip")
            temp_path.replace(cache_file)
        finally:
            temp_path.unlink(missing_ok=True)

    if prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise RuntimeError("Market data must have unique, chronological sessions")
    fetched_at = datetime.fromtimestamp(cache_file.stat().st_mtime, tz=timezone.utc)
    return prices, fetched_at


def prepare_market(quotes, candidates, benchmark, cash_proxy, start, end):
    adjusted = quotes.xs("Adj Close", level=1, axis=1)
    adjusted = adjusted.where(np.isfinite(adjusted) & adjusted.gt(0))
    sessions = adjusted[benchmark].dropna().index
    if (len(sessions) < 2 or sessions[0] > start + pd.Timedelta(days=7)
            or sessions[-1] < end - pd.Timedelta(days=7)):
        raise RuntimeError("Benchmark quotes do not cover the requested history")
    if not sessions.equals(adjusted[cash_proxy].dropna().index):
        raise RuntimeError("Benchmark and cash proxy must cover the same sessions")

    close = quotes.xs("Close", level=1, axis=1).loc[sessions, candidates]
    volume = quotes.xs("Volume", level=1, axis=1).loc[sessions, candidates]
    dollar_volume = close.where(close.gt(0)) * volume.where(volume.gt(0))
    return adjusted.loc[sessions], dollar_volume.where(np.isfinite(dollar_volume))


def estimate_covariance(window, clip_mad):
    if clip_mad is not None:
        medians = np.median(window, axis=0)
        scales = 1.4826 * np.median(np.abs(window - medians), axis=0)
        zero_scale = scales == 0
        scales[zero_scale] = window[:, zero_scale].std(axis=0, ddof=1)
        widths = clip_mad * scales
        window = np.clip(window, medians - widths, medians + widths)
    centered = window - window.mean(axis=0)
    return centered.T @ centered / (len(window) - 1)


def shrink_diagonal(covariance, shrinkage):
    return (1 - shrinkage) * covariance + shrinkage * np.diag(covariance.diagonal())


def minimum_variance(covariance):
    size = len(covariance)
    scaled = covariance / covariance.diagonal().mean()
    result = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        np.full(size, 1 / size), jac=lambda weights: scaled @ weights,
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 300},
    )
    weights = result.x
    if not result.success or abs(weights.sum() - 1) > 1e-8 or weights.min() < -1e-8:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.where(weights > 1e-9, weights, 0.0)
    return weights / weights.sum()


def build_targets(prices, dollar_volume, start, universe, lag, model, diagnostics=False):
    returns = prices.pct_change(fill_method=None).to_numpy()
    liquidity_window = universe["liquidity_window_sessions"]
    liquidity = dollar_volume.rolling(liquidity_window).median().to_numpy()
    months = prices.index.to_period("M")
    month_ends = np.flatnonzero(months[1:] != months[:-1])
    targets = {}
    signal_rows = []

    for row in month_ends:
        execution_row = row + lag
        if execution_row >= len(prices) or prices.index[execution_row] < start:
            continue
        signal_date = prices.index[row].date()
        if row < max(model.lookback_sessions, liquidity_window - 1):
            raise RuntimeError(f"Insufficient warm-up history for {signal_date}")

        window = returns[row + 1 - model.lookback_sessions:row + 1]
        scores = liquidity[row]
        eligible = np.isfinite(scores) & np.isfinite(window).all(axis=0)
        eligible &= np.ptp(window, axis=0) > 0
        ranked = np.argsort(-scores, kind="stable")
        selected = ranked[eligible[ranked]][:universe["selection_size"]]
        if len(selected) < 2:
            raise RuntimeError(f"Fewer than two eligible symbols on {signal_date}")

        sample = window[:, selected]
        modeled_cov = shrink_diagonal(estimate_covariance(sample, model.clip_mad),
                                      model.diagonal_shrinkage)
        chosen = minimum_variance(modeled_cov)
        target = np.zeros(prices.shape[1])
        target[selected] = chosen
        targets[prices.index[execution_row]] = target

        if diagnostics:
            sample_cov = estimate_covariance(sample, None)
            same_shrink = shrink_diagonal(sample_cov, model.diagonal_shrinkage)
            gradient_change = (modeled_cov - same_shrink) @ chosen
            projected = gradient_change - gradient_change.mean()
            signal_rows.append({
                "eligible_selected": len(selected),
                "effective_names": 1 / (chosen @ chosen),
                "sample_condition": np.linalg.cond(sample_cov),
                "modeled_condition": np.linalg.cond(modeled_cov),
                "projected_change": np.linalg.norm(projected) / sample_cov.diagonal().mean(),
            })
    if not targets:
        raise RuntimeError("No scheduled execution in the requested period")
    return targets, pd.DataFrame(signal_rows)


def fill_target(weights, target, rate):
    # Scale target dollars so gross fills and their costs use exactly the pre-fill value.
    fraction = brentq(
        lambda fraction: fraction + rate * np.abs(fraction * target - weights).sum() - 1,
        0.0, 1.0,
    )
    fills = np.abs(fraction * target - weights)
    return fraction, fills.sum(), np.count_nonzero(fills > 1e-9)


def simulate(prices, start, targets, rate, max_stale):
    period = prices.index >= start
    sessions = prices.index[period]
    mark = prices.ffill()
    relatives = mark.div(mark.shift()).fillna(1.0).loc[sessions].to_numpy()
    quoted = prices.loc[sessions].notna().to_numpy()
    stale = np.zeros(prices.shape[1], dtype=int)
    weights = np.zeros(prices.shape[1])
    pending = None
    rows = []
    deferred = 0

    for date, change, present in zip(sessions, relatives, quoted, strict=True):
        stale = np.where(present, 0, stale + 1)
        if np.any((weights > 0) & (stale > max_stale)):
            raise RuntimeError(f"An open position exceeded the missing-quote limit on {date.date()}")
        gross = 1 + weights @ (change - 1)
        weights = weights * change / gross
        turnover = 0.0
        trades = 0

        if date in targets:
            pending = targets[date]
        if pending is not None:
            required = (weights > 0) | (pending > 0)
            if present[required].all():
                fraction, turnover, trades = fill_target(weights, pending, rate)
                gross *= fraction
                weights = pending
                pending = None
            else:
                deferred += 1

        rows.append((gross - 1, turnover, trades))

    return pd.DataFrame(rows, index=sessions, columns=["return", "turnover", "n_trades"]), deferred


def metrics(daily_results, cash_return):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise RuntimeError("Each performance period needs at least two sessions")
    cash = cash_return.loc[returns.index]
    if cash.isna().any():
        raise RuntimeError("A performance session lacks a cash-proxy return")
    daily_vol = returns.std(ddof=1)
    excess = returns - cash
    excess_vol = excess.std(ddof=1)
    growth = (1 + returns).cumprod()
    return {
        "cagr": float(np.expm1(np.log1p(returns).sum() * SESSIONS_PER_YEAR / len(returns))),
        "ann_vol": float(daily_vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / daily_vol * np.sqrt(SESSIONS_PER_YEAR)) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1).min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_return, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], cash_return),
        "oos": metrics(daily_results.loc[~in_sample], cash_return),
        "full": metrics(daily_results, cash_return),
    }


def robustness_cases(default, scenarios):
    cases = {}
    for field in ("lookback_sessions", "clip_mad", "diagonal_shrinkage"):
        for choice in scenarios[field]:
            cases[replace(default, **{field: choice})] = f"{field}={choice}"
    if scenarios["centered_unclipped"]:
        cases[replace(default, clip_mad=None)] = "centered_unclipped"
    cases.pop(default, None)
    return cases


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    data_start, start, is_end, end = (dates[key] for key in
                                     ("data_start", "backtest_start", "is_end", "backtest_end"))
    if not data_start < start <= is_end < end:
        raise ValueError("Dates must give warm-up history and non-overlapping research periods")

    universe = config["universe"]
    candidates = sorted(universe["candidates"])
    if len(set(candidates)) != len(candidates) or not 2 <= universe["selection_size"] <= len(candidates):
        raise ValueError("Use distinct candidates and a valid selection size")
    if universe["liquidity_window_sessions"] < 1:
        raise ValueError("The liquidity window must be positive")
    execution = config["execution"]
    lag = execution["lag_sessions"]
    stale_limit = execution["max_stale_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    if lag < 1 or stale_limit < 0 or not (cost >= 0 and slippage >= 0 and cost + slippage < 10_000):
        raise ValueError("Use a positive session lag and valid execution assumptions")
    rate = (cost + slippage) / 10_000
    default = Model(**config["model"])
    cases = robustness_cases(default, config["robustness"])
    benchmark, cash_proxy = config["benchmark"], config["cash_proxy"]
    tickers = sorted(set(candidates) | {benchmark, cash_proxy})

    quotes, fetched_at = fetch_prices(tickers, data_start, end)
    adjusted, liquidity = prepare_market(quotes, candidates, benchmark, cash_proxy, data_start, end)
    prices = adjusted[candidates]
    cash_return = adjusted[cash_proxy].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance Adj Close (split- and dividend-adjusted total-return proxy)")
    print(f"UNIVERSE: {len(candidates)} fixed candidates, up to {universe['selection_size']} selected")
    print(f"EXECUTION: month-end close signal, {lag} session(s) to execution close, "
          f"{cost:g} bps cost plus {slippage:g} bps slippage per side; cash proxy {cash_proxy}")

    is_prices = prices.loc[:is_end]
    is_liquidity = liquidity.loc[:is_end]
    is_cash = cash_return.loc[:is_end]
    with threadpool_limits(limits=1, user_api="blas"):
        print("ROBUSTNESS (IS only, one change at a time)", flush=True)
        for model, name in cases.items():
            targets, _ = build_targets(is_prices, is_liquidity, start, universe, lag, model)
            trial, _ = simulate(is_prices, start, targets, rate, stale_limit)
            print(f"ROBUSTNESS_IS {name}: {json.dumps(metrics(trial, is_cash))}", flush=True)

        targets, diagnostics = build_targets(prices, liquidity, start, universe, lag, default,
                                             diagnostics=True)
        daily_results, deferred = simulate(prices, start, targets, rate, stale_limit)

    first_session, last_session = daily_results.index[[0, -1]]
    benchmark_results, _ = simulate(adjusted[[benchmark]], start, {first_session: np.ones(1)},
                                    rate, stale_limit)
    strategy_metrics = period_metrics(daily_results, cash_return, is_end)
    benchmark_metrics = period_metrics(benchmark_results, cash_return, is_end)
    print(f"PERIODS: {first_session.date()} through {last_session.date()}, IS through {is_end.date()}")
    print(f"DEFERRED_CLOSES: {deferred}")
    print(f"SIGNAL_DIAGNOSTICS_MEDIAN: {json.dumps(diagnostics.median().to_dict(), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    for period, values in strategy_metrics.items():
        print(f"STRATEGY_{period.upper()}: {json.dumps(values)}")
    for period, values in benchmark_metrics.items():
        print(f"BENCHMARK_{period.upper()} {benchmark}: {json.dumps(values)}")

    output = {
        "strategy": config["strategy"],
        "data_range": {"start": first_session.date().isoformat(), "end": last_session.date().isoformat()},
        **strategy_metrics,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    print(f"RESULTS_JSON: {json.dumps(output, allow_nan=False)}", flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()
    signal.alarm(0)

"""Monthly cardinality-constrained mean–variance research backtest."""

import hashlib
import json
import signal
from dataclasses import asdict, dataclass, replace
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
WEIGHT_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    liquidity_sessions: int
    liquid_universe_size: int
    cardinality: int
    min_weight: float
    max_weight: float
    risk_aversion: float
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    max_stale_sessions: int

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, universe_size):
        if not (1 <= self.cardinality <= self.liquid_universe_size <= universe_size):
            raise ValueError("Check cardinality, liquid universe size, and stock universe")
        if not (0 < self.min_weight <= 1 / self.cardinality <= self.max_weight <= 1):
            raise ValueError("Weight bounds must allow a fully invested portfolio")
        if (self.lookback_sessions < 2 or self.liquidity_sessions < 1
                or self.signal_lag_sessions < 1 or self.max_stale_sessions < 1):
            raise ValueError("Invalid lookback, liquidity window, lag, or stale mark limit")
        if not (0 < self.risk_aversion < np.inf):
            raise ValueError("Risk aversion must be positive and finite")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.fee_rate < 1):
            raise ValueError("Invalid cost or slippage in basis points")


def download_prices(symbols, start, end):
    fields = ("Adj Close", "Close", "Volume")
    prices = {field: pd.DataFrame() for field in fields}
    missing = list(symbols)
    # Keep yfinance's temporary connection state separate from the price snapshot.
    with TemporaryDirectory(dir=CACHE) as client_dir:
        yf.set_tz_cache_location(client_dir)
        for attempt in range(3):
            batch = yf.download(
                missing, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                interval="1d", auto_adjust=False, actions=False, threads=6 if attempt == 0 else False,
                progress=False, timeout=12, multi_level_index=True,
            )
            if batch is None or batch.empty:
                continue
            batch.index = pd.DatetimeIndex(batch.index).tz_localize(None).normalize()
            batch = batch.sort_index()
            for field in fields:
                if field in batch.columns.get_level_values(0):
                    current = batch[field].reindex(columns=missing)
                    prices[field] = prices[field].combine_first(current)
            missing = [ticker for ticker in symbols if any(
                ticker not in prices[field] or not prices[field][ticker].gt(0).any()
                for field in fields
            )]
            if not missing:
                break
    if missing:
        raise RuntimeError(f"Yahoo Finance returned incomplete histories for {', '.join(missing)}")

    adjusted = prices["Adj Close"].reindex(columns=symbols)
    adjusted = adjusted.where(np.isfinite(adjusted) & adjusted.gt(0))
    raw_close = prices["Close"].reindex_like(adjusted)
    volume = prices["Volume"].reindex_like(adjusted)
    dollar_volume = raw_close * volume
    dollar_volume = dollar_volume.where(np.isfinite(dollar_volume) & raw_close.gt(0) & volume.gt(0))
    return adjusted, dollar_volume


def load_prices(symbols, benchmark, start, end):
    CACHE.mkdir(exist_ok=True)
    key = json.dumps(["yahoo_daily_v1", symbols, start.isoformat(), end.isoformat()])
    path = CACHE / f"prices_{hashlib.sha256(key.encode()).hexdigest()[:16]}.npz"
    if path.is_file():
        with np.load(path, allow_pickle=False) as snapshot:
            dates = pd.DatetimeIndex(snapshot["dates"])
            adjusted = pd.DataFrame(snapshot["adjusted"], index=dates, columns=symbols)
            dollar_volume = pd.DataFrame(snapshot["dollar_volume"], index=dates, columns=symbols)
            return adjusted, dollar_volume, str(snapshot["fetched_at"].item())

    adjusted, dollar_volume = download_prices(symbols, start, end)
    market_dates = adjusted[benchmark].dropna().index
    tolerance = pd.Timedelta(days=7)
    if (market_dates.empty or market_dates[0] - start > tolerance
            or end - market_dates[-1] > tolerance
            or (market_dates[1:] - market_dates[:-1] > tolerance).any()):
        raise RuntimeError("Yahoo Finance benchmark does not cover the configured date range")
    adjusted = adjusted.loc[market_dates]
    dollar_volume = dollar_volume.loc[market_dates]
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, suffix=".npz", delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            np.savez_compressed(
                temporary, dates=market_dates.to_numpy(dtype="datetime64[ns]"),
                adjusted=adjusted.to_numpy(), dollar_volume=dollar_volume.to_numpy(),
                fetched_at=fetched_at,
            )
            temporary.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return adjusted, dollar_volume, fetched_at


def optimize_weights(window, params):
    sample = window.to_numpy()
    mean = SESSIONS_PER_YEAR * sample.mean(axis=0)
    covariance = SESSIONS_PER_YEAR * np.atleast_2d(np.cov(sample, rowvar=False, ddof=1))
    penalty = params.risk_aversion * covariance
    weights_equal = np.full(params.cardinality, 1.0 / params.cardinality)
    result = minimize(
        lambda w: 0.5 * w @ penalty @ w - mean @ w,
        weights_equal, jac=lambda w: penalty @ w - mean, method="SLSQP",
        bounds=[(params.min_weight, params.max_weight)] * params.cardinality,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-11, "maxiter": 150},
    )
    weights = result.x
    if (not result.success or not np.isfinite(weights).all()
            or abs(weights.sum() - 1.0) > WEIGHT_TOLERANCE
            or weights.min() < params.min_weight - WEIGHT_TOLERANCE
            or weights.max() > params.max_weight + WEIGHT_TOLERANCE):
        raise RuntimeError(f"Mean–variance solver failed: {result.message}")
    return weights / weights.sum()


def scheduled_targets(adjusted, dollar_volume, bil_returns, params, start):
    stock_returns = adjusted.pct_change(fill_method=None)
    dates = adjusted.index
    months = dates.to_period("M")
    targets = {}
    for signal_row in np.flatnonzero(months[:-1] != months[1:]):
        execution_row = signal_row + params.signal_lag_sessions
        if execution_row >= len(dates) or dates[execution_row] < start:
            continue
        stop = signal_row + 1
        if signal_row < params.lookback_sessions or stop < params.liquidity_sessions:
            raise ValueError(f"Insufficient warm-up on {dates[signal_row].date()}")

        window = stock_returns.iloc[stop - params.lookback_sessions:stop]
        cash_window = bil_returns.iloc[stop - params.lookback_sessions:stop]
        if cash_window.isna().any():
            raise RuntimeError(f"Missing BIL comparison returns on {dates[signal_row].date()}")
        liquidity = dollar_volume.iloc[stop - params.liquidity_sessions:stop].mean(skipna=False)
        eligible = liquidity.where(window.notna().all()).dropna()
        liquid = eligible.nlargest(params.liquid_universe_size).index

        excess = window[liquid].sub(cash_window, axis=0)
        volatility = excess.std(ddof=1)
        score = excess.mean().div(volatility.where(volatility.gt(0))).dropna()
        selected = score.nlargest(params.cardinality).index
        if len(selected) < params.cardinality:
            raise RuntimeError(f"Too few eligible stocks on {dates[signal_row].date()}")
        target = pd.Series(0.0, index=adjusted.columns)
        target.loc[selected] = optimize_weights(window[selected], params)
        targets[execution_row] = target.to_numpy()
    if not targets:
        raise ValueError("No scheduled portfolio changes in the sample")
    return targets


def fill_target(drifted, target, fee_rate):
    # Solve for the remaining fraction after fees on actual buy and sell amounts.
    def balance(remaining):
        traded = np.abs(remaining * target - drifted).sum()
        return remaining + fee_rate * traded - 1.0

    remaining = brentq(balance, 0.0, 1.0, xtol=1e-13) if fee_rate else 1.0
    traded = np.abs(remaining * target - drifted)
    return remaining, traded.sum(), int(np.count_nonzero(traded > WEIGHT_TOLERANCE))


def simulate(adjusted, targets, params, start):
    dates = adjusted.index
    first = dates.searchsorted(start)
    quotes_present = adjusted.notna().to_numpy()
    marked_close = adjusted.ffill(limit=params.max_stale_sessions)
    returns = marked_close.pct_change(fill_method=None).to_numpy()
    weights = np.zeros(adjusted.shape[1])
    daily_results = []
    for row in range(first, len(dates)):
        active = weights > 0
        asset_returns = returns[row, active]
        if not np.isfinite(asset_returns).all():
            missing = adjusted.columns[active][~np.isfinite(asset_returns)].tolist()
            raise RuntimeError(f"Stale price limit exceeded on {dates[row].date()} for {missing}")

        gross = 1.0 + weights[active] @ asset_returns
        weights[active] *= (1.0 + asset_returns) / gross
        stale_marks = int(np.count_nonzero(active & ~quotes_present[row]))

        turnover, n_trades, skipped_fills = 0.0, 0, 0
        target = targets.get(row)
        if target is not None:
            affected = active | (target > 0)
            if quotes_present[row, affected].all():
                remaining, turnover, n_trades = fill_target(weights, target, params.fee_rate)
                gross *= remaining
                weights = target.copy()
            else:
                skipped_fills = 1
        daily_results.append((gross - 1.0, turnover, n_trades, stale_marks, skipped_fills))
    return pd.DataFrame(daily_results, index=dates[first:], columns=(
        "net_return", "turnover", "n_trades", "stale_marks", "skipped_fills",
    ))


def metrics(daily_results, bil_returns):
    daily = daily_results["net_return"].to_numpy()
    cash = bil_returns.reindex(daily_results.index).to_numpy()
    if len(daily) < 2 or not np.isfinite(cash).all():
        raise ValueError("Metrics require at least two sessions with complete BIL returns")
    growth = np.r_[1.0, np.cumprod(1.0 + daily)]
    annualizer = SESSIONS_PER_YEAR / len(daily)
    excess = daily - cash
    vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** annualizer - 1.0),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(daily.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": (float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR))
                          if excess_vol > 0 else None),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bil_returns, is_end, oos_start):
    return {
        "is": metrics(daily_results.loc[:is_end], bil_returns),
        "oos": metrics(daily_results.loc[oos_start:], bil_returns),
        "full": metrics(daily_results, bil_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    rf_proxy = config["risk_free_proxy"]
    symbols = [*universe, benchmark, rf_proxy]
    if len(symbols) != len(set(symbols)):
        raise ValueError("Use distinct tickers for the stock universe, benchmark, and cash proxy")
    if rf_proxy != "BIL":
        raise ValueError("This backtest uses BIL total returns as its cash proxy")

    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    fetch_start, start, is_end, oos_start, end = (
        dates[key] for key in ("fetch_start", "sample_start", "is_end", "oos_start", "sample_end")
    )
    if not (fetch_start < start < is_end < oos_start < end
            and oos_start == is_end + pd.Timedelta(days=1)):
        raise ValueError("Specify contiguous, ordered IS and OOS dates and a warm-up period")

    official = Parameters(**config["parameters"])
    variants = [(case["name"], replace(official, **{k: v for k, v in case.items() if k != "name"}))
                for case in config["robustness"]]
    specifications = [official, *(params for _, params in variants)]
    for params in specifications:
        params.validate(len(universe))
    if len(set(specifications)) != len(specifications):
        raise ValueError("The default and robustness specifications must be distinct")

    adjusted, dollar_volume, fetched_at = load_prices(symbols, benchmark, fetch_start, end)
    bil_returns = adjusted[rf_proxy].pct_change(fill_method=None)
    stock_prices, stock_volume = adjusted[universe], dollar_volume[universe]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance Adj Close (auto_adjust=False), split- and distribution-adjusted total return")
    print(f"OFFICIAL_PARAMETERS: {json.dumps(asdict(official), allow_nan=False)}")
    print(f"ROBUSTNESS (IS ONLY through {is_end.date()}):")
    is_prices, is_volume, is_bil = stock_prices.loc[:is_end], stock_volume.loc[:is_end], bil_returns.loc[:is_end]
    for name, params in variants:
        targets = scheduled_targets(is_prices, is_volume, is_bil, params, start)
        results = simulate(is_prices, targets, params, start)
        print(f"ROBUSTNESS_{name}: {json.dumps(metrics(results, is_bil), allow_nan=False)}")

    targets = scheduled_targets(stock_prices, stock_volume, bil_returns, official, start)
    daily_results = simulate(stock_prices, targets, official, start)
    first = adjusted.index.searchsorted(start)
    benchmark_targets = {first: np.ones(1)}
    benchmark_daily = simulate(adjusted[[benchmark]], benchmark_targets, official, start)
    reports = period_metrics(daily_results, bil_returns, is_end, oos_start)
    benchmark_reports = period_metrics(benchmark_daily, bil_returns, is_end, oos_start)
    print(f"EXECUTION: {int(daily_results['skipped_fills'].sum())} skipped fills, "
          f"{int(daily_results['stale_marks'].sum())} stale stock marks")
    for label, report in reports.items():
        print(f"{label.upper()}: {json.dumps(report, allow_nan=False)}")
    print(f"BENCHMARK: {benchmark} buy and hold, with entry cost and slippage")
    for label, report in benchmark_reports.items():
        print(f"BENCHMARK_{label.upper()}: {json.dumps(report, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(specifications)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **reports,
        "benchmark": {"ticker": benchmark, **benchmark_reports},
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60 + 45)
    try:
        main()
    finally:
        signal.alarm(0)

"""Cross-asset volatility forecasting and equal risk contribution for C526.

Paper source: Fu Lei, Ge Shi, "Research on Financial Multi-Asset Portfolio Risk
Prediction Model Based on Convolutional Neural Networks and Image Processing" (2024).
https://arxiv.org/abs/2412.03618 (withdrawn, no license for the current version).
https://arxiv.org/pdf/2412.03618v2 (arXiv non-exclusive distribution license).
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Data source: Yahoo Finance, via yfinance (Apache-2.0).
https://finance.yahoo.com/quote/SPY/history/
https://github.com/ranaroussi/yfinance

Read-only implementation references, with no source code copied:
https://github.com/convexfi/riskparity.py (MIT)
https://github.com/convexfi/riskparity.py/blob/main/src/riskparityportfolio/vanilla.h (MIT)
https://pypi.org/project/riskparityportfolio/ (MIT)
https://github.com/marius-stos/portfolio-construction-risk (MIT)
https://github.com/marius-stos/portfolio-construction-risk/blob/main/portfolio_risk/backtest.py (MIT)
https://github.com/marius-stos/portfolio-construction-risk/blob/main/portfolio_risk/optimizers.py (MIT)
https://github.com/dcajasn/Riskfolio-Lib (BSD-3-Clause)
https://pypi.org/project/riskfolio-lib/ (BSD-3-Clause)
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/RiskParityPortfolioOptimizer.cs (Apache-2.0)
"""

import io
import json
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_prices(data_config):
    """Return unmodified yfinance tables and the oldest snapshot timestamp."""
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = data_config["history_start"].isoformat()
    end = data_config["sample_end_exclusive"].isoformat()
    tables = {}
    timestamps = []
    snapshots = {}

    for symbol in [*data_config["universe"], data_config["risk_free"]]:
        if not re.fullmatch(r"[A-Z]{1,5}", symbol):
            raise ValueError(f"Expected a US ETF ticker, got {symbol!r}")
        snapshots[symbol] = cache_dir / f"yahoo_{symbol}_daily_raw_{start}_{end}.csv"

    missing = {symbol: path for symbol, path in snapshots.items() if not path.exists()}
    if missing:
        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            yf.config.debug.hide_exceptions = False
            for symbol, path in missing.items():
                download_snapshot(yf, symbol, start, end, path)

    for symbol, path in snapshots.items():
        header, csv_bytes = path.read_bytes().split(b"\n", maxsplit=1)
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing snapshot timestamp in {path}")
        stamp = datetime.fromisoformat(header[len(prefix):].decode("utf-8"))
        if stamp.utcoffset() is None:
            raise ValueError(f"Snapshot timestamp has no time zone in {path}")
        timestamps.append(stamp)
        tables[symbol] = pd.read_csv(io.BytesIO(csv_bytes), index_col=0)

    return tables, min(timestamps).isoformat()


def download_snapshot(yf, symbol, start, end, path):
    table = yf.Ticker(symbol).history(
        start=start,
        end=end,
        interval="1d",
        auto_adjust=False,
        actions=True,
        repair=False,
        keepna=True,
        timeout=15,
    )
    if table.empty:
        raise RuntimeError(f"Yahoo Finance returned no rows for {symbol}")
    first = pd.Timestamp(table.index[0])
    last = pd.Timestamp(table.index[-1])
    if (first.tz_localize(None) - pd.Timestamp(start)).days > 7 or (
        pd.Timestamp(end) - last.tz_localize(None)
    ).days > 7:
        raise RuntimeError(f"Yahoo Finance returned incomplete coverage for {symbol}")
    stamp = datetime.now(timezone.utc).isoformat()
    csv_bytes = table.to_csv().encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(f"# fetched_at={stamp}\n".encode("utf-8"))
        temp.write(csv_bytes)
        temp_path = Path(temp.name)
    temp_path.replace(path)
# --- END DATA FETCH ---


def prepare_prices(tables, data_config):
    symbols = [*data_config["universe"], data_config["risk_free"]]
    fields = ("Open", "Close", "Distribution")
    prices = {field: {} for field in fields}
    calendar = None

    for symbol in symbols:
        table = tables[symbol].copy()
        # Daily Yahoo timestamps are at midnight in the US exchange time zone.
        table.index = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Unexpected session ordering for {symbol}")
        if calendar is None:
            calendar = table.index
        elif not calendar.equals(table.index):
            raise ValueError(f"Session calendar mismatch for {symbol}")
        if not {"Open", "Close", "Dividends", "Stock Splits"}.issubset(table):
            raise ValueError(f"Missing price or action columns for {symbol}")

        table["Distribution"] = table["Dividends"] + table.get("Capital Gains", 0.0)
        values = table[list(fields)].to_numpy()
        if not np.isfinite(values).all() or np.any(values[:, :2] <= 0) or np.any(values[:, 2] < 0):
            raise ValueError(f"Invalid price or distribution for {symbol}")
        for field in fields:
            prices[field][symbol] = table[field]

    start = pd.Timestamp(data_config["history_start"])
    end = pd.Timestamp(data_config["sample_end_exclusive"])
    if not 0 <= (calendar[0] - start).days <= 7 or not 1 <= (end - calendar[-1]).days <= 7:
        raise ValueError("Price history does not cover the requested dates")
    return {field: pd.DataFrame(columns) for field, columns in prices.items()}


def total_returns(prices):
    # Same ex-date reinvestment at the opening price as in the simulation.
    reinvestment = 1.0 + prices["Distribution"] / prices["Open"]
    return prices["Close"] * reinvestment / prices["Close"].shift(1) - 1.0


def forecast_volatility(history, horizon, persistence_cap):
    """Fit a separate AR(1) to each trailing log-volatility series."""
    lagged, observed = history[:-1], history[1:]
    x_mean, y_mean = lagged.mean(axis=0), observed.mean(axis=0)
    centered = lagged - x_mean
    variation = (centered**2).sum(axis=0)
    slope = np.divide(
        (centered * (observed - y_mean)).sum(axis=0),
        variation,
        out=np.zeros_like(variation),
        where=variation > 0,
    )
    slope = np.clip(slope, -persistence_cap, persistence_cap)
    intercept = y_mean - slope * x_mean
    level = observed[-1]
    variances = []
    for _ in range(horizon):
        level = intercept + slope * level
        variances.append(np.exp(2.0 * level))
    return np.sqrt(np.mean(variances, axis=0))


def equal_risk_weights(covariance):
    budget = 1.0 / len(covariance)
    volatility = np.sqrt(np.diag(covariance))
    correlation = covariance / np.outer(volatility, volatility)

    def objective(candidate):
        marginal = correlation @ candidate
        value = 0.5 * (candidate @ marginal) - budget * np.log(candidate).sum()
        return value, marginal - budget / candidate

    result = minimize(
        objective,
        np.full(len(covariance), np.sqrt(budget)),
        jac=True,
        method="L-BFGS-B",
        bounds=[(1e-8, None)] * len(covariance),
        options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 300},
    )
    weights = result.x / volatility
    weights /= weights.sum()
    contributions = weights * (covariance @ weights)
    if not np.allclose(contributions / contributions.sum(), budget, rtol=0, atol=1e-6):
        raise RuntimeError(f"Equal-risk optimizer did not converge: {result.message}")
    return weights


def month_schedule(dates, begin, lag_sessions):
    month = dates.to_period("M")
    first_sessions = np.flatnonzero(month[1:] != month[:-1]) + 1
    schedule = {}
    for first in first_sessions:
        close_row = first - 1
        fill_row = close_row + lag_sessions
        if begin <= fill_row < len(dates):
            schedule[fill_row] = close_row
    return schedule


def risk_targets(returns, schedule, model, lookback, use_forecast=True):
    realized = returns.rolling(lookback).std()
    log_volatility = np.log(realized.clip(lower=1e-8))
    fit_window = model["ar_fit_window"]
    horizon = model["forecast_horizon"]
    shrinkage = model["correlation_shrinkage"]
    shrink_target = np.eye(returns.shape[1])
    targets = {}
    for fill_row, close_row in schedule.items():
        start = close_row - lookback + 1
        fit_start = close_row - fit_window
        if start < 1 or (use_forecast and fit_start < lookback):
            raise ValueError("Insufficient warm-up history for the first eligible signal")
        trailing_returns = returns.iloc[start:close_row + 1].to_numpy()
        correlation = np.corrcoef(trailing_returns, rowvar=False)
        correlation = (1.0 - shrinkage) * correlation + shrinkage * shrink_target
        if not np.isfinite(correlation).all():
            raise ValueError(f"Undefined trailing correlation at {returns.index[close_row]:%Y-%m-%d}")

        volatility = realized.iloc[close_row].to_numpy()
        if use_forecast:
            model_history = log_volatility.iloc[fit_start:close_row + 1].to_numpy()
            volatility = forecast_volatility(model_history, horizon, model["ar_persistence_cap"])
        covariance = correlation * np.outer(volatility, volatility)
        targets[fill_row] = equal_risk_weights(covariance)
    return targets


def rebalance(positions, cash, open_prices, weights, cost_rate):
    values = positions * open_prices
    opening_value = values.sum() + cash
    desired_change = opening_value * weights - values
    sold = np.maximum(-desired_change, 0)
    wanted = np.maximum(desired_change, 0)
    cash += sold.sum() * (1.0 - cost_rate)
    wanted_cost = wanted.sum() * (1.0 + cost_rate)
    if wanted_cost > cash:
        wanted *= cash / wanted_cost
    cash -= wanted.sum() * (1.0 + cost_rate)
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance overspent available cash")
    positions = (values - sold + wanted) / open_prices
    traded = sold + wanted
    n_trades = np.count_nonzero(traded > 1e-12 * opening_value)
    return positions, max(cash, 0.0), traded.sum() / opening_value, n_trades


def simulate(prices, symbols, begin, targets, cost_rate):
    open_prices = prices["Open"][symbols].to_numpy()
    close_prices = prices["Close"][symbols].to_numpy()
    distributions = prices["Distribution"][symbols].to_numpy()
    positions = np.zeros(len(symbols))
    previous_value = cash = 1.0
    daily_results = []
    for row in range(begin, len(open_prices)):
        opening = open_prices[row]
        # Only units carried into the session receive the ex-date distribution.
        positions *= 1.0 + distributions[row] / opening
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance(
                positions, cash, opening, targets[row], cost_rate
            )
        closing_value = positions @ close_prices[row] + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(
        daily_results, index=prices["Close"].index[begin:], columns=["return", "turnover", "n_trades"]
    )


def metrics(daily, risk_free):
    period_returns = daily["return"]
    if len(period_returns) < 2:
        raise ValueError("Each reported period requires at least two sessions")
    excess = period_returns - risk_free.loc[daily.index]
    growth = np.concatenate(([1.0], (1.0 + period_returns).cumprod().to_numpy()))
    volatility = period_returns.std() * np.sqrt(SESSIONS_PER_YEAR)
    excess_volatility = excess.std() * np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility),
        "sharpe": float(period_returns.mean() * SESSIONS_PER_YEAR / volatility),
        "sharpe_excess": float(excess.mean() * SESSIONS_PER_YEAR / excess_volatility),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def print_report(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    data = config["data"]
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    symbols = data["universe"]
    lag = execution["lag_sessions"]
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    stress_multiplier = robustness["stress_cost_multiplier"]
    lookback = model["volatility_lookback"]
    if len(symbols) < 2 or len(set(symbols)) != len(symbols) or data["risk_free"] in symbols:
        raise ValueError("Expected distinct ETF symbols for the universe and risk-free proxy")
    if (
        not isinstance(lag, int)
        or lag < 1
        or min(execution["cost_bps"], execution["slippage_bps"]) < 0
        or not 0 < rate < stress_multiplier * rate < 1
    ):
        raise ValueError("Invalid execution lag or cost settings")
    if not data["history_start"] < data["sample_start"] <= data["is_end"] < data["sample_end_exclusive"]:
        raise ValueError("Expected dates in warm-up, in-sample, out-of-sample order")

    tables, fetched_at = fetch_prices(data)
    prices = prepare_prices(tables, data)
    dates = prices["Close"].index
    cutoff = pd.Timestamp(data["is_end"])
    begin = dates.searchsorted(pd.Timestamp(data["sample_start"]))
    returns = total_returns(prices)
    risk_free = returns[data["risk_free"]]
    asset_returns = returns[symbols]
    official_schedule = month_schedule(dates, begin, lag)

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with ex-date distributions reinvested at the open")

    is_prices = {field: table.loc[:cutoff] for field, table in prices.items()}
    is_returns = asset_returns.loc[:cutoff]
    is_risk_free = risk_free.loc[:cutoff]
    is_schedule = month_schedule(is_returns.index, begin, lag)
    variants = [
        (f"rolling window {window}", window, True, rate)
        for window in robustness["volatility_lookbacks"]
    ]
    variants.extend([
        ("trailing covariance without AR", lookback, False, rate),
        (f"{stress_multiplier:g}x cost and slippage", lookback, True, rate * stress_multiplier),
    ])
    print("ROBUSTNESS (IS only)")
    for label, window, use_forecast, variant_rate in variants:
        targets = risk_targets(is_returns, is_schedule, model, window, use_forecast)
        variant = simulate(is_prices, symbols, begin, targets, variant_rate)
        print_report(label, metrics(variant, is_risk_free))

    official_targets = risk_targets(asset_returns, official_schedule, model, lookback)
    official = simulate(prices, symbols, begin, official_targets, rate)
    equally_weighted = np.full(len(symbols), 1.0 / len(symbols))
    benchmark_targets = dict.fromkeys(official_schedule, equally_weighted)
    benchmark = simulate(prices, symbols, begin, benchmark_targets, rate)
    periods = {
        "is": official.index[official.index <= cutoff],
        "oos": official.index[official.index > cutoff],
        "full": official.index,
    }
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
    }
    benchmark_results = {}
    for label, period in periods.items():
        results[label] = metrics(official.loc[period], risk_free)
        print_report(f"STRATEGY {label.upper()}", results[label])
        benchmark_results[label] = metrics(benchmark.loc[period], risk_free)
        print_report(f"BENCHMARK equal-weight {label.upper()}", benchmark_results[label])
    results["benchmark"] = benchmark_results["full"]
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official strategy must produce fills in both sample periods")

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("LOOK_AHEAD_CHECK: trailing close inputs, later open sizing, announced ex-date distributions, "
          "split-adjusted units, fixed defaults and IS-only variants")
    print_report("RESULTS_JSON", results)


if __name__ == "__main__":
    signal.alarm(840)
    main()

"""Lagged single-index minimum variance for the Malaysian equity basket.

Paper: Comparison of Markowitz Model and Single-Index Model on Portfolio
Selection of Malaysian Stocks, Zhang Chern Lee, Wei Yun Tan, Hoong Khen Koo,
and Wilson Pang (2024), CC BY 4.0, https://arxiv.org/abs/2401.05264
https://arxiv.org/pdf/2401.05264
PyPortfolioOpt (MIT), sample covariance and long-only variance minimization:
https://github.com/PyPortfolio/PyPortfolioOpt
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/risk_models.html
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html
https://pypi.org/project/pyportfolioopt/
Riskfolio-Lib (BSD-3-Clause), factor covariance with diagonal residual risk:
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/ParamsEstimation.py
https://pypi.org/project/riskfolio-lib/
Independent implementation of the statistical and execution methods.
Data source: Yahoo Finance (finance.yahoo.com) via yfinance.
"""

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


PRICE_ADJUSTMENT = (
    "Yahoo Finance Adj Close ratios for signals; split-adjusted Open and Close "
    "for fills and marks, with reported cash dividends credited at ex-date close"
)


# --- DATA FETCH (network) ---
def load_raw_data(config):
    """Return untouched yfinance tables and the most recent snapshot timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = pd.Timestamp(config["data_start"]).date().isoformat()
    end = (pd.Timestamp(config["backtest_end"]) + pd.Timedelta(days=1)).date().isoformat()
    symbols = [*config["universe"], config["market_index"], config["risk_free_ticker"]]
    cache_paths = {
        symbol: cache_dir / f"{symbol}_{start}_{end}_daily.csv" for symbol in symbols
    }
    missing = [symbol for symbol, path in cache_paths.items() if not path.exists()]
    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as temporary_dir:
            yf.set_tz_cache_location(temporary_dir)
            yf.config.debug.hide_exceptions = False
            for symbol in missing:
                frame = yf.Ticker(symbol).history(
                    start=start, end=end, interval="1d", auto_adjust=False,
                    actions=True, keepna=True, repair=False, timeout=15,
                )
                if frame.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily rows for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                raw_csv = frame.to_csv().encode("utf-8")
                temp_path = Path(temporary_dir) / cache_paths[symbol].name
                temp_path.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw_csv)
                temp_path.replace(cache_paths[symbol])

    raw_tables = {}
    timestamps = []
    for symbol, path in cache_paths.items():
        with path.open("rb") as cached:
            header = cached.readline().decode().rstrip("\n")
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            raw_tables[symbol] = pd.read_csv(BytesIO(cached.read()), index_col=0)
    return raw_tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    close_marks: pd.DataFrame
    dividends: pd.DataFrame
    monthly_returns: pd.DataFrame
    risk_free: pd.Series


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    symbols = [*config["universe"], config["market_index"], config["risk_free_ticker"]]
    if (len(config["universe"]) < 2 or len(set(symbols)) != len(symbols)
            or any(not re.fullmatch(r"[A-Z0-9.^]+", symbol) for symbol in symbols)):
        raise ValueError("Expected distinct Yahoo Finance symbols and at least two stocks")
    if config["risk_free_ticker"] != "^IRX":
        raise ValueError("The discount-yield conversion requires ^IRX")
    dates = [pd.Timestamp(config[key]) for key in
             ("data_start", "backtest_start", "is_end", "backtest_end")]
    if not dates[0] < dates[1] <= dates[2] < dates[3]:
        raise ValueError("Invalid warm-up, backtest, or IS/OOS dates")
    if type(config["signal_lag_sessions"]) is not int or config["signal_lag_sessions"] < 1:
        raise ValueError("signal_lag_sessions must be a positive integer")
    staleness = config["max_signal_stale_sessions"]
    if type(staleness) is not int or staleness < 0:
        raise ValueError("max_signal_stale_sessions must be a nonnegative integer")
    windows = [config["lookback_months"], *config["robustness"]["lookback_months"]]
    if (len(set(windows)) != len(windows)
            or any(type(months) is not int or months < 3 for months in windows)):
        raise ValueError("Lookbacks must be distinct integers of at least three months")
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    multiplier = config["robustness"]["friction_multiplier"]
    if not (cost > 0 and slippage > 0 and multiplier > 1
            and (cost + slippage) * multiplier < 10_000):
        raise ValueError("Positive fees and slippage must total less than 100%, including stress")
    return config


def local_session_dates(raw_table, symbol):
    table = raw_table.copy()
    table.index = pd.DatetimeIndex(pd.to_datetime(table.index.str[:10], format="%Y-%m-%d"))
    if table.index.has_duplicates or not table.index.is_monotonic_increasing:
        raise ValueError(f"Duplicate or unordered daily rows for {symbol}")
    return table


def risk_free_returns(sessions, irx):
    # Even the same calendar day's US close happens after the Malaysian close.
    prior_dates = sessions[:-1] - pd.Timedelta(days=1)
    annual_discount_yield = irx.dropna().reindex(prior_dates, method="ffill").to_numpy() / 100
    discount_price = 1 - annual_discount_yield * 91 / 360
    elapsed_days = (sessions[1:] - sessions[:-1]).days.to_numpy()
    reference = np.full(len(sessions), np.nan)
    reference[1:] = discount_price ** (-elapsed_days / 91) - 1
    return pd.Series(reference, index=sessions)


def prepare_data(raw_tables, config):
    tables = {symbol: local_session_dates(table, symbol) for symbol, table in raw_tables.items()}
    stocks = config["universe"]
    market = config["market_index"]
    sessions = tables[market].index

    opens = pd.DataFrame({symbol: tables[symbol]["Open"] for symbol in stocks}, index=sessions)
    closes = pd.DataFrame({symbol: tables[symbol]["Close"] for symbol in stocks}, index=sessions)
    adjusted = pd.DataFrame(
        {symbol: tables[symbol]["Adj Close"] for symbol in [*stocks, market]}, index=sessions
    )
    dividends = pd.DataFrame(
        {symbol: tables[symbol]["Dividends"] for symbol in stocks}, index=sessions
    ).fillna(0.0)
    if not np.isfinite(dividends.to_numpy()).all() or (dividends < 0).to_numpy().any():
        raise ValueError("Invalid cash dividend in the snapshot")
    opens = opens.where((opens > 0) & np.isfinite(opens))
    closes = closes.where((closes > 0) & np.isfinite(closes))
    adjusted = adjusted.where((adjusted > 0) & np.isfinite(adjusted))
    staleness = config["max_signal_stale_sessions"]
    if staleness:
        adjusted = adjusted.ffill(limit=staleness)
    month_starts = ~sessions.to_period("M").duplicated()
    monthly_returns = adjusted.loc[month_starts].pct_change(fill_method=None)
    reference = risk_free_returns(sessions, tables[config["risk_free_ticker"]]["Close"])
    close_marks = closes.fillna(opens).ffill()
    return MarketData(opens, close_marks, dividends, monthly_returns, reference)


def estimate_covariance(window, single_index):
    stocks = window[:, :-1]
    if not single_index:
        return np.cov(stocks, rowvar=False, ddof=1)

    # Centering gives the OLS slopes and residuals for a regression with intercept.
    centered_stocks = stocks - stocks.mean(axis=0)
    market = window[:, -1] - window[:, -1].mean()
    market_sum_squares = market @ market
    if market_sum_squares <= 0:
        raise ValueError("The rolling market return has zero variance")
    beta = (market @ centered_stocks) / market_sum_squares
    residuals = centered_stocks - np.outer(market, beta)
    market_variance = market_sum_squares / (len(market) - 1)
    return market_variance * np.outer(beta, beta) + np.diag(residuals.var(axis=0, ddof=1))


def minimum_variance(covariance):
    scale = np.diag(covariance).max()
    if not np.isfinite(covariance).all() or scale <= 0:
        raise ValueError("Minimum variance requires a finite, nonzero covariance matrix")
    scaled = covariance / scale
    count = len(scaled)
    result = minimize(
        fun=lambda weights: weights @ scaled @ weights,
        jac=lambda weights: 2 * scaled @ weights,
        x0=np.full(count, 1 / count),
        method="SLSQP",
        bounds=[(0, 1)] * count,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isclose(result.x.sum(), 1.0, atol=1e-8, rtol=0):
        raise RuntimeError(f"Minimum variance solve failed: {result.message}")
    weights = np.where(result.x > 1e-10, result.x, 0.0)
    return weights / weights.sum()


def fill_at_open(positions, cash, opens, weights, friction_rate):
    current_values = positions * opens
    opening_value = cash + current_values.sum()

    def total_outlay(invested):
        traded = np.abs(weights * invested - current_values).sum()
        return invested + traded * friction_rate - opening_value

    # Solve for fully invested target weights after paying both sides' friction.
    invested = brentq(total_outlay, 0, opening_value, xtol=1e-14)
    target_values = weights * invested
    traded_values = np.abs(target_values - current_values)
    gross = traded_values.sum()
    cash = opening_value - target_values.sum() - gross * friction_rate
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance would overspend available cash")
    trades = np.count_nonzero(traded_values > 1e-10 * opening_value)
    return target_values / opens, max(0.0, cash), gross / opening_value, trades


def simulate(data, dates, lookback, lag, friction_rate, *, single_index):
    month_rows = {day: row for row, day in enumerate(data.monthly_returns.index)}
    monthly_returns = data.monthly_returns.to_numpy()
    daily_opens = data.opens.loc[dates].to_numpy()
    close_marks = data.close_marks.loc[dates].to_numpy()
    dividends = data.dividends.loc[dates].to_numpy()
    positions = np.zeros(daily_opens.shape[1])
    cash = previous_value = 1.0
    pending = None
    records = []
    for row, day in enumerate(dates):
        # Ex-date eligibility is determined by the positions carried overnight.
        dividend_cash = positions @ dividends[row]
        turnover = 0.0
        trades = 0
        if pending is not None and row >= pending[0] and np.isfinite(daily_opens[row]).all():
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, daily_opens[row], pending[1], friction_rate
            )
            pending = None

        # A dividend is available for subsequent sessions only.
        cash += dividend_cash
        value = cash + positions @ np.nan_to_num(close_marks[row], nan=0.0)
        records.append((value / previous_value - 1, turnover, trades))
        previous_value = value

        month_row = month_rows.get(day)
        if month_row is not None and month_row >= lookback:
            window = monthly_returns[month_row - lookback + 1:month_row + 1]
            if np.isfinite(window).all():
                weights = minimum_variance(estimate_covariance(window, single_index))
                pending = (row + lag, weights)

    daily_results = pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades"])
    if daily_results["n_trades"].sum() == 0:
        raise RuntimeError("No simulated fills in the requested sample")
    return daily_results


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise ValueError("Incomplete metrics sample or missing risk-free observations")
    values = np.concatenate(([1.0], (1 + returns).cumprod().to_numpy()))
    frequency = 252
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(values[-1] ** (frequency / len(returns)) - 1),
        "ann_vol": float(vol * np.sqrt(frequency)),
        "sharpe": float(returns.mean() / vol * np.sqrt(frequency)) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(frequency)) if excess_vol else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * frequency),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = read_config()
    raw_tables, fetched_at = load_raw_data(config)
    data = prepare_data(raw_tables, config)
    start = pd.Timestamp(config["backtest_start"])
    end = pd.Timestamp(config["backtest_end"])
    split = pd.Timestamp(config["is_end"])
    sessions = data.opens.index
    dates = sessions[(sessions >= start) & (sessions <= end)]
    is_dates, oos_dates = dates[dates <= split], dates[dates > split]
    if min(len(is_dates), len(oos_dates)) < 2:
        raise ValueError("Both evaluation periods require at least two market sessions")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"IS: {is_dates[0].date()} to {is_dates[-1].date()}")
    print(f"OOS: {oos_dates[0].date()} to {oos_dates[-1].date()}")

    lookback = config["lookback_months"]
    lag = config["signal_lag_sessions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    variants = [(f"lookback={months}m", months, friction)
                for months in config["robustness"]["lookback_months"]]
    stress = config["robustness"]["friction_multiplier"]
    variants.append((f"cost and slippage x{stress:g}", lookback, friction * stress))
    trials = 0
    print("ROBUSTNESS (IS only)")
    for label, months, rate in variants:
        sensitivity = simulate(data, is_dates, months, lag, rate, single_index=True)
        trials += 1
        print(f"  {label} {json.dumps(metrics(sensitivity, data.risk_free), allow_nan=False)}")

    official = simulate(data, dates, lookback, lag, friction, single_index=True)
    benchmark = simulate(data, dates, lookback, lag, friction, single_index=False)
    trials += 2
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[0].date().isoformat(), "end": dates[-1].date().isoformat()},
    }
    benchmark_metrics = {}
    for label, period in (("is", is_dates), ("oos", oos_dates), ("full", dates)):
        payload[label] = metrics(official.loc[period], data.risk_free)
        benchmark_metrics[label] = metrics(benchmark.loc[period], data.risk_free)
        print(f"SINGLE_INDEX {label.upper()}: {json.dumps(payload[label], allow_nan=False)}")
        print(f"MARKOWITZ {label.upper()}: {json.dumps(benchmark_metrics[label], allow_nan=False)}")
    payload["benchmark"] = benchmark_metrics["full"]
    if payload["is"]["n_trades"] <= 0 or payload["oos"]["n_trades"] <= 0:
        raise RuntimeError("The official run requires fills in both IS and OOS")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

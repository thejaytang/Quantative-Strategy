"""C297: annual walk-forward test of maximum Sharpe, minimum variance and equal weights.

Paper: https://arxiv.org/abs/2309.13696
PyPortfolioOpt, MIT (optimization reference):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/UserGuide.rst
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
QuantConnect LEAN, Apache 2.0 (rolling-window reference):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
https://github.com/QuantConnect/Lean/blob/master/LICENSE
Comparable example (description only): https://github.com/aam-007/portfolio-data-analysis
The implementation is original.
"""

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from pandas.tseries.holiday import (
    AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr,
    USMemorialDay, USPresidentsDay, USThanksgivingDay, nearest_workday,
    sunday_to_monday,
)
from scipy.optimize import brentq, minimize


FOLDER = Path(__file__).resolve().parent
CACHE = FOLDER / "data_cache"
SESSIONS_PER_YEAR = 252
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


class NyseHolidays(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


def expected_sessions(start, end):
    weekdays = pd.bdate_range(start, end)
    special_closures = pd.to_datetime(["2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"])
    return weekdays.difference(NyseHolidays().holidays(start, end).union(special_closures))


def validate_prices(prices, tickers, sessions):
    missing = sessions.difference(prices.index)
    extra = prices.index.difference(sessions)
    if len(missing) or len(extra) or not prices.index.is_unique:
        raise ValueError(f"Quote calendar mismatch: missing={list(missing[:5])}, extra={list(extra[:5])}")
    required = pd.MultiIndex.from_product([FIELDS, tickers])
    prices = prices.reindex(index=sessions, columns=required)
    price_fields = required.get_level_values(0).isin(("Open", "Close"))
    invalid = ~np.isfinite(prices) | prices.lt(0) | (prices.eq(0) & price_fields)
    if invalid.any().any():
        row, column = np.argwhere(invalid.to_numpy())[0]
        raise ValueError(f"Missing or invalid quote: {prices.columns[column]}, {prices.index[row].date()}")
    return prices


def get_prices(tickers, start, end):
    sessions = expected_sessions(start, end)
    key = json.dumps([tickers, str(start.date()), str(end.date()), FIELDS])
    cache_file = CACHE / f"yahoo_daily_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv.gz"
    if cache_file.exists():
        with gzip.open(cache_file, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip()).isoformat()
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return validate_prices(prices, tickers, sessions), fetched_at, cache_file

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as request_dir:
        yf.set_tz_cache_location(request_dir)
        for attempt in range(2):
            prices = yf.download(
                tickers,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, repair=False,
                ignore_tz=True, threads=4, timeout=12, progress=False,
            )
            fetched_at = datetime.now(timezone.utc).isoformat()
            # Yahoo returns an optional capital-gains field only for some funds.
            # Missing entire price series are still rejected below.
            for ticker in tickers:
                if ("Capital Gains", ticker) not in prices.columns:
                    prices["Capital Gains", ticker] = 0.0
            try:
                prices = validate_prices(prices, tickers, sessions)
            except ValueError:
                if attempt == 1:
                    raise
            else:
                break

    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temporary:
        pending = Path(temporary.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8", newline="") as target:
            target.write(f"{fetched_at}\n")
            prices.to_csv(target)
        pending.replace(cache_file)
    finally:
        pending.unlink(missing_ok=True)
    return prices, fetched_at, cache_file


def total_returns(prices):
    opens, closes = prices["Open"], prices["Close"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    return ((opens + distributions) / closes.shift(1)) * (closes / opens) - 1.0


def allocation(window, annual_mode, risk_free):
    count = len(window.columns)
    equal = np.full(count, 1.0 / count)
    if annual_mode == "equal_weight":
        return equal

    covariance = window.cov().to_numpy()
    variances = covariance.diagonal()
    if not np.isfinite(covariance).all() or (variances <= 0).any():
        raise ValueError("Invalid covariance estimate")
    covariance = covariance / variances.max()
    constraint_vector = np.ones(count)
    initial = equal
    if annual_mode == "max_sharpe":
        excess = window.mean().to_numpy() - risk_free.mean()
        if excess.max() <= 0:
            # With all excess means nonpositive, diversification cannot improve
            # on the best standalone ratio by the triangle inequality for risk.
            weights = np.zeros(count)
            weights[np.argmax(excess / np.sqrt(variances))] = 1.0
            return weights
        constraint_vector = excess / excess.max()
        initial = np.zeros(count)
        initial[np.argmax(excess)] = 1.0

    solution = minimize(
        lambda weights: float(weights @ covariance @ weights),
        initial,
        jac=lambda weights: 2 * covariance @ weights,
        method="SLSQP",
        bounds=[(0.0, None)] * count,
        constraints=[{
            "type": "eq",
            "fun": lambda weights: constraint_vector @ weights - 1.0,
            "jac": lambda weights: constraint_vector,
        }],
        options={"ftol": 1e-12, "maxiter": 200},
    )
    raw = solution.x
    if (not solution.success or not np.isfinite(raw).all() or raw.min() < -1e-9
            or abs(constraint_vector @ raw - 1.0) > 1e-8):
        raise RuntimeError(f"{annual_mode} optimization failed: {solution.message}")
    weights = np.maximum(raw, 0.0)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, opening_prices, weights, friction):
    opening_values = positions * opening_prices
    gross_value = opening_values.sum() + cash
    current = opening_values / gross_value
    # Post-fee value is a fraction of the pre-trade value. Costs are proportional
    # to the absolute dollar difference between the two sets of exposures.
    after_fee = brentq(lambda size: size + friction * np.abs(weights * size - current).sum() - 1, 0, 1)
    changes = weights * after_fee * gross_value - opening_values
    sold = np.maximum(-changes, 0.0)
    bought = np.maximum(changes, 0.0)
    available = cash + sold.sum() * (1 - friction)
    buying_cost = bought.sum() * (1 + friction)
    if buying_cost:
        bought *= min(1.0, available / buying_cost)
    remaining_cash = available - bought.sum() * (1 + friction)
    if remaining_cash < -1e-12 * gross_value:
        raise RuntimeError("Opening rebalance ran out of cash")
    amounts = sold + bought
    return (
        (opening_values - sold + bought) / opening_prices,
        max(0.0, remaining_cash),
        float(amounts.sum() / gross_value),
        int(np.count_nonzero(amounts > 1e-10 * gross_value)),
    )


def run_daily(prices, tickers, risk_free_ticker, start, lookback, lag, friction, mode):
    dates = prices.index
    first = dates.searchsorted(start)
    opens = prices["Open"][tickers].to_numpy()
    closes = prices["Close"][tickers].to_numpy()
    distributions = (prices["Dividends"][tickers] + prices["Capital Gains"][tickers]).to_numpy()
    returns = total_returns(prices)
    stock_returns = returns[tickers]
    risk_free = returns[risk_free_ticker]
    positions = np.zeros(len(tickers))
    cash = previous_value = 1.0
    scheduled = {}
    matches = []
    daily_rows = []

    for row in range(first, len(dates)):
        opening_prices = opens[row]
        positions *= 1 + distributions[row] / opening_prices
        traded_value = trades = 0
        if row in scheduled:
            signal_day, weights = scheduled.pop(row)
            positions, cash, traded_value, trades = rebalance_at_open(
                positions, cash, opening_prices, weights, friction,
            )
            matches.append((signal_day, dates[row]))
        closing_value = cash + positions @ closes[row]
        daily_rows.append((closing_value / previous_value - 1.0, traded_value, trades))
        previous_value = closing_value

        if row == first or dates[row].year != dates[row - 1].year:
            if row < lookback:
                raise ValueError("Insufficient warmup for the annual signal")
            window = slice(row + 1 - lookback, row + 1)
            weights = allocation(stock_returns.iloc[window], mode, risk_free.iloc[window])
            scheduled[row + lag] = (dates[row], weights)

    daily_results = pd.DataFrame(daily_rows, index=dates[first:], columns=["return", "turnover", "n_trades"])
    daily_results["risk_free"] = risk_free.loc[daily_results.index]
    return daily_results, matches


def metrics(daily_results):
    daily = daily_results["return"].to_numpy()
    if len(daily) < 2:
        raise ValueError("Each reporting period needs at least two sessions")
    values = np.r_[1.0, np.cumprod(1.0 + daily)]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = daily.std(ddof=1)
    excess = daily - daily_results["risk_free"].to_numpy()
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(daily.mean() * scale / vol) if vol else None,
        "sharpe_excess": float(excess.mean() * scale / excess_vol) if excess_vol else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (FOLDER / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    tickers = config["universe"]
    risk_free = config["risk_free_ticker"]
    start, end, data_start, is_end, published = map(pd.Timestamp, (
        config["backtest_start"], config["backtest_end"], config["data_start"],
        config["is_end"], config["universe_published"],
    ))
    lookback = config["lookback_sessions"]
    lag = config["lag_sessions"]
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    nearby = config["robustness"]["lookback_sessions"]
    multiplier = config["robustness"]["friction_multiplier"]
    friction = (cost + slippage) / 10_000
    if (len(set(tickers + [risk_free])) != len(tickers) + 1 or len(tickers) < 2
            or not data_start < start <= is_end < end or not published < start
            or not isinstance(lag, int) or lag < 1 or config["rebalance"] != "annual"
            or any(not isinstance(days, int) or days < 2 for days in [lookback, *nearby])
            or len({lookback, *nearby}) != len(nearby) + 1
            or not (0 <= cost and 0 <= slippage and 0 < friction < friction * multiplier < 1)):
        raise ValueError("Invalid universe, calendar, annual schedule, lookback or cost configuration")

    prices, fetched_at, cache_file = get_prices(tickers + [risk_free], data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), ex-date distributions reinvested at open")
    print(f"DATA_SNAPSHOT_SHA256: {hashlib.sha256(cache_file.read_bytes()).hexdigest()}")

    summaries = {}
    trials = 0
    for mode in ("max_sharpe", "min_variance", "equal_weight"):
        daily_results, matches = run_daily(prices, tickers, risk_free, start, lookback, lag, friction, mode)
        report = {
            "is": metrics(daily_results.loc[:is_end]),
            "oos": metrics(daily_results.loc[daily_results.index > is_end]),
            "full": metrics(daily_results),
        }
        if not matches or report["full"]["n_trades"] == 0:
            raise RuntimeError(f"No fills for {mode}")
        summaries[mode] = report
        trials += int(mode != "equal_weight")
        first_signal, first_fill = matches[0]
        print(f"EXECUTION {mode}: first_signal={first_signal.date()} first_fill={first_fill.date()} rebalances={len(matches)}")
        for period, result in report.items():
            print(f"{mode.upper()} {period.upper()}: {json.dumps(result, allow_nan=False)}")

    # Truncate prices before computing returns, signal windows or execution for these trials.
    print("ROBUSTNESS (IS only, maximum Sharpe):")
    cases = [(f"lookback_{days}", days, friction) for days in nearby]
    cases.append((f"friction_{multiplier:g}x", lookback, friction * multiplier))
    for label, days, trial_friction in cases:
        daily_results, _ = run_daily(
            prices.loc[:is_end], tickers, risk_free, start, days, lag, trial_friction, "max_sharpe",
        )
        print(f"{label}: {json.dumps(metrics(daily_results), allow_nan=False)}")
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")

    evaluation_dates = prices.loc[start:end].index
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation_dates[0].date()), "end": str(evaluation_dates[-1].date())},
        **summaries["max_sharpe"],
        "benchmark": summaries["equal_weight"]["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

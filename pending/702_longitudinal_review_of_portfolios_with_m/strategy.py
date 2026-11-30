"""C270: rolling long-only minimum variance for Colombian and Latin American proxies.

Paper: https://arxiv.org/abs/2507.15111
Research references consulted before implementation (no source code copied):
PyPortfolioOpt (MIT)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
OptimalPortfolios (MIT)
https://raw.githubusercontent.com/ArturSepp/OptimalPortfolios/main/examples/getting_started/production_quickstart.py
https://pypi.org/project/optimalportfolios/
https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt
QuantConnect LEAN (Apache 2.0)
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
"""

import gzip
import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False; split-normalized open and close; "
    "cash distributions reinvested at the ex-date open in total-return units"
)


class UsEquityClosures(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr,
        USPresidentsDay,
        GoodFriday,
        USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, observance=nearest_workday, start_date="2022-01-01"),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
        Holiday("National Day of Mourning", year=2018, month=12, day=5),
    ]


def check_bars(bars, tickers, start, end):
    closures = UsEquityClosures().holidays(start, end)
    expected = pd.bdate_range(start, end).difference(closures)
    if not bars.index.equals(expected):
        missing = expected.difference(bars.index)
        unexpected = bars.index.difference(expected)
        raise ValueError(f"Unexpected session coverage, missing {list(missing[:6])}, extra {list(unexpected[:6])}")

    for field in ("Open", "Close", "Distribution", "Stock Splits"):
        values = bars[field][tickers]
        invalid = ~np.isfinite(values) | values.lt(0)
        if field in ("Open", "Close"):
            invalid |= values.eq(0)
        if invalid.to_numpy().any():
            raise ValueError(f"Missing or invalid {field} for {list(values.columns[invalid.any()])}")

    # Yahoo already represents both sides of a split in the same share units.
    gap = bars["Open"] / bars["Close"].shift(1)
    split_ratios = bars["Stock Splits"].where(bars["Stock Splits"].gt(0))
    if (np.log(gap).abs() > np.log(gap * split_ratios).abs()).to_numpy().any():
        raise ValueError("An opening gap at a reported split is inconsistent with split-normalized quotes")


def load_bars(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    signature = json.dumps([tickers, str(start.date()), str(end.date()), "raw_open_close_actions_v1"])
    cache_file = CACHE / f"yahoo_{hashlib.sha256(signature.encode()).hexdigest()[:16]}.csv.gz"
    if cache_file.exists():
        with gzip.open(cache_file, "rt", encoding="utf-8") as handle:
            fetched_at = datetime.fromisoformat(json.loads(handle.readline())["fetched_at"])
            bars = pd.read_csv(handle, header=[0, 1], index_col=0, parse_dates=True)
        if fetched_at.tzinfo is None:
            raise ValueError("The cache download timestamp needs a time zone")
        check_bars(bars, tickers, start, end)
        return bars, fetched_at, cache_file

    with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as request_dir:
        yf.set_tz_cache_location(request_dir)
        source = yf.download(
            tickers,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=False,
            actions=True,
            progress=False,
            timeout=12,
        )
    fetched_at = datetime.now(timezone.utc)
    required = {field: source[field].reindex(columns=tickers) for field in ("Open", "Close", "Dividends", "Stock Splits")}
    distributions = required.pop("Dividends")
    if "Capital Gains" in source.columns.get_level_values(0):
        gains = source["Capital Gains"].reindex(columns=tickers, fill_value=0)
        distributions = distributions + gains
    bars = pd.concat({**required, "Distribution": distributions}, axis=1)
    bars.index.name = "Date"
    check_bars(bars, tickers, start, end)

    with NamedTemporaryFile(dir=CACHE, prefix="snapshot_", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with gzip.open(temporary_path, "wt", encoding="utf-8") as handle:
            handle.write(json.dumps({"fetched_at": fetched_at.isoformat(), "source": f"yfinance {yf.__version__}"}) + "\n")
            bars.to_csv(handle)
        temporary_path.replace(cache_file)
    finally:
        temporary_path.unlink(missing_ok=True)
    return bars, fetched_at, cache_file


def minimum_variance(history):
    covariance = np.cov(history, rowvar=False, ddof=1)
    scale = np.diag(covariance).mean()
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("The rolling covariance has invalid variance")
    covariance /= scale
    size = len(covariance)
    equal = np.full(size, 1.0 / size)
    result = minimize(
        lambda weights: weights @ covariance @ weights,
        equal,
        jac=lambda weights: 2 * covariance @ weights,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if (not result.success or not np.isfinite(result.x).all()
            or result.x.min() < -1e-9 or abs(result.x.sum() - 1.0) > 1e-9):
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, opening_prices, weights, rate):
    opening_values = positions * opening_prices
    opening_value = opening_values.sum() + cash

    def funding_gap(budget):
        return budget + rate * np.abs(weights * budget - opening_values).sum() - opening_value

    budget = brentq(funding_gap, 0.0, opening_value, xtol=1e-15)
    changes = weights * budget - opening_values
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sales.sum() * (1.0 - rate)
    purchase_cost = buys.sum() * (1.0 + rate)
    if purchase_cost > available:
        if purchase_cost - available > 1e-10 * opening_value:
            raise RuntimeError("Rebalance exceeds available cash")
        buys *= available / purchase_cost
    cash = max(0.0, available - buys.sum() * (1.0 + rate))
    positions = (opening_values - sales + buys) / opening_prices
    traded_value = buys + sales
    return positions, cash, traded_value.sum() / opening_value, int((traded_value > 1e-10 * opening_value).sum())


def total_returns(bars, tickers):
    opens = bars["Open"][tickers]
    closes = bars["Close"][tickers]
    distributions = bars["Distribution"][tickers]
    return ((opens + distributions) / closes.shift(1)) * (closes / opens) - 1.0


def simulate(bars, universe, start, lookback, lag, rate, equal_weight=False):
    dates = bars.index
    opens = bars["Open"][universe].to_numpy()
    closes = bars["Close"][universe].to_numpy()
    distributions = bars["Distribution"][universe].to_numpy()
    asset_returns = total_returns(bars, universe).to_numpy()
    months = dates.to_period("M")
    first_session = np.r_[True, months[1:] != months[:-1]]
    start_row = dates.searchsorted(start)
    equal = np.full(len(universe), 1.0 / len(universe))
    positions = np.zeros(len(universe))
    cash = previous_value = 1.0
    scheduled = {}
    daily_results = []
    fill_dates = []

    for row in range(start_row, len(dates)):
        # Existing positions receive the distribution accrued at this open.
        positions *= 1.0 + distributions[row] / opens[row]
        turnover = trades = 0
        if row in scheduled:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, opens[row], scheduled.pop(row), rate,
            )
            if trades:
                fill_dates.append(dates[row])

        closing_value = cash + positions @ closes[row]
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value

        if first_session[row]:
            if row < lookback:
                raise ValueError(f"Insufficient history as of {dates[row].date()} for a {lookback}-session window")
            history = asset_returns[row - lookback + 1:row + 1]
            scheduled[row + lag] = equal if equal_weight else minimum_variance(history)

    results = pd.DataFrame(daily_results, index=dates[start_row:], columns=["return", "turnover", "trades"])
    return results, fill_dates


def metrics(daily_results, reference):
    returns = daily_results["return"]
    excess = returns - reference.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualizer = SESSIONS_PER_YEAR ** 0.5
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer) if np.isfinite(volatility) else None,
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, reference, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    reference_ticker = config["risk_free_proxy"]
    tickers = [*universe, reference_ticker]
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Specify at least two distinct assets and a separate risk-free proxy")
    dates = config["dates"]
    warmup, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start < is_end < end:
        raise ValueError("Dates must be ordered warmup_start, start, is_end, end")
    lookback = config["lookback_sessions"]
    alternatives = config["robustness"]["lookback_sessions"]
    multiplier = config["robustness"]["higher_cost_multiplier"]
    lag = config["signal_lag_sessions"]
    if config["rebalance"] != "first_session_of_month" or type(lag) is not int or lag < 1:
        raise ValueError("Use first_session_of_month and a positive integer lag in sessions")
    windows = [lookback, *alternatives]
    if len(alternatives) < 2 or len(set(windows)) != len(windows) or any(type(n) is not int or n < 2 for n in windows):
        raise ValueError("Supply a default and at least two distinct alternate integer windows of two sessions or more")
    commission, slippage = config["commission_bps"], config["slippage_bps"]
    rate = (commission + slippage) / 10_000.0
    if min(commission, slippage) < 0 or not (1 < multiplier and 0 < rate * multiplier < 1):
        raise ValueError("Use nonnegative costs and a higher-cost rate between the default rate and 100 percent")

    bars, fetched_at, cache_file = load_bars(tickers, warmup, end)
    reference = total_returns(bars, [reference_ticker])[reference_ticker]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"DATA_SHA256: {hashlib.sha256(cache_file.read_bytes()).hexdigest()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    is_bars = bars.loc[:is_end]
    print("ROBUSTNESS (IS only)")
    variants = [(n, 1.0) for n in alternatives] + [(lookback, multiplier)]
    for window, cost_scale in variants:
        sample, _ = simulate(is_bars, universe, start, window, lag, rate * cost_scale)
        result = metrics(sample, reference)
        print(f"  lookback={window}, commission_bps={commission * cost_scale:g}, "
              f"slippage_bps={slippage * cost_scale:g}: {json.dumps(result, allow_nan=False)}")

    daily_results, fills = simulate(bars, universe, start, lookback, lag, rate)
    benchmark, _ = simulate(bars, universe, start, lookback, lag, rate, equal_weight=True)
    strategy_periods = period_metrics(daily_results, reference, is_end)
    benchmark_periods = period_metrics(benchmark, reference, is_end)
    if any(strategy_periods[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The default strategy must record fills in both IS and OOS")

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print(f"已回测 | 确有交易 | {len(fills)} rebalance dates | first fill {fills[0].date()} | 待审查")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK (same universe, equal weight) {period.upper()}: "
              f"{json.dumps(benchmark_periods[period], allow_nan=False)}")

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **strategy_periods,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(120)
    try:
        main()
    finally:
        signal.alarm(0)

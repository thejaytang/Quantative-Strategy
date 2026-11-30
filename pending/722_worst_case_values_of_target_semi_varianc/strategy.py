"""Long-only ETF implementation of a worst-case target semivariance model.

Cai, Jiao, and Mao (2024), Theorem 3.1 and Section 5.1:
https://arxiv.org/abs/2410.01732
https://arxiv.org/html/2410.01732v2

Related research, PyPortfolioOpt EfficientSemivariance (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_semivariance.py
https://pyportfolioopt.readthedocs.io/en/latest/GeneralEfficientFrontier.html
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Riskfolio-Lib Worst Case Mean Variance notebook (BSD 3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
Author publications checked for a replication package:
https://www.math.uwaterloo.ca/~jcai/2021-09-publication.html
https://zhanyij.github.io/
The optimizer and simulation are independently implemented.
"""

import gzip
import hashlib
import json
import signal
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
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
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


class EquityClosures(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year's Day", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, observance=nearest_workday, start_date="2022-01-01"),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
        Holiday("Hurricane Sandy", year=2012, month=10, day=29),
        Holiday("Hurricane Sandy", year=2012, month=10, day=30),
        Holiday("Bush Day of Mourning", year=2018, month=12, day=5),
        Holiday("Carter Day of Mourning", year=2025, month=1, day=9),
    ]


@dataclass(frozen=True)
class Market:
    returns: pd.DataFrame
    overnight: pd.DataFrame
    intraday: pd.DataFrame
    target_pct: pd.Series


def check_prices(prices, tickers, quote, start, end):
    sessions = pd.bdate_range(start, end).difference(EquityClosures().holidays(start, end))
    if prices.empty or not prices.index.is_monotonic_increasing or not prices.index.is_unique:
        raise RuntimeError("Yahoo Finance history is empty or has invalid dates")
    bars = prices[["Open", "Close", "Distribution", "Splits"]]
    if not bars.dropna(how="all").index.equals(sessions):
        raise RuntimeError("Yahoo ETF dates do not match the US equity session calendar")
    bars = bars.loc[sessions]
    for field in ("Open", "Close", "Distribution", "Splits"):
        values = bars[field][tickers].to_numpy()
        if not np.isfinite(values).all() or (values < 0).any():
            raise RuntimeError(f"Missing or invalid Yahoo Finance {field}")
        if field in ("Open", "Close") and (values == 0).any():
            raise RuntimeError(f"Zero Yahoo Finance {field}")

    split = bars["Splits"].where(bars["Splits"] > 0)
    relative = bars["Open"] / bars["Close"].shift(1)
    if (np.log(relative).abs() > np.log(relative * split).abs()).to_numpy().any():
        raise RuntimeError("A split date has an inconsistent opening price adjustment")
    yields = prices["Yield"][quote].dropna()
    if yields.empty or not np.isfinite(yields.to_numpy()).all():
        raise RuntimeError(f"Missing or invalid short Treasury history for {quote}")


def load_prices(config):
    tickers = config["universe"] + [config["excess_reference"]]
    quote = config["treasury_quote"]
    start, end = map(pd.Timestamp, (config["data_start"], config["test_end"]))
    key = json.dumps(["yahoo_split_prices_and_events_v1", tickers, quote, str(start), str(end)])
    fingerprint = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_{fingerprint}.csv.gz"
    CACHE.mkdir(exist_ok=True)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
                                 float_precision="round_trip")
        check_prices(prices, tickers, quote, start, end)
        return prices, fetched_at

    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as client_cache:
        yf.set_tz_cache_location(client_cache)
        downloaded = yf.download(
            tickers + [quote], start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(), interval="1d",
            auto_adjust=False, back_adjust=False, actions=True, ignore_tz=True, threads=False,
            progress=False, timeout=15,
        )
    if downloaded.empty:
        raise RuntimeError("Yahoo Finance returned no daily history")
    dividends = downloaded["Dividends"][tickers]
    if "Capital Gains" in downloaded.columns.get_level_values(0):
        gains = downloaded["Capital Gains"].reindex(columns=tickers).fillna(0.0)
        dividends = dividends + gains
    prices = pd.concat({
        "Open": downloaded["Open"][tickers],
        "Close": downloaded["Close"][tickers],
        "Distribution": dividends,
        "Splits": downloaded["Stock Splits"][tickers],
        "Yield": downloaded["Close"][[quote]],
    }, axis=1)
    prices.index.name = "date"
    fetched_at = datetime.now(timezone.utc)
    check_prices(prices, tickers, quote, start, end)

    with NamedTemporaryFile(dir=CACHE, prefix=".snapshot-", delete=False) as pending:
        temporary = Path(pending.name)
    try:
        with gzip.open(temporary, "wt", encoding="utf-8") as target:
            target.write(fetched_at.isoformat(timespec="seconds") + "\n")
            prices.to_csv(target)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return prices, fetched_at


def market_factors(prices, config):
    closes = prices["Close"].dropna(how="all")
    opens = prices.loc[closes.index, "Open"]
    distributions = prices.loc[closes.index, "Distribution"]
    # Reinvest the existing positions' ex-date distributions at the open.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    returns = overnight * intraday - 1.0

    quotes = prices["Yield"][config["treasury_quote"]].dropna()
    lag = config["treasury_quote_lag_sessions"]
    quoted_date = quotes.index.to_series().reindex(closes.index, method="ffill").shift(lag)
    age = closes.index.to_series() - quoted_date
    available = quotes.reindex(closes.index, method="ffill").shift(lag)
    target_pct = available.where(age <= pd.Timedelta(days=config["max_treasury_quote_age_days"]))
    return Market(returns, overnight, intraday, target_pct / SESSIONS_PER_YEAR)


def objective(point, covariance, symmetric):
    weights, gap = point[:-1], point[-1]
    covariance_weights = covariance @ weights
    variance = weights @ covariance_weights
    if symmetric:
        risk = np.sqrt(variance)
        if gap < risk:
            shortfall = risk + gap
            return 0.5 * shortfall**2, shortfall * np.r_[covariance_weights / risk, 1.0]
    return variance + gap**2, 2.0 * np.r_[covariance_weights, gap]


def optimal_weights(history, target_pct, floor_buffer_bps, symmetric):
    # Percentage points give the objective and constraints comparable scales.
    daily_pct = history * 100.0
    mean = daily_pct.mean(axis=0)
    covariance = np.cov(daily_pct, rowvar=False)
    if np.linalg.eigvalsh(covariance)[0] <= 0:
        raise RuntimeError("The rolling covariance must be positive definite")
    size = len(mean)
    equal = np.full(size, 1.0 / size)
    equal_mean = mean @ equal
    floor_pct = min(target_pct - floor_buffer_bps / (100.0 * SESSIONS_PER_YEAR), equal_mean)
    start = np.r_[equal, max(target_pct - equal_mean, 0.0)]
    budget = np.r_[np.ones(size), 0.0]
    bounds_matrix = np.array([np.r_[mean, 0.0], np.r_[mean, 1.0]])
    minimums = np.array([floor_pct, target_pct])
    fit = minimize(
        objective, start, args=(covariance, symmetric), jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * size + [(0.0, None)],
        constraints=[
            {"type": "eq", "fun": lambda x: budget @ x - 1.0, "jac": lambda x: budget},
            {"type": "ineq", "fun": lambda x: bounds_matrix @ x - minimums,
             "jac": lambda x: bounds_matrix},
        ],
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if (not fit.success or not np.isfinite(fit.x).all()
            or abs(budget @ fit.x - 1.0) > 1e-8
            or (bounds_matrix @ fit.x < minimums - 1e-8).any()):
        raise RuntimeError(f"Worst-case semivariance optimization failed: {fit.message}")
    weights = np.maximum(fit.x[:-1], 0.0)
    return weights / weights.sum()


def monthly_targets(market, config):
    days = market.returns.index
    lookback = config["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    start = pd.Timestamp(config["test_start"])
    past_returns = market.returns[config["universe"]].to_numpy()
    periods = days.to_period("M")
    targets = {}
    for next_month_open in np.flatnonzero(periods[1:] != periods[:-1]) + 1:
        signal_day = next_month_open - 1
        fill_day = signal_day + lag
        if fill_day >= len(days) or days[fill_day] < start:
            continue
        first = signal_day - lookback + 1
        target = market.target_pct.iloc[signal_day]
        if first < 1 or not np.isfinite(target):
            raise RuntimeError(f"Insufficient signal history on {days[signal_day].date()}")
        try:
            targets[fill_day] = optimal_weights(
                past_returns[first:signal_day + 1], target,
                config["return_floor_buffer_bps_annual"], config["symmetric"],
            )
        except RuntimeError as error:
            raise RuntimeError(f"Signal on {days[signal_day].date()}: {error}") from error
    return targets


def fill_at_open(positions, cash, weights, fee):
    opening_value = positions.sum() + cash
    desired = opening_value * weights
    # Solve the self-financing budget for the common scale of the target positions.
    # The lower bound remains affordable at every step.
    lower, upper = 0.0, 1.0
    for _ in range(53):
        scale = (lower + upper) / 2.0
        target = desired * scale
        traded = np.abs(target - positions)
        remaining = opening_value - target.sum() - fee * traded.sum()
        if remaining >= 0.0:
            lower = scale
        else:
            upper = scale

    target = desired * lower
    traded = np.abs(target - positions)
    turnover = traded.sum() / opening_value
    cash = opening_value - target.sum() - fee * traded.sum()
    if cash < 0.0:
        raise RuntimeError("Negative cash at opening rebalance")
    return target, cash, turnover, int(np.count_nonzero(traded > 1e-10 * opening_value))


def simulate(market, targets, config):
    tickers = config["universe"]
    days = market.returns.index
    first = days.searchsorted(pd.Timestamp(config["test_start"]))
    if first < 1 or not targets:
        raise RuntimeError("The sample contains no scheduled rebalances with warmup data")
    overnight = market.overnight[tickers].to_numpy()
    intraday = market.intraday[tickers].to_numpy()
    fee = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    positions, cash = np.zeros(len(tickers)), 1.0
    previous_value = 1.0
    daily_results = []
    for day in range(first, len(days)):
        positions = positions * overnight[day]
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = fill_at_open(positions, cash, targets[day], fee)
        positions *= intraday[day]
        closing_value = positions.sum() + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades, cash))
        previous_value = closing_value
    return pd.DataFrame(daily_results, index=days[first:],
                        columns=["return", "turnover", "n_trades", "cash"])


def period_metrics(daily_results, bill_returns):
    daily = daily_results["return"]
    excess = daily - bill_returns.loc[daily.index]
    if len(daily) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise RuntimeError("Missing returns for the requested reporting period")
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol, excess_vol = daily.std(), excess.std()
    growth = (1.0 + daily).cumprod().to_numpy()
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(annualizer * daily.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / peak - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_json(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    is_end = pd.Timestamp(config["is_end"])
    universe = config["universe"]
    variants = config["robustness"]
    variant_fields = {
        "name", "lookback_sessions", "return_floor_buffer_bps_annual", "cost_bps",
        "slippage_bps", "symmetric",
    }
    if any(variant.keys() - variant_fields for variant in variants):
        raise ValueError("Robustness variants may change the optimization model or execution costs")
    for parameters in [config, *(config | variant for variant in variants)]:
        if (len(universe) < 2 or len(set(universe)) != len(universe)
                or not isinstance(parameters["signal_lag_sessions"], int)
                or parameters["signal_lag_sessions"] < 1
                or not isinstance(parameters["treasury_quote_lag_sessions"], int)
                or parameters["treasury_quote_lag_sessions"] < 1
                or not isinstance(parameters["lookback_sessions"], int)
                or parameters["lookback_sessions"] <= len(universe)
                or parameters["return_floor_buffer_bps_annual"] < 0
                or min(parameters["cost_bps"], parameters["slippage_bps"]) < 0
                or parameters["cost_bps"] + parameters["slippage_bps"] >= 10_000):
            raise ValueError("Invalid universe, lookback, lag, return floor buffer, or fee")
    data_start, test_start, test_end = (pd.Timestamp(config[key]) for key in ("data_start", "test_start", "test_end"))
    if not data_start < test_start <= is_end < test_end:
        raise ValueError("Invalid warmup, IS or OOS dates")

    prices, fetched_at = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC with ex-date open reinvestment")
    print("ROBUSTNESS (IS ONLY)")
    is_market = market_factors(prices.loc[:is_end], config)
    is_bill_returns = is_market.returns[config["excess_reference"]]
    trial_count = 0
    for variant in variants:
        parameters = config | variant
        variant_results = simulate(is_market, monthly_targets(is_market, parameters), parameters)
        print_json(variant["name"], period_metrics(variant_results, is_bill_returns))
        trial_count += 1

    full_market = market_factors(prices, config)
    targets = monthly_targets(full_market, config)
    daily_results = simulate(full_market, targets, config)
    trial_count += 1
    equal = np.full(len(universe), 1.0 / len(universe))
    benchmark = simulate(full_market, dict.fromkeys(targets, equal), config)
    bill_returns = full_market.returns[config["excess_reference"]]
    periods = {
        "is": daily_results.index <= is_end,
        "oos": daily_results.index > is_end,
        "full": np.ones(len(daily_results), dtype=bool),
    }
    strategy_stats = {name: period_metrics(daily_results.loc[mask], bill_returns) for name, mask in periods.items()}
    benchmark_stats = {name: period_metrics(benchmark.loc[mask], bill_returns) for name, mask in periods.items()}
    if any(stats["n_trades"] <= 0 for stats in strategy_stats.values()):
        raise RuntimeError("At least one reporting period has no strategy trades")
    for name in periods:
        print_json(name.upper(), strategy_stats[name])
        print_json(f"BENCHMARK MONTHLY EQUAL WEIGHT {name.upper()}", benchmark_stats[name])
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "price_start": full_market.returns.index[0].date().isoformat(),
            "is_end": daily_results.index[periods["is"]][-1].date().isoformat(),
            "oos_start": daily_results.index[periods["oos"]][0].date().isoformat(),
        },
        **strategy_stats,
        "benchmark": {"name": "monthly_equal_weight", **benchmark_stats["full"], **benchmark_stats},
    })


def stop_at_deadline(_signum, _frame):
    raise TimeoutError("The strategy exceeded its 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(840)
    main()

"""Long-only multisector minimum variance for research.

Multiscale Markowitz, Revant Nayar and Raphael Douady (2024), sections 3 and 7.
https://arxiv.org/abs/2411.13792
https://arxiv.org/html/2411.13792v1

Reference implementations, consulted for estimator and execution design.
PyPortfolioOpt (MIT):
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
OptimalPortfolios (MIT):
https://pypi.org/project/optimalportfolios/
https://github.com/ArturSepp/OptimalPortfolios/blob/main/examples/getting_started/production_quickstart.py
https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt
QuantConnect community example (ideas only):
https://www.quantconnect.com/forum/discussion/7330

Original strategy and simulator. Data client:
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
"""

import gzip
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from pandas.tseries import holiday
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-adjusted Open/Close and forward total returns "
    "with cash distributions reinvested at the ex-date open"
)


class EquityHolidays(holiday.AbstractHolidayCalendar):
    rules = [
        holiday.Holiday("New Year", month=1, day=1, observance=holiday.sunday_to_monday),
        holiday.USMartinLutherKingJr,
        holiday.USPresidentsDay,
        holiday.GoodFriday,
        holiday.USMemorialDay,
        holiday.Holiday(
            "Juneteenth", month=6, day=19, start_date="2022-01-01",
            observance=holiday.nearest_workday,
        ),
        holiday.Holiday("July 4", month=7, day=4, observance=holiday.nearest_workday),
        holiday.USLaborDay,
        holiday.USThanksgivingDay,
        holiday.Holiday("Christmas", month=12, day=25, observance=holiday.nearest_workday),
    ]


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    scales: tuple
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        object.__setattr__(self, "scales", tuple(self.scales))
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least 2")
        if (
            not self.scales
            or any(type(scale) is not int or scale < 1 for scale in self.scales)
            or len(set(self.scales)) != len(self.scales)
            or self.lookback_sessions < 3 * max(self.scales) - 1
        ):
            raise ValueError("Scales must be distinct positive integers with two blocks per offset")
        if type(self.lag_sessions) is not int or self.lag_sessions < 1:
            raise ValueError("lag_sessions must be a positive integer")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Costs and slippage must be nonnegative and total under 10000 bps")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def market_sessions(start, end, special_closures):
    closed = EquityHolidays().holidays(start, end).union(pd.to_datetime(special_closures))
    return pd.bdate_range(start, end).difference(closed)


def select_bars(bars, symbols, sessions):
    bars.index = pd.DatetimeIndex(bars.index).as_unit("ns")
    if not bars.index.equals(sessions.as_unit("ns")):
        missing = sessions.difference(bars.index).strftime("%Y-%m-%d").tolist()
        extra = bars.index.difference(sessions).strftime("%Y-%m-%d").tolist()
        raise ValueError(f"Yahoo sessions differ from the exchange calendar: {missing[:5]=}, {extra[:5]=}")

    fields = ["Open", "Close", "Dividends", "Stock Splits"]
    if "Capital Gains" in bars.columns.get_level_values(0):
        fields.append("Capital Gains")
    columns = pd.MultiIndex.from_product([fields, symbols], names=["Price", "Ticker"])
    bars = bars.reindex(columns=columns).astype(float)
    for field in fields:
        values = bars[field].to_numpy()
        bad = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            bad |= values == 0
        if bad.any():
            row, col = np.argwhere(bad)[0]
            raise ValueError(f"Missing or invalid Yahoo {field} for {symbols[col]} on {sessions[row].date()}")
    return bars


def cache_path(symbols, sessions):
    return CACHE / (
        f"yfinance_daily_{sessions[0]:%Y%m%d}_{sessions[-1]:%Y%m%d}_"
        f"{'-'.join(symbols)}.csv.gz"
    )


def save_snapshot(path, bars, fetched_at):
    with NamedTemporaryFile(dir=CACHE, prefix=".prices-", suffix=".csv.gz", delete=False) as temp:
        pending = Path(temp.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at.isoformat() + "\n")
            bars.to_csv(stream, index_label="Date")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def load_bars(symbols, sessions):
    path = cache_path(symbols, sessions)
    if path.is_file():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        if fetched_at.tzinfo is None:
            raise ValueError("The Yahoo snapshot must include a fetch timestamp with timezone")
        return select_bars(bars, symbols, sessions), fetched_at, "local Yahoo Finance snapshot"

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as request_dir:
        yf.set_tz_cache_location(request_dir)
        bars = yf.download(
            symbols,
            start=sessions[0].date().isoformat(),
            end=(sessions[-1] + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            group_by="column",
            auto_adjust=False,
            actions=True,
            repair=False,
            keepna=True,
            ignore_tz=True,
            threads=False,
            progress=False,
            timeout=12,
        )
    fetched_at = datetime.now(timezone.utc).replace(microsecond=0)
    bars = select_bars(bars, symbols, sessions)
    save_snapshot(path, bars, fetched_at)
    return bars, fetched_at, "Yahoo Finance download"


def price_factors(bars):
    opens = bars["Open"]
    closes = bars["Close"]
    distributions = bars["Dividends"]
    if "Capital Gains" in bars.columns.get_level_values(0):
        distributions = distributions + bars["Capital Gains"]

    # Prior positions earn the overnight move and any distribution on its ex-date.
    # Opening value uses the current Open and the previous Close.
    gap = (opens + distributions) / closes.shift()
    intraday = closes / opens
    return gap, intraday


def scale_covariance(window, scale):
    """Average covariance matrices from the disjoint blocks at each offset."""
    # Adjacent differences of cumulative returns give all scale-length sums.
    cumulative = np.vstack([np.zeros(window.shape[1]), window.cumsum(axis=0)])
    block_returns = cumulative[scale:] - cumulative[:-scale]
    phase_covariances = [
        np.cov(block_returns[offset::scale], rowvar=False, ddof=1) for offset in range(scale)
    ]
    return np.mean(phase_covariances, axis=0) / scale


def minimum_variance(covariance):
    num_assets = covariance.shape[0]
    equal = np.full(num_assets, 1.0 / num_assets)
    average_variance = np.trace(covariance) / num_assets
    if not np.isfinite(average_variance) or average_variance <= 0:
        raise ValueError("Risk estimate has no positive variance")
    normalized = covariance / average_variance
    result = minimize(
        lambda weights: weights @ normalized @ weights,
        equal,
        jac=lambda weights: 2 * (normalized @ weights),
        bounds=[(0.0, 1.0)] * num_assets,
        constraints=[{
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        }],
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = result.x
    if (
        not result.success
        or not np.isfinite(weights).all()
        or weights.min() < -1e-9
        or abs(weights.sum() - 1.0) > 1e-9
    ):
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.maximum(weights, 0.0)
    weights[weights < 1e-10] = 0.0
    return weights / weights.sum()


def scheduled_weights(log_returns, evaluation_start, model):
    months = log_returns.index.to_period("M")
    values = log_returns.to_numpy()
    targets = {}
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    for signal_row in first_sessions:
        if log_returns.index[signal_row] < evaluation_start:
            continue
        fill_row = signal_row + model.lag_sessions
        if fill_row >= len(values):
            break
        first_row = signal_row + 1 - model.lookback_sessions
        if first_row < 1:
            raise ValueError("The configured warmup does not cover the initial covariance window")

        window = values[first_row : signal_row + 1]
        covariance = np.mean([scale_covariance(window, scale) for scale in model.scales], axis=0)
        targets[fill_row] = minimum_variance(covariance)
    return targets


def execute_at_open(opening_values, cash, target, friction):
    opening_total = opening_values.sum() + cash
    opening_fractions = opening_values / opening_total

    def budget(invested_fraction):
        traded_fraction = np.abs(invested_fraction * target - opening_fractions).sum()
        return invested_fraction + friction * traded_fraction - 1.0

    # The post-cost invested amount covers fees on both buys and sells.
    invested_fraction = brentq(budget, 0.0, 1.0, xtol=1e-14)
    desired_fractions = invested_fraction * target
    trades = desired_fractions - opening_fractions
    turnover = np.abs(trades).sum()
    remaining_fraction = 1.0 - desired_fractions.sum() - friction * turnover
    if remaining_fraction < -1e-12:
        raise RuntimeError("Opening rebalance exceeded the available budget")
    cash = opening_total * max(0.0, remaining_fraction)
    num_trades = int(np.count_nonzero(np.abs(trades) > 1e-10))
    return opening_total * desired_fractions, cash, turnover, num_trades


def simulate(gap, intraday, evaluation_start, model):
    log_returns = np.log(gap * intraday)
    targets = scheduled_weights(log_returns, evaluation_start, model)
    gaps = gap.to_numpy()
    intraday_factors = intraday.to_numpy()
    first_session = gap.index.searchsorted(evaluation_start)
    positions = np.zeros(gap.shape[1])
    cash = 1.0
    previous_value = 1.0
    rows = []
    for row in range(first_session, len(gap)):
        opening_values = positions * gaps[row]
        turnover = num_trades = 0
        if row in targets:
            opening_values, cash, turnover, num_trades = execute_at_open(
                opening_values, cash, targets[row], model.friction
            )

        positions = opening_values * intraday_factors[row]
        closing_value = positions.sum() + cash
        rows.append((closing_value / previous_value - 1.0, turnover, num_trades, cash))
        previous_value = closing_value

    return pd.DataFrame(
        rows, index=gap.index[first_session:], columns=["return", "turnover", "n_trades", "cash"]
    )


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    growth = (1.0 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    annualizer = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(growth[-1] ** annualizer - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "max_drawdown": float(np.min(growth / peaks - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, oos_start):
    return {
        "is": metrics(daily_results.loc[daily_results.index < oos_start], risk_free),
        "oos": metrics(daily_results.loc[oos_start:], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    dates = config["dates"]
    warmup, start, oos_start, end = [
        pd.Timestamp(dates[key]) for key in ("warmup_start", "start", "oos_start", "end")
    ]
    symbols = [*config["universe"], config["risk_free_proxy"]]
    if len(symbols) < 3 or len(symbols) != len(set(symbols)):
        raise ValueError("Use at least two distinct sector ETF tickers and a separate cash proxy")
    if not warmup < start < oos_start < end:
        raise ValueError("Dates must be ordered warmup, evaluation start, OOS start, end")
    model = Model(**config["model"])
    benchmark_model = replace(model, scales=(1,))
    variants = {
        case["label"]: replace(model, **{key: value for key, value in case.items() if key != "label"})
        for case in config["robustness"]
    }
    trials = {model, benchmark_model, *variants.values()}
    if len(trials) != 2 + len(config["robustness"]):
        raise ValueError("Use distinct model specifications and labels for all trials")

    sessions = market_sessions(warmup, end, dates["special_market_closures"])
    bars, fetched_at, data_source = load_bars(symbols, sessions)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"DATA_SOURCE: {data_source}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    gap, intraday = price_factors(bars)
    gap, risk_free_gap = gap.iloc[:, :-1], gap.iloc[:, -1]
    intraday, risk_free_intraday = intraday.iloc[:, :-1], intraday.iloc[:, -1]
    risk_free = risk_free_gap * risk_free_intraday - 1.0

    in_sample = gap.index < oos_start
    print("ROBUSTNESS (IS only, fixed cases)")
    for label, variant in variants.items():
        daily_results = simulate(gap.loc[in_sample], intraday.loc[in_sample], start, variant)
        print(f"{label}: {json.dumps(metrics(daily_results, risk_free), allow_nan=False)}")

    official = simulate(gap, intraday, start, model)
    benchmark = simulate(gap, intraday, start, benchmark_model)
    official_metrics = period_metrics(official, risk_free, oos_start)
    benchmark_metrics = period_metrics(benchmark, risk_free, oos_start)
    if any(result["n_trades"] <= 0 for result in official_metrics.values()):
        raise RuntimeError("Official path must have executed simulated trades in both periods")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(official_metrics[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_metrics[period], allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print("已回测（待审）")
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": str(official.index[0].date()),
            "end": str(official.index[-1].date()),
        },
        **official_metrics,
        "benchmark": {"name": "single_scale_daily_minimum_variance", **benchmark_metrics["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(12 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

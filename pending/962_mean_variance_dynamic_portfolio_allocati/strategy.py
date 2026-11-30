"""Long-only, receding-horizon mean-variance allocation across US ETFs.

Research source (arXiv perpetual non-exclusive distribution license):
Areski Cousin, Jérôme Lelong, Tom Picard (2023), Mean-variance dynamic portfolio
allocation with transaction costs: a Wiener chaos expansion approach.
https://arxiv.org/abs/2305.16152
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Independent implementation informed by these Cvxportfolio examples
(GPL-3.0-or-later, research ideas only):
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py
https://pypi.org/project/cvxportfolio/ (package listing, GPLv3 metadata)

Data source: Yahoo Finance daily ETF bars and distributions via yfinance
(Apache-2.0 library, https://github.com/ranaroussi/yfinance).
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, minimize
import yaml


SESSIONS_PER_YEAR = 252
SESSIONS_PER_MONTH = 21
TRADE_TOLERANCE = 1e-8
PRICE_ADJUSTMENT = "Yahoo split-adjusted Open/Close; ex-date cash distributions; auto_adjust=False"


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    fast_lookback_sessions: int
    horizon_months: int
    risk_aversion: float
    slow_mean_weight: float
    fast_mean_weight: float
    fast_mean_decay: float
    covariance_shrinkage: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    commission_bps: float
    slippage_bps: float

    @property
    def cost_rate(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    returns: pd.DataFrame
    risk_free_ticker: str


# --- DATA FETCH (network) ---
def download_tables(tickers, start, end):
    cache_dir = Path("data_cache")
    paths = {ticker: cache_dir / f"yahoo_{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        # Keep yfinance's transient metadata and anonymous cookie cache local.
        with TemporaryDirectory(prefix=".yfinance-", dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            for ticker in missing:
                table = yf.Ticker(ticker).history(
                    start=start, end=end, interval="1d", actions=True,
                    auto_adjust=False, repair=False, rounding=False, keepna=True,
                    timeout=15,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily data for {ticker}")
                stamp = datetime.now(UTC).isoformat(timespec="seconds")
                # yfinance returns a table. Persist its unmodified CSV serialization.
                payload = table.to_csv(lineterminator="\n").encode("utf-8")
                path = paths[ticker]
                staged_path = Path(scratch) / path.name
                staged_path.write_bytes(f"# fetched_at={stamp}\n".encode("utf-8") + payload)
                staged_path.replace(path)

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open(encoding="utf-8", newline="") as stream:
            prefix, separator, stamp = stream.readline().strip().partition("=")
            if prefix != "# fetched_at" or not separator:
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(stamp))
            tables[ticker] = pd.read_csv(stream, index_col="Date")
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def prepare_market(tables, risk_free_ticker):
    opens, closes, distributions = {}, {}, {}
    sessions = None
    for ticker, raw_table in tables.items():
        table = raw_table.copy()
        dates = pd.to_datetime(table.index, format="ISO8601", utc=True)
        table.index = dates.tz_convert("America/New_York").tz_localize(None).normalize()
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Invalid session index for {ticker}")
        if sessions is None:
            sessions = table.index
        elif not table.index.equals(sessions):
            raise ValueError(f"Historical sessions differ for {ticker}")

        events = table[["Dividends", "Stock Splits"]].copy()
        if "Capital Gains" in table:
            events["Capital Gains"] = table["Capital Gains"]
        bars = table[["Open", "Close"]].to_numpy()
        if not np.isfinite(bars).all() or (bars <= 0).any():
            raise ValueError(f"Missing or invalid daily prices for {ticker}")
        if not np.isfinite(events.to_numpy()).all() or (events < 0).any().any():
            raise ValueError(f"Missing or invalid corporate actions for {ticker}")

        # Yahoo quotes and cash distributions are already in split-normalized units.
        opens[ticker], closes[ticker] = table["Open"], table["Close"]
        distributions[ticker] = events.drop(columns="Stock Splits").sum(axis=1)

    open_prices = pd.DataFrame(opens)
    close_prices = pd.DataFrame(closes)
    cash_distributions = pd.DataFrame(distributions)
    returns = (close_prices + cash_distributions) / close_prices.shift(1) - 1.0
    return Market(open_prices, close_prices, cash_distributions, returns, risk_free_ticker)


def forecast(window, model):
    slow_mean = window.mean(axis=0)
    fast_mean = window[-model.fast_lookback_sessions:].mean(axis=0)
    decay = model.fast_mean_decay ** np.arange(model.horizon_months)
    expected = SESSIONS_PER_MONTH * (
        model.slow_mean_weight * slow_mean
        + model.fast_mean_weight * decay[:, None] * (fast_mean - slow_mean)
    )
    covariance = np.cov(window, rowvar=False, ddof=1)
    shrinkage = model.covariance_shrinkage
    covariance = SESSIONS_PER_MONTH * (
        (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    )
    return expected, covariance


class AllocationProblem:
    """Convex stage-wise mean-variance objective with proportional turnover costs."""

    def __init__(self, horizon, n_assets):
        self.horizon = horizon
        self.n_assets = n_assets
        self.size = horizon * n_assets
        identity = np.eye(self.size)
        self.difference = identity - np.eye(self.size, k=-n_assets)
        self.budget = LinearConstraint(
            np.hstack((np.kron(np.eye(horizon), np.ones((1, n_assets))), np.zeros((horizon, self.size)))),
            1.0, 1.0,
        )
        # The second half of the decision vector bounds absolute weight changes.
        self.turnover = np.vstack((
            np.hstack((self.difference, -identity)),
            np.hstack((-self.difference, -identity)),
        ))

    def first_weights(self, current, expected, covariance, risk_aversion, cost_rate):
        anchor = np.zeros(self.size)
        anchor[:self.n_assets] = current
        turnover_limit = np.concatenate((anchor, -anchor))
        turnover_constraint = LinearConstraint(self.turnover, -np.inf, turnover_limit)
        scale = 1000.0
        penalty = np.full(self.size, scale * cost_rate)

        def objective(decision):
            weights = decision[:self.size].reshape(self.horizon, self.n_assets)
            covariance_weights = weights @ covariance
            value = scale * np.sum(0.5 * risk_aversion * weights * covariance_weights - weights * expected)
            value += penalty @ decision[self.size:]
            gradient = scale * (risk_aversion * covariance_weights - expected)
            return value, np.concatenate((gradient.ravel(), penalty))

        initial_weights = np.full(self.size, 1.0 / self.n_assets)
        initial = np.concatenate((initial_weights, np.abs(self.difference @ initial_weights - anchor)))
        result = minimize(
            objective, initial, jac=True, method="SLSQP", bounds=Bounds(0.0, 1.0),
            constraints=(self.budget, turnover_constraint),
            options={"ftol": 1e-9, "maxiter": 120},
        )
        if not result.success:
            raise RuntimeError(f"Allocation solver failed: {result.message}")
        weights = result.x[:self.n_assets]
        return weights / weights.sum()


def execute_at_open(positions, cash, prices, target, rate):
    values = positions * prices
    opening_value = cash + values.sum()
    minimum_trade = opening_value * TRADE_TOLERANCE
    changes = target * opening_value - values
    sells = np.where(changes < -minimum_trade, np.minimum(-changes, values), 0.0)
    buys = np.where(changes > minimum_trade, changes, 0.0)
    available = cash + (1 - rate) * sells.sum()
    needed = (1 + rate) * buys.sum()
    if needed > available:
        buys *= available / needed
    cash = available - (1 + rate) * buys.sum()
    if cash < -opening_value * 1e-12:
        raise RuntimeError("Opening rebalance exceeds available cash")
    positions = (values - sells + buys) / prices
    turnover = (sells.sum() + buys.sum()) / opening_value
    fills = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, max(cash, 0.0), turnover, fills


def simulate(market, model, execution, start, end):
    dates = market.closes.loc[:end].index
    opens = market.opens.loc[:end].to_numpy()
    closes = market.closes.loc[:end].to_numpy()
    distributions = market.distributions.loc[:end].to_numpy()
    returns = market.returns.loc[:end]
    cash_proxy = returns[market.risk_free_ticker]
    excess_returns = returns.sub(cash_proxy, axis=0).to_numpy()
    start_row = dates.searchsorted(start)
    if start_row < model.lookback_sessions or start_row >= len(dates):
        raise ValueError("Insufficient trading sessions for the sample and lookback")

    n_assets = closes.shape[1]
    allocation = AllocationProblem(model.horizon_months, n_assets)
    cost_rate = execution.cost_rate
    positions = np.zeros(n_assets)
    cash = previous_value = 1.0
    pending = {}
    daily_results = []
    for row in range(start_row, len(dates)):
        previous_positions = positions
        turnover = 0.0
        fills = 0
        if row in pending:
            positions, cash, turnover, fills = execute_at_open(
                positions, cash, opens[row], pending.pop(row), cost_rate,
            )

        # Credit ex-date distributions at the close to positions carried overnight.
        cash += previous_positions @ distributions[row]
        position_values = positions * closes[row]
        value = cash + position_values.sum()
        daily_results.append((value / previous_value - 1, turnover, fills))
        previous_value = value

        if row == start_row or dates[row].month != dates[row - 1].month:
            window = excess_returns[row - model.lookback_sessions + 1:row + 1]
            expected, covariance = forecast(window, model)
            target = allocation.first_weights(position_values / value, expected, covariance,
                                              model.risk_aversion, cost_rate)
            pending[row + execution.lag_sessions] = target

    daily = pd.DataFrame(daily_results, index=dates[start_row:], columns=["return", "turnover", "n_trades"])
    daily["cash_proxy_return"] = cash_proxy
    return daily


def metrics(daily):
    if len(daily) < 2:
        raise ValueError("Reporting periods require at least two trading sessions")
    returns = daily["return"].to_numpy()
    excess = returns - daily["cash_proxy_return"].to_numpy()
    values = np.concatenate(([1.0], np.cumprod(1 + returns)))
    daily_volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualization = SESSIONS_PER_YEAR / len(daily)
    root_sessions = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(values[-1] ** annualization - 1),
        "ann_vol": float(daily_volatility * root_sessions),
        "sharpe": float(root_sessions * returns.mean() / daily_volatility) if daily_volatility else None,
        "sharpe_excess": float(root_sessions * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily["turnover"].sum() * annualization),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, is_end):
    is_mask = daily.index <= is_end
    return {"is": metrics(daily.loc[is_mask]), "oos": metrics(daily.loc[~is_mask]), "full": metrics(daily)}


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    tickers = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    dates = config["dates"]
    start, is_end, end = (pd.Timestamp(dates[key]) for key in ("start", "is_end", "end"))
    if not pd.Timestamp(dates["download_start"]) < start < is_end < end:
        raise ValueError("Invalid download, sample or IS/OOS dates")
    if len(set(tickers)) != len(tickers) or len(tickers) < 2 or risk_free_ticker not in tickers:
        raise ValueError("Provide a distinct ETF universe including the cash proxy")
    if any(not ticker.isascii() or not ticker.isalpha() or not ticker.isupper() for ticker in tickers):
        raise ValueError("Expected uppercase US-listed ETF symbols")
    robustness = config["robustness"]
    multiplier = robustness["execution_cost_multiplier"]
    if (execution.lag_sessions < 1 or not 0 < multiplier * execution.cost_rate < 1
            or min(execution.commission_bps, execution.slippage_bps) <= 0):
        raise ValueError("Execution needs positive costs, slippage, and session lag")
    if (not 1 <= model.fast_lookback_sessions < model.lookback_sessions
            or min(model.horizon_months, *robustness["horizon_months"]) < 1
            or min(model.risk_aversion, *robustness["risk_aversion"]) <= 0
            or not 0 <= model.covariance_shrinkage <= 1 or not 0 < model.fast_mean_decay < 1):
        raise ValueError("Invalid forecast or allocation parameters")

    download_end = (end + pd.Timedelta(days=1)).date().isoformat()
    tables, fetched_at = download_tables(tickers, dates["download_start"], download_end)
    market = prepare_market(tables, risk_free_ticker)
    if market.closes.index[-1] < end - pd.Timedelta(days=4):
        raise ValueError("Yahoo Finance data end before the requested sample")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    variants = [
        (f"horizon_months={horizon}", replace(model, horizon_months=horizon), execution)
        for horizon in robustness["horizon_months"]
    ]
    variants.extend(
        (f"risk_aversion={risk}", replace(model, risk_aversion=risk), execution)
        for risk in robustness["risk_aversion"]
    )
    variants.append((f"execution_cost_multiplier={multiplier}", model, replace(
        execution, commission_bps=execution.commission_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )))

    print("ROBUSTNESS (IS only)", flush=True)
    trials = set()
    for label, variant, variant_execution in variants:
        daily = simulate(market, variant, variant_execution, start, is_end)
        trials.add((variant, variant_execution))
        print(f"  {label} {json.dumps(metrics(daily), allow_nan=False)}", flush=True)

    daily = simulate(market, model, execution, start, end)
    trials.add((model, execution))
    baseline = replace(model, horizon_months=1)
    benchmark_daily = simulate(market, baseline, execution, start, end)
    trials.add((baseline, execution))
    periods = period_metrics(daily, is_end)
    benchmark = period_metrics(benchmark_daily, is_end)
    if min(period["n_trades"] for period in periods.values()) < 1:
        raise RuntimeError("The official backtest must have fills in each reporting period")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print("已回测")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": daily.index[0].date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **periods,
        "benchmark": {"name": "sequential_single_period_mean_variance", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

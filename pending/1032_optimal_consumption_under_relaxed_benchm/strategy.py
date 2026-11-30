"""1032. Monthly spending and allocation with relaxed SPY benchmark tracking.

Paper: Optimal consumption under relaxed benchmark tracking and consumption drawdown
constraint, Lijun Bo, Yijie Huang, Kaixin Yan, Xiang Yu (2024).
https://arxiv.org/abs/2410.16611 (arXiv perpetual non-exclusive distribution license)
https://arxiv.org/html/2410.16611v1 (arXiv perpetual non-exclusive distribution license)
Research references, used for ideas:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py (BSD-3-Clause)
https://pypi.org/project/riskfolio-lib/ (BSD-3-Clause)
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/portfolio_simulation.py (GPL-3.0)
https://pypi.org/project/cvxportfolio/ (GPL-3.0)
Data source: Yahoo Finance public daily prices and corporate actions via yfinance
(https://github.com/ranaroussi/yfinance, Apache-2.0).
"""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (yfinance auto_adjust=False); "
    "ex-date distributions on prior units reinvested at the close"
)


# --- DATA FETCH (network) ---
from curl_cffi import CurlError, Session
from yfinance.scrapers.history import PriceHistory


class YahooChart:
    """Provide yfinance exclusively with anonymous Yahoo Finance chart responses."""

    chart_path = "/v8/finance/chart/"
    primary = "https://query2.finance.yahoo.com"
    secondary = "https://query1.finance.yahoo.com"

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=10):
        if not url.startswith(self.primary + self.chart_path):
            raise ValueError(f"Unexpected Yahoo Finance route: {url}")
        path = url.removeprefix(self.primary)
        failures = []
        for host in (self.primary, self.secondary):
            try:
                response = self.session.get(host + path, params=params, timeout=timeout)
            except CurlError as error:
                failures.append(f"{host}: {error}")
                continue
            if response.status_code == 200:
                return response
            failures.append(f"{host}: HTTP {response.status_code}")
        raise RuntimeError("Yahoo Finance chart failed: " + ", ".join(failures))

    cache_get = get


def fetch_raw_tables(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    prefix = b"# fetched_at="
    tables, timestamps = {}, []
    with Session(headers={"User-Agent": "Mozilla/5.0"}, allow_redirects=False) as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = cache / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}_yahoo_daily.csv"
            if not path.exists():
                history = PriceHistory(chart, symbol, "America/New_York", session)
                raw = history.history(
                    start=start.date().isoformat(),
                    end=(end + timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, keepna=True,
                    repair=False, timeout=10,
                )
                if raw.empty or raw.index[-1].date() < (end - timedelta(days=7)).date():
                    raise RuntimeError(f"Incomplete Yahoo history for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # The HTTP body is JSON. Keep the complete yfinance table as exposed in CSV.
                payload = prefix + fetched_at.encode("ascii") + b"\n" + raw.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as stream:
                    temporary = Path(stream.name)
                    try:
                        stream.write(payload)
                        stream.close()
                        temporary.replace(path)
                    finally:
                        temporary.unlink(missing_ok=True)
            header, separator, body = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
            tables[symbol] = pd.read_csv(BytesIO(body), index_col=0)
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    transaction_cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.transaction_cost_bps + self.slippage_bps) / 10_000

    def validate(self):
        if type(self.lag_sessions) is not int or not 1 <= self.lag_sessions <= 15:
            raise ValueError("Monthly signals require a lag of 1 to 15 sessions")
        fees = (self.transaction_cost_bps, self.slippage_bps)
        if not all(np.isfinite(fee) and fee >= 0 for fee in fees) or self.friction >= 1:
            raise ValueError("Costs and slippage must be finite, nonnegative and total less than 100%")


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    scenario_sessions: int
    consumption_exponent: float
    consumption_floor_fraction: float
    shortfall_penalty: float
    annual_discount_rate: float
    portfolio_drawdown_penalty: float
    monthly_spending_reference: float
    max_monthly_spending_multiple: float
    max_monthly_spending_fraction: float
    equity_steps: int
    spending_steps: int

    def validate(self):
        integers = (self.lookback_sessions, self.scenario_sessions, self.equity_steps, self.spending_steps)
        if not all(type(number) is int and number >= 2 for number in integers):
            raise ValueError("Windows and grid sizes must be integers of at least two")
        if self.scenario_sessions >= self.lookback_sessions:
            raise ValueError("Scenario length must be shorter than the lookback")
        if not all(np.isfinite(value) for value in vars(self).values()):
            raise ValueError("Model parameters must be finite")
        if not 0 < self.consumption_floor_fraction <= 1 or self.consumption_exponent >= 0:
            raise ValueError("Expected a positive floor fraction and a negative utility exponent")
        if not 0 < self.monthly_spending_reference or not 0 < self.max_monthly_spending_fraction < 1:
            raise ValueError("Invalid spending reference or budget cap")
        if self.max_monthly_spending_multiple < 1:
            raise ValueError("Spending limit must cover the initial reference")
        if min(self.shortfall_penalty, self.portfolio_drawdown_penalty, self.annual_discount_rate) < 0:
            raise ValueError("Penalties and discount rate must be nonnegative")


def prepare_market(raw, symbols, warmup, end):
    tables = {}
    for symbol in symbols:
        table = raw[symbol].copy()
        table.index = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if table.empty or not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Invalid session index for {symbol}")
        if not {"Open", "Close", "Dividends", "Stock Splits"}.issubset(table.columns):
            raise ValueError(f"Incomplete prices or corporate actions for {symbol}")
        table["Distribution"] = table["Dividends"] + table.get("Capital Gains", 0.0)
        columns = table[["Open", "Close", "Distribution"]].astype(float)
        values = columns.to_numpy()
        if not np.isfinite(values).all() or (values[:, :2] <= 0).any() or (values[:, 2] < 0).any():
            raise ValueError(f"Invalid prices or distributions for {symbol}")
        tables[symbol] = columns
    sessions = tables[symbols[0]].index
    if not warmup <= sessions[0] <= warmup + timedelta(days=7):
        raise ValueError("Quotes do not cover the requested warmup")
    if not end - timedelta(days=7) <= sessions[-1] <= end:
        raise ValueError("Quotes do not cover the requested end")
    if any(not tables[symbol].index.equals(sessions) for symbol in symbols):
        raise ValueError("The ETF session indexes differ")
    return pd.concat(tables, axis=1).swaplevel(axis=1)


def net_investment(positions, weights, available, friction):
    """Solve invested + friction * gross traded = available by bisection."""
    low = np.zeros_like(available)
    high = available
    for _ in range(48):
        invested = (low + high) / 2
        traded = np.abs(invested[..., None] * weights - positions).sum(axis=-1)
        feasible = invested + friction * traded <= available
        low = np.where(feasible, invested, low)
        high = np.where(feasible, high, invested)
    return low


def monthly_decision(model, friction, paths, bill_paths, positions, cash, reference,
                     benchmark, previous_shortfall, drawdown_peak_ratio, spending_peak):
    """Choose one action using historical paired paths in BIL units."""
    value = (positions.sum() + cash) / reference
    equity_grid = np.linspace(0, 1, model.equity_steps + 1)
    weights = np.column_stack((equity_grid, 1 - equity_grid))
    floor = model.consumption_floor_fraction * spending_peak
    limit = min(
        model.monthly_spending_reference * model.max_monthly_spending_multiple,
        model.max_monthly_spending_fraction * (value - friction * positions.sum() / reference),
    )
    spending = np.linspace(min(floor, limit), limit, model.spending_steps)
    investable = np.broadcast_to(value - spending[:, None], (len(spending), len(weights)))
    invested = net_investment(positions / reference, weights, investable, friction)
    shape = (*invested.shape, len(paths))
    shortfall = np.full(shape, previous_shortfall)
    shortfall_cost = np.zeros(shape)
    high = np.full(shape, drawdown_peak_ratio)
    drawdown = np.zeros(shape)
    for step, (relative, bills) in enumerate(zip(paths.T, bill_paths.T)):
        growth = 1 + equity_grid[:, None] * (relative - 1)
        projected = invested[..., None] * growth
        discount = np.exp(-model.annual_discount_rate * step / SESSIONS_PER_YEAR)
        new_shortfall = np.maximum(shortfall, benchmark * relative - projected)
        shortfall_cost += discount * (new_shortfall - shortfall)
        shortfall = new_shortfall

        performance = projected * bills / investable[..., None]
        np.maximum(high, performance, out=high)
        np.maximum(drawdown, 1 - performance / high, out=drawdown)

    continuation = discount * np.log(projected / value).mean(axis=-1)
    ratio = spending / model.monthly_spending_reference
    utility = model.monthly_spending_reference * np.expm1(
        model.consumption_exponent * np.log(ratio)
    ) / model.consumption_exponent
    score = (
        utility[:, None] + continuation
        - model.shortfall_penalty * shortfall_cost.mean(axis=-1)
        - model.portfolio_drawdown_penalty * drawdown.mean(axis=-1)
    )
    spending_index, weight_index = np.unravel_index(np.argmax(score), score.shape)
    return weights[weight_index], float(spending[spending_index])


def rebalance(positions, cash, weights, withdrawal, friction):
    """Solve the cash balance with proportional charges on both sides."""
    available = float(positions.sum() + cash - withdrawal)
    if available < friction * positions.sum():
        raise RuntimeError("Insufficient proceeds for the planned withdrawal and trading costs")
    target = net_investment(positions, weights, np.asarray(available), friction) * weights
    traded = np.abs(target - positions)
    remaining_cash = available - (target.sum() + friction * traded.sum())
    if remaining_cash < -1e-12:
        raise RuntimeError("Opening trades would require borrowing")
    return target, max(0.0, remaining_cash), float(traded.sum()), int((traded > 1e-10).sum())


def simulate(market, start, execution, model=None, deadline=float("inf")):
    """Process an opening fill before marking the session close and next signal."""
    opens = market["Open"].to_numpy()
    closes = market["Close"].to_numpy()
    distributions = market["Distribution"].to_numpy()
    first = int(market.index.searchsorted(start))
    if first == len(market) or (model is not None and first < model.lookback_sessions):
        raise ValueError("Insufficient sessions or warmup")

    gross = np.ones_like(closes)
    gross[1:] = (closes[1:] + distributions[1:]) / closes[:-1]
    relative_history = np.cumprod(gross[:, 0] / gross[:, 1])
    bill_history = np.cumprod(gross[:, 1])
    reference, benchmark = 1.0, 1.0
    cash, previous_value, performance = 1.0, 1.0, 1.0
    shortfall, last_month = 0.0, None
    spending_peak = model.monthly_spending_reference if model is not None else 0.0
    pending = {}
    positions = np.zeros(2)
    records, performance_history = [], []

    for day in range(first, len(market)):
        if monotonic() > deadline:
            raise TimeoutError("Backtest reached its time limit")
        session = market.index[day]
        session_gross = closes[day] / opens[day] if day == first else gross[day]
        opening_positions = positions if day == first else positions * (opens[day] / closes[day - 1])
        opening_value = float(opening_positions.sum() + cash)
        turnover, trades, paid, missed_floor = 0.0, 0, 0.0, False
        if model is None and day == first:
            pending[day] = (np.array([1.0, 0.0]), 0.0, 1.0)
        if day in pending:
            weights, spending, signal_reference = pending.pop(day)
            if model is not None:
                paid = min(
                    spending * signal_reference,
                    model.max_monthly_spending_fraction
                    * (opening_value - execution.friction * opening_positions.sum()),
                )
                actual_spending = paid / signal_reference
                missed_floor = actual_spending + 1e-12 < model.consumption_floor_fraction * spending_peak
                spending_peak = max(spending_peak, actual_spending)
            opening_positions, cash, traded, trades = rebalance(
                opening_positions, cash, weights, paid, execution.friction
            )
            turnover = traded / opening_value

        # Only units carried through the prior close qualify for the distribution.
        distribution_value = 0.0 if day == first else positions * (distributions[day] / closes[day - 1])
        positions = opening_positions * (closes[day] / opens[day]) + distribution_value
        ending_value = float(positions.sum() + cash)
        daily_return = (opening_value / previous_value) * (ending_value / (opening_value - paid)) - 1
        performance *= 1 + daily_return
        performance_history.append(performance)
        reference *= session_gross[1]
        benchmark *= session_gross[0]
        shortfall = max(shortfall, (benchmark - ending_value) / reference)
        records.append((
            daily_return, session_gross[1] - 1, turnover, trades, paid, missed_floor,
            ending_value, shortfall, cash, positions[0] / ending_value,
        ))
        previous_value = ending_value

        month = (session.year, session.month)
        if model is not None and month != last_month:
            start_window = day - model.lookback_sessions
            window = slice(start_window, day + 1)
            relative_windows = sliding_window_view(relative_history[window], model.scenario_sessions + 1)
            bill_windows = sliding_window_view(bill_history[window], model.scenario_sessions + 1)
            peak_ratio = max(performance_history[-model.lookback_sessions:]) / performance
            weights, spending = monthly_decision(
                model, execution.friction, relative_windows / relative_windows[:, :1],
                bill_windows / bill_windows[:, :1], positions, cash, reference,
                benchmark / reference, shortfall, peak_ratio, spending_peak,
            )
            pending[day + execution.lag_sessions] = (weights, spending, reference)
        last_month = month

    return pd.DataFrame(
        records, index=market.index[first:],
        columns=["return", "bil_return", "turnover", "trades", "withdrawal", "missed_floor",
                 "value", "shortfall", "cash", "equity_weight"],
    )


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Metrics require at least two trading sessions")
    cumulative = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess = returns - daily_results["bil_return"].to_numpy()
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(cumulative[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR))
        if excess_volatility else None,
        "max_drawdown": float(np.min(cumulative / np.maximum.accumulate(cumulative) - 1)),
        "total_return": float(cumulative[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    deadline = monotonic() + 13 * 60
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    symbols = (config["universe"]["equity"], config["universe"]["treasury_bills"])
    if symbols != ("SPY", "BIL"):
        raise ValueError("This specification uses SPY and BIL")
    warmup, start, split, end = (
        pd.Timestamp(config["dates"][key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    if not warmup < start < split < end:
        raise ValueError("Invalid warmup, sample or split dates")
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    model.validate()
    execution.validate()

    raw, fetched_at = fetch_raw_tables(symbols, warmup, end)
    market = prepare_market(raw, symbols, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    trials = 0
    print("ROBUSTNESS (IS only)")
    in_sample_market = market.loc[:split]
    for case in config["robustness"]:
        variant = replace(model, **case.get("model", {}))
        variant_execution = replace(execution, **case.get("execution", {}))
        variant.validate()
        variant_execution.validate()
        outcome = simulate(in_sample_market, start, variant_execution, variant, deadline=deadline)
        trials += 1
        print(f"{case['name']}: {json.dumps(metrics(outcome), allow_nan=False)}")

    daily_results = simulate(market, start, execution, model, deadline=deadline)
    trials += 1
    benchmark = simulate(market, start, execution, deadline=deadline)
    in_sample = daily_results.loc[:split]
    out_of_sample = daily_results.loc[daily_results.index > split]
    result = {
        "strategy": config["strategy"],
        "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())],
        "is": metrics(in_sample),
        "oos": metrics(out_of_sample),
        "full": metrics(daily_results),
        "benchmark": metrics(benchmark),
    }
    if result["full"]["n_trades"] == 0:
        raise RuntimeError("The default specification executed no trades")
    for key in ("is", "oos", "full", "benchmark"):
        print(f"{key.upper()}: {json.dumps(result[key], allow_nan=False)}")
    print(f"BENCHMARK IS: {json.dumps(metrics(benchmark.loc[in_sample.index]), allow_nan=False)}")
    print(f"BENCHMARK OOS: {json.dumps(metrics(benchmark.loc[out_of_sample.index]), allow_nan=False)}")
    print(f"MODEL DIAGNOSTICS: {json.dumps({
        'withdrawals': int((daily_results['withdrawal'] > 0).sum()),
        'spending_floor_misses': int(daily_results['missed_floor'].sum()),
        'max_shadow_shortfall_bil': float(daily_results['shortfall'].max()),
        'min_cash': float(daily_results['cash'].min()),
        'mean_equity_weight': float(daily_results['equity_weight'].mean()),
    }, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""Two-stage empirical mean–CVaR allocation for C426.

Paper: Time-Consistent Asset Allocation for Risk Measures in a Lévy Market,
Felix Fießinger and Mitja Stadje, 2023, https://arxiv.org/abs/2305.09471
The 2023 v1 uses the arXiv non-exclusive distribution license:
https://arxiv.org/abs/2305.09471v1
The revised v7 is CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

Open-source references (formulation only, independently written code):
PyPortfolioOpt EfficientCVaR (MIT), single-stage CVaR constraints:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Riskfolio-Lib Portfolio (BSD-3-Clause), single-stage mean-risk utility:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/

Data source: Yahoo Finance via yfinance (https://finance.yahoo.com/) and
FRED DTB3 (public domain, citation requested; https://fred.stlouisfed.org/series/DTB3).
https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3
yfinance client (Apache-2.0): https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

import json
from collections import deque
from dataclasses import dataclass, replace
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from pandas.tseries.holiday import USFederalHolidayCalendar
from scipy.optimize import linprog
from scipy.sparse import csc_matrix, eye, hstack


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    stage_sessions: int
    scenario_stride_sessions: int
    confidence: float
    risk_aversion: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    fred_lag_federal_business_days: int
    distribution_cash_delay_days: int
    cost_bps: float
    slippage_bps: float


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    total_return: pd.DataFrame
    bill_log_rate: pd.Series

    def through(self, day):
        return Market(
            self.opens.loc[:day], self.closes.loc[:day], self.distributions.loc[:day],
            self.total_return.loc[:day], self.bill_log_rate.loc[:day],
        )


# --- DATA FETCH (network) ---
def read_snapshot(path, download, parse):
    """Preserve the CSV payload and use the same parser on both paths."""
    from datetime import datetime, timezone
    from uuid import uuid4

    if path.is_file():
        stamp, _, payload = path.read_bytes().partition(b"\n")
        prefix = b"# fetched_at="
        if not stamp.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}.")
        fetched_at = datetime.fromisoformat(stamp[len(prefix):].decode("ascii"))
        return parse(payload), fetched_at

    payload = download()
    fetched_at = datetime.now(timezone.utc)
    table = parse(payload)
    temporary = path.with_name(f"{path.name}.{uuid4().hex}.tmp")
    try:
        header = f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii")
        temporary.write_bytes(header + payload)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return table, fetched_at


def fetch_data(symbols, start, end, fred_series):
    from hashlib import sha256

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    key = sha256("|".join(symbols).encode("ascii")).hexdigest()[:12]
    yahoo_end = end + pd.Timedelta(days=1)

    def download_prices():
        from tempfile import TemporaryDirectory

        import yfinance as yf

        with TemporaryDirectory(dir=cache) as client_cache:
            yf.set_tz_cache_location(client_cache)
            frame = yf.download(
                symbols, start=start.date().isoformat(), end=yahoo_end.date().isoformat(),
                interval="1d", group_by="ticker", multi_level_index=True, ignore_tz=True,
                auto_adjust=False, actions=True, keepna=True, repair=False,
                progress=False, threads=True, timeout=12,
            )
        # The yfinance interface returns a table. Serialize it before any transformations.
        return frame.to_csv(lineterminator="\n").encode("utf-8")

    def parse_prices(payload):
        frame = pd.read_csv(
            BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True,
        )
        for symbol in symbols:
            for field in ("Open", "Close", "Dividends"):
                if (symbol, field) not in frame or frame[symbol, field].notna().sum() == 0:
                    raise RuntimeError(f"Yahoo Finance did not return {symbol} {field}.")
        if frame.index[0] > start + pd.Timedelta(days=7):
            raise RuntimeError("Yahoo Finance data starts after the requested warm-up.")
        if frame.index[-1] < end - pd.Timedelta(days=7):
            raise RuntimeError("Yahoo Finance data ends before the requested sample end.")
        return frame

    def download_rates():
        from curl_cffi import requests

        response = requests.get(
            f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fred_series}",
            impersonate="chrome", timeout=30, allow_redirects=False,
        )
        if response.status_code != 200:
            raise RuntimeError(f"FRED CSV returned HTTP {response.status_code}.")
        return response.content

    def parse_rates(payload):
        frame = pd.read_csv(BytesIO(payload), index_col=0, parse_dates=True, na_values=".")
        if list(frame.columns) != [fred_series] or frame[fred_series].notna().sum() == 0:
            raise RuntimeError(f"FRED did not return a usable {fred_series} series.")
        return frame

    prices, prices_at = read_snapshot(
        cache / f"yahoo-{key}-{start.date()}-{end.date()}.csv",
        download_prices, parse_prices,
    )
    rates, rates_at = read_snapshot(
        cache / f"fred-{fred_series}.csv",
        download_rates, parse_rates,
    )
    return prices, rates, {"yahoo": prices_at, "fred": rates_at}
# --- END DATA FETCH ---


def prepare_market(prices, rates, symbols, benchmark, fred_lag):
    index = prices[benchmark, "Close"].dropna().index
    if not isinstance(index, pd.DatetimeIndex) or not index.is_monotonic_increasing or not index.is_unique:
        raise ValueError("Price data must have unique, increasing session dates.")
    if not isinstance(rates.index, pd.DatetimeIndex) or not rates.index.is_unique:
        raise ValueError("FRED data must have unique observation dates.")

    opens, closes, distributions = {}, {}, {}
    for symbol in symbols:
        bars = prices[symbol].reindex(index)
        required = bars[["Open", "Close"]].to_numpy(dtype=float)
        if not np.isfinite(required).all() or (required <= 0).any():
            raise ValueError(f"Missing or invalid {symbol} price on a benchmark session.")
        opens[symbol], closes[symbol] = bars["Open"], bars["Close"]
        distribution = bars["Dividends"] + bars.get("Capital Gains", 0.0)
        if not np.isfinite(distribution).all() or (distribution < 0).any():
            raise ValueError(f"Invalid {symbol} distribution.")
        distributions[symbol] = distribution

    opens, closes, distributions = map(pd.DataFrame, (opens, closes, distributions))
    # Yahoo Open, Close and cash actions are already on the split-adjusted share basis.
    total_return = (closes + distributions) / closes.shift()
    total_return.iloc[0] = 1.0
    total_return = total_return.cumprod()

    discount = rates.loc[:index[-1]].iloc[:, 0].dropna().sort_index() / 100.0
    delay = pd.offsets.CustomBusinessDay(n=fred_lag, calendar=USFederalHolidayCalendar())
    available_on = discount.index.map(lambda date: date + delay)
    if not (available_on > discount.index).all():
        raise ValueError("Invalid FRED release-lag alignment.")
    bill_price = 1.0 - discount.to_numpy() * 91.0 / 360.0
    if not np.isfinite(bill_price).all() or (bill_price <= 0).any():
        raise ValueError("Invalid discount-basis bill yield.")
    bill_log_rate = pd.Series(-np.log(bill_price) / 91.0, index=available_on)
    bill_log_rate = bill_log_rate.groupby(level=0).last().reindex(index, method="ffill")
    if bill_log_rate.isna().any():
        raise ValueError("FRED history is missing before the first market session.")
    return Market(opens, closes, distributions, total_return, bill_log_rate)


def mean_cvar_weights(gains, continuation, model):
    """Minimize negative mean plus empirical CVaR of loss over a simplex."""
    n_scenarios, n_assets = gains.shape
    objective = np.r_[
        -gains.mean(axis=0),
        model.risk_aversion,
        np.full(n_scenarios, model.risk_aversion / ((1 - model.confidence) * n_scenarios)),
    ]
    # G = gains @ w + continuation. Enforce u >= -G - threshold in every scenario.
    constraints = hstack(
        (csc_matrix(-gains), csc_matrix(-np.ones((n_scenarios, 1))), -eye(n_scenarios)),
        format="csc",
    )
    result = linprog(
        objective, A_ub=constraints, b_ub=continuation,
        A_eq=np.r_[np.ones(n_assets), np.zeros(n_scenarios + 1)][None, :], b_eq=[1.0],
        bounds=[(0.0, 1.0)] * n_assets + [(None, None)] + [(0.0, None)] * n_scenarios,
        method="highs", options={"time_limit": 3.0},
    )
    if not result.success:
        raise RuntimeError(f"Mean–CVaR optimization failed: {result.message}")
    weights = result.x[:n_assets]
    if np.min(weights) < -1e-8 or not np.isclose(weights.sum(), 1.0, atol=1e-8, rtol=0.0):
        raise RuntimeError("Optimizer returned weights outside the simplex.")
    weights = np.maximum(weights, 0.0)
    return weights / weights.sum()


def plan_cycle(scenarios, carry_factor, model, two_stage):
    terminal_weights = mean_cvar_weights(scenarios, np.zeros(len(scenarios)), model)
    if not two_stage:
        return terminal_weights, terminal_weights

    # The two stages have independent draws from the same joint asset distribution.
    # Fix the second-stage policy before choosing the first stage.
    future_gains = scenarios @ terminal_weights
    first_stage_gains = carry_factor * np.repeat(scenarios, len(scenarios), axis=0)
    first_weights = mean_cvar_weights(
        first_stage_gains, np.tile(future_gains, len(scenarios)), model,
    )
    return first_weights, terminal_weights


def signal_schedule(market, universe, dates, model, lag, two_stage=True):
    signal_prices = market.total_return.loc[:dates[-1], universe]
    prices = signal_prices.to_numpy()
    sessions = signal_prices.index
    rates = market.bill_log_rate.reindex(sessions).to_numpy()
    day_counts = np.diff(sessions.to_numpy(dtype="datetime64[D]")).astype(float)
    # Use the rate known at the initial close of each accrued interval.
    bill_log_growth = np.r_[0.0, np.cumsum(rates[:-1] * day_counts)]
    evaluation_start = sessions.get_loc(dates[0])
    fills = {}
    terminal_weights = None
    for index in range(evaluation_start, len(sessions) - lag):
        if index > evaluation_start and sessions[index].month == sessions[index - 1].month:
            continue
        if terminal_weights is None:
            if index < model.lookback_sessions:
                raise ValueError("Fetch start must leave a full scenario window before the first signal.")
            ends = np.arange(
                index, index - model.lookback_sessions + model.stage_sessions - 1,
                -model.scenario_stride_sessions,
            )
            starts = ends - model.stage_sessions
            cash_return = np.expm1(bill_log_growth[ends] - bill_log_growth[starts])
            scenarios = prices[ends] / prices[starts] - 1.0 - cash_return[:, None]
            carry_factor = np.exp(rates[index] * model.stage_sessions * 365 / SESSIONS_PER_YEAR)
            weights, terminal_weights = plan_cycle(scenarios, carry_factor, model, two_stage)
        else:
            weights, terminal_weights = terminal_weights, None

        signal_day, fill_day = sessions[index], sessions[index + lag]
        if fill_day <= signal_day or fill_day in fills:
            raise RuntimeError("Invalid signal-to-fill schedule.")
        fills[fill_day] = weights
    return fills


def rebalance(open_values, cash, weights, cost_rate, slippage_rate):
    prefill_value = open_values.sum() + cash
    buy_rate = slippage_rate + cost_rate * (1.0 + slippage_rate)
    sell_rate = slippage_rate + cost_rate * (1.0 - slippage_rate)

    def fill_at(target_value):
        new_values = weights * target_value
        changes = new_values - open_values
        purchased = np.maximum(changes, 0.0).sum()
        sold = np.maximum(-changes, 0.0).sum()
        new_cash = cash + sold * (1.0 - sell_rate) - purchased * (1.0 + buy_rate)
        return new_values, changes, new_cash

    # Use the feasible side of the root so even rounding cannot create negative cash.
    lower, upper = 0.0, prefill_value
    for _ in range(48):
        midpoint = (lower + upper) / 2
        if fill_at(midpoint)[2] >= 0:
            lower = midpoint
        else:
            upper = midpoint
    new_values, changes, new_cash = fill_at(lower)
    if new_cash < 0.0 or new_cash > 1e-10 * prefill_value:
        raise RuntimeError("Open-based rebalance failed cash conservation.")
    turnover = np.abs(changes).sum() / prefill_value
    trades = int(np.count_nonzero(np.abs(changes) > 1e-10 * prefill_value))
    return new_values, new_cash, turnover, trades


def simulate(market, symbols, dates, fills, execution, excess_reference):
    closes = market.closes[symbols]
    opens = market.opens[symbols].loc[dates]
    previous_closes = closes.shift().loc[dates]
    overnight = (opens / previous_closes).to_numpy()
    intraday = (closes.loc[dates] / opens).to_numpy()
    distribution_yield = (market.distributions.loc[dates, symbols] / previous_closes).to_numpy()
    if not np.isfinite(overnight).all() or not np.isfinite(intraday).all():
        raise ValueError("Simulation requires a preceding close and a complete price panel.")
    cash, previous_value = 1.0, 1.0
    payment_delay = pd.Timedelta(days=execution.distribution_cash_delay_days)
    pending_distributions = deque()
    positions = np.zeros(len(symbols))
    daily_results = []
    for index, day in enumerate(dates):
        while pending_distributions and pending_distributions[0][0] <= day:
            cash += pending_distributions.popleft()[1]
        # Ex-date entitlement depends on positions carried from the previous close.
        entitlement = float(positions @ distribution_yield[index])
        positions *= overnight[index]
        turnover, trades = 0.0, 0
        if day in fills:
            positions, cash, turnover, trades = rebalance(
                positions, cash, fills[day], execution.cost_bps / 10_000,
                execution.slippage_bps / 10_000,
            )
        positions *= intraday[index]
        if entitlement > 0.0:
            pending_distributions.append((day + payment_delay, entitlement))
        value = positions.sum() + cash + sum(amount for _, amount in pending_distributions)
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    results = pd.DataFrame(daily_results, index=dates, columns=["returns", "turnover", "n_trades"])
    bill_etf = market.total_return[excess_reference].pct_change().loc[dates]
    results["excess"] = results["returns"] - bill_etf
    return results


def metrics(results):
    if len(results) < 2:
        raise ValueError("Each evaluation period needs at least two sessions.")
    raw = results["returns"].to_numpy()
    excess = results["excess"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + raw)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = raw.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    years = len(raw) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1.0),
        "ann_vol": float(annualizer * vol),
        "sharpe": float(annualizer * raw.mean() / vol) if vol > 0.0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0.0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(results["turnover"].sum() / years),
        "n_trades": int(results["n_trades"].sum()),
    }


def split_metrics(results, is_end):
    return {
        "is": metrics(results.loc[:is_end]),
        "oos": metrics(results.loc[results.index > is_end]),
        "full": metrics(results),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark, excess_reference = config["benchmark"], config["excess_reference"]
    symbols = sorted({*universe, benchmark, excess_reference})
    start, is_end, end, fetch_start = [
        pd.Timestamp(config["dates"][key]) for key in ("start", "is_end", "end", "fetch_start")
    ]
    model, execution = Model(**config["model"]), Execution(**config["execution"])
    robustness = config["robustness"]
    if not fetch_start < start < is_end < end or len(universe) != len(set(universe)):
        raise ValueError("Invalid date ordering or duplicate universe ticker.")
    if config["fred_series"] != "DTB3" or any(not symbol.isascii() or not symbol.isalnum() for symbol in symbols):
        raise ValueError("This model requires DTB3 and US ETF ticker symbols.")
    if not model.lookback_sessions > model.stage_sessions > 0 or model.scenario_stride_sessions < 1:
        raise ValueError("Invalid scenario window or stride.")
    if not 0 < model.confidence < 1 or model.risk_aversion <= 0:
        raise ValueError("Invalid CVaR parameters.")
    if min(execution.signal_lag_sessions, execution.distribution_cash_delay_days) < 1 or (
        execution.fred_lag_federal_business_days < 3
    ):
        raise ValueError("Execution and publication delays are required.")
    friction = robustness["friction_multiplier"]
    if not (
        min(execution.cost_bps, execution.slippage_bps) >= 0
        and friction > 1
        and friction * (execution.cost_bps + execution.slippage_bps) < 10_000
    ):
        raise ValueError("Invalid transaction frictions.")

    prices, rates, fetched_at = fetch_data(symbols, fetch_start, end, config["fred_series"])
    market = prepare_market(prices, rates, symbols, benchmark, execution.fred_lag_federal_business_days)
    dates = market.closes.loc[start:end].index
    is_dates = dates[dates <= is_end]
    is_market = market.through(is_end)
    if min(len(is_dates), len(dates) - len(is_dates)) < 2:
        raise ValueError("The data must cover both configured evaluation periods.")

    print(f"DATA_FETCHED_AT: {max(fetched_at.values()).isoformat()}")
    for source, timestamp in fetched_at.items():
        print(f"DATA_SOURCE_FETCHED_AT {source}: {timestamp.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; total-return signals from ex-date distributions")

    lag = execution.signal_lag_sessions
    trial_count = 0
    print("ROBUSTNESS (IS ONLY):")
    for risk in robustness["risk_aversion"]:
        variant = replace(model, risk_aversion=risk)
        fills = signal_schedule(is_market, universe, is_dates, variant, lag)
        results = simulate(is_market, universe, is_dates, fills, execution, excess_reference)
        trial_count += 1
        print(f"  risk_aversion={risk}: {json.dumps(metrics(results), allow_nan=False)}")

    fills = signal_schedule(is_market, universe, is_dates, model, lag, two_stage=False)
    results = simulate(is_market, universe, is_dates, fills, execution, excess_reference)
    trial_count += 1
    print(f"  single_stage: {json.dumps(metrics(results), allow_nan=False)}")

    is_fills = signal_schedule(is_market, universe, is_dates, model, lag)
    stressed = replace(execution, cost_bps=execution.cost_bps * friction,
                       slippage_bps=execution.slippage_bps * friction)
    results = simulate(is_market, universe, is_dates, is_fills, stressed, excess_reference)
    trial_count += 1
    print(f"  cost_and_slippage_x{friction}: {json.dumps(metrics(results), allow_nan=False)}")

    fills = signal_schedule(market, universe, dates, model, lag)
    full_prefix = {day: weights for day, weights in fills.items() if day <= is_end}
    if full_prefix.keys() != is_fills.keys() or any(
        not np.allclose(weights, is_fills[day], atol=1e-10, rtol=0.0)
        for day, weights in full_prefix.items()
    ):
        raise RuntimeError("The default IS schedule changed when OOS dates were appended.")
    if not fills:
        raise RuntimeError("No fills were planned within the test range.")
    results = simulate(market, universe, dates, fills, execution, excess_reference)
    trial_count += 1
    strategy_metrics = split_metrics(results, is_end)
    if strategy_metrics["is"]["n_trades"] == 0 or strategy_metrics["oos"]["n_trades"] == 0:
        raise RuntimeError("The official run needs executed trades in both periods.")

    passive_fills = dict.fromkeys(fills, np.ones(1))
    passive_results = simulate(market, [benchmark], dates, passive_fills, execution, excess_reference)
    benchmark_metrics = split_metrics(passive_results, is_end)
    for period in ("is", "oos", "full"):
        print(f"STRATEGY_{period.upper()}: {json.dumps(strategy_metrics[period], allow_nan=False)}")
        print(f"BENCHMARK_{benchmark}_{period.upper()}: "
              f"{json.dumps(benchmark_metrics[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("LOOKAHEAD_CHECK: lagged opening-price sizing; delayed DTB3 and prior-close accrual; "
          "split-adjusted bars and ex-date distributions; identical IS schedule with and without OOS dates")
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[0].date().isoformat(), "end": dates[-1].date().isoformat()},
        **strategy_metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

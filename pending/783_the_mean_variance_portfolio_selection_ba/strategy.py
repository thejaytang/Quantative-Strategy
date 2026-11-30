"""C319 paper: https://arxiv.org/abs/2408.07969

Related open-source research, consulted for design ideas:
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py (GPL-3.0-or-later)
https://pypi.org/project/cvxportfolio/ (GPL-3.0)
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.cs (Apache-2.0)
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close", "Distribution", "Stock Splits"]
# The first development attempt used a 45-day cash lag and stopped at its audit.
INCOMPLETE_DEVELOPMENT_COMBOS = 1


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    dividend_cash_lag_days: int


@dataclass(frozen=True)
class Model:
    mle_window: int
    horizon_sessions: int
    risk_aversion: float
    volatility_floor: float
    buy_and_hold_above_volatility: float | None
    cost_bps: float
    slippage_bps: float


def history(ticker, start, end):
    if not re.fullmatch(r"[A-Z][A-Z0-9.]{0,9}", ticker):
        raise ValueError(f"Expected a US ETF ticker, got {ticker!r}")
    path = CACHE / f"{ticker}_{start.date()}_{end.date()}_actions_v1.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
        return check_history(bars, ticker, start, end), fetched_at

    bars = yf.Ticker(ticker).history(
        start=str(start.date()),
        end=str((end + pd.Timedelta(days=1)).date()),
        interval="1d",
        auto_adjust=False,
        actions=True,
        repair=False,
        timeout=15,
    )
    if bars.empty:
        raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}")
    bars = bars.copy()
    bars.index = bars.index.tz_localize(None).rename("Date")
    bars["Distribution"] = bars["Dividends"] + bars.get("Capital Gains", 0.0)
    bars = check_history(bars[PRICE_FIELDS], ticker, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False, encoding="utf-8") as target:
        temporary = Path(target.name)
        try:
            target.write(fetched_at + "\n")
            bars.to_csv(target)
            target.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return bars, fetched_at


def check_history(bars, ticker, start, end):
    if not isinstance(bars.index, pd.DatetimeIndex) or not bars.index.is_unique:
        raise ValueError(f"{ticker} has invalid session dates")
    if not bars.index.is_monotonic_increasing or bars.empty:
        raise ValueError(f"{ticker} needs a nonempty, increasing session index")
    if (
        not start <= bars.index[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= bars.index[-1] <= end
    ):
        raise ValueError(f"{ticker} history does not span the requested dates")
    bars = bars[PRICE_FIELDS].astype(float)
    if (
        not np.isfinite(bars.to_numpy()).all()
        or (bars[["Open", "Close"]] <= 0.0).any().any()
        or (bars[["Distribution", "Stock Splits"]] < 0.0).any().any()
    ):
        raise ValueError(f"{ticker} has invalid prices or corporate actions")
    split_days = bars["Stock Splits"].ne(0)
    gross = (bars["Close"] + bars["Distribution"]) / bars["Close"].shift(1)
    if np.log(gross.loc[split_days]).abs().gt(math.log(1.25)).any():
        raise ValueError(f"{ticker} shows a discontinuity in split-restated prices")
    return bars


def load_market(tickers, start, end):
    if len(set(tickers)) != 3:
        raise ValueError("The two strategy assets and the risk-free reference must be distinct")
    CACHE.mkdir(exist_ok=True)
    yf.set_tz_cache_location(str(CACHE / "yf_meta"))
    histories = {}
    fetched_at = {}
    for ticker in tickers:
        histories[ticker], fetched_at[ticker] = history(ticker, start, end)
        if not histories[ticker].index.equals(histories[tickers[0]].index):
            raise ValueError(f"{ticker} has a different session calendar")
    return pd.concat(histories, axis=1).swaplevel(0, 1, axis=1), fetched_at


def gross_close_returns(market):
    return (market["Close"] + market["Distribution"]) / market["Close"].shift(1)


def auxiliary_variation(gross, model):
    discounted_gross = gross.iloc[:, 0] / gross.iloc[:, 1]
    log_window = np.log(discounted_gross).rolling(model.mle_window)
    variance = (log_window.var(ddof=0) * SESSIONS_PER_YEAR).clip(
        lower=model.volatility_floor**2
    )
    drift = log_window.mean() * SESSIONS_PER_YEAR + variance / 2.0
    auxiliary_exposure = drift / variance
    increments = auxiliary_exposure.shift(1) * (discounted_gross - 1.0)
    return increments.pow(2).to_numpy(), np.sqrt(variance).to_numpy()


def signal(squared, volatility, row, completed, discounted_value, model):
    remaining = model.horizon_sessions - completed
    observed = squared[row + 1 - completed : row + 1].sum()
    analogue = squared[row + 1 - remaining : row + 1].sum()
    # Equation 14, with one session equal to 1/252 years.
    ap = (observed + analogue) * SESSIONS_PER_YEAR / model.horizon_sessions
    sigma = volatility[row]
    if not math.isfinite(ap) or not math.isfinite(sigma):
        raise ValueError("Insufficient valid observations for the AP/CP signal")
    threshold = model.buy_and_hold_above_volatility
    if threshold is not None and sigma >= threshold:
        return 1.0
    cp = ap
    exponent = min(ap * model.horizon_sessions / SESSIONS_PER_YEAR, 50.0)
    # Equation 9 gives a discounted amount relative to start-of-cycle value.
    cushion = 1.0 - discounted_value + math.exp(exponent) / (2.0 * model.risk_aversion)
    raw_weight = cushion * math.sqrt(cp) / (sigma * discounted_value)
    return min(1.0, max(0.0, raw_weight))


def fill_at_open(positions, cash, prices, risky_weight, friction):
    market_values = positions * prices
    investable = float(market_values.sum()) + cash
    targets = investable * np.array([risky_weight, 1.0 - risky_weight])
    delta = targets - market_values
    tolerance = 1e-12 * investable
    delta[np.abs(delta) <= tolerance] = 0.0
    sales = np.minimum(np.maximum(-delta, 0.0), market_values)
    buys = np.maximum(delta, 0.0)
    available = cash + float(sales.sum()) * (1.0 - friction)
    required = float(buys.sum()) * (1.0 + friction)
    if required > available:
        buys *= available / required
    cash_after = available - float(buys.sum()) * (1.0 + friction)
    if cash_after < -tolerance:
        raise ArithmeticError("Opening fills exceeded spendable cash")
    positions = (market_values - sales + buys) / prices
    gross_trades = sales + buys
    return positions, max(0.0, cash_after), float(gross_trades.sum()), int(
        np.count_nonzero(gross_trades)
    )


def simulate(market, start, execution, model, *, benchmark=False):
    gross = gross_close_returns(market)
    sessions = market.index
    first = sessions.searchsorted(start)
    lag = execution.signal_lag_sessions
    if first >= len(sessions) - 1 or first < model.mle_window + model.horizon_sessions + lag:
        raise ValueError("The evaluation period requires more sessions or warm-up data")

    opens = market["Open"].iloc[:, :2].to_numpy()
    closes = market["Close"].iloc[:, :2].to_numpy()
    distributions = market["Distribution"].iloc[:, :2].to_numpy()
    defensive_gross = gross.iloc[:, 1].to_numpy()
    weeks = (sessions - pd.to_timedelta(sessions.day_of_week, unit="days")).to_numpy()
    cash_delay = pd.Timedelta(days=execution.dividend_cash_lag_days)
    friction = (model.cost_bps + model.slippage_bps) / 10_000.0

    targets = np.full(len(sessions), np.nan)
    if not benchmark:
        squared, volatility = auxiliary_variation(gross, model)
        for row in range(first - lag, first):
            targets[row] = signal(squared, volatility, row, 0, 1.0, model)

    positions = np.zeros(2)
    cash = cycle_start_value = defensive_growth = 1.0
    distributions_due = deque()
    pending_cash = 0.0
    daily_results = []
    for row in range(first, len(sessions)):
        session = sessions[row]
        due = float(positions @ distributions[row])
        if due:
            distributions_due.append((session + cash_delay, due))
            pending_cash += due
        while distributions_due and distributions_due[0][0] <= session:
            _, amount = distributions_due.popleft()
            pending_cash -= amount
            cash += amount
        if not distributions_due:
            pending_cash = 0.0

        turnover = 0.0
        trade_count = 0
        source_row = -1
        if benchmark or row == first or weeks[row] != weeks[row - 1]:
            source_row = row - lag if not benchmark else -1
            target = 1.0 if benchmark else targets[source_row]
            if not math.isfinite(target):
                raise ArithmeticError("Missing target for scheduled opening fill")
            open_value = cash + pending_cash + float(positions @ opens[row])
            positions, cash, traded, trade_count = fill_at_open(
                positions, cash, opens[row], target, friction
            )
            turnover = traded / open_value

        value = cash + pending_cash + float(positions @ closes[row])
        if not benchmark:
            completed = (row - first + 1) % model.horizon_sessions
            defensive_growth *= defensive_gross[row]
            if completed == 0:
                cycle_start_value = value
                defensive_growth = 1.0
            discounted_value = value / (cycle_start_value * defensive_growth)
            targets[row] = signal(squared, volatility, row, completed, discounted_value, model)
        daily_results.append(
            (value, turnover, trade_count, cash, source_row, targets[row], *positions)
        )

    return pd.DataFrame(
        daily_results,
        index=sessions[first:],
        columns=[
            "value", "turnover", "n_trades", "cash", "source_row", "target",
            "risky_units", "defensive_units",
        ],
    )


def daily_returns(daily_results):
    values = daily_results["value"]
    return values / values.shift(1, fill_value=1.0) - 1.0


def metrics(daily_results, returns, risk_free):
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualization = math.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() / volatility * annualization) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * annualization)
            if excess_volatility > 0 else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def periods(daily_results, risk_free, is_end):
    returns = daily_returns(daily_results)
    dates = returns.index
    selections = {"is": dates <= is_end, "oos": dates > is_end, "full": slice(None)}
    return {
        period: metrics(daily_results.loc[selection], returns.loc[selection], risk_free)
        for period, selection in selections.items()
    }


def robustness_models(model, config):
    for window in config["mle_windows"]:
        yield f"mle_window={window}", replace(model, mle_window=window)
    for coefficient in config["risk_aversions"]:
        yield f"risk_aversion={coefficient}", replace(model, risk_aversion=coefficient)
    multiplier = config["friction_multiplier"]
    yield f"friction_x{multiplier:g}", replace(
        model, cost_bps=model.cost_bps * multiplier, slippage_bps=model.slippage_bps * multiplier
    )
    threshold = config["hybrid_volatility_threshold"]
    yield f"paper_A_plus_N_volatility={threshold:g}", replace(
        model, buy_and_hold_above_volatility=threshold
    )


def check_model(model):
    if (
        model.mle_window < 2
        or model.horizon_sessions < 2
        or model.risk_aversion <= 0
        or model.volatility_floor <= 0
        or min(model.cost_bps, model.slippage_bps) < 0
        or model.cost_bps + model.slippage_bps >= 10_000
    ):
        raise ValueError(f"Invalid model or friction parameters: {model}")


def audit_simulation(market, official, is_only, start, is_end, execution, model):
    # The very same parameter set is run on the IS prefix for a causality check.
    prefix = simulate(is_only, start, execution, model)
    pd.testing.assert_frame_equal(prefix, official.loc[:is_end], check_freq=False)
    executions = official[official["source_row"] >= 0]
    rows = market.index.get_indexer(executions.index)
    if not np.all(rows - executions["source_row"].to_numpy() == execution.signal_lag_sessions):
        raise AssertionError("Signal dates failed the session-lag check")
    if official["cash"].lt(0).any():
        raise AssertionError("Negative cash in the default run")

    # Change the most recent fill day's close, leaving its open fixed.
    day = executions.index[executions["n_trades"] > 0][-1]
    changed = market.loc[:day].copy()
    for ticker in market["Close"]:
        changed.at[day, ("Close", ticker)] *= 1.01
    replay = simulate(changed, start, execution, model)
    fill_fields = ["cash", "turnover", "n_trades", "risky_units", "defensive_units"]
    pd.testing.assert_series_equal(replay.loc[day, fill_fields], official.loc[day, fill_fields])

    # An ex-date receivable changes valuation, while opening buying power is fixed.
    for ticker in market["Close"]:
        changed.at[day, ("Distribution", ticker)] += changed.at[day, ("Open", ticker)] * 0.01
    replay = simulate(changed, start, execution, model)
    size_fields = ["cash", "n_trades", "risky_units", "defensive_units"]
    pd.testing.assert_series_equal(replay.loc[day, size_fields], official.loc[day, size_fields])

    # Share-unit restatements rescale prices and distributions by the same factor.
    restated = is_only.copy()
    for ticker, factor in zip(market["Close"], [0.5, 2.0, 4.0], strict=True):
        for field in ["Open", "Close", "Distribution"]:
            restated[(field, ticker)] *= factor
    replay = simulate(restated, start, execution, model)
    invariant = ["value", "target", "cash", "turnover", "n_trades"]
    pd.testing.assert_frame_equal(replay[invariant], prefix[invariant], check_freq=False)
    np.testing.assert_allclose(
        gross_close_returns(restated).iloc[:, 2],
        gross_close_returns(is_only).iloc[:, 2],
    )


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    data_start, start, is_end, end = (dates[k] for k in ("data_start", "start", "is_end", "end"))
    execution = Execution(**config["execution"])
    model = Model(**config["model"])
    if not data_start < start < is_end < end:
        raise ValueError("Dates must be ordered data_start < start < is_end < end")
    if execution.signal_lag_sessions < 1 or execution.dividend_cash_lag_days < 1:
        raise ValueError("Signal and distribution availability require positive lags")
    check_model(model)

    universe = config["universe"]
    tickers = [universe["risky"], universe["defensive"], universe["risk_free_reference"]]
    market, fetched_at = load_market(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {max(fetched_at.values())}", flush=True)
    print("DATA_FETCHED_AT_BY_TICKER:", json.dumps(fetched_at), flush=True)
    print(
        "PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-restated Open/Close; "
        "ex-date cash distributions incorporated explicitly",
        flush=True,
    )
    is_only = market.loc[:is_end]
    risk_free = gross_close_returns(market).iloc[:, 2] - 1.0
    official = simulate(market, start, execution, model)
    if min((official.index <= is_end).sum(), (official.index > is_end).sum()) < 2:
        raise ValueError("Each evaluation period requires two or more sessions")
    if not official["n_trades"].any():
        raise RuntimeError("The official run requires at least one fill")
    audit_simulation(market, official, is_only, start, is_end, execution, model)
    print("LOOK_AHEAD_AUDIT: lag, opening sizes, ex-date events, split basis and IS prefix checked")
    report = periods(official, risk_free, is_end)
    baseline = simulate(market, start, execution, model, benchmark=True)
    reference = periods(baseline, risk_free, is_end)

    print("ROBUSTNESS (IS ONLY)")
    print("  default", json.dumps(report["is"], allow_nan=False))
    trials = {model}
    for label, variant in robustness_models(model, config["robustness"]):
        check_model(variant)
        if variant in trials:
            raise ValueError(f"Duplicate parameter combination: {label}")
        changed = simulate(is_only, start, execution, variant)
        summary = metrics(changed, daily_returns(changed), risk_free.loc[:is_end])
        trials.add(variant)
        print(f"  {label}", json.dumps(summary, allow_nan=False))
    print(f"PARAM_COMBOS_COMPLETED: {len(trials)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials) + INCOMPLETE_DEVELOPMENT_COMBOS}")

    for period, summary in report.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    for period, summary in reference.items():
        print(f"BENCHMARK {tickers[0]} {period.upper()}: {json.dumps(summary, allow_nan=False)}")
    dates = official.index
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": str(dates[0].date()),
            "is_end": str(dates[dates <= is_end][-1].date()),
            "oos_start": str(dates[dates > is_end][0].date()),
            "end": str(dates[-1].date()),
        },
        **report,
        "benchmark": {
            "name": f"{tickers[0]} buy and hold, with modeled cash reinvestment",
            **reference["full"],
            **reference,
        },
    }
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

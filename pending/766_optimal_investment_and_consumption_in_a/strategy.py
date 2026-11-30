"""C309 monthly finite-state CRRA allocation research.

Paper: https://arxiv.org/abs/2509.09452
Authors' numerical scheme: https://github.com/flogut/optimal-consumption
Related lagged-volatility replication: https://github.com/kkg98/volatility-managed-portfolios
Both repositories were consulted for ideas, with no source code copied.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def load_prices(symbol, start, end, columns):
    """Cache only public price/action fields, with the original fetch timestamp."""
    if not symbol or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.^" for c in symbol):
        raise ValueError(f"Unsupported Yahoo symbol: {symbol}")
    path = CACHE / f"yahoo_{symbol}_{start.date()}_{end.date()}.csv"
    if path.exists():
        with path.open() as source:
            fetched_at = datetime.fromisoformat(source.readline().strip().removeprefix("# "))
            frame = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
    else:
        frame = yf.Ticker(symbol).history(
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=False, actions=True, timeout=20,
        )
        if frame.empty:
            raise RuntimeError(f"Yahoo returned no rows for {symbol}")
        frame.index = frame.index.tz_localize(None).normalize()
        frame.index.name = "Date"
        if "Capital Gains" in columns and "Capital Gains" not in frame:
            frame["Capital Gains"] = 0.0
        frame = frame.loc[start:end, columns]
        fetched_at = datetime.now(UTC)

    frame = frame.loc[start:end, columns].astype(float)
    if (frame.empty or not frame.index.is_monotonic_increasing
            or frame.index.has_duplicates or not np.isfinite(frame.to_numpy()).all()
            or frame.index[0] > start + pd.Timedelta(days=7)
            or frame.index[-1] < end - pd.Timedelta(days=7)):
        raise ValueError(f"Invalid or incomplete Yahoo series: {symbol}")

    if not path.exists():
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as destination:
            temp_path = Path(destination.name)
            try:
                destination.write(f"# {fetched_at.isoformat()}\n")
                frame.to_csv(destination)
                destination.flush()
                temp_path.replace(path)
            finally:
                temp_path.unlink(missing_ok=True)
    return frame, fetched_at


def prepare_market(prices, yields, yield_lag):
    if not prices[["Open", "Close"]].gt(0).all().all():
        raise ValueError("SPY opens and closes must be positive")

    dates = prices.index
    yield_dates = yields.index
    cutoff = dates - pd.Timedelta(days=yield_lag)
    # Use a real quote available before today's open. Carry only past quotes.
    quote_rows = yield_dates.get_indexer(cutoff, method="pad", tolerance=pd.Timedelta(days=10))
    if (quote_rows < 0).any():
        raise ValueError("Missing or stale earlier Treasury bill yield")
    cash_quote_dates = yield_dates.take(quote_rows)
    if not (cash_quote_dates <= cutoff).all():
        raise RuntimeError("Treasury bill availability constraint failed")

    discount = yields.iloc[quote_rows]["Close"].to_numpy() / 100
    bill_price = 1 - discount * 91 / 360
    elapsed_days = dates.to_series().diff().dt.days.fillna(0)
    if (bill_price <= 0).any():
        raise ValueError("Invalid Treasury bill discount yield")

    market = prices[["Open", "Close"]].rename(columns={"Open": "open", "Close": "close"})
    market["yield_date"] = cash_quote_dates
    market["cash_gross"] = np.exp(-np.log(bill_price) * elapsed_days / 91)
    # Yahoo's unadjusted-history OHLC is on a common split-adjusted share scale.
    # Use only the opening print and distributions going ex on that session.
    distribution = prices["Dividends"] + prices["Capital Gains"]
    market["reinvest"] = 1 + distribution / market["open"]
    if not market["reinvest"].gt(0).all():
        raise ValueError("Invalid SPY distribution")
    previous_close = market["close"].shift()
    market["stock_gross"] = market["close"].div(previous_close) * market["reinvest"]
    previous_close_index = market["stock_gross"].fillna(1).cumprod().shift(fill_value=1)
    opening_ratio = market["open"].div(previous_close.fillna(market["open"].iloc[0]))
    market["stock_open_index"] = previous_close_index * opening_ratio * market["reinvest"]
    market["cash_open_index"] = market["cash_gross"].cumprod()
    return market


def monthly_events(market, lookback, signal_lag):
    vol = ((market["stock_gross"] - 1).rolling(lookback).std(ddof=1)
           * np.sqrt(SESSIONS_PER_YEAR))
    months = market.index.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    signal_rows = signal_rows[signal_rows + signal_lag < len(market)]
    events = market.iloc[signal_rows + signal_lag][["stock_open_index", "cash_open_index"]].copy()
    events["signal_date"] = market.index[signal_rows]
    events["vol"] = vol.iloc[signal_rows].to_numpy()
    return events


def calibrate(events, calibration_end, first_signal, annual_premium):
    calibration = events.loc[:calibration_end].dropna(subset=["vol"])
    if len(calibration) < 4 or calibration.index[-1] >= first_signal:
        raise ValueError("Calibration needs complete months ending before the first evaluation signal")
    cutoffs = np.quantile(calibration["vol"], [1 / 3, 2 / 3])
    states = np.searchsorted(cutoffs, calibration["vol"].to_numpy(), side="right")
    relative_index = calibration["stock_open_index"] / calibration["cash_open_index"]
    relative_returns = relative_index.pct_change().iloc[1:].to_numpy()
    monthly_premium = np.expm1(np.log1p(annual_premium) / 12)

    scenarios = []
    for state in range(len(cutoffs) + 1):
        starts_here = states[:-1] == state
        returns = relative_returns[starts_here]
        if len(returns) < 10:
            raise ValueError(f"Too few calibration returns from volatility state {state}")
        adjusted_returns = returns - returns.mean() + monthly_premium
        if (adjusted_returns <= -1).any():
            raise ValueError("Nonpositive gross return in a calibrated scenario")
        scenarios.append((adjusted_returns, states[1:][starts_here]))
    return cutoffs, scenarios, calibration.index[-1]


def solve_policy(scenarios, risk_aversion, horizon):
    """Backward CRRA recursion in cash units, with jointly sampled returns and next states."""
    continuation = np.ones(len(scenarios))
    weights = np.empty(len(scenarios))
    for _ in range(horizon):
        updated = np.empty_like(continuation)
        for state, (excess, next_state) in enumerate(scenarios):
            values = continuation[next_state]

            def derivative(weight):
                return np.mean(values * excess * (1 + weight * excess) ** -risk_aversion)

            if derivative(0.0) <= 0:
                weight = 0.0
            elif derivative(1.0) >= 0:
                weight = 1.0
            else:
                weight = brentq(derivative, 0.0, 1.0)
            weights[state] = weight
            updated[state] = np.mean(values * (1 + weight * excess) ** (1 - risk_aversion))
        continuation = updated
    return weights


def run_simulation(market, targets, friction):
    """Size at the opening print and value the resulting position at the close."""
    daily_results = []
    cash = 1.0
    shares = 0.0
    previous_value = 1.0
    inputs = market.join(targets.rename("target"))
    for day, row in enumerate(inputs.itertuples()):
        cash_gross = row.cash_gross if day else 1.0
        cash *= cash_gross
        shares *= row.reinvest
        stock_at_open = shares * row.open
        opening_value = cash + stock_at_open
        turnover = 0.0
        if pd.notna(row.target):
            gap = row.target * opening_value - stock_at_open
            if abs(gap) > 1e-12 * opening_value:
                # Solve S + trade = target * (opening value - friction * abs(trade)).
                notional = gap / (1 + np.sign(gap) * row.target * friction)
                notional = float(np.clip(notional, -stock_at_open, cash / (1 + friction)))
                cash -= notional + friction * abs(notional)
                shares += notional / row.open
                if min(cash, shares * row.open) < -1e-12 * opening_value:
                    raise RuntimeError(f"Negative cash or shares at {row.Index.date()}")
                cash, shares = max(cash, 0.0), max(shares, 0.0)
                turnover = abs(notional) / opening_value

        closing_value = cash + shares * row.close
        daily_results.append((closing_value / previous_value - 1, cash_gross - 1,
                              turnover, int(turnover > 0)))
        previous_value = closing_value

    return pd.DataFrame(daily_results, index=market.index,
                        columns=["return", "cash_return", "turnover", "trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all() or (returns <= -1).any():
        raise ValueError("Metrics need at least two usable session returns")
    excess = returns - daily_results["cash_return"].to_numpy()
    root_year = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    total_log_return = np.log1p(returns).sum()
    value = np.r_[1.0, np.cumprod(1 + returns)]
    return {
        "cagr": float(np.expm1(total_log_return * SESSIONS_PER_YEAR / len(returns))),
        "ann_vol": float(vol * root_year),
        "sharpe": float(returns.mean() * root_year / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * root_year / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(np.expm1(total_log_return)),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    sample, model, execution = (config[name] for name in ("sample", "model", "execution"))
    start, fit_end, is_start, is_end, end = map(pd.Timestamp, (
        sample["data_start"], sample["calibration_end"], sample["is_start"],
        sample["is_end"], sample["end"],
    ))
    if not start < fit_end < is_start < is_end < end:
        raise ValueError("Expected ordered calibration, IS and OOS dates")
    lookback = model["volatility_lookback_sessions"]
    horizon = model["horizon_months"]
    gamma = model["risk_aversion"]
    premium = model["annual_excess_premium"]
    lag = execution["signal_lag_sessions"]
    yield_lag = execution["yield_lag_calendar_days"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost + slippage) / 10_000
    if (lookback < 2 or horizon < 1 or not gamma > 1 or not premium > 0
            or lag < 1 or yield_lag < 1 or min(cost, slippage) < 0 or not friction < 1):
        raise ValueError("Invalid model or execution parameters")
    ticker, rate_ticker = config["universe"]["risky"], config["universe"]["cash_yield"]
    if ticker != "SPY" or rate_ticker != "^IRX":
        raise ValueError("This specification requires SPY and the ^IRX Treasury bill yield")

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE) as download_cache:
        yf.set_tz_cache_location(download_cache)
        prices, stock_time = load_prices(ticker, start, end,
                                         ["Open", "Close", "Dividends", "Stock Splits", "Capital Gains"])
        yield_start = start - pd.Timedelta(days=10 + yield_lag)
        yields, yield_time = load_prices(rate_ticker, yield_start, end, ["Close"])
    market = prepare_market(prices, yields, yield_lag)

    # Fit using complete pre-IS returns only. The volatility feature is trailing.
    fit_market = market.loc[:is_end]
    is_events = monthly_events(fit_market, lookback, lag)
    first_signal = is_events.loc[is_start:, "signal_date"].iloc[0]
    cutoffs, scenarios, last_calibration_open = calibrate(is_events, fit_end, first_signal, premium)
    is_market = fit_market.loc[is_start:]
    is_events = is_events.loc[is_start:]

    def targets(events, weights):
        if events.empty or events["vol"].isna().any() or not (events["signal_date"] < events.index).all():
            raise RuntimeError("Rebalance requires a valid, strictly earlier close signal")
        states = np.searchsorted(cutoffs, events["vol"].to_numpy(), side="right")
        return pd.Series(weights[states], index=events.index)

    robust = config["robustness"]
    myopic = robust["myopic_horizon_months"]
    cost_multiplier = robust["cost_multiplier"]
    variants = [(f"risk_aversion={value:g}", value, horizon, friction)
                for value in robust["risk_aversions"]]
    variants.extend([("myopic", gamma, myopic, friction),
                     (f"cost_and_slippage_x{cost_multiplier:g}", gamma, horizon, friction * cost_multiplier)])
    combinations = {(g, h, f) for _, g, h, f in variants}
    combinations.add((gamma, horizon, friction))
    if (len(combinations) != len(variants) + 1 or myopic != 1 or cost_multiplier <= 1
            or any(not g > 1 or not 0 <= f < 1 for _, g, _, f in variants)):
        raise ValueError("Invalid or duplicate sensitivity specification")

    print(f"DATA_FETCHED_AT: {max(stock_time, yield_time).isoformat()}")
    print(f"DATA_SOURCES: {ticker}={stock_time.isoformat()} {rate_ticker}={yield_time.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at the open")
    print(f"CALIBRATION_LAST_OPEN: {last_calibration_open.date()}")
    default_weights = solve_policy(scenarios, gamma, horizon)
    params_tried = 1
    print(f"MODEL_ANNUAL_VOL_CUTOFFS: {cutoffs.tolist()}")
    print(f"MODEL_STATES_OBSERVATIONS: {[len(returns) for returns, _ in scenarios]}")
    print(f"MODEL_SPY_WEIGHTS: {default_weights.tolist()}")

    print("ROBUSTNESS: IS only, official specification fixed in config.yaml")
    baseline_is = run_simulation(is_market, targets(is_events, default_weights), friction)
    print(f"  default {json.dumps(metrics(baseline_is), allow_nan=False)}")
    for name, trial_gamma, trial_horizon, trial_friction in variants:
        weights = solve_policy(scenarios, trial_gamma, trial_horizon)
        trial = run_simulation(is_market, targets(is_events, weights), trial_friction)
        params_tried += 1
        print(f"  {name} {json.dumps(metrics(trial), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {params_tried}")

    events = monthly_events(market, lookback, lag).loc[is_start:]
    eval_market = market.loc[is_start:]
    official = run_simulation(eval_market, targets(events, default_weights), friction)
    if not official.loc[:is_end].equals(baseline_is):
        raise RuntimeError("Official IS simulation differs from its run without holdout data")
    benchmark = run_simulation(eval_market, pd.Series(1.0, index=eval_market.index[:1]), friction)
    periods = {"is": official.loc[:is_end], "oos": official.loc[official.index > is_end], "full": official}
    result = {"strategy": config["strategy"],
              "data_range": f"{official.index[0].date()}..{official.index[-1].date()}"}
    for key, period in periods.items():
        result[key] = metrics(period)
        print(f"{key.upper()}: {json.dumps(result[key], allow_nan=False)}")
    if not result["is"]["n_trades"] or not result["oos"]["n_trades"]:
        raise RuntimeError("Official strategy must generate trades in both evaluation periods")
    result["benchmark"] = metrics(benchmark)
    print(f"BENCHMARK ({ticker} buy and hold, full): {json.dumps(result['benchmark'], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""Research backtest of a Treasury-curve feedback allocation.

Paper: Hiroki Yamamichi (2025), https://arxiv.org/abs/2512.00346
Related implementations reviewed for ideas, with independent code here:
Moehle's Merton notebook (no explicit code license shown):
https://stanford.edu/~boyd/papers/ce_merton.html
https://gist.github.com/moehle/562ce94ebef52f70bacee093ef7b5cba
PyPortfolioOpt quadratic utility (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    hedge_horizon_sessions: int
    risk_aversion: float
    return_ridge: float
    covariance_shrinkage: float
    max_var_radius: float
    max_risky_weight: float


@dataclass(frozen=True)
class Execution:
    signal_to_fill_sessions: int
    yield_availability_lag_sessions: int
    max_yield_staleness_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def trading_drag(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    payouts: pd.DataFrame
    curve: pd.DataFrame
    fetched_at: str

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end],
                      self.payouts.loc[:end], self.curve.loc[:end], self.fetched_at)

    def total_returns(self):
        return (self.closes + self.payouts).div(self.closes.shift(1)) - 1


class Rebalance(NamedTuple):
    cutoff: pd.Timestamp
    signal: pd.Timestamp
    fill: pd.Timestamp


def load_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    if not dates["history_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Require ordered history, start, IS end and final end dates")
    if not (execution.signal_to_fill_sessions >= 1 and
            execution.yield_availability_lag_sessions >= 1 and
            execution.max_yield_staleness_sessions >= 0 and execution.cost_bps >= 0 and
            execution.slippage_bps >= 0 and execution.trading_drag < 1):
        raise ValueError("Invalid trading or data lag, cost, or slippage")
    if not (model.lookback_sessions >= 30 and model.hedge_horizon_sessions >= 1 and
            model.risk_aversion > 1 and model.return_ridge > 0 and
            0 < model.covariance_shrinkage <= 1 and 0 < model.max_var_radius < 1 and
            0 < model.max_risky_weight <= 1):
        raise ValueError("Invalid model settings")
    return config, dates, model, execution


def price_history(ticker, start, end):
    if re.fullmatch(r"\^?[A-Z][A-Z0-9.]*", ticker) is None:
        raise ValueError(f"Unexpected Yahoo symbol: {ticker}")
    cache_symbol = ticker.replace("^", "index-")
    path = CACHE / f"{cache_symbol}_{start:%Y%m%d}_{end:%Y%m%d}_split.csv.gz"
    fields = ["Open", "Close", "Payout", "Stock Splits"]
    if path.exists():
        cached = pd.read_csv(path, index_col="Date", parse_dates=["Date"])
        return cached[fields], cached["FetchedAt"].iat[0]

    history = yf.Ticker(ticker).history(
        start=start.strftime("%Y-%m-%d"), end=(end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
        interval="1d", auto_adjust=False, actions=True, repair=False, timeout=15,
    )
    if history.empty:
        raise RuntimeError(f"Yahoo Finance returned no history for {ticker}")
    payouts = history["Dividends"] + history.get("Capital Gains", 0.0)
    frame = history.assign(Payout=payouts)[fields].copy()
    frame.index = frame.index.tz_localize(None).normalize().rename("Date")
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
        raise RuntimeError(f"Unexpected date order in {ticker} history")
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, prefix="download-", suffix=".csv.gz", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        frame.assign(FetchedAt=fetched_at).to_csv(temp_path, compression="gzip")
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return frame, fetched_at


def load_market(config, dates):
    tickers = [*config["universe"], config["reserve_etf"]]
    yield_tickers = [config["yield_quotes"][tenor] for tenor in ("short", "intermediate", "long")]
    all_tickers = tickers + yield_tickers
    if len(set(all_tickers)) != len(all_tickers):
        raise ValueError("ETF and yield symbols must be distinct")
    CACHE.mkdir(exist_ok=True)
    histories, fetch_times = {}, []
    with TemporaryDirectory(dir=CACHE, prefix="yahoo-") as request_cache:
        yf.set_tz_cache_location(request_cache)
        for ticker in all_tickers:
            histories[ticker], stamp = price_history(ticker, dates["history_start"], dates["end"])
            fetch_times.append(stamp)

    def field(column, symbols):
        return pd.DataFrame({symbol: histories[symbol][column] for symbol in symbols})

    calendar = histories[tickers[0]].index
    if calendar[0] >= dates["start"] or (dates["end"] - calendar[-1]).days > 4:
        raise RuntimeError("Insufficient calendar coverage")
    opens = field("Open", tickers).reindex(calendar)
    closes = field("Close", tickers).reindex(calendar)
    payouts = field("Payout", tickers).reindex(calendar)
    if not all(np.isfinite(frame.to_numpy()).all() for frame in (opens, closes, payouts)):
        raise RuntimeError("ETF history has missing or non-finite values on the trading calendar")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (payouts < 0).any().any():
        raise RuntimeError("ETF prices or distributions failed their sign checks")

    quotes = field("Close", yield_tickers).reindex(calendar) / 100
    short, intermediate, long = (quotes[symbol] for symbol in yield_tickers)
    curve = pd.DataFrame({"level": short, "slope": long - short,
                          "curvature": 2 * intermediate - short - long})
    return Market(opens, closes, payouts, curve, max(fetch_times))


def monthly_schedule(calendar, start, execution):
    active_dates = calendar[calendar >= start]
    month_opens = active_dates[~active_dates.to_period("M").duplicated()]
    schedule = []
    for fill in month_opens:
        signal_row = calendar.get_loc(fill) - execution.signal_to_fill_sessions
        cutoff_row = signal_row - execution.yield_availability_lag_sessions
        if cutoff_row < 0:
            raise ValueError("Insufficient history for the requested lags")
        schedule.append(Rebalance(calendar[cutoff_row], calendar[signal_row], fill))
    return schedule


def continuation_gradient(transition, drift, forecast, short_sensitivity, intercept, slopes,
                          covariance, risk_aversion, horizon):
    """Gradient with respect to the first state in the continuation period."""
    # Expected quadratic CE has a state-independent variance term under this VAR.
    scaled_slopes = np.linalg.solve(covariance, slopes).T / risk_aversion
    state_sensitivity = np.eye(len(forecast))
    gradient = np.zeros(len(forecast))
    for _ in range(horizon):
        premium = intercept + slopes @ forecast
        reward_gradient = short_sensitivity + scaled_slopes @ premium
        gradient += state_sensitivity.T @ reward_gradient
        forecast = drift + transition @ forecast
        state_sensitivity = transition @ state_sensitivity
    return gradient


def target_weights(curve, excess_returns, cutoff, model, execution):
    factor_slice = curve.loc[:cutoff].tail(model.lookback_sessions + 1)
    if len(factor_slice) < model.lookback_sessions + 1:
        raise RuntimeError(f"Insufficient model history as of {cutoff:%Y-%m-%d}")
    states = factor_slice.to_numpy()
    responses = excess_returns.reindex(factor_slice.index).to_numpy()[1:]
    complete_state = np.isfinite(states).all(axis=1)
    latest = np.flatnonzero(complete_state)
    if not latest.size or len(states) - 1 - latest[-1] > execution.max_yield_staleness_sessions:
        raise RuntimeError(f"Missing recent yield observations as of {cutoff:%Y-%m-%d}")
    pairs = complete_state[:-1] & complete_state[1:] & np.isfinite(responses).all(axis=1)
    n = int(pairs.sum())
    if n < 0.9 * model.lookback_sessions:
        raise RuntimeError(f"Incomplete rolling estimation window as of {cutoff:%Y-%m-%d}")
    scale = states[complete_state].std(axis=0, ddof=1)
    center = states[complete_state].mean(axis=0)
    if (scale <= 0).any():
        raise RuntimeError(f"Yield factor variance is zero as of {cutoff:%Y-%m-%d}")
    standardized = (states - center) / scale
    previous = standardized[:-1][pairs]
    following = standardized[1:][pairs]
    responses = responses[pairs]
    predictor_mean = previous.mean(axis=0)
    design = previous - predictor_mean
    following_mean = following.mean(axis=0)

    # Fit the conditional physical transition, and keep all modes mean reverting.
    transition = np.linalg.lstsq(design, following - following_mean, rcond=None)[0].T
    radius = max(abs(np.linalg.eigvals(transition)))
    if radius > model.max_var_radius:
        transition *= model.max_var_radius / radius
    drift = following_mean - transition @ predictor_mean
    innovations = following - (previous @ transition.T + drift)

    return_mean = responses.mean(axis=0)
    slopes = np.linalg.solve(design.T @ design / n + model.return_ridge * np.eye(design.shape[1]),
                             design.T @ (responses - return_mean) / n).T
    intercept = return_mean - slopes @ predictor_mean
    residuals = responses - (previous @ slopes.T + intercept)
    sample_covariance = residuals.T @ residuals / (n - 1)
    shrinkage = model.covariance_shrinkage
    covariance = (1 - shrinkage) * sample_covariance + shrinkage * np.diag(np.diag(sample_covariance))
    cross_covariance = residuals.T @ innovations / (n - 1)

    state = standardized[latest[-1]]
    expected_excess = intercept + slopes @ state
    short_sensitivity = np.array([scale[0] / SESSIONS_PER_YEAR, 0.0, 0.0])
    gradient = continuation_gradient(transition, drift, drift + transition @ state,
                                     short_sensitivity, intercept, slopes, covariance,
                                     model.risk_aversion, model.hedge_horizon_sessions)
    hedge_premium = (1 - model.risk_aversion) * (cross_covariance @ gradient)
    return constrained_weights(expected_excess + hedge_premium, covariance, model)


def constrained_weights(expected_excess, covariance, model):
    risk = model.risk_aversion * covariance
    scale = np.trace(risk) / len(risk)
    risk = risk / scale
    premium = expected_excess / scale
    result = minimize(
        lambda weights: float(0.5 * weights @ risk @ weights - weights @ premium),
        np.zeros(len(premium)), jac=lambda weights: risk @ weights - premium,
        method="SLSQP", bounds=[(0, model.max_risky_weight)] * len(premium),
        constraints={"type": "ineq", "fun": lambda weights: 1 - weights.sum(),
                     "jac": lambda weights: -np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    risky = np.clip(result.x, 0, model.max_risky_weight)
    risky[risky < 1e-10] = 0
    risky /= max(1.0, risky.sum())
    return np.append(risky, max(0.0, 1 - risky.sum()))


def strategy_targets(market, schedule, model, execution):
    total_returns = market.total_returns()
    excess = total_returns.iloc[:, :-1].sub(total_returns.iloc[:, -1], axis=0)
    return {row.fill: target_weights(market.curve, excess, row.cutoff, model, execution)
            for row in schedule}


def execute_at_open(positions, cash, open_prices, weights, trading_drag):
    open_values = positions * open_prices
    opening_value = cash + open_values.sum()
    change = weights * opening_value - open_values
    change[np.abs(change) < 1e-12 * opening_value] = 0
    sells = np.maximum(-change, 0)
    available = cash + sells.sum() * (1 - trading_drag)
    requested_buys = np.maximum(change, 0)
    purchase_limit = requested_buys.sum() * (1 + trading_drag)
    buys = requested_buys * (min(1.0, available / purchase_limit) if purchase_limit else 0.0)
    remaining = available - buys.sum() * (1 + trading_drag)
    if remaining < -1e-12 * opening_value:
        raise RuntimeError("Simulated purchases exceeded available cash")
    traded = sells + buys
    positions = (open_values - sells + buys) / open_prices
    return positions, max(remaining, 0.0), traded.sum() / opening_value, int(np.count_nonzero(traded))


def simulate(market, start, targets, execution):
    dates = market.closes.loc[start:].index
    open_rows = market.opens.loc[dates].to_numpy()
    close_rows = market.closes.loc[dates].to_numpy()
    payout_rows = market.payouts.loc[dates].to_numpy()
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    records = []
    for day, open_prices, close_prices, per_share in zip(dates, open_rows, close_rows, payout_rows):
        distribution = positions @ per_share
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = execute_at_open(
                positions, cash, open_prices, targets[day], execution.trading_drag,
            )
        cash += distribution
        value = positions @ close_prices + cash
        records.append((value / previous_value - 1, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades", "cash"])


def performance(daily_results, reserve_return):
    returns = daily_results["return"]
    periods = len(returns)
    if not periods:
        raise ValueError("Cannot evaluate an empty period")
    excess = returns - reserve_return.loc[returns.index]
    wealth = np.r_[1.0, (1 + returns.to_numpy()).cumprod()]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(series.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility > 0 else None

    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / periods) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / periods),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, reserve_return, is_end):
    in_sample = daily_results.index <= is_end
    return {"is": performance(daily_results.loc[in_sample], reserve_return),
            "oos": performance(daily_results.loc[~in_sample], reserve_return),
            "full": performance(daily_results, reserve_return)}


def run_robustness(market, dates, model, execution, settings):
    # Every simulation and model input here is physically truncated at the IS boundary.
    market = market.through(dates["is_end"])
    schedule = monthly_schedule(market.closes.index, dates["start"], execution)
    variants = [(f"lookback_{value}", replace(model, lookback_sessions=value), execution)
                for value in settings["lookback_sessions"]]
    variants += [(f"horizon_{value}", replace(model, hedge_horizon_sessions=value), execution)
                 for value in settings["hedge_horizon_sessions"]]
    variants.append(("myopic_only", replace(model, hedge_horizon_sessions=0), execution))
    multiplier = settings["cost_multiplier"]
    variants.append((f"costs_x{multiplier:g}", model,
                     replace(execution, cost_bps=execution.cost_bps * multiplier,
                             slippage_bps=execution.slippage_bps * multiplier)))
    combinations = {(spec, friction) for _, spec, friction in variants}
    if len(combinations) != len(variants) or (model, execution) in combinations:
        raise ValueError("Robustness settings must yield distinct parameter combinations")
    reserve_return = market.total_returns().iloc[:, -1]
    print("ROBUSTNESS: in-sample only, one-at-a-time changes to the fixed defaults", flush=True)
    for name, variant, friction in variants:
        if (variant.lookback_sessions < 30 or variant.hedge_horizon_sessions < 0 or
                not 0 <= friction.trading_drag < 1):
            raise ValueError(f"Invalid robustness settings for {name}")
        targets = strategy_targets(market, schedule, variant, friction)
        daily_results = simulate(market, dates["start"], targets, friction)
        print(f"  {name}: {json.dumps(performance(daily_results, reserve_return), allow_nan=False)}", flush=True)
    return len(variants)


def main():
    config, dates, model, execution = load_config()
    market = load_market(config, dates)
    print(f"DATA_FETCHED_AT: {market.fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC; ex-date cash distributions",
          flush=True)
    trials = run_robustness(market, dates, model, execution, config["robustness"])

    schedule = monthly_schedule(market.closes.index, dates["start"], execution)
    if not schedule or not all(row.cutoff < row.signal < row.fill for row in schedule):
        raise RuntimeError("The configured data, signal and execution times must be strictly ordered")
    targets = strategy_targets(market, schedule, model, execution)
    daily_results = simulate(market, dates["start"], targets, execution)
    reserve_return = market.total_returns().iloc[:, -1]
    periods = period_metrics(daily_results, reserve_return, dates["is_end"])
    if any(period["n_trades"] == 0 for period in periods.values()):
        raise RuntimeError("No strategy trades in at least one reporting period")

    benchmark = config["benchmark"]
    if set(benchmark["weights"]) - set(market.opens.columns):
        raise ValueError("Benchmark weights must use assets in the configured universe")
    baseline = np.array([benchmark["weights"].get(symbol, 0) for symbol in market.opens.columns])
    if (baseline < 0).any() or not np.isclose(baseline.sum(), 1):
        raise ValueError("Benchmark weights must be nonnegative and sum to one")
    comparison = simulate(market, dates["start"], {row.fill: baseline for row in schedule}, execution)
    benchmark_periods = period_metrics(comparison, reserve_return, dates["is_end"])

    print(f"PARAM_COMBOS_TRIED: {trials + 1}")
    for key, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL")):
        print(f"{label}: {json.dumps(periods[key], allow_nan=False)}")
        print(f"BENCHMARK {label}: {json.dumps(benchmark_periods[key], allow_nan=False)}")
    results = {"strategy": config["strategy"],
               "data_range": {"start": daily_results.index[0].date().isoformat(),
                              "end": daily_results.index[-1].date().isoformat()},
               **periods, "benchmark": {"name": benchmark["name"], **benchmark_periods}}
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

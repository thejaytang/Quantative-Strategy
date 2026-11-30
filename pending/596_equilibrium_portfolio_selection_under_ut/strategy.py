#!/usr/bin/env python3
"""Rolling two-period ETF allocation with utility and variance of log returns.

Paper and author research page:
  https://arxiv.org/abs/2511.05861
  https://arxiv.org/html/2511.05861v2#S6
  https://sites.google.com/site/xiangyuama/research
Related research implementations (MIT, ideas only):
  https://github.com/frankhan91/DeepBSDE
  https://github.com/PyPortfolio/PyPortfolioOpt
  https://raw.githubusercontent.com/robertmartin8/PyPortfolioOpt/main/pypfopt/objective_functions.py
  https://pypi.org/project/pyportfolioopt/
  https://github.com/Kali-Uga/etf-portfolio-optimization
  https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb
"""

import gzip
import hashlib
import json
import signal
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True total-return adjusted open and close"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    zeta: float
    gamma: float
    decision_periods: int
    lookback_months: int
    regime_lookback_sessions: int
    pooled_observations: float
    risky_weight_cap: float
    signal_lag_sessions: int
    fee_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.zeta <= 0 or self.gamma < 0 or self.decision_periods not in (1, 2):
            raise ValueError("Use positive zeta, nonnegative gamma and one or two periods")
        if min(self.lookback_months, self.regime_lookback_sessions, self.signal_lag_sessions) < 1:
            raise ValueError("Lookbacks and signal lag must be positive")
        if self.pooled_observations <= 0 or not 0 < self.risky_weight_cap <= 1:
            raise ValueError("Invalid state shrinkage or risky weight cap")
        if min(self.fee_bps, self.slippage_bps) < 0 or not self.friction < 1:
            raise ValueError("Invalid fee or slippage")

    @property
    def friction(self):
        return (self.fee_bps + self.slippage_bps) / 10_000.0


def fetch_symbol(symbol, start, end_exclusive):
    for attempt in range(2):
        try:
            bars = yf.Ticker(symbol).history(
                start=start, end=end_exclusive, interval="1d", auto_adjust=True,
                actions=False, timeout=10,
            )[["Open", "Close"]]
            if bars.empty:
                raise ValueError("Empty response")
            bars.index = bars.index.tz_localize(None).normalize()
            return bars
        except Exception as error:
            if attempt == 1:
                raise RuntimeError(f"Yahoo Finance download failed for {symbol}") from error
            time.sleep(1)


def check_prices(prices, symbols, start, end):
    dates = prices.index
    if (dates.empty or not dates.is_monotonic_increasing or dates.has_duplicates
            or dates[0] < start or dates[-1] > end
            or (dates[0] - start).days > 7 or (end - dates[-1]).days > 7):
        raise ValueError("Unexpected session dates or incomplete date coverage")
    for field in ("Open", "Close"):
        values = prices[field][symbols].to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError(f"Missing or invalid {field} prices")


def load_prices(symbols, calendar, start, end):
    CACHE.mkdir(exist_ok=True)
    key = (symbols, start.date().isoformat(), end.date().isoformat())
    cache_id = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_adjusted_ohlc_{cache_id}.csv.gz"
    if path.is_file():
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        check_prices(prices, symbols, start, end)
        return prices, fetched_at

    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="yahoo_session_") as session_cache:
        yf.set_tz_cache_location(session_cache)
        downloads = {ticker: fetch_symbol(ticker, key[1], end_exclusive) for ticker in symbols}
    dates = downloads[calendar].index
    # Reject gaps and calendar discrepancies, including missing bars in an individual ETF.
    if any(not bars.index.equals(dates) for bars in downloads.values()):
        raise ValueError(f"ETF histories must cover the same {calendar} sessions")
    prices = pd.concat(downloads, axis=1).swaplevel(axis=1)
    check_prices(prices, symbols, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with tempfile.NamedTemporaryFile(dir=CACHE, prefix="prices_", delete=False) as staging:
        staged_path = Path(staging.name)
    try:
        with gzip.open(staged_path, "wt", encoding="utf-8") as target:
            target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
            prices.to_csv(target)
        staged_path.replace(path)
    finally:
        staged_path.unlink(missing_ok=True)
    return prices, fetched_at


def regime_series(closes, regime_assets, cash_proxy, lookback):
    log_prices = np.log(closes)
    trailing = log_prices.diff(lookback)
    relative = trailing[regime_assets].subtract(trailing[cash_proxy], axis=0)
    return relative.ge(0).sum(axis=1).where(relative.notna().all(axis=1))


def solve_weights(gross, probabilities, caps, params, next_mean=0.0,
                  next_variance=0.0, next_exponential=1.0):
    """Minimize negative expected utility plus gamma/2 times total log variance."""
    def loss_and_gradient(weights):
        portfolio_gross = gross @ weights
        log_return = np.log(portfolio_gross)
        exponential = np.exp(-params.zeta * log_return) * next_exponential
        conditional_mean = log_return + next_mean
        centered = conditional_mean - probabilities @ conditional_mean
        variance = probabilities @ (centered**2 + next_variance)
        loss = probabilities @ (exponential - 1.0) / params.zeta + params.gamma * variance / 2.0
        marginal = (params.gamma * centered - exponential) / portfolio_gross
        gradient = gross.T @ (probabilities * marginal)
        return 100.0 * loss, 100.0 * gradient

    result = minimize(
        loss_and_gradient, caps / caps.sum(), jac=True, method="SLSQP",
        bounds=[(0.0, cap) for cap in caps],
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0,
                      "jac": lambda w: np.ones_like(w)}],
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    return result.x


def equilibrium_weights(gross, states, following_states, current_state, caps, params):
    # Add pooled observations to each empirical state distribution.
    state_matches = np.arange(3)[:, None] == states
    probabilities = state_matches + params.pooled_observations / len(states)
    probabilities /= probabilities.sum(axis=1, keepdims=True)
    current_probabilities = probabilities[current_state]
    if params.decision_periods == 1:
        return solve_weights(gross, current_probabilities, caps, params)

    continuation = []
    for state_probabilities in probabilities:
        weights = solve_weights(gross, state_probabilities, caps, params)
        log_returns = np.log(gross @ weights)
        mean = state_probabilities @ log_returns
        variance = state_probabilities @ (log_returns - mean)**2
        exponential = state_probabilities @ np.exp(-params.zeta * log_returns)
        continuation.append((mean, variance, exponential))
    next_mean, next_variance, next_exponential = np.asarray(continuation)[following_states].T
    return solve_weights(gross, current_probabilities, caps, params,
                         next_mean, next_variance, next_exponential)


def rebalance_targets(prices, config, params, start):
    universe = config["universe"]
    cash_proxy = config["cash_proxy"]
    dates = prices.index
    # The first observed session is known to be the first of its month at that day's close.
    signal_rows = np.flatnonzero(~dates.to_period("M").duplicated())
    signal_rows = signal_rows[signal_rows + params.signal_lag_sessions < len(dates)]
    signal_dates = dates[signal_rows]
    fill_dates = dates[signal_rows + params.signal_lag_sessions]
    states = regime_series(prices["Close"], config["regime_assets"], cash_proxy,
                           params.regime_lookback_sessions).loc[signal_dates].to_numpy()
    scheduled_opens = prices["Open"].loc[fill_dates, universe].to_numpy()
    gross_history = scheduled_opens[1:] / scheduled_opens[:-1]
    caps = np.full(len(universe), params.risky_weight_cap)
    caps[universe.index(cash_proxy)] = 1.0

    targets = {}
    for i, (signal_date, fill_date) in enumerate(zip(signal_dates, fill_dates)):
        if signal_date < start:
            continue
        # Use only intervals whose closing open is already known at this signal close.
        last = fill_dates.searchsorted(signal_date, side="right") - 1
        first = last - params.lookback_months
        if first < 0 or not np.isfinite(states[first:last + 1]).all():
            raise ValueError(f"Insufficient complete historical scenarios at {signal_date.date()}")
        targets[fill_date] = equilibrium_weights(
            gross_history[first:last], states[first:last].astype(int),
            states[first + 1:last + 1].astype(int), int(states[i]), caps, params,
        )
    if not targets:
        raise ValueError("No scheduled fills in the evaluation period")
    return targets


def allocate_at_open(open_positions, open_value, weights, friction):
    def cash_remaining(target_total):
        target_positions = weights * target_total
        traded = np.abs(target_positions - open_positions).sum()
        return (open_value - target_positions.sum()) - friction * traded

    # The cash residual decreases as the target grows. Keep the feasible side of the root.
    lower, upper = 0.0, open_value
    for _ in range(54):
        midpoint = (lower + upper) / 2.0
        if cash_remaining(midpoint) >= 0.0:
            lower = midpoint
        else:
            upper = midpoint
    return weights * lower, cash_remaining(lower)


def simulate(prices, symbols, start, targets, friction):
    sample = prices.loc[start:]
    open_prices = sample["Open"][symbols].to_numpy()
    close_prices = sample["Close"][symbols].to_numpy()
    units = np.zeros(len(symbols))
    cash = previous_close_value = 1.0
    daily_results = []
    for date, opens, closes in zip(sample.index, open_prices, close_prices):
        turnover = 0.0
        trades = 0
        if date in targets:
            open_positions = units * opens
            open_value = cash + open_positions.sum()
            new_positions, cash = allocate_at_open(open_positions, open_value, targets[date], friction)
            traded = np.abs(new_positions - open_positions)
            units = new_positions / opens
            turnover = float(traded.sum() / open_value)
            trades = int(np.count_nonzero(traded > 1e-10 * open_value))
            if cash < 0.0 or (units < 0).any():
                raise RuntimeError(f"Infeasible simulated fill at {date.date()}")
        close_value = cash + units @ closes
        daily_results.append((close_value / previous_close_value - 1.0, turnover, trades, cash))
        previous_close_value = close_value
    return pd.DataFrame(daily_results, index=sample.index,
                        columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A metrics period requires at least two sessions")
    excess = returns - cash_returns.loc[returns.index]
    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility, excess_volatility = returns.std(), excess.std()
    sqrt_year = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path[-1]**(SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(sqrt_year * volatility),
        "sharpe": float(sqrt_year * returns.mean() / volatility) if volatility > 0 else 0.0,
        "sharpe_excess": float(sqrt_year * excess.mean() / excess_volatility) if excess_volatility > 0 else 0.0,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], cash_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    history_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("history_start", "start", "is_end", "end")
    )
    if not history_start < start < is_end < end:
        raise ValueError("Expected history_start < start < is_end < end")
    universe = config["universe"]
    benchmark = config["benchmark"]
    cash_proxy = config["cash_proxy"]
    regime_assets = config["regime_assets"]
    if (len(set(universe)) != len(universe) or cash_proxy not in universe
            or len(set(regime_assets)) != 2 or cash_proxy in regime_assets):
        raise ValueError("Expected unique ETFs, a BIL sleeve and two distinct regime ETFs")
    symbols = list(dict.fromkeys([*universe, benchmark, *regime_assets]))
    params = Parameters(**config["parameters"])
    prices, fetched_at = load_prices(symbols, benchmark, history_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    is_prices = prices.loc[:is_end]
    is_cash_returns = is_prices["Close"][cash_proxy].pct_change()
    is_targets = rebalance_targets(is_prices, config, params, start)
    print("ROBUSTNESS: in-sample only, fixed cases, no model selection")
    trials = 1
    for label, changes in config["robustness"].items():
        variant = replace(params, **changes)
        targets = rebalance_targets(is_prices, config, variant, start)
        daily_results = simulate(is_prices, universe, start, targets, variant.friction)
        print(json.dumps({"case": label, "changes": changes, "is": metrics(daily_results, is_cash_returns)},
                         allow_nan=False))
        trials += 1

    targets = rebalance_targets(prices, config, params, start)
    full_is_targets = {date: weights for date, weights in targets.items() if date <= is_end}
    if full_is_targets.keys() != is_targets.keys():
        raise RuntimeError("IS fill dates changed after reaching the OOS period")
    for date, weights in is_targets.items():
        np.testing.assert_allclose(full_is_targets[date], weights, rtol=0.0, atol=1e-12)

    daily_results = simulate(prices, universe, start, targets, params.friction)
    cash_returns = prices["Close"][cash_proxy].pct_change()
    report = period_metrics(daily_results, cash_returns, is_end)
    if report["full"]["n_trades"] <= 0:
        raise RuntimeError("No executed ETF fills")
    first_fill = min(targets)
    benchmark_results = simulate(prices, [benchmark], start, {first_fill: np.ones(1)}, params.friction)
    benchmark_report = period_metrics(benchmark_results, cash_returns, is_end)
    data_range = {"start": daily_results.index[0].date().isoformat(),
                  "end": daily_results.index[-1].date().isoformat()}

    print(f"EXECUTION_AUDIT: lag={params.signal_lag_sessions} sessions, first_fill={first_fill.date()}, "
          f"scheduled_fills={len(targets)}, min_cash={daily_results['cash'].min():.12g}")
    print("LOOKAHEAD_CHECK: lagged open fills, completed scenario intervals, close-observed ETF states, "
          "adjusted price ratios, identical IS targets with OOS rows removed")
    for label, values in report.items():
        print(f"{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK: {benchmark} buy and hold from first strategy fill")
    for label, values in benchmark_report.items():
        print(f"BENCHMARK_{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RUN_STATUS: 已回测")
    result = {"strategy": config["strategy"], "data_range": data_range, **report,
              "benchmark": {"ticker": benchmark, **benchmark_report["full"]}}
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

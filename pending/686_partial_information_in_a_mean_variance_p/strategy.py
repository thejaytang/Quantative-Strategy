"""Partial-information mean–variance allocation for a fixed ETF universe.

Paper and numerical illustrations: https://arxiv.org/abs/2312.04045
https://arxiv.org/pdf/2312.04045
https://doi.org/10.1111/mafi.70013
https://sites.google.com/site/yjhresearch/research
https://ideas.repec.org/p/arx/papers/2312.04045.html

Method references only. The implementation is original.
pykalman online update (BSD-3-Clause): https://pypi.org/project/pykalman/
https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py
Cvxportfolio example (GPL-3.0-or-later):
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py
QuantConnect online filtering tutorial:
https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb
"""

import gzip
import json
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import NamedTuple

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Distribution")


class Market(NamedTuple):
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray

    def through(self, end):
        stop = self.dates.searchsorted(end, side="right")
        return Market(*(values[:stop] for values in self))


def read_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    symbols = [*config["risky_etfs"], config["reserve_etf"]]
    if len(symbols) < 3 or len(set(symbols)) != len(symbols) or any(
        not re.fullmatch(r"[A-Z]{1,6}", symbol) for symbol in symbols
    ):
        raise ValueError("Choose distinct US ETF symbols with at least two risky ETFs and one reserve ETF.")
    for key in ("history_start", "backtest_start", "is_end", "backtest_end"):
        config[key] = pd.Timestamp(config[key])
    if not config["history_start"] < config["backtest_start"] < config["is_end"] < config["backtest_end"]:
        raise ValueError("Set chronological warm-up, start, IS end and OOS end dates.")
    if config["sessions_per_year"] <= 0:
        raise ValueError("Annualization must be positive.")
    return config


def validate_model(config):
    model = config["model"]
    lag = config["signal_lag_sessions"]
    if not isinstance(lag, int) or not 1 <= lag <= 15:
        raise ValueError("The monthly signal lag must be between 1 and 15 trading sessions.")
    if (model["lookback_sessions"] <= len(config["risky_etfs"])
        or model["drift_half_life_sessions"] <= 0
        or model["stationary_annual_drift_sd"] <= 0
        or not 0 <= model["covariance_diagonal_shrinkage"] <= 1
        or model["risk_aversion"] <= 0
        or model["hedge_horizon_sessions"] < 0
        or not 0 < model["max_risky_weight"] <= 1
    ):
        raise ValueError("Invalid drift, covariance, risk or portfolio parameters.")
    costs = np.array([config["commission_bps"], config["slippage_bps"]])
    if np.any(costs < 0) or not 0 <= costs.sum() < 10_000:
        raise ValueError("Commission and slippage must be nonnegative and total less than 10,000 bps.")


def download_prices(symbols, start, end):
    bars = {}
    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as local:
        yf.set_tz_cache_location(local)
        for symbol in symbols:
            frame = yf.Ticker(symbol).history(
                start=start.date().isoformat(), end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=False, actions=True, repair=False, keepna=True, interval="1d", timeout=15,
            )
            if frame.empty or not {"Open", "Close", "Dividends"}.issubset(frame.columns):
                raise RuntimeError(f"yfinance did not return daily prices and actions for {symbol}.")
            # Local exchange dates and Yahoo's existing split basis apply to all three series.
            frame.index = frame.index.tz_localize(None).normalize().rename("date")
            bars[f"Open_{symbol}"] = frame["Open"]
            bars[f"Close_{symbol}"] = frame["Close"]
            bars[f"Distribution_{symbol}"] = frame["Dividends"] + frame.get("Capital Gains", 0.0)
    return pd.DataFrame(bars).sort_index()


def read_market(config):
    start, end = config["history_start"], config["backtest_end"]
    symbols = [*config["risky_etfs"], config["reserve_etf"]]
    cache_key = "-".join([*symbols, start.date().isoformat(), end.date().isoformat()])
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"yfinance_split_actions_v1_{cache_key}.csv.gz"
    from_cache = path.exists()
    if from_cache:
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched = datetime.fromisoformat(source.readline().strip())
            panel = pd.read_csv(source, index_col="date", parse_dates=["date"])
    else:
        panel = download_prices(symbols, start, end)
        fetched = datetime.now(timezone.utc)

    dates = panel.index
    opens, closes, distributions = (
        panel[[f"{field}_{symbol}" for symbol in symbols]].to_numpy(dtype=float) for field in FIELDS
    )
    if (not len(dates) or not dates.is_unique or not dates.is_monotonic_increasing
        or not start <= dates[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= dates[-1] <= end
        or not np.isfinite([opens, closes, distributions]).all()
        or np.any(opens <= 0) or np.any(closes <= 0) or np.any(distributions < 0)
    ):
        raise ValueError("The yfinance panel must have aligned, complete prices and actions across the configured span.")

    if not from_cache:
        with NamedTemporaryFile(dir=CACHE, prefix=".download-", delete=False) as temporary:
            pending = Path(temporary.name)
        try:
            with gzip.open(pending, "wt", encoding="utf-8") as target:
                target.write(fetched.isoformat() + "\n")
                panel.to_csv(target, index_label="date")
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)
    return Market(dates, opens, closes, distributions), fetched


def kalman_forecast(observations, model, annualization, lag):
    """Filter the rolling history and advance the hidden drift to the fill session."""
    identity = np.eye(observations.shape[1])
    observation_cov = np.cov(observations, rowvar=False, ddof=1)
    shrinkage = model["covariance_diagonal_shrinkage"]
    observation_cov = ((1 - shrinkage) * observation_cov
                       + shrinkage * np.diag(np.diag(observation_cov)))
    # A tiny fixed floor keeps the innovation matrix invertible for flat inputs.
    observation_cov += 1e-12 * identity
    prior_mean = model["prior_annual_excess_drift"] / annualization
    stationary_cov = (model["stationary_annual_drift_sd"] / annualization) ** 2 * identity
    persistence = np.exp(-np.log(2) / model["drift_half_life_sessions"])
    persistence_squared = persistence ** 2
    state_cov = (1 - persistence_squared) * stationary_cov
    drift = np.full(observations.shape[1], prior_mean)
    uncertainty = stationary_cov.copy()

    for observed in observations:
        drift = prior_mean + persistence * (drift - prior_mean)
        predicted_cov = persistence_squared * uncertainty + state_cov
        gain = np.linalg.solve(observation_cov + predicted_cov, predicted_cov).T
        drift += gain @ (observed - drift)
        updated_cov = predicted_cov - gain @ predicted_cov
        uncertainty = (updated_cov + updated_cov.T) / 2

    drift = prior_mean + persistence ** lag * (drift - prior_mean)
    lag_persistence_squared = persistence_squared ** lag
    predicted_cov = lag_persistence_squared * uncertainty + (1 - lag_persistence_squared) * stationary_cov
    return drift, observation_cov + predicted_cov, persistence * predicted_cov


def hedge_gradient(drift, covariance, cross_cov, model, annualization):
    """Differentiate the finite-horizon expected squared Sharpe term under the tilted drift."""
    identity = np.eye(drift.size)
    persistence = np.exp(-np.log(2) / model["drift_half_life_sessions"])
    constant = (1 - persistence) * model["prior_annual_excess_drift"] / annualization
    precision = np.linalg.solve(covariance, identity)
    transition = persistence * identity - cross_cov @ precision
    gradient = np.zeros_like(drift)
    derivative = identity
    expected_drift = drift.copy()
    for _ in range(model["hedge_horizon_sessions"]):
        gradient += derivative.T @ precision @ expected_drift
        expected_drift = constant + transition @ expected_drift
        derivative = transition @ derivative
    return 2 * gradient / model["risk_aversion"]


def target_weights(observations, config):
    model = config["model"]
    annualization = config["sessions_per_year"]
    drift, covariance, cross_cov = kalman_forecast(
        observations, model, annualization, config["signal_lag_sessions"],
    )
    gamma = model["risk_aversion"]
    score = drift - gamma * cross_cov @ hedge_gradient(drift, covariance, cross_cov, model, annualization)
    risk_matrix = annualization * gamma * covariance
    score = annualization * score
    result = minimize(
        lambda weights: weights @ (risk_matrix @ weights / 2 - score),
        x0=np.zeros_like(score), jac=lambda weights: risk_matrix @ weights - score,
        method="SLSQP", bounds=[(0, model["max_risky_weight"])] * score.size,
        constraints=[{"type": "ineq", "fun": lambda weights: 1 - weights.sum(),
                      "jac": lambda weights: -np.ones_like(weights)}],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1 + 1e-9:
        raise RuntimeError(f"Constrained portfolio optimization failed: {result.message}")
    risky = np.clip(result.x, 0, model["max_risky_weight"])
    risky = risky / max(1.0, risky.sum())
    return np.r_[risky, max(0.0, 1 - risky.sum())]


def fill_schedule(dates, start, lag):
    """Pair the last session of each month with its lagged opening execution."""
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    fills = {}
    for first in first_sessions:
        fill = first + lag - 1
        if fill < len(dates) and dates[fill] >= start:
            fills[fill] = first - 1
    return fills


def trade_at_open(positions, cash, opens, target, friction):
    current_value = positions * opens
    opening_value = cash + current_value.sum()
    difference = target * opening_value - current_value
    sales = np.maximum(-difference, 0.0)
    buys = np.maximum(difference, 0.0)
    proceeds = cash + sales.sum() * (1 - friction)
    requested = buys.sum() * (1 + friction)
    if requested > proceeds:
        buys *= proceeds / requested
    cash_after = proceeds - buys.sum() * (1 + friction)
    if cash_after < -1e-12 * opening_value:
        raise RuntimeError("Opening trades require more cash than available.")
    positions_after = (current_value - sales + buys) / opens
    gross = sales + buys
    trade_count = int(np.count_nonzero(gross > 1e-10 * opening_value))
    return positions_after, max(cash_after, 0.0), gross.sum() / opening_value, trade_count


def simulate(market, config, benchmark=False):
    n_risky = len(config["risky_etfs"])
    friction = (config["commission_bps"] + config["slippage_bps"]) / 10_000
    first = market.dates.searchsorted(config["backtest_start"])
    lookback = config["model"]["lookback_sessions"]
    schedule = fill_schedule(market.dates, config["backtest_start"], config["signal_lag_sessions"])
    if first < lookback or not schedule or min(schedule.values()) < lookback:
        raise ValueError("Insufficient warm-up or no monthly rebalances in this period.")
    asset_returns = (market.closes[1:] + market.distributions[1:]) / market.closes[:-1] - 1
    excess_returns = asset_returns[:, :-1] - asset_returns[:, [-1]]
    benchmark_weights = np.r_[np.full(n_risky, 1 / n_risky), 0.0]

    positions = np.zeros(n_risky + 1)
    cash = value_before = 1.0
    rows = []
    for day in range(first, len(market.dates)):
        # Only positions carried overnight earn the ex-date distribution.
        distribution = positions @ market.distributions[day]
        turnover = trades = 0
        if day in schedule:
            signal_day = schedule[day]
            # The last included return ends at the signal close. Array row k ends at dates[k+1].
            history = excess_returns[signal_day - lookback:signal_day]
            target = benchmark_weights if benchmark else target_weights(history, config)
            positions, cash, turnover, trades = trade_at_open(positions, cash, market.opens[day], target, friction)

        cash += distribution
        end_value = cash + positions @ market.closes[day]
        reserve_return = (market.closes[day, -1] / market.opens[day, -1] - 1
                          if day == first else asset_returns[day - 1, -1])
        rows.append((end_value / value_before - 1, reserve_return, turnover, trades))
        value_before = end_value
    return pd.DataFrame(
        rows, index=market.dates[first:], columns=["return", "reserve_return", "turnover", "trades"],
    )


def metrics(daily_results, annualization):
    returns = daily_results["return"].to_numpy()
    if returns.size < 2:
        raise ValueError("Each evaluation period must have at least two sessions.")
    excess = returns - daily_results["reserve_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (annualization / returns.size) - 1),
        "ann_vol": float(vol * np.sqrt(annualization)),
        "sharpe": float(returns.mean() / vol * np.sqrt(annualization)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(annualization)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["trades"].sum()),
    }


def robustness_cases(config):
    tests = config["robustness"]
    for key in ("drift_half_life_sessions", "hedge_horizon_sessions"):
        for value in dict.fromkeys(tests[key]):
            if value != config["model"][key]:
                yield f"{key}={value}", {**config, "model": {**config["model"], key: value}}
    for lag in dict.fromkeys(tests["signal_lag_sessions"]):
        if lag != config["signal_lag_sessions"]:
            yield f"signal_lag_sessions={lag}", {**config, "signal_lag_sessions": lag}
    multiplier = tests["friction_multiplier"]
    if multiplier != 1 and config["commission_bps"] + config["slippage_bps"] > 0:
        yield f"commission_and_slippage_x{multiplier:g}", {
            **config, "commission_bps": multiplier * config["commission_bps"],
            "slippage_bps": multiplier * config["slippage_bps"],
        }


def main():
    config = read_config()
    validate_model(config)
    market, fetched = read_market(config)
    print(f"DATA_FETCHED_AT: {fetched.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted open and close; ex-date distributions credited separately")
    annualization = config["sessions_per_year"]
    is_market = market.through(config["is_end"])
    default_is = simulate(is_market, config)
    print("ROBUSTNESS (IS ONLY):")
    print("  default: " + json.dumps(metrics(default_is, annualization), allow_nan=False))
    trials = 1
    for name, variant in robustness_cases(config):
        validate_model(variant)
        result = metrics(simulate(is_market, variant), annualization)
        trials += 1
        print(f"  {name}: {json.dumps(result, allow_nan=False)}")

    daily_results = simulate(market, config)
    is_rows = daily_results.index <= config["is_end"]
    pd.testing.assert_frame_equal(daily_results.loc[is_rows], default_is, check_exact=True)
    benchmark = simulate(market, config, benchmark=True)
    periods = {
        "is": metrics(default_is, annualization),
        "oos": metrics(daily_results.loc[~is_rows], annualization),
        "full": metrics(daily_results, annualization),
        "benchmark": metrics(benchmark, annualization),
    }
    if any(periods[part]["n_trades"] == 0 for part in ("is", "oos")):
        raise RuntimeError("The official strategy must contain fills in both periods.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: monthly close signal and delayed opening fills; ETF and BIL closes available by signal; "
          "no macro releases; split-adjusted quotes and ex-date cash; exact default IS prefix and IS-only robustness")
    print("BENCHMARK_RULE: monthly equal weights in " + ", ".join(config["risky_etfs"]))
    for name, values in periods.items():
        print(f"{name.upper()}: {json.dumps(values, allow_nan=False)}")

    output = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **periods,
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

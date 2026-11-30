#!/usr/bin/env python3
"""Research backtest of rolling CRRA portfolio policy iteration.

Paper: https://arxiv.org/abs/2608.17808
Reference experiment (author review/reproduction notice, no open-source license):
https://github.com/huhjeonggyu/self-consistent-adjoint-policy-iteration
https://github.com/huhjeonggyu/self-consistent-adjoint-policy-iteration/blob/main/LICENSE_NOTICE.md
Simulation timing and periodic rebalancing references (Cvxportfolio, GPL-3.0):
https://github.com/cvxgrp/cvxportfolio
https://pypi.org/project/cvxportfolio/
https://www.cvxportfolio.com/en/stable/examples/timing.html
https://www.cvxportfolio.com/en/stable/examples/paper_examples/portfolio_simulation.html
Walk-forward example: https://www.quantconnect.com/forum/discussion/8128/portfolio-optimization-research-amp-algorithm-for-better-workflows/
All implementation code below was written independently.
"""

import hashlib
import json
import signal
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
MARKET_FIELDS = ("Open", "Close", "Distributions", "Stock Splits")


def download_market(tickers, start, end):
    last_error = None
    for attempt in range(3):
        try:
            raw = yf.download(
                tickers, start=start, end=end, auto_adjust=False, actions=True,
                repair=False, progress=False, threads=False, timeout=10,
            ).sort_index()
            fields = {}
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                fields[field] = raw[field].loc[:, tickers].to_numpy(dtype=float)
            distributions = fields["Dividends"]
            if "Capital Gains" in raw.columns.get_level_values(0):
                distributions = distributions + raw["Capital Gains"].reindex(
                    columns=tickers, fill_value=0.0,
                ).fillna(0.0).to_numpy(dtype=float)
            values = np.stack([
                fields["Open"], fields["Close"], distributions, fields["Stock Splits"],
            ])
            validate_market(raw.index, values, start, end)
            return raw.index, values
        except (KeyError, ValueError, OSError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise RuntimeError("yfinance did not supply a complete public price panel") from last_error


def validate_market(dates, values, start, end):
    if (len(dates) < 2 or not dates.is_unique or not dates.is_monotonic_increasing
            or dates[0] < pd.Timestamp(start) or dates[-1] >= pd.Timestamp(end)
            or dates[0] - pd.Timestamp(start) > pd.Timedelta(days=7)
            or pd.Timestamp(end) - dates[-1] > pd.Timedelta(days=7)):
        raise ValueError("Price dates do not cover the requested range")
    if not np.isfinite(values).all() or (values[:2] <= 0).any() or (values[2:] < 0).any():
        raise ValueError("Each session needs positive prices and complete action fields")


def load_market(tickers, dates):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    start = pd.Timestamp(dates["warmup_start"]).date().isoformat()
    end = (pd.Timestamp(dates["end"]) + pd.Timedelta(days=1)).date().isoformat()
    key = hashlib.sha256(json.dumps([tickers, start, end, MARKET_FIELDS]).encode()).hexdigest()[:16]
    path = cache / f"yfinance_{key}.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as snapshot:
            index = pd.DatetimeIndex(snapshot["dates"])
            values = snapshot["values"]
            fetched_at = snapshot["fetched_at"].item()
        validate_market(index, values, start, end)
    else:
        with tempfile.TemporaryDirectory(dir=cache, prefix="yf_") as download_cache:
            yf.set_tz_cache_location(download_cache)
            index, values = download_market(tickers, start, end)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as temp:
            np.savez_compressed(temp, dates=index.to_numpy(dtype="datetime64[ns]"),
                                values=values, fetched_at=fetched_at)
        Path(temp.name).replace(path)
    market = {field: pd.DataFrame(data, index=index, columns=tickers)
              for field, data in zip(MARKET_FIELDS, values, strict=True)}
    return market, fetched_at


def price_relatives(market):
    # Yahoo normalizes Open and Close for splits. Credit distributions to the
    # previous-close position at the ex-date open, with immediate reinvestment.
    opens, closes = market["Open"], market["Close"]
    overnight = (opens + market["Distributions"]) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def factor_states(log_returns, factors, window):
    trailing = log_returns.rolling(window).sum()
    states = {}
    for name, symbols in factors.items():
        state = trailing[symbols[0]]
        if len(symbols) == 2:
            state = state - trailing[symbols[1]]
        states[name] = state
    return pd.DataFrame(states)


@dataclass(frozen=True)
class LocalModel:
    state_history: np.ndarray
    transition: np.ndarray
    state_drift: np.ndarray
    state_covariance: np.ndarray
    asset_drift: np.ndarray
    loadings: np.ndarray
    covariance: np.ndarray
    cross_covariance: np.ndarray


def fit_local_model(states, excess_log_returns, end, config):
    lookback = config["lookback_sessions"]
    start = end - lookback
    if start < 0:
        raise ValueError("Insufficient price history before the first signal")
    state_window = states[start:end + 1]
    labels = excess_log_returns[start + 1:end + 1]
    if not np.isfinite(state_window).all() or not np.isfinite(labels).all():
        raise ValueError("Incomplete factor or return history in the rolling window")

    # Models use state on date t-1 and returns/state realized at close t.
    previous = state_window[:-1]
    center = previous.mean(axis=0)
    scale = previous.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("A rolling factor has no variation")
    standardized = (state_window - center) / scale
    predictors = standardized[:-1]
    response = np.column_stack((labels, standardized[1:]))
    intercept = response.mean(axis=0)
    penalty = lookback * config["ridge"] * np.eye(predictors.shape[1])
    slopes = np.linalg.solve(predictors.T @ predictors + penalty,
                             predictors.T @ (response - intercept))
    n_assets = labels.shape[1]
    transition = slopes[:, n_assets:]
    radius = float(np.abs(np.linalg.eigvals(transition)).max())
    if radius > config["transition_max_radius"]:
        transition *= config["transition_max_radius"] / radius
    residuals = response - intercept - predictors @ slopes
    joint = np.cov(residuals, rowvar=False)
    covariance = joint[:n_assets, :n_assets]
    shrinkage = config["covariance_shrinkage"]
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    # Gauss log-return drift to the arithmetic drift of the local diffusion.
    asset_drift = intercept[:n_assets] + 0.5 * np.diag(covariance)
    return LocalModel(
        standardized, transition, intercept[n_assets:], joint[n_assets:, n_assets:],
        asset_drift, slopes[:, :n_assets], covariance,
        (1 - shrinkage) * joint[:n_assets, n_assets:],
    )


def improve_policy(expected, covariance, config, initial):
    curvature = config["risk_aversion"] * SESSIONS_PER_YEAR * covariance
    cap = config["max_risky_weight"]
    n_assets = len(initial[0])
    budget = {"type": "ineq", "fun": lambda w: 1.0 - w.sum(),
              "jac": lambda w: -np.ones_like(w)}
    solutions = []
    for drift, start in zip(SESSIONS_PER_YEAR * expected, initial, strict=True):
        def objective(weights):
            risk = curvature @ weights
            return float(weights @ (0.5 * risk - drift)), risk - drift

        result = minimize(objective, start, method="SLSQP", jac=True,
                          bounds=[(0.0, cap)] * n_assets, constraints=budget,
                          options={"ftol": 1e-11, "maxiter": 100})
        if not result.success or np.sum(result.x) > 1.0 + 1e-8:
            raise RuntimeError(f"CRRA quadratic program failed: {result.message}")
        weights = np.clip(result.x, 0.0, cap)
        solutions.append(weights / max(1.0, weights.sum()))
    return np.array(solutions)


def rollout_gradient(local, anchors, anchor_weights, noise, config):
    """Differentiate the reduced tilted CRRA expectation with actions fixed."""
    gamma = config["risk_aversion"]
    power = 1.0 - gamma
    step = config["simulation_step_sessions"]
    bandwidth = config["interpolation_bandwidth"]
    state = np.broadcast_to(anchors[:, None, :], (len(anchors), noise.shape[1], anchors.shape[1]))
    action = np.broadcast_to(anchor_weights[:, None, :], (*state.shape[:2], anchor_weights.shape[1]))
    # The Jacobian is for the affine state transition holding actions fixed.
    state_tangent = np.eye(anchors.shape[1])
    gradient = np.zeros_like(state)
    running_score = np.zeros(state.shape[:2])
    for day, innovation in enumerate(noise):
        if day and day % step == 0:
            distance = state[:, :, None, :] - anchors
            log_kernel = -np.sum(distance * distance, axis=-1) / (2 * bandwidth**2)
            influence = np.exp(log_kernel - log_kernel.max(axis=-1, keepdims=True))
            action = (influence @ anchor_weights) / influence.sum(axis=-1, keepdims=True)
        if day % step == 0:
            exposure = action @ local.loadings.T
            intercept = action @ local.asset_drift
            variance = np.sum((action @ local.covariance) * action, axis=-1)
            tilt = power * (action @ local.cross_covariance)
            baseline = intercept - 0.5 * gamma * variance

        running_score += power * (baseline + np.sum(state * exposure, axis=-1))
        gradient += power * (exposure @ state_tangent.T)
        state = local.state_drift + state @ local.transition + tilt + innovation
        state_tangent = state_tangent @ local.transition

    weights = np.exp(running_score - running_score.max(axis=1, keepdims=True))
    return np.sum(weights[:, :, None] * gradient, axis=1) / weights.sum(axis=1, keepdims=True)


def portfolio_weights(local, config, signal_day):
    current = local.state_history[-1:]
    updates = config["policy_updates"]
    anchors = current
    if updates:
        rng = np.random.default_rng([config["seed"], signal_day.toordinal()])
        count = config["anchors_per_group"]
        past = local.state_history[:-1]
        recent = past[np.linspace(0, len(past) - 1, count, dtype=int)]
        broad = config["broad_anchor_scale"] * rng.normal(size=recent.shape)
        anchors = np.vstack((current, recent, broad))
        horizon = config["simulation_months"] * config["simulation_step_sessions"]
        paths = config["paths"]
        normal = rng.normal(size=(horizon, paths // 2, current.shape[1]))
        state_factor = np.linalg.cholesky(local.state_covariance + 1e-12 * np.eye(current.shape[1]))
        # A common antithetic shock bank isolates the change in the rollout policy.
        noise = np.concatenate((normal, -normal), axis=1) @ state_factor.T

    expected = local.asset_drift + anchors @ local.loadings
    rollout = improve_policy(expected, local.covariance, config, np.zeros_like(expected))
    candidate = rollout
    for _ in range(updates):
        continuation = rollout_gradient(local, anchors, rollout, noise, config)
        candidate = improve_policy(expected + continuation @ local.cross_covariance.T,
                                   local.covariance, config, rollout)
        rollout = rollout + config["damping"] * (candidate - rollout)

    risky = candidate[0]
    return np.append(risky, max(0.0, 1.0 - risky.sum()))


def build_targets(calendar, fit_states, excess_returns, config, end):
    start = pd.Timestamp(config["dates"]["start"])
    lag = config["execution"]["signal_lag_sessions"]
    months = calendar.to_period("M")
    first_session = np.r_[False, months[1:] != months[:-1]]
    fills = np.flatnonzero(first_session & (calendar >= start) & (calendar <= end))
    targets = {}
    for fill in fills:
        signal_index = fill - lag
        if signal_index < 0 or calendar[signal_index] >= calendar[fill]:
            raise ValueError("The signal must precede the fill by at least one session")
        local = fit_local_model(fit_states, excess_returns, signal_index, config["model"])
        targets[calendar[fill]] = portfolio_weights(local, config["model"], calendar[signal_index])
    return targets


def rebalance_open(positions, cash, target, rate):
    total = positions.sum() + cash
    current = positions / total

    def budget(remaining):
        return remaining + rate * np.abs(remaining * target - current).sum() - 1.0

    remaining = brentq(budget, 0.0, 1.0, xtol=1e-13)
    new_positions = total * remaining * target
    changes = np.abs(new_positions - positions) / total
    new_cash = total * remaining * max(0.0, 1.0 - target.sum())
    if not np.isclose(new_positions.sum() + new_cash + total * rate * changes.sum(), total,
                      rtol=1e-11, atol=0.0):
        raise RuntimeError("Open rebalance failed the self-financing check")
    return new_positions, new_cash, changes.sum(), np.count_nonzero(changes > 1e-10)


def simulate(overnight, intraday, targets, rate):
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    prior_total = cash
    rows = []
    for date, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True):
        positions *= gap
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = rebalance_open(positions, cash, targets[date], rate)
        positions *= session
        total = positions.sum() + cash
        rows.append((total / prior_total - 1.0, turnover, trades))
        prior_total = total
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def summarize(daily_results, cash_returns):
    returns = daily_results["return"]
    growth = (1 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    volatility = float(returns.std(ddof=1))
    excess = returns - cash_returns.loc[returns.index]
    excess_volatility = float(excess.std(ddof=1))
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(scale * volatility),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / peaks - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_config(config):
    dates, model, execution = config["dates"], config["model"], config["execution"]
    if not dates["warmup_start"] < dates["start"] < dates["is_end"] < dates["end"]:
        raise ValueError("Dates must define warmup, IS and OOS in chronological order")
    if (not config["universe"] or len(set(config["universe"])) != len(config["universe"])
            or config["cash_proxy"] in config["universe"]):
        raise ValueError("The risky universe requires distinct tickers apart from the cash proxy")
    if not config["factors"] or any(len(legs) not in (1, 2) for legs in config["factors"].values()):
        raise ValueError("Each factor requires a long ticker or a long/short ticker pair")
    if (execution["signal_lag_sessions"] < 1 or execution["cost_bps"] < 0
            or execution["slippage_bps"] < 0
            or (execution["cost_bps"] + execution["slippage_bps"])
            * max(1.0, config["robustness"]["is_cost_multiplier"]) >= 10_000):
        raise ValueError("Use a positive lag and a nonnegative combined cost below 100%")
    if (model["risk_aversion"] <= 1 or not 0 < model["max_risky_weight"] <= 1
            or not 0 < model["damping"] <= 1 or not 0 < model["transition_max_radius"] < 1
            or not 0 < model["covariance_shrinkage"] <= 1 or model["ridge"] <= 0
            or model["paths"] < 2 or model["paths"] % 2 or model["policy_updates"] < 1
            or min(model["factor_return_sessions"], model["simulation_months"],
                   model["simulation_step_sessions"]) < 1
            or model["anchors_per_group"] < 1 or min(model["broad_anchor_scale"], model["interpolation_bandwidth"]) <= 0):
        raise ValueError("Model parameters must support feasible CRRA policy iteration")
    robustness = config["robustness"]
    lookbacks = [model["lookback_sessions"], *robustness["is_lookback_sessions"]]
    risk_aversions = [model["risk_aversion"], *robustness["is_risk_aversion"]]
    if (len(set(lookbacks)) != len(lookbacks) or min(lookbacks) <= len(config["factors"])
            or len(set(risk_aversions)) != len(risk_aversions) or min(risk_aversions) <= 1
            or robustness["is_cost_multiplier"] <= 1):
        raise ValueError("Robustness checks need distinct model parameters and a higher cost")


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    validate_config(config)
    risky = config["universe"]
    cash_proxy, benchmark = config["cash_proxy"], config["benchmark"]
    symbols = [*risky, cash_proxy]
    factor_symbols = [ticker for legs in config["factors"].values() for ticker in legs]
    tickers = sorted(set([*symbols, benchmark, *factor_symbols]))
    market, fetched_at = load_market(tickers, config["dates"])
    overnight, intraday = price_relatives(market)
    daily_gross = overnight * intraday
    log_returns = np.log(daily_gross)
    states = factor_states(log_returns, config["factors"], config["model"]["factor_return_sessions"])
    excess_returns = log_returns[risky].sub(log_returns[cash_proxy], axis=0)
    dates = config["dates"]
    start, is_end, end = (pd.Timestamp(dates[key]) for key in ("start", "is_end", "end"))
    strategy_open = overnight.loc[start:end, symbols]
    strategy_close = intraday.loc[start:end, symbols]
    execution = config["execution"]
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    cash_returns = daily_gross[cash_proxy] - 1.0
    model_inputs = (states.index, states.to_numpy(), excess_returns.to_numpy())

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized Open/Close, ex-date distributions reinvested at open",
          flush=True)

    # Predeclared sensitivity runs end in IS. Neither their scores nor OOS
    # returns enter target construction for the default specification.
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 1
    robustness = config["robustness"]
    variants = [
        *((f"lookback_{value}", {"lookback_sessions": value})
          for value in robustness["is_lookback_sessions"]),
        *((f"risk_aversion_{value:g}", {"risk_aversion": value})
          for value in robustness["is_risk_aversion"]),
        ("myopic_without_hedge", {"policy_updates": 0}),
    ]
    is_open, is_close = strategy_open.loc[:is_end], strategy_close.loc[:is_end]
    for label, overrides in variants:
        variant = {**config, "model": {**config["model"], **overrides}}
        targets = build_targets(*model_inputs, variant, is_end)
        result = simulate(is_open, is_close, targets, rate)
        print(f"  {label}: {json.dumps(summarize(result, cash_returns))}", flush=True)
        trials += 1

    targets = build_targets(*model_inputs, config, end)
    high_cost = robustness["is_cost_multiplier"]
    is_targets = {date: target for date, target in targets.items() if date <= is_end}
    result = simulate(is_open, is_close, is_targets, rate * high_cost)
    print(f"  cost_and_slippage_x{high_cost:g}: {json.dumps(summarize(result, cash_returns))}", flush=True)
    trials += 1

    result = simulate(strategy_open, strategy_close, targets, rate)
    benchmark_open = overnight.loc[start:end, [benchmark]]
    benchmark_result = simulate(benchmark_open, intraday.loc[start:end, [benchmark]],
                                {result.index[0]: np.ones(1)}, rate)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": result.index[0].date().isoformat(),
                       "end": result.index[-1].date().isoformat()},
        "is": summarize(result.loc[:is_end], cash_returns),
        "oos": summarize(result.loc[result.index > is_end], cash_returns),
        "full": summarize(result, cash_returns),
        "benchmark": summarize(benchmark_result, cash_returns),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("The default path must contain fills in both IS and OOS")
    for period in ("is", "oos", "full", "benchmark"):
        label = benchmark if period == "benchmark" else period.upper()
        print(f"{label}: {json.dumps(results[period], allow_nan=False)}", flush=True)
    print("已回测")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(870)
    main()

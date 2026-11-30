"""C219, a discrete CRRA policy iteration for historical ETF research.

Paper: https://arxiv.org/abs/2608.17808
Authors' replication (read for method; no reuse license or copied code):
https://github.com/huhjeonggyu/self-consistent-adjoint-policy-iteration
Related PG-DPO implementation (method reference; no copied code):
https://github.com/huhjeonggyu/PGDPO
Cvxportfolio (GPL-3.0-or-later example; design reference, no copied code):
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/hello_world.py
https://pypi.org/project/cvxportfolio/
QuantConnect walk-forward example:
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/p0
"""

import hashlib
import json
import os
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def load_prices(config, tickers):
    start = pd.Timestamp(config["data_start"])
    end = pd.Timestamp(config["end"])
    cache_key = hashlib.sha256(
        json.dumps([tickers, str(start.date()), str(end.date()), "adjusted_oc_v1"]).encode()
    ).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    cache_file = CACHE / f"yahoo_{cache_key}.csv"
    columns = [f"{field}:{ticker}" for field in ("Open", "Close") for ticker in tickers]
    if cache_file.is_file():
        with cache_file.open() as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            prices = pd.read_csv(source, index_col=0, parse_dates=True, converters=dict.fromkeys(columns, float))
    else:
        with TemporaryDirectory(dir=CACHE) as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            downloaded = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=True, repair=False, progress=False,
                ignore_tz=True, threads=True, timeout=20,
            )
        prices = downloaded.reindex(
            columns=pd.MultiIndex.from_product([("Open", "Close"), tickers])
        ).copy()
        prices.columns = columns
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if prices.empty or list(prices.columns) != columns:
        raise RuntimeError("Yahoo data is empty or has unexpected columns")
    if (
        not prices.index.is_monotonic_increasing or not prices.index.is_unique
        or prices.index[0] < start or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] > end or prices.index[-1] < end - pd.Timedelta(days=7)
    ):
        raise RuntimeError("Yahoo data has unexpected dates")
    invalid = ~np.isfinite(prices) | (prices <= 0)
    if invalid.any().any():
        raise RuntimeError(f"Missing or invalid Yahoo bars: {invalid.sum()[invalid.any()].to_dict()}")

    if not cache_file.is_file():
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as target:
            temporary_file = Path(target.name)
            try:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                prices.to_csv(target, index_label="date")
                target.flush()
                os.replace(temporary_file, cache_file)
            finally:
                temporary_file.unlink(missing_ok=True)

    opens, closes = (prices[[f"{field}:{ticker}" for ticker in tickers]].set_axis(tickers, axis=1)
                      for field in ("Open", "Close"))
    return opens, closes, fetched_at


def ridge_fit(design, responses, strength):
    penalty = np.eye(design.shape[1]) * len(design) * strength
    penalty[0, 0] = 0
    return np.linalg.solve(design.T @ design + penalty, design.T @ responses)


def with_intercept(states):
    return np.column_stack([np.ones(len(states)), states])


def project_budget(weights):
    """Project rows onto nonnegative risky weights with sum at most one."""
    ordered = np.sort(weights, axis=-1)[..., ::-1]
    ranks = np.arange(1, weights.shape[-1] + 1)
    levels = (ordered.cumsum(axis=-1) - 1.0) / ranks
    cutoff = np.maximum(0.0, levels.max(axis=-1, keepdims=True))
    return np.maximum(0.0, weights - cutoff)


def rollout_weights(reward, curvature, solver_steps):
    """Batched projected gradient for feasible continuation controls."""
    scale = np.linalg.eigvalsh(curvature)[-1]
    previous = np.zeros_like(reward)
    point = previous
    for step in range(solver_steps):
        weights = project_budget(point + (reward - point @ curvature) / scale)
        point = weights + (step / (step + 3.0)) * (weights - previous)
        previous = weights
    return weights


def deployed_weights(reward, curvature):
    """Solve the constrained quadratic Hamiltonian at the observed state."""
    n_assets = len(reward)
    scale = max(np.linalg.eigvalsh(curvature)[-1], np.abs(reward).max())
    result = minimize(
        lambda w: (0.5 * w @ curvature @ w - reward @ w) / scale,
        np.full(n_assets, 0.5 / n_assets),
        jac=lambda w: (curvature @ w - reward) / scale,
        bounds=[(0.0, 1.0)] * n_assets,
        constraints={"type": "ineq", "fun": lambda w: 1.0 - w.sum(),
                     "jac": lambda w: -np.ones_like(w)},
        method="SLSQP", options={"ftol": 1e-11, "maxiter": 200},
    )
    risky = project_budget(result.x)
    residual = np.abs(project_budget(risky + (reward - curvature @ risky) / scale) - risky).max()
    if not np.isfinite(residual) or residual > 5e-6:
        risky = rollout_weights(reward, curvature, 512)
        residual = np.abs(project_budget(risky + (reward - curvature @ risky) / scale) - risky).max()
        if not np.isfinite(residual) or residual > 5e-6:
            raise RuntimeError(f"Portfolio optimization failed: {result.message}, residual {residual}")
    return np.r_[risky, max(0.0, 1.0 - risky.sum())]


def policy_at_close(relative_log_prices, factors, model):
    """Both inputs end at the signal close, including all regression outcomes."""
    horizon = model["forecast_sessions"]
    n_assets = relative_log_prices.shape[1]
    gamma = model["risk_aversion"]
    ridge = model["ridge"]

    training_factors = factors[:-horizon]
    factor_mean = training_factors.mean(axis=0)
    factor_scale = training_factors.std(axis=0)
    if (factor_scale <= 1e-12).any():
        raise RuntimeError("A training factor has no variation")
    states = (factors - factor_mean) / factor_scale
    past_states = states[:-horizon]
    design = with_intercept(past_states)
    log_returns = relative_log_prices[horizon:] - relative_log_prices[:-horizon]
    responses = np.column_stack([log_returns, states[horizon:]])
    coefficients = ridge_fit(design, responses, ridge)
    return_fit, state_fit = coefficients[:, :n_assets], coefficients[:, n_assets:]
    residuals = responses - design @ coefficients
    return_shocks, state_shocks = residuals[:, :n_assets], residuals[:, n_assets:]
    covariance = np.atleast_2d(np.cov(return_shocks, rowvar=False))
    cross_covariance = return_shocks.T @ state_shocks / (len(residuals) - 1)
    shrinkage = model["covariance_shrinkage"]
    curvature = gamma * ((1.0 - shrinkage) * covariance + shrinkage * np.diag(covariance.diagonal()))
    log_mean_shock = np.log(np.exp(return_shocks).mean(axis=0))

    # Learn the normalized continuation gradient under the currently deployed policy.
    field = np.zeros_like(state_fit)
    anchor_index = np.linspace(0, len(past_states) - 1, model["anchors"], dtype=int)
    anchors = past_states[anchor_index]
    anchor_design = with_intercept(anchors)
    draws = np.random.default_rng(model["seed"]).integers(
        len(residuals), size=(model["continuation_steps"], model["paths"])
    )
    power = 1.0 - gamma
    for _ in range(model["policy_iterations"]):
        state = np.broadcast_to(anchors[:, None, :], (len(anchors), model["paths"], states.shape[1]))
        log_growth = np.zeros(state.shape[:2])
        growth_gradient = np.zeros_like(state)
        state_jacobian = np.eye(states.shape[1])
        for path_draws in draws:
            log_mean_return = return_fit[0] + state @ return_fit[1:]
            continuation = field[0] + state @ field[1:]
            reward = np.expm1(log_mean_return + log_mean_shock) + continuation @ cross_covariance.T
            weights = rollout_weights(reward, curvature, model["rollout_solver_steps"])
            asset_gross = np.exp(log_mean_return + return_shocks[path_draws])
            gross = 1.0 + (weights * (asset_gross - 1.0)).sum(axis=-1)
            log_growth += np.log(gross)

            # Differentiate the realized gross return while freezing the simulated weights.
            return_gradient = (weights * asset_gross) @ return_fit[1:].T
            growth_gradient += (return_gradient @ state_jacobian.T) / gross[..., None]
            state = state_fit[0] + state @ state_fit[1:] + state_shocks[path_draws]
            state_jacobian = state_jacobian @ state_fit[1:]

        tilt_log = power * log_growth
        tilt = np.exp(tilt_log - tilt_log.max(axis=1, keepdims=True))
        targets = power * (tilt[..., None] * growth_gradient).sum(axis=1) / tilt.sum(axis=1)[:, None]
        updated_field = ridge_fit(anchor_design, targets, ridge)
        field += model["damping"] * (updated_field - field)

    current = np.r_[1.0, states[-1]]
    reward = np.expm1(current @ return_fit + log_mean_shock) + cross_covariance @ (current @ field)
    return deployed_weights(reward, curvature)


def make_targets(closes, config, model, start, end):
    universe = config["universe"]
    log_prices = np.log(closes)
    relative_prices = log_prices[universe].sub(log_prices[config["defensive_etf"]], axis=0)
    moves = log_prices.diff(model["factor_sessions"])
    factors = np.column_stack([moves[long] - moves[short] for long, short in config["factor_pairs"].values()])
    sessions = closes.loc[start:end].index
    months = sessions.to_period("M")
    first_sessions = sessions[~months.duplicated()]
    targets = {}
    lookback = model["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    for day in first_sessions:
        signal_index = closes.index.get_loc(day)
        execution_index = signal_index + lag
        if execution_index >= len(closes) or closes.index[execution_index] > sessions[-1]:
            continue
        if signal_index + 1 < lookback:
            raise RuntimeError(f"Insufficient forecast warm-up before {day.date()}")
        history = slice(signal_index + 1 - lookback, signal_index + 1)
        if not np.isfinite(factors[history]).all():
            raise RuntimeError(f"Insufficient factor warm-up before {day.date()}")
        execution_day = closes.index[execution_index]
        if execution_day <= day:
            raise RuntimeError("Target execution must follow the signal")
        targets[execution_day] = policy_at_close(relative_prices.iloc[history].to_numpy(), factors[history], model)
    return targets


def fill_at_open(positions, cash, opening, target, friction):
    """Find an affordable target using only the opening marks."""
    current = positions * opening
    before = cash + current.sum()
    weights = target / target.sum()
    low, high = 0.0, before
    # Self-financing value after paying both friction components on dollar turnover.
    for _ in range(52):
        value = (low + high) / 2.0
        gross_trade = np.abs(value * weights - current).sum()
        if value + friction * gross_trade <= before:
            low = value
        else:
            high = value
    desired = low * weights
    changes = desired - current
    traded = np.abs(changes).sum()
    remaining = before - desired.sum() - friction * traded
    if remaining < -1e-12 * before:
        raise RuntimeError("Opening fill requires borrowing")
    count = np.count_nonzero(np.abs(changes) > 1e-10 * before)
    return desired / opening, max(0.0, remaining), traded / before, count


def simulate(opens, closes, targets, friction):
    positions = np.zeros(len(closes.columns))
    cash = last_value = 1.0
    rows = []
    for day, opening, closing in zip(closes.index, opens.to_numpy(), closes.to_numpy(), strict=True):
        turnover = count = 0
        if day in targets:
            positions, cash, turnover, count = fill_at_open(positions, cash, opening, targets[day], friction)
        value = cash + positions @ closing
        if not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid simulated portfolio value on {day.date()}")
        rows.append((value / last_value - 1.0, turnover, count))
        last_value = value
    return pd.DataFrame(rows, index=closes.index, columns=["daily_return", "turnover", "trades"])


def metrics(daily_results, defensive_returns):
    returns = daily_results["daily_return"]
    excess = returns - defensive_returns.loc[returns.index]
    ann_scale = np.sqrt(SESSIONS_PER_YEAR)
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": returns.std() * ann_scale,
        "sharpe": float(returns.mean() * ann_scale / returns.std()) if returns.std() > 0 else None,
        "sharpe_excess": float(excess.mean() * ann_scale / excess.std()) if excess.std() > 0 else None,
        "max_drawdown": (wealth / np.maximum.accumulate(wealth) - 1.0).min(),
        "total_return": wealth[-1] - 1.0,
        "turnover": daily_results["turnover"].mean() * SESSIONS_PER_YEAR,
        "n_trades": int(daily_results["trades"].sum()),
    }


def split_metrics(daily_results, defensive_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], defensive_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], defensive_returns),
        "full": metrics(daily_results, defensive_returns),
    }


def main():
    with (ROOT / "config.yaml").open() as source:
        config = yaml.safe_load(source)
    start, is_end, end = (pd.Timestamp(config[key]) for key in ("start", "is_end", "end"))
    lag = config["signal_lag_sessions"]
    friction = (config["commission_bps"] + config["slippage_bps"]) / 10000.0
    default = config["model"]
    checks = config["robustness"]
    if not (pd.Timestamp(config["data_start"]) < start < is_end < end and lag >= 1):
        raise ValueError("Require ordered dates and a signal lag of at least one session")
    if not (0 <= friction < 1.0 and min(config["commission_bps"], config["slippage_bps"]) >= 0
            and checks["friction_multiplier"] > 1 and friction * checks["friction_multiplier"] < 1.0):
        raise ValueError("Invalid execution friction")
    if not (default["forecast_sessions"] > 0 and default["factor_sessions"] > 0
            and min([default["lookback_sessions"], *checks["lookback_sessions"]])
            >= default["forecast_sessions"] + default["anchors"]
            and default["risk_aversion"] > 1 and default["ridge"] > 0
            and 0 < default["covariance_shrinkage"] <= 1 and 0 < default["damping"] <= 1
            and min(default[key] for key in ("paths", "continuation_steps", "policy_iterations",
                                             "rollout_solver_steps", "anchors")) >= 1):
        raise ValueError("Invalid forecasting or policy settings")

    defensive = config["defensive_etf"]
    benchmark = config["benchmark"]
    assets = [*config["universe"], defensive]
    factor_tickers = {ticker for pair in config["factor_pairs"].values() for ticker in pair}
    tickers = sorted(set(assets + [benchmark]) | factor_tickers)
    opens, closes, fetched_at = load_prices(config, tickers)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close", flush=True)

    trading_opens = opens.loc[start:end, assets]
    trading_closes = closes.loc[start:end, assets]
    trading_dates = trading_closes.index
    first_day = trading_dates[0]
    defensive_returns = trading_closes[defensive].pct_change()
    defensive_returns.iloc[0] = trading_closes.loc[first_day, defensive] / trading_opens.loc[first_day, defensive] - 1

    # Run the sensitivity cases on an explicit prefix before evaluating the OOS path.
    is_closes = closes.loc[:is_end]
    is_opens = trading_opens.loc[:is_end]
    is_trading_closes = trading_closes.loc[:is_end]
    base_is_targets = make_targets(is_closes, config, default, start, is_end)
    cases = [(f"lookback_{window}", {"lookback_sessions": window}, friction)
             for window in checks["lookback_sessions"]]
    cases += [("myopic_no_continuation", {"policy_iterations": 0}, friction),
              ("higher_friction", {}, friction * checks["friction_multiplier"])]
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 1
    for name, changes, trial_friction in cases:
        trial_targets = make_targets(is_closes, config, {**default, **changes}, start, is_end) if changes else base_is_targets
        trial = simulate(is_opens, is_trading_closes, trial_targets, trial_friction)
        print(f"  {name}: {json.dumps(metrics(trial, defensive_returns), allow_nan=False)}", flush=True)
        trials += 1

    full_targets = make_targets(closes, config, default, start, end)
    if list(base_is_targets) != [day for day in full_targets if day <= is_end] or any(
        not np.array_equal(target, full_targets[day]) for day, target in base_is_targets.items()
    ):
        raise RuntimeError("IS target reconstruction changed when later data was appended")
    daily_results = simulate(trading_opens, trading_closes, full_targets, friction)
    bench = simulate(opens.loc[start:end, [benchmark]], closes.loc[start:end, [benchmark]],
                     {first_day: np.ones(1)}, friction)
    performance = split_metrics(daily_results, defensive_returns, is_end)
    benchmark_performance = split_metrics(bench, defensive_returns, is_end)
    if not all(performance[period]["n_trades"] > 0 for period in ("is", "oos")):
        raise RuntimeError("The strategy must execute fills in both reporting periods")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: prior-close windows, later opening fills, market-close ETF factors, "
          "consistent adjusted prices, and identical IS targets with or without OOS data")
    for period, period_metrics in performance.items():
        print(f"{period.upper()}: {json.dumps(period_metrics, allow_nan=False)}")
    print(f"BENCHMARK ({benchmark}): {json.dumps(benchmark_performance, allow_nan=False)}")
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": str(first_day.date()), "end": str(trading_dates[-1].date()),
                       "is_end": str(is_trading_closes.index[-1].date()),
                       "oos_start": str(trading_dates[trading_dates > is_end][0].date())},
        **performance,
        "benchmark": {"ticker": benchmark, **benchmark_performance["full"], **benchmark_performance},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(840)
    main()
    signal.alarm(0)

"""Rolling normal mean-variance mixture allocation with a robust CPT objective.

Paper: https://arxiv.org/abs/2607.18813
Research references, independently implemented here:
  https://github.com/cvxgrp/cptopt (Apache 2.0 declared in setup.cfg)
  https://github.com/cran/ghyp (GPL-2 or later, https://cran.r-project.org/package=ghyp)
Historical sector universe: https://www.sec.gov/Archives/edgar/data/1064641/000119312513026152/d459553d485bpos.htm
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import signal
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar, nnls
from scipy.special import logsumexp, ndtri
from scipy.stats import qmc
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request = json.dumps([symbols, start, end, "split-adjusted-ohlc-actions-v1"])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{key}.csv.gz"
    if snapshot.is_file():
        with gzip.open(snapshot, "rt", encoding="utf-8") as stream:
            fetched_at = json.loads(stream.readline())["fetched_at"]
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, float_precision="round_trip")
        prices.index = pd.to_datetime(prices.index)
        return prices, fetched_at

    with TemporaryDirectory(dir=cache_dir) as request_cache:
        yf.set_tz_cache_location(request_cache)
        prices = yf.download(
            symbols, start=start, end=end, auto_adjust=False, actions=True,
            ignore_tz=True, threads=True, progress=False, timeout=15,
        )
    required_fields = ["Open", "Close", "Dividends"]
    if prices.empty or not set(required_fields).issubset(prices.columns.get_level_values(0)):
        raise RuntimeError("Yahoo Finance did not provide the requested prices and distributions")

    frames = {field: prices[field].reindex(columns=symbols) for field in required_fields}
    # Yahoo supplies zero for observed sessions without dividends. Missing prices or
    # dividend observations across the requested symbols make the snapshot incomplete.
    gains = prices.get("Capital Gains", pd.DataFrame(index=prices.index))
    frames["Distribution"] = frames.pop("Dividends") + gains.reindex(columns=symbols).fillna(0.0)
    prices = pd.concat(frames, axis=1).sort_index()
    if (not prices.index.is_unique or not np.isfinite(prices.to_numpy()).all()
            or (prices[["Open", "Close"]] <= 0).any().any()):
        raise RuntimeError("Incomplete Yahoo price panel. Retry to obtain the full fixed universe.")
    if (not pd.Timestamp(start) <= prices.index[0] <= pd.Timestamp(start) + pd.Timedelta(days=7)
            or not pd.Timestamp(end) - pd.Timedelta(days=7) <= prices.index[-1] < pd.Timestamp(end)):
        raise RuntimeError("Yahoo price panel does not cover the requested date range")

    fetched_at = datetime.now(timezone.utc).isoformat()
    with NamedTemporaryFile(dir=cache_dir, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as stream:
            stream.write(json.dumps({"fetched_at": fetched_at}) + "\n")
            prices.to_csv(stream)
        temp_path.replace(snapshot)
    finally:
        temp_path.unlink(missing_ok=True)
    return prices, fetched_at


@dataclass
class FittedMixture:
    location: np.ndarray
    skew: np.ndarray
    scatter: np.ndarray
    log_weights: np.ndarray
    reached_iteration_limit: bool = False


def mixing_log_weights(law, log_scale, scales, log_variance):
    """Log-space quadrature for continuous priors with mean one and common variance units."""
    variance = np.exp(log_variance)
    if law == "gamma":
        # Gamma(shape=1/v, rate=1/v), with the log-grid Jacobian.
        log_mass = (log_scale - scales) / variance
    elif law == "inverse_gamma":
        shape = 2.0 + 1.0 / variance
        log_mass = -shape * log_scale - (shape - 1.0) / scales
    else:
        log_var = np.log1p(variance)
        log_mass = -0.5 * (log_scale + 0.5 * log_var) ** 2 / log_var
    return log_mass - np.logaddexp.reduce(log_mass)


def mixture_log_joint(returns, fit, scales, log_scale):
    """Joint log density of each daily vector and each latent-scale node."""
    centered = returns - fit.location
    precision = np.linalg.inv(fit.scatter)
    distance = np.sum((centered @ precision) * centered, axis=1)
    cross = centered @ precision @ fit.skew
    skew_distance = fit.skew @ precision @ fit.skew
    mahalanobis = distance[:, None] / scales - 2.0 * cross[:, None] + scales * skew_distance
    log_det = np.linalg.slogdet(fit.scatter)[1]
    normalizer = log_det + returns.shape[1] * (np.log(2.0 * np.pi) + log_scale)
    return fit.log_weights - 0.5 * (mahalanobis + normalizer)


def fit_mixture(returns, law, scales, log_scale, model):
    """EM for the discretized parametric mixture; the node masses remain tied to one shape."""
    mean = returns.mean(axis=0)
    covariance = np.cov(returns, rowvar=False, ddof=0)
    ridge = np.eye(len(mean)) * np.trace(covariance) / len(mean) * 1e-6
    bounds = np.log(model["mixing_variance_bounds"])
    log_variance = bounds.mean()
    fit = FittedMixture(
        mean, np.zeros_like(mean), covariance + ridge,
        mixing_log_weights(law, log_scale, scales, log_variance),
    )
    previous_score = -np.inf
    for _ in range(model["em_iterations"]):
        log_joint = mixture_log_joint(returns, fit, scales, log_scale)
        peak = log_joint.max(axis=1, keepdims=True)
        component_mass = np.exp(log_joint - peak)
        normalizer = component_mass.sum(axis=1, keepdims=True)
        score = (peak + np.log(normalizer)).mean()
        if abs(score - previous_score) < model["em_tolerance"]:
            return fit
        previous_score = score

        posterior = component_mass / normalizer
        inverse_scale = posterior @ (1.0 / scales)
        node_mass = posterior.mean(axis=0)
        mean_scale = node_mass @ scales
        # The conditional mean is an intercept plus a scale loading. The
        # conditional covariance is proportional to scale, so use 1/Z weights.
        design = np.array([[inverse_scale.mean(), 1.0], [1.0, mean_scale]])
        response = np.stack((inverse_scale @ returns / len(returns), mean))
        location, skew = np.linalg.solve(design, response)
        residual = returns - location
        cross = np.outer(mean - location, skew)
        scatter = (residual.T @ (residual * inverse_scale[:, None]) / len(returns)
                   - cross - cross.T + mean_scale * np.outer(skew, skew))
        scatter = 0.5 * (scatter + scatter.T) + ridge

        shape_result = minimize_scalar(
            lambda shape: -(node_mass @ mixing_log_weights(law, log_scale, scales, shape)),
            method="bounded", bounds=bounds, options={"xatol": 1e-5},
        )
        if not shape_result.success:
            raise RuntimeError(f"Mixing shape fit failed for {law}")
        fit = FittedMixture(
            location, skew, scatter, mixing_log_weights(law, log_scale, scales, shape_result.x),
        )

    fit.reached_iteration_limit = True
    return fit


def recent_validation_models(scores, bootstrap_indices, confidence):
    best = np.argmax(scores.mean(axis=0))
    gaps = scores[:, [best]] - scores
    differences = gaps[bootstrap_indices].mean(axis=1)
    tail = (1.0 - confidence) / 2.0
    low, high = np.quantile(differences, [tail, 1.0 - tail], axis=0)
    return (low <= 0.0) & (high >= 0.0)


def risky_direction(training, bil_rate, shrinkage):
    covariance = np.cov(training, rowvar=False)
    scatter = (1.0 - shrinkage) * covariance + shrinkage * np.diag(covariance.diagonal())
    chol = np.linalg.cholesky(scatter)
    # Solve min 1/2 u' S u - (mean - rf)' u, u >= 0, then normalize the ray.
    direction, _ = nnls(chol.T, np.linalg.solve(chol, training.mean(axis=0) - bil_rate))
    total = direction.sum()
    if total == 0.0:
        return np.full(training.shape[1], 1.0 / training.shape[1])
    return direction / total


def decision_weights(probabilities, delta):
    left = probabilities ** delta
    right = (1.0 - probabilities) ** delta
    return np.diff(left / (left + right) ** (1.0 / delta))


class RollingAllocation:
    def __init__(self, model, cpt):
        self.model = model
        self.cpt = cpt
        self.training_size = int(model["lookback_sessions"] * model["training_fraction"])
        self.log_scale = np.linspace(
            -model["mixing_log_scale_bound"], model["mixing_log_scale_bound"], model["mixing_nodes"],
        )
        self.scales = np.exp(self.log_scale)
        self.exposures = np.linspace(0, 1, model["exposure_grid_points"])
        self.reference = np.expm1(np.log1p(cpt["annual_reference"]) / SESSIONS_PER_YEAR)

        validation_size = model["lookback_sessions"] - self.training_size
        block_size = model["validation_block_sessions"]
        block_count = (validation_size + block_size - 1) // block_size
        rng = np.random.default_rng(model["seed"])
        starts = rng.integers(validation_size, size=(model["validation_bootstrap_draws"], block_count, 1))
        blocks = (starts + np.arange(block_size)) % validation_size
        self.bootstrap_indices = blocks.reshape(len(starts), -1)[:, :validation_size]

        draws = qmc.Sobol(d=2, scramble=True, seed=model["seed"]).random_base2(model["sobol_power"])
        self.scale_quantiles = draws[:, 0]
        self.normal_draws = ndtri(draws[:, 1])
        probabilities = np.linspace(0, 1, len(draws) + 1)
        self.gain_weights = decision_weights(probabilities, cpt["delta_gain"])[::-1]
        self.loss_weights = decision_weights(probabilities, cpt["delta_loss"])

    def cpt_curve(self, fit, direction, bil_rate):
        cdf = np.cumsum(np.exp(fit.log_weights))
        cdf[-1] = 1.0
        scale = self.scales[np.searchsorted(cdf, self.scale_quantiles, side="right")]
        variance = direction @ fit.scatter @ direction
        excess = (direction @ fit.location - bil_rate + scale * (direction @ fit.skew)
                  + np.sqrt(scale * variance) * self.normal_draws)
        # Exposure is nonnegative, so ranks of projected returns stay fixed.
        outcomes = (bil_rate - self.reference) + self.exposures[:, None] * np.sort(excess)
        gain = np.maximum(outcomes, 0.0) ** self.cpt["alpha_gain"]
        loss = np.maximum(-outcomes, 0.0) ** self.cpt["alpha_loss"]
        return gain @ self.gain_weights - self.cpt["loss_aversion"] * (loss @ self.loss_weights)

    def target(self, history):
        risky_returns = history[:, :-1]
        training = risky_returns[:self.training_size]
        validation = risky_returns[self.training_size:]
        bil_rate = history[-self.model["bil_rate_lookback"]:, -1].mean()
        direction = risky_direction(training, bil_rate, self.model["covariance_shrinkage"])
        fits = [fit_mixture(training, law, self.scales, self.log_scale, self.model)
                for law in self.model["mixing_laws"]]
        scores = np.column_stack([
            logsumexp(mixture_log_joint(validation, fit, self.scales, self.log_scale), axis=1)
            for fit in fits
        ])
        retained = recent_validation_models(scores, self.bootstrap_indices, self.model["validation_confidence"])
        curves = [self.cpt_curve(fit, direction, bil_rate)
                  for fit, keep in zip(fits, retained) if keep]
        exposure = self.exposures[np.argmax(np.min(curves, axis=0))]
        weights = np.r_[exposure * direction, 1.0 - exposure]
        return weights, int(retained.sum()), sum(fit.reached_iteration_limit for fit in fits)


def build_targets(returns, start, stop, allocation, lag):
    days = returns.index
    month_ends = np.flatnonzero(days.month[:-1] != days.month[1:])
    targets = {}
    fit_sizes = []
    iteration_limits = 0
    lookback = allocation.model["lookback_sessions"]
    for signal_index in month_ends:
        fill_index = signal_index + lag
        if fill_index >= len(days) or not start <= days[fill_index] < stop:
            continue
        if signal_index + 1 < lookback:
            raise ValueError("Price history does not cover the rolling lookback before the first fill")
        history = returns.iloc[signal_index + 1 - lookback:signal_index + 1].to_numpy()
        target, retained, at_limit = allocation.target(history)
        targets[days[fill_index]] = target
        fit_sizes.append(retained)
        iteration_limits += at_limit
    return targets, fit_sizes, iteration_limits


def rebalance(open_values, cash, weights, rate):
    opening_value = open_values.sum() + cash
    # Solve post-fee value + proportional cost of the opening fills = opening value.
    low, high = 0.0, opening_value
    for _ in range(48):
        value = 0.5 * (low + high)
        traded = np.abs(value * weights - open_values).sum()
        if value + rate * traded > opening_value:
            high = value
        else:
            low = value
    target_values = low * weights
    fills = target_values - open_values
    gross_traded = np.abs(fills).sum()
    cash_left = opening_value - target_values.sum() - rate * gross_traded
    if cash_left < -1e-12 * opening_value:
        raise RuntimeError("Opening fills and charges exceed available cash")
    return target_values, max(cash_left, 0.0), np.abs(fills) > 1e-10 * opening_value, gross_traded / opening_value


def simulate(prices, symbols, targets, execution, risky_assets):
    opens = prices["Open"][symbols].to_numpy()
    closes = prices["Close"][symbols].to_numpy()
    distributions = prices["Distribution"][symbols].to_numpy()
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    positions = np.zeros(len(symbols))
    cash = previous_value = 1.0
    daily = []

    for day, open_row, close_row, distribution in zip(prices.index, opens, closes, distributions):
        # Only positions carried across the preceding close earn the distribution.
        # Credit it at this close, so it cannot finance this day's opening fill.
        credit = positions @ distribution
        turnover = trades = risky_trades = 0
        if day in targets:
            values, cash, filled, turnover = rebalance(positions * open_row, cash, targets[day], rate)
            positions = values / open_row
            trades = int(np.count_nonzero(filled))
            risky_trades = int(np.count_nonzero(filled[:risky_assets]))
        cash += credit
        marked = positions @ close_row + cash
        if marked <= 0.0 or cash < 0.0:
            raise RuntimeError(f"Invalid end-of-session value on {day:%Y-%m-%d}")
        daily.append((marked / previous_value - 1.0, turnover, trades, risky_trades))
        previous_value = marked

    return pd.DataFrame(daily, index=prices.index, columns=["return", "turnover", "trades", "risky_trades"])


def metrics(daily, bil_returns):
    returns = daily["return"].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    volatility = returns.std(ddof=1)
    excess = returns - bil_returns.loc[daily.index].to_numpy()
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def periods(daily, bil_returns, oos_start):
    return {
        "is": metrics(daily.loc[daily.index < oos_start], bil_returns),
        "oos": metrics(daily.loc[daily.index >= oos_start], bil_returns),
        "full": metrics(daily, bil_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates, model, cpt = (config[key] for key in ("dates", "model", "cpt"))
    execution, robustness = config["execution"], config["robustness"]
    universe = config["universe"]
    bil, market = config["defensive_etf"], config["benchmark"]
    assets = [*universe, bil]
    lag = execution["signal_lag_sessions"]
    high_cost = dict(execution, cost_bps=robustness["high_cost_bps"],
                     slippage_bps=robustness["high_slippage_bps"])
    start, oos_start, end = (pd.Timestamp(dates[key]) for key in ("evaluation_start", "oos_start", "end_exclusive"))
    lookbacks = [model["lookback_sessions"], *robustness["lookback_sessions"]]
    if type(lag) is not int or lag < 1:
        raise ValueError("signal_lag_sessions must be a positive integer")
    if (len(set([*assets, market])) != len(assets) + 1 or not pd.Timestamp(dates["history_start"]) < start < oos_start < end
            or set(model["mixing_laws"]) != {"gamma", "inverse_gamma", "lognormal"}
            or len(model["mixing_laws"]) != 3):
        raise ValueError("Use distinct symbols, increasing dates and one of each supported mixing law")
    if (len(set(lookbacks)) != len(lookbacks) or high_cost == execution
            or not 0 < model["training_fraction"] < 1 or not 0 < model["covariance_shrinkage"] <= 1
            or model["exposure_grid_points"] < 2 or not 0.278 <= min(cpt["delta_gain"], cpt["delta_loss"])):
        raise ValueError("Invalid allocation settings or duplicate robustness cases")
    for lookback in lookbacks:
        training_size = int(lookback * model["training_fraction"])
        if (lookback < model["bil_rate_lookback"] or training_size <= len(universe)
                or lookback - training_size < model["validation_block_sessions"]):
            raise ValueError("Each lookback must cover the fit, validation and BIL rate windows")
    for pricing in (execution, high_cost):
        if (min(pricing["cost_bps"], pricing["slippage_bps"]) < 0
                or pricing["cost_bps"] + pricing["slippage_bps"] >= 10_000):
            raise ValueError("Cost and slippage must be nonnegative with a sum below 10,000 bps")

    prices, fetched_at = load_prices([*assets, market], dates["history_start"], dates["end_exclusive"])
    returns = ((prices["Close"] + prices["Distribution"]) / prices["Close"].shift() - 1.0).iloc[1:]
    returns = returns[assets]
    evaluation = prices.loc[prices.index >= start]
    first_day = evaluation.index[0]
    bil_returns = returns[bil].copy()
    bil_returns.loc[first_day] = prices.loc[first_day, ("Close", bil)] / prices.loc[first_day, ("Open", bil)] - 1.0
    is_prices = evaluation.loc[evaluation.index < oos_start]
    if len(is_prices) < 2 or len(evaluation) - len(is_prices) < 2:
        raise ValueError("IS and OOS must each contain at least two evaluation sessions")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-restated Open/Close, explicit ex-date distributions; auto_adjust=False")
    print(f"EXECUTION: close signal, open fill +{lag} session(s); {execution['cost_bps']:g} bps cost + "
          f"{execution['slippage_bps']:g} bps slippage per side; excess Sharpe versus {bil}")
    print("ROBUSTNESS (IS only; fixed official parameters)")
    allocation = RollingAllocation(model, cpt)
    is_returns = returns.loc[returns.index < oos_start]
    is_targets, is_sizes, is_limits = build_targets(is_returns, start, oos_start, allocation, lag)
    trials = 1
    for lookback in robustness["lookback_sessions"]:
        alternative = RollingAllocation(dict(model, lookback_sessions=lookback), cpt)
        targets, _, _ = build_targets(is_returns, start, oos_start, alternative, lag)
        daily = simulate(is_prices, assets, targets, execution, len(universe))
        trials += 1
        print(f"  lookback={lookback} | {json.dumps(metrics(daily, bil_returns), allow_nan=False)}")
    cost_daily = simulate(is_prices, assets, is_targets, high_cost, len(universe))
    trials += 1
    print(f"  cost={high_cost['cost_bps']:g} bps, slippage={high_cost['slippage_bps']:g} bps | "
          f"{json.dumps(metrics(cost_daily, bil_returns), allow_nan=False)}")

    oos_targets, oos_sizes, oos_limits = build_targets(returns, oos_start, end, allocation, lag)
    official = simulate(evaluation, assets, is_targets | oos_targets, execution, len(universe))
    benchmark = simulate(evaluation, [market], {first_day: np.ones(1)}, execution, 0)
    official_metrics = periods(official, bil_returns, oos_start)
    benchmark_metrics = periods(benchmark, bil_returns, oos_start)
    data_range = f"{first_day:%Y-%m-%d} to {evaluation.index[-1]:%Y-%m-%d}"
    benchmark_name = f"{market} buy and hold"
    fit_sizes = is_sizes + oos_sizes
    if not fit_sizes or official["risky_trades"].sum() == 0:
        raise RuntimeError("The official run must include at least one sector ETF fill")
    print(f"OFFICIAL 已回测 | {data_range} | OOS from {oos_start:%Y-%m-%d}")
    print(f"MODEL_DIAGNOSTICS: {len(fit_sizes)} signals; retained laws min/median/max "
          f"{min(fit_sizes)}/{np.median(fit_sizes):g}/{max(fit_sizes)}; "
          f"EM iteration limits {is_limits + oos_limits}/{len(fit_sizes) * len(model['mixing_laws'])}; "
          f"sector ETF fills {official['risky_trades'].sum()}")
    for name in official_metrics:
        print(f"  {name.upper()} strategy | {json.dumps(official_metrics[name], allow_nan=False)}")
        print(f"  {name.upper()} {benchmark_name} | {json.dumps(benchmark_metrics[name], allow_nan=False)}")
    print("LOOK_AHEAD_CHECK: month-end information stops at signal close; fill shares use later open; "
          "no external releases; split-restated prices and ex-date accruals to prior positions; "
          "robustness ends in IS and the official OOS rolls forward with fixed settings")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {"strategy": config["strategy"], "data_range": data_range, **official_metrics,
              "benchmark": {"name": benchmark_name, **benchmark_metrics}}
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()

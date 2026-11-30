"""Research backtest of a rolling HAR-VAR and Student-t Black-Litterman allocation."""

import hashlib
import json
import signal
import sys
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.linalg import cholesky, solve, solve_triangular
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
TRADE_THRESHOLD = 1e-8


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    har_horizons: tuple[int, ...]
    half_life_sessions: float
    var_ridge: float
    student_df: float
    student_fit_steps: int
    scatter_shrink: float
    prior_tau: float
    view_uncertainty_scale: float
    risk_aversion: float
    max_weight: float

    def validate(self, asset_count):
        max_horizon = max(self.har_horizons, default=0)
        if not 0 < max_horizon < self.lookback_sessions or min(self.har_horizons) < 1:
            raise ValueError("HAR horizons must be positive and shorter than the lookback")
        if self.student_df <= 2 or self.student_fit_steps < 1:
            raise ValueError("Student-t degrees of freedom must exceed two and fit steps must be positive")
        positive = (self.half_life_sessions, self.var_ridge, self.prior_tau,
                    self.view_uncertainty_scale, self.risk_aversion)
        if not all(np.isfinite(value) and value > 0 for value in positive):
            raise ValueError("Decay, ridge, view scale, tau, and risk aversion must be positive")
        if not 0 < self.scatter_shrink <= 1 or not 1 / asset_count <= self.max_weight <= 1:
            raise ValueError("Scatter shrinkage and the weight cap must be feasible")


def validate_prices(prices, tickers, history_start, end):
    prices = prices.reindex(columns=tickers).sort_index()
    if not isinstance(prices.index, pd.DatetimeIndex) or prices.index.has_duplicates:
        raise ValueError("Prices need unique daily session dates")
    prices = prices.loc[history_start:end]
    if (prices.empty or prices.index[0] > history_start + pd.Timedelta(days=7)
            or prices.index[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance data does not cover the requested date range")
    invalid = ~np.isfinite(prices) | (prices <= 0)
    if invalid.any().any():
        details = ", ".join(f"{symbol}={count}" for symbol, count in invalid.sum().items() if count)
        raise ValueError(f"Missing or invalid adjusted closes by symbol: {details}")
    return prices


def load_prices(tickers, history_start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request = json.dumps(["adjusted_close_v1", tickers, str(history_start.date()), str(end.date())])
    cache_path = cache_dir / f"yahoo_close_{hashlib.sha256(request.encode()).hexdigest()[:20]}.csv"
    if cache_path.exists():
        try:
            with cache_path.open(encoding="utf-8") as source:
                fetched_at = datetime.fromisoformat(source.readline().strip())
                prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
            if fetched_at.tzinfo is None:
                raise ValueError("Cached fetch timestamp needs a time zone")
            return validate_prices(prices, tickers, history_start, end), fetched_at
        except (OSError, ValueError) as exc:
            print(f"Refreshing unreadable price cache: {exc}", file=sys.stderr)

    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        for attempt in range(2):
            frame = yf.download(
                tickers, start=history_start.date(), end=(end + pd.Timedelta(days=1)).date(),
                auto_adjust=True, group_by="column", multi_level_index=True,
                ignore_tz=True, timeout=12, threads=6, progress=False,
            )
            try:
                prices = validate_prices(frame["Close"], tickers, history_start, end)
                break
            except (KeyError, ValueError) as exc:
                if attempt == 1:
                    raise RuntimeError(f"Could not obtain a complete yfinance price panel: {exc}") from exc
                print(f"Retrying yfinance download: {exc}", file=sys.stderr)

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as staging:
        staged_path = Path(staging.name)
        try:
            staging.write(fetched_at.isoformat() + "\n")
            prices.to_csv(staging, index_label="Date", float_format="%.17g")
            staging.close()
            staged_path.replace(cache_path)
        finally:
            staged_path.unlink(missing_ok=True)
    # Parse fresh and cached data identically down to the last stored digit.
    with cache_path.open(encoding="utf-8") as source:
        fetched_at = datetime.fromisoformat(source.readline().strip())
        prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
    return prices, fetched_at


def shrunk_scatter(residuals, weights, shrinkage):
    scatter = residuals.T @ (weights[:, None] * residuals)
    diagonal = np.maximum(np.diag(scatter), 1e-12)
    return (1 - shrinkage) * scatter + shrinkage * np.diag(diagonal)


def student_prior(sample, weights, model):
    center = weights @ sample
    scatter = shrunk_scatter(sample - center, weights, model.scatter_shrink)
    scatter *= (model.student_df - 2) / model.student_df
    for _ in range(model.student_fit_steps):
        residuals = sample - center
        factor = cholesky(scatter, lower=True, check_finite=False)
        whitened = solve_triangular(factor, residuals.T, lower=True, check_finite=False)
        distance_squared = np.sum(whitened**2, axis=0)
        latent_precision = (model.student_df + sample.shape[1]) / (model.student_df + distance_squared)
        robust_weights = weights * latent_precision
        center = (robust_weights @ sample) / robust_weights.sum()
        scatter = shrunk_scatter(sample - center, robust_weights, model.scatter_shrink)
    return center, scatter


def var_views(sample, predictors, current_predictors, weights, model):
    center = weights @ predictors
    centered = predictors - center
    scale = np.sqrt(np.maximum(weights @ (centered**2), 1e-12))
    design = centered / scale
    target_center = weights @ sample
    target = sample - target_center
    weighted_design = design.T * weights
    gram = weighted_design @ design + model.var_ridge * np.eye(design.shape[1])
    coefficients = solve(gram, weighted_design @ target, assume_a="pos", check_finite=False)
    forecast = target_center + ((current_predictors - center) / scale) @ coefficients
    residuals = target - design @ coefficients
    residual_variance = np.maximum(weights @ (residuals**2), 1e-12)
    residual_scale = residual_variance * (model.student_df - 2) / model.student_df
    return forecast, np.diag(model.view_uncertainty_scale * residual_scale)


def student_posterior(center, scatter, views, view_scatter, model):
    # Shared inverse-gamma scale for the latent mean, view error, and return error.
    # Conditioning the joint t on absolute views updates both its center and scale.
    mean_scatter = model.prior_tau * scatter
    marginal_view_scatter = mean_scatter + view_scatter
    surprise = views - center
    solved = solve(marginal_view_scatter, np.column_stack((surprise, mean_scatter)),
                   assume_a="pos", check_finite=False)
    posterior_center = center + mean_scatter @ solved[:, 0]
    base_scatter = scatter + mean_scatter - mean_scatter @ solved[:, 1:]
    posterior_df = model.student_df + len(views)
    squared_distance = max(0.0, surprise @ solved[:, 0])
    covariance = (model.student_df + squared_distance) / (posterior_df - 2) * base_scatter
    return posterior_center, (covariance + covariance.T) / 2


def allocation(expected_returns, covariance, model):
    asset_count = len(expected_returns)
    if np.isclose(model.max_weight * asset_count, 1.0, rtol=0, atol=1e-12):
        return np.full(asset_count, 1 / asset_count)

    # Common scaling improves convergence without changing the optimal weights.
    scale = np.mean(np.diag(covariance))
    risk = model.risk_aversion * covariance / scale
    reward = expected_returns / scale

    def objective(weights):
        risk_gradient = risk @ weights
        return weights @ (0.5 * risk_gradient - reward), risk_gradient - reward

    fit = minimize(
        objective, np.full(asset_count, 1 / asset_count), jac=True, method="SLSQP",
        bounds=[(0.0, model.max_weight)] * asset_count,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not fit.success or abs(fit.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Long-only allocation failed: {fit.message}")
    weights = np.clip(fit.x, 0.0, model.max_weight)
    return weights / weights.sum()


def build_targets(excess_returns, evaluation_start, lag, model):
    dates = excess_returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    predictors = np.column_stack([
        excess_returns.rolling(horizon).mean().to_numpy() for horizon in model.har_horizons
    ])
    values = excess_returns.to_numpy()
    lookback = model.lookback_sessions
    weights = np.exp2(np.arange(1 - lookback, 1) / model.half_life_sessions)
    weights /= weights.sum()

    targets = {}
    for signal_index in month_ends:
        fill_index = signal_index + lag
        if fill_index >= len(dates) or dates[fill_index] < evaluation_start:
            continue
        first_predictor = signal_index - lookback
        if first_predictor < max(model.har_horizons) - 1:
            raise ValueError(f"Insufficient history for signal on {dates[signal_index].date()}")
        sample = values[first_predictor + 1:signal_index + 1]
        center, scatter = student_prior(sample, weights, model)
        views, view_scatter = var_views(sample, predictors[first_predictor:signal_index],
                                        predictors[signal_index], weights, model)
        expected, covariance = student_posterior(center, scatter, views, view_scatter, model)
        targets[dates[fill_index]] = allocation(expected, covariance, model)
    if not targets:
        raise ValueError("There are no scheduled fills during the evaluation period")
    return targets


def simulate(asset_returns, targets, cost_rate):
    positions = np.zeros(asset_returns.shape[1])
    rows = []
    for date, returns in zip(asset_returns.index, asset_returns.to_numpy()):
        gross = positions @ returns
        positions = positions * (1 + returns) / (1 + gross)
        after_cost = 1.0
        turnover = 0.0
        n_trades = 0
        if date in targets:
            target = targets[date]

            # Size each fill from post-fee equity and charge both buys and sells.
            def funding_gap(remaining):
                return remaining + cost_rate * np.abs(remaining * target - positions).sum() - 1

            after_cost = brentq(funding_gap, 0, 1, xtol=1e-14)
            fills = np.abs(after_cost * target - positions)
            turnover = fills.sum()
            n_trades = np.count_nonzero(fills > TRADE_THRESHOLD)
            positions = target
        rows.append(((1 + gross) * after_cost - 1, turnover, n_trades))
    return pd.DataFrame(rows, index=asset_returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    before_split = daily_results.index <= is_end
    return {
        "is": metrics(daily_results[before_split], risk_free),
        "oos": metrics(daily_results[~before_split], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    assets, benchmark, proxy = config["universe"], config["benchmark"], config["risk_free_proxy"]
    symbols = [*assets, benchmark, proxy]
    if not assets or len(set(symbols)) != len(symbols) or not all(
        ticker.isascii() and ticker.isalpha() and ticker.isupper() for ticker in symbols
    ):
        raise ValueError("Use distinct US stock and ETF symbols for the universe and references")

    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    history_start, evaluation_start = dates["history_start"], dates["evaluation_start"]
    is_end, evaluation_end = dates["is_end"], dates["evaluation_end"]
    if not history_start < evaluation_start < is_end < evaluation_end:
        raise ValueError("Dates must be ordered as history start, evaluation start, IS end, evaluation end")

    execution = config["execution"]
    lag, fee_bps, slippage_bps = execution["signal_lag_sessions"], execution["cost_bps"], execution["slippage_bps"]
    if type(lag) is not int or lag < 1 or min(fee_bps, slippage_bps) < 0:
        raise ValueError("Execution requires an integer lag of at least one session and nonnegative costs")
    cost_bps = fee_bps + slippage_bps
    model = Model(**config["model"])
    model = replace(model, har_horizons=tuple(model.har_horizons))
    robustness = config["robustness"]
    variants = {
        f"{parameter}={value:g}": (replace(model, **{parameter: value}), cost_bps)
        for parameter in ("lookback_sessions", "prior_tau") for value in robustness[parameter]
    }
    higher_cost = cost_bps + robustness["extra_cost_bps"]
    variants[f"cost_bps={fee_bps + robustness['extra_cost_bps']:g} plus {slippage_bps:g} bps slippage"] = (
        model, higher_cost,
    )
    if not 0 <= cost_bps < higher_cost < 10_000:
        raise ValueError("The higher cost case must raise costs and keep the total below 10,000 bps")
    valid_combinations = {(model, cost_bps), *variants.values()}
    if len(valid_combinations) != 1 + len(variants):
        raise ValueError("Each robustness case must specify a distinct setup")
    for trial_model, _ in valid_combinations:
        trial_model.validate(len(assets))

    closes, fetched_at = load_prices(symbols, history_start, evaluation_end)
    returns = closes.pct_change(fill_method=None).iloc[1:]
    proxy_returns = returns[proxy]
    excess_returns = returns[assets].sub(proxy_returns, axis="index")
    evaluation = returns.loc[evaluation_start:evaluation_end]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True closes (split and distribution adjusted total-return basis)")
    print(f"Monthly signal lag: {lag} session(s) to close | cost: {fee_bps:g} bps | slippage: {slippage_bps:g} bps")
    print(f"Excess Sharpe reference: {proxy} adjusted close-to-close returns")

    # Alternatives receive only observations through the IS cutoff.
    is_excess = excess_returns.loc[:is_end]
    is_returns = evaluation.loc[:is_end, assets]
    print("ROBUSTNESS (IS only)")
    for label, (trial_model, trial_cost) in variants.items():
        trial_targets = build_targets(is_excess, evaluation_start, lag, trial_model)
        trial_daily = simulate(is_returns, trial_targets, trial_cost / 10_000)
        print(f"  {label} | {json.dumps(metrics(trial_daily, proxy_returns.loc[:is_end]), allow_nan=False)}")

    targets = build_targets(excess_returns, evaluation_start, lag, model)
    strategy_daily = simulate(evaluation[assets], targets, cost_bps / 10_000)
    baseline_targets = {next(iter(targets)): np.ones(1)}
    baseline_daily = simulate(evaluation[[benchmark]], baseline_targets, cost_bps / 10_000)
    strategy_stats = period_metrics(strategy_daily, proxy_returns, is_end)
    benchmark_name = f"{benchmark} buy and hold"
    benchmark_stats = period_metrics(baseline_daily, proxy_returns, is_end)
    data_range = f"{evaluation.index[0]:%Y-%m-%d} to {evaluation.index[-1]:%Y-%m-%d}"
    print(f"OFFICIAL {config['strategy']} | {data_range} | IS cutoff {is_end.date()}")
    for period in ("is", "oos", "full"):
        print(f"  {period.upper()} strategy | {json.dumps(strategy_stats[period], allow_nan=False)}")
        print(f"  {period.upper()} {benchmark_name} | {json.dumps(benchmark_stats[period], allow_nan=False)}")
    result = {"strategy": config["strategy"], "data_range": data_range, **strategy_stats,
              "benchmark": {"name": benchmark_name, **benchmark_stats}}
    print(f"PARAM_COMBOS_TRIED: {len(valid_combinations)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()

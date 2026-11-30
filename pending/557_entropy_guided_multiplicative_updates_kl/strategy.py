"""Monthly KL projection onto two US equity factor exposure targets."""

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
from scipy.optimize import brentq
from scipy.special import logsumexp
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
TRADE_THRESHOLD = 1e-10


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    tilt_fraction: float


@dataclass(frozen=True)
class Solver:
    tolerance: float
    armijo: float
    backtrack: float
    max_iterations: int


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def cost_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def validate_prices(prices, symbols, start, end):
    if not isinstance(prices.index, pd.DatetimeIndex) or prices.index.has_duplicates:
        raise ValueError("Adjusted closes require unique session dates")
    prices = prices.reindex(columns=symbols).sort_index().loc[start:end]
    if (prices.empty or prices.index[0] > start + pd.Timedelta(days=4)
            or prices.index[-1] < end - pd.Timedelta(days=4)):
        raise ValueError("Adjusted closes do not cover the requested date range")
    if (prices.index.to_series().diff() > pd.Timedelta(days=5)).any():
        raise ValueError("Unexpected gap in the US equity session dates")
    invalid = (~np.isfinite(prices) | (prices <= 0)).sum()
    if invalid.any():
        raise ValueError(f"Missing or invalid adjusted closes by ticker: {invalid[invalid > 0].to_dict()}")
    return prices


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request = json.dumps(["yfinance_adjusted_close_v1", symbols, str(start.date()), str(end.date())])
    cache_key = hashlib.sha256(request.encode()).hexdigest()[:20]
    cache_path = cache_dir / f"yahoo_close_{cache_key}.csv"
    if cache_path.exists():
        try:
            with cache_path.open(encoding="utf-8") as source:
                fetched_at = datetime.fromisoformat(source.readline().strip())
                prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
            if fetched_at.tzinfo is None:
                raise ValueError("The fetch timestamp must include a time zone")
            return validate_prices(prices, symbols, start, end), fetched_at
        except (OSError, ValueError) as exc:
            print(f"Refreshing price cache: {exc}", file=sys.stderr)

    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        for attempt in range(2):
            frame = yf.download(
                symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                interval="1d", auto_adjust=True, group_by="column", multi_level_index=True,
                ignore_tz=True, timeout=12, threads=False, progress=False,
            )
            try:
                prices = validate_prices(frame["Close"], symbols, start, end)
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
    return prices, fetched_at


def exposure_matrix(sample, asset_count):
    asset_returns = sample[:, :asset_count]
    factors = sample[:, asset_count:asset_count + 3].copy()
    factors[:, 1:] -= factors[:, [0]]  # SPY, IWM minus SPY, MTUM minus SPY.
    factors -= factors.mean(axis=0)  # Centering both sides fits an intercept.
    centered_returns = asset_returns - asset_returns.mean(axis=0)
    coefficients, _, rank, _ = np.linalg.lstsq(factors, centered_returns, rcond=None)
    if rank != factors.shape[1]:
        raise ValueError("The factor regression is rank deficient")
    style_betas = coefficients[1:].T
    spread = style_betas.std(axis=0)
    if (spread <= 1e-12).any():
        raise ValueError("A style beta has no usable cross-sectional dispersion")
    return (style_betas - style_betas.mean(axis=0)) / spread


def exposure_target(exposures, prior, tilt_fraction):
    # A zero-sum direction raises both standardized exposures by one unit.
    equal_tilt = np.ones(exposures.shape[1])
    direction, _, rank, _ = np.linalg.lstsq(exposures.T, equal_tilt, rcond=None)
    if rank != len(equal_tilt):
        raise ValueError("Style exposures are linearly dependent")
    direction -= direction.mean()
    reductions = direction < 0
    boundary_step = np.min(prior[reductions] / -direction[reductions])
    witness = prior + tilt_fraction * boundary_step * direction
    # The witness is strictly positive, placing the target inside the exposure hull.
    return exposures.T @ witness


def kl_project(exposures, target, prior, solver):
    """Solve the paper's equality dual with centered moments and Armijo damping."""
    factor_count = exposures.shape[1]
    theta = np.zeros(factor_count)
    log_prior = np.log(prior)
    identity = np.eye(factor_count)
    relative_exposures = exposures - target
    for _ in range(solver.max_iterations):
        logits = log_prior + exposures @ theta
        log_weights = logits - logsumexp(logits)
        weights = np.exp(log_weights)
        mean = exposures.T @ weights
        gradient = target - mean
        if np.linalg.norm(gradient) <= solver.tolerance:
            return weights / weights.sum()

        centered = exposures - mean
        covariance = centered.T @ (weights[:, None] * centered)
        ridge = max(1e-10, 1e-6 * np.trace(covariance) / factor_count)
        step = np.linalg.solve(covariance + ridge * identity, gradient)
        slope = gradient @ step
        relative_scores = relative_exposures @ step
        step_size = 1.0
        for _ in range(50):
            score_change = step_size * relative_scores
            # Evaluate the gain directly to preserve small improvements near convergence.
            if np.max(np.abs(score_change)) < 0.5:
                gain = -np.log1p(weights @ np.expm1(score_change))
            else:
                gain = -logsumexp(log_weights + score_change)
            if gain >= solver.armijo * step_size * slope:
                theta += step_size * step
                break
            step_size *= solver.backtrack
        else:
            raise RuntimeError("KL projection line search failed")
    raise RuntimeError("KL projection exceeded its iteration limit")


def build_targets(returns, first_day, asset_count, model, execution, solver):
    dates = returns.index
    values = returns.to_numpy()
    sessions = pd.Series(np.arange(len(dates)), index=dates)
    month_ends = sessions.groupby(dates.to_period("M")).last()
    prior = np.full(asset_count, 1 / asset_count)
    targets = {}
    for signal_index in month_ends:
        fill_index = signal_index + execution.signal_lag_sessions
        if fill_index >= len(dates) or dates[fill_index] < first_day:
            continue
        signal_date = dates[signal_index].date()
        window_start = signal_index + 1 - model.lookback_sessions
        if window_start < 0:
            raise ValueError(f"Insufficient history for the signal at {signal_date}")
        try:
            exposures = exposure_matrix(values[window_start:signal_index + 1], asset_count)
            target = exposure_target(exposures, prior, model.tilt_fraction)
            targets[dates[fill_index]] = kl_project(exposures, target, prior, solver)
        except (ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
            raise RuntimeError(f"Signal failed at {signal_date}: {exc}") from exc
    if not targets:
        raise ValueError("The evaluation period has no scheduled executions")
    return targets


def simulate(asset_returns, targets, execution):
    weights = np.zeros(asset_returns.shape[1])
    rows = []
    cost_rate = execution.cost_rate
    for day, returns in zip(asset_returns.index, asset_returns.to_numpy()):
        gross_growth = 1 + weights @ returns
        weights = weights * (1 + returns) / gross_growth
        remaining = 1.0
        turnover = 0.0
        n_trades = 0
        if day in targets:
            target = targets[day]

            # Fund both sides of the fills and their costs from pre-fill value.
            def funding_gap(remaining):
                return remaining + cost_rate * np.abs(remaining * target - weights).sum() - 1

            remaining = brentq(funding_gap, 0, 1, xtol=1e-14)
            changes = np.abs(remaining * target - weights)
            turnover = changes.sum()
            n_trades = np.count_nonzero(changes > TRADE_THRESHOLD)
            weights = target
        rows.append((gross_growth * remaining - 1, turnover, n_trades))
    return pd.DataFrame(rows, index=asset_returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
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
    is_session = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[is_session], risk_free),
        "oos": metrics(daily_results.loc[~is_session], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    assets, benchmark, risk_free_symbol = config["universe"], config["benchmark"], config["risk_free_proxy"]
    proxies = config["factor_proxies"]
    symbols = [*assets, benchmark, proxies["size"], proxies["momentum"], risk_free_symbol]
    if len(assets) < 3 or len(set(symbols)) != len(symbols) or not all(
        ticker.isascii() and ticker.isalpha() and ticker.isupper() for ticker in symbols
    ):
        raise ValueError("Use at least three assets and distinct US equity and Treasury ETF tickers")

    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    history_start, evaluation_start = dates["history_start"], dates["evaluation_start"]
    is_end, evaluation_end = dates["is_end"], dates["evaluation_end"]
    if not history_start < evaluation_start < is_end < evaluation_end:
        raise ValueError("Dates must be ordered as history start, evaluation start, IS end, evaluation end")

    model = Model(**config["model"])
    solver = Solver(**config["solver"])
    execution = Execution(**config["execution"])
    if (not 0 < solver.tolerance < 1 or not 0 < solver.armijo < 0.5 or not 0 < solver.backtrack < 1
            or type(solver.max_iterations) is not int or solver.max_iterations < 1):
        raise ValueError("Invalid KL solver settings")
    if type(execution.signal_lag_sessions) is not int or execution.signal_lag_sessions < 1:
        raise ValueError("The signal lag must be a positive number of sessions")

    robustness = config["robustness"]
    alternatives = [
        (f"{field}={value:g}", replace(model, **{field: value}), execution)
        for field in ("lookback_sessions", "tilt_fraction") for value in robustness[field]
    ]
    multiplier = robustness["cost_multiplier"]
    if not multiplier > 1 or not execution.cost_rate > 0:
        raise ValueError("The cost stress must increase the combined charge")
    higher_cost = replace(execution, cost_bps=execution.cost_bps * multiplier,
                          slippage_bps=execution.slippage_bps * multiplier)
    alternatives.append((f"cost_bps={higher_cost.cost_bps:g}, slippage_bps={higher_cost.slippage_bps:g}",
                         model, higher_cost))
    combinations = {(model, execution), *((variant, fills) for _, variant, fills in alternatives)}
    if len(combinations) != 1 + len(alternatives):
        raise ValueError("Every robustness case must be distinct")
    for variant, fills in combinations:
        if (type(variant.lookback_sessions) is not int or variant.lookback_sessions < 4
                or not 0 < variant.tilt_fraction < 1):
            raise ValueError("Use an integer lookback >= 4 and a tilt fraction strictly between zero and one")
        if not (fills.cost_bps >= 0 and fills.slippage_bps >= 0 and fills.cost_rate < 1):
            raise ValueError("Costs and slippage must be nonnegative with a combined charge below 10,000 bps")

    closes, fetched_at = load_prices(symbols, history_start, evaluation_end)
    returns = closes.pct_change(fill_method=None).iloc[1:]
    evaluation = returns.loc[evaluation_start:evaluation_end]
    risk_free = returns[risk_free_symbol]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted closes (total-return basis)")
    print(f"Execution at close after {execution.signal_lag_sessions} session(s) | "
          f"cost {execution.cost_bps:g} bps plus slippage {execution.slippage_bps:g} bps per side | "
          f"excess Sharpe reference {risk_free_symbol}")

    is_history = returns.loc[:is_end]
    is_returns = evaluation.loc[:is_end, assets]
    print("ROBUSTNESS (IS only)")
    for label, variant, fills in alternatives:
        targets = build_targets(is_history, evaluation_start, len(assets), variant, fills, solver)
        trial_daily = simulate(is_returns, targets, fills)
        trial_stats = metrics(trial_daily, risk_free.loc[:is_end])
        print(f"  {label} | {json.dumps(trial_stats, allow_nan=False)}")

    targets = build_targets(returns, evaluation_start, len(assets), model, execution, solver)
    official_daily = simulate(evaluation[assets], targets, execution)
    benchmark_targets = {next(iter(targets)): np.ones(1)}
    benchmark_daily = simulate(evaluation[[benchmark]], benchmark_targets, execution)
    official_stats = period_metrics(official_daily, risk_free, is_end)
    benchmark_stats = period_metrics(benchmark_daily, risk_free, is_end)
    data_range = f"{evaluation.index[0]:%Y-%m-%d} to {evaluation.index[-1]:%Y-%m-%d}"
    benchmark_name = f"{benchmark} buy and hold"
    print(f"OFFICIAL {config['strategy']} | {data_range} | IS cutoff {is_end.date()} | "
          f"lookback_sessions={model.lookback_sessions}, tilt_fraction={model.tilt_fraction:g}")
    for period in ("is", "oos", "full"):
        print(f"  {period.upper()} strategy | {json.dumps(official_stats[period], allow_nan=False)}")
        print(f"  {period.upper()} {benchmark_name} | {json.dumps(benchmark_stats[period], allow_nan=False)}")

    result = {"strategy": config["strategy"], "data_range": data_range, **official_stats,
              "benchmark": {"name": benchmark_name, **benchmark_stats}}
    print(f"PARAM_COMBOS_TRIED: {len(combinations)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()

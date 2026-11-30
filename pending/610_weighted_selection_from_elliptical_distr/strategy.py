"""Rolling weighted-selection portfolio experiment for C205.

Paper: Nils Chr Framstad (2026), https://arxiv.org/abs/2610.11822
Research references (ideas only, independently implemented):
- StochasticDominance.jl, CC BY 4.0: https://github.com/rajmadan96/StochasticDominance.jl
  https://github.com/rajmadan96/StochasticDominance.jl/blob/main/src/OptimizationMeanReturn.jl
  https://rajmadan96.github.io/StochasticDominance.jl/dev/tutorial/tutorial3/
- PyPortfolioOpt, MIT: https://pypi.org/project/pyportfolioopt/
  https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_semivariance.html
- sn, GPL-2 or GPL-3: https://cran.r-project.org/web/packages/sn/index.html
- QuantConnect rolling optimization example:
  https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
  https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/p1
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and distribution-adjusted open and close"


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    factor_lookback_sessions: int
    bandwidth: float
    uniform_weight: float
    ridge: float
    scatter_shrinkage: float
    direction_pairs_per_sample: int
    seed: int
    sleeve_asset_cap: float
    grid_divisions: int
    max_annual_semideviation: float
    cdf_quantiles: list[float]
    cdf_penalty: float


def validate_prices(prices, expected_columns, start, end):
    if not prices.columns.equals(pd.Index(expected_columns)) or prices.empty:
        raise ValueError("Missing required price columns or daily bars")
    dates = prices.index
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Price dates must be increasing and unique")
    if dates[0] != start or dates[-1] != end:
        raise ValueError(f"Expected daily price coverage {start.date()} through {end.date()}")
    values = prices.to_numpy()
    valid_rows = (np.isfinite(values) & (values > 0)).all(axis=1)
    if not valid_rows.all():
        raise ValueError(f"Incomplete or invalid daily bars on {list(dates[~valid_rows].date[:8])}")


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(repr((symbols, start, end, PRICE_ADJUSTMENT)).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"etf_ohlc_{key}.csv"
    fields = ("Open", "Close")
    columns = [f"{field}_{symbol}" for field in fields for symbol in symbols]
    if cache_path.exists():
        with cache_path.open(encoding="utf-8") as handle:
            fetched_at = datetime.fromisoformat(handle.readline().strip()).isoformat()
            prices = pd.read_csv(handle, index_col=0, parse_dates=True, float_precision="round_trip")
        validate_prices(prices, columns, start, end)
        return prices, fetched_at

    with TemporaryDirectory(dir=cache_dir) as scratch:
        yf.set_tz_cache_location(scratch)
        downloaded = yf.download(
            symbols,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=True,
            actions=False,
            ignore_tz=True,
            multi_level_index=True,
            progress=False,
            threads=False,
            timeout=12,
        )
    fetched_at = datetime.now(timezone.utc).isoformat()
    prices = pd.concat([downloaded[field].reindex(columns=symbols) for field in fields], axis=1)
    prices.columns = columns
    validate_prices(prices, columns, start, end)
    with NamedTemporaryFile(mode="w", dir=cache_dir, encoding="utf-8", delete=False) as handle:
        temporary_path = Path(handle.name)
        try:
            handle.write(fetched_at + "\n")
            prices.to_csv(handle, index_label="Date")
            handle.close()
            temporary_path.replace(cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def panel(prices, field, symbols):
    return prices[[f"{field}_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)


def month_fills(dates, start, lag):
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    return {
        first - 1: first + lag - 1
        for first in month_starts
        if first + lag - 1 < len(dates) and dates[first + lag - 1] >= start
    }


def sleeve_grid(divisions):
    """Simplex grid for market, two factor sleeves, and BIL."""
    cuts = np.array(list(combinations(range(1, divisions + 4), 3)))
    edges = np.column_stack((np.zeros(len(cuts)), cuts, np.full(len(cuts), divisions + 4)))
    return (np.diff(edges, axis=1) - 1) / divisions


def project_sleeve(geometry, direction, asset_cap):
    """Project the paper's signed direction in the fitted metric onto a capped simplex."""
    n_assets = len(direction)
    strength = direction @ np.linalg.solve(geometry, direction)
    target = direction / np.sqrt(strength) if strength > 0 else direction
    result = minimize(
        lambda weights: 0.5 * weights @ geometry @ weights - weights @ target,
        np.full(n_assets, 1 / n_assets),
        jac=lambda weights: geometry @ weights - target,
        bounds=[(0.0, asset_cap)] * n_assets,
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        },
        method="SLSQP",
        options={"ftol": 1e-11, "maxiter": 150},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Could not construct long-only sleeve: {result.message}")
    weights = np.where(result.x > 1e-12, result.x, 0.0)
    return weights / weights.sum()


def select_weights(outcomes, past_states, current_state, directions, grid, reference, model):
    # States are standardized in the rolling training window. Ridge leaves the intercept free.
    center = past_states.mean(axis=0)
    scale = past_states.std(axis=0)
    if (scale <= 0).any():
        raise ValueError("A selection variable has no variation in the rolling window")
    states = (past_states - center) / scale
    current = (current_state - center) / scale
    mean = outcomes.mean(axis=0)
    n_obs, n_assets = outcomes.shape
    regression = states.T @ states + model.ridge * n_obs * np.eye(states.shape[1])
    loadings = np.linalg.solve(regression, states.T @ (outcomes - mean)).T
    fitted = mean + states @ loadings.T
    residuals = outcomes - fitted
    scatter = residuals.T @ residuals / n_obs
    scatter = (1.0 - model.scatter_shrinkage) * scatter + (
        model.scatter_shrinkage * np.trace(scatter) / n_assets * np.eye(n_assets)
    )
    cholesky = np.linalg.cholesky(scatter)
    radii = np.linalg.norm(solve_triangular(cholesky, residuals.T, lower=True), axis=0)

    # Keep each observed state and its radius paired. Replace only the direction.
    log_weights = -0.5 * np.sum(((states - current) / model.bandwidth) ** 2, axis=1)
    kernel = np.exp(log_weights - log_weights.max())
    selection = (1.0 - model.uniform_weight) * kernel / kernel.sum() + model.uniform_weight / n_obs
    draws = fitted[:, None, :] + radii[:, None, None] * (directions @ cholesky.T)
    scenarios = draws.reshape(-1, n_assets)
    probabilities = np.repeat(selection / directions.shape[1], directions.shape[1])

    geometry = scatter + loadings @ loadings.T
    geometry /= np.median(geometry.diagonal())
    tilted_signs = np.where(selection @ states < 0, -1.0, 1.0)
    sleeve_directions = np.column_stack((mean, loadings * tilted_signs))
    risky_sleeves = np.array([
        project_sleeve(geometry, direction, model.sleeve_asset_cap)
        for direction in sleeve_directions.T
    ])
    sleeve_scenarios = np.column_stack((scenarios @ risky_sleeves.T, np.zeros(len(scenarios))))
    candidate_returns = np.einsum("cf,sf->cs", grid, sleeve_scenarios, optimize=False)
    semivariance = SESSIONS_PER_YEAR * (
        np.minimum(candidate_returns, 0.0) ** 2 @ probabilities
    )

    reference_returns = scenarios @ reference
    order = np.argsort(reference_returns)
    levels = np.searchsorted(np.cumsum(probabilities[order]), model.cdf_quantiles)
    thresholds = reference_returns[order[levels]]
    positive_gaps = np.zeros(len(grid))
    for threshold in thresholds:
        candidate_cdf = np.einsum("cs,s->c", candidate_returns <= threshold, probabilities)
        reference_cdf = probabilities[reference_returns <= threshold].sum()
        positive_gaps += np.maximum(candidate_cdf - reference_cdf, 0.0)

    score = SESSIONS_PER_YEAR * (candidate_returns @ probabilities)
    score -= model.cdf_penalty * positive_gaps / len(thresholds)
    score[semivariance > model.max_annual_semideviation ** 2] = -np.inf
    mix = grid[np.argmax(score)]
    target = np.r_[mix[:-1] @ risky_sleeves, mix[-1]]
    return target / target.sum()


def strategy_targets(prices, assets, factors, start, lag, model, benchmark):
    close = panel(prices, "Close", list(factors.values()))
    trend = np.log(close / close.shift(model.factor_lookback_sessions))
    states = pd.DataFrame({
        "duration": trend[factors["long_treasury"]] - trend[factors["short_treasury"]],
        "commodity": trend[factors["commodity"]],
    })
    realized = panel(prices, "Open", assets).pct_change(fill_method=None)
    excess = realized.iloc[:, :-1].sub(realized[assets[-1]], axis=0)
    # Label at session s ends at open s. Its signal came from close s - lag - 1.
    paired_states = states.shift(lag + 1)
    grid = sleeve_grid(model.grid_divisions)
    rng = np.random.default_rng(model.seed)
    normals = rng.standard_normal((model.lookback_sessions, model.direction_pairs_per_sample, len(assets) - 1))
    units = normals / np.linalg.norm(normals, axis=2, keepdims=True)
    directions = np.concatenate((units, -units), axis=1)

    targets = {}
    for signal_idx, fill_idx in month_fills(prices.index, start, lag).items():
        last = signal_idx + 1
        first = last - model.lookback_sessions
        if first < model.factor_lookback_sessions + lag + 1:
            raise ValueError(f"Insufficient history for signal on {prices.index[signal_idx].date()}")
        targets[prices.index[fill_idx]] = select_weights(
            excess.iloc[first:last].to_numpy(),
            paired_states.iloc[first:last].to_numpy(),
            states.iloc[signal_idx].to_numpy(),
            directions, grid, benchmark[:-1], model,
        )
    return targets


def execute_at_open(positions, cash, target, rate):
    """Size from opening values and reserve proportional charges on both sides."""
    before = positions.sum() + cash
    low, high = 0.0, before
    for _ in range(55):
        proposed_value = (low + high) / 2.0
        proposed = target * proposed_value
        charges = rate * np.abs(proposed - positions).sum()
        if proposed.sum() + charges <= before:
            low = proposed_value
        else:
            high = proposed_value
    updated = target * low
    changes = np.abs(updated - positions)
    gross = changes.sum()
    available = before - (updated.sum() + rate * gross)
    if available < 0.0 or (updated < 0.0).any():
        raise RuntimeError("Opening rebalance breached the funding or long-only constraint")
    return updated, available, gross / before, int(np.count_nonzero(changes > before * 1e-10))


def simulate(prices, assets, start, targets, cost_bps, slippage_bps):
    opening = panel(prices, "Open", assets)
    closing = panel(prices, "Close", assets)
    overnight = (opening / closing.shift(1)).loc[start:]
    intraday = (closing / opening).loc[start:]
    rate = (cost_bps + slippage_bps) / 10_000.0
    if not 0 <= rate < 1 or min(cost_bps, slippage_bps) < 0:
        raise ValueError("Cost and slippage must be nonnegative and sum to less than 10000 bps")

    positions = np.zeros(len(assets))
    cash = 1.0
    daily_rows = []
    for date, open_ratio, close_ratio in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        previous_value = positions.sum() + cash
        positions *= open_ratio
        turnover, fills = 0.0, 0
        if date in targets:
            positions, cash, turnover, fills = execute_at_open(positions, cash, targets[date], rate)
        positions *= close_ratio
        value = positions.sum() + cash
        daily_rows.append((value / previous_value - 1.0, turnover, fills))
    return pd.DataFrame(daily_rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def annual_sharpe(returns):
    volatility = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility) if volatility > 0 else None


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A performance period needs at least two sessions")
    value = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    final = float(value[-1])
    return {
        "cagr": final ** (SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": float(np.sqrt(SESSIONS_PER_YEAR) * returns.std(ddof=1)),
        "sharpe": annual_sharpe(returns),
        "sharpe_excess": annual_sharpe(returns - cash_returns.loc[returns.index]),
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1.0)),
        "total_return": final - 1.0,
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    history_start, start, is_end, end = (dates[key] for key in ("history_start", "start", "is_end", "end"))
    execution = config["execution"]
    lag = execution["lag_sessions"]
    if lag < 1 or not history_start < start <= is_end < end:
        raise ValueError("Require positive execution lag and ordered history, IS and OOS dates")
    assets = [*config["universe"], config["cash_proxy"]]
    factors = config["factor_proxies"]
    if len(set(assets)) != len(assets) or len(set(factors.values())) != 3:
        raise ValueError("Require distinct allocation symbols and distinct factor proxies")
    benchmark_weights = config["benchmark_weights"]
    benchmark = np.array([benchmark_weights.get(asset, 0.0) for asset in assets])
    if (benchmark < 0).any() or not np.isclose(benchmark.sum(), 1.0) or set(benchmark_weights) - set(assets):
        raise ValueError("Benchmark weights must be long-only, sum to one, and use allocation symbols")
    model = Model(**config["model"])
    if model.sleeve_asset_cap * (len(assets) - 1) < 1:
        raise ValueError("Sleeve asset cap leaves no fully invested risky portfolio")

    symbols = sorted(set(assets) | set(factors.values()))
    prices, fetched_at = load_prices(symbols, history_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    print(f"WARMUP_AND_DATA: {history_start.date()} through {end.date()}", flush=True)
    cash_returns = prices[f"Close_{assets[-1]}"].pct_change(fill_method=None)
    cost_bps, slippage_bps = execution["cost_bps"], execution["slippage_bps"]

    print("ROBUSTNESS (IS only, one change at a time)", flush=True)
    is_prices = prices.loc[:is_end]
    is_targets = strategy_targets(is_prices, assets, factors, start, lag, model, benchmark)
    base_is = simulate(is_prices, assets, start, is_targets, cost_bps, slippage_bps)
    trials = 1
    print("IS default: " + json.dumps(metrics(base_is, cash_returns), allow_nan=False), flush=True)
    robustness = config["robustness"]
    variants = [
        *(replace(model, bandwidth=value) for value in robustness["bandwidths"]),
        *(replace(model, max_annual_semideviation=value) for value in robustness["max_annual_semideviations"]),
    ]
    for variant in variants:
        trials += 1
        targets = strategy_targets(is_prices, assets, factors, start, lag, variant, benchmark)
        results = simulate(is_prices, assets, start, targets, cost_bps, slippage_bps)
        label = f"bandwidth={variant.bandwidth:g} semideviation_cap={variant.max_annual_semideviation:g}"
        print(f"IS {label}: " + json.dumps(metrics(results, cash_returns), allow_nan=False), flush=True)
    trials += 1
    higher_cost = robustness["high_cost_bps"]
    higher_slippage = robustness["high_slippage_bps"]
    results = simulate(is_prices, assets, start, is_targets, higher_cost, higher_slippage)
    print(f"IS cost={higher_cost:g}bps slippage={higher_slippage:g}bps: "
          + json.dumps(metrics(results, cash_returns), allow_nan=False), flush=True)

    targets = strategy_targets(prices, assets, factors, start, lag, model, benchmark)
    daily_results = simulate(prices, assets, start, targets, cost_bps, slippage_bps)
    official_is = daily_results.loc[:is_end]
    pd.testing.assert_frame_equal(official_is, base_is, check_exact=True)
    official_oos = daily_results.loc[daily_results.index > is_end]
    benchmark_targets = {prices.index[fill_idx]: benchmark for fill_idx in month_fills(prices.index, start, lag).values()}
    benchmark_results = simulate(prices, assets, start, benchmark_targets, cost_bps, slippage_bps)

    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        "is": metrics(official_is, cash_returns),
        "oos": metrics(official_oos, cash_returns),
        "full": metrics(daily_results, cash_returns),
        "benchmark": metrics(benchmark_results, cash_returns),
    }
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("Official backtest must have fills in both IS and OOS")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"LOOK_AHEAD_CHECK: month-end close signal, open after {lag} session(s), opening-value sizing")
    print("LOOK_AHEAD_CHECK: ETF observations only, training outcomes end by the signal open, no macro revisions")
    print("LOOK_AHEAD_CHECK: per-symbol adjusted price ratios, matching open and close adjustment basis")
    print("LOOK_AHEAD_CHECK: truncated IS replay matches full-run IS exactly, alternatives run on IS only")
    print(f"BENCHMARK_WEIGHTS: {json.dumps(benchmark_weights)}")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: " + json.dumps(results[period], allow_nan=False))
    print("STATUS: 已回测，待审查")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()
    signal.alarm(0)

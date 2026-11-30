"""C221: sector allocation with chronological factor screening and full residual risk.

Paper: https://arxiv.org/abs/2610.00147
Implementation references (ideas only):
https://github.com/QuantCodeAutomata/qca-e1---controlled-theoretical-validation-of-apo-stag
https://github.com/AlejandroRodriguezDominguez/screening-off-conditional-risk-portfolio-choice
https://github.com/AlejandroRodriguezDominguez/Screening-Off-Information-and-Conditional-Risk-in-Portfolio-Choice
https://riskfolio-lib.readthedocs.io/en/latest/_modules/ParamsEstimation.html#risk_factors
https://pypi.org/project/riskfolio-lib/
https://skfolio.org/auto_examples/mean_risk/plot_13_factor_model.html
https://pypi.org/project/skfolio/
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
https://github.com/quantopian/research_public/blob/master/notebooks/lectures/Factor_Based_Risk_Management/notebook.ipynb
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    selection_days: int
    lookback: int
    max_factors: int
    residual_correlation_tolerance: float
    factor_half_life: float
    factor_mean_scale: float
    risk_aversion: float
    max_weight: float


@dataclass(frozen=True)
class Target:
    as_of: pd.Timestamp
    weights: np.ndarray
    selected_factors: tuple[str, ...]
    residual_correlation: float
    full_to_diagonal_risk: float


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_key = json.dumps([tickers, str(start), str(end), "adjusted_open_close_v1"])
    digest = hashlib.sha256(cache_key.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yfinance_{digest}.csv.gz"
    columns = pd.MultiIndex.from_product([("Open", "Close"), tickers])

    if snapshot.is_file():
        with gzip.open(snapshot, "rt") as stream:
            fetched_at = stream.readline().strip()
            if datetime.fromisoformat(fetched_at).tzinfo is None:
                raise ValueError(f"Missing timezone in price snapshot {snapshot.name}")
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_client_") as client_cache:
            yf.set_tz_cache_location(client_cache)
            prices = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=True, actions=False, progress=False, threads=4,
                interval="1d", timeout=15, ignore_tz=True,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    prices = prices.reindex(columns=columns).sort_index()
    prices.index = pd.DatetimeIndex(prices.index.to_numpy(dtype="datetime64[ns]"),
                                    name=prices.index.name)
    if prices.empty or not prices.index.is_unique:
        raise ValueError("Expected a nonempty, unique session index from yfinance")
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        missing = prices.columns[(~np.isfinite(prices) | (prices <= 0)).any()].tolist()
        raise ValueError(f"Price panel contains incomplete or invalid series: {missing}")
    if prices.index[0] > start + pd.Timedelta(days=4) or prices.index[-1] < end - pd.Timedelta(days=4):
        raise ValueError("Price panel does not cover the requested dates")
    if not snapshot.is_file():
        with NamedTemporaryFile(dir=cache_dir, suffix=".csv.gz", delete=False) as temporary:
            scratch = Path(temporary.name)
        try:
            with gzip.open(scratch, "wt") as stream:
                stream.write(f"{fetched_at}\n")
                prices.to_csv(stream)
            scratch.replace(snapshot)
        finally:
            scratch.unlink(missing_ok=True)
    return prices["Open"], prices["Close"], fetched_at


def make_factor_returns(close_returns, factor_legs):
    factors = {}
    for name, legs in factor_legs.items():
        if len(legs) == 1:
            factors[name] = close_returns[legs[0]]
        elif len(legs) == 2:
            factors[name] = close_returns[legs[0]] - close_returns[legs[1]]
        else:
            raise ValueError(f"Factor {name} needs one or two ETF legs")
    return pd.DataFrame(factors, index=close_returns.index)


def regress(returns, factors):
    design = np.column_stack((np.ones(len(returns)), factors))
    coefficients, _, rank, _ = np.linalg.lstsq(design, returns, rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Factor design lost rank")
    return coefficients[1:].T, returns - design @ coefficients


def select_factors(returns, factors, max_factors):
    pairs = np.triu_indices(returns.shape[1], k=1)
    scores = []
    for size in range(max_factors + 1):
        for subset in combinations(range(factors.shape[1]), size):
            _, residuals = regress(returns, factors[:, subset])
            defect = float(np.abs(np.corrcoef(residuals, rowvar=False)[pairs]).max())
            if not np.isfinite(defect):
                raise ValueError("Residual correlation is undefined")
            scores.append((defect, size, subset))
    defect, _, subset = min(scores)
    return subset, defect


def estimate_moments(returns, factors, model):
    loadings, residuals = regress(returns, factors)
    age = np.arange(len(returns) - 1, -1, -1)
    emphasis = np.exp2(-age / model.factor_half_life)
    emphasis /= emphasis.sum()
    factor_mean = emphasis @ factors
    centered = factors - factor_mean
    factor_covariance = (centered.T * emphasis) @ centered / (1 - emphasis @ emphasis)
    systematic = loadings @ factor_covariance @ loadings.T
    residual_covariance = np.cov(residuals, rowvar=False, ddof=1)
    expected_returns = model.factor_mean_scale * (loadings @ factor_mean)
    return expected_returns, systematic, residual_covariance


def allocate(expected, covariance, model):
    size = len(expected)
    variance_penalty = model.risk_aversion * covariance * SESSIONS_PER_YEAR
    annual_mean = expected * SESSIONS_PER_YEAR

    def objective(weights):
        return 0.5 * weights @ variance_penalty @ weights - weights @ annual_mean

    result = minimize(
        objective, np.full(size, 1 / size),
        jac=lambda weights: variance_penalty @ weights - annual_mean,
        bounds=[(0.0, model.max_weight)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 150},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-9:
        raise RuntimeError(f"Mean–variance optimizer failed: {result.message}")
    weights = np.clip(result.x, 0, model.max_weight)
    return weights / weights.sum()


def fill_schedule(dates, start, lag):
    months = dates.to_period("M")
    signals = np.flatnonzero(~months.duplicated())
    return {idx + lag: idx for idx in signals
            if idx + lag < len(dates) and dates[idx + lag] >= start}


def make_targets(closes, config, model, start, lag, diagonal_only=False):
    close_returns = closes.pct_change(fill_method=None)
    assets = close_returns[config["universe"]].to_numpy()
    factor_returns = make_factor_returns(close_returns, config["factor_legs"])
    factors = factor_returns.to_numpy()
    targets = {}
    for fill_idx, signal_idx in fill_schedule(closes.index, start, lag).items():
        stop = signal_idx + 1
        split = stop - model.lookback
        selection_start = split - model.selection_days
        if selection_start < 1:
            raise ValueError("Insufficient data for the two past windows")
        subset, defect = select_factors(assets[selection_start:split],
                                        factors[selection_start:split], model.max_factors)
        mean, systematic, residuals = estimate_moments(assets[split:stop],
                                                       factors[split:stop, subset], model)
        full_covariance = systematic + residuals
        diagonal_covariance = systematic + np.diag(np.diag(residuals))
        covariance = diagonal_covariance if diagonal_only else full_covariance
        weights = allocate(mean, covariance, model)
        targets[closes.index[fill_idx]] = Target(
            closes.index[signal_idx], weights, tuple(factor_returns.columns[list(subset)]),
            defect, float((weights @ full_covariance @ weights) /
                          (weights @ diagonal_covariance @ weights)),
        )
    return targets


def rebalance_at_open(positions, cash, weights, friction):
    opening_value = float(positions.sum() + cash)
    low, high = 0.0, opening_value
    # Solve for the largest affordable common position scale, including both sides' costs.
    for _ in range(55):
        trial_value = (low + high) / 2
        changes = trial_value * weights - positions
        if changes.sum() + friction * np.abs(changes).sum() <= cash:
            low = trial_value
        else:
            high = trial_value
    new_positions = low * weights
    changes = new_positions - positions
    traded = float(np.abs(changes).sum())
    remaining = float(cash - (changes.sum() + friction * traded))
    if remaining < 0 or np.any(new_positions < 0):
        raise RuntimeError("Opening fills exceeded available resources")
    n_trades = int(np.count_nonzero(np.abs(changes) > opening_value * 1e-10))
    return new_positions, remaining, traded / opening_value, n_trades


def simulate(opens, closes, start, targets, friction):
    overnight = (opens / closes.shift()).to_numpy()
    intraday = (closes / opens).to_numpy()
    dates = opens.index
    first = dates.searchsorted(start)
    if first == 0 or first == len(dates):
        raise ValueError("Simulation requires a previous close and a nonempty evaluation range")
    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    rows = []
    for idx in range(first, len(dates)):
        day = dates[idx]
        positions *= overnight[idx]
        turnover, n_trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, targets[day], friction)
        positions *= intraday[idx]
        value = float(positions.sum() + cash)
        rows.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=dates[first:], columns=["return", "turnover", "n_trades"])


def period_metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metric period needs at least two sessions")
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() / volatility * scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, cash_returns, is_end):
    is_rows = daily_results.index <= is_end
    return {
        "is": period_metrics(daily_results.loc[is_rows], cash_returns),
        "oos": period_metrics(daily_results.loc[~is_rows], cash_returns),
        "full": period_metrics(daily_results, cash_returns),
    }


def print_json(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}", flush=True)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    model = Model(**config["model"])
    download_start, start, is_end, end = (pd.Timestamp(config[key]) for key in
                                          ("download_start", "start", "is_end", "end"))
    lag = config["signal_lag_sessions"]
    robustness = config["robustness"]
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    friction = (cost_bps + slippage_bps) / 10000
    assets = config["universe"]
    if not download_start < start < is_end < end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Invalid evaluation dates or opening-fill lag")
    if config["rebalance"] != "monthly_first_session_close" or config["benchmark"] != "equal_weight_sectors":
        raise ValueError("Expected monthly first-session signals and the equal-weight sector benchmark")
    if len(set(assets)) != len(assets) or len(assets) < 2 or not 1 / len(assets) <= model.max_weight <= 1:
        raise ValueError("Invalid sector universe or weight cap")
    if (not 0 <= model.max_factors <= len(config["factor_legs"]) or
            min(model.selection_days, model.lookback, *robustness["lookbacks"]) <= model.max_factors + 2 or
            model.risk_aversion <= 0 or model.factor_half_life <= 0 or
            not 0 <= model.residual_correlation_tolerance <= 1):
        raise ValueError("Invalid model parameters")
    if (min(cost_bps, slippage_bps) < 0 or robustness["cost_multiplier"] <= 1 or
            friction * robustness["cost_multiplier"] >= 1):
        raise ValueError("Invalid trading frictions")

    factor_tickers = {ticker for legs in config["factor_legs"].values() for ticker in legs}
    tickers = sorted(set(assets) | factor_tickers | {config["cash_proxy"]})
    opens, closes, stamp = load_prices(tickers, download_start, end)
    print(f"DATA_FETCHED_AT: {stamp}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close", flush=True)
    cash_returns = closes[config["cash_proxy"]].pct_change(fill_method=None)
    sector_opens, sector_closes = opens[assets], closes[assets]
    is_opens, is_closes = sector_opens.loc[:is_end], closes.loc[:is_end]
    is_targets = make_targets(is_closes, config, model, start, lag)
    base_is = simulate(is_opens, is_closes[assets], start,
                       {date: target.weights for date, target in is_targets.items()}, friction)

    print("ROBUSTNESS: in-sample only. Default fixed before simulation.", flush=True)
    trials = 1
    for lookback in robustness["lookbacks"]:
        alternative = make_targets(is_closes, config, replace(model, lookback=lookback), start, lag)
        daily = simulate(is_opens, is_closes[assets], start,
                         {date: target.weights for date, target in alternative.items()}, friction)
        print_json(f"IS lookback={lookback}", period_metrics(daily, cash_returns))
        trials += 1
    multiplier = robustness["cost_multiplier"]
    daily = simulate(is_opens, is_closes[assets], start,
                     {date: target.weights for date, target in is_targets.items()}, friction * multiplier)
    print_json(f"IS cost={cost_bps * multiplier:g}bps slippage={slippage_bps * multiplier:g}bps",
               period_metrics(daily, cash_returns))
    trials += 1
    if robustness["compare_diagonal_residual"]:
        alternative = make_targets(is_closes, config, model, start, lag, diagonal_only=True)
        daily = simulate(is_opens, is_closes[assets], start,
                         {date: target.weights for date, target in alternative.items()}, friction)
        print_json("IS diagonal residual", period_metrics(daily, cash_returns))
        trials += 1

    targets = make_targets(closes, config, model, start, lag)
    for fill_day, target in targets.items():
        if closes.index.get_loc(fill_day) - closes.index.get_loc(target.as_of) != lag:
            raise RuntimeError("Signal date and opening fill violate the configured lag")
        if fill_day <= is_end:
            prior = is_targets[fill_day]
            if target.selected_factors != prior.selected_factors:
                raise RuntimeError("Appending OOS data changed the IS factor selection")
            np.testing.assert_array_equal(target.weights, prior.weights)
    daily_results = simulate(sector_opens, sector_closes, start,
                             {date: target.weights for date, target in targets.items()}, friction)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], base_is, check_exact=True)

    equal_weights = np.full(len(assets), 1 / len(assets))
    benchmark = simulate(sector_opens, sector_closes, start,
                         dict.fromkeys(targets, equal_weights), friction)
    performance = split_metrics(daily_results, cash_returns, is_end)
    reference = split_metrics(benchmark, cash_returns, is_end)
    if any(performance[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The default strategy requires executed fills in IS and OOS")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"LOOK_AHEAD_CHECK: factor windows end at the signal close. Fills are {lag} session(s) later at the open.")
    print("LOOK_AHEAD_CHECK: ETF closes are observed before the next open. BIL is used only for metrics.")
    print("LOOK_AHEAD_CHECK: adjusted price ratios cancel common scaling. Opening exposure sizes the fills.")
    print("LOOK_AHEAD_CHECK: truncated IS targets and daily results match. All alternatives use IS only.")
    print_json("FACTOR_SCREEN", {
        "signals": len(targets),
        "above_residual_correlation_tolerance": sum(
            target.residual_correlation > model.residual_correlation_tolerance for target in targets.values()),
        "median_full_to_diagonal_variance": float(np.median(
            [target.full_to_diagonal_risk for target in targets.values()])),
    })
    for period, metrics in performance.items():
        print_json(period.upper(), metrics)
    print_json(f"BENCHMARK ({config['benchmark']})", reference)
    dates = daily_results.index
    print("STATUS: 已回测，待审查")
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": dates[0].date().isoformat(), "end": dates[-1].date().isoformat(),
                       "is_end": dates[dates <= is_end][-1].date().isoformat(),
                       "oos_start": dates[dates > is_end][0].date().isoformat()},
        **performance,
        "benchmark": {"name": config["benchmark"], **reference["full"], **reference},
    })


if __name__ == "__main__":
    signal.alarm(840)
    main()

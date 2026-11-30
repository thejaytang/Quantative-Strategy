"""769: Shared-latent Bayesian Black–Litterman for SPDR sector ETFs.

Paper: https://arxiv.org/abs/2505.02185
Conference version: https://proceedings.mlr.press/v267/lin25g.html
Research references (independent implementation):
  Authors' software (no license located):
    https://github.com/thermau5/Latent_Variable_Estimation_Black_Litterman_Model_2025
  PyPortfolioOpt (MIT):
    https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
    https://pypi.org/project/pyportfolioopt/
  QuantConnect LEAN (Apache-2.0):
    https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py
  Quantitative Finance Lab (MIT):
    https://ramtin-asadi.github.io/Quantitative-Finance-Lab/notebooks/06_portfolio_black_littreman.html
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.linalg import solve
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]
PRICE_ADJUSTMENT = "yfinance split-adjusted Open/Close, forward total return with ex-date distributions at open"


@dataclass(frozen=True)
class Parameters:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    risk_sessions: int
    training_sessions: int
    forecast_sessions: int
    momentum_sessions: int
    short_sessions: int
    medium_sessions: int
    covariance_shrinkage: float
    ridge: float
    tau: float
    risk_aversion: float
    max_weight: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, initial_assets):
        if not (self.lag_sessions >= 1 and self.forecast_sessions >= 1
                and self.risk_sessions >= 2 and self.training_sessions >= max(5, self.forecast_sessions)
                and 1 < self.short_sessions < self.medium_sessions <= self.momentum_sessions):
            raise ValueError("Invalid lag or lookback configuration")
        if not (0 <= self.covariance_shrinkage <= 1 and self.ridge > 0
                and self.tau > 0 and self.risk_aversion > 0
                and 0 < self.max_weight <= 1 and initial_assets * self.max_weight >= 1):
            raise ValueError("Invalid regularization or allocation configuration")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.friction < 1):
            raise ValueError("Invalid friction configuration")


@dataclass(frozen=True)
class Rebalance:
    signal_date: pd.Timestamp
    last_label_close: pd.Timestamp
    weights: np.ndarray


def load_prices(config):
    universe = config["universe"]
    benchmark, cash_proxy = config["benchmark"], config["risk_free_proxy"]
    symbols = [*universe, benchmark, cash_proxy]
    start, end = config["data_start"], config["end"]
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(json.dumps([symbols, str(start), str(end)]).encode()).hexdigest()[:16]
    cache = cache_dir / f"yahoo_daily_actions_v1_{key}.csv.gz"
    from_cache = cache.exists()
    if from_cache:
        with gzip.open(cache, "rt", encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=cache_dir) as transport:
            yf.set_tz_cache_location(transport)
            prices = yf.download(
                symbols, start=start, end=end + pd.Timedelta(days=1), interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                threads=4, progress=False, timeout=12,
            )
        fetched_at = datetime.now(timezone.utc)
        if prices.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")
        # Yahoo omits the Capital Gains field when a fund has no such distributions.
        optional = pd.MultiIndex.from_product([["Capital Gains"], symbols])
        prices = prices.reindex(columns=prices.columns.union(optional), fill_value=0.0)

    fields = pd.MultiIndex.from_product([PRICE_FIELDS, symbols], names=["Price", "Ticker"])
    prices = prices.reindex(columns=fields).loc[start:end]
    sessions = prices.index[prices["Open"][benchmark].notna()]
    if (fetched_at.utcoffset() is None or not prices.index.is_unique
            or not prices.index.is_monotonic_increasing or sessions.empty
            or not all(config[name] in sessions for name in ("start", "oos_start", "end"))):
        raise RuntimeError("Invalid fetch time or missing benchmark sessions")
    prior_sessions = sessions[sessions < config["start"]]
    if prior_sessions.empty:
        raise RuntimeError("No benchmark sessions are available before the start")
    other_sessions = prices.index.difference(sessions)
    if prices["Open"].loc[other_sessions].notna().to_numpy().any():
        raise RuntimeError("A fund has a bar on a date missing from the benchmark calendar")
    prices = prices.loc[sessions].copy()

    for symbol in symbols:
        first_required = start
        if symbol in universe:
            first_required = max(start, universe[symbol])
        if symbol == cash_proxy:
            first_required = prior_sessions[-1]
        bars = prices.xs(symbol, axis=1, level="Ticker").loc[first_required:]
        if (bars.empty or not np.isfinite(bars.to_numpy()).all()
                or (bars[["Open", "Close"]] <= 0).any().any()
                or (bars[PRICE_FIELDS[2:]] < 0).any().any()):
            raise RuntimeError(f"Missing or invalid daily prices or actions for {symbol}")
        prices.loc[prices.index < first_required, pd.IndexSlice[:, symbol]] = np.nan

    if not from_cache:
        with NamedTemporaryFile(dir=cache_dir, delete=False) as stream:
            temporary = Path(stream.name)
        try:
            with gzip.open(temporary, "wt", encoding="utf-8") as stream:
                print(fetched_at.isoformat(timespec="seconds"), file=stream)
                prices.to_csv(stream)
            temporary.replace(cache)
        finally:
            temporary.unlink(missing_ok=True)
    return prices, fetched_at.isoformat(timespec="seconds"), "cache" if from_cache else "download"


def total_return_prices(prices):
    opening, closing = prices["Open"], prices["Close"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    previous_close = closing.shift(1)
    first_bar = opening.notna() & previous_close.isna()
    overnight = ((opening + distributions) / previous_close).mask(first_bar, 1.0)
    close_index = (overnight * (closing / opening)).cumprod()
    # The opening mark needs only the prior close, current open, and ex-date action.
    open_index = (close_index.shift(1) * overnight).mask(first_bar, 1.0)
    return open_index, close_index


def shrunk_covariance(observations, shrinkage):
    sample = np.atleast_2d(np.cov(observations, rowvar=False, ddof=1))
    diagonal = np.diag(sample.diagonal() + 1e-10)
    return (1 - shrinkage) * sample + shrinkage * diagonal + np.eye(len(sample)) * 1e-10


def posterior_moments(returns, features, outcomes, current, params):
    # Each asset gets its own predictor. Joint residuals supply cross-asset uncertainty.
    training_size, assets, features_count = features.shape
    forecast = np.empty(assets)
    uncertainty_scale = np.empty(assets)
    residuals = np.empty_like(outcomes)
    penalty = params.ridge * np.eye(features_count)
    for asset in range(assets):
        sample = features[:, asset, :]
        center = sample.mean(axis=0)
        scale = np.maximum(sample.std(axis=0), 1e-12)
        predictors = (sample - center) / scale
        latest = (current[asset] - center) / scale
        observed = outcomes[:, asset]
        level = observed.mean()
        gram = (predictors.T @ predictors) / training_size + penalty
        coefficients = solve(gram, predictors.T @ (observed - level) / training_size, assume_a="pos")
        forecast[asset] = level + latest @ coefficients
        residuals[:, asset] = observed - level - predictors @ coefficients
        distance = latest @ solve(gram, latest, assume_a="pos")
        uncertainty_scale[asset] = np.sqrt((1 + distance) * params.forecast_sessions / training_size)

    view_uncertainty = shrunk_covariance(residuals, params.covariance_shrinkage)
    view_uncertainty *= np.outer(uncertainty_scale, uncertainty_scale)
    asset_risk = shrunk_covariance(returns, params.covariance_shrinkage) * params.forecast_sessions
    prior_mean = returns.mean(axis=0) * params.forecast_sessions
    prior_uncertainty = params.tau * asset_risk

    # Theorem 3.2 in gain form, with the identity as the feature observation matrix.
    gain = solve(prior_uncertainty + view_uncertainty, prior_uncertainty, assume_a="pos").T
    mean = prior_mean + gain @ (forecast - prior_mean)
    mean_uncertainty = prior_uncertainty - gain @ prior_uncertainty
    predictive_risk = asset_risk + (mean_uncertainty + mean_uncertainty.T) / 2
    return mean, predictive_risk


def optimize_weights(mean, risk, params):
    size = len(mean)
    variance_penalty = 100 * params.risk_aversion * risk
    scaled_mean = 100 * mean

    def objective(weights):
        return 0.5 * weights @ variance_penalty @ weights - scaled_mean @ weights

    result = minimize(
        objective, np.full(size, 1 / size), method="SLSQP",
        jac=lambda weights: variance_penalty @ weights - scaled_mean,
        bounds=[(0, params.max_weight)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones(size)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    weights = result.x
    if (not result.success or not np.isfinite(weights).all() or abs(weights.sum() - 1) > 1e-8
            or weights.min() < -1e-9 or weights.max() > params.max_weight + 1e-9):
        raise RuntimeError(f"Allocation solver failed: {result.message}")
    weights = np.clip(weights, 0, params.max_weight)
    return weights / weights.sum()


def monthly_targets(open_index, close_index, start, params):
    sessions = close_index.index
    daily_returns = close_index.pct_change(fill_method=None)
    short_average = close_index.rolling(params.short_sessions).mean()
    medium_average = close_index.rolling(params.medium_sessions).mean()
    feature_matrix = np.stack([
        close_index.shift(params.short_sessions) / close_index.shift(params.momentum_sessions) - 1,
        short_average / medium_average - 1,
        daily_returns.rolling(params.medium_sessions).std(),
    ], axis=2)
    # A feature at s forecasts entry at open s+lag through close s+lag+horizon-1.
    label_offset = params.lag_sessions + params.forecast_sessions - 1
    labels = (close_index.shift(-label_offset) / open_index.shift(-params.lag_sessions) - 1).to_numpy()
    daily_returns = daily_returns.to_numpy()
    targets = {}
    months = sessions.to_period("M")
    for fill_index in np.flatnonzero(~months.duplicated() & (sessions >= start)):
        signal_index = fill_index - params.lag_sessions
        feature_stop = signal_index - label_offset + 1
        feature_start = feature_stop - params.training_sessions
        risk_start = signal_index - params.risk_sessions + 1
        if min(feature_start, risk_start) < 0:
            raise RuntimeError(f"Insufficient warm-up for {sessions[fill_index].date()}")
        past_features = feature_matrix[feature_start:feature_stop]
        past_outcomes = labels[feature_start:feature_stop]
        past_returns = daily_returns[risk_start:signal_index + 1]
        current = feature_matrix[signal_index]
        eligible = (np.isfinite(past_features).all(axis=(0, 2)) & np.isfinite(past_outcomes).all(axis=0)
                    & np.isfinite(past_returns).all(axis=0) & np.isfinite(current).all(axis=1))
        if eligible.sum() * params.max_weight < 1:
            raise RuntimeError(f"Too few active sectors on {sessions[signal_index].date()}")
        mean, risk = posterior_moments(past_returns[:, eligible], past_features[:, eligible, :],
                                       past_outcomes[:, eligible], current[eligible], params)
        weights = np.zeros(len(eligible))
        weights[eligible] = optimize_weights(mean, risk, params)
        targets[sessions[fill_index]] = Rebalance(sessions[signal_index],
                                                   sessions[feature_stop - 1 + label_offset], weights)
    return targets


def execute_rebalance(positions, cash, opening, weights, friction):
    open_values = positions * opening
    available = cash + open_values.sum()
    # Fund the new exposure and both frictions from the same opening capital.
    # A small reserve keeps floating-point arithmetic from spending the full balance.
    spendable = available * (1 - 1e-12)

    def remaining(invested):
        return invested + friction * np.abs(weights * invested - open_values).sum() - spendable

    invested = brentq(remaining, 0, spendable, xtol=available * 1e-14)
    target_values = invested * weights
    traded = np.abs(target_values - open_values)
    cash = available - target_values.sum() - friction * traded.sum()
    if cash < 0:
        raise RuntimeError("Opening trades exceeded available cash")
    return target_values / opening, cash, traded.sum() / available, int(np.sum(traded > available * 1e-10))


def simulate(open_index, close_index, targets, friction):
    positions = np.zeros(open_index.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for date, opening, closing in zip(open_index.index, open_index.to_numpy(), close_index.to_numpy()):
        available = np.isfinite(opening)
        if np.any((positions > 0) & ~available):
            raise RuntimeError(f"Open price is unavailable for an existing position on {date.date()}")
        turnover = n_trades = 0
        if date in targets:
            weights = targets[date]
            if np.any((weights > 0) & ~available):
                raise RuntimeError(f"Open price is unavailable for a target on {date.date()}")
            opening = np.where(available, opening, 1.0)
            positions, cash, turnover, n_trades = execute_rebalance(positions, cash, opening, weights, friction)
        value = cash + positions @ np.where(available, closing, 1.0)
        if not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid close valuation on {date.date()}")
        daily_results.append((value / previous_value - 1, turnover, n_trades, cash))
        previous_value = value
    return pd.DataFrame(daily_results, index=open_index.index, columns=["return", "turnover", "n_trades", "cash"])


def run_strategy(open_index, close_index, start, params):
    targets = monthly_targets(open_index, close_index, start, params)
    if start not in targets:
        raise ValueError("The scoring start must be the first trading session of its month")
    trading_targets = {date: target.weights for date, target in targets.items()}
    daily_results = simulate(open_index.loc[start:], close_index.loc[start:], trading_targets, params.friction)
    return daily_results, targets


def metrics(daily_results, cash_proxy):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_proxy.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualization = SESSIONS_PER_YEAR / len(returns)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** annualization - 1),
        "ann_vol": float(scale * returns.std(ddof=1)),
        "sharpe": float(scale * returns.mean() / returns.std(ddof=1)),
        "sharpe_excess": float(scale * excess.mean() / excess.std(ddof=1)),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def look_ahead_check(prices, universe, start, cutoff, params, targets, daily_results, is_results):
    sessions = prices.index
    for fill_date, target in targets.items():
        if (sessions.get_loc(fill_date) - sessions.get_loc(target.signal_date) != params.lag_sessions
                or target.last_label_close > target.signal_date):
            raise RuntimeError(f"Signal or training-label timing violation on {fill_date.date()}")
    pd.testing.assert_frame_equal(daily_results.loc[daily_results.index < cutoff], is_results,
                                  check_exact=True)

    # Replay only what was available by the first OOS opening bell.
    audit_date = next(date for date in targets if date >= cutoff)
    audit_prices = prices.loc[:audit_date].copy()
    audit_open, _ = total_return_prices(audit_prices)
    audit_prices.loc[audit_date, "Close"] *= 1.25
    changed_open, changed_close = total_return_prices(audit_prices)
    pd.testing.assert_series_equal(audit_open.loc[audit_date], changed_open.loc[audit_date])
    changed_targets = monthly_targets(changed_open[universe], changed_close[universe], start, params)
    np.testing.assert_array_equal(targets[audit_date].weights, changed_targets[audit_date].weights)

    # A future split changes the scale of all known bars and distributions together.
    symbol = universe[0]
    for field in PRICE_FIELDS[:-1]:
        audit_prices[(field, symbol)] /= 2
    split_open, split_close = total_return_prices(audit_prices)
    pd.testing.assert_frame_equal(changed_open, split_open, check_exact=True)
    pd.testing.assert_frame_equal(changed_close, split_close, check_exact=True)
    print("LOOK_AHEAD_CHECK: Positive signal lag and matured labels. Bars and ex-date actions available by phase. "
          "Fill-day close and split-scale replay passed. IS prefix matched exactly.")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    for key in ("data_start", "start", "oos_start", "end"):
        config[key] = pd.Timestamp(config[key])
    config["universe"] = {symbol: pd.Timestamp(date) for symbol, date in config["universe"].items()}
    start, cutoff = config["start"], config["oos_start"]
    universe = list(config["universe"])
    benchmark, cash_proxy = config["benchmark"], config["risk_free_proxy"]
    if not (config["data_start"] < start < cutoff < config["end"]):
        raise ValueError("Expected warm-up, then scoring start, OOS start and sample end")
    if len(set([*universe, benchmark, cash_proxy])) != len(universe) + 2:
        raise ValueError("The universe, benchmark and cash proxy must be distinct")
    params = Parameters(**config["execution"], **config["model"])
    initial_assets = sum(date < start for date in config["universe"].values())
    params.validate(initial_assets)
    prices, fetched_at, source = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"DATA_SOURCE: yfinance ({source})")

    is_open, is_close = total_return_prices(prices.loc[prices.index < cutoff])
    is_reference = is_close[cash_proxy].pct_change(fill_method=None)
    is_reference.loc[start] = is_close.loc[start, cash_proxy] / is_open.loc[start, cash_proxy] - 1
    is_results, _ = run_strategy(is_open[universe], is_close[universe], start, params)
    print("ROBUSTNESS (IS only, fixed default): " + json.dumps(metrics(is_results, is_reference), allow_nan=False))
    robustness = config["robustness"]
    variants = [(f"training_sessions={size}", replace(params, training_sessions=size))
                for size in robustness["training_sessions"]]
    multiplier = robustness["friction_multiplier"]
    variants.append((f"friction_x{multiplier:g}", replace(
        params, cost_bps=params.cost_bps * multiplier, slippage_bps=params.slippage_bps * multiplier)))
    tried = {params}
    for label, variant in variants:
        variant.validate(initial_assets)
        if variant in tried:
            raise ValueError(f"Duplicate specification for {label}")
        variant_results, _ = run_strategy(is_open[universe], is_close[universe], start, variant)
        tried.add(variant)
        print(f"ROBUSTNESS ({label}): " + json.dumps(metrics(variant_results, is_reference), allow_nan=False))

    opening, closing = total_return_prices(prices)
    daily_results, targets = run_strategy(opening[universe], closing[universe], start, params)
    look_ahead_check(prices, universe, start, cutoff, params, targets, daily_results, is_results)
    benchmark_results = simulate(opening.loc[start:, [benchmark]], closing.loc[start:, [benchmark]],
                                 {start: np.ones(1)}, params.friction)
    reference = closing[cash_proxy].pct_change(fill_method=None)
    reference.loc[start] = closing.loc[start, cash_proxy] / opening.loc[start, cash_proxy] - 1

    def summarize(daily):
        return {"is": metrics(daily.loc[daily.index < cutoff], reference),
                "oos": metrics(daily.loc[cutoff:], reference), "full": metrics(daily, reference)}

    performance = summarize(daily_results)
    benchmark_performance = summarize(benchmark_results)
    if not (performance["is"]["n_trades"] > 0 and performance["oos"]["n_trades"] > 0):
        raise RuntimeError("The strategy did not generate trades in both scoring periods")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(performance[period], allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: " + json.dumps(benchmark_performance[period], allow_nan=False))
    print(f"EXECUTION_CHECK: {len(targets)} monthly openings, minimum cash {daily_results['cash'].min():.12g}")
    print("RUN_STATUS: 已回测")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    result = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **performance,
        "benchmark": {"ticker": benchmark, **benchmark_performance["full"], **benchmark_performance},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

"""Rolling Ridge views for a cross-asset Black–Litterman portfolio.

Paper: Fanyu Zhao (2023), Portfolio Construction using Black-Litterman Model and Factors.
  https://arxiv.org/abs/2311.04475
  https://arxiv.org/pdf/2311.04475 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/)
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
Research references, with independent implementation:
  PyPortfolioOpt (MIT):
    https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
    https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb
    https://pypi.org/project/pyportfolioopt/
  Riskfolio-Lib (BSD-3-Clause):
    https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ParamsEstimation.py
    https://pypi.org/project/riskfolio-lib/
  LEAN (Apache-2.0, reading reference):
    https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py
"""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import solve
from scipy.optimize import brentq, minimize


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_raw_prices(tickers, start, end):
    """Return the unfiltered yfinance table and its original download time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(repr((sorted(tickers), start, end)).encode()).hexdigest()[:20]
    path = cache_dir / f"yahoo_ohlc_actions_{cache_key}.csv"
    if not path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as transport_cache:
            yf.set_tz_cache_location(transport_cache)
            raw = yf.download(
                tickers, start=start, end=pd.Timestamp(end) + pd.Timedelta(days=1),
                interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True,
                threads=4, progress=False, timeout=12,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily data")
        prices = raw.reindex(columns=pd.MultiIndex.from_product([["Open", "Close"], tickers]))
        if prices.isna().any().any() or raw.index[0] != pd.Timestamp(start) or raw.index[-1] != pd.Timestamp(end):
            raise RuntimeError("Yahoo Finance returned incomplete daily coverage; retry the download")

        # The Yahoo endpoint returns JSON; persist the complete table yfinance exposes as CSV.
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as stream:
            temporary_path = Path(stream.name)
            try:
                stream.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                stream.write(payload)
                stream.close()
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)

    with path.open("rb") as stream:
        prefix, _, fetched_at = stream.readline().decode("ascii").strip().partition("=")
        if prefix != "# fetched_at" or datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError(f"Invalid timestamp in {path}")
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketMoves:
    opening_gap: pd.DataFrame
    intraday: pd.DataFrame
    cash_yield: pd.DataFrame
    close_gross: pd.DataFrame
    open_gross: pd.DataFrame


def market_moves(raw, tickers):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected a strictly ordered daily market calendar")
    opening = raw["Open"].loc[:, tickers]
    closing = raw["Close"].loc[:, tickers]
    dividends = raw["Dividends"].reindex(columns=tickers, fill_value=0.0)
    gains = pd.DataFrame(0.0, index=raw.index, columns=tickers)
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=tickers, fill_value=0.0)
    splits = raw["Stock Splits"].reindex(columns=tickers, fill_value=0.0)
    all_fields = pd.concat([opening, closing, dividends, gains, splits], axis=1)
    if (not np.isfinite(all_fields.to_numpy()).all() or (opening <= 0).any().any()
            or (closing <= 0).any().any() or (pd.concat([dividends, gains, splits], axis=1) < 0).any().any()):
        raise ValueError("Missing or invalid Yahoo OHLC or corporate actions in the common calendar")

    # Yahoo expresses prices and actions in the same split-normalized units.
    distributions = dividends + gains
    previous_close = closing.shift(1)
    return MarketMoves(
        opening_gap=opening / previous_close,
        intraday=closing / opening,
        cash_yield=distributions / previous_close,
        close_gross=(closing + distributions) / previous_close,
        open_gross=(opening + distributions) / opening.shift(1),
    )


@dataclass(frozen=True)
class ModelInputs:
    daily_excess: np.ndarray
    features: np.ndarray
    cumulative_open_log: np.ndarray


def build_model_inputs(moves, universe, benchmark, risk_free, model):
    predictors = moves.close_gross.loc[:, [*universe, benchmark]]
    log_gross = np.log(predictors)
    log_excess = log_gross.sub(np.log(moves.close_gross[risk_free]), axis=0)
    features = [log_excess.rolling(days).sum() for days in model["return_feature_sessions"]]
    features.append(log_gross.rolling(model["volatility_feature_sessions"]).std())
    daily_excess = predictors[universe].sub(moves.close_gross[risk_free], axis=0)
    cumulative_open_log = np.log(moves.open_gross[[*universe, risk_free]]).fillna(0.0).cumsum()
    return ModelInputs(
        daily_excess.to_numpy(), pd.concat(features, axis=1).to_numpy(), cumulative_open_log.to_numpy(),
    )


def ridge_predict(features, targets, queries, penalty):
    center = features.mean(axis=0)
    scale = np.maximum(features.std(axis=0), 1e-8)
    standardized = (features - center) / scale
    baseline = targets.mean(axis=0)
    gram = standardized.T @ standardized / len(standardized)
    gram.flat[::len(gram) + 1] += penalty
    cross = standardized.T @ (targets - baseline) / len(standardized)
    coefficients = solve(gram, cross, assume_a="pos")
    return baseline + ((queries - center) / scale) @ coefficients


def ridge_views(inputs, signal_day, horizon, lag, covariance, model):
    # A label starts at its planned entry open and matures at the next rebalance open.
    last_labeled = signal_day - lag - horizon
    train_days = np.arange(last_labeled - model["train_sessions"] + 1, last_labeled + 1)
    if train_days[0] < 0:
        raise ValueError("Insufficient warm-up for the first Ridge fit")
    features = inputs.features[train_days]
    if not np.isfinite(features).all():
        raise ValueError("Insufficient feature history for the first Ridge fit")
    entry = train_days + lag
    exit_days = entry + horizon
    gross_changes = np.expm1(inputs.cumulative_open_log[exit_days] - inputs.cumulative_open_log[entry])
    targets = gross_changes[:, :-1] - gross_changes[:, -1:]

    fold_size = model["calibration_views_per_fold"]
    calibration_count = model["calibration_folds"] * fold_size
    anchors = len(features) - 1 - horizon * np.arange(calibration_count - 1, -1, -1)
    penalty = model["ridge_penalty"]
    errors = []
    for validation in anchors.reshape(-1, fold_size):
        # Fit once before this fold; each training exit has already opened.
        train_stop = validation[0] - lag - horizon + 1
        if train_stop < 2:
            raise ValueError("Insufficient mature labels for forward calibration")
        prediction = ridge_predict(features[:train_stop], targets[:train_stop], features[validation], penalty)
        errors.append(targets[validation] - prediction)

    residuals = np.concatenate(errors)
    error_moment = residuals.T @ residuals / calibration_count
    shrink = model["view_error_shrinkage"]
    floor = model["view_variance_floor_fraction"] * np.diag(covariance)
    reference = np.diag(np.maximum(np.diag(error_moment), floor))
    omega = ((1.0 - shrink) * error_moment + shrink * reference) / calibration_count
    view = ridge_predict(features, targets, inputs.features[signal_day], penalty)
    return view, omega


def mean_variance(expected, covariance, model, initial):
    risk_aversion = model["risk_aversion"]
    max_weight = model["max_weight"]
    variance_cost = risk_aversion * covariance
    scale = 1.0 / max(float(np.max(np.abs(expected))), float(np.max(np.diag(variance_cost))), 1e-8)
    gradient = lambda weights: scale * (variance_cost @ weights - expected)
    solution = minimize(
        lambda weights: scale * (0.5 * weights @ variance_cost @ weights - weights @ expected),
        initial, jac=gradient, method="SLSQP", bounds=[(0.0, max_weight)] * len(initial),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-11, "maxiter": 200},
    )
    weights = solution.x
    if (not solution.success or not np.isfinite(weights).all() or abs(weights.sum() - 1.0) > 1e-9
            or weights.min() < -1e-9 or weights.max() > max_weight + 1e-9):
        raise RuntimeError(f"Mean-variance optimizer failed: {solution.message}")
    return np.clip(weights, 0.0, max_weight)


def target_weights(inputs, signal_day, horizon, lag, model, use_views):
    window = model["covariance_sessions"]
    if signal_day < window:
        raise ValueError("Insufficient warm-up for covariance")
    returns = inputs.daily_excess[signal_day - window + 1:signal_day + 1]
    covariance = horizon * np.cov(returns, rowvar=False)
    shrink = model["covariance_shrinkage"]
    covariance = (1.0 - shrink) * covariance + shrink * np.diag(np.diag(covariance))
    equal = np.full(returns.shape[1], 1.0 / returns.shape[1])
    prior_weights = mean_variance(horizon * returns.mean(axis=0), covariance, model, equal)
    if not use_views:
        return prior_weights

    prior = model["risk_aversion"] * (covariance @ prior_weights)
    prior_uncertainty = model["tau"] * covariance
    views, omega = ridge_views(inputs, signal_day, horizon, lag, covariance, model)
    # With one absolute view per asset, the picking matrix is the identity.
    gain = solve(prior_uncertainty + omega, prior_uncertainty, assume_a="pos").T
    posterior = prior + gain @ (views - prior)
    predictive_covariance = covariance + prior_uncertainty - gain @ prior_uncertainty
    predictive_covariance = (predictive_covariance + predictive_covariance.T) * 0.5
    return mean_variance(posterior, predictive_covariance, model, prior_weights)


def rebalance(open_positions, cash, weights, friction):
    before = open_positions.sum() + cash
    # Solve for the post-cost base so buys use only available cash and sale proceeds.
    def cost_balance(after):
        return after + friction * np.abs(after * weights - open_positions).sum() - before

    after = brentq(cost_balance, 0.0, before, xtol=1e-14)
    targets = after * weights
    changes = targets - open_positions
    notionals = np.abs(changes)
    remaining = cash - changes.sum() - friction * notionals.sum()
    if remaining < -1e-12 * before:
        raise RuntimeError("Rebalance would create negative cash")
    executed = int(np.count_nonzero(notionals > 1e-10 * before))
    return targets, max(0.0, remaining), notionals.sum() / before, executed


def simulate(moves, tickers, first, last, targets, friction):
    opening_gap = moves.opening_gap[tickers].to_numpy()
    intraday = moves.intraday[tickers].to_numpy()
    cash_yield = moves.cash_yield[tickers].to_numpy()
    positions = np.zeros(len(tickers))
    cash = previous_value = 1.0
    rows = []
    for day in range(first, last + 1):
        cash += positions @ cash_yield[day]
        positions *= opening_gap[day]
        traded = turnover = 0
        if day in targets:
            positions, cash, turnover, traded = rebalance(positions, cash, targets[day], friction)
        positions *= intraday[day]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, traded))
        previous_value = value

    return pd.DataFrame(rows, index=moves.intraday.index[first:last + 1], columns=["return", "turnover", "n_trades"])


def simulated_strategy(moves, inputs, config, first, last, model, friction, use_views=True):
    execution = config["execution"]
    horizon = execution["rebalance_sessions"]
    lag = execution["signal_lag_sessions"]
    targets = {
        day: target_weights(inputs, day - lag, horizon, lag, model, use_views)
        for day in range(first, last + 1, horizon)
    }
    return simulate(moves, config["universe"], first, last, targets, friction)


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A performance period requires at least two sessions")
    if not np.isfinite(returns).all() or (returns <= -1).any():
        raise ValueError("Invalid simulated returns")
    excess = returns - risk_free.loc[returns.index]
    cumulative = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(cumulative[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualizer * vol),
        "sharpe": float(annualizer * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    tickers = [*config["universe"], benchmark, risk_free_proxy]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) * 1e-4
    if (len(set(tickers)) != len(tickers) or len(config["universe"]) < 2
            or execution["signal_lag_sessions"] < 1 or execution["rebalance_sessions"] < 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0.0
            or not 0.0 <= friction <= friction * robustness["cost_multiplier"] < 1.0
            or not 1.0 / len(config["universe"]) <= model["max_weight"] <= 1.0
            or min([model["ridge_penalty"], *robustness["ridge_penalties"]]) <= 0.0):
        raise ValueError("Invalid universe, lag, rebalance schedule, costs or model parameters")

    raw, fetched_at = fetch_raw_prices(tickers, dates["warmup_start"], dates["end"])
    moves = market_moves(raw, tickers)
    first, split, last = (raw.index.get_loc(pd.Timestamp(dates[key])) for key in ("start", "oos_start", "end"))
    if not execution["signal_lag_sessions"] < first < split < last:
        raise ValueError("Expected warm-up followed by ordered IS and OOS dates")
    inputs = build_model_inputs(moves, config["universe"], benchmark, risk_free_proxy, model)
    risk_free = moves.close_gross[risk_free_proxy] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-normalized OHLC; "
          "ex-date distributions enter total returns and simulation cash")
    print("ROBUSTNESS (IS only)")
    trials = 0
    for penalty in robustness["ridge_penalties"]:
        trial = simulated_strategy(moves, inputs, config, first, split - 1, {**model, "ridge_penalty": penalty}, friction)
        print(f"  Ridge penalty {penalty:g}: {json.dumps(metrics(trial, risk_free), allow_nan=False)}")
        trials += 1
    prior_only = simulated_strategy(moves, inputs, config, first, split - 1, model, friction, use_views=False)
    print(f"  Markowitz prior only: {json.dumps(metrics(prior_only, risk_free), allow_nan=False)}")
    costly = simulated_strategy(moves, inputs, config, first, split - 1, model, friction * robustness["cost_multiplier"])
    print(f"  Friction x{robustness['cost_multiplier']:g}: {json.dumps(metrics(costly, risk_free), allow_nan=False)}")
    trials += 2

    official = simulated_strategy(moves, inputs, config, first, last, model, friction)
    trials += 1
    baseline = simulate(moves, [benchmark], first, last, {first: np.ones(1)}, friction)
    is_count = split - first
    results = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        "is": metrics(official.iloc[:is_count], risk_free),
        "oos": metrics(official.iloc[is_count:], risk_free),
        "full": metrics(official, risk_free),
        "benchmark": metrics(baseline, risk_free),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos", "benchmark")) < 1:
        raise RuntimeError("The strategy or benchmark generated no simulated trades in a required period")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: completed signal close precedes fill open; open-based sizing; spot ETF bars "
          "and ex-date cash flows; split-normalized price ratios; matured forward labels; "
          "fixed specification with IS-only variants and sequential OOS refits.")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print(f"BENCHMARK {benchmark} IS: {json.dumps(metrics(baseline.iloc[:is_count], risk_free), allow_nan=False)}")
    print(f"BENCHMARK {benchmark} OOS: {json.dumps(metrics(baseline.iloc[is_count:], risk_free), allow_nan=False)}")
    print(f"BENCHMARK {benchmark} FULL: {json.dumps(results['benchmark'], allow_nan=False)}")
    print("STATUS: 已回测")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

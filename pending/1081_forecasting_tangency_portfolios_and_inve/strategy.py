"""C534. Forecast efficient-frontier coefficients and project the tangency point.

Nolan Alexander and William Scherer (2026 arXiv; 2023 proceedings),
Forecasting Tangency Portfolios and Investing in the Minimum Euclidean Distance
Portfolio to Maximize Out-of-Sample Sharpe Ratios (CC BY 4.0).
https://arxiv.org/abs/2604.03948
https://arxiv.org/pdf/2604.03948
https://www.mdpi.com/2673-4591/39/1/34
https://creativecommons.org/licenses/by/4.0/

Read-only implementation references (MIT; independently written code):
https://github.com/nolanalexander/efficient-frontier-coefficients
https://github.com/nolanalexander/efficient-frontier-coefficients/blob/main/LICENSE
https://github.com/PyPortfolio/PyPortfolioOpt
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pyportfolioopt.readthedocs.io/en/latest/MeanVariance.html
https://pypi.org/project/pyportfolioopt/

Data source: Yahoo Finance via yfinance, daily ETF bars and distributions and ^IRX.
https://finance.yahoo.com/
https://finance.yahoo.com/quote/%5EIRX/
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize, minimize_scalar
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_tables(missing, history_start, end_exclusive, directory):
    import yfinance as yf

    # Keep yfinance's transient session files beside the CSVs during downloads.
    with TemporaryDirectory(dir=directory, prefix="yfinance-") as scratch:
        yf.set_tz_cache_location(scratch)
        for symbol, cache in missing.items():
            frame = yf.Ticker(symbol).history(
                start=history_start, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, timeout=12,
            )
            if frame.empty:
                raise RuntimeError(f"Yahoo Finance returned no rows for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            raw_csv = frame.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=directory, suffix=".tmp", delete=False) as raw_file:
                raw_file.write(f"# fetched_at={fetched_at}\n".encode() + raw_csv)
                temporary = Path(raw_file.name)
            temporary.replace(cache)


def fetch_data(symbols, history_start, end):
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    history_start = pd.Timestamp(history_start).date().isoformat()
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    paths = {}
    for symbol in symbols:
        if re.fullmatch(r"\^?[A-Z][A-Z0-9.-]*", symbol) is None:
            raise ValueError(f"Invalid Yahoo ticker: {symbol}")
        paths[symbol] = directory / f"{symbol}_{history_start}_{end_exclusive}.csv"
    missing = {symbol: cache for symbol, cache in paths.items() if not cache.exists()}
    if missing:
        download_tables(missing, history_start, end_exclusive, directory)

    tables = {}
    for symbol, cache in paths.items():
        with cache.open("rb") as raw_file:
            header = raw_file.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {cache}")
            fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
            tables[symbol] = (pd.read_csv(raw_file, index_col=0), fetched_at)
    return tables
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    risk_free: pd.Series

    def through(self, end):
        return MarketData(self.opens.loc[:end], self.closes.loc[:end],
                          self.distributions.loc[:end], self.risk_free.loc[:end])


@dataclass(frozen=True)
class ModelSpec:
    predictor_window: int
    frontier_window: int
    min_training_rows: int
    covariance_shrinkage: float
    frontier_grid_points: int
    persistence: bool = False


def prepare_data(tables, universe, risk_free_ticker, yield_lag):
    dated = {}
    for symbol, (raw, _) in tables.items():
        frame = raw.copy()
        # Preserve the exchange's session date through daylight-saving changes.
        frame.index = pd.to_datetime(frame.index.str[:10], format="%Y-%m-%d")
        if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
            raise ValueError(f"Unsorted or repeated market dates for {symbol}")
        dated[symbol] = frame

    sessions = dated[universe[0]].index
    for symbol in universe:
        if not dated[symbol].index.equals(sessions):
            raise ValueError(f"ETF session coverage does not match for {symbol}")
    opens = pd.DataFrame({symbol: dated[symbol]["Open"] for symbol in universe})
    closes = pd.DataFrame({symbol: dated[symbol]["Close"] for symbol in universe})
    distributions = pd.DataFrame({
        symbol: dated[symbol]["Dividends"] + dated[symbol].get("Capital Gains", 0.0)
        for symbol in universe
    })
    for name, frame in (("open", opens), ("close", closes), ("distribution", distributions)):
        if not np.isfinite(frame.to_numpy()).all():
            raise ValueError(f"Nonfinite ETF {name}")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("ETF prices must be positive and cash distributions nonnegative")

    # Yield is an annual percentage quote. Carry missing quotes forward only.
    yield_close = dated[risk_free_ticker]["Close"].reindex(sessions).ffill(limit=5)
    risk_free = yield_close.shift(yield_lag) / (100 * SESSIONS_PER_YEAR)
    return MarketData(opens, closes, distributions, risk_free)


def rolling_frontiers(log_returns, window, shrinkage):
    """Estimate trailing moments and the paper's unconstrained frontier coefficients."""
    n, assets = log_returns.shape
    means = np.full((n, assets), np.nan)
    covariances = np.full((n, assets, assets), np.nan)
    coefficients = np.full((n, 3), np.nan)
    ones = np.ones(assets)
    for close in range(window, n):
        sample = log_returns[close - window + 1:close + 1]
        mean = sample.mean(axis=0)
        cov = np.cov(sample, rowvar=False)
        cov = (1 - shrinkage) * cov + shrinkage * np.diag(np.diag(cov))
        precision_ones = np.linalg.solve(cov, ones)
        gmv_variance = 1 / precision_ones.sum()
        gmv_return = (precision_ones @ mean) * gmv_variance
        centered = mean - gmv_return
        curvature = np.sqrt(centered @ np.linalg.solve(cov, centered))
        means[close], covariances[close] = mean, cov
        coefficients[close] = gmv_return, np.sqrt(gmv_variance), curvature
    return means, covariances, coefficients


def predict_frontier(predictors, short_coefs, close, spec):
    # The feature at s is paired with a trailing label at s+h, built from (s, s+h].
    horizon = spec.frontier_window
    first = spec.predictor_window
    stop = close - horizon + 1
    if stop - first < spec.min_training_rows:
        raise ValueError("Insufficient matured coefficient labels before the first signal")
    train_x = predictors[first:stop]
    train_y = short_coefs[first + horizon:stop + horizon]
    feature_groups = ((0,), (1,), (1, 2))
    values = []
    for column, features in enumerate(feature_groups):
        design = np.column_stack((np.ones(len(train_x)), train_x[:, features]))
        beta = np.linalg.lstsq(design, train_y[:, column], rcond=None)[0]
        current = np.r_[1.0, predictors[close, list(features)]]
        values.append(current @ beta)
    return np.asarray(values)


def tangency_point(coefficients, risk_free):
    """Return the finite tangency point on the upper branch, when it exists."""
    gmv_return, volatility, curvature = coefficients
    gap = gmv_return - risk_free
    if not np.isfinite(coefficients).all() or gap <= 1e-10 or min(volatility, curvature) <= 0:
        return None
    distance = (curvature * volatility) ** 2 / gap
    return np.array([gmv_return + distance, np.hypot(volatility, distance / curvature)])


def minimum_variance(covariance, initial, constraints):
    """Solve a long-only minimum-variance problem with supplied linear constraints."""
    scaled_cov = covariance / max(np.diag(covariance))
    result = minimize(
        lambda weights: weights @ scaled_cov @ weights,
        initial,
        jac=lambda weights: 2 * scaled_cov @ weights,
        method="SLSQP",
        bounds=[(0, 1)] * len(initial),
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Minimum-variance solve failed: {result.message}")
    weights = np.clip(result.x, 0.0, 1.0)
    weights /= weights.sum()
    if not all(abs(item["fun"](weights)) <= 1e-7 for item in constraints):
        raise RuntimeError("Minimum-variance solve did not meet the linear constraints")
    return weights


def project_onto_frontier(mean, covariance, point, grid_points):
    size = len(mean)
    budget = {"type": "eq", "fun": lambda weights: weights.sum() - 1,
              "jac": lambda weights: np.ones_like(weights)}
    gmv = minimum_variance(covariance, np.full(size, 1 / size), [budget])
    if point is None:
        return gmv
    low = mean @ gmv
    high = mean.max()
    if high - low <= 1e-10:
        return gmv

    upper = np.zeros(size)
    top = np.flatnonzero(mean == high)
    if len(top) == 1:
        upper[top[0]] = 1.0
    else:
        tied_covariance = covariance[np.ix_(top, top)]
        upper[top] = minimum_variance(tied_covariance, np.full(len(top), 1 / len(top)), [budget])
    normalized_mean = (mean - low) / (high - low)

    def evaluate(fraction):
        if fraction == 0:
            weights = gmv
        elif fraction == 1:
            weights = upper
        else:
            target = {"type": "eq", "fun": lambda w: normalized_mean @ w - fraction,
                      "jac": lambda w: normalized_mean}
            initial = (1 - fraction) * gmv + fraction * upper
            weights = minimum_variance(covariance, initial, [budget, target])
        coords = np.array([mean @ weights, np.sqrt(weights @ covariance @ weights)])
        # Squared Euclidean distance with the target-only constant removed.
        return coords @ (coords - 2 * point), weights

    grid = np.linspace(0, 1, grid_points)
    evaluated = [evaluate(fraction) for fraction in grid]
    candidates = evaluated.copy()
    for i, (score, _) in enumerate(evaluated):
        left, right = max(0, i - 1), min(i + 1, len(grid) - 1)
        if score <= min(evaluated[left][0], evaluated[right][0]):
            result = minimize_scalar(lambda fraction: evaluate(fraction)[0], method="bounded",
                                     bounds=(grid[left], grid[right]), options={"xatol": 1e-6})
            if not result.success:
                raise RuntimeError("Efficient-frontier distance refinement failed")
            candidates.append(evaluate(result.x))
    return min(candidates, key=lambda pair: pair[0])[1]


def make_targets(data, spec, start, lag):
    dates = data.closes.index
    log_returns = np.log((data.closes + data.distributions) / data.closes.shift()).to_numpy()
    means, covariances, short_coefs = rolling_frontiers(log_returns, spec.frontier_window,
                                                         spec.covariance_shrinkage)
    if not spec.persistence:
        long_means, _, long_coefs = rolling_frontiers(log_returns, spec.predictor_window,
                                                      spec.covariance_shrinkage)
        predictors = np.column_stack((long_coefs[:, :2], long_means.mean(axis=1)))
    targets = {}
    fallbacks = 0
    months = dates.to_period("M")
    for close in np.flatnonzero(months[1:] != months[:-1]) + 1:
        fill = close + lag
        if dates[close] < start or fill >= len(dates):
            continue
        if spec.persistence:
            coeffs = short_coefs[close]
        else:
            coeffs = predict_frontier(predictors, short_coefs, close, spec)
        risk_free = data.risk_free.iloc[close]
        if not np.isfinite(risk_free) or risk_free <= -1:
            raise ValueError(f"Missing or invalid lagged yield for {dates[close]:%F}")
        point = tangency_point(coeffs, np.log1p(risk_free))
        fallbacks += point is None
        targets[dates[fill]] = project_onto_frontier(means[close], covariances[close], point,
                                                      spec.frontier_grid_points)
    return targets, fallbacks


def rebalance(open_prices, positions, cash, weights, friction):
    old_values = positions * open_prices
    open_value = cash + old_values.sum()
    old_fractions = old_values / open_value

    # Find the investable opening value after financing both sells and buys with fees.
    def funding_gap(remaining):
        turnover = np.abs(weights * remaining - old_fractions).sum()
        return remaining + friction * turnover - 1

    remaining = brentq(funding_gap, 0, 1, xtol=1e-14)
    target_values = weights * (open_value * remaining)
    changes = target_values - old_values
    sells = np.maximum(-changes, 0)
    buys = np.maximum(changes, 0)
    available = cash + sells.sum() * (1 - friction)
    buy_cost = buys.sum() * (1 + friction)
    if buy_cost > available:
        buys *= available / buy_cost
    cash = max(0.0, available - buys.sum() * (1 + friction))
    positions = (old_values - sells + buys) / open_prices
    traded = (sells + buys) / open_value
    return positions, cash, traded.sum(), int(np.count_nonzero(traded > 1e-10))


def simulate(data, start, targets, friction):
    dates = data.closes.loc[start:].index
    opens = data.opens.loc[dates].to_numpy()
    closes = data.closes.loc[dates].to_numpy()
    distributions = data.distributions.loc[dates].to_numpy()
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    rows = []
    for i, date in enumerate(dates):
        # Entitlement belongs to the position carried from the prior close.
        opening_weights = targets.get(date)
        before_open = positions
        turnover = trades = 0
        if opening_weights is not None:
            positions, cash, turnover, trades = rebalance(opens[i], positions, cash, opening_weights, friction)
        cash += before_open @ distributions[i]
        value = cash + positions @ closes[i]
        if cash < 0 or value <= 0 or not np.isfinite(value):
            raise RuntimeError(f"Invalid cash or portfolio value at {date:%F}")
        rows.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions and a finite daily yield")
    path = np.cumprod(1 + returns)
    peak = np.maximum.accumulate(np.r_[1.0, path])[1:]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annualizer * daily_vol),
        "sharpe": float(annualizer * returns.mean() / daily_vol) if daily_vol else 0.0,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float((path / peak - 1).min()),
        "total_return": float(path[-1] - 1),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    history_start, start, cutoff, end = (pd.Timestamp(config[key]) for key in ("history_start", "start", "is_end", "end"))
    if not history_start < start < cutoff < end:
        raise ValueError("Configure history_start < start < is_end < end")
    if len(universe) < 2 or len(set(universe)) != len(universe) or risk_free_ticker in universe:
        raise ValueError("Configure two or more distinct ETFs and a separate yield ticker")
    lag, yield_lag = config["signal_lag_sessions"], config["risk_free_lag_sessions"]
    if any(type(item) is not int or item < 1 for item in (lag, yield_lag)):
        raise ValueError("Signal and yield lags must be positive integers")
    if min(config["cost_bps"], config["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative")
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    if not 0 <= friction < 1:
        raise ValueError("Total one-way friction must be below 10000 bps")
    if config["benchmark"] != "equal_weight_monthly":
        raise ValueError("This strategy uses the equal_weight_monthly benchmark")
    spec = ModelSpec(config["predictor_window"], config["frontier_window"], config["min_training_rows"],
                     config["covariance_shrinkage"], config["frontier_grid_points"])
    windows = [spec.frontier_window, *config["robustness_windows"]]
    if min(spec.predictor_window, *windows) < 2 or len(windows) != len(set(windows)):
        raise ValueError("Lookbacks must be at least two sessions with distinct frontier variants")
    if not 0 < spec.covariance_shrinkage <= 1 or spec.frontier_grid_points < 3 or spec.min_training_rows < 4:
        raise ValueError("Check covariance shrinkage, grid size, and minimum training rows")

    tables = fetch_data([*universe, risk_free_ticker], config["history_start"], end)
    data = prepare_data(tables, universe, risk_free_ticker, yield_lag)
    first, last = data.closes.index[[0, -1]]
    if not (history_start <= first <= history_start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= last <= end):
        raise ValueError("Yahoo Finance data do not cover the configured date range")
    fetched_at = max(timestamp for _, timestamp in tables.values())
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-normalized Open/Close and explicit cash distributions")

    trials = 0
    in_sample = data.through(cutoff)
    variants = [(f"frontier_and_forecast_window={window}", replace(spec, frontier_window=window))
                for window in config["robustness_windows"]]
    variants.append(("persistence_forecast", replace(spec, persistence=True)))
    print("ROBUSTNESS (IS only)")
    for name, variant in variants:
        targets, _ = make_targets(in_sample, variant, start, lag)
        variant_results = simulate(in_sample, start, targets, friction)
        trials += 1
        print(f"  {name}: {json.dumps(metrics(variant_results, in_sample.risk_free), allow_nan=False)}")

    targets, fallbacks = make_targets(data, spec, start, lag)
    daily_results = simulate(data, start, targets, friction)
    trials += 1
    equal_weights = np.full(len(universe), 1 / len(universe))
    benchmark_results = simulate(data, start, dict.fromkeys(targets, equal_weights), friction)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(), "end": last.date().isoformat()},
    }
    benchmark_metrics = {}
    periods = {"is": daily_results.index[daily_results.index <= cutoff],
               "oos": daily_results.index[daily_results.index > cutoff], "full": daily_results.index}
    for period, dates in periods.items():
        results[period] = metrics(daily_results.loc[dates], data.risk_free)
        benchmark_metrics[period] = metrics(benchmark_results.loc[dates], data.risk_free)
        print(f"{period.upper()} ({dates[0]:%F} to {dates[-1]:%F}): {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {period.upper()}: {json.dumps(benchmark_metrics[period], allow_nan=False)}")
    results["benchmark"] = benchmark_metrics["full"]
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The official configuration must produce fills in both periods")
    print(f"TANGENCY_FALLBACKS: {fallbacks}/{len(targets)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("确有交易 | 已回测 | 待审查")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

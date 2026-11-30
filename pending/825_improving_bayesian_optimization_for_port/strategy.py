"""Adaptive TPE calibration for a long-only cross-asset ETF portfolio.

Paper: Zinuo You, John Cartlidge, Karen Elliott, Menghan Ge, Daniel Gold (2025),
Improving Bayesian Optimization for Portfolio Management with an Adaptive Scheduling.
https://arxiv.org/abs/2504.13529 and https://arxiv.org/html/2504.13529v4 (CC BY 4.0, v4).

Reference implementations, consulted for method only:
https://github.com/pixelhero98/TPE-AS (no code license declared)
https://raw.githubusercontent.com/pixelhero98/TPE-AS/main/src/tpeas/custom_tpe.py (no code license declared)
https://raw.githubusercontent.com/pixelhero98/TPE-AS/main/src/tpeas/objective.py (no code license declared)
https://github.com/optuna/optuna (MIT)
https://github.com/optuna/optuna/blob/master/optuna/samplers/_tpe/sampler.py (MIT)
https://optuna.readthedocs.io/en/v4.0.0/tutorial/10_key_features/003_efficient_optimization_algorithms.html (MIT)
https://pypi.org/project/optuna/ (MIT)

Data source: Yahoo Finance via yfinance, https://github.com/ranaroussi/yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html (Apache-2.0).
"""

import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


# --- DATA FETCH (network) ---
def load_raw_tables(symbols, start, end):
    """Return unmodified yfinance tables and the creation time of each CSV snapshot."""
    from curl_cffi import Session
    from yfinance.scrapers.history import PriceHistory

    class FinanceChartSession(Session):
        def get(self, url, **kwargs):
            if not re.fullmatch(r"https://query2\.finance\.yahoo\.com/v8/finance/chart/[A-Z]{1,5}", url):
                raise ValueError(f"Unexpected Yahoo chart URL: {url}")
            response = super().get(url, **kwargs)
            if response.status_code != 200:
                raise RuntimeError(f"Yahoo chart returned HTTP {response.status_code} for {url}")
            return response

        cache_get = get  # Historical chart calls use this hook. The CSV is the cache.

    folder = Path("data_cache")
    folder.mkdir(exist_ok=True)
    tables, timestamps = {}, {}
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    with FinanceChartSession(impersonate="chrome", allow_redirects=False) as session:
        for symbol in symbols:
            if not re.fullmatch(r"[A-Z]{1,5}", symbol):
                raise ValueError(f"Expected a US ETF symbol, received {symbol!r}")
            path = folder / f"{symbol}_{start.date()}_{end.date()}_split_only.csv"
            if not path.exists():
                # PriceHistory uses the public chart JSON and parses it into a daily table.
                # Pass only the chart transport to avoid cookie, consent and timezone lookups.
                history = PriceHistory(session, symbol, "America/New_York", session=session)
                table = history.history(
                    start=start.date().isoformat(), end=end_exclusive, interval="1d",
                    auto_adjust=False, actions=True, keepna=True, repair=False,
                    timeout=10,
                )
                if table.empty or table[["Open", "Close"]].isna().any().any():
                    raise ValueError(f"Yahoo chart has missing prices for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=folder, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    try:
                        temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                        temporary.write(csv_bytes)
                        temporary.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)
            with path.open("rb") as snapshot:
                header = snapshot.readline().decode("ascii").strip()
                if not header.startswith("# fetched_at="):
                    raise ValueError(f"Missing fetch timestamp in {path}")
                fetched_at = header.removeprefix("# fetched_at=")
                if datetime.fromisoformat(fetched_at).utcoffset() is None:
                    raise ValueError(f"Missing timestamp offset in {path}")
                timestamps[symbol] = fetched_at
                tables[symbol] = pd.read_csv(snapshot, index_col=0)
    return tables, timestamps
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    fast_days: int
    slow_days: int
    covariance_shrinkage: float
    risk_aversion: float


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opening: np.ndarray
    closing: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray


@dataclass(frozen=True)
class Trial:
    point: int
    mean_sharpe: float
    sharpe_variance: float
    importance: float

    def score(self, penalty):
        return self.mean_sharpe - penalty * self.sharpe_variance * self.importance ** 2


def prepare_market(tables, symbols, start, end):
    prices = []
    for symbol in symbols:
        frame = tables[symbol].copy(deep=False)
        frame.index = pd.DatetimeIndex(frame.index.astype(str).str.slice(0, 10))
        frame = frame.loc[(frame.index >= start) & (frame.index <= end)]
        if not frame.index.is_monotonic_increasing or not frame.index.is_unique:
            raise ValueError(f"Unexpected date ordering for {symbol}")
        prices.append(frame)
    dates = prices[0].index
    if len(dates) < 2 or dates[0] - start > pd.Timedelta(days=4) or end - dates[-1] > pd.Timedelta(days=4):
        raise ValueError("Market data does not cover the requested date range")
    if any(not frame.index.equals(dates) for frame in prices[1:]):
        raise ValueError("ETF session dates differ. Inspect the raw snapshots for missing rows.")

    opening = np.column_stack([frame["Open"] for frame in prices])
    closing = np.column_stack([frame["Close"] for frame in prices])
    distributions = np.column_stack([
        frame["Dividends"] + frame.get("Capital Gains", 0.0) for frame in prices
    ])
    if (not all(np.isfinite(values).all() for values in (opening, closing, distributions))
            or np.any(opening <= 0) or np.any(closing <= 0) or np.any(distributions < 0)):
        raise ValueError("Market prices or distributions are invalid")
    returns = np.zeros_like(closing)
    returns[1:] = (closing[1:] + distributions[1:]) / closing[:-1] - 1.0
    return Market(dates, opening, closing, distributions, returns)


def rebalance_sessions(dates, start):
    first = int(dates.searchsorted(start))
    months = dates.to_period("M")
    return [first, *(first + 1 + np.flatnonzero(months[first + 1:] != months[first:-1]))]


def portfolio_weights(close_index, model, relative_log_growth, relative_returns, config):
    allocation = config["allocation"]
    covariance_days = allocation["covariance_days"]
    if close_index < max(model.slow_days, covariance_days):
        raise ValueError("Increase the data warmup for the configured signal lookbacks")

    annualization = config["annualization_sessions"]
    current = relative_log_growth[close_index]
    fast = (current - relative_log_growth[close_index - model.fast_days]) / model.fast_days
    slow = (current - relative_log_growth[close_index - model.slow_days]) / model.slow_days
    expected = allocation["trend_multiplier"] * annualization * (fast + slow) / 2.0
    history = relative_returns[close_index - covariance_days + 1:close_index + 1]
    covariance = annualization * np.atleast_2d(np.cov(history, rowvar=False))
    covariance = ((1.0 - model.covariance_shrinkage) * covariance
                  + model.covariance_shrinkage * np.diag(np.diag(covariance)))
    risk = model.risk_aversion * covariance
    size = expected.size
    result = minimize(
        lambda w: 0.5 * w @ risk @ w - expected @ w,
        np.zeros(size), jac=lambda w: risk @ w - expected,
        method="SLSQP", bounds=[(0.0, allocation["max_risk_asset_weight"])] * size,
        constraints={"type": "ineq", "fun": lambda w: 1.0 - w.sum(), "jac": lambda w: -np.ones(size)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, allocation["max_risk_asset_weight"])
    weights /= max(1.0, weights.sum())
    return np.append(weights, max(0.0, 1.0 - weights.sum()))


def strategy_targets(market, config, model, frozen_model=None, fit_end=None):
    # The final column is BIL. Relative log growth uses only ratios of past prices.
    log_growth = np.cumsum(np.log1p(market.returns), axis=0)
    relative_log_growth = log_growth[:, :-1] - log_growth[:, [-1]]
    relative_returns = market.returns[:, :-1] - market.returns[:, [-1]]
    lag = config["signal_lag_sessions"]
    targets = {}
    for opening_index in rebalance_sessions(market.dates, pd.Timestamp(config["start"])):
        close_index = opening_index - lag
        if close_index < 0:
            raise ValueError("Increase the data warmup for the signal lag")
        active = model
        if (frozen_model is not None and market.dates[opening_index] > fit_end
                and market.dates[close_index] >= fit_end):
            active = frozen_model
        targets[opening_index] = portfolio_weights(
            close_index, active, relative_log_growth, relative_returns, config,
        )
    return targets


def fill_at_open(positions, cash, open_prices, weights, cost, slippage):
    """Size and fill using the open, with sales funding cash-limited purchases."""
    investable_value = positions @ open_prices + cash
    intended = weights * investable_value / open_prices - positions
    intended[np.abs(intended) * open_prices < investable_value * 1e-10] = 0.0
    sold = np.maximum(-intended, 0.0)
    cash += (sold @ open_prices) * (1.0 - slippage) * (1.0 - cost)
    buys = np.maximum(intended, 0.0)
    buy_cost = (buys @ open_prices) * (1.0 + slippage) * (1.0 + cost)
    if buy_cost > 0.0:
        fraction = min(1.0, cash / buy_cost)
        buys *= fraction
        cash -= buy_cost * fraction
    if cash < -1e-12 * investable_value:
        raise RuntimeError("Opening fills produced negative cash")
    positions = positions + buys - sold
    gross_value = (sold + buys) @ open_prices
    trades = np.count_nonzero(buys) + np.count_nonzero(sold)
    return positions, max(0.0, cash), gross_value, trades


def simulate(market, targets, config, cost_bps, slippage_bps):
    start = int(market.dates.searchsorted(pd.Timestamp(config["start"])))
    size = market.closing.shape[1]
    positions = np.zeros(size)
    settlement = config["distribution_settlement_sessions"]
    due = np.zeros(len(market.dates) + settlement)
    cash = previous_value = 1.0
    receivable = 0.0
    cost, slippage = cost_bps / 10_000.0, slippage_bps / 10_000.0
    daily_results = []
    for day in range(start, len(market.dates)):
        positions_before_open = positions
        cash += due[day]
        receivable -= due[day]
        turnover, trades = 0.0, 0
        if day in targets:
            open_prices = market.opening[day]
            opening_value = positions @ open_prices + cash + receivable
            positions, cash, gross_value, trades = fill_at_open(
                positions, cash, open_prices, targets[day], cost, slippage,
            )
            turnover = gross_value / opening_value
        # Observe the ex-date distribution at the close and credit the pre-open position.
        payment = positions_before_open @ market.distributions[day]
        due[day + settlement] = payment
        receivable += payment
        value = positions @ market.closing[day] + cash + receivable
        daily_results.append((value / previous_value - 1.0, market.returns[day, -1], turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=market.dates[start:],
                        columns=["return", "bill_return", "turnover", "trades"])


def annualized_sharpe(returns, annualization):
    daily_vol = returns.std(ddof=1)
    return float(np.sqrt(annualization) * returns.mean() / daily_vol) if daily_vol > 1e-12 else 0.0


def metrics(daily_results, annualization):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Performance periods need at least two sessions")
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (annualization / len(returns)) - 1.0),
        "ann_vol": float(np.sqrt(annualization) * returns.std(ddof=1)),
        "sharpe": annualized_sharpe(returns, annualization),
        "sharpe_excess": annualized_sharpe(returns - daily_results["bill_return"].to_numpy(), annualization),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(annualization * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def log_density(points, evaluated, widths, bandwidth, uniform_prior):
    """Independent discrete Gaussian mixtures, normalized on each ordinal axis."""
    result = np.zeros(len(points))
    for axis, width in enumerate(widths):
        distances = (np.arange(width)[:, None] - evaluated[:, axis]) / bandwidth
        kernels = np.exp(-0.5 * distances ** 2)
        mixture = (kernels / kernels.sum(axis=0)).mean(axis=1)
        probability = (1.0 - uniform_prior) * mixture + uniform_prior / width
        result += np.log(probability[points[:, axis]])
    return result


def calibrate(default, settings, evaluate_folds):
    parameter_names = ("fast_days", "slow_days", "covariance_shrinkage", "risk_aversion")
    choices = [settings["search_space"][name] for name in parameter_names]
    if any(sorted(set(values)) != values for values in choices):
        raise ValueError("Search axes must have increasing, unique values")
    widths = [len(values) for values in choices]
    points = np.asarray(list(product(*(range(width) for width in widths))))
    models = [Model(*values) for values in product(*choices)]
    valid = np.array([
        0 < m.fast_days < m.slow_days and 0 <= m.covariance_shrinkage <= 1 and m.risk_aversion > 0
        for m in models
    ])
    budget = settings["evaluations"]
    startup = settings["startup_evaluations"]
    if not 2 <= startup < budget <= valid.sum():
        raise ValueError("Invalid optimizer startup or evaluation budget")
    if default not in models or not valid[models.index(default)]:
        raise ValueError("The default must be a valid model on the search grid")

    rng = np.random.default_rng(settings["seed"])
    completed = []
    for step in range(1, budget + 1):
        available = np.flatnonzero(valid)
        penalty = (1.0 - np.cos(np.pi * step / budget)) / 2.0
        importance = 1.0
        if step == 1:
            point = models.index(default)
        elif step <= startup or rng.random() < settings["exploration_probability"]:
            point = int(rng.choice(available))
        else:
            elite_size = min(len(completed) - 1, max(1, int(np.ceil(len(completed) * settings["elite_fraction"]))))
            order = sorted(completed, key=lambda trial: trial.score(penalty), reverse=True)
            stable = sorted(completed, key=lambda trial: trial.mean_sharpe - trial.sharpe_variance, reverse=True)
            good = points[[trial.point for trial in order[:elite_size]]]
            bad = points[[trial.point for trial in order[elite_size:]]]
            robust = points[[trial.point for trial in stable[:elite_size]]]
            candidates = points[available]
            density_args = (widths, settings["kernel_bandwidth_steps"], settings["uniform_prior"])
            good_log = log_density(candidates, good, *density_args)
            bad_log = log_density(candidates, bad, *density_args)
            candidate = int(np.argmax(good_log - bad_log))
            point = int(available[candidate])
            target_log = log_density(points[[point]], robust, *density_args)[0]
            epsilon = settings["importance_clip"]
            importance = float(np.clip(np.exp(target_log - good_log[candidate]), 1.0 - epsilon, 1.0 + epsilon))
        scores = evaluate_folds(models[point])
        completed.append(Trial(point, float(scores.mean()), float(scores.var()), importance))
        valid[point] = False
    selected = max(completed, key=lambda trial: trial.score(1.0))
    return models[selected.point]


def period_metrics(daily_results, is_end, annualization):
    return {
        "is": metrics(daily_results.loc[:is_end], annualization),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], annualization),
        "full": metrics(daily_results, annualization),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    data_start, start, is_end, end = (pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end"))
    settings = config["optimization"]
    fold_ends = list(map(pd.Timestamp, settings["fold_ends"]))
    if (not data_start < start <= is_end < end or len(fold_ends) < 2
            or fold_ends[-1] != is_end or fold_ends != sorted(set(fold_ends)) or fold_ends[0] < start):
        raise ValueError("Invalid data, performance or calibration dates")
    if config["signal_lag_sessions"] < 1 or config["distribution_settlement_sessions"] < 1:
        raise ValueError("Signal and distribution settlement lags must be positive")
    symbols = (*config["universe"], config["defensive_etf"])
    if len(set(symbols)) != len(symbols) or len(symbols) < 2 or config["benchmark"] not in symbols:
        raise ValueError("Use distinct risky and defensive ETFs and select a benchmark from these ETFs")

    cost, slippage = config["cost_bps"], config["slippage_bps"]
    if not all(0 <= bps < 10_000 for bps in (cost, slippage)):
        raise ValueError("Cost and slippage must be nonnegative and below 10,000 bps")
    annualization = config["annualization_sessions"]
    default = Model(**config["allocation"]["default"])
    tables, timestamps = load_raw_tables(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {max(timestamps.values())}")
    print(f"RAW_SNAPSHOT_TIMESTAMPS: {json.dumps(timestamps)}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC and explicit distributions")
    training = prepare_market(tables, symbols, data_start, is_end)
    evaluated = {}

    def run_training(model, multiplier=1.0):
        key = (model, cost * multiplier, slippage * multiplier)
        if key not in evaluated:
            targets = strategy_targets(training, config, model)
            evaluated[key] = simulate(training, targets, config, *key[1:])
        return evaluated[key]

    def evaluate_folds(model):
        daily_results = run_training(model)
        excess = daily_results["return"] - daily_results["bill_return"]
        fold_starts = [start - pd.Timedelta(days=1), *fold_ends[:-1]]
        scores = []
        for lower, upper in zip(fold_starts, fold_ends):
            fold = excess.loc[(excess.index > lower) & (excess.index <= upper)]
            if len(fold) < 2:
                raise ValueError("Calibration folds need at least two sessions")
            scores.append(annualized_sharpe(fold.to_numpy(), annualization))
        return np.asarray(scores)

    selected = calibrate(default, settings, evaluate_folds)
    print(f"IS_SELECTED_PARAMETERS: {json.dumps(vars(selected))}")
    print("ROBUSTNESS (IS only)")
    for overrides in config["robustness"]["nearby"]:
        result = run_training(replace(default, **overrides))
        print(json.dumps({"changes": overrides, **metrics(result, annualization)}, allow_nan=False))
    multiplier = config["robustness"]["higher_cost_multiplier"]
    higher_cost = run_training(default, multiplier)
    print(json.dumps({"cost_bps": cost * multiplier, "slippage_bps": slippage * multiplier,
                      **metrics(higher_cost, annualization)}, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(evaluated)}")

    market = prepare_market(tables, symbols, data_start, end)
    targets = strategy_targets(market, config, default, selected, training.dates[-1])
    daily_results = simulate(market, targets, config, cost, slippage)
    # Replay consistency also detects accidental changes to IS from OOS slicing or parameter selection.
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], run_training(default), check_exact=True)
    benchmark_weights = np.zeros(len(symbols))
    benchmark_weights[symbols.index(config["benchmark"])] = 1.0
    benchmark_targets = {day: benchmark_weights for day in rebalance_sessions(market.dates, start)}
    benchmark_results = simulate(market, benchmark_targets, config, cost, slippage)
    periods = period_metrics(daily_results, is_end, annualization)
    benchmark = period_metrics(benchmark_results, is_end, annualization)
    for label in periods:
        print(f"{label.upper()}: {json.dumps(periods[label], allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {label.upper()}: {json.dumps(benchmark[label], allow_nan=False)}")
    summary = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **periods,
        "benchmark": {"ticker": config["benchmark"], **benchmark["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(summary, allow_nan=False, ensure_ascii=False))


if __name__ == "__main__":
    main()

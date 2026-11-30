"""Rolling gain-distribution matching for a fixed US energy universe."""

import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from scipy.special import expit


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust total-return"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    risk_aversion: float
    max_weight: float
    upper_tail_quantile: float
    tail_width_std: float
    tail_tilt: float
    tail_loss_weight: float
    moment_scales: tuple

    def validate(self, size):
        if self.lookback_sessions < 5 or not 1 / size <= self.max_weight <= 1:
            raise ValueError("Invalid lookback or infeasible maximum weight.")
        if not 0 < self.upper_tail_quantile < 1 or self.tail_width_std <= 0:
            raise ValueError("Invalid upper-tail threshold or sigmoid width.")
        if min(self.risk_aversion, self.tail_tilt, self.tail_loss_weight) < 0:
            raise ValueError("Model coefficients must be nonnegative.")
        if len(self.moment_scales) != 4 or min(self.moment_scales) <= 0:
            raise ValueError("Four positive moment scales are required.")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self):
        if type(self.lag_sessions) is not int or self.lag_sessions < 1:
            raise ValueError("Execution lag must be a positive number of sessions.")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.fee_rate < 1:
            raise ValueError("Invalid cost or slippage.")


def price_request(symbols, start, end):
    return {
        "symbols": list(symbols),
        "start": start.date().isoformat(),
        "end": end.date().isoformat(),
        "adjustment": PRICE_ADJUSTMENT,
    }


def cache_path(request):
    cache_key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:16]
    return CACHE_DIR / f"yfinance_{cache_key}.json"


def check_prices(prices, request):
    prices = prices.reindex(columns=request["symbols"]).sort_index().dropna(how="all")
    if prices.empty or prices.index.has_duplicates:
        raise ValueError("Price history is empty or has duplicate dates.")
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise ValueError("Price history has missing or invalid prices on a quoted session.")
    start, end = pd.Timestamp(request["start"]), pd.Timestamp(request["end"])
    if not start <= prices.index[0] <= start + pd.Timedelta(days=7):
        raise ValueError("Price history does not cover the requested start.")
    if not end - pd.Timedelta(days=7) <= prices.index[-1] <= end:
        raise ValueError("Price history does not cover the requested end.")
    return prices


def write_price_cache(prices, request, fetched_at, source):
    payload = {
        "request": request,
        "fetched_at": fetched_at,
        "source": source,
        "dates": prices.index.strftime("%Y-%m-%d").tolist(),
        "prices": prices.to_numpy().tolist(),
    }
    CACHE_DIR.mkdir(exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, encoding="utf-8", delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            json.dump(payload, temporary, separators=(",", ":"), allow_nan=False)
            temporary.close()
            temporary_path.replace(cache_path(request))
        finally:
            temporary_path.unlink(missing_ok=True)


def load_prices(symbols, start, end):
    request = price_request(symbols, start, end)
    path = cache_path(request)
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload["request"] != request:
            raise ValueError(f"Price cache request does not match {path.name}.")
        datetime.fromisoformat(payload["fetched_at"])
        prices = pd.DataFrame(
            payload["prices"],
            index=pd.DatetimeIndex(pd.to_datetime(payload["dates"])),
            columns=symbols,
        )
        return check_prices(prices, request), payload["fetched_at"], payload["source"]

    CACHE_DIR.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE_DIR) as temporary:
        yf.set_tz_cache_location(temporary)
        raw = yf.download(
            list(symbols),
            start=request["start"],
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=True,
            ignore_tz=True,
            progress=False,
            threads=False,
            timeout=10,
        )
    if raw is None or raw.empty:
        raise RuntimeError("yfinance returned no prices. See the download diagnostics above.")
    prices = check_prices(raw["Close"], request)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source = "Yahoo Finance via yfinance download"
    write_price_cache(prices, request, fetched_at, source)
    return prices, fetched_at, source


def distribution_features(gains, smooth_tail, probabilities):
    mean = probabilities @ gains
    centered = gains - mean
    squared = centered**2
    variance = max(probabilities @ squared, 1e-12)
    skewness = (probabilities @ (squared * centered)) / variance**1.5
    excess_kurtosis = (probabilities @ squared**2) / variance**2 - 3.0
    return np.array([mean, variance, skewness, excess_kurtosis, probabilities @ smooth_tail])


def target_weights(scenarios, model):
    size = scenarios.shape[1]
    equal = np.full(size, 1 / size)
    bounds = [(0.0, model.max_weight)] * size
    constraints = {
        "type": "eq",
        "fun": lambda weights: weights.sum() - 1.0,
        "jac": lambda weights: np.ones(size),
    }
    options = {"ftol": 1e-10, "maxiter": 100}

    def solve(loss, start, jac=None):
        result = minimize(
            loss, start, jac=jac, method="SLSQP", bounds=bounds,
            constraints=constraints, options=options,
        )
        weights = np.clip(result.x, 0, model.max_weight)
        if result.success and abs(weights.sum() - 1) < 1e-8:
            weights = weights / weights.sum()
            if np.max(weights) <= model.max_weight + 1e-8 and loss(weights) <= loss(start) + 1e-10:
                return weights, 0
        return start, 1

    scale = max(np.std(scenarios @ equal), 1e-8)
    scaled = scenarios / scale
    mean = scaled.mean(axis=0)
    covariance = np.cov(scaled, rowvar=False, bias=True)

    def mean_variance_loss(weights):
        return 0.5 * model.risk_aversion * (weights @ covariance @ weights) - weights @ mean

    def mean_variance_gradient(weights):
        return model.risk_aversion * (covariance @ weights) - mean

    baseline, baseline_fallback = solve(mean_variance_loss, equal, mean_variance_gradient)
    if model.tail_tilt == 0:
        return baseline, (baseline_fallback, 0)

    baseline_gains = scenarios @ baseline
    standardized = (scenarios - baseline_gains.mean()) / max(baseline_gains.std(), 1e-8)
    reference = standardized @ baseline
    threshold = np.quantile(reference, model.upper_tail_quantile)
    baseline_tail = expit((reference - threshold) / model.tail_width_std)
    target_mass = 1 + model.tail_tilt * baseline_tail
    target_mass /= target_mass.sum()
    target = distribution_features(reference, baseline_tail, target_mass)
    equal_mass = np.full(len(reference), 1 / len(reference))
    tail_scale = max(baseline_tail.mean(), 1e-8)

    def distribution_loss(weights):
        gains = standardized @ weights
        smooth_tail = expit((gains - threshold) / model.tail_width_std)
        difference = distribution_features(gains, smooth_tail, equal_mass) - target
        moment_error = difference[:4] / model.moment_scales
        tail_error = difference[4] / tail_scale
        return moment_error @ moment_error + model.tail_loss_weight * tail_error**2

    adjusted, tail_fallback = solve(distribution_loss, baseline)
    return adjusted, (baseline_fallback, tail_fallback)


def make_schedule(index, start, lag):
    months = index.to_period("M")
    first_sessions = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    schedule = [(index[i], index[i + lag]) for i in first_sessions
                if index[i] >= start and i + lag < len(index)]
    if not schedule:
        raise ValueError("No executable monthly signals in the evaluation period.")
    return schedule


def make_targets(returns, schedule, model):
    values = returns.to_numpy()
    targets = {}
    fallbacks = np.zeros(2, dtype=int)
    for signal_date, fill_date in schedule:
        stop = returns.index.get_loc(signal_date) + 1
        if stop < model.lookback_sessions:
            raise ValueError(f"Insufficient warm-up for signal on {signal_date.date()}.")
        scenarios = values[stop - model.lookback_sessions:stop]
        weights, fallback = target_weights(scenarios, model)
        targets[fill_date] = weights
        fallbacks += fallback
    return targets, fallbacks.tolist()


def simulate(returns, targets, fee_rate):
    weights = np.zeros(returns.shape[1])
    rows = []
    for date, daily_returns in zip(returns.index, returns.to_numpy()):
        drifted = weights * (1 + daily_returns)
        gross = 1 + weights @ daily_returns
        weights = drifted / gross
        traded = 0.0
        count = 0
        if date in targets:
            target = targets[date]

            def traded_fraction(scale):
                return np.abs(scale * target - weights).sum()

            # Express both sides as fractions of the pre-fill value.
            scale = brentq(lambda scale: scale + fee_rate * traded_fraction(scale) - 1, 0, 1)
            traded = traded_fraction(scale)
            count = np.count_nonzero(np.abs(scale * target - weights) > 1e-8)
            gross *= scale
            weights = target
        rows.append((gross - 1, traded, count))
    return pd.DataFrame(rows, index=returns.index, columns=["net_return", "traded", "trades"])


def metrics(daily_results, bill_returns):
    returns = daily_results["net_return"]
    years = len(returns) / SESSIONS_PER_YEAR
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess = returns - bill_returns.loc[returns.index]
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["traded"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, bill_returns, is_end):
    periods = {
        "is": daily_results.loc[daily_results.index <= is_end],
        "oos": daily_results.loc[daily_results.index > is_end],
        "full": daily_results,
    }
    if min(map(len, periods.values())) < 2:
        raise ValueError("Both evaluation periods need at least two sessions.")
    return {label: metrics(period, bill_returns) for label, period in periods.items()}


def sensitivity_cases(model, execution, settings):
    cases = {}
    for lookback in settings["lookback_sessions"]:
        cases[replace(model, lookback_sessions=lookback), execution] = f"lookback={lookback}"
    for tilt in settings["tail_tilt"]:
        cases[replace(model, tail_tilt=tilt), execution] = f"tail_tilt={tilt:g}"
    if settings["include_mean_variance_only"]:
        cases[replace(model, tail_tilt=0), execution] = "mean_variance_only"
    multiplier = settings["cost_multiplier"]
    higher_cost = replace(
        execution,
        cost_bps=execution.cost_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )
    cases[model, higher_cost] = f"cost_and_slippage_multiplier={multiplier:g}"
    cases.pop((model, execution), None)
    return cases


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    if len(universe) < 2 or len(universe) != len(set(universe)):
        raise ValueError("The universe must have at least two distinct symbols.")
    benchmark_name, bill_name = config["benchmark"], config["risk_free_proxy"]
    symbols = list(dict.fromkeys([*universe, benchmark_name, bill_name]))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    start, is_end, end = (dates[key] for key in ("backtest_start", "is_end", "backtest_end"))
    if not dates["data_start"] < start <= is_end < end:
        raise ValueError("Dates must allow warm-up and a subsequent out-of-sample period.")
    settings = config["model"]
    model = Model(**{**settings, "moment_scales": tuple(settings["moment_scales"])})
    execution = Execution(**config["execution"])
    cases = sensitivity_cases(model, execution, config["robustness"])
    for parameters, fees in [(model, execution), *cases]:
        parameters.validate(len(universe))
        fees.validate()

    prices, fetched_at, source = load_prices(symbols, dates["data_start"], end)
    returns = prices.pct_change().iloc[1:]
    asset_returns = returns[universe]
    evaluation = returns.loc[start:end]
    bill_returns = evaluation[bill_name]
    is_returns = asset_returns.loc[:is_end]
    is_evaluation = evaluation.loc[:is_end, universe]
    is_schedule = make_schedule(is_returns.index, start, execution.lag_sessions)

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"DATA_SOURCE: {source}")
    print(f"SHARPE_EXCESS_PROXY: {bill_name} adjusted daily return")
    print("ROBUSTNESS (IS only)")
    for (parameters, fees), label in cases.items():
        targets, fallbacks = make_targets(is_returns, is_schedule, parameters)
        daily_results = simulate(is_evaluation, targets, fees.fee_rate)
        print_metrics(label, metrics(daily_results, bill_returns))
        print(f"  OPTIMIZER_FALLBACKS mean_variance={fallbacks[0]} tail_match={fallbacks[1]}")

    schedule = make_schedule(asset_returns.index, start, execution.lag_sessions)
    targets, fallbacks = make_targets(asset_returns, schedule, model)
    daily_results = simulate(evaluation[universe], targets, execution.fee_rate)
    official = period_metrics(daily_results, bill_returns, is_end)
    benchmark_targets = {schedule[0][1]: np.array([1.0])}
    benchmark_results = simulate(
        evaluation[[benchmark_name]], benchmark_targets, execution.fee_rate,
    )
    benchmark = period_metrics(benchmark_results, bill_returns, is_end)
    print(f"DEFAULT_OPTIMIZER_FALLBACKS mean_variance={fallbacks[0]} tail_match={fallbacks[1]}")
    for label, values in official.items():
        print_metrics(label.upper(), values)
    print(f"BENCHMARK: {benchmark_name} buy and hold")
    for label, values in benchmark.items():
        print_metrics(f"BENCHMARK_{label.upper()}", values)

    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": evaluation.index[0].date().isoformat(),
            "end": evaluation.index[-1].date().isoformat(),
        },
        **official,
        "benchmark": benchmark,
    }
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    print_metrics("RESULTS_JSON", result)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

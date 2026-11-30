"""Rolling four-moment portfolio optimization with an upper-tail target."""

import hashlib
import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import LinearConstraint, brentq, minimize
from scipy.special import expit


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust total-return close (splits and distributions)"
SESSIONS_PER_YEAR = 252
MAX_RUN_SECONDS = 840
TRADE_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    risk_aversion: float
    tail_quantile: float
    tail_uplift: float
    tail_width_in_std: float

    def validate(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 4:
            raise ValueError("Lookback must contain at least four sessions.")
        for value in (self.risk_aversion, self.tail_width_in_std):
            if not np.isfinite(value) or value <= 0:
                raise ValueError("Risk aversion and sigmoid width must be finite and positive.")
        if not 0 < self.tail_quantile < 1 or not np.isfinite(self.tail_uplift) or self.tail_uplift < 0:
            raise ValueError("Invalid upper-tail quantile or uplift.")


def fee_rate(cost_bps, slippage_bps):
    if not all(np.isfinite(value) and value >= 0 for value in (cost_bps, slippage_bps)):
        raise ValueError("Cost and slippage must be finite and nonnegative.")
    rate = (cost_bps + slippage_bps) / 10_000
    if rate >= 1:
        raise ValueError("Combined cost and slippage must be below 10,000 bps.")
    return rate


def read_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    date_keys = ("data_start", "backtest_start", "oos_start", "backtest_end")
    for key in date_keys:
        config[key] = pd.Timestamp(config[key])
    dates = [config[key] for key in date_keys]
    if dates != sorted(set(dates)):
        raise ValueError("Data start, backtest start, OOS start and backtest end must increase.")

    universe = config["universe"]
    if len(universe) < 2 or len(set(universe)) != len(universe) or "BIL" in universe:
        raise ValueError("Configure a distinct equity and equity ETF universe.")
    if config["benchmark"] not in universe or config["risk_free"] != "BIL":
        raise ValueError("Use a universe member as the benchmark and BIL for excess returns.")
    if any(not re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in universe):
        raise ValueError("Use US equity and equity ETF symbols in the universe.")
    lag = config["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution must lag the signal by at least one session.")

    model = Model(**config["model"])
    rate = fee_rate(config["cost_bps"], config["slippage_bps"])
    robustness = config["robustness"]
    cases = []
    for key in ("lookback_sessions", "tail_uplift"):
        for value in robustness[key]:
            cases.append((f"{key}={value}", replace(model, **{key: value}), rate))
    high_cost = robustness["higher_cost_bps"]
    high_slippage = robustness["higher_slippage_bps"]
    higher_rate = fee_rate(high_cost, high_slippage)
    if higher_rate <= rate:
        raise ValueError("The higher-friction scenario must increase combined costs.")
    cases.append((f"cost_bps={high_cost}, slippage_bps={high_slippage}", model, higher_rate))

    specs = [(model, rate)] + [(case, case_rate) for _, case, case_rate in cases]
    for case, _ in specs:
        case.validate()
    if len(specs) != len(set(specs)):
        raise ValueError("Parameter combinations must be distinct.")
    return config, model, rate, cases


def check_prices(prices, tickers, start, end):
    if not isinstance(prices.index, pd.DatetimeIndex) or not prices.index.is_unique:
        raise ValueError("Expected unique daily price dates.")
    prices = prices.sort_index().loc[start:end].reindex(columns=tickers)
    week = pd.Timedelta(days=7)
    if (prices.empty or prices.index[0] - start > week or end - prices.index[-1] > week
            or (prices.index.to_series().diff() > week).any()):
        raise ValueError("Adjusted prices do not cover the configured dates.")
    invalid = (~np.isfinite(prices) | prices.le(0)).sum()
    if invalid.any():
        raise ValueError(f"Missing or invalid adjusted closes: {invalid[invalid > 0].to_dict()}")
    return prices


def download_prices(tickers, start, end):
    with TemporaryDirectory(dir=CACHE, prefix="yfinance-session-") as client_dir:
        yf.set_tz_cache_location(client_dir)
        for threads in (True, False):
            try:
                downloaded = yf.download(
                    tickers, start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=True, actions=False, ignore_tz=True,
                    keepna=True, progress=False, timeout=12, threads=threads,
                )
                if downloaded is None or "Close" not in downloaded:
                    raise ValueError("No adjusted closes returned by yfinance.")
                return check_prices(downloaded["Close"], tickers, start, end)
            except (ValueError, OSError) as exc:
                if not threads:
                    raise RuntimeError(f"Unable to download the configured prices: {exc}") from exc
                print(f"Price download retry: {exc}", flush=True)


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    key = json.dumps([PRICE_ADJUSTMENT, tickers, start.isoformat(), end.isoformat()])
    path = CACHE / f"adjusted-close-{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
        return check_prices(prices, tickers, start, end), fetched_at

    prices = download_prices(tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream, index_label="Date")
            stream.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def distribution_moments(gains, probabilities=None):
    mean = np.average(gains, weights=probabilities)
    centered = gains - mean
    variance = np.average(centered**2, weights=probabilities)
    standardized = centered / np.sqrt(max(variance, np.finfo(float).eps))
    skew = np.average(standardized**3, weights=probabilities)
    excess_kurtosis = np.average(standardized**4, weights=probabilities) - 3
    return np.array([mean, variance, skew, excess_kurtosis])


def solve_long_only(objective, initial, jac=None):
    full_investment = LinearConstraint(np.ones(initial.size), 1.0, 1.0)
    fit = minimize(objective, initial, jac=jac, method="SLSQP",
                   bounds=[(0, 1)] * initial.size, constraints=[full_investment],
                   options={"maxiter": 150, "ftol": 1e-10})
    if (not fit.success or not np.isfinite(fit.fun) or not np.isfinite(fit.x).all()
            or fit.x.min() < -1e-8 or fit.x.max() > 1 + 1e-8 or abs(fit.x.sum() - 1) > 1e-8):
        return None, str(fit.message)
    weights = fit.x.clip(0, 1)
    return weights / weights.sum(), str(fit.message)


def optimize_weights(window, model):
    scale = window.mean(axis=1).std()
    if scale <= 0:
        raise ValueError("The equal-weight scenario returns have zero variance.")
    scenarios = window / scale
    means = scenarios.mean(axis=0)
    centered = scenarios - means
    covariance = centered.T @ centered / len(scenarios)
    initial = np.full(len(means), 1 / len(means))

    def mean_variance(weights):
        direction = model.risk_aversion * (covariance @ weights)
        return weights @ (0.5 * direction - means), direction - means

    baseline, message = solve_long_only(mean_variance, initial, jac=True)
    if baseline is None:
        raise RuntimeError(f"Mean-variance optimization failed: {message}")

    baseline_gains = scenarios @ baseline
    cutoff = np.quantile(baseline_gains, model.tail_quantile)
    width = model.tail_width_in_std * baseline_gains.std()
    if width <= 0:
        raise ValueError("Baseline scenario returns have zero variance.")
    baseline_tail = expit((baseline_gains - cutoff) / width)
    target_probabilities = 1 + model.tail_uplift * baseline_tail
    target_probabilities /= target_probabilities.sum()
    target_moments = distribution_moments(baseline_gains, target_probabilities)
    target_tail = target_probabilities @ baseline_tail

    def matching_loss(weights):
        gains = scenarios @ weights
        error = distribution_moments(gains) - target_moments
        tail_mass = expit((gains - cutoff) / width).mean()
        shortfall = max(0.0, target_tail - tail_mass) / (1 - model.tail_quantile)
        return error @ error + shortfall**2

    adjusted, message = solve_long_only(matching_loss, baseline)
    if adjusted is None:
        return baseline, message
    if matching_loss(adjusted) > matching_loss(baseline) + 1e-10:
        return baseline, "Matching loss exceeded the baseline loss."
    return adjusted, None


def monthly_targets(asset_returns, start, lag, model):
    dates = asset_returns.index
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    fallbacks = 0
    for first_session in month_starts:
        signal_session = first_session - 1
        fill_session = signal_session + lag
        if fill_session >= len(dates) or dates[fill_session] < start:
            continue
        window_start = signal_session + 1 - model.lookback_sessions
        if window_start < 0:
            raise ValueError(f"Insufficient lookback before {dates[signal_session].date()}.")
        window = asset_returns.iloc[window_start:signal_session + 1].to_numpy()
        weights, fallback = optimize_weights(window, model)
        if fallback is not None:
            print(f"Baseline fallback for {dates[signal_session].date()}: {fallback}", flush=True)
            fallbacks += 1
        targets[dates[fill_session]] = weights
    if not targets:
        raise ValueError("No monthly executions in the configured period.")
    return targets, fallbacks


def simulate(asset_returns, targets, rate):
    weights = np.zeros(asset_returns.shape[1])
    daily_results = []
    for date, returns in zip(asset_returns.index, asset_returns.to_numpy()):
        growth = 1 + weights @ returns
        weights = weights * (1 + returns) / growth
        turnover = 0.0
        n_trades = 0
        target = targets.get(date)
        if target is not None:
            # Solve for the remaining fraction of pre-fee value after paying on actual trade sizes.
            def funding(fraction):
                return fraction + rate * np.abs(fraction * target - weights).sum() - 1

            remaining = brentq(funding, 0, 1, xtol=1e-14)
            traded = np.abs(remaining * target - weights)
            turnover = traded.sum()
            n_trades = np.count_nonzero(traded > TRADE_TOLERANCE)
            growth *= remaining
            weights = target.copy()
        daily_results.append((growth - 1, turnover, n_trades))
    return pd.DataFrame(daily_results, index=asset_returns.index,
                        columns=["net_return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["net_return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reporting period requires at least two sessions.")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    root_year = np.sqrt(SESSIONS_PER_YEAR)
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * root_year),
        "sharpe": float(returns.mean() / volatility * root_year) if volatility > 0 else None,
        "sharpe_excess": (float(excess.mean() / excess_volatility * root_year)
                          if excess_volatility > 0 else None),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, risk_free, oos_start):
    in_sample = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    config, model, rate, cases = read_config()
    universe = config["universe"]
    risk_ticker = config["risk_free"]
    prices, fetched_at = load_prices([*universe, risk_ticker], config["data_start"],
                                     config["backtest_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    asset_returns = returns[universe]
    risk_free = returns[risk_ticker]
    start = config["backtest_start"]
    oos_start = config["oos_start"]
    lag = config["execution_lag_sessions"]

    print("ROBUSTNESS (IS ONLY)", flush=True)
    is_history = asset_returns.loc[asset_returns.index < oos_start]
    for label, case, case_rate in cases:
        targets, fallbacks = monthly_targets(is_history, start, lag, case)
        daily = simulate(is_history.loc[start:], targets, case_rate)
        values = metrics(daily, risk_free)
        print(f"IS {label}: {json.dumps(values, allow_nan=False)}; baseline_fallbacks={fallbacks}",
              flush=True)

    targets, fallbacks = monthly_targets(asset_returns, start, lag, model)
    daily_results = simulate(asset_returns.loc[start:], targets, rate)
    benchmark_ticker = config["benchmark"]
    benchmark_daily = simulate(asset_returns.loc[start:, [benchmark_ticker]],
                               {min(targets): np.ones(1)}, rate)
    official = split_metrics(daily_results, risk_free, oos_start)
    benchmark = split_metrics(benchmark_daily, risk_free, oos_start)
    print(f"OFFICIAL_BASELINE_FALLBACKS: {fallbacks}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    for period, values in official.items():
        print(f"STRATEGY {period.upper()}: {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK {benchmark_ticker} {period.upper()}: "
              f"{json.dumps(benchmark[period], allow_nan=False)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()),
                       "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": {"ticker": benchmark_ticker, **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False), flush=True)


def stop_on_timeout(_signal, _frame):
    raise SystemExit(f"Run timed out after {MAX_RUN_SECONDS} seconds.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.setitimer(signal.ITIMER_REAL, MAX_RUN_SECONDS)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)

"""Research backtest for an elastic KL projection on size and momentum exposures."""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import logsumexp
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and dividend-adjusted Close (total-return proxy)"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    elastic_penalty: float
    size_target_z: float
    momentum_target_z: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 5:
            raise ValueError("lookback_sessions must be an integer of at least 5")
        if not np.isfinite([self.elastic_penalty, self.size_target_z, self.momentum_target_z]).all():
            raise ValueError("The exposure targets and elastic penalty must be finite")
        if self.elastic_penalty <= 0:
            raise ValueError("elastic_penalty must be positive")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.friction_rate < 1):
            raise ValueError("Costs and slippage must be nonnegative and sum to less than 10,000 bps")

    @property
    def friction_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, tickers, start, end):
    if prices.empty or prices.index.hasnans or not prices.index.is_unique:
        raise ValueError("The adjusted price panel is empty or has invalid session dates")
    if not prices.index.is_monotonic_increasing or list(prices.columns) != list(tickers):
        raise ValueError("The adjusted price panel has unexpected dates or columns")
    first, last = prices.index[[0, -1]]
    if not (0 <= (first - start).days <= 7 and 0 <= (end - last).days <= 7):
        raise ValueError(f"Price history does not cover the request: {first.date()} to {last.date()}")
    invalid = ~np.isfinite(prices) | (prices <= 0)
    if invalid.to_numpy().any():
        examples = invalid.stack().loc[lambda values: values].index[:8]
        missing = ", ".join(f"{ticker} {date.date()}" for date, ticker in examples)
        raise ValueError(f"Missing or invalid adjusted prices: {missing}")


def load_prices(tickers, start, end):
    key = json.dumps([PRICE_ADJUSTMENT, tickers, str(start.date()), str(end.date())])
    path = CACHE / f"prices_{sha256(key.encode()).hexdigest()[:16]}.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as cached:
            fetched_at = cached.readline().removeprefix("# ").strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(cached, index_col="Date", parse_dates=["Date"])
        check_prices(prices, tickers, start, end)
        return prices, fetched_at

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE) as transient_cache:
        yf.set_tz_cache_location(transient_cache)
        for attempt in range(2):
            downloaded = yf.download(
                list(tickers), start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=True, ignore_tz=True, multi_level_index=True,
                threads=False, progress=False, timeout=8,
            )
            try:
                prices = downloaded["Close"].reindex(columns=list(tickers))
                check_prices(prices, tickers, start, end)
            except (AttributeError, KeyError, TypeError, ValueError) as error:
                if attempt == 1:
                    raise RuntimeError(f"Complete Yahoo Finance history is required: {error}") from error
            else:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(f"# {fetched_at}\n")
            prices.to_csv(output, index_label="Date")
            output.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return prices, fetched_at


def estimate_exposures(factor_window, sector_window):
    # Include an intercept in the time-series regression and retain only the spread betas.
    design = np.column_stack((np.ones(len(factor_window)), factor_window))
    slopes, _, rank, _ = np.linalg.lstsq(design, sector_window, rcond=None)
    style_betas = slopes[2:].T
    scale = style_betas.std(axis=0)
    if rank != design.shape[1] or (scale < 1e-10).any():
        raise ValueError("Style betas cannot be identified in this window")
    return (style_betas - style_betas.mean(axis=0)) / scale


def dual_value_and_weights(theta, exposures, target, penalty):
    scores = exposures @ theta - np.log(len(exposures))
    partition = logsumexp(scores)
    objective = theta @ target - partition - (theta @ theta) / (2 * penalty)
    return objective, np.exp(scores - partition)


def elastic_kl_weights(exposures, target, penalty):
    """Use the paper's elastic dual with damped Newton ascent and an equal prior."""
    theta = np.zeros(len(target))
    curvature_floor = np.eye(len(target)) / penalty
    objective, weights = dual_value_and_weights(theta, exposures, target, penalty)
    for _ in range(50):
        mean = exposures.T @ weights
        gradient = target - mean - theta / penalty
        if np.linalg.norm(gradient) <= 1e-8:
            return weights

        centered = exposures - mean
        covariance = centered.T @ (weights[:, None] * centered)
        direction = np.linalg.solve(covariance + curvature_floor, gradient)
        improvement = gradient @ direction
        roundoff = 8 * np.finfo(float).eps * max(1.0, abs(objective))
        step = 1.0
        for _ in range(30):
            proposal = theta + step * direction
            proposed_value, proposed_weights = dual_value_and_weights(proposal, exposures, target, penalty)
            if proposed_value >= objective + 1e-4 * step * improvement - roundoff:
                theta, objective, weights = proposal, proposed_value, proposed_weights
                break
            step *= 0.5
        else:
            raise ValueError("Elastic KL line search stalled")
    raise ValueError("Elastic KL solver reached its iteration limit")


def monthly_targets(returns, config, spec, start):
    dates = returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[1:] != months[:-1])
    lag = config["signal_lag_sessions"]
    sector_returns = returns.loc[:, config["universe"]].to_numpy()
    market = returns[config["benchmark"]]
    factors = np.column_stack((
        market, returns[config["size_proxy"]] - market, returns[config["momentum_proxy"]] - market,
    ))
    target = np.array([spec.size_target_z, spec.momentum_target_z])

    targets = {}
    gaps = []
    for close in month_ends:
        execution = close + lag
        if execution >= len(dates) or dates[execution] < start:
            continue
        window_start = close + 1 - spec.lookback_sessions
        if window_start < 0:
            raise ValueError(f"Insufficient estimation history at {dates[close].date()}")
        window = slice(window_start, close + 1)
        try:
            exposures = estimate_exposures(factors[window], sector_returns[window])
            weights = elastic_kl_weights(exposures, target, spec.elastic_penalty)
        except (ValueError, np.linalg.LinAlgError) as error:
            raise ValueError(f"Cannot build a target at {dates[close].date()}: {error}") from error
        targets[dates[execution]] = weights
        gaps.append(np.abs(exposures.T @ weights - target))

    if not targets:
        raise ValueError("The sample contains no scheduled rebalances")
    return targets, np.max(gaps, axis=0)


def simulate(returns, targets, friction_rate):
    weights = np.zeros(returns.shape[1])
    daily_results = np.zeros((len(returns), 3))
    for row, (date, changes) in enumerate(zip(returns.index, returns.to_numpy())):
        gross_growth = 1.0 + weights @ changes
        drifted = weights * (1.0 + changes) / gross_growth
        net_fraction = 1.0
        traded = np.zeros_like(weights)
        target = targets.get(date)
        if target is not None:
            if friction_rate:
                # A fill spends the post-cost value times the target weights.
                def funding_balance(value_fraction):
                    traded_fraction = np.abs(value_fraction * target - drifted).sum()
                    return value_fraction + friction_rate * traded_fraction - 1.0

                net_fraction = brentq(funding_balance, 0.0, 1.0, xtol=1e-14)
            traded = np.abs(net_fraction * target - drifted)
            weights = target
        else:
            weights = drifted

        daily_results[row] = gross_growth * net_fraction - 1.0, traded.sum(), (traded > 1e-10).sum()

    return pd.DataFrame(daily_results, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    if len(daily_results) < 2:
        raise ValueError("Each scoring period needs at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    sqrt_sessions = np.sqrt(SESSIONS_PER_YEAR)
    volatility = float(returns.std(ddof=1) * sqrt_sessions)
    excess_volatility = float(excess.std(ddof=1) * sqrt_sessions)
    log_path = np.r_[0.0, np.log1p(returns).cumsum()]
    drawdown = np.expm1(log_path - np.maximum.accumulate(log_path))
    return {
        "cagr": float(np.expm1(log_path[-1] * SESSIONS_PER_YEAR / len(returns))),
        "ann_vol": volatility,
        "sharpe": float(returns.mean() * SESSIONS_PER_YEAR / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * SESSIONS_PER_YEAR / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": float(np.expm1(log_path[-1])),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    periods = {
        "is": daily_results.loc[:is_end],
        "oos": daily_results.loc[daily_results.index > is_end],
        "full": daily_results,
    }
    return {name: metrics(period, risk_free) for name, period in periods.items()}


def print_json(label, payload):
    print(f"{label}: {json.dumps(payload, allow_nan=False)}")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = (pd.Timestamp(config[key]) for key in ("data_start", "sample_start", "is_end", "sample_end"))
    data_start, start, is_end, end = dates
    lag = config["signal_lag_sessions"]
    if not data_start < start < is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Check the configured dates and positive execution lag")

    official = Specification(**config["official"])
    cases = [(name, replace(official, **overrides)) for name, overrides in config["robustness"].items()]
    if len({spec for _, spec in cases} | {official}) != len(cases) + 1:
        raise ValueError("Parameter combinations in robustness must be distinct from one another and the default")

    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    proxies = [benchmark, config["size_proxy"], config["momentum_proxy"], risk_free_proxy]
    tickers = tuple(dict.fromkeys(universe + proxies))
    if len(universe) < 3 or len(set(universe)) != len(universe) or len(set(proxies)) != len(proxies):
        raise ValueError("Each universe and proxy list must have distinct tickers, with at least three sectors")

    prices, fetched_at = load_prices(tickers, data_start, end)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    risk_free = returns[risk_free_proxy]
    sector_returns = returns.loc[start:, universe]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"Date Range: {sector_returns.index[0].date()} to {sector_returns.index[-1].date()}")
    print(f"IS_END: {is_end.date()} | SIGNAL_LAG_SESSIONS: {lag} | EXCESS_PROXY: {risk_free_proxy}")

    print("ROBUSTNESS (IS ONLY)")
    is_returns = returns.loc[:is_end]
    combos_tried = 0
    for name, spec in cases:
        combos_tried += 1
        targets, _ = monthly_targets(is_returns, config, spec, start)
        daily = simulate(is_returns.loc[start:, universe], targets, spec.friction_rate)
        print_json(name, {"overrides": config["robustness"][name], "is": metrics(daily, is_returns[risk_free_proxy])})

    combos_tried += 1
    targets, maximum_gaps = monthly_targets(returns, config, official, start)
    daily_results = simulate(sector_returns, targets, official.friction_rate)
    benchmark_targets = {next(iter(targets)): np.ones(1)}
    benchmark_results = simulate(returns.loc[start:, [benchmark]], benchmark_targets, official.friction_rate)
    results = period_metrics(daily_results, risk_free, is_end)
    benchmark_metrics = period_metrics(benchmark_results, risk_free, is_end)
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    print_json("OFFICIAL_TARGET_DIAGNOSTICS", {
        "scheduled_rebalances": len(targets),
        "max_abs_size_gap_z": float(maximum_gaps[0]),
        "max_abs_momentum_gap_z": float(maximum_gaps[1]),
    })
    for period in ("is", "oos", "full"):
        print_json(period.upper(), results[period])
        print_json(f"BENCHMARK {benchmark} {period.upper()}", benchmark_metrics[period])

    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(sector_returns.index[0].date()), "end": str(sector_returns.index[-1].date())},
        **results,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    })


def stop_at_deadline(_signal, _frame):
    raise SystemExit("Research run exceeded its 14 minute time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(840)
    main()

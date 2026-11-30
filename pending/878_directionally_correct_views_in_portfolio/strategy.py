"""Directional momentum views and entropy-tilted sector allocation.

Paper: Directionally Correct Views in Portfolio Optimization, Ojas Kumar,
Sreejit Dey, Sarvesh Ravichandran Iyer, Sandeep Juneja (2026).
https://arxiv.org/abs/2610.31074 (CC BY-NC-ND 4.0, research ideas).
PyPortfolioOpt Black-Litterman estimator (MIT, method reference):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
skfolio EntropyPooling estimator (BSD-3-Clause, method reference):
https://github.com/skfolio/skfolio/blob/main/src/skfolio/prior/_entropy_pooling.py
The implementation is original.
Data source: https://finance.yahoo.com via yfinance.
"""

import io
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import solve_triangular
from scipy.optimize import minimize, nnls
from scipy.special import logsumexp


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end_exclusive):
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tables, timestamps = {}, []
    with TemporaryDirectory(dir=cache) as provider_cache:
        yf.set_tz_cache_location(provider_cache)
        for ticker in tickers:
            if not re.fullmatch(r"[A-Z]{1,5}", ticker):
                raise ValueError(f"Expected a US-listed ETF symbol, got {ticker!r}")
            path = cache / f"yahoo_{ticker}_{start}_{end_exclusive}.csv"
            if not path.exists():
                raw = yf.download(
                    ticker, start=start, end=end_exclusive, interval="1d",
                    actions=True, auto_adjust=False, repair=False, keepna=True,
                    ignore_tz=True, multi_level_index=False, threads=False,
                    progress=False, timeout=10,
                )
                if raw is None or raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                header = f"# fetched_at={fetched_at}\n".encode("ascii")
                raw_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as output:
                    temporary_path = Path(output.name)
                    try:
                        output.write(header + raw_bytes)
                        output.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)
            header, separator, raw_bytes = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.decode("ascii").split("=", 1)[1]))
            tables[ticker] = pd.read_csv(io.BytesIO(raw_bytes), index_col=0, parse_dates=True)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Parameters:
    covariance_sessions: int
    momentum_sessions: int
    view_confidence: float
    view_volatility_multiple: float
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.covariance_sessions < 2 or self.momentum_sessions < 1:
            raise ValueError("The trailing windows are too short")
        if not 0 <= self.view_confidence < 1 or self.view_volatility_multiple < 0:
            raise ValueError("Invalid view strength or confidence")
        if self.signal_lag_sessions < 1:
            raise ValueError("Signal lag must be at least one trading session")
        if min(self.cost_bps, self.slippage_bps) < 0 or self.friction >= 1:
            raise ValueError("Invalid execution costs")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def market_relatives(tables, benchmark):
    dates = tables[benchmark].index
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Invalid benchmark trading calendar")

    overnight, intraday = {}, {}
    for ticker, bars in tables.items():
        if not bars.index.equals(dates):
            raise ValueError(f"{ticker} trading dates differ from {benchmark}")
        if not {"Open", "Close", "Dividends"}.issubset(bars.columns):
            raise ValueError(f"Incomplete price or cash distribution fields for {ticker}")
        open_price, close_price = bars["Open"], bars["Close"]
        distribution = bars["Dividends"].copy()
        if "Capital Gains" in bars:
            distribution += bars["Capital Gains"]
        if not np.isfinite(bars[["Open", "Close"]].to_numpy()).all():
            raise ValueError(f"Missing open or close for {ticker}")
        if not np.isfinite(distribution).all() or (distribution < 0).any():
            raise ValueError(f"Invalid distribution data for {ticker}")

        # Yahoo OHLC is split adjusted. Apply the ex-date multiplier forward.
        previous_base = close_price.shift(1) - distribution
        if (open_price <= 0).any() or (close_price <= 0).any() or (previous_base.iloc[1:] <= 0).any():
            raise ValueError(f"Nonpositive price or distribution-adjusted base for {ticker}")
        overnight[ticker] = open_price / previous_base
        intraday[ticker] = close_price / open_price

    return pd.DataFrame(overnight), pd.DataFrame(intraday)


def posterior_scenarios(history, direction, params):
    prior_mean = history.mean(axis=0)
    centered = history - prior_mean
    covariance = centered.T @ centered / len(history)
    if params.view_confidence == 0:
        return prior_mean, covariance

    # All views are absolute and the common tau cancels against view uncertainty.
    variance = np.diag(covariance)
    daily_vol = np.sqrt(variance)
    quoted_mean = direction * params.view_volatility_multiple * daily_vol / np.sqrt(SESSIONS_PER_YEAR)
    odds_against = (1 - params.view_confidence) / params.view_confidence
    uncertainty = np.diag(odds_against * variance)
    mean_shift = covariance @ np.linalg.solve(covariance + uncertainty, quoted_mean - prior_mean)

    # Dual of minimum KL divergence from a uniform prior with a mean constraint.
    standardized = centered / daily_vol
    target_shift = mean_shift / daily_vol

    def objective(tilt):
        scores = standardized @ tilt
        normalizer = logsumexp(scores)
        probabilities = np.exp(scores - normalizer)
        return normalizer - tilt @ target_shift, probabilities @ standardized - target_shift

    solution = minimize(
        objective, np.zeros(history.shape[1]), method="BFGS", jac=True,
        options={"gtol": 1e-9, "maxiter": 300},
    )
    if not np.isfinite(solution.x).all() or np.max(np.abs(solution.jac)) > 1e-7:
        raise RuntimeError(f"Entropy tilt could not attain the posterior view: {solution.message}")
    scores = standardized @ solution.x
    probabilities = np.exp(scores - logsumexp(scores))
    posterior_mean = probabilities @ history
    deviations = history - posterior_mean
    posterior_covariance = deviations.T @ (probabilities[:, None] * deviations)
    return posterior_mean, posterior_covariance


def maximum_sharpe(mean, covariance):
    # With nonpositive means the best fully invested Sharpe is at a simplex vertex.
    if mean.max() <= 0:
        weights = np.zeros_like(mean)
        weights[np.argmax(mean / np.sqrt(np.diag(covariance)))] = 1.0
        return weights

    # NNLS minimizes x' covariance x / 2 - mean' x over the nonnegative cone.
    # Re-scaling the solution to unit sum maximizes Sharpe on the simplex.
    cholesky = np.linalg.cholesky(covariance)
    weights, _ = nnls(cholesky.T, solve_triangular(cholesky, mean, lower=True))
    return weights / weights.sum()


def monthly_targets(close_returns, first, params):
    dates = close_returns.index
    first_sessions = ~dates.to_period("M").duplicated()
    returns = close_returns.to_numpy()
    targets = {}
    for fill_row in np.flatnonzero(first_sessions & (np.arange(len(dates)) >= first)):
        signal_row = fill_row - params.signal_lag_sessions
        if signal_row < max(params.covariance_sessions, params.momentum_sessions):
            raise ValueError(f"Insufficient history for {dates[fill_row].date()}")
        signal_end = signal_row + 1
        history = returns[signal_end - params.covariance_sessions:signal_end]
        trailing = returns[signal_end - params.momentum_sessions:signal_end]
        direction = np.sign(np.log1p(trailing).sum(axis=0))
        try:
            mean, covariance = posterior_scenarios(history, direction, params)
            targets[fill_row] = maximum_sharpe(mean, covariance)
        except (np.linalg.LinAlgError, RuntimeError) as error:
            raise RuntimeError(f"Allocation failed for signal {dates[signal_row].date()}") from error
    return targets


def resize_at_open(open_values, cash, weights, friction):
    opening_total = float(open_values.sum()) + cash
    # Find the affordable post-friction total on the cash-feasible side.
    lower, upper = 0.0, opening_total
    for _ in range(48):
        size = (lower + upper) / 2
        spent = size + friction * np.abs(weights * size - open_values).sum()
        if spent <= opening_total:
            lower = size
        else:
            upper = size
    new_values = weights * lower
    traded = np.abs(new_values - open_values)
    remaining_cash = opening_total - float(new_values.sum() + friction * traded.sum())
    if remaining_cash < -1e-12 * opening_total:
        raise RuntimeError("Rebalance exceeds available cash")
    turnover = float(traded.sum() / opening_total)
    trades = int(np.count_nonzero(traded > 1e-9 * opening_total))
    return new_values, max(0.0, remaining_cash), turnover, trades


def simulate(overnight, intraday, first, targets, friction):
    gaps, sessions = overnight.to_numpy(), intraday.to_numpy()
    positions = np.zeros(gaps.shape[1])
    cash = 1.0
    rows = []
    for row in range(first, len(gaps)):
        previous_total = positions.sum() + cash
        opening_values = positions * gaps[row]
        turnover, trades = 0.0, 0
        if row in targets:
            opening_values, cash, turnover, trades = resize_at_open(
                opening_values, cash, targets[row], friction,
            )
        positions = opening_values * sessions[row]
        closing_total = positions.sum() + cash
        rows.append((closing_total / previous_total - 1, turnover, trades, cash))
    return pd.DataFrame(
        rows, index=overnight.index[first:], columns=["return", "turnover", "n_trades", "cash"],
    )


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    growth = np.cumprod(1 + returns.to_numpy())
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() * annualizer / excess_volatility) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    universe = config["universe"]
    benchmark, risk_free_proxy = config["benchmark"], config["risk_free_proxy"]
    tickers = [*universe, benchmark, risk_free_proxy]
    if len(tickers) != len(set(tickers)):
        raise ValueError("Expected distinct strategy, benchmark, and risk-free symbols")
    dates = config["dates"]
    warmup, start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("warmup_start", "backtest_start", "is_end", "backtest_end")
    )
    if not warmup < start < is_end < end:
        raise ValueError("Invalid warm-up or evaluation period")
    official = Parameters(**config["parameters"])

    raw_tables, fetched_at = fetch_data(
        tickers, warmup.date().isoformat(), (end + pd.Timedelta(days=1)).date().isoformat(),
    )
    gaps, sessions = market_relatives(raw_tables, benchmark)
    if gaps.index[-1] < end - pd.Timedelta(days=3):
        raise ValueError("Yahoo Finance history ends before the requested evaluation period")
    close_returns = gaps * sessions - 1.0
    risk_free = close_returns[risk_free_proxy]
    signal_returns = close_returns[universe]
    first = int(gaps.index.searchsorted(start))
    is_stop = int(gaps.index.searchsorted(is_end, side="right"))
    if not 0 < first < is_stop < len(gaps):
        raise ValueError("Missing warm-up, in-sample, or out-of-sample history")
    strategy_gaps, strategy_sessions = gaps[universe], sessions[universe]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward ex-date total-return ratios")
    print("ROBUSTNESS (IS ONLY)")
    parameter_trials = {official}
    for case in config["robustness_is_only"]:
        trial = Parameters(**(config["parameters"] | case["overrides"]))
        if trial in parameter_trials:
            raise ValueError(f"Duplicate parameter combination: {case['label']}")
        parameter_trials.add(trial)
        targets = monthly_targets(signal_returns.iloc[:is_stop], first, trial)
        daily_results = simulate(
            strategy_gaps.iloc[:is_stop], strategy_sessions.iloc[:is_stop], first, targets, trial.friction,
        )
        print(f"  {case['label']}: {json.dumps(metrics(daily_results, risk_free), allow_nan=False)}")

    targets = monthly_targets(signal_returns, first, official)
    daily_results = simulate(strategy_gaps, strategy_sessions, first, targets, official.friction)
    benchmark_results = simulate(
        gaps[[benchmark]], sessions[[benchmark]], first, {first: np.ones(1)}, official.friction,
    )
    periods = {"is": slice(0, is_stop - first), "oos": slice(is_stop - first, None), "full": slice(None)}
    strategy_report, benchmark_report = {}, {}
    for name, period in periods.items():
        strategy_report[name] = metrics(daily_results.iloc[period], risk_free)
        benchmark_report[name] = metrics(benchmark_results.iloc[period], risk_free)
        print(f"{name.upper()} {json.dumps(strategy_report[name], allow_nan=False)}")
        print(f"BENCHMARK_{name.upper()} {benchmark} {json.dumps(benchmark_report[name], allow_nan=False)}")
    if strategy_report["full"]["n_trades"] == 0:
        raise RuntimeError("Official run produced zero trades")

    print("LOOK_AHEAD_CHECK: lagged close windows, open-only sizing, split-adjusted bars, "
          "ex-date distributions, fixed parameters and IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {len(parameter_trials)}")
    report = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": daily_results.index[is_stop - first - 1].date().isoformat(),
            "oos_start": daily_results.index[is_stop - first].date().isoformat(),
        },
        **strategy_report,
        "benchmark": {"ticker": benchmark, **benchmark_report["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

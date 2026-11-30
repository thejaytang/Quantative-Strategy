"""C271 weekly ETF kernel mean-variance research backtest.

Paper: https://arxiv.org/abs/2507.10701
Related source references (ideas only):
  sig-trading (MIT): https://github.com/gaetanX21/sig-trading
  https://raw.githubusercontent.com/gaetanX21/sig-trading/main/src/trading_strategy.py
  sigkernel (Apache-2.0): https://github.com/crispitagorico/sigkernel
  https://raw.githubusercontent.com/crispitagorico/sigkernel/master/sigkernel/sigkernel.py
  KSig (Apache-2.0): https://github.com/tgcsaba/ksig
RBF library call (BSD-3-Clause): https://pypi.org/project/scikit-learn/
  https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.rbf_kernel.html
"""

from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.linalg import solve
from sklearn.metrics.pairwise import rbf_kernel
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(f"yahoo-ohlc-actions-v1:{tickers}:{start}:{end}".encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yfinance-{key}.csv"

    if snapshot.exists():
        with snapshot.open() as handle:
            fetched_at = handle.readline().strip()
            datetime.fromisoformat(fetched_at)
            history = pd.read_csv(
                handle, index_col="date", parse_dates=["date"], float_precision="round_trip"
            )
    else:
        # Keep the downloader's transient session state out of the price snapshot.
        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=False, actions=True, interval="1d", multi_level_index=True,
                threads=False, progress=False, timeout=15,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo returned no daily bars")
        history = pd.DataFrame(index=raw.index)
        for ticker in tickers:
            history[f"{ticker}_open"] = raw[("Open", ticker)]
            history[f"{ticker}_close"] = raw[("Close", ticker)]
            history[f"{ticker}_distribution"] = raw[("Dividends", ticker)]
            if ("Capital Gains", ticker) in raw.columns:
                history[f"{ticker}_distribution"] += raw[("Capital Gains", ticker)].fillna(0.0)
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")

    if (history.empty or not history.index.is_monotonic_increasing
            or not history.index.is_unique or not np.isfinite(history.to_numpy()).all()):
        raise ValueError("Daily prices or distributions are incomplete or malformed")
    if (history.index[0] < start or history.index[-1] > end
            or (history.index[0] - start).days > 7 or (end - history.index[-1]).days > 7):
        raise ValueError("Daily bars do not cover the requested date range")
    if ((history.filter(regex=r"_(open|close)$") <= 0).any().any()
            or (history.filter(regex=r"_distribution$") < 0).any().any()):
        raise ValueError("Daily prices must be positive and distributions nonnegative")

    if not snapshot.exists():
        with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as handle:
            partial = Path(handle.name)
            try:
                handle.write(fetched_at + "\n")
                history.to_csv(handle, index_label="date", date_format="%Y-%m-%d")
                handle.flush()
                partial.replace(snapshot)
            finally:
                partial.unlink(missing_ok=True)
    return history, fetched_at


def total_return_prices(history, tickers):
    """Reinvest on the ex-date open using only the open and the per-share distribution."""
    opens = history[[f"{ticker}_open" for ticker in tickers]].to_numpy()
    closes = history[[f"{ticker}_close" for ticker in tickers]].to_numpy()
    distributions = history[[f"{ticker}_distribution" for ticker in tickers]].to_numpy()
    factor = np.cumprod(1.0 + distributions / opens, axis=0)
    return opens * factor, closes * factor


def fit_weights(paths, outcomes, path_today, model):
    """Optimize the empirical regularized mean-variance objective in the RBF span."""
    mean = paths.mean(axis=0)
    scale = np.maximum(paths.std(axis=0), 1e-8)
    scaled_paths = (paths - mean) / scale
    scaled_today = ((path_today - mean) / scale)[None, :]
    gamma = model["gamma_multiplier"] / paths.shape[1]
    gram = rbf_kernel(scaled_paths, gamma=gamma) * (outcomes @ outcomes.T)

    # For payoff feature rows F with F F.T = gram, set Z = H F / sqrt(n),
    # where H centers observations. Eliminate the feature-space parameters
    # from (ridge I + eta Z.T Z) beta = mean(F) using the symmetric dual.
    n = len(paths)
    root_n = np.sqrt(n)
    row_mean = gram.mean(axis=1)
    grand_mean = row_mean.mean()
    system = (gram - row_mean[:, None] - row_mean[None, :] + grand_mean) / n
    ridge = model["ridge"]
    system.flat[::n + 1] += ridge / model["risk_aversion"]
    correction = solve(system, (row_mean - grand_mean) / root_n, assume_a="pos")
    coefficients = (1.0 / n - (correction - correction.mean()) / root_n) / ridge
    similarities = rbf_kernel(scaled_today, scaled_paths, gamma=gamma)[0]
    return (similarities * coefficients) @ outcomes


def long_only(raw_weights):
    """Euclidean projection onto nonnegative weights with gross exposure at most one."""
    positive = np.maximum(raw_weights, 0.0)
    if positive.sum() <= 1.0:
        return positive
    ordered = np.sort(positive)[::-1]
    ranks = np.arange(1, len(ordered) + 1)
    thresholds = (np.cumsum(ordered) - 1.0) / ranks
    cutoff = thresholds[ordered > thresholds][-1]
    weights = np.maximum(positive - cutoff, 0.0)
    return weights / max(1.0, weights.sum())


def weekly_targets(dates, opens, closes, evaluation_start, lag, model):
    weeks = dates.to_period("W-FRI").asi8
    signals = np.flatnonzero(np.r_[True, weeks[1:] != weeks[:-1]])
    path_days = model["path_days"]
    signals = signals[(signals >= path_days) & (signals + lag < len(dates))]
    fills = signals + lag
    first_evaluation = dates.searchsorted(evaluation_start)
    log_returns = np.diff(np.log(closes), axis=0)
    paths = np.array([log_returns[t - path_days:t].ravel() for t in signals])
    targets = {}
    for row in np.flatnonzero(fills >= first_evaluation):
        signal = signals[row]
        completed = np.searchsorted(fills[1:], signal, side="right")
        first = completed - model["training_weeks"]
        if first < 0:
            raise ValueError(f"Too little completed training history at {dates[signal].date()}")
        # Return labels begin after their own signal and end by this signal's close.
        past_opens = opens[fills[first:completed + 1]]
        outcomes = past_opens[1:] / past_opens[:-1] - 1.0
        raw_weights = fit_weights(paths[first:completed], outcomes, paths[row], model)
        targets[dates[fills[row]]] = long_only(raw_weights)
    return targets


def rebalance(open_values, cash, weights, rate):
    """Solve for post-cost value so target quantities can be bought with available cash."""
    value_before = open_values.sum() + cash
    low, high = 0.0, value_before
    for _ in range(45):
        value = (low + high) / 2.0
        traded = np.abs(value * weights - open_values).sum()
        if value + rate * traded > value_before:
            high = value
        else:
            low = value
    value_after = low
    next_values = value_after * weights
    traded = np.abs(next_values - open_values)
    cash_after = value_after * max(0.0, 1.0 - weights.sum())
    if not np.isclose(next_values.sum() + cash_after + traded.sum() * rate,
                      value_before, rtol=1e-12, atol=0.0):
        raise ArithmeticError("Rebalance failed to conserve value after friction")
    trade_count = int(np.count_nonzero(traded > value_before * 1e-12))
    return next_values, cash_after, traded.sum() / value_before, trade_count


def simulate(dates, opens, closes, targets, capital, rate):
    if not 0.0 <= rate < 1.0:
        raise ValueError("Combined commission and slippage must be in [0, 10000) bps")
    positions = np.zeros(opens.shape[1])
    cash = prior_value = capital
    records = []
    for date, opening, closing in zip(dates, opens, closes, strict=True):
        turnover, n_trades = 0.0, 0
        if date in targets:
            open_values, cash, turnover, n_trades = rebalance(
                positions * opening, cash, targets[date], rate
            )
            positions = open_values / opening
        close_value = positions @ closing + cash
        records.append((close_value / prior_value - 1.0, turnover, n_trades))
        prior_value = close_value
    return pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    count = len(returns)
    if count < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions and aligned BIL returns")
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / count) - 1.0),
        "ann_vol": float(scale * volatility),
        "sharpe": float(scale * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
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
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    universe = config["universe"]
    benchmark_ticker = config["benchmark"]
    risk_free_ticker = config["risk_free"]
    if len(set(universe)) != len(universe) or benchmark_ticker not in universe:
        raise ValueError("Use distinct universe tickers and include the benchmark")
    tickers = list(dict.fromkeys([*universe, risk_free_ticker]))
    date_start, evaluation_start, oos_start, date_end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "evaluation_start", "oos_start", "end")
    )
    if not date_start < evaluation_start < oos_start <= date_end:
        raise ValueError("Dates must be ordered from warm-up through the OOS end")
    model = config["model"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    capital = execution["initial_capital"]
    cost_bps, slippage_bps = execution["cost_bps"], execution["slippage_bps"]
    if (type(lag) is not int or lag < 1 or capital <= 0 or min(cost_bps, slippage_bps) < 0
            or model["path_days"] < 1 or model["training_weeks"] < 2
            or min(model["gamma_multiplier"], model["ridge"], model["risk_aversion"]) <= 0):
        raise ValueError("Invalid execution lag, friction, capital or model parameters")
    rate = (cost_bps + slippage_bps) / 10_000.0

    history, fetched_at = load_prices(tickers, date_start, date_end)
    dates = history.index
    all_opens, all_closes = total_return_prices(history, tickers)
    opens, closes = all_opens[:, :len(universe)], all_closes[:, :len(universe)]
    risk_free = pd.Series(all_closes[:, tickers.index(risk_free_ticker)], index=dates).pct_change()
    first = dates.searchsorted(evaluation_start)
    split = dates.searchsorted(oos_start)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, distributions reinvested at ex-date open")

    print("ROBUSTNESS (IS ONLY)", flush=True)
    robust = config["robustness"]
    variants = [
        (f"{name}={value}", {**model, name: value}, rate)
        for name in ("path_days", "ridge") for value in robust[name]
    ]
    variants.append((f"friction_multiplier={robust['friction_multiplier']}",
                     model, rate * robust["friction_multiplier"]))
    for label, variant, variant_rate in variants:
        targets = weekly_targets(dates[:split], opens[:split], closes[:split], evaluation_start, lag, variant)
        daily = simulate(dates[first:split], opens[first:split], closes[first:split],
                         targets, capital, variant_rate)
        print(f"IS {label}: " + json.dumps(metrics(daily, risk_free), allow_nan=False), flush=True)

    targets = weekly_targets(dates, opens, closes, evaluation_start, lag, model)
    daily_results = simulate(dates[first:], opens[first:], closes[first:], targets, capital, rate)
    benchmark_column = universe.index(benchmark_ticker)
    benchmark_results = simulate(
        dates[first:], opens[first:, benchmark_column:benchmark_column + 1],
        closes[first:, benchmark_column:benchmark_column + 1], {dates[first]: np.ones(1)}, capital, rate,
    )
    official = split_metrics(daily_results, risk_free, oos_start)
    benchmark = split_metrics(benchmark_results, risk_free, oos_start)
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK {benchmark_ticker} {period.upper()}: "
              + json.dumps(benchmark[period], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[first].date()), "end": str(dates[-1].date())},
        **official,
        "benchmark": {"ticker": benchmark_ticker, **benchmark},
    }, allow_nan=False), flush=True)


if __name__ == "__main__":
    with threadpool_limits(limits=1, user_api="blas"):
        main()

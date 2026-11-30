"""Rolling cross-asset K-Means and within-cluster maximum Sharpe.

Paper: Keon Vin Park (2025), CC BY 4.0, https://arxiv.org/abs/2501.12074
Full text: https://arxiv.org/html/2501.12074v2
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
https://github.com/ranaroussi/yfinance/blob/main/doc/source/advanced/caching.rst
Method references (independent implementation):
skfolio (BSD-3-Clause): https://skfolio.org/auto_examples/clustering/plot_4_nco.html
https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/cluster/_nco.py
https://pypi.org/project/skfolio/
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html
"""

import hashlib
import io
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import solve_triangular
from scipy.optimize import nnls
from sklearn.cluster import KMeans
from sklearn.covariance import LedoitWolf
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    clusters: int
    random_seed: int
    kmeans_restarts: int


# --- DATA FETCH (network) ---
def fetch_raw_prices(tickers, start, end):
    """Return the same untransformed yfinance table from download or CSV."""
    cache_dir = Path("data_cache")
    digest = hashlib.sha256(",".join(sorted(tickers)).encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_daily_actions_{start}_{end}_{digest}.csv"

    if not cache_file.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers=list(tickers), start=start, end=end + pd.Timedelta(days=1),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                keepna=True, ignore_tz=True, group_by="column", threads=4,
                progress=False, timeout=10,
            )
            required = [(field, ticker) for field in ("Open", "Close") for ticker in tickers]
            if raw is None or raw.empty or not all(key in raw.columns for key in required):
                raise RuntimeError("Yahoo Finance returned an incomplete price table.")
            if raw.loc[:, required].isna().any().any():
                raise RuntimeError("Yahoo Finance returned missing opens or closes.")
            if raw.index[0].date() > start + pd.Timedelta(days=7) or (
                raw.index[-1].date() < end - pd.Timedelta(days=7)
            ):
                raise RuntimeError("Yahoo Finance returned truncated daily history.")

            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = raw.to_csv().encode("utf-8")
            staged = Path(scratch) / cache_file.name
            staged.write_bytes(f"# fetched_at={fetched_at}\n".encode() + csv_bytes)
            staged.replace(cache_file)

    with cache_file.open("rb") as snapshot:
        prefix = "# fetched_at="
        header = snapshot.readline().decode("utf-8").strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing download timestamp in {cache_file}.")
        fetched_at = header.removeprefix(prefix)
        if datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError(f"Download timestamp lacks a UTC offset in {cache_file}.")
        raw = pd.read_csv(
            io.BytesIO(snapshot.read()), header=[0, 1], index_col=0, parse_dates=True,
        )
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, tickers):
    """Build open and close index levels using the ex-date open for reinvestment."""
    if not isinstance(raw.index, pd.DatetimeIndex) or (
        raw.index.hasnans or not raw.index.is_unique or not raw.index.is_monotonic_increasing
    ):
        raise ValueError("Daily prices require unique, ascending session dates.")
    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("All session opens and closes must be positive and finite.")

    distributions = raw["Dividends"].loc[:, tickers].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Cash distributions must be nonnegative and finite.")

    # Yahoo expresses prices and distributions on a common split-adjusted basis.
    overnight = (opens + distributions) / closes.shift(1)
    daily_growth = overnight * (closes / opens)
    daily_growth.iloc[0] = 1.0
    close_index = daily_growth.cumprod()
    open_index = close_index.shift(1) * overnight
    return open_index, close_index


def max_sharpe_weights(returns):
    if returns.shape[1] == 1:
        return np.ones(1)

    means = returns.mean(axis=0)
    covariance = LedoitWolf().fit(returns).covariance_
    if means.max() <= 0.0:
        # With nonpositive means, convexity of volatility bounds the Sharpe
        # ratio of any long-only mix by the best single-asset Sharpe ratio.
        best = np.argmax(means / np.sqrt(covariance.diagonal()))
        weights = np.zeros_like(means)
        weights[best] = 1.0
        return weights

    # If C = L L^T, minimizing ||L^T x - L^-1 mu||^2 for x >= 0
    # gives the tangency direction. Normalize it to the cluster budget.
    cholesky = np.linalg.cholesky(covariance)
    transformed_means = solve_triangular(cholesky, means, lower=True)
    direction, _ = nnls(cholesky.T, transformed_means)
    return direction / direction.sum()


def portfolio_weights(window, model):
    log_paths = window.T
    standardized = (log_paths - log_paths.mean(axis=1, keepdims=True)) / log_paths.std(
        axis=1, keepdims=True
    )
    labels = KMeans(
        n_clusters=model.clusters, n_init=model.kmeans_restarts,
        random_state=model.random_seed,
    ).fit_predict(standardized)
    if np.unique(labels).size != model.clusters:
        raise ValueError("K-Means produced fewer clusters than requested.")

    returns = np.expm1(window)
    weights = np.zeros(window.shape[1])
    for label in range(model.clusters):
        members = labels == label
        weights[members] = max_sharpe_weights(returns[:, members]) / model.clusters
    return weights


def rebalance_at_open(positions, cash, prices, weights, friction):
    current = positions * prices
    open_value = current.sum() + cash
    intended = weights * open_value
    sales = np.maximum(current - intended, 0.0)
    buys = np.maximum(intended - current, 0.0)
    cash += (1.0 - friction) * sales.sum()
    buy_cost = (1.0 + friction) * buys.sum()
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash -= (1.0 + friction) * buys.sum()
    if cash < -1e-12 * open_value:
        raise ArithmeticError("Rebalance exceeded the available cash.")
    positions = (current - sales + buys) / prices
    turnover = (sales.sum() + buys.sum()) / open_value
    fills = np.count_nonzero(sales + buys > 1e-12 * open_value)
    return positions, max(cash, 0.0), turnover, fills


def simulate(opens, closes, start, lag, friction, model=None):
    dates = closes.index
    first = dates.searchsorted(start)
    open_values = opens.to_numpy()
    close_values = closes.to_numpy()
    asset_count = closes.shape[1]
    equal_weights = np.full(asset_count, 1.0 / asset_count)
    month_start = np.flatnonzero(dates.month[1:] != dates.month[:-1]) + 1
    signal_indices = set(month_start[month_start >= first])
    if model is not None and first < model.lookback_sessions:
        raise ValueError("Insufficient history before the performance period.")
    log_returns = np.diff(np.log(close_values), axis=0)

    positions = np.zeros(asset_count)
    cash = prior_close_value = 1.0
    pending_weights = {}
    rows = []
    for i in range(first, len(dates)):
        turnover = 0.0
        fills = 0
        if i in pending_weights:
            positions, cash, turnover, fills = rebalance_at_open(
                positions, cash, open_values[i], pending_weights.pop(i), friction,
            )
        close_value = positions @ close_values[i] + cash
        rows.append((close_value / prior_close_value - 1.0, turnover, fills))
        prior_close_value = close_value

        if i in signal_indices:
            weights = equal_weights
            if model is not None:
                # Row i-1 of the diff ends at the close of session i.
                weights = portfolio_weights(log_returns[i - model.lookback_sessions:i], model)
            pending_weights[i + lag] = weights

    return pd.DataFrame(rows, index=dates[first:], columns=["return", "turnover", "fills"])


def metrics(daily_results, bill_returns):
    if len(daily_results) < 2:
        raise ValueError("Each metrics period must have at least two trading sessions.")
    daily = daily_results["return"].to_numpy()
    excess = daily - bill_returns.loc[daily_results.index].to_numpy()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + daily)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(vol * scale),
        "sharpe": float(daily.mean() * scale / vol) if vol else None,
        "sharpe_excess": float(excess.mean() * scale / excess_vol) if excess_vol else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["fills"].sum()),
    }


def period_metrics(daily_results, bill_returns, oos_start):
    inside = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[inside], bill_returns),
        "oos": metrics(daily_results.loc[~inside], bill_returns),
        "full": metrics(daily_results, bill_returns),
    }


def robustness_trials(model, friction, settings):
    for lookback in settings["lookback_sessions"]:
        yield f"lookback_sessions={lookback}", replace(model, lookback_sessions=lookback), friction
    for clusters in settings["clusters"]:
        yield f"clusters={clusters}", replace(model, clusters=clusters), friction
    multiple = settings["friction_multiplier"]
    yield f"commission_and_slippage_x{multiple}", model, friction * multiple


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    bill_ticker = config["bill_ticker"]
    tickers = [*universe, bill_ticker]
    data_start = pd.Timestamp(config["data_start"]).date()
    start = pd.Timestamp(config["start"])
    oos_start = pd.Timestamp(config["oos_start"])
    end = pd.Timestamp(config["end"]).date()
    lag = config["lag_sessions"]
    model = Model(**config["model"])
    commission = config["execution"]["commission_bps"]
    slippage = config["execution"]["slippage_bps"]
    friction = (commission + slippage) / 10_000
    trials = list(robustness_trials(model, friction, config["robustness"]))

    if not (data_start < start.date() < oos_start.date() <= end):
        raise ValueError("Dates must define warmup, in-sample, and out-of-sample periods.")
    if len(tickers) != len(set(tickers)):
        raise ValueError("Provide distinct ETF symbols and a separate short-bill proxy.")
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Signal lag must be at least one trading session.")
    if commission < 0 or slippage < 0:
        raise ValueError("Commission and slippage must be nonnegative.")
    for _, trial_model, trial_friction in [("official", model, friction), *trials]:
        if not (1 <= trial_model.clusters <= len(universe) and trial_model.lookback_sessions >= 2):
            raise ValueError("Cluster count and lookback are out of range.")
        if not 0 <= trial_friction < 1:
            raise ValueError("Combined one-way friction must be in [0, 1).")

    raw, fetched_at = fetch_raw_prices(tickers, data_start, end)
    opens, closes = total_return_prices(raw, tickers)
    bill_returns = closes[bill_ticker].pct_change()
    opens = opens.loc[:, universe]
    closes = closes.loc[:, universe]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC plus ex-date open distribution reinvestment")

    inside = closes.index < oos_start
    trial_count = 0
    with threadpool_limits(limits=1):
        print("ROBUSTNESS (in-sample only)")
        for label, trial_model, trial_friction in trials:
            trial_results = simulate(
                opens.loc[inside], closes.loc[inside], start, lag, trial_friction, trial_model,
            )
            trial_count += 1
            print(f"  {label} {json.dumps(metrics(trial_results, bill_returns), allow_nan=False)}")
        daily_results = simulate(opens, closes, start, lag, friction, model)
        trial_count += 1
    benchmark_results = simulate(opens, closes, start, lag, friction)
    inside = daily_results.index < oos_start
    for period_fills in (daily_results.loc[inside, "fills"], daily_results.loc[~inside, "fills"]):
        if not period_fills.any():
            raise RuntimeError("Both performance periods require official strategy fills.")

    official = period_metrics(daily_results, bill_returns, oos_start)
    benchmark = period_metrics(benchmark_results, bill_returns, oos_start)
    for name, periods in [("STRATEGY", official), ("BENCHMARK monthly equal weight", benchmark)]:
        print(name)
        for period, values in periods.items():
            print(f"  {period.upper()} {json.dumps(values, allow_nan=False)}")

    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **official,
        "benchmark": benchmark,
    }
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

"""Rolling PCA and block-diagonal residual covariance for ETF allocation.

Paper (arXiv.org perpetual non-exclusive license):
Žignić, Begušić and Kostanjčar (2024), https://arxiv.org/abs/2407.03781
Full text: https://arxiv.org/html/2407.03781
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://pypi.org/project/yfinance/
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
Price basis: https://finance.yahoo.com/quote/XLF/history/

Research references (ideas only, no source code copied):
POET (GPL-2): https://raw.githubusercontent.com/cran/POET/master/R/zPOET.R
https://raw.githubusercontent.com/cran/POET/master/DESCRIPTION
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
scikit-learn (BSD-3-Clause), shrinkage function used as a library:
https://scikit-learn.org/stable/modules/generated/sklearn.covariance.ledoit_wolf.html
https://github.com/scikit-learn/scikit-learn/blob/main/COPYING
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import brentq, minimize
from scipy.spatial.distance import squareform
from sklearn.covariance import ledoit_wolf
import yaml


# --- DATA FETCH (network) ---
def fetch_raw(tickers, start, end):
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbols = sorted(tickers)
    query = ",".join([*symbols, start, end])
    key = sha256(query.encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_daily_ohlc_actions_{key}.csv"

    if not cache_file.is_file():
        with TemporaryDirectory(dir=cache_dir) as temp_dir:
            yf.set_tz_cache_location(temp_dir)
            table = yf.download(
                symbols,
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                group_by="column",
                auto_adjust=False,
                back_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                ignore_tz=True,
                threads=6,
                timeout=8,
                progress=False,
            )
            if table.empty or "Open" not in table:
                raise RuntimeError("Yahoo Finance did not return daily price data")
            received = table["Open"].reindex(columns=symbols).notna().any()
            if not received.all():
                raise RuntimeError(f"Yahoo Finance did not return prices for {list(received.index[~received])}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            pending = Path(temp_dir) / cache_file.name
            pending.write_bytes(f"# fetched_at={fetched_at}\n".encode() + table.to_csv().encode())
            pending.replace(cache_file)

    with cache_file.open("r", encoding="utf-8", newline="") as cached:
        prefix = "# fetched_at="
        header = cached.readline().strip()
        if not header.startswith(prefix):
            raise ValueError("Missing Yahoo Finance snapshot timestamp")
        fetched_at = header[len(prefix):]
        datetime.fromisoformat(fetched_at)
        table = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip")
    return table, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, start, end):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance dates must be unique and in increasing order")

    opens = raw["Open"].loc[:end, tickers]
    closes = raw["Close"].loc[:end, tickers]
    if pd.Timestamp(start) not in opens.index or opens.index[-1] != pd.Timestamp(end):
        raise ValueError("The configured first or last evaluation session is missing")
    for prices in (opens, closes):
        invalid = ~np.isfinite(prices) | (prices <= 0)
        if invalid.to_numpy().any():
            day, asset = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Missing or invalid price for {tickers[asset]} on {prices.index[day].date()}")

    distributions = pd.DataFrame(0.0, index=closes.index, columns=tickers)
    for field in ("Dividends", "Capital Gains"):
        if field in raw:
            distributions += raw[field].reindex_like(closes).fillna(0.0)
    if (~np.isfinite(distributions) | (distributions < 0)).to_numpy().any():
        raise ValueError("Yahoo Finance returned an invalid cash distribution")
    return opens, closes, distributions


def estimate_covariance(history, components, cutoff):
    observations, assets = history.shape
    centered = history - history.mean(axis=0)
    sample = centered.T @ centered / observations
    eigenvalues, eigenvectors = np.linalg.eigh(sample)
    factors = eigenvectors[:, -components:]
    common = (factors * eigenvalues[-components:]) @ factors.T
    residuals = centered - (centered @ factors) @ factors.T
    residual_cov = residuals.T @ residuals / observations

    if cutoff is None:
        groups = np.arange(assets)
    else:
        # Equation (24), using the empirical variation of each residual product.
        squares = residuals ** 2
        product_variance = squares.T @ squares / observations - residual_cov ** 2
        threshold = np.sqrt(np.maximum(product_variance, 0) * np.log(assets) / observations)
        distances = threshold / np.maximum(np.abs(residual_cov), 1e-15)
        tree = linkage(squareform(distances, checks=False), method="average")
        groups = fcluster(tree, t=cutoff, criterion="distance")

    structured = np.zeros_like(sample)
    for group in np.unique(groups):
        members = np.flatnonzero(groups == group)
        block = np.ix_(members, members)
        if len(members) == 1:
            structured[block] = residual_cov[block]
        else:
            structured[block], _ = ledoit_wolf(residuals[:, members], assume_centered=True)

    # Preserve positive definiteness even for a numerically degenerate block.
    covariance = common + structured
    return covariance + np.eye(assets) * (np.trace(sample) / assets * 1e-8)


def minimum_variance(covariance, max_weight):
    assets = covariance.shape[0]
    scaled = covariance / np.diag(covariance).mean()
    solution = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        np.full(assets, 1.0 / assets),
        jac=lambda weights: scaled @ weights,
        method="SLSQP",
        bounds=[(0.0, max_weight)] * assets,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones(assets)},
        options={"ftol": 1e-12, "maxiter": 300},
    )
    weights = solution.x
    if (not solution.success or abs(weights.sum() - 1) > 1e-8
            or weights.min() < -1e-8 or weights.max() > max_weight + 1e-8):
        raise RuntimeError(f"Minimum-variance optimization failed: {solution.message}")
    weights = np.clip(weights, 0.0, max_weight)
    return weights / weights.sum()


def monthly_schedule(dates, start, end, lag):
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    schedule = {}
    for first in first_sessions:
        signal = first - 1
        fill = signal + lag
        if fill < len(dates) and start <= dates[fill] <= end:
            if dates[signal] >= dates[fill]:
                raise ValueError("Each fill must follow the signal by at least one session")
            schedule[dates[fill]] = signal
    return schedule


def model_targets(returns, schedule, lookback, components, cutoff, max_weight):
    if not 1 <= components < min(lookback, returns.shape[1]):
        raise ValueError("Invalid PCA dimension")
    if cutoff is not None and cutoff <= 0:
        raise ValueError("The clustering cutoff must be positive")
    targets = {}
    for fill_day, signal in schedule.items():
        first = signal - lookback + 1
        if first < 1:
            raise ValueError(f"Insufficient pre-signal history for the {fill_day.date()} fill")
        history = returns.iloc[first:signal + 1].to_numpy()
        covariance = estimate_covariance(history, components, cutoff)
        targets[fill_day] = minimum_variance(covariance, max_weight)
    return targets


def fill_at_open(positions, cash, opening, target, friction):
    current = positions * opening
    opening_value = cash + current.sum()

    def funding_gap(fraction):
        trades = fraction * target - current / opening_value
        return fraction + friction * np.abs(trades).sum() - 1.0

    fraction = brentq(funding_gap, 0.0, 1.0, xtol=1e-14)
    change = target * (fraction * opening_value) - current
    change[np.abs(change) < opening_value * 1e-10] = 0.0
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sells.sum() * (1.0 - friction)
    requested = buys.sum() * (1.0 + friction)
    if requested > 0:
        buys *= min(1.0, cash * (1.0 - 1e-12) / requested)
    cash -= buys.sum() * (1.0 + friction)
    if cash < 0:
        raise RuntimeError("Simulated cash fell below zero")

    traded = sells + buys
    return (current - sells + buys) / opening, cash, traded.sum() / opening_value, np.count_nonzero(traded)


def simulate(opens, closes, distributions, targets, friction):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day, opening, closing, payout in zip(
        opens.index, opens.to_numpy(), closes.to_numpy(), distributions.to_numpy(), strict=True
    ):
        distribution_cash = positions @ payout
        turnover = trades = 0
        if day in targets:
            positions, cash, turnover, trades = fill_at_open(positions, cash, opening, targets[day], friction)
        cash += distribution_cash
        value = cash + positions @ closing
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "n_trades"])


def performance(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reported period needs at least two sessions")
    excess = returns - risk_free.loc[returns.index]
    cumulative = (1 + returns).cumprod()
    gross = cumulative.iloc[-1]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(gross ** (252.0 / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(252.0)),
        "sharpe": float(np.sqrt(252.0) * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(np.sqrt(252.0) * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((cumulative / cumulative.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(gross - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252.0),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    dates = daily_results.index
    return {
        "is": performance(daily_results.loc[dates <= is_end], risk_free),
        "oos": performance(daily_results.loc[dates > is_end], risk_free),
        "full": performance(daily_results, risk_free),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    tickers = [*universe, risk_free_ticker]
    start, is_end, end = (pd.Timestamp(config[key]) for key in ("start", "is_end", "end"))
    lag = config["lag_sessions"]
    lookback = config["lookback_sessions"]
    max_weight = config["max_weight"]
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    if len(set(tickers)) != len(tickers) or len(universe) < 2:
        raise ValueError("The universe and cash proxy must contain distinct tickers")
    if not start < is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Invalid period boundaries or execution lag")
    if not 1 / len(universe) <= max_weight <= 1:
        raise ValueError("Infeasible single-asset weight limit")
    if min(cost_bps, slippage_bps) < 0 or not 0 <= cost_bps + slippage_bps < 10000:
        raise ValueError("Invalid execution costs")
    friction = (cost_bps + slippage_bps) / 10000.0

    raw, fetched_at = fetch_raw(tickers, config["download_start"], config["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close plus explicit ex-date cash distributions")
    opens, closes, distributions = prepare_prices(raw, tickers, start, end)
    total_returns = (closes + distributions) / closes.shift(1) - 1.0
    risk_free = total_returns[risk_free_ticker].copy()
    risk_free.loc[start] = closes.at[start, risk_free_ticker] / opens.at[start, risk_free_ticker] - 1.0
    asset_returns = total_returns.loc[:, universe]
    trade_opens = opens.loc[start:end, universe]
    trade_closes = closes.loc[start:end, universe]
    trade_distributions = distributions.loc[start:end, universe]
    schedule = monthly_schedule(asset_returns.index, start, end, lag)

    print("LOOKAHEAD_CHECK: trailing closes; fills at a later open; ex-date distributions credited at close; "
          "split-consistent price units; sensitivity runs stop at the IS boundary.")
    print("ROBUSTNESS (IS only)")
    is_schedule = {day: signal for day, signal in schedule.items() if day <= is_end}
    trials = 0
    for variant in config["robustness"]:
        targets = model_targets(
            asset_returns.loc[:is_end], is_schedule, lookback,
            variant.get("components", config["components"]),
            variant.get("cluster_cutoff", config["cluster_cutoff"]), max_weight,
        )
        daily_results = simulate(
            trade_opens.loc[:is_end], trade_closes.loc[:is_end], trade_distributions.loc[:is_end],
            targets, friction,
        )
        trials += 1
        print(f"  {variant['name']}: {json.dumps(performance(daily_results, risk_free), allow_nan=False)}")

    targets = model_targets(
        asset_returns, schedule, lookback, config["components"], config["cluster_cutoff"], max_weight
    )
    official = simulate(trade_opens, trade_closes, trade_distributions, targets, friction)
    trials += 1
    official_metrics = period_metrics(official, risk_free, is_end)
    if official_metrics["full"]["n_trades"] == 0:
        raise RuntimeError("The official simulation did not execute any trades")

    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(schedule, equal_weights)
    benchmark = simulate(trade_opens, trade_closes, trade_distributions, benchmark_targets, friction)
    benchmark_metrics = period_metrics(benchmark, risk_free, is_end)
    print("BENCHMARK: monthly equal weight in the same ETF universe, net of the same costs")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(official_metrics[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_metrics[period], allow_nan=False)}")

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": start.date().isoformat(), "end": end.date().isoformat()},
        **official_metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

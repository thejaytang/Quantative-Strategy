"""Research backtest for cross-asset empirical lambda-quantile allocation.

Ilaria Peri and Linus Wunderlich (2026), Numerical methods for lambda
quantiles: robust evaluation and portfolio optimisation.
https://arxiv.org/abs/2605.06220 and https://arxiv.org/html/2605.06220v1
(arXiv perpetual non-exclusive distribution license). Uses the empirical
definition and the portfolio constraint structure from sections 3.5 and 4.

Open-source references (independent implementation):
PyPortfolioOpt EfficientCVaR, MIT, for historical scenario constraints:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://pypi.org/project/pyportfolioopt/
SciPy linprog, BSD-3-Clause, for the fixed-tail CVaR linear program:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(Apache-2.0, https://github.com/ranaroussi/yfinance).
"""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy import sparse
from scipy.optimize import linprog


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted Open/Close; explicit ex-date cash distributions"


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = json.dumps([sorted(tickers), start, end]).encode()
    cache_path = cache_dir / f"yahoo_daily_{hashlib.sha256(key).hexdigest()[:16]}.csv"
    prefix = "# fetched_at="
    if not cache_path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as support_dir:
            yf.set_tz_cache_location(support_dir)
            raw = yf.download(
                tickers,
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                progress=False,
                timeout=10,
            )
        if raw.empty or not all(("Close", ticker) in raw for ticker in tickers):
            raise RuntimeError("Yahoo Finance did not return all requested tickers.")
        if raw["Close"].loc[:, tickers].isna().any().any():
            raise RuntimeError("Yahoo Finance returned incomplete closing prices.")
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        with NamedTemporaryFile(mode="wb", dir=cache_dir, delete=False) as snapshot:
            snapshot.write(f"{prefix}{fetched_at}\n".encode())
            snapshot.write(raw.to_csv(lineterminator="\n").encode())
        Path(snapshot.name).replace(cache_path)

    with cache_path.open("rb") as snapshot:
        header = snapshot.readline().decode().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_path}")
        fetched_at = header.removeprefix(prefix)
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at


# --- END DATA FETCH ---


def prepare_prices(raw, tickers):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be unique and in chronological order.")

    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    for prices in (opens, closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("An ETF has a missing or nonpositive Open/Close.")

    distributions = raw["Dividends"].loc[:, tickers]
    if "Capital Gains" in raw:
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers, fill_value=0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid distribution data.")
    return opens, closes, distributions


def lambda_quantiles(scenarios, knots, probabilities):
    """Return the first strict empirical CDF crossing for each candidate."""
    ordered = np.sort(scenarios, axis=0)
    ranks = np.arange(1, len(ordered) + 1)[:, None] / len(ordered)
    levels = np.interp(ordered, knots, probabilities)
    first_crossings = np.argmax(ranks > levels, axis=0)
    return ordered[first_crossings, np.arange(ordered.shape[1])]


def min_cvar_weights(scenarios, means, mean_floor, cap, tail_probability):
    """Solve for weights, a loss threshold and nonnegative scenario excesses."""
    n_scenarios, n_assets = scenarios.shape
    objectives = np.r_[np.zeros(n_assets), 1.0, np.full(n_scenarios, 1 / (n_scenarios * tail_probability))]
    budget = np.r_[np.ones(n_assets), np.zeros(n_scenarios + 1)][None, :]
    mean_limit = np.r_[-means, np.zeros(n_scenarios + 1)][None, :]
    loss_limits = sparse.hstack(
        [sparse.csr_matrix(-scenarios), sparse.csr_matrix(-np.ones((n_scenarios, 1))), -sparse.eye(n_scenarios)]
    )
    result = linprog(
        objectives,
        A_ub=sparse.vstack([loss_limits, sparse.csr_matrix(mean_limit)], format="csr"),
        b_ub=np.r_[np.zeros(n_scenarios), -mean_floor],
        A_eq=budget,
        b_eq=[1.0],
        bounds=[(0.0, cap)] * n_assets + [(None, None)] + [(0.0, None)] * n_scenarios,
        method="highs",
        options={"time_limit": 1.0},
    )
    if not result.success:
        raise RuntimeError(f"CVaR optimizer failed: {result.message}")
    return result.x[:n_assets]


def fit_target(returns, config):
    # Basis-point scaling improves the conditioning of the linear program.
    scenarios = returns * 10_000
    n_assets = scenarios.shape[1]
    means = scenarios.mean(axis=0)
    equal = np.full(n_assets, 1 / n_assets)
    mean_floor = means @ equal
    cap = config["weight_cap"]
    cvar_weights = min_cvar_weights(scenarios, means, mean_floor, cap, config["cvar_tail_probability"])
    if config.get("tail_measure", "lambda") == "cvar":
        return cvar_weights

    knots = np.asarray(config["lambda_return_knots"]) * 10_000
    probabilities = config["lambda_probabilities"]
    receivers, donors = np.where(~np.eye(n_assets, dtype=bool))
    pair_moves = np.eye(n_assets)[receivers] - np.eye(n_assets)[donors]
    mean_changes = means[receivers] - means[donors]
    best_weights = equal
    best_score = -np.inf

    for initial in (equal, cvar_weights):
        weights = initial
        score = lambda_quantiles(scenarios @ weights[:, None], knots, probabilities)[0]
        for step in config["weight_steps"]:
            for _ in range(config["max_steps_per_scale"]):
                amounts = np.minimum(np.minimum(weights[donors], cap - weights[receivers]), step)
                lowers_mean = mean_changes < 0
                mean_room = max(0.0, means @ weights - mean_floor)
                amounts[lowers_mean] = np.minimum(amounts[lowers_mean], mean_room / -mean_changes[lowers_mean])
                allowed = amounts > 1e-10
                candidates = weights + amounts[allowed, None] * pair_moves[allowed]
                if not len(candidates):
                    break
                scores = lambda_quantiles(scenarios @ candidates.T, knots, probabilities)
                index = np.argmax(scores)
                if scores[index] <= score + 1e-9:
                    break
                weights, score = candidates[index], scores[index]
        if score > best_score:
            best_weights, best_score = weights, score

    if not np.isclose(best_weights.sum(), 1.0) or means @ best_weights < mean_floor - 1e-7:
        raise RuntimeError("Lambda-quantile target violates its budget or return constraint.")
    if np.min(best_weights) < 0 or np.max(best_weights) > cap + 1e-10:
        raise RuntimeError("Lambda-quantile target violates its weight bounds.")
    return best_weights


def monthly_targets(asset_returns, config):
    dates = asset_returns.index
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    start = dates.searchsorted(pd.Timestamp(config["start"]))
    lookback = config["lookback_sessions"]
    lag = config["lag_sessions"]
    targets = {}
    for first_session in first_sessions:
        fill = first_session + lag - 1
        if start <= fill < len(dates):
            signal = fill - lag
            window = asset_returns.iloc[max(0, signal + 1 - lookback) : signal + 1].to_numpy()
            if len(window) != lookback or not np.isfinite(window).all():
                raise ValueError(f"Insufficient trailing returns at {dates[signal]:%Y-%m-%d}.")
            targets[dates[fill]] = fit_target(window, config)
    return targets


def rebalance(positions_at_open, cash, target, cost, slip):
    value_at_open = positions_at_open.sum() + cash
    buy_fee = slip + cost * (1 + slip)
    sell_fee = slip + cost * (1 - slip)

    def fill_at(target_value):
        positions_after = target * target_value
        changes = positions_after - positions_at_open
        fees = buy_fee * np.maximum(changes, 0).sum() + sell_fee * np.maximum(-changes, 0).sum()
        cash_after = value_at_open - positions_after.sum() - fees
        return positions_after, changes, cash_after

    # Find the largest self-financing post-fee target using only opening prices.
    low, high = 0.0, value_at_open
    for _ in range(48):
        middle = (low + high) / 2
        if fill_at(middle)[2] >= 0:
            low = middle
        else:
            high = middle
    positions_after, changes, cash_after = fill_at(low)
    gross_turnover = np.abs(changes).sum() / value_at_open
    n_fills = np.count_nonzero(np.abs(changes) > value_at_open * 1e-10)
    return positions_after, cash_after, gross_turnover, n_fills


def simulate(opens, closes, distributions, targets, config):
    dates = closes.loc[config["start"] :].index
    previous_closes = closes.shift(1).loc[dates].to_numpy()
    open_prices = opens.loc[dates].to_numpy()
    close_prices = closes.loc[dates].to_numpy()
    cash_distributions = distributions.loc[dates].to_numpy()
    if not len(dates) or not np.isfinite(previous_closes).all():
        raise ValueError("Backtest requires a previous close for every simulation date.")

    cost = config["cost_bps"] / 10_000
    slip = config["slippage_bps"] / 10_000
    positions = np.zeros(closes.shape[1])
    cash = close_value = 1.0
    daily_results = []
    for index, date in enumerate(dates):
        previous_value = close_value
        prior_units = positions / previous_closes[index]
        positions_at_open = prior_units * open_prices[index]
        turnover, n_fills = 0.0, 0
        if date in targets:
            positions_at_open, cash, turnover, n_fills = rebalance(
                positions_at_open, cash, targets[date], cost, slip
            )
        if cash < 0:
            raise RuntimeError("Simulated cash became negative.")
        positions = (positions_at_open / open_prices[index]) * close_prices[index]
        cash += prior_units @ cash_distributions[index]
        close_value = positions.sum() + cash
        daily_results.append((close_value / previous_value - 1, turnover, n_fills))

    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "n_trades"])


def describe(daily, risk_free):
    returns = daily["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all():
        raise ValueError("A metric period requires at least two finite daily returns.")
    excess = returns - risk_free.loc[daily.index].to_numpy()
    cumulative = np.r_[1.0, np.cumprod(1 + returns)]
    drawdowns = cumulative / np.maximum.accumulate(cumulative) - 1
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(cumulative[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(drawdowns.min()),
        "total_return": float(cumulative[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def run_strategy(opens, closes, distributions, config):
    universe = config["universe"]
    asset_closes = closes.loc[:, universe]
    asset_distributions = distributions.loc[:, universe]
    returns = (asset_closes + asset_distributions) / asset_closes.shift(1) - 1
    targets = monthly_targets(returns, config)
    return simulate(opens.loc[:, universe], asset_closes, asset_distributions, targets, config)


def buy_and_hold(opens, closes, distributions, dates, config):
    ticker = config["benchmark"]
    first = dates[0]
    entry_fraction = 1 / ((1 + config["cost_bps"] / 10_000) * (1 + config["slippage_bps"] / 10_000))
    returns = ((closes[ticker] + distributions[ticker]) / closes[ticker].shift(1) - 1).loc[dates].copy()
    returns.loc[first] = entry_fraction * closes.at[first, ticker] / opens.at[first, ticker] - 1
    benchmark_daily = pd.DataFrame({"return": returns, "turnover": 0.0, "n_trades": 0})
    benchmark_daily.at[first, "turnover"] = entry_fraction
    benchmark_daily.at[first, "n_trades"] = 1
    return benchmark_daily


def validate_config(config, variants):
    universe = config["universe"]
    if len(set(universe)) != len(universe) or len(universe) < 2:
        raise ValueError("Use at least two distinct ETFs.")
    if not 1 / len(universe) <= config["weight_cap"] <= 1:
        raise ValueError("The weight cap must admit the equal-weight portfolio.")
    if type(config["lag_sessions"]) is not int or config["lag_sessions"] < 1:
        raise ValueError("The signal lag must be a positive number of sessions.")
    if not config["download_start"] < config["start"] < config["is_end"] < config["end"]:
        raise ValueError("Download, start, split and end dates must be in chronological order.")
    lower, upper = config["lambda_return_knots"]
    if not lower < upper or not 0 < config["cvar_tail_probability"] < 1:
        raise ValueError("Use ordered return knots and a CVaR tail probability between zero and one.")
    for spec in (config, *variants):
        low, high = spec["lambda_probabilities"]
        if not 1 / spec["lookback_sessions"] < low <= high < 1:
            raise ValueError("Lambda endpoints must fit the empirical sample size.")
        if not 0 <= spec["cost_bps"] < 10_000 or not 0 <= spec["slippage_bps"] < 10_000:
            raise ValueError("Costs and slippage must be nonnegative and less than 100% per side.")
        if spec.get("tail_measure", "lambda") not in ("lambda", "cvar"):
            raise ValueError("Unknown tail measure.")


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    variants = [{**config, **overrides} for overrides in config["robustness"]]
    validate_config(config, variants)
    benchmark_ticker = config["benchmark"]
    risk_free_ticker = config["risk_free_proxy"]
    tickers = list(dict.fromkeys([*config["universe"], benchmark_ticker, risk_free_ticker]))
    raw, fetched_at = fetch_data(tickers, config["download_start"], config["end"])
    opens, closes, distributions = prepare_prices(raw, tickers)
    risk_free = ((closes + distributions) / closes.shift(1) - 1)[risk_free_ticker]
    is_end = config["is_end"]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    print("ROBUSTNESS (IS only)")
    is_prices = (opens.loc[:is_end], closes.loc[:is_end], distributions.loc[:is_end])
    for spec in variants:
        variant_daily = run_strategy(*is_prices, spec)
        print(f"  {spec['label']}: {json.dumps(describe(variant_daily, risk_free), allow_nan=False)}")

    daily = run_strategy(opens, closes, distributions, config)
    benchmark_daily = buy_and_hold(opens, closes, distributions, daily.index, config)
    is_metrics = describe(daily.loc[:is_end], risk_free)
    oos_metrics = describe(daily.loc[daily.index > pd.Timestamp(is_end)], risk_free)
    if min(is_metrics["n_trades"], oos_metrics["n_trades"]) == 0:
        raise RuntimeError("The official run requires fills in both periods.")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": is_metrics,
        "oos": oos_metrics,
        "full": describe(daily, risk_free),
        "benchmark": describe(benchmark_daily, risk_free),
    }
    for period, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL"), ("benchmark", f"BENCHMARK ({benchmark_ticker})")):
        print(f"{label}: {json.dumps(results[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

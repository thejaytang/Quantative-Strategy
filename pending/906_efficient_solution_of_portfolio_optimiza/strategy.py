"""Rolling MAD frontier screening and sparse mean-variance allocation.

Paper (CC BY 4.0): Cassidy K. Buhler and Hande Y. Benson (2023),
Efficient Solution of Portfolio Optimization Problems via Dimension Reduction and Sparsification
https://arxiv.org/abs/2306.12639

Research references (methods only, independently implemented):
PODS (GPL-3.0): https://github.com/cassiebuhler/PODS
https://raw.githubusercontent.com/cassiebuhler/PODS/main/part2c_reducedLP.py
https://raw.githubusercontent.com/cassiebuhler/PODS/main/part2a_sparsifySigma.m
https://raw.githubusercontent.com/cassiebuhler/PODS/main/part3_portfolioPerformance.m
Hands-On Mathematical Optimization with Python, MAD notebook (MIT):
https://mobook.github.io/MO-book/notebooks/02/03-mad-portfolio-optimization.html
https://github.com/mobook/MO-book
PyPortfolioOpt (MIT): https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
LEAN rolling optimization example (Apache-2.0, read-only comparison):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py

Data source: Yahoo Finance public daily bars and actions via yfinance (Apache-2.0).
https://finance.yahoo.com/  https://github.com/ranaroussi/yfinance
"""

from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import linprog, minimize
from scipy.sparse import csr_matrix, eye, hstack, vstack


TRADING_DAYS = 252


# --- DATA FETCH (network) ---
def fetch_raw_data(symbols, start, end):
    """Return the unchanged yfinance table and its original retrieval time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbols = sorted(symbols)
    key = sha256("|".join([*symbols, start, end, "daily-raw-actions-v1"]).encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_{key}.csv"
    if not cache_file.exists():
        import yfinance as yf

        # Keep the anonymous session's auxiliary files local and temporary.
        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                symbols, start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, progress=False,
                threads=False, ignore_tz=True, timeout=10,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily data.")
        for field in ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits"):
            if field not in raw or not raw[field].reindex(columns=symbols).notna().any().all():
                raise RuntimeError(f"Yahoo Finance returned an incomplete {field} table.")

        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # The yfinance interface returns a table, so serialize it once without filtering it.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
            temp.write(f"# fetched_at={stamp}\n".encode("ascii"))
            temp.write(csv_bytes)
        Path(temp.name).replace(cache_file)

    with cache_file.open("rb") as stream:
        header = stream.readline().decode("ascii").strip()
        prefix = "# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing retrieval timestamp in {cache_file}.")
        stamp = header.removeprefix(prefix)
        datetime.fromisoformat(stamp)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return raw, stamp
# --- END DATA FETCH ---


def market_fields(raw, symbols, benchmark, start, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Yahoo Finance returned invalid daily dates.")
    raw = raw.sort_index().loc[start:end]
    dates = raw["Close"][benchmark].dropna().index
    if dates.empty or dates[0] - start > pd.Timedelta(days=7) or end - dates[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance data does not cover the requested interval.")

    opens = raw["Open"].loc[dates, symbols]
    closes = raw["Close"].loc[dates, symbols]
    dividends = raw["Dividends"].loc[dates, symbols]
    gains = raw["Capital Gains"].loc[dates, symbols]
    for label, frame in (("Open", opens), ("Close", closes)):
        values = frame.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError(f"Yahoo Finance {label} has missing or invalid session values.")
    for label, frame in (("Dividends", dividends), ("Capital Gains", gains)):
        values = frame.to_numpy()
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Yahoo Finance {label} has missing or invalid session values.")
    return opens, closes, dividends + gains


def mad_frontier_support(returns, return_weights):
    """Union of assets with positive weights at the sampled MAD frontier points."""
    days, assets = returns.shape
    daily_mean = returns.mean(axis=0)
    deviations = csr_matrix((returns - daily_mean) * 10_000)
    neg_identity = -eye(days, format="csr")
    inequalities = vstack((
        hstack((deviations, neg_identity)),
        hstack((-deviations, neg_identity)),
    ), format="csr")
    budget = np.r_[np.ones(assets), np.zeros(days)][None, :]
    support = np.zeros(assets, dtype=bool)
    support[np.argmax(daily_mean)] = True  # Maximum-return endpoint.
    for multiplier in return_weights:
        objective = np.r_[-multiplier * daily_mean * 10_000, np.full(days, 1 / days)]
        point = linprog(
            objective, A_ub=inequalities, b_ub=np.zeros(2 * days),
            A_eq=budget, b_eq=[1.0], bounds=(0, None), method="highs",
            options={"time_limit": 1.0},
        )
        if not point.success:
            raise RuntimeError(f"MAD frontier solve failed: {point.message}")
        support |= point.x[:assets] > 1e-8
    return support


def sparse_covariance(covariance, threshold):
    """Keep a principal block for assets with strong links, and isolate the others."""
    scale = np.sqrt(np.diag(covariance))
    with np.errstate(divide="ignore", invalid="ignore"):
        correlated = np.abs(covariance / np.outer(scale, scale)) > threshold
    np.fill_diagonal(correlated, False)
    linked = np.flatnonzero(correlated.any(axis=1))
    sparse_cov = np.diag(np.diag(covariance))
    sparse_cov[np.ix_(linked, linked)] = covariance[np.ix_(linked, linked)]
    return sparse_cov


def allocation(returns, settings, dense=False):
    support = (
        np.ones(returns.shape[1], dtype=bool) if dense
        else mad_frontier_support(returns, settings["mad_return_weights"])
    )
    sample = returns[:, support]
    mean = sample.mean(axis=0) * TRADING_DAYS
    covariance = np.atleast_2d(np.cov(sample, rowvar=False)) * TRADING_DAYS
    if not dense:
        covariance = sparse_covariance(covariance, settings["correlation_threshold"])
    weights = np.zeros(returns.shape[1])
    if len(mean) == 1:
        weights[support] = 1.0
        return weights, 1, 0.0

    penalty = settings["risk_aversion"] * covariance
    point = minimize(
        lambda w: w @ penalty @ w - mean @ w,
        x0=np.full(len(mean), 1 / len(mean)),
        jac=lambda w: 2 * (penalty @ w) - mean,
        bounds=[(0.0, 1.0)] * len(mean),
        constraints=[{
            "type": "eq", "fun": lambda w: w.sum() - 1,
            "jac": lambda w: np.ones_like(w),
        }],
        method="SLSQP", options={"ftol": 1e-11, "maxiter": 100},
    )
    if not point.success:
        raise RuntimeError(f"Mean-variance solve failed: {point.message}")
    selected_weights = np.where(point.x > 1e-9, point.x, 0.0)
    weights[support] = selected_weights / selected_weights.sum()
    off_diagonal = ~np.eye(len(mean), dtype=bool)
    zero_fraction = float(np.mean(covariance[off_diagonal] == 0.0))
    return weights, len(mean), zero_fraction


def rebalance_dates(dates):
    months = dates.to_period("M")
    return dates[~months.duplicated()]


def target_weights(trailing_returns, fill_dates, settings, dense=False):
    targets = {}
    diagnostics = []
    lag = settings["lag_trading_days"]
    lookback = settings["lookback_days"]
    for fill_date in fill_dates:
        last = trailing_returns.index.get_loc(fill_date) - lag
        first = last - lookback + 1
        if first < 1:
            raise ValueError(f"Insufficient warm-up before {fill_date.date()}.")
        window = trailing_returns.iloc[first:last + 1].to_numpy()
        weights, assets, zero_fraction = allocation(window, settings, dense)
        targets[fill_date] = weights
        diagnostics.append((assets, zero_fraction))
    return targets, np.median(diagnostics, axis=0)


def fill_at_open(positions, cash, opening_prices, weights, friction):
    opening_value = float(positions @ opening_prices + cash)
    desired = weights * opening_value / opening_prices
    sell_units = np.maximum(positions - desired, 0.0)
    buy_units = np.maximum(desired - positions, 0.0)
    minimum_ticket = opening_value * 1e-10
    sell_units[sell_units * opening_prices < minimum_ticket] = 0.0
    buy_units[buy_units * opening_prices < minimum_ticket] = 0.0
    sold = float(sell_units @ opening_prices)
    cash += sold * (1 - friction)
    buy_budget = float(buy_units @ opening_prices) * (1 + friction)
    if buy_budget > cash:
        buy_units *= cash / buy_budget
    bought = float(buy_units @ opening_prices)
    cash -= bought * (1 + friction)
    if cash < -minimum_ticket:
        raise RuntimeError("Opening fills exceeded available cash.")
    trades = int(np.count_nonzero(sell_units) + np.count_nonzero(buy_units))
    return positions + (buy_units - sell_units), max(cash, 0.0), (sold + bought) / opening_value, trades


def simulate(opens, closes, distributions, targets, settings):
    friction = (settings["cost_bps"] + settings["slippage_bps"]) / 10_000
    delay = pd.Timedelta(days=settings["distribution_cash_delay_days"])
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    pending = deque()
    daily_results = []
    for day, opening, closing, distribution in zip(
        opens.index, opens.to_numpy(), closes.to_numpy(), distributions.to_numpy(), strict=True,
    ):
        while pending and day >= pending[0][0]:
            cash += pending.popleft()[1]
        # Ex-date entitlements belong to positions carried into the session.
        receivable = float(positions @ distribution)
        turnover = 0.0
        trades = 0
        if day in targets:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, opening, targets[day], friction,
            )
        if receivable:
            pending.append((day + delay, receivable))
        value = float(positions @ closing + cash + sum(amount for _, amount in pending))
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    excess = returns - risk_free_returns.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    stdev = float(returns.std(ddof=1))
    excess_stdev = float(excess.std(ddof=1))
    annualizer = np.sqrt(TRADING_DAYS)
    return {
        "cagr": float(growth[-1] ** (TRADING_DAYS / len(returns)) - 1),
        "ann_vol": float(stdev * annualizer),
        "sharpe": float(returns.mean() * annualizer / stdev) if stdev > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_stdev) if excess_stdev > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], risk_free_returns),
        "oos": metrics(daily_results.loc[daily_results.index >= split], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = settings["universe"]
    benchmark = settings["benchmark"]
    risk_free = settings["risk_free"]
    symbols = [*universe, benchmark, risk_free]
    start, first, split, end = map(
        pd.Timestamp, (settings[k] for k in ("data_start", "backtest_start", "oos_start", "backtest_end")),
    )
    if len(set(symbols)) != len(symbols) or len(universe) < 2:
        raise ValueError("Use distinct symbols for the universe, benchmark, and risk-free proxy.")
    if not (
        start < first < split <= end
        and settings["lag_trading_days"] >= 1
        and settings["lookback_days"] >= 2
        and settings["distribution_cash_delay_days"] >= 1
        and settings["cost_bps"] >= 0
        and settings["slippage_bps"] >= 0
        and settings["cost_bps"] + settings["slippage_bps"] < 10_000
    ):
        raise ValueError("Invalid dates, window, lag, or costs.")

    raw, stamp = fetch_raw_data(symbols, str(start.date()), str((end + pd.Timedelta(days=1)).date()))
    opens, closes, distributions = market_fields(raw, symbols, benchmark, start, end)
    daily_total_returns = (closes + distributions) / closes.shift() - 1
    research_dates = closes.loc[first:].index
    in_sample = research_dates < split
    if int(in_sample.sum()) < 2 or int((~in_sample).sum()) < 2:
        raise ValueError("Both sample periods must contain at least two sessions.")
    first_session = research_dates[0]
    risk_free_returns = daily_total_returns.loc[research_dates, risk_free].copy()
    risk_free_returns.loc[first_session] = (
        closes.at[first_session, risk_free] / opens.at[first_session, risk_free] - 1
    )
    fill_dates = rebalance_dates(closes.index)
    fill_dates = fill_dates[fill_dates >= first_session]
    trailing_returns = daily_total_returns[universe]

    print(f"DATA_FETCHED_AT: {stamp}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date cash distributions")
    print("ROBUSTNESS (IS only):")
    trials = 0
    robust = settings["robustness"]
    cases = [
        (f"{parameter}={value}", {**settings, parameter: value}, False)
        for parameter in ("risk_aversion", "correlation_threshold")
        for value in robust[parameter]
    ]
    if robust["dense_full_universe"]:
        cases.append(("dense_full_universe", settings, True))
    is_dates = research_dates[in_sample]
    for label, variant, dense in cases:
        targets, _ = target_weights(
            trailing_returns.loc[:is_dates[-1]], fill_dates[fill_dates < split], variant, dense,
        )
        daily = simulate(
            opens.loc[is_dates, universe], closes.loc[is_dates, universe],
            distributions.loc[is_dates, universe], targets, variant,
        )
        trials += 1
        print(label, json.dumps(metrics(daily, risk_free_returns.loc[is_dates]), allow_nan=False))

    targets, diagnostic = target_weights(trailing_returns, fill_dates, settings)
    official = simulate(
        opens.loc[research_dates, universe], closes.loc[research_dates, universe],
        distributions.loc[research_dates, universe], targets, settings,
    )
    trials += 1
    benchmark_dates = fill_dates.union(pd.DatetimeIndex([first_session]))
    reference = simulate(
        opens.loc[research_dates, [benchmark]], closes.loc[research_dates, [benchmark]],
        distributions.loc[research_dates, [benchmark]],
        dict.fromkeys(benchmark_dates, np.ones(1)), settings,
    )
    performance = period_metrics(official, risk_free_returns, split)
    benchmark_performance = period_metrics(reference, risk_free_returns, split)
    if performance["is"]["n_trades"] == 0 or performance["oos"]["n_trades"] == 0:
        raise RuntimeError("The official strategy recorded no fills in at least one period.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"MODEL: median selected assets={diagnostic[0]:g}, median off-diagonal zero fraction={diagnostic[1]:.3f}")
    for label, result in performance.items():
        print(label.upper(), json.dumps(result, allow_nan=False))
    print(f"BENCHMARK {benchmark}", json.dumps(benchmark_performance, allow_nan=False))
    result = {
        "strategy": settings["strategy"],
        "data_range": {"start": str(first_session.date()), "end": str(research_dates[-1].date())},
        **performance,
        "benchmark": {"name": benchmark, **benchmark_performance["full"], **benchmark_performance},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

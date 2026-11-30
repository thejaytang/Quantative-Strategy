"""Empirical ES diversification quotient, monthly long-only ETF allocation.

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
Han, Xia, Liyuan Lin, and Ruodu Wang (2023), Diversification quotients based on
VaR and ES, https://arxiv.org/abs/2301.03517 (arXiv non-exclusive distribution).
Companion study: https://arxiv.org/abs/2206.13679 (same arXiv license), §§6–7.
Reference implementations, read for comparison; independently implemented here:
- https://github.com/Liyuan-Lin/DQ (no public license found).
- https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
  and https://pypi.org/project/pyportfolioopt/ (MIT, Robert Andrew Martin).
"""

from datetime import datetime, timezone
from pathlib import Path
import json
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack
import yaml


# --- DATA FETCH (network) ---
def fetch_raw(tickers, start, end):
    """Return unmodified yfinance daily tables and the newest snapshot timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    paths = {
        ticker: cache_dir / f"yahoo_{ticker}_{start_text}_{end_exclusive}.csv"
        for ticker in tickers
    }
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as library_cache:
            yf.set_tz_cache_location(library_cache)
            for ticker in missing:
                table = yf.Ticker(ticker).history(
                    start=start_text, end=end_exclusive, interval="1d",
                    auto_adjust=False, repair=False, keepna=True, actions=True,
                    timeout=10,
                )
                if table.empty or not {"Open", "Close", "Dividends"}.issubset(table):
                    raise RuntimeError(f"Yahoo returned incomplete history for {ticker}.")
                timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # yfinance returns a table. Keep its full, untransformed CSV serialization.
                payload = table.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
                    temp.write(f"# fetched_at={timestamp}\n".encode("utf-8"))
                    temp.write(payload)
                Path(temp.name).replace(paths[ticker])

    tables, timestamps = {}, []
    for ticker, path in paths.items():
        with path.open("rb") as cached:
            prefix = b"# fetched_at="
            header = cached.readline()
            if not header.startswith(prefix):
                raise RuntimeError(f"Missing fetch timestamp in {path}.")
            timestamps.append(datetime.fromisoformat(header[len(prefix):].decode().strip()))
            tables[ticker] = pd.read_csv(cached, index_col=0)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def prepare_prices(raw_tables):
    opens, closes, distributions = {}, {}, {}
    for ticker, table in raw_tables.items():
        # The timestamp is already in exchange local time. Keep its calendar date.
        dates = pd.DatetimeIndex(pd.to_datetime(table.index.str[:10], format="%Y-%m-%d"))
        if dates.has_duplicates or not dates.is_monotonic_increasing:
            raise ValueError(f"Unsorted or duplicate Yahoo session dates for {ticker}.")
        if opens and not dates.equals(next(iter(opens.values())).index):
            raise ValueError(f"Yahoo session dates for {ticker} differ from the universe calendar.")

        prices = table[["Open", "Close"]].to_numpy(dtype=float)
        cash_distributions = table["Dividends"].to_numpy(dtype=float)
        if "Capital Gains" in table:
            cash_distributions = cash_distributions + table["Capital Gains"].to_numpy(dtype=float)
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError(f"Missing or nonpositive Yahoo prices for {ticker}.")
        if not np.isfinite(cash_distributions).all() or (cash_distributions < 0).any():
            raise ValueError(f"Missing or invalid cash distributions for {ticker}.")

        opens[ticker] = pd.Series(prices[:, 0], index=dates)
        closes[ticker] = pd.Series(prices[:, 1], index=dates)
        distributions[ticker] = pd.Series(cash_distributions, index=dates)
    return pd.DataFrame(opens), pd.DataFrame(closes), pd.DataFrame(distributions)


def expected_shortfall(losses, probability):
    """Integrate the empirical upper quantile, with fractional boundary mass."""
    tail_mass = len(losses) * probability
    sorted_losses = np.sort(losses, axis=0)[::-1]
    weights = np.clip(tail_mass - np.arange(len(losses)), 0, 1)
    return weights @ sorted_losses / tail_mass


def minimize_es_quotient(losses, probability):
    """Solve min mean(max(1 + (loss - marginal_ES) @ v, 0)), then normalize v."""
    scenarios, assets = losses.shape
    # Work in percentage points for the solver. Scaling losses changes v's scale only.
    excess_losses = 100 * (losses - expected_shortfall(losses, probability))
    constraints = hstack((csr_matrix(excess_losses), -eye(scenarios)), format="csc")
    solution = linprog(
        np.r_[np.zeros(assets), np.ones(scenarios)],
        A_ub=constraints, b_ub=-np.ones(scenarios), bounds=(0, None),
        method="highs", options={"time_limit": 0.75},
    )
    if not solution.success:
        raise RuntimeError(f"ES-DQ optimization failed: {solution.message}")
    scaled_weights = np.maximum(solution.x[:assets], 0.0)
    if scaled_weights.sum() == 0:
        # v=0 can be optimal only when every empirical marginal tail is constant.
        return np.full(assets, 1 / assets)
    return scaled_weights / scaled_weights.sum()


def monthly_signal_indices(dates, first_day, lag):
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    return {
        first_open + lag - 1: first_open - 1
        for first_open in month_starts
        if dates[first_open] >= first_day and first_open + lag - 1 < len(dates)
    }


def allocation_schedule(asset_losses, signal_indices, lookback, probability):
    schedule = {}
    for fill, signal in signal_indices.items():
        window = asset_losses.iloc[signal - lookback + 1:signal + 1].to_numpy()
        if len(window) != lookback or not np.isfinite(window).all():
            date = asset_losses.index[signal].date()
            raise ValueError(f"Insufficient data for the {date} signal ({lookback} sessions).")
        schedule[fill] = minimize_es_quotient(window, probability)
    return schedule


def rebalance(open_positions, cash, target, friction):
    """Size in opening dollars and reserve costs on both sales and purchases."""
    before = open_positions.sum() + cash
    low, high = 0.0, before
    for _ in range(48):
        midpoint = (low + high) / 2
        target_dollars = midpoint * target
        amount = np.abs(target_dollars - open_positions).sum()
        if target_dollars.sum() + friction * amount <= before:
            low = midpoint
        else:
            high = midpoint

    positions = low * target
    tickets = np.abs(positions - open_positions)
    fee = friction * tickets.sum()
    cash = before - (positions.sum() + fee)
    if cash < 0:
        raise RuntimeError("Opening rebalance exceeded available cash.")
    return positions, cash, tickets.sum() / before, int((tickets > before * 1e-10).sum())


def backtest(opens, closes, distributions, start, schedule, friction):
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    cash_payments = distributions.to_numpy()
    first = opens.index.searchsorted(start)
    if first == 0 or first == len(opens):
        raise ValueError("Backtest requires both warm-up and evaluation sessions.")

    positions = np.zeros(opens.shape[1])
    cash, prior_value = 1.0, 1.0
    rows = []
    for day in range(first, len(opens)):
        previous_price = close_prices[day - 1]
        opening_price = open_prices[day]
        prior_units = positions / previous_price
        cash += prior_units @ cash_payments[day]
        positions = prior_units * opening_price
        turnover, fills = 0.0, 0
        if day in schedule:
            positions, cash, turnover, fills = rebalance(positions, cash, schedule[day], friction)
        positions *= close_prices[day] / opening_price
        value = positions.sum() + cash
        rows.append((value / prior_value - 1, turnover, fills, cash))
        prior_value = value
    return pd.DataFrame(
        rows, index=opens.index[first:], columns=["return", "turnover", "fills", "cash"],
    )


def metrics(daily_results, cash_proxy):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A results period needs at least two sessions.")
    excess = returns - cash_proxy.loc[returns.index]
    cumulative_value = (1 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, cumulative_value])[1:]
    growth = cumulative_value[-1]
    volatility, excess_volatility = returns.std(), excess.std()
    return {
        "cagr": float(growth ** (252 / len(returns)) - 1),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(252)) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(252))
        if excess_volatility > 0 else None,
        "max_drawdown": float((cumulative_value / peaks - 1).min()),
        "total_return": float(growth - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["fills"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free = config["risk_free_ticker"]
    tickers = [*universe, risk_free]
    if len(universe) < 2 or len(set(tickers)) != len(tickers) or any(
        not re.fullmatch(r"[A-Z][A-Z0-9.\-]*", ticker) for ticker in tickers
    ):
        raise ValueError("Use distinct daily ETF tickers for the universe and cash proxy.")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Expected data_start < backtest_start < is_end < backtest_end.")
    lag = config["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Signal lag must be at least one session.")
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    if not (np.isfinite(cost_bps) and cost_bps >= 0 and np.isfinite(slippage_bps) and slippage_bps >= 0):
        raise ValueError("Cost and slippage must be finite nonnegative bps.")
    friction = (cost_bps + slippage_bps) / 10_000
    lookback, probability = config["lookback_sessions"], config["tail_probability"]
    sensitivity = config["robustness"]
    cases = [(lookback, probability, friction)]
    cases.extend((days, probability, friction) for days in sensitivity["lookback_sessions"])
    cases.extend((lookback, tail, friction) for tail in sensitivity["tail_probability"])
    cases.append((lookback, probability, friction * sensitivity["friction_multiplier"]))
    if len(set(cases)) != len(cases):
        raise ValueError("Robustness settings must specify distinct parameter combinations.")
    for days, tail, case_friction in cases:
        if not (isinstance(days, int) and days > 1 and 0 < tail < 1 and 0 <= case_friction < 1):
            raise ValueError("Invalid lookback, tail probability, or combined friction.")

    raw, fetched_at = fetch_raw(tickers, data_start, end)
    opens, closes, distributions = prepare_prices(raw)
    returns = (closes + distributions) / closes.shift(1) - 1
    losses = -returns[universe]
    cash_proxy = returns[risk_free]
    asset_prices = (opens[universe], closes[universe], distributions[universe])

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted Open/Close; separate ex-date distributions")
    print("ROBUSTNESS (IS only)")
    is_prices = tuple(prices.loc[:is_end] for prices in asset_prices)
    is_losses = losses.loc[:is_end]
    is_cash_proxy = cash_proxy.loc[:is_end]
    is_fills = monthly_signal_indices(is_losses.index, start, lag)
    schedules = {}
    for days, tail, case_friction in cases:
        model = (days, tail)
        if model not in schedules:
            schedules[model] = allocation_schedule(is_losses, is_fills, days, tail)
        daily = backtest(*is_prices, start, schedules[model], case_friction)
        case_metrics = metrics(daily, is_cash_proxy)
        print(f"  lookback={days} alpha={tail:g} friction_bps={case_friction * 10_000:g} "
              f"{json.dumps(case_metrics, allow_nan=False)}")

    fills = monthly_signal_indices(losses.index, start, lag)
    oos_fills = {fill: signal for fill, signal in fills.items() if fill not in is_fills}
    targets = schedules[(lookback, probability)] | allocation_schedule(losses, oos_fills, lookback, probability)
    equal = np.full(len(universe), 1 / len(universe))
    strategy = backtest(*asset_prices, start, targets, friction)
    benchmark = backtest(*asset_prices, start, dict.fromkeys(fills, equal), friction)
    periods = {"is": slice(None, is_end), "oos": slice(is_end + pd.Timedelta(days=1), None),
               "full": slice(None)}
    results = {
        "strategy": config["strategy"],
        "data_range": [strategy.index[0].date().isoformat(), strategy.index[-1].date().isoformat()],
    }
    results["benchmark"] = metrics(benchmark, cash_proxy)
    for name, dates in periods.items():
        results[name] = metrics(strategy.loc[dates], cash_proxy)
        benchmark_metrics = metrics(benchmark.loc[dates], cash_proxy)
        print(f"{name.upper()}: {json.dumps(results[name], allow_nan=False)}")
        print(f"BENCHMARK (monthly equal weight) {name.upper()}: {json.dumps(benchmark_metrics, allow_nan=False)}")
    if not (results["is"]["n_trades"] > 0 and results["oos"]["n_trades"] > 0):
        raise RuntimeError("Expected simulated fills in both evaluation periods.")
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")
    print("已回测（待审查）")
    print(f"RESULTS_JSON: {json.dumps(results, ensure_ascii=False, allow_nan=False)}")


if __name__ == "__main__":
    main()

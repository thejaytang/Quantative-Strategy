"""Monthly core-periphery selection across U.S. sector ETFs.

Data source: Yahoo Finance public daily ETF bars and actions, via yfinance.
C424: Ansari, Sharma, Agrawal and Sahni (2024), arXiv non-exclusive distribution license,
https://arxiv.org/abs/2405.12993
Journal version (2025), CC BY-NC-ND 4.0,
https://www.nature.com/articles/s41598-025-20777-1
TMFG: Massara, Di Matteo and Aste, arXiv non-exclusive distribution license,
https://arxiv.org/abs/1505.02445

Implementation references (research only, independent code):
- https://github.com/Imran10896/Portfolio_optimization (no license found)
- https://github.com/bball2591/graph_portfolio_optimizer (no license found)
- https://pypi.org/project/cpnet/ (MIT per package metadata)
- https://github.com/skojaku/core-periphery-detection (Apache-2.0 on GitHub)
- https://pypi.org/project/fast-tmfg/ (MIT)
- https://github.com/FinancialComputingUCL/Triangulated_Maximally_Filtered_Graph (MIT)
- https://ramtin-asadi.github.io/Quantitative-Finance-Lab/notebooks/17_network_portfolio.html (MIT)
- https://github.com/ramtin-asadi/Quantitative-Finance-Lab (MIT)
"""

import json
import re
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml


PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open and Close (yfinance auto_adjust=False), "
    "with ex-date distributions recognized separately"
)
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def load_raw_data(symbols, first_date, last_date):
    """Return each original yfinance table and the latest snapshot time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = first_date.date().isoformat()
    end = (last_date + pd.Timedelta(days=1)).date().isoformat()
    paths = {symbol: cache_dir / f"{symbol}_{start}_{end}_daily.csv" for symbol in symbols}
    missing = [symbol for symbol, path in paths.items() if not path.exists()]
    if missing:
        import yfinance as yf

        # Keep the library's transient session files alongside the raw snapshots.
        with TemporaryDirectory(dir=cache_dir) as staging:
            yf.set_tz_cache_location(staging)
            yf.config.debug.hide_exceptions = False
            deadline = monotonic() + 300
            for symbol in missing:
                for attempt in range(2):
                    if monotonic() >= deadline:
                        raise TimeoutError(f"Yahoo download budget expired before {symbol}")
                    try:
                        frame = yf.Ticker(symbol).history(
                            start=start, end=end, interval="1d", auto_adjust=False,
                            actions=True, keepna=True, repair=False, timeout=12,
                        )
                        if frame.empty:
                            raise ValueError("Yahoo returned an empty table")
                        break
                    except Exception as error:
                        if attempt == 1:
                            raise RuntimeError(f"Yahoo download failed for {symbol}") from error
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                raw_csv = frame.to_csv().encode("utf-8")
                staged_file = Path(staging) / paths[symbol].name
                staged_file.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + raw_csv)
                staged_file.replace(paths[symbol])

    tables = {}
    timestamps = []
    for symbol, path in paths.items():
        with path.open("rb") as source:
            header = source.readline().decode("utf-8").rstrip("\n")
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing snapshot time in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[symbol] = pd.read_csv(source, index_col=0)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    total_returns: pd.DataFrame
    risk_free: pd.Series


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    date_keys = ("data_start", "backtest_start", "is_end", "backtest_end")
    for key in date_keys:
        config[key] = pd.Timestamp(config[key])
    first, start, cutoff, last = (config[key] for key in date_keys)
    if not first < start <= cutoff < last:
        raise ValueError("Expected warm-up, backtest start, IS end and backtest end in order")

    config["universe"] = sorted(config["universe"])
    symbols = [*config["universe"], config["risk_free_ticker"]]
    if (len(set(symbols)) != len(symbols)
            or any(not re.fullmatch(r"[A-Z]{1,8}", symbol) for symbol in symbols)):
        raise ValueError("Expected distinct plain-letter Yahoo tickers")
    if config["risk_free_ticker"] != "BIL" or config["rebalance"] != "monthly":
        raise ValueError("This implementation uses BIL and monthly rebalancing")

    robust = config["robustness"]
    for key, lower, upper in (
        ("lookback_sessions", 2, None),
        ("selected_assets", 1, len(config["universe"]) - 1),
    ):
        values = [config[key], *robust[key]]
        if (len(robust[key]) < 2 or len(set(values)) != len(values)
                or any(type(value) is not int or value < lower
                       or (upper is not None and value > upper) for value in values)):
            raise ValueError(f"Invalid or repeated {key} values")
    if len(config["universe"]) < 4 or robust["alternative"] != "mean_absolute_correlation":
        raise ValueError("TMFG needs four or more assets and the documented alternative")
    for key in ("signal_lag_sessions", "dividend_cash_lag_days"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    if (not config["cost_bps"] > 0 or not config["slippage_bps"] > 0
            or not config["cost_bps"] + config["slippage_bps"] < 10_000):
        raise ValueError("Costs and slippage must be positive and total less than 100%")
    return config


def prepare_data(raw_tables, universe, risk_free_ticker, first_date, last_date):
    opens, closes, distributions = {}, {}, {}
    for symbol in (*universe, risk_free_ticker):
        table = raw_tables[symbol]
        dates = pd.to_datetime(table.index, utc=True).tz_convert("America/New_York")
        dates = dates.tz_localize(None).normalize()
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Duplicate or unordered Yahoo dates for {symbol}")
        opens[symbol] = pd.Series(table["Open"].to_numpy(), index=dates)
        closes[symbol] = pd.Series(table["Close"].to_numpy(), index=dates)
        payouts = table["Dividends"] + table.get("Capital Gains", 0.0)
        distributions[symbol] = pd.Series(payouts.to_numpy(), index=dates)

    opens = pd.DataFrame(opens).loc[first_date:last_date]
    closes = pd.DataFrame(closes).loc[first_date:last_date]
    distributions = pd.DataFrame(distributions).loc[first_date:last_date]
    if opens.empty or (last_date - opens.index[-1]).days > 7:
        raise ValueError("Yahoo snapshot does not cover the requested end date")
    for field, panel, lower in (
        ("Open", opens, np.nextafter(0.0, 1.0)),
        ("Close", closes, np.nextafter(0.0, 1.0)),
        ("distributions", distributions, 0.0),
    ):
        bad = ~np.isfinite(panel.to_numpy()) | (panel.to_numpy() < lower)
        if bad.any():
            row, col = np.argwhere(bad)[0]
            raise ValueError(f"Invalid {field} for {panel.columns[col]} on {panel.index[row].date()}")

    total_returns = (closes + distributions) / closes.shift(1) - 1.0
    return MarketData(
        opens[universe], closes[universe], distributions[universe],
        total_returns[universe], total_returns[risk_free_ticker],
    )


def triangulated_graph(affinity):
    """Build a planar graph by inserting vertices into open triangular faces."""
    def clique_weight(nodes):
        return sum(affinity[a, b] for a, b in combinations(nodes, 2))

    n = len(affinity)
    seed = max(combinations(range(n), 4), key=clique_weight)
    graph = np.zeros_like(affinity)
    graph[np.ix_(seed, seed)] = affinity[np.ix_(seed, seed)]
    faces = list(combinations(seed, 3))
    remaining = [node for node in range(n) if node not in seed]
    while remaining:
        faces.sort()
        face_matrix = np.asarray(faces)
        gains = affinity[np.asarray(remaining)[:, None, None], face_matrix].sum(axis=2)
        row, col = np.unravel_index(np.argmax(gains), gains.shape)
        node = remaining.pop(row)
        face = faces.pop(col)
        graph[node, list(face)] = affinity[node, list(face)]
        graph[list(face), node] = affinity[list(face), node]
        faces.extend(tuple(sorted((*edge, node))) for edge in combinations(face, 2))
    return graph


def rossa_order(graph, log_returns):
    """Rank from the network's periphery by minimizing subset persistence."""
    strength = graph.sum(axis=1)
    if np.any(strength <= 0):
        raise ValueError("De Rossa persistence requires positive node strengths")
    first = int(np.argmin(strength))
    chosen = [first]
    pure_periphery = [first]
    remaining = [node for node in range(len(graph)) if node != first]
    while remaining:
        internal_weight = graph[np.ix_(chosen, chosen)].sum()
        links_to_subset = graph[np.ix_(remaining, chosen)].sum(axis=1)
        subset_strength = strength[chosen].sum() + strength[remaining]
        persistence = (internal_weight + 2.0 * links_to_subset) / subset_strength
        lowest = int(np.argmin(persistence))
        node = remaining.pop(lowest)
        if persistence[lowest] == 0.0:
            pure_periphery.append(node)
        chosen.append(node)
    trailing_sharpe = log_returns.mean(axis=0) / log_returns.std(axis=0, ddof=1)
    pure_periphery.sort(key=lambda node: (-trailing_sharpe[node], node))
    return pure_periphery + chosen[len(pure_periphery):]


def target_weights(window, size, rule):
    if not np.isfinite(window).all() or np.any(window.std(axis=0, ddof=1) <= 0):
        raise ValueError("Signal needs complete, nonconstant trailing returns for all assets")
    corr = np.clip(np.corrcoef(window, rowvar=False), -1.0, 1.0)
    np.fill_diagonal(corr, 0.0)
    if rule == "mean_absolute_correlation":
        order = np.argsort(np.abs(corr).mean(axis=1), kind="stable")
    else:
        affinity = (1.0 + corr) / 2.0
        np.fill_diagonal(affinity, 0.0)
        order = rossa_order(triangulated_graph(affinity), window)
    weights = np.zeros(window.shape[1])
    weights[order[:size]] = 1.0 / size
    return weights


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    return [(signal, dates[signal + lag]) for signal in month_ends
            if signal + lag < len(dates) and dates[signal + lag] >= start]


def make_targets(data, start, end, lag, lookback, size, rule):
    trailing = np.log1p(data.total_returns.loc[:end])
    targets = {}
    for signal, fill_date in monthly_schedule(trailing.index, start, lag):
        window_start = signal + 1 - lookback
        if window_start <= 0:  # The first downloaded close has no preceding return.
            raise ValueError(f"Insufficient lookback for signal on {trailing.index[signal].date()}")
        window = trailing.iloc[window_start:signal + 1].to_numpy()
        targets[fill_date] = target_weights(window, size, rule)
    return targets


def fill_at_open(positions, cash, weights, prices, friction):
    current_values = positions * prices
    target_values = weights * (current_values.sum() + cash)
    sells = np.maximum(current_values - target_values, 0.0)
    buys = np.maximum(target_values - current_values, 0.0)
    cash += sells.sum() * (1.0 - friction)
    buy_cost = buys.sum() * (1.0 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash -= buys.sum() * (1.0 + friction)
    if cash < -1e-12:
        raise ArithmeticError("Opening fills exceeded available cash")
    cash = max(0.0, cash)
    trades = buys + sells
    positions = (current_values - sells + buys) / prices
    return positions, cash, float(trades.sum()), int(np.count_nonzero(trades > 1e-12))


def run_backtest(data, targets, start, end, friction, dividend_lag):
    dates = data.closes.loc[start:end].index
    opens = data.opens.loc[dates].to_numpy()
    closes = data.closes.loc[dates].to_numpy()
    distributions = data.distributions.loc[dates].to_numpy()
    positions = np.zeros(opens.shape[1])
    cash, unpaid, previous_value = 1.0, 0.0, 1.0
    receivables = deque()
    lag = pd.Timedelta(days=dividend_lag)
    rows = []
    for day, opening, closing, distribution in zip(dates, opens, closes, distributions):
        while receivables and receivables[0][0] <= day:
            _, payment = receivables.popleft()
            cash += payment
            unpaid -= payment
        prior_positions = positions
        turnover, count = 0.0, 0
        if day in targets:
            opening_value = positions @ opening + cash + unpaid
            positions, cash, notional, count = fill_at_open(
                positions, cash, targets[day], opening, friction,
            )
            turnover = notional / opening_value
        entitlement = float(prior_positions @ distribution)
        if entitlement:
            receivables.append((day + lag, entitlement))
            unpaid += entitlement
        value = float(positions @ closing + cash + unpaid)
        rows.append((value / previous_value - 1.0, turnover, count))
        previous_value = value
    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two complete sessions")

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility) if volatility else 0.0

    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = read_config()
    universe = config["universe"]
    rf = config["risk_free_ticker"]
    first, start, cutoff, end = (
        config[key] for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    raw_tables, fetched_at = load_raw_data([*universe, rf], first, end)
    data = prepare_data(raw_tables, universe, rf, first, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    lag = config["signal_lag_sessions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    dividend_lag = config["dividend_cash_lag_days"]
    lookback, size = config["lookback_sessions"], config["selected_assets"]
    official_rule = "tmfg_rossa"
    official_targets = make_targets(data, start, end, lag, lookback, size, official_rule)
    official = run_backtest(data, official_targets, start, end, friction, dividend_lag)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = {date: equal_weights for date in official_targets}
    benchmark = run_backtest(data, benchmark_targets, start, end, friction, dividend_lag)

    robust = config["robustness"]
    variants = [
        *((window, size, official_rule) for window in robust["lookback_sessions"]),
        *((lookback, count, official_rule) for count in robust["selected_assets"]),
        (lookback, size, robust["alternative"]),
    ]
    trials = 1
    print("ROBUSTNESS (IS only)")
    for window, count, rule in variants:
        targets = make_targets(data, start, cutoff, lag, window, count, rule)
        daily_results = run_backtest(data, targets, start, cutoff, friction, dividend_lag)
        trials += 1
        result = metrics(daily_results, data.risk_free)
        print(f"  {rule}, lookback={window}, assets={count}: {json.dumps(result, allow_nan=False)}")

    periods = {
        "is": official.index[official.index <= cutoff],
        "oos": official.index[official.index > cutoff],
        "full": official.index,
    }
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
    }
    benchmark_results = {}
    for name, dates in periods.items():
        results[name] = metrics(official.loc[dates], data.risk_free)
        benchmark_results[name] = metrics(benchmark.loc[dates], data.risk_free)
        print(f"STRATEGY {name.upper()}: {json.dumps(results[name], allow_nan=False)}")
        print(f"BENCHMARK {name.upper()}: {json.dumps(benchmark_results[name], allow_nan=False)}")
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official run requires fills in both sample periods")
    results["benchmark"] = benchmark_results["full"]
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

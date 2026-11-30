"""C263, JOB-20261125-quant-strategy-burn. Research only.

Topological Portfolio Selection and Optimization, Yuanrong Wang, Antonio Briola,
Tomaso Aste (2023). https://arxiv.org/abs/2310.14881 (arXiv distribution license).
Published version (CC BY 4.0): https://discovery.ucl.ac.uk/id/eprint/10182509/
Reference implementations consulted for graph design. No source code copied.
Financial Computing UCL Fast-TMFG (MIT):
https://github.com/FinancialComputingUCL/Triangulated_Maximally_Filtered_Graph/blob/main/TMFG_core.py
https://pypi.org/project/fast-tmfg/
Riskfolio-Lib (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ConstraintsFunctions.py
https://pypi.org/project/riskfolio-lib/
Data source: Yahoo Finance daily chart data via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import minimum_spanning_tree
import yaml


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    rebalance_sessions: int
    signal_lag_sessions: int
    bootstrap_repetitions: int
    edge_frequency: float
    minimum_assets: int
    random_seed: int
    commission_bps: float
    slippage_bps: float

    @property
    def fill_cost(self):
        return (self.commission_bps + self.slippage_bps) / 10_000

    def validate(self, universe_size):
        if min(self.lookback_sessions, self.rebalance_sessions, self.signal_lag_sessions,
               self.bootstrap_repetitions) < 1 or self.lookback_sessions < 3:
            raise ValueError("Invalid lookback, rebalance interval, signal lag or bootstrap count.")
        if not 0 < self.edge_frequency < 1 or not 2 <= self.minimum_assets <= universe_size:
            raise ValueError("Invalid edge frequency or minimum portfolio size.")
        if min(self.commission_bps, self.slippage_bps) < 0 or not 0 <= self.fill_cost < 1:
            raise ValueError("Invalid execution costs.")


@dataclass(frozen=True)
class Prices:
    open: pd.DataFrame
    close: pd.DataFrame
    distributions: pd.DataFrame


# --- DATA FETCH (network) ---
def fetch_market_data(symbols, start, end):
    """Return the unmodified yfinance CSV tables and their latest fetch time."""
    import logging
    from tempfile import TemporaryDirectory

    from curl_cffi.requests import Session
    import yfinance as yf

    class YahooChartSession(Session):
        def request(self, method, url, *args, **kwargs):
            chart_urls = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method.upper() != "GET" or not url.startswith(chart_urls):
                raise OSError("Only public Yahoo Finance chart requests are enabled.")
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tables = {}
    fetch_times = []
    logger = logging.getLogger("yfinance")
    previous_level = logger.level
    logger.setLevel(logging.ERROR)
    try:
        with TemporaryDirectory(dir=cache) as directory, YahooChartSession(impersonate="chrome") as session:
            yf.set_tz_cache_location(directory)
            for symbol in symbols:
                path = cache / f"yahoo_{symbol}_{start}_{end}.csv"
                if not path.exists():
                    downloaded = yf.Ticker(symbol, session=session).history(
                        start=start, end=end, interval="1d", auto_adjust=False,
                        actions=True, repair=False, keepna=True, timeout=8,
                    )
                    if downloaded.empty:
                        raise RuntimeError(f"Yahoo Finance did not return prices for {symbol}.")
                    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                    raw_csv = downloaded.to_csv(lineterminator="\n").encode("utf-8")
                    pending = Path(directory) / path.name
                    pending.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw_csv)
                    pending.replace(path)

                header, raw_csv = path.read_bytes().split(b"\n", 1)
                if not header.startswith(b"# fetched_at="):
                    raise ValueError(f"Missing fetch timestamp in {path}.")
                fetch_times.append(datetime.fromisoformat(header.decode().split("=", 1)[1]))
                tables[symbol] = pd.read_csv(BytesIO(raw_csv))
    finally:
        logger.setLevel(previous_level)
    return tables, max(fetch_times).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def prepare_prices(tables, benchmark, start, end):
    """Use the benchmark session calendar and require complete input bars."""
    raw = {}
    for symbol, table in tables.items():
        date = pd.to_datetime(table["Date"], utc=True).dt.tz_convert("America/New_York")
        frame = table.set_index(date.dt.tz_localize(None).dt.normalize())
        if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
            raise ValueError(f"Unexpected session order or duplicate dates for {symbol}.")
        raw[symbol] = frame

    calendar = raw[benchmark].index
    if (calendar[0] < start or calendar[0] > start + pd.Timedelta(days=7)
            or calendar[-1] >= end or calendar[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Benchmark history does not cover the requested date range.")

    opens, closes, distributions = {}, {}, {}
    for symbol, frame in raw.items():
        aligned = frame.reindex(calendar)
        prices = aligned[["Open", "Close"]].to_numpy(dtype=float)
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError(f"Missing or invalid opening/closing price for {symbol}.")
        dividends = aligned["Dividends"] + aligned.get("Capital Gains", 0.0)
        if not np.isfinite(dividends).all() or (dividends < 0).any():
            raise ValueError(f"Missing or invalid distribution for {symbol}.")
        opens[symbol] = aligned["Open"]
        closes[symbol] = aligned["Close"]
        distributions[symbol] = dividends
    return Prices(pd.DataFrame(opens), pd.DataFrame(closes), pd.DataFrame(distributions))


def peripheral_weights(window, settings, rng):
    """Filter unstable MST edges and invert degree across the same bootstrap draws."""
    available = np.isfinite(window).all(axis=0) & (np.std(window, axis=0) > 0)
    weights = np.zeros(window.shape[1])
    if np.count_nonzero(available) < settings.minimum_assets:
        return weights

    returns = window[:, available]
    n_sessions, n_assets = returns.shape
    edge_counts = np.zeros((n_assets, n_assets), dtype=np.int64)
    for _ in range(settings.bootstrap_repetitions):
        sample = returns[rng.integers(n_sessions, size=n_sessions)]
        sample -= sample.mean(axis=0)
        scale = np.linalg.norm(sample, axis=0)
        standardized = np.divide(sample, scale, out=np.zeros_like(sample), where=scale > 0)
        correlation = np.clip(standardized.T @ standardized, -1, 1)
        # The additive constant retains a positive edge for perfectly correlated pairs.
        distance = 2.0 - correlation
        np.fill_diagonal(distance, 0)
        tree = minimum_spanning_tree(csr_matrix(distance)).tocoo()
        edge_counts[tree.row, tree.col] += 1
        edge_counts[tree.col, tree.row] += 1

    frequency = edge_counts / settings.bootstrap_repetitions
    stable_degree = (frequency > settings.edge_frequency).sum(axis=1)
    mean_degree = edge_counts.sum(axis=1) / settings.bootstrap_repetitions
    selected = np.flatnonzero(stable_degree == 0)
    if len(selected) < settings.minimum_assets:
        selected = np.lexsort((mean_degree, stable_degree))[:settings.minimum_assets]

    inverse_degree = 1.0 / mean_degree[selected]
    weights[np.flatnonzero(available)[selected]] = inverse_degree / inverse_degree.sum()
    return weights


def schedule_targets(log_returns, start, settings):
    calendar = log_returns.index
    first_fill = calendar.searchsorted(start)
    first_signal = first_fill - settings.signal_lag_sessions
    if first_signal < settings.lookback_sessions:
        raise ValueError("The first signal has insufficient pre-period price history.")
    observations = log_returns.to_numpy()
    targets = {}
    for fill in range(first_fill, len(calendar), settings.rebalance_sessions):
        signal = fill - settings.signal_lag_sessions
        begin = signal + 1 - settings.lookback_sessions
        # Seed by signal date so evaluating a truncated period reproduces its signals.
        rng = np.random.default_rng([settings.random_seed, calendar[signal].toordinal()])
        targets[calendar[fill]] = peripheral_weights(observations[begin:signal + 1], settings, rng)
    return targets


def fill_at_open(positions, cash, prices, target, cost):
    """Size fractional units at the open, applying costs to each gross fill."""
    current = positions * prices
    equity = cash + current.sum()
    desired = equity * target
    retained = np.minimum(current, desired)
    sold = current - retained
    bought = desired - retained
    cash += sold.sum() * (1 - cost)
    buy_cost = bought.sum() * (1 + cost)
    if buy_cost > cash:
        bought *= cash / buy_cost
    cash = max(0.0, cash - bought.sum() * (1 + cost))
    traded = sold + bought
    return (retained + bought) / prices, cash, traded.sum() / equity, int(
        np.count_nonzero(traded > equity * 1e-12)
    )


def simulate(prices, symbols, start, targets, cost):
    sessions = prices.close.loc[start:].index
    opens = prices.open.loc[sessions, symbols].to_numpy()
    closes = prices.close.loc[sessions, symbols].to_numpy()
    distributions = prices.distributions.loc[sessions, symbols].to_numpy()
    positions = np.zeros(len(symbols))
    cash = previous_value = 1.0
    rows = []
    for session, opening, closing, distribution in zip(sessions, opens, closes, distributions):
        # Only units carried overnight receive the ex-date distribution in this model.
        positions *= 1 + distribution / opening
        turnover, n_trades = 0.0, 0
        if session in targets:
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, opening, targets[session], cost
            )
        value = cash + positions @ closing
        rows.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=sessions, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reporting period needs at least two sessions.")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    curve = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annual_scale = np.sqrt(252)
    return {
        "cagr": float(curve[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(vol * annual_scale),
        "sharpe": float(returns.mean() / vol * annual_scale) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_scale) if excess_vol else None,
        "max_drawdown": float(np.min(curve / np.maximum.accumulate(curve) - 1)),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, split, risk_free):
    is_sample = daily_results.index < split
    return {
        "is": metrics(daily_results.loc[is_sample], risk_free),
        "oos": metrics(daily_results.loc[~is_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as cfg_file:
        cfg = yaml.safe_load(cfg_file)
    universe = cfg["universe"]
    benchmark, risk_free_proxy = cfg["benchmark"], cfg["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free_proxy]
    if len(symbols) != len(set(symbols)) or not all(
        re.fullmatch(r"[A-Z][A-Z0-9]*(?:[.-][A-Z])?", symbol) for symbol in symbols
    ):
        raise ValueError("Use distinct US-listed ticker symbols for the universe and comparisons.")
    data_start, start, split, end = map(pd.Timestamp, (
        cfg["data_start"], cfg["backtest_start"], cfg["oos_start"], cfg["end_exclusive"],
    ))
    if not data_start < start < split < end:
        raise ValueError("The download start, backtest start, split and end must be ordered.")

    official = Parameters(**cfg["parameters"])
    variants = {
        name: replace(official, **changes) for name, changes in cfg["robustness"].items()
    }
    for settings in (official, *variants.values()):
        settings.validate(len(universe))
    tables, fetched_at = fetch_market_data(symbols, cfg["data_start"], cfg["end_exclusive"])
    prices = prepare_prices(tables, benchmark, data_start, end)
    growth = prices.close.div(prices.close.shift()) * (1 + prices.distributions / prices.open)
    risk_free = growth[risk_free_proxy] - 1
    log_returns = np.log(growth[universe])

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; synthetic ex-date open "
          "reinvestment of cash distributions; yfinance auto_adjust=False")
    print(f"BENCHMARK: {benchmark} buy-and-hold; RISK_FREE_PROXY: {risk_free_proxy}")
    is_only = prices.close.index < split
    is_prices = Prices(prices.open.loc[is_only], prices.close.loc[is_only],
                       prices.distributions.loc[is_only])
    print("ROBUSTNESS (IS only)")
    for name, settings in variants.items():
        targets = schedule_targets(log_returns.loc[is_only], start, settings)
        results = simulate(is_prices, universe, start, targets, settings.fill_cost)
        stats = metrics(results, risk_free.loc[is_only])
        print(f"  {name}: {json.dumps(stats, allow_nan=False)}")
    targets = schedule_targets(log_returns, start, official)
    daily_results = simulate(prices, universe, start, targets, official.fill_cost)
    first_session = daily_results.index[0]
    benchmark_results = simulate(prices, [benchmark], start,
                                 {first_session: np.ones(1)}, official.fill_cost)
    strategy_periods = period_metrics(daily_results, split, risk_free)
    benchmark_periods = period_metrics(benchmark_results, split, risk_free)
    print(f"PARAM_COMBOS_TRIED: {len({official, *variants.values()})}")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_periods[period], allow_nan=False)}")
    print("已回测 | 待审查")
    payload = {
        "strategy": cfg["strategy"],
        "data_range": {"start": first_session.date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat(),
                       "oos_start": daily_results.index[daily_results.index >= split][0].date().isoformat()},
        **strategy_periods,
        "benchmark": {"ticker": benchmark, **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

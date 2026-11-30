"""1019 — Discrete portfolio tracking with historical path shortfalls.

Paper: Mean Field Game of Optimal Tracking Portfolio, Lijun Bo, Yijie Huang,
Xiang Yu (2025), https://arxiv.org/abs/2505.01858
Full text: https://arxiv.org/html/2505.01858v1 and https://arxiv.org/html/2505.01858v3
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html
Research references consulted for ideas. The implementation was written independently.
sparseIndexTracking (GPL-3): https://github.com/dppalomar/sparseIndexTracking
https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R
Riskfolio-Lib (BSD-3-Clause): https://github.com/dcajasn/Riskfolio-Lib
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%206%20-%20Index%20Tracking-Replicating%20Portfolios.ipynb
Data source: Yahoo Finance public daily bars and actions via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

import json
from collections import deque
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view
from scipy import sparse
from scipy.optimize import linprog


SESSIONS_PER_YEAR = 252
FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), "
    "close total returns from ex-date distributions and delayed distribution cash in the simulation"
)


# --- DATA FETCH (network) ---
from curl_cffi import CurlError, Session
from yfinance.scrapers.history import PriceHistory


class PublicChart:
    """Limit yfinance's daily chart reader to anonymous Yahoo Finance chart GETs."""

    hosts = ("https://query2.finance.yahoo.com", "https://query1.finance.yahoo.com")
    chart_path = "/v8/finance/chart/"

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=8):
        if not url.startswith(self.hosts[0] + self.chart_path):
            raise ValueError(f"Unexpected yfinance chart URL: {url}")
        path = url.removeprefix(self.hosts[0])
        errors = []
        for host in self.hosts:
            try:
                response = self.session.get(host + path, params=params, timeout=timeout)
            except CurlError as error:
                errors.append(str(error))
                continue
            if response.status_code == 200:
                return response
            errors.append(f"{host}: HTTP {response.status_code}")
        raise RuntimeError(f"Yahoo Finance {path}: {'; '.join(errors)}")

    cache_get = get


def fetch_raw_tables(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    prefix = b"# fetched_at="
    tables, dates = {}, []
    with Session(impersonate="chrome", allow_redirects=False) as session:
        chart = PublicChart(session)
        for symbol in symbols:
            path = cache / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}_daily_actions.csv"
            if not path.is_file():
                history = PriceHistory(chart, symbol, "America/New_York", session)
                table = history.history(
                    start=start.date().isoformat(),
                    end=(end + timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, keepna=True,
                    repair=False, timeout=8,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned an empty table for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # Yahoo's wire format is JSON. Preserve the entire returned table as CSV.
                csv_bytes = table.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as stream:
                    temporary_path = Path(stream.name)
                    try:
                        stream.write(prefix + fetched_at.encode("ascii") + b"\n" + csv_bytes)
                        stream.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)

            header, separator, body = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {path}")
            dates.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
            tables[symbol] = pd.read_csv(BytesIO(body), index_col=0)
    return tables, max(dates).isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    scenario_sessions: int
    peer_weight: float
    annual_discount_rate: float
    max_weight: float
    transaction_cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.transaction_cost_bps + self.slippage_bps) / 10_000

    def validate(self, asset_count):
        if not all(type(n) is int for n in (self.lookback_sessions, self.scenario_sessions)):
            raise ValueError("Lookback and scenario length must be integers")
        if not 2 <= self.scenario_sessions <= self.lookback_sessions:
            raise ValueError("Scenario length must be between two sessions and the lookback")
        if not 0 <= self.peer_weight <= 1 or not 1 / asset_count <= self.max_weight <= 1:
            raise ValueError("Invalid peer weight or infeasible sector limit")
        costs = (self.annual_discount_rate, self.transaction_cost_bps, self.slippage_bps)
        if not all(np.isfinite(x) and x >= 0 for x in costs) or self.friction >= 1:
            raise ValueError("Discount and trading costs must be nonnegative and finite")


def prepare_quotes(raw, symbols, benchmark, start, end):
    clean = {}
    for symbol in symbols:
        table = raw[symbol].copy()
        table.index = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if table.empty or not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Missing, duplicate or unordered daily bars for {symbol}")
        if not {"Open", "Close", "Dividends"}.issubset(table.columns):
            raise ValueError(f"Missing OHLC or action columns for {symbol}")
        if "Capital Gains" not in table:
            table["Capital Gains"] = 0.0
        clean[symbol] = table.loc[:, FIELDS].astype(float)
    sessions = clean[benchmark].index
    if not start <= sessions[0] <= start + timedelta(days=7):
        raise ValueError("Benchmark does not cover the start of the warmup")
    if not end - timedelta(days=7) <= sessions[-1] <= end:
        raise ValueError("Benchmark does not cover the end of the sample")
    for symbol, table in clean.items():
        if not table.index.equals(sessions):
            raise ValueError(f"{symbol} sessions differ from {benchmark} sessions")
        values = table.to_numpy()
        if not np.isfinite(values).all() or (values[:, :2] <= 0).any() or (values[:, 2:] < 0).any():
            raise ValueError(f"Missing or invalid prices or distributions for {symbol}")
    return pd.concat(clean, axis=1).swaplevel(axis=1)


def path_levels(gross_returns, horizon):
    windows = sliding_window_view(gross_returns, horizon, axis=0).swapaxes(1, 2)
    return np.cumprod(windows, axis=1)


def target_weights(gross_returns, previous_weights, model, time_limit=10.0):
    deadline = monotonic() + time_limit
    levels = path_levels(gross_returns, model.scenario_sessions)
    n_paths, horizon, n_series = levels.shape
    n_assets = n_series - 1
    # Day zero adds the zero affine gap to each running maximum.
    assets = np.pad(levels[:, :, :-1] - 1.0, ((0, 0), (1, 0), (0, 0)))
    reference = (1 - model.peer_weight) * np.pad(levels[:, :, -1] - 1.0, ((0, 0), (1, 0)))
    reference += model.peer_weight * assets.mean(axis=2)

    # Decision variables are sector weights, discounted path costs and absolute weight changes.
    identity = sparse.eye(n_assets)
    no_path_costs = sparse.csr_matrix((n_assets, n_paths))
    constraints = [sparse.hstack((identity, no_path_costs, -identity)),
                   sparse.hstack((-identity, no_path_costs, -identity))]
    limits = [previous_weights, -previous_weights]
    full_investment = sparse.csc_matrix(np.r_[np.ones(n_assets), np.zeros(n_paths + n_assets)][None, :])
    bounds = [(0, model.max_weight)] * n_assets + [(0, None)] * (n_paths + n_assets)
    objective = np.r_[np.zeros(n_assets), np.ones(n_paths), np.full(n_assets, n_paths * model.friction)]

    # Sum of discounted increments of running peaks, expressed in terms of levels.
    days = np.arange(horizon + 1)
    discount = np.exp(-model.annual_discount_rate * (days[1:] / SESSIONS_PER_YEAR))
    peak_coefficients = discount - np.r_[discount[1:], 0.0]
    while True:
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("Shortfall optimization time budget exhausted")
        result = linprog(
            objective, A_ub=sparse.vstack(constraints, format="csc"), b_ub=np.concatenate(limits),
            A_eq=full_investment, b_eq=[1.0], bounds=bounds, method="highs-ds",
            options={"time_limit": remaining, "primal_feasibility_tolerance": 1e-9,
                     "dual_feasibility_tolerance": 1e-9},
        )
        if not result.success:
            raise RuntimeError(f"Shortfall optimization failed: {result.message}")
        weights = result.x[:n_assets]
        gaps = reference - assets @ weights
        peaks = np.maximum.accumulate(gaps, axis=1)
        path_costs = result.x[n_assets:n_assets + n_paths]
        violated = np.flatnonzero(peaks[:, 1:] @ peak_coefficients > path_costs + 1e-8)
        if not violated.size:
            weights = np.clip(weights, 0.0, model.max_weight)
            return weights / weights.sum()

        # Nonnegative discount coefficients make each selected set of peak days a
        # lower bound on that path's cost. It is tight at the current weights.
        peak_days = np.maximum.accumulate(
            np.where(gaps[violated] == peaks[violated], days, 0), axis=1,
        )[:, 1:]
        selected = (violated[:, None], peak_days)
        weighted_assets = peak_coefficients @ assets[selected]
        weighted_reference = reference[selected] @ peak_coefficients
        n_rows = len(violated)
        path_columns = sparse.csr_matrix((-np.ones(n_rows), (np.arange(n_rows), violated)),
                                         shape=(n_rows, n_paths))
        constraints.append(sparse.hstack(
            (-sparse.csr_matrix(weighted_assets), path_columns, sparse.csr_matrix((n_rows, n_assets))),
            format="csr",
        ))
        limits.append(-weighted_reference)


def fill_at_open(positions, cash, opens, weights, friction):
    marked = positions * opens
    available = marked.sum() + cash
    changes = available * weights - marked
    changes[np.abs(changes) < 1e-10 * available] = 0.0
    sells = np.minimum(np.maximum(-changes, 0.0), marked)
    cash += sells.sum() * (1 - friction)
    buys = np.maximum(changes, 0.0)
    desired_cash = buys.sum() * (1 + friction)
    spent = min(cash, desired_cash)
    if desired_cash > 0.0:
        buys *= spent / desired_cash
    cash -= spent
    positions = (marked - sells + buys) / opens
    traded = buys + sells
    return positions, cash, traded.sum() / available, int(np.count_nonzero(traded))


def simulate(quotes, universe, benchmark, start, lag, distribution_delay, model, deadline):
    dates = quotes.index
    first = dates.searchsorted(start)
    if first < model.lookback_sessions + lag or first >= len(dates):
        raise ValueError("Insufficient observations for the warmup or sample")
    symbols = [*universe, benchmark]
    open_values = quotes["Open"][universe].to_numpy()
    close_values = quotes["Close"][universe].to_numpy()
    distributions = quotes["Dividends"] + quotes["Capital Gains"]
    cash_events = distributions[universe].to_numpy()
    total_gross = ((quotes["Close"] + distributions) / quotes["Close"].shift()).loc[:, symbols].to_numpy()
    months = dates.to_period("M")
    positions = np.zeros(len(universe))
    cash = previous_value = 1.0
    unpaid = deque()
    pending_targets = {}
    records = []

    for i in range(first - lag, len(dates)):
        if monotonic() >= deadline:
            raise TimeoutError("Backtest time budget exhausted")
        date = dates[i]
        previous_positions = positions
        turnover, n_trades = 0.0, 0
        if i in pending_targets:
            signal_i, weights = pending_targets.pop(i)
            if i - signal_i != lag:
                raise RuntimeError("Fill violates configured signal lag")
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, open_values[i], weights, model.friction,
            )

        # The record at the current close cannot change the preceding open fill.
        earned = previous_positions @ cash_events[i]
        if earned > 0.0:
            unpaid.append((date + distribution_delay, earned))
        while unpaid and unpaid[0][0] <= date:
            cash += unpaid.popleft()[1]
        marked = positions * close_values[i]
        investable = marked.sum() + cash
        value = investable + sum(amount for _, amount in unpaid)
        if i >= first:
            records.append((value / previous_value - 1, turnover, n_trades, cash))
            previous_value = value
        if months[i] != months[i - 1] and first <= i + lag < len(dates):
            window = total_gross[i + 1 - model.lookback_sessions: i + 1]
            weights = target_weights(window, marked / investable, model, deadline - monotonic())
            pending_targets[i + lag] = (i, weights)

    results = pd.DataFrame(records, index=dates[first:], columns=["return", "turnover", "n_trades", "cash"])
    if results["cash"].min() < 0.0 or results["n_trades"].sum() == 0:
        raise RuntimeError("Invalid simulated cash or no completed trades")
    return results


def comparison_series(quotes, dates, benchmark, risk_free, friction):
    closes = quotes["Close"]
    gross = ((closes + quotes["Dividends"] + quotes["Capital Gains"]) / closes.shift()).loc[dates].copy()
    # The first observation of the continuous run begins at the open for all series.
    gross.iloc[0] = closes.loc[dates[0]] / quotes["Open"].loc[dates[0]]
    passive = pd.DataFrame({"return": gross[benchmark] - 1, "turnover": 0.0, "n_trades": 0})
    passive.loc[dates[0], "return"] = gross.at[dates[0], benchmark] / (1 + friction) - 1
    passive.loc[dates[0], "turnover"] = 1 / (1 + friction)
    passive.loc[dates[0], "n_trades"] = 1
    return passive, gross[risk_free] - 1, gross


def sharpe(daily_returns):
    daily_vol = daily_returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * daily_returns.mean() / daily_vol) if daily_vol > 0 else None


def metrics(daily_results, risk_free):
    daily_returns = daily_results["return"]
    levels = np.r_[1.0, np.cumprod(1 + daily_returns.to_numpy())]
    return {
        "cagr": float(levels[-1] ** (SESSIONS_PER_YEAR / len(daily_returns)) - 1),
        "ann_vol": float(daily_returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(daily_returns),
        "sharpe_excess": sharpe(daily_returns - risk_free.loc[daily_returns.index]),
        "max_drawdown": float(np.min(levels / np.maximum.accumulate(levels) - 1)),
        "total_return": float(levels[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def realized_shortfall(daily_results, gross, universe, benchmark, model):
    if len(daily_results) < model.scenario_sessions:
        return None
    references = gross.loc[daily_results.index, [*universe, benchmark]].to_numpy()
    all_gross = np.column_stack((references, 1 + daily_results["return"].to_numpy()))
    paths = path_levels(all_gross, model.scenario_sessions)
    floor = model.peer_weight * paths[:, :, :-2].mean(axis=2) + (1 - model.peer_weight) * paths[:, :, -2]
    return float(np.maximum(0, (floor - paths[:, :, -1]).max(axis=1)).mean())


def main():
    deadline = monotonic() + 540.0
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark, risk_free = config["benchmark"], config["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free]
    if not universe or len(set(symbols)) != len(symbols) or not all(s.isalpha() and s.isupper() for s in symbols):
        raise ValueError("Expected distinct Yahoo Finance ETF symbols")
    data_start, start, is_end, end = (pd.Timestamp(config[key]) for key in (
        "data_start", "sample_start", "is_end", "sample_end",
    ))
    lag = config["signal_lag_sessions"]
    delay = config["distribution_delay_days"]
    if not data_start < start < is_end < end or type(lag) is not int or lag < 1 or type(delay) is not int or delay < 1:
        raise ValueError("Expected ordered dates, a positive session lag and a positive distribution delay")
    distribution_delay = timedelta(days=delay)
    model = Model(**config["model"])
    variants = {name: replace(model, **changes) for name, changes in config["robustness"].items()}
    for variant in [model, *variants.values()]:
        variant.validate(len(universe))
    raw, fetched_at = fetch_raw_tables(symbols, data_start, end)
    quotes = prepare_quotes(raw, symbols, benchmark, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    is_quotes = quotes.loc[:is_end]
    for name, variant in variants.items():
        sample = simulate(is_quotes, universe, benchmark, start, lag, distribution_delay, variant, deadline)
        _, bil, gross = comparison_series(is_quotes, sample.index, benchmark, risk_free, variant.friction)
        settings = {key: value for key, value in asdict(variant).items() if value != getattr(model, key)}
        sensitivity = {"params": settings, **metrics(sample, bil),
                       "mean_peak_shortfall": realized_shortfall(sample, gross, universe, benchmark, model)}
        print(f"  {name} {json.dumps(sensitivity, allow_nan=False)}", flush=True)

    daily_results = simulate(quotes, universe, benchmark, start, lag, distribution_delay, model, deadline)
    passive, bil, gross = comparison_series(quotes, daily_results.index, benchmark, risk_free, model.friction)
    slices = {"is": daily_results.loc[:is_end], "oos": daily_results.loc[daily_results.index > is_end],
              "full": daily_results}
    result = {"strategy": config["strategy"],
              "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())]}
    benchmark_metrics = {}
    for period, sample in slices.items():
        if len(sample) < 2:
            raise ValueError(f"Fewer than two observations in {period}")
        result[period] = metrics(sample, bil)
        benchmark_metrics[period] = metrics(passive.loc[sample.index], bil)
        gap = realized_shortfall(sample, gross, universe, benchmark, model)
        print(f"{period.upper()} {json.dumps(result[period], allow_nan=False)} mean_peak_shortfall={gap}")
        print(f"BENCHMARK {benchmark} {period.upper()} {json.dumps(benchmark_metrics[period], allow_nan=False)}")
    result["benchmark"] = {"name": benchmark, **benchmark_metrics["full"], **benchmark_metrics}
    print("LOOK_AHEAD_SELF_CHECK: past-through-close signals, later open fills, close-recognized distributions, "
          "split-consistent relative prices; IS-only robustness and fixed OOS settings")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

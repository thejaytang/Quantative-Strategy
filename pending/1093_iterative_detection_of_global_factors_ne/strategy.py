"""Rolling IGF factor momentum on public ETF prices.

Paper: Andrés García-Medina (2026), Iterative detection of global factors near
the BBP phase transition, https://arxiv.org/abs/2607.06908
Full text: https://arxiv.org/html/2607.06908v1
License: arXiv non-exclusive distribution,
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Riskfolio-Lib (BSD-3-Clause), correlation-scale MP filtering reference:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
Jean Delhaye's rmt-covariance-cleaning (no license found), rolling RMT reference:
https://github.com/jeandelhaye/rmt-covariance-cleaning/blob/main/src/estimators.py
https://github.com/jeandelhaye/rmt-covariance-cleaning/blob/main/src/backtest.py
Related implementations were read for concepts. The code here is original.
Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF prices
and distributions. No other source supplies model inputs.
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    momentum_sessions: int
    participation_threshold: float
    max_components: int
    selection_fraction: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    commission_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) * 1e-4


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Cache the unmodified yfinance table as CSV and return that snapshot."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    snapshot_key = repr((sorted(symbols), start, end_exclusive))
    snapshot = cache / f"yahoo_{sha256(snapshot_key.encode()).hexdigest()[:16]}.csv"

    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache, prefix=".yfinance_") as library_cache:
            yf.set_tz_cache_location(library_cache)
            raw = yf.download(
                symbols,
                start=start,
                end=end_exclusive,
                interval="1d",
                auto_adjust=False,
                actions=True,
                keepna=True,
                progress=False,
                threads=6,
                timeout=12,
            )
        if raw is None or raw.empty:
            raise ValueError("Yahoo Finance did not return daily bars")
        expected = pd.DatetimeIndex([start, end])
        endpoints = raw["Close"].reindex(index=expected, columns=symbols)
        if endpoints.isna().any().any():
            missing = endpoints.columns[endpoints.isna().any()].tolist()
            raise ValueError(f"Yahoo Finance download is missing endpoint bars for {missing}")

        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache, delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary.write(csv_bytes)
        Path(temporary.name).replace(snapshot)

    with snapshot.open("r", encoding="utf-8", newline="") as source:
        prefix, separator, fetched_at = source.readline().strip().partition("=")
        if prefix != "# fetched_at" or not separator:
            raise ValueError(f"Missing timestamp in {snapshot}")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


# --- END DATA FETCH ---


def market_prices(raw, symbols, benchmark, start, end):
    dates = raw["Close"][benchmark].dropna().index
    dates = dates[(dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))]
    if not dates.is_unique or not dates.is_monotonic_increasing or dates.empty:
        raise ValueError("Expected one Yahoo bar per session, in date order")
    if dates[0] != pd.Timestamp(start) or dates[-1] != pd.Timestamp(end):
        raise ValueError("Downloaded history does not span the configured endpoints")

    opening = raw["Open"].reindex(index=dates, columns=symbols)
    closing = raw["Close"].reindex(index=dates, columns=symbols)
    for field, prices in (("Open", opening), ("Close", closing)):
        invalid = ~np.isfinite(prices) | (prices <= 0.0)
        if invalid.any().any():
            bad_dates, bad_symbols = np.where(invalid.to_numpy())
            raise ValueError(f"Missing or invalid {field} for {symbols[bad_symbols[0]]} "
                             f"on {dates[bad_dates[0]].date()}")

    distributions = raw["Dividends"].reindex(index=dates, columns=symbols).fillna(0.0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(index=dates, columns=symbols).fillna(0.0)
        distributions = distributions + gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid cash distribution")
    return opening, closing, distributions


@lru_cache(maxsize=32)
def mp_median(asset_count, observation_count):
    """Numerically integrate the unit-scale Marčenko–Pastur density, q < 1."""
    ratio = asset_count / observation_count
    lower = (1.0 - np.sqrt(ratio)) ** 2
    upper = (1.0 + np.sqrt(ratio)) ** 2
    grid = np.linspace(lower, upper, 8193)
    density = np.sqrt((upper - grid) * (grid - lower)) / (2 * np.pi * ratio * grid)
    segment_mass = (density[1:] + density[:-1]) * np.diff(grid) / 2
    cumulative_mass = np.concatenate(([0.0], np.cumsum(segment_mass)))
    return float(np.interp(cumulative_mass[-1] / 2, cumulative_mass, grid))


def global_directions(correlation, observation_count, model):
    """Use the fixed aspect ratio of the paper's empirical IGF procedure."""
    eigenvalues, eigenvectors = np.linalg.eigh(correlation)
    eigenvalues = eigenvalues[::-1]
    eigenvectors = eigenvectors[:, ::-1]
    asset_count = len(eigenvalues)
    edge_multiplier = (1 + np.sqrt(asset_count / observation_count)) ** 2
    edge_multiplier /= mp_median(asset_count, observation_count)
    accepted = []
    for rank in range(min(model.max_components, asset_count)):
        edge = np.median(eigenvalues[rank:]) * edge_multiplier
        if eigenvalues[rank] <= edge:
            break
        direction = eigenvectors[:, rank]
        participation = 1 / (asset_count * np.sum(direction**4))
        if participation >= model.participation_threshold:
            accepted.append(rank)
    return eigenvectors[:, accepted]


def allocation(log_window, model):
    daily_scale = log_window.std(axis=0, ddof=1)
    if not np.isfinite(daily_scale).all() or (daily_scale <= 0).any():
        raise ValueError("The factor window requires complete, nonconstant daily returns")

    standardized = (log_window - log_window.mean(axis=0)) / daily_scale
    correlation = standardized.T @ standardized / (len(log_window) - 1)
    directions = global_directions(correlation, len(log_window), model)

    momentum = log_window[-model.momentum_sessions:].sum(axis=0) / daily_scale
    scores = directions @ (directions.T @ momentum)
    selection_size = int(np.ceil(len(scores) * model.selection_fraction))
    ranked = np.argsort(-scores, kind="stable")[:selection_size]
    selected = ranked[scores[ranked] > 0]
    weights = np.zeros(len(scores))
    if selected.size:
        weights[selected] = 1.0 / selected.size
    return weights, directions.shape[1]


def monthly_targets(log_returns, first, model, execution):
    dates = log_returns.index
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    trailing_returns = log_returns.to_numpy()
    targets = {}
    factor_counts = []
    for fill_row in month_starts[month_starts >= first]:
        signal_row = fill_row - execution.signal_lag_sessions
        start = signal_row - model.lookback_sessions + 1
        if start < 1:
            raise ValueError("Insufficient earlier bars for the first signal")
        window = trailing_returns[start:signal_row + 1]
        targets[fill_row], factor_count = allocation(window, model)
        factor_counts.append(factor_count)
    if first not in targets:
        raise ValueError("Set the backtest start to the first session of a month")
    return targets, factor_counts


def rebalance(positions, cash, prices, target, friction):
    marked = positions * prices
    opening_value = cash + marked.sum()
    delta = target * opening_value - marked
    delta[np.abs(delta) <= 1e-12 * opening_value] = 0.0

    sales = np.minimum(np.maximum(-delta, 0.0), marked)
    cash += float(sales.sum() * (1 - friction))
    buys = np.maximum(delta, 0.0)
    required = float(buys.sum() * (1 + friction))
    if required > cash:
        buys *= cash / required
    cash -= float(buys.sum() * (1 + friction))
    if cash < -1e-12 * opening_value:
        raise ArithmeticError("Opening purchases exhausted available cash")
    updated = (marked - sales + buys) / prices
    turnover = float((sales + buys).sum() / opening_value)
    trades = np.count_nonzero(sales) + np.count_nonzero(buys)
    return updated, max(cash, 0.0), turnover, trades


def simulate(opening, closing, distributions, first, targets, execution):
    opening_values = opening.to_numpy()
    closing_values = closing.to_numpy()
    distribution_values = distributions.to_numpy()
    positions = np.zeros(opening.shape[1])
    cash = 1.0
    previous_value = cash
    rows = []
    for row in range(first, len(opening)):
        # Ex-date entitlement belongs to positions carried from the prior close.
        distribution = float(positions @ distribution_values[row])
        turnover = 0.0
        trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance(
                positions, cash, opening_values[row], targets[row], execution.friction
            )
        cash += distribution
        closing_value = float(cash + positions @ closing_values[row])
        rows.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=opening.index[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["return"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    excess = returns - reference.loc[daily_results.index].to_numpy()
    annualization = SESSIONS_PER_YEAR / len(returns)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** annualization - 1),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR))
        if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def backtest(opening, closing, distributions, first, model, execution):
    log_returns = np.log((closing + distributions) / closing.shift(1))
    targets, factor_counts = monthly_targets(log_returns, first, model, execution)
    daily_results = simulate(opening, closing, distributions, first, targets, execution)
    return daily_results, factor_counts


def validate_settings(assets, symbols, dates, model, execution):
    if len(set(symbols)) != len(symbols) or not 2 <= len(assets) < model.lookback_sessions:
        raise ValueError("Use distinct symbols and more lookback observations than assets")
    if not 1 <= model.momentum_sessions <= model.lookback_sessions:
        raise ValueError("Momentum length must be within the factor window")
    if not (0 < model.participation_threshold <= 1 and 0 < model.selection_fraction <= 1):
        raise ValueError("Threshold and selection fraction must be in (0, 1]")
    if model.max_components < 1 or execution.signal_lag_sessions < 1:
        raise ValueError("Component scan and signal lag must both be positive")
    if min(execution.commission_bps, execution.slippage_bps) < 0 or not 0 <= execution.friction < 1:
        raise ValueError("Execution costs must be nonnegative and sum to less than 10,000 bps")
    if not dates["download_start"] < dates["backtest_start"] < dates["is_end"] < dates["backtest_end"]:
        raise ValueError("Invalid download, backtest, or sample period dates")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    assets = config["universe"]["assets"]
    benchmark = config["universe"]["benchmark"]
    risk_free_proxy = config["universe"]["risk_free_proxy"]
    symbols = [*assets, benchmark, risk_free_proxy]
    dates = config["dates"]
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    validate_settings(assets, symbols, dates, model, execution)

    raw, fetched_at = fetch_raw_prices(symbols, dates["download_start"], dates["backtest_end"])
    opening, closing, distributions = market_prices(
        raw, symbols, benchmark, dates["download_start"], dates["backtest_end"]
    )
    first = closing.index.get_loc(pd.Timestamp(dates["backtest_start"]))
    cutoff = pd.Timestamp(dates["is_end"])
    is_rows = closing.index <= cutoff
    if min(is_rows.sum() - first, (~is_rows).sum()) < 2:
        raise ValueError("Both backtest periods need at least two sessions")
    risk_free = (closing[risk_free_proxy] + distributions[risk_free_proxy]) / closing[risk_free_proxy].shift(1) - 1

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close plus ex-date cash distributions (auto_adjust=False)")

    robust = config["robustness"]
    higher_cost = replace(
        execution,
        commission_bps=execution.commission_bps * robust["cost_multiple"],
        slippage_bps=execution.slippage_bps * robust["cost_multiple"],
    )
    variants = [
        (f"participation_threshold={threshold:g}", replace(model, participation_threshold=threshold), execution)
        for threshold in robust["participation_thresholds"]
    ]
    variants.append((f"execution_cost_multiple={robust['cost_multiple']:g}", model, higher_cost))
    if robust["single_component_comparison"]:
        variants.append(("leading_component_only", replace(model, max_components=1), execution))

    print("ROBUSTNESS (IS only)")
    is_prices = tuple(table.loc[is_rows, assets] for table in (opening, closing, distributions))
    for label, test_model, test_execution in variants:
        validate_settings(assets, symbols, dates, test_model, test_execution)
        test_daily, _ = backtest(*is_prices, first, test_model, test_execution)
        print(f"  {label}: {json.dumps(metrics(test_daily, risk_free.loc[is_rows]), allow_nan=False)}")

    daily_results, factor_counts = backtest(
        opening[assets], closing[assets], distributions[assets], first, model, execution
    )
    if daily_results["n_trades"].sum() == 0:
        raise ValueError("The official specification produced no fills")
    benchmark_daily = simulate(
        opening[[benchmark]], closing[[benchmark]], distributions[[benchmark]],
        first, {first: np.array([1.0])}, execution,
    )
    print(f"IGF: {len(factor_counts)} rebalance signals, "
          f"{sum(count > 1 for count in factor_counts)} with multiple retained components")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")

    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        "is": metrics(daily_results.loc[:cutoff], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > cutoff], risk_free),
        "full": metrics(daily_results, risk_free),
        "benchmark": {"name": benchmark, **metrics(benchmark_daily, risk_free)},
    }
    for key in ("is", "oos", "full", "benchmark"):
        print(f"{key.upper()}: {json.dumps(results[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

"""C452 correlation-graph diversification, a research backtest.

Paper: Ryo Hidaka, Yohei Hamakawa, Jun Nakayama, Kosuke Tatsumura (2023),
Correlation-diversified portfolio construction by finding maximum independent set in large-scale market graph.
https://arxiv.org/abs/2308.04769 (arXiv perpetual non-exclusive license).

References read for comparison only, with independently written implementation:
- NetworkX clique-removal approximation (BSD-3-Clause):
  https://networkx.org/documentation/stable/_modules/networkx/algorithms/approximation/clique.html
  https://github.com/networkx/networkx/blob/main/LICENSE.txt
- Simulated Bifurcation for Python (MIT):
  https://github.com/bqth29/simulated-bifurcation-algorithm
  https://pypi.org/project/simulated-bifurcation/
- Network-Portfolio-v2 (AGPL-3.0): https://github.com/TMFNK/Network-Portfolio-v2
- QuantConnect Uncorrelated Assets (documentation repository Apache-2.0; read only):
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/uncorrelated-assets
  https://github.com/QuantConnect/Documentation

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
"""

import hashlib
import json
import math
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True split- and distribution-adjusted Open and Close"


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return the untouched yfinance table and its original download time."""
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = f"yahoo-auto-adjust-daily|{','.join(symbols)}|{start}|{end}"
    cache_file = cache_dir / f"yahoo_{hashlib.sha256(cache_key.encode()).hexdigest()[:16]}.csv"
    required = pd.MultiIndex.from_product([["Open", "Close"], symbols])

    if not cache_file.exists():
        import yfinance as yf

        # Keep the library's transient timezone and anonymous session caches local.
        with TemporaryDirectory(dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                list(symbols), start=start, end=end, interval="1d", auto_adjust=True,
                actions=False, group_by="column", multi_level_index=True,
                ignore_tz=True, progress=False, threads=8, timeout=8,
            )
        if raw is None or raw.empty or not required.isin(raw.columns).all():
            raise RuntimeError("Yahoo Finance returned an empty or incomplete price table")
        observed = raw.loc[:, required].notna().any()
        if not observed.all():
            raise RuntimeError(f"Yahoo Finance returned no prices for {list(observed.index[~observed])}")

        # yfinance returns a DataFrame. Persist its CSV bytes without filtering rows or fields.
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
            temp_path = Path(temp.name)
            try:
                temp.write(f"# fetched_at={fetched_at}\n".encode())
                temp.write(raw.to_csv(lineterminator="\n").encode())
                temp.flush()
                temp_path.replace(cache_file)
            finally:
                temp_path.unlink(missing_ok=True)

    with cache_file.open("rb") as source:
        header = source.readline().decode().strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing download timestamp in {cache_file}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class ModelSettings:
    rebalance: str
    lookback_sessions: int
    correlation_threshold: float
    weighting: str
    signal_lag_sessions: int
    fee_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.rebalance != "monthly" or self.weighting not in {"equal", "inverse_volatility"}:
            raise ValueError("Use monthly rebalancing and equal or inverse_volatility weights")
        if self.lookback_sessions < 2 or not 1 <= self.signal_lag_sessions <= 20:
            raise ValueError("Require at least two lookback sessions and a lag of 1 to 20 sessions")
        if not -1 <= self.correlation_threshold <= 1:
            raise ValueError("Correlation threshold must be between -1 and 1")
        if not (0 <= self.fee_bps < 10_000 and 0 <= self.slippage_bps < 10_000):
            raise ValueError("Fee and slippage must each be between 0 and 10,000 bps, upper bound excluded")


def maximum_independent_set(edges):
    """Solve the unweighted problem exactly by branching on vertex inclusion."""
    neighbor_masks = [sum(1 << int(j) for j in np.flatnonzero(row)) for row in edges]
    best = ()

    def search(remaining, chosen):
        nonlocal best
        if len(chosen) + remaining.bit_count() <= len(best):
            return
        if not remaining:
            best = chosen
            return

        # A high-degree vertex removes many incompatible candidates on the include branch.
        candidates = (i for i in range(len(neighbor_masks)) if remaining & (1 << i))
        vertex = max(candidates, key=lambda i: (remaining & neighbor_masks[i]).bit_count())
        without_vertex = remaining ^ (1 << vertex)
        search(without_vertex & ~neighbor_masks[vertex], (*chosen, vertex))
        search(without_vertex, chosen)

    search((1 << len(neighbor_masks)) - 1, ())
    return list(best)


def monthly_targets(closes, universe, start, settings):
    log_returns = np.log(closes.loc[:, universe]).diff()
    month = closes.index.to_period("M")
    weights_by_row = {}
    lookback = settings.lookback_sessions
    for month_start in np.flatnonzero(month[1:] != month[:-1]) + 1:
        fill_row = month_start + settings.signal_lag_sessions - 1
        if fill_row >= len(closes) or closes.index[fill_row] < start or month_start <= lookback:
            continue

        # The slice ends at the prior session's close, even with extra execution lag.
        window = log_returns.iloc[month_start - lookback:month_start]
        volatility = window.std(ddof=1)
        eligible = window.columns[window.notna().all() & (volatility > 0)]
        weights = pd.Series(0.0, index=closes.columns)
        if len(eligible):
            correlations = window.loc[:, eligible].corr().to_numpy()
            edges = correlations >= settings.correlation_threshold
            np.fill_diagonal(edges, False)
            selected = eligible[maximum_independent_set(edges)]
            if settings.weighting == "inverse_volatility":
                inverse_vol = 1.0 / volatility.loc[selected]
                weights.loc[selected] = inverse_vol / inverse_vol.sum()
            else:
                weights.loc[selected] = 1.0 / len(selected)
        weights_by_row[fill_row] = weights.to_numpy()
    return weights_by_row


def execute_at_open(positions, cash, opens, prior_marks, weights, fee, slippage):
    open_available = np.isfinite(opens)
    open_marks = np.where(open_available, opens, prior_marks)
    open_values = positions * open_marks
    portfolio_value = float(cash + open_values.sum())
    difference = np.where(open_available, portfolio_value * weights - open_values, 0.0)
    difference[np.abs(difference) < portfolio_value * 1e-12] = 0.0
    sell_mid = np.minimum(np.maximum(-difference, 0.0), open_values)
    sell_amount = sell_mid * (1.0 - slippage)
    cash += float(sell_amount.sum()) * (1.0 - fee)

    buy_mid = np.maximum(difference, 0.0)
    buy_multiplier = (1.0 + slippage) * (1.0 + fee)
    desired_spend = float(buy_mid.sum()) * buy_multiplier
    if desired_spend > cash:
        buy_mid *= cash / desired_spend
    buy_amount = buy_mid * (1.0 + slippage)
    cash -= float(buy_amount.sum()) * (1.0 + fee)
    if cash < -portfolio_value * 1e-12:
        raise ArithmeticError("Execution would leave negative cash")
    cash = max(0.0, cash)

    # A missing open leaves that position unchanged and creates no fill.
    quantity_change = (buy_mid - sell_mid) / np.where(open_available, opens, 1.0)
    positions = np.maximum(positions + quantity_change, 0.0)
    turnover = float((buy_amount + sell_amount).sum()) / portfolio_value
    trades = np.count_nonzero(buy_amount + sell_amount)
    return positions, cash, turnover, trades


def simulate(opens, closes, targets, start, settings):
    fee = settings.fee_bps / 10_000
    slippage = settings.slippage_bps / 10_000
    close_values = closes.ffill().fillna(0.0).to_numpy()
    open_values = opens.to_numpy()
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    results = []
    first_row = int(closes.index.searchsorted(start))
    for row in range(first_row, len(closes)):
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = execute_at_open(
                positions, cash, open_values[row], close_values[row - 1], targets[row], fee, slippage,
            )
        value = float(cash + positions @ close_values[row])
        results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(results, columns=["return", "turnover", "n_trades"], index=closes.index[first_row:])


def annualized_sharpe(returns):
    volatility = float(returns.std(ddof=1))
    return float(returns.mean()) / volatility * math.sqrt(SESSIONS_PER_YEAR) if volatility > 0 else None


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    growth = np.r_[1.0, (1.0 + returns.to_numpy()).cumprod()]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1)) * math.sqrt(SESSIONS_PER_YEAR),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(returns - risk_free_returns.loc[returns.index]),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()) / years,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    settings = ModelSettings(**{key: config[key] for key in ModelSettings.__annotations__})
    variants = {name: replace(settings, **changes) for name, changes in config["robustness"].items()}
    if len(set(variants.values()) | {settings}) != len(variants) + 1:
        raise ValueError("Each robustness specification must be distinct from the official one and other cases")

    data_start, start, is_end, end = (pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("Require data_start < start < is_end < end")
    universe = tuple(sorted(config["universe"]))
    if not universe or len(set(universe)) != len(universe):
        raise ValueError("Universe must contain distinct ticker symbols")
    benchmark = config["benchmark"]
    risk_free = config["risk_free"]
    symbols = sorted(set(universe) | {benchmark, risk_free})
    raw, fetched_at = fetch_data(symbols, str(data_start.date()), str((end + pd.Timedelta(days=1)).date()))
    raw = raw.sort_index().loc[data_start:end]
    if raw.index.has_duplicates:
        raise ValueError("The price table contains duplicate sessions")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    opens = opens.where(np.isfinite(opens) & (opens > 0))
    closes = closes.where(np.isfinite(closes) & (closes > 0))
    first_row = int(closes.index.searchsorted(start))
    is_rows = int(closes.index.searchsorted(is_end, side="right"))
    max_lookback = max(spec.lookback_sessions for spec in (settings, *variants.values()))
    if first_row <= max_lookback or is_rows - first_row < 2 or len(closes) - is_rows < 2:
        raise ValueError("The price table does not cover warmup and both evaluation periods")
    if closes.index[first_row] - start > pd.Timedelta(days=7) or end - closes.index[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance history does not reach the configured evaluation boundaries")
    if closes[[benchmark, risk_free]].iloc[first_row - 1:].isna().any().any():
        raise ValueError("Missing benchmark or BIL closing price in the evaluation period")
    if pd.isna(opens[benchmark].iloc[first_row]):
        raise ValueError("Missing benchmark entry open")

    risk_free_returns = closes[risk_free].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"IS: {closes.index[first_row].date()} to {closes.index[is_rows - 1].date()}")
    print(f"OOS: {closes.index[is_rows].date()} to {closes.index[-1].date()}")
    print("ROBUSTNESS (IS only)")
    is_opens, is_closes = opens.iloc[:is_rows], closes.iloc[:is_rows]
    trial_count = 0
    for name, variant in variants.items():
        targets = monthly_targets(is_closes, universe, start, variant)
        daily_results = simulate(is_opens, is_closes, targets, start, variant)
        trial_count += 1
        print(f"  {name}: {json.dumps(metrics(daily_results, risk_free_returns), allow_nan=False)}")

    targets = monthly_targets(closes, universe, start, settings)
    daily_results = simulate(opens, closes, targets, start, settings)
    trial_count += 1
    official = period_metrics(daily_results, risk_free_returns, is_end)
    if not all(period["n_trades"] > 0 for period in official.values()):
        raise RuntimeError("The official specification needs fills in both evaluation periods")

    benchmark_weights = np.zeros(len(symbols))
    benchmark_weights[symbols.index(benchmark)] = 1.0
    benchmark_results = simulate(opens, closes, {first_row: benchmark_weights}, start, settings)
    reference = {"ticker": benchmark, **period_metrics(benchmark_results, risk_free_returns, is_end)}
    basket_sizes = [int(np.count_nonzero(weights)) for weights in targets.values()]
    print(f"TARGET_BASKETS: {len(basket_sizes)}, size {min(basket_sizes)} to {max(basket_sizes)}")
    print("确有交易 | 已回测 | 待审查")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": reference,
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

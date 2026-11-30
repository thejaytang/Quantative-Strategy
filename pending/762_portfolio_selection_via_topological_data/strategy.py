"""Monthly H1 persistence-image clustering and long-only minimum variance.

Paper: https://arxiv.org/abs/2308.07944
Point-in-time universe: https://www.sec.gov/Archives/edgar/data/1100663/000175272420038658/NPORT_8291203341512987.htm
Research references (independent implementation, no copied code):
- QuantConnect Mapper portfolio: https://www.quantconnect.com/research/18987/portfolio-construction-using-topological-data-analysis/p1
- Persim (MIT): https://pypi.org/project/persim/ and https://github.com/scikit-tda/persim
- Persim tutorial: https://persim.scikit-tda.org/en/latest/notebooks/Persistence%20images.html
- tda-market-crashes (MIT): https://github.com/khshalnuaimi/tda-market-crashes
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from functools import lru_cache
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.optimize import minimize
from scipy.spatial.distance import pdist
from scipy.special import ndtr
from sklearn.covariance import OAS
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ["Open", "Close", "Adj Close"]
SESSIONS_PER_YEAR = 252
FACTOR_ROUNDING_TOLERANCE = 2e-6


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    clusters: int
    picks_per_cluster: int
    delay_sessions: int
    embedding_dimension: int
    max_points: int
    image_bins: int
    image_bandwidth: float
    covariance_sessions: int
    max_stock_weight: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def load_prices(tickers, start, end):
    query = ["yfinance-unadjusted-daily-v1", tickers, str(start.date()), str(end.date())]
    cache_key = hashlib.sha256(json.dumps(query).encode()).hexdigest()[:16]
    path = CACHE / f"prices_{cache_key}.csv.gz"
    columns = pd.MultiIndex.from_product([FIELDS, tickers])
    CACHE.mkdir(exist_ok=True)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as cached:
            fetched_at = cached.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
    else:
        prices = pd.DataFrame(columns=columns)
        pending = tickers
        # Keep the provider's transient session files out of the price snapshot.
        with TemporaryDirectory(dir=CACHE) as temporary:
            yf.set_tz_cache_location(temporary)
            for threads in (6, 2):
                downloaded = yf.download(
                    pending, start=start, end=end + pd.Timedelta(days=1), interval="1d",
                    auto_adjust=False, repair=False, ignore_tz=True, progress=False,
                    threads=threads, timeout=15,
                )
                if downloaded is not None and not downloaded.empty:
                    new_columns = pd.MultiIndex.from_product([FIELDS, pending])
                    new_prices = downloaded.reindex(columns=new_columns).astype(float)
                    prices = new_prices if prices.empty else prices.combine_first(new_prices)
                prices = prices.reindex(columns=columns)
                pending = list(dict.fromkeys(prices.columns[prices.isna().any()].get_level_values(1)))
                if not pending and not prices.empty:
                    break
                pending = pending or tickers
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    prices = prices.reindex(columns=columns).sort_index()
    prices = prices.loc[start:end]
    if (prices.empty or not prices.index.is_unique
            or prices.index[0] > start + pd.Timedelta(days=7)
            or prices.index[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance returned an incomplete date range")
    invalid = ~np.isfinite(prices) | (prices <= 0)
    if invalid.any().any():
        affected = sorted(set(prices.columns[invalid.any()].get_level_values(1)))
        raise ValueError(f"Incomplete price history for the fixed universe: {affected}")

    if not path.exists():
        with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as file:
            temporary = Path(file.name)
        try:
            with gzip.open(temporary, "wt", encoding="utf-8") as output:
                output.write(fetched_at + "\n")
                prices.to_csv(output)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return prices, fetched_at


@lru_cache(maxsize=None)
def simplices(n_points):
    edges = np.triu_indices(n_points, k=1)
    triangles = np.array(list(combinations(range(n_points), 3)), dtype=int)
    return edges, triangles.T


def h1_diagram(points):
    """Finite positive-length H1 bars of the Euclidean Rips filtration over F2."""
    n_points = len(points)
    edges, (a, b, c) = simplices(n_points)
    distances = pdist(points)
    diameter = distances.max()
    if diameter == 0:
        return np.empty((0, 2))
    order = np.argsort(distances, kind="stable")
    levels = distances[order] / diameter
    left, right = edges[0][order], edges[1][order]
    edge_ranks = np.empty((n_points, n_points), dtype=int)
    edge_ranks[left, right] = np.arange(len(order))

    # Spanning-tree edges merge components. Each other edge creates one basis
    # cycle whose coordinates can be identified by its non-tree edge alone.
    parents = list(range(n_points))

    def root(node):
        while node != parents[node]:
            parents[node] = parents[parents[node]]
            node = parents[node]
        return node

    edge_bits = []
    for rank, (u, v) in enumerate(zip(left.tolist(), right.tolist())):
        ru, rv = root(u), root(v)
        edge_bits.append((1 << rank) if ru == rv else 0)
        parents[rv] = ru

    boundary_edges = np.column_stack((edge_ranks[a, b], edge_ranks[a, c], edge_ranks[b, c]))
    triangle_levels = boundary_edges.max(axis=1)
    triangle_order = np.argsort(triangle_levels, kind="stable")
    pivots = {}
    bars = []
    cycle_count = len(order) - n_points + 1
    for i, j, k in boundary_edges[triangle_order].tolist():
        boundary = edge_bits[i] ^ edge_bits[j] ^ edge_bits[k]
        while boundary:
            pivot = boundary.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = boundary
                birth, death = levels[pivot], levels[max(i, j, k)]
                if death > birth:
                    bars.append((birth, death))
                break
            boundary ^= pivots[pivot]
        if len(pivots) == cycle_count:
            break
    if len(pivots) != cycle_count:
        raise RuntimeError("H1 reduction did not reach the full Rips complex")
    return np.asarray(bars, dtype=float).reshape(-1, 2)


def persistence_image(log_returns, model):
    span = 1 + (model.embedding_dimension - 1) * model.delay_sessions
    points = np.lib.stride_tricks.sliding_window_view(log_returns, span)[:, ::model.delay_sessions]
    if len(points) > model.max_points:
        indices = np.linspace(0, len(points) - 1, model.max_points, dtype=int)
        points = points[indices]
    bars = h1_diagram(points)
    birth = bars[:, 0]
    lifespan = bars[:, 1] - birth
    grid = np.linspace(0, 1, model.image_bins + 1)
    birth_mass = np.diff(ndtr((grid - birth[:, None]) / model.image_bandwidth), axis=1)
    lifespan_mass = np.diff(ndtr((grid - lifespan[:, None]) / model.image_bandwidth), axis=1)
    return ((birth_mass.T * lifespan) @ lifespan_mass).ravel()


def minimum_variance(return_window, max_stock_weight):
    covariance = OAS().fit(return_window).covariance_ * SESSIONS_PER_YEAR
    n_stocks = covariance.shape[0]
    equal_weight = np.full(n_stocks, 1.0 / n_stocks)
    result = minimize(
        lambda weights: weights @ covariance @ weights,
        equal_weight,
        jac=lambda weights: 2 * covariance @ weights,
        bounds=[(0.0, max_stock_weight)] * n_stocks,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights /= weights.sum()
    if weights.max() > max_stock_weight + 1e-9:
        raise RuntimeError("Minimum-variance weights exceeded the configured cap")
    return weights


def build_targets(simple_returns, schedule, model, image_cache):
    targets = {}
    returns = simple_returns.to_numpy()
    log_returns = np.log1p(returns)
    for signal_row, fill_row in schedule:
        window_end = signal_row + 1
        start = window_end - model.lookback_sessions
        cov_start = window_end - model.covariance_sessions
        if min(start, cov_start) < 1:
            raise ValueError("The first signal needs more warm-up price history")
        image_key = (signal_row, model.lookback_sessions)
        if image_key not in image_cache:
            image_cache[image_key] = np.stack([
                persistence_image(stock, model) for stock in log_returns[start:window_end].T
            ])
        tree = linkage(image_cache[image_key], method="ward")
        labels = cut_tree(tree, n_clusters=[model.clusters]).ravel()
        past = returns[start:window_end]
        std = past.std(axis=0, ddof=1)
        sharpe = np.divide(past.mean(axis=0), std, out=np.full(len(std), -np.inf), where=std > 0)
        ranking = np.argsort(-sharpe, kind="stable")
        selected = np.concatenate([
            ranking[labels[ranking] == cluster][:model.picks_per_cluster]
            for cluster in range(model.clusters)
        ])
        weights = np.zeros(returns.shape[1])
        weights[selected] = minimum_variance(returns[cov_start:window_end, selected], model.max_stock_weight)
        targets[fill_row] = weights
    return targets


def monthly_schedule(sessions, start, end, lag):
    months = sessions.to_period("M")
    first_sessions = np.flatnonzero(~months.duplicated())
    end_row = sessions.searchsorted(end, side="right")
    return [(row, row + lag) for row in first_sessions
            if sessions[row] >= start and row + lag < end_row]


def rebalance_at_open(positions, cash, opening_prices, target, friction):
    current_values = positions * opening_prices
    portfolio_value = cash + current_values.sum()
    changes = portfolio_value * target - current_values
    changes[np.abs(changes) < portfolio_value * 1e-10] = 0.0
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    cash += sells.sum() * (1.0 - friction)
    buy_with_friction = buys.sum() * (1.0 + friction)
    if buy_with_friction > cash:
        buys *= cash / buy_with_friction
    cash -= buys.sum() * (1.0 + friction)
    if cash < -portfolio_value * 1e-12:
        raise RuntimeError("Opening fills exceeded available cash")
    positions = np.maximum(current_values + buys - sells, 0) / opening_prices
    turnover = (buys.sum() + sells.sum()) / portfolio_value
    trades = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, max(cash, 0.0), turnover, trades


def simulate(prices, targets, execution, start_row):
    open_prices = prices["Open"].to_numpy()
    close_prices = prices["Close"].to_numpy()
    adjustment = (prices["Adj Close"] / prices["Close"]).to_numpy()
    positions = np.zeros(open_prices.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row in range(start_row, len(prices)):
        overnight_positions = positions
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, open_prices[row], targets[row], execution.friction,
            )

        # Process ex-date distributions after the opening fills are complete.
        distribution = 1 - adjustment[row - 1] / adjustment[row]
        if (distribution < -FACTOR_ROUNDING_TOLERANCE).any():
            raise ValueError(f"Unexpected decrease in Yahoo adjustment factors on {prices.index[row].date()}")
        distribution[distribution <= FACTOR_ROUNDING_TOLERANCE] = 0.0
        cash += overnight_positions @ (close_prices[row - 1] * distribution)
        closing_value = cash + positions @ close_prices[row]
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(daily_results, index=prices.index[start_row:],
                        columns=["daily_return", "turnover", "n_trades"])


def benchmark(prices, execution, entry_day):
    daily_returns = prices["Adj Close"].pct_change()
    daily_returns.loc[:entry_day] = 0.0
    daily_returns.loc[entry_day] = (prices.loc[entry_day, "Close"] / prices.loc[entry_day, "Open"]
                                    / (1 + execution.friction) - 1)
    daily_results = pd.DataFrame({"daily_return": daily_returns, "turnover": 0.0, "n_trades": 0})
    daily_results.loc[entry_day, "turnover"] = 1.0 / (1 + execution.friction)
    daily_results.loc[entry_day, "n_trades"] = 1
    return daily_results


def metrics(daily_results, risk_free_returns):
    returns = daily_results["daily_return"]
    excess = returns - risk_free_returns.loc[returns.index]
    equity = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(equity[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() * np.sqrt(SESSIONS_PER_YEAR) / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(SESSIONS_PER_YEAR) / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float((equity / np.maximum.accumulate(equity) - 1).min()),
        "total_return": float(equity[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    tickers = config["universe"]
    benchmark_ticker = config["benchmark"]
    risk_free_ticker = config["risk_free_proxy"]
    symbols = [*tickers, benchmark_ticker, risk_free_ticker]
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    warmup, start, is_end, end = (dates[key] for key in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start < is_end < end or start <= pd.Timestamp(config["universe_published"]):
        raise ValueError("Check the date split and the universe publication date")
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    if (execution.lag_sessions < 1 or min(execution.cost_bps, execution.slippage_bps) < 0
            or not 0 <= execution.friction < 1):
        raise ValueError("Execution requires a positive session lag and a valid friction rate")
    if len(set(symbols)) != len(symbols) or not 2 <= model.clusters <= len(tickers):
        raise ValueError("Use distinct tickers and a valid cluster count")

    prices, fetched_at = load_prices(symbols, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; Adj Close signals; split-adjusted Open/Close fills and marks; ex-date cash inferred from adjustment factors", flush=True)
    stock_prices = prices.loc[:, pd.IndexSlice[:, tickers]]
    simple_returns = stock_prices["Adj Close"].pct_change()
    risk_free_returns = prices["Adj Close"][risk_free_ticker].pct_change()
    sessions = prices.index
    start_row = sessions.searchsorted(start)
    is_schedule = monthly_schedule(sessions, start, is_end, execution.lag_sessions)
    if not is_schedule:
        raise ValueError("No eligible opening fills in the in-sample period")

    # Create all alternative signals and results on the truncated data first.
    robustness = config["robustness"]
    trial_params = [
        (f"lookback={days}", replace(model, lookback_sessions=days), execution)
        for days in robustness["lookback_sessions"]
    ] + [
        (f"clusters={count}", replace(model, clusters=count), execution)
        for count in robustness["clusters"]
    ]
    multiplier = robustness["friction_multiplier"]
    trial_params.append((f"costs_and_slippage={multiplier}x", model, replace(
        execution, cost_bps=execution.cost_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )))
    for _, trial_model, trial_execution in [("default", model, execution), *trial_params]:
        span = 1 + (trial_model.embedding_dimension - 1) * trial_model.delay_sessions
        if (trial_model.lookback_sessions < span + 3 or trial_model.max_points < 4
                or trial_model.delay_sessions < 1 or trial_model.embedding_dimension < 2
                or trial_model.image_bins < 1 or trial_model.image_bandwidth <= 0
                or trial_model.covariance_sessions < 2 or trial_model.picks_per_cluster < 1
                or not 2 <= trial_model.clusters <= len(tickers)
                or not 1 / trial_model.clusters <= trial_model.max_stock_weight <= 1
                or not 0 <= trial_execution.friction < 1):
            raise ValueError("Invalid model or robustness parameters")
    is_returns = simple_returns.loc[:is_end]
    is_prices = stock_prices.loc[:is_end]
    image_cache = {}
    is_targets = build_targets(is_returns, is_schedule, model, image_cache)
    print("ROBUSTNESS (IS only; comparisons do not change the default)")
    for label, trial_model, trial_execution in trial_params:
        trial_targets = is_targets if trial_model == model else build_targets(
            is_returns, is_schedule, trial_model, image_cache,
        )
        trial_results = simulate(is_prices, trial_targets, trial_execution, start_row)
        print(f"  {label} {json.dumps(metrics(trial_results, risk_free_returns), allow_nan=False)}", flush=True)
    print(f"PARAM_COMBOS_TRIED: {1 + len(trial_params)}", flush=True)

    schedule = monthly_schedule(sessions, start, end, execution.lag_sessions)
    later_schedule = [(signal, fill) for signal, fill in schedule if sessions[fill] > is_end]
    targets = is_targets | build_targets(simple_returns, later_schedule, model, image_cache)
    daily_results = simulate(stock_prices, targets, execution, start_row)
    trades = daily_results["n_trades"]
    if trades.loc[:is_end].sum() <= 0 or trades.loc[trades.index > is_end].sum() <= 0:
        raise RuntimeError("Both sample periods must contain actual fills")
    benchmark_results = benchmark(prices.xs(benchmark_ticker, axis=1, level=1), execution,
                                  sessions[schedule[0][1]]).iloc[start_row:]
    official = period_metrics(daily_results, risk_free_returns, is_end)
    reference = period_metrics(benchmark_results, risk_free_returns, is_end)
    for label in ("is", "oos", "full"):
        print(f"STRATEGY {label.upper()} {json.dumps(official[label], allow_nan=False)}")
        print(f"BENCHMARK {benchmark_ticker} {label.upper()} {json.dumps(reference[label], allow_nan=False)}")
    print("RUN_STATUS: 已回测（待审查）")
    result = {
        "strategy": config["strategy"],
        "data_range": f"{daily_results.index[0].date()} / {daily_results.index[-1].date()}",
        **official,
        "benchmark": {"name": benchmark_ticker, **reference},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()

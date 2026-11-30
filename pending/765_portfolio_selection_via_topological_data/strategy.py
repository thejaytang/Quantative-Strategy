"""C308 research adaptation, independent implementation.

Paper: https://arxiv.org/abs/2308.07944
Ripser.py (MIT), Vietoris–Rips persistence reference:
https://github.com/scikit-tda/ripser.py
https://ripser.scikit-tda.org/en/latest/_modules/ripser/ripser.html
https://pypi.org/project/ripser/
Persim (MIT), persistence image reference:
https://github.com/scikit-tda/persim
https://persim.scikit-tda.org/en/latest/_modules/persim/images.html
https://persim.scikit-tda.org/en/latest/notebooks/Persistence%20Images.html
https://pypi.org/project/persim/
QuantConnect LEAN (Apache-2.0), portfolio construction comparison:
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/RiskParityPortfolioOptimizer.py
"""

from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import gzip
import json

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.optimize import brentq
from scipy.spatial.distance import pdist
from scipy.special import ndtr
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
TRADING_DAYS = 252
PRICE_FIELDS = ["Open", "Close", "Dividends"]
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted open/close (auto_adjust=False), forward total return "
    "with cash dividends reinvested at ex-date open"
)


def data_panel(raw, symbols, start, end):
    if raw is None or raw.empty:
        raise ValueError("Yahoo returned no daily bars")
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, symbols])
    prices = raw.reindex(columns=columns).sort_index()
    prices = prices.loc[prices["Close"].notna().any(axis=1)]
    if (
        prices.empty
        or not prices.index.is_unique
        or prices.index[0] < start
        or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] > end
        or prices.index[-1] < end - pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo dates do not cover the configured interval")
    zero_prices = prices[["Open", "Close"]].eq(0).reindex(columns=columns, fill_value=False)
    bad = ~np.isfinite(prices) | prices.lt(0) | zero_prices
    if bad.any().any():
        examples = bad.stack(level=1).loc[lambda frame: frame.any(axis=1)].index[:8]
        raise ValueError(f"Missing or invalid Yahoo bars in the fixed universe: {list(examples)}")
    return prices


def load_prices(symbols, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    key = sha256(repr((symbols, str(start.date()), str(end.date()))).encode()).hexdigest()[:16]
    path = cache / f"yfinance-ohlc-dividends-v1-{key}.csv.gz"
    if path.is_file():
        with gzip.open(path, "rt") as saved:
            fetched = saved.readline().strip()
            datetime.fromisoformat(fetched)
            raw = pd.read_csv(
                saved, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip"
            )
        return data_panel(raw, symbols, start, end), fetched

    # Keep provider session state local and temporary. Only the public prices persist.
    with TemporaryDirectory(dir=cache) as session_dir:
        yf.set_tz_cache_location(session_dir)
        for attempt in range(2):
            raw = yf.download(
                symbols,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                actions=True,
                auto_adjust=False,
                ignore_tz=True,
                progress=False,
                threads=8,
                timeout=8,
            )
            try:
                prices = data_panel(raw, symbols, start, end)
                break
            except ValueError:
                if attempt == 1:
                    raise
    fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=cache, delete=False) as temp:
        draft = Path(temp.name)
    try:
        with gzip.open(draft, "wt") as saved:
            saved.write(fetched + "\n")
            prices.to_csv(saved)
        draft.replace(path)
    finally:
        draft.unlink(missing_ok=True)
    return prices, fetched


def total_return_prices(prices):
    # Each new factor is known at the open. Past rows never depend on a later factor.
    opens = prices["Open"]
    factors = (1.0 + prices["Dividends"] / opens).cumprod()
    return opens * factors, prices["Close"] * factors


@lru_cache(maxsize=None)
def triangle_columns(n_points):
    """Map each triangle to the three positions in pdist's edge array."""
    edges = np.zeros((n_points, n_points), dtype=int)
    rows, cols = np.triu_indices(n_points, k=1)
    edges[rows, cols] = np.arange(len(rows))
    a, b, c = np.array(list(combinations(range(n_points), 3))).T
    return np.column_stack((edges[a, b], edges[a, c], edges[b, c]))


def h1_intervals(points):
    """Reduce filtered triangle boundaries over GF(2) to get finite H1 bars."""
    distances = pdist(points)
    edge_order = np.argsort(distances, kind="stable")
    edge_ranks = np.empty_like(edge_order)
    edge_ranks[edge_order] = np.arange(len(edge_order))
    radii = distances[edge_order]
    triangles = edge_ranks[triangle_columns(len(points))]
    attachment = triangles.max(axis=1)
    order = np.argsort(attachment, kind="stable")
    bit = [1 << edge for edge in range(len(distances))]
    reduced = {}
    bars = []
    for triangle_index in order:
        a, b, c = triangles[triangle_index]
        column = bit[a] | bit[b] | bit[c]
        while column:
            pivot = column.bit_length() - 1
            earlier = reduced.get(pivot)
            if earlier is None:
                # The latest edge of a cycle births H1. The triangle kills it.
                reduced[pivot] = column
                birth, death = radii[pivot], radii[attachment[triangle_index]]
                if death > birth:
                    bars.append((birth, death))
                break
            column ^= earlier
    return np.asarray(bars, dtype=float).reshape(-1, 2)


def stock_image(returns, coordinates, birth_grid, persistence_grid, bandwidth):
    standardized = (returns - returns.mean()) / returns.std(ddof=1)
    points = standardized[coordinates]
    bars = h1_intervals(points)
    births = bars[:, 0]
    lifetimes = bars[:, 1] - births
    birth_mass = np.diff(ndtr((birth_grid - births[:, None]) / bandwidth), axis=1)
    lifetime_mass = np.diff(ndtr((persistence_grid - lifetimes[:, None]) / bandwidth), axis=1)
    image = (birth_mass.T * lifetimes) @ lifetime_mass / len(points)
    return image.ravel()


def equal_weights(window, symbols, cash_proxy, model):
    lookback = len(window)
    offsets = np.arange(model["embedding_dimension"]) * model["embedding_delay"]
    starts = np.arange(lookback - offsets[-1] - 1, -1, -model["embedding_stride"])[::-1]
    coordinates = starts[:, None] + offsets
    birth_grid = np.linspace(0, model["image_birth_max"], model["image_birth_bins"] + 1)
    persistence_grid = np.linspace(
        0, model["image_persistence_max"], model["image_persistence_bins"] + 1
    )
    returns = window.loc[:, symbols]
    excess = returns.sub(window[cash_proxy], axis=0)
    excess_vol = excess.std()
    eligible = (returns.std() > 0) & (excess_vol > 0)
    scores = (excess.mean() / excess_vol).loc[eligible]
    if len(scores) < model["clusters"]:
        raise ValueError(f"Too few valid stocks on {window.index[-1].date()}")
    images = np.array([
        stock_image(returns[ticker].to_numpy(), coordinates, birth_grid, persistence_grid,
                    model["image_bandwidth"])
        for ticker in scores.index
    ])
    tree = linkage(images, method="ward")
    labels = cut_tree(tree, n_clusters=model["clusters"]).ravel()
    selected = scores.sort_values(ascending=False, kind="stable").groupby(
        pd.Series(labels, index=scores.index)
    ).head(model["stocks_per_cluster"])
    weights = pd.Series(0.0, index=symbols)
    weights.loc[selected.index] = 1.0 / len(selected)
    return weights.to_numpy()


def monthly_targets(returns, start, universe_published, symbols, cash_proxy, model, lag):
    """Prepare targets from the close before each month's first session."""
    dates = returns.index
    month_starts = np.flatnonzero(dates[1:].month != dates[:-1].month) + 1
    lookback = model["lookback"]
    targets = {}
    for month_start in month_starts:
        signal = month_start - 1
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < start:
            continue
        if signal < lookback or fill <= signal:
            raise ValueError("Insufficient warmup or invalid signal lag")
        if dates[signal] <= universe_published:
            raise ValueError("Signal must use a session after the fixed universe was published")
        window = returns.iloc[signal - lookback + 1:signal + 1]
        targets[dates[fill]] = equal_weights(window, symbols, cash_proxy, model)
    if not targets:
        raise ValueError("No monthly signals in the configured interval")
    return targets


def execute_at_open(positions, cash, opening, weights, fee_rate):
    current = positions * opening
    available = cash + current.sum()

    def residual(target_value):
        gross = np.abs(weights * target_value - current).sum()
        return target_value + gross * fee_rate - available

    target = weights * brentq(residual, 0.0, available)
    sells = np.maximum(current - target, 0.0)
    desired_buys = np.maximum(target - current, 0.0)
    cash += sells.sum() * (1.0 - fee_rate)
    required = desired_buys.sum() * (1.0 + fee_rate)
    paid = min(required, cash)
    buys = desired_buys * (paid / required) if required else desired_buys
    cash -= paid
    positions = (np.minimum(current, target) + buys) / opening
    traded = buys + sells
    return positions, cash, 0.5 * traded.sum() / available, np.count_nonzero(traded > 1e-7)


def simulate(opening, closing, targets, execution):
    cash = previous_value = float(execution["initial_cash"])
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    positions = np.zeros(opening.shape[1])
    rows = []
    for date, open_row, close_row in zip(opening.index, opening.to_numpy(), closing.to_numpy()):
        turnover, trades = 0.0, 0
        weights = targets.get(date)
        if weights is not None:
            positions, cash, turnover, trades = execute_at_open(
                positions, cash, open_row, weights, fee_rate
            )
        if cash < 0.0 or np.any(positions < 0.0):
            raise RuntimeError(f"Negative cash or position on {date.date()}")
        value = cash + positions @ close_row
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, columns=["return", "turnover", "n_trades"], index=opening.index)


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.loc[returns.index]
    volatility = returns.std()
    excess_volatility = excess.std()
    value_path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(value_path[-1] ** (TRADING_DAYS / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(TRADING_DAYS)),
        "sharpe": float(np.sqrt(TRADING_DAYS) * returns.mean() / volatility) if volatility else 0.0,
        "sharpe_excess": (
            float(np.sqrt(TRADING_DAYS) * excess.mean() / excess_volatility)
            if excess_volatility else 0.0
        ),
        "max_drawdown": float((value_path / np.maximum.accumulate(value_path) - 1.0).min()),
        "total_return": float(value_path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    symbols = sorted(config["universe"])
    benchmark = config["benchmark"]
    cash_proxy = config["risk_free"]
    all_symbols = [*symbols, benchmark, cash_proxy]
    if len(set(all_symbols)) != len(all_symbols):
        raise ValueError("The equity universe, benchmark and cash proxy must be distinct")
    data_start, start, split, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < start < split < end:
        raise ValueError("Expected data_start < start < is_end < end")
    universe_published = pd.Timestamp(config["dates"]["universe_published"])
    if start <= universe_published:
        raise ValueError("The sample must start after the fixed universe was published")
    model, execution, robustness = (config[key] for key in ("model", "execution", "robustness"))
    lag = execution["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("signal_lag_sessions must be a positive integer")
    bps = [execution["cost_bps"], execution["slippage_bps"]]
    multiplier = robustness["cost_and_slippage_multiplier"]
    if min(bps) < 0 or not 0 < multiplier * sum(bps) < 10_000 or multiplier <= 1:
        raise ValueError("Invalid base costs or stress multiplier")
    if execution["initial_cash"] <= 0:
        raise ValueError("initial_cash must be positive")
    lookbacks = [model["lookback"], *robustness["lookbacks"]]
    min_span = (model["embedding_dimension"] - 1) * model["embedding_delay"]
    if min(lookbacks) - min_span <= 2 * model["embedding_stride"]:
        raise ValueError("Each window must produce at least three embedding points")
    if len(set(lookbacks)) != len(lookbacks):
        raise ValueError("Robustness lookbacks must be distinct")

    prices, fetched = load_prices(all_symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    opening, closing = total_return_prices(prices)
    returns = closing.pct_change(fill_method=None)
    cash_returns = returns[cash_proxy]
    targets = monthly_targets(returns, start, universe_published, symbols, cash_proxy, model, lag)
    stock_opening = opening.loc[start:, symbols]
    stock_closing = closing.loc[start:, symbols]
    official = simulate(stock_opening, stock_closing, targets, execution)

    # Rebuild the official prefix using only the physically truncated inputs.
    is_opening, is_closing = total_return_prices(prices.loc[:split])
    is_returns = is_closing.pct_change(fill_method=None)
    is_opening = is_opening.loc[start:, symbols]
    is_closing = is_closing.loc[start:, symbols]
    is_targets = monthly_targets(is_returns, start, universe_published, symbols, cash_proxy, model, lag)
    isolated_is = simulate(is_opening, is_closing, is_targets, execution)
    pd.testing.assert_frame_equal(official.loc[:split], isolated_is, check_exact=True)
    print("LOOKAHEAD_CHECK: trailing close signals; open sized fills; published universe; "
          "forward split/dividend basis; exact isolated IS prefix match")

    print("ROBUSTNESS (IS only)")
    trials = 1
    for lookback in robustness["lookbacks"]:
        variant = {**model, "lookback": lookback}
        variant_targets = monthly_targets(
            is_returns, start, universe_published, symbols, cash_proxy, variant, lag
        )
        results = simulate(is_opening, is_closing, variant_targets, execution)
        trials += 1
        print(f"lookback={lookback}: {json.dumps(metrics(results, is_returns[cash_proxy]), allow_nan=False)}")
    stress = {**execution, "cost_bps": bps[0] * multiplier, "slippage_bps": bps[1] * multiplier}
    results = simulate(is_opening, is_closing, is_targets, stress)
    trials += 1
    print(f"cost_and_slippage_multiplier={multiplier:g}: "
          f"{json.dumps(metrics(results, is_returns[cash_proxy]), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")

    first_session = official.index[0]
    baseline = simulate(
        opening.loc[start:, [benchmark]], closing.loc[start:, [benchmark]],
        {first_session: np.array([1.0])}, execution,
    )
    oos = official.loc[official.index > split]
    if min(len(isolated_is), len(oos)) < 2 or min(isolated_is["n_trades"].sum(), oos["n_trades"].sum()) <= 0:
        raise RuntimeError("Expected actual simulated fills and daily observations in both periods")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_session.date().isoformat(),
                       "end": official.index[-1].date().isoformat(),
                       "is_end": isolated_is.index[-1].date().isoformat(),
                       "oos_start": oos.index[0].date().isoformat()},
        "is": metrics(isolated_is, cash_returns),
        "oos": metrics(oos, cash_returns),
        "full": metrics(official, cash_returns),
        "benchmark": metrics(baseline, cash_returns),
    }
    print(f"BENCHMARK: {benchmark} buy and hold, full period")
    for name in ("is", "oos", "full", "benchmark"):
        print(f"{name.upper()}: {json.dumps(results[name], allow_nan=False)}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False, ensure_ascii=False))


if __name__ == "__main__":
    main()

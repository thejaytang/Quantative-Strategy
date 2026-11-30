"""Portfolio selection by simulated annealing and drawdown-sensitive utility.

Continuous-Time Path-Dependent Exploratory Mean-Variance Portfolio Construction
Zhou Fang (2023), CC BY 4.0, https://arxiv.org/abs/2303.02298

Research references (ideas and comparison, no copied code):
PyPortfolioOpt (MIT), https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://pypi.org/project/pyportfolioopt/1.5.4/
Exploratory-Mean-Variance notebook (no license stated),
https://github.com/Tdjaaleb/Exploratory-Mean-Variance/blob/main/EMV.ipynb

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0),
https://github.com/ranaroussi/yfinance
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, repair=False; split-normalized OHLC + "
    "ex-date distributions reinvested at the open in total-return units"
)


@dataclass(frozen=True)
class Model:
    cluster_lookback: int
    moment_lookback: int
    clusters: int
    cumulative_similarity_weight: float
    anneal_start_temperature: float
    anneal_end_temperature: float
    anneal_steps: int
    anneal_restarts: int
    seed: int
    mean_shrinkage: float
    diagonal_shrinkage: float
    max_weight: float
    base_risk_aversion: float
    drawdown_halflife: float
    drawdown_sensitivity: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    overnight: np.ndarray
    intraday: np.ndarray
    returns: np.ndarray

    def through(self, end):
        stop = self.dates.searchsorted(end, side="right")
        return Market(self.dates[:stop], self.overnight[:stop],
                      self.intraday[:stop], self.returns[:stop])


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Return the unmodified daily table and its original fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = "|".join(("yfinance-daily-ohlc-actions-v1", start, end, *symbols))
    snapshot = cache_dir / f"yahoo_{sha256(key.encode()).hexdigest()[:20]}.csv"
    marker = b"# fetched_at="

    if not snapshot.exists():
        import yfinance as yf

        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as state_dir:
            yf.set_tz_cache_location(state_dir)
            raw = yf.download(
                list(symbols), start=start, end=end_exclusive, interval="1d",
                group_by="ticker", actions=True, auto_adjust=False, repair=False,
                keepna=True, ignore_tz=True, progress=False, threads=4, timeout=12,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily observations.")
        missing = [symbol for symbol in symbols if (symbol, "Open") not in raw.columns
                   or raw[(symbol, "Open")].isna().all()]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned incomplete observations for {missing}.")

        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as stream:
            stream.write(marker + timestamp.encode("ascii") + b"\n")
            stream.write(raw.to_csv().encode("utf-8"))
        Path(stream.name).replace(snapshot)

    metadata, newline, raw_bytes = snapshot.read_bytes().partition(b"\n")
    if not newline or not metadata.startswith(marker):
        raise ValueError(f"Missing fetch timestamp in {snapshot}.")
    timestamp = metadata[len(marker):].decode("ascii")
    datetime.fromisoformat(timestamp)
    raw = pd.read_csv(BytesIO(raw_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, timestamp
# --- END DATA FETCH ---


def prepare_market(raw, symbols, benchmark):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Expected unique daily observations sorted by date.")

    reference_open = raw[(benchmark, "Open")].notna()
    if (raw.xs("Open", level=1, axis=1).notna().any(axis=1) & ~reference_open).any():
        raise ValueError("Missing benchmark opening price on an observed session.")
    dates = raw.index[reference_open]

    def field(name):
        return raw.loc[dates, [(ticker, name) for ticker in symbols]].to_numpy(dtype=float)

    opens = field("Open")
    closes = field("Close")
    if len(dates) < 2 or not np.all(np.isfinite(opens) & np.isfinite(closes)
                                    & (opens > 0) & (closes > 0)):
        raise ValueError("Expected positive opening and closing prices on every session.")

    distributions = field("Dividends").copy()
    for column, ticker in enumerate(symbols):
        if (ticker, "Capital Gains") in raw:
            distributions[:, column] += raw.loc[dates, (ticker, "Capital Gains")].to_numpy()
    if not np.all(np.isfinite(distributions) & (distributions >= 0)):
        raise ValueError("Expected finite, nonnegative cash distributions.")

    # Existing positions receive the distribution at the ex-date open in total-return units.
    overnight = np.ones_like(opens)
    overnight[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday = closes / opens
    returns = overnight * intraday - 1.0
    returns[0] = np.nan
    return Market(dates, overnight, intraday, returns)


def time_series_similarity(returns, cumulative_weight):
    """Fang's equations (1)–(3): cumulative growth gap and return cosine."""
    growth = np.prod(1.0 + returns, axis=0)
    growth_gap = np.abs(growth[:, None] - growth[None, :])
    lengths = np.linalg.norm(returns, axis=0)
    unit_returns = returns / np.where(lengths > 0, lengths, 1.0)
    return cumulative_weight / (1.0 + growth_gap) + (1.0 - cumulative_weight) * (
        unit_returns.T @ unit_returns
    )


def cluster_representatives(similarity, model, rng):
    """Anneal a balanced partition, then choose the medoid of each cluster."""
    assets = len(similarity)
    left, right = np.triu_indices(assets, k=1)
    pair_distances = 1.0 - similarity[left, right]

    def energy(labels):
        return float(pair_distances @ (labels[left] == labels[right]))

    temperatures = np.geomspace(model.anneal_start_temperature,
                                model.anneal_end_temperature, model.anneal_steps)
    best_energy = np.inf
    initial_labels = np.arange(assets) % model.clusters
    for _ in range(model.anneal_restarts):
        labels = rng.permutation(initial_labels)
        current_energy = energy(labels)
        if current_energy < best_energy:
            best_energy, best_labels = current_energy, labels.copy()
        swaps = rng.integers(assets, size=(len(temperatures), 2))
        uniforms = rng.random(len(temperatures))
        for (a, b), temperature, draw in zip(swaps, temperatures, uniforms):
            if labels[a] == labels[b]:
                continue
            labels[a], labels[b] = labels[b], labels[a]
            proposed_energy = energy(labels)
            increase = proposed_energy - current_energy
            if increase <= 0 or draw < np.exp(-increase / temperature):
                current_energy = proposed_energy
                if current_energy < best_energy:
                    best_energy, best_labels = current_energy, labels.copy()
            else:
                labels[a], labels[b] = labels[b], labels[a]

    representatives = []
    for cluster in range(model.clusters):
        members = np.flatnonzero(best_labels == cluster)
        centrality = similarity[np.ix_(members, members)].sum(axis=1) - similarity[members, members]
        representatives.append(members[np.argmax(centrality)])
    return np.sort(representatives)


def mean_variance_weights(returns, risk_aversion, model):
    mean = returns.mean(axis=0) * (1.0 - model.mean_shrinkage) * SESSIONS_PER_YEAR
    covariance = np.cov(returns, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    diagonal = np.diag(np.diag(covariance))
    covariance = ((1.0 - model.diagonal_shrinkage) * covariance
                  + model.diagonal_shrinkage * diagonal)
    risk = risk_aversion * covariance
    result = minimize(
        lambda weights: float(0.5 * weights @ risk @ weights - weights @ mean),
        x0=np.zeros(len(mean)), jac=lambda weights: risk @ weights - mean,
        method="SLSQP", bounds=[(0.0, model.max_weight)] * len(mean),
        constraints={"type": "ineq", "fun": lambda weights: 1.0 - weights.sum(),
                     "jac": lambda weights: -np.ones_like(weights)},
        options={"ftol": 1e-11, "maxiter": 150},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Mean–variance solve failed: {result.message}")
    weights = np.clip(result.x, 0.0, model.max_weight)
    weights[weights < 1e-9] = 0.0
    return weights / max(1.0, weights.sum())


def rebalance_at_open(positions, cash, weights, friction):
    open_value = cash + positions.sum()
    change = weights * open_value - positions
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sells.sum() * (1.0 - friction)
    desired_spend = buys.sum() * (1.0 + friction)
    if desired_spend > cash:
        buys *= cash / desired_spend
    cash -= buys.sum() * (1.0 + friction)
    if cash < -1e-12 * open_value:
        raise RuntimeError("Rebalance spent more cash than available.")

    traded = sells + buys
    return (positions - sells + buys, max(0.0, cash),
            traded.sum() / open_value, np.count_nonzero(traded > 1e-9 * open_value))


def simulate(market, columns, start, execution, halflife, target, monthly):
    dates = market.dates
    first = dates.searchsorted(start)
    positions = np.zeros(len(columns))
    cash = previous_value = peak = 1.0
    smoothed_drawdown = 0.0
    drawdown_alpha = 1.0 - 0.5 ** (1.0 / halflife)
    queued = {}
    rows = []

    for row in range(first, len(dates)):
        positions *= market.overnight[row, columns]
        turnover = trades = 0
        if row in queued:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, queued.pop(row), execution.friction
            )
        positions *= market.intraday[row, columns]
        value = cash + positions.sum()
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

        peak = max(peak, value)
        drawdown = 1.0 - value / peak
        smoothed_drawdown += drawdown_alpha * (drawdown - smoothed_drawdown)
        if row == first or (monthly and dates[row].month != dates[row - 1].month):
            try:
                weights = target(row, drawdown, smoothed_drawdown)
            except RuntimeError as exc:
                raise RuntimeError(f"Close signal failed on {dates[row].date()}: {exc}") from exc
            queued[row + execution.signal_lag_sessions] = weights

    return pd.DataFrame(rows, index=dates[first:], columns=["return", "turnover", "trades"])


def run_strategy(market, asset_count, start, execution, model):
    columns = np.arange(asset_count)

    def target(row, drawdown, smoothed_drawdown):
        cluster_start = row + 1 - model.cluster_lookback
        moment_start = row + 1 - model.moment_lookback
        if min(cluster_start, moment_start) < 1:
            raise RuntimeError("Insufficient pre-sample history for the requested windows.")

        trailing = market.returns[cluster_start:row + 1, :asset_count]
        similarity = time_series_similarity(trailing, model.cumulative_similarity_weight)
        rng = np.random.default_rng([model.seed, market.dates[row].toordinal()])
        selected = cluster_representatives(similarity, model, rng)
        moments = market.returns[moment_start:row + 1, selected]
        path_drawdown = (drawdown + smoothed_drawdown) / 2.0
        aversion = model.base_risk_aversion * (1.0 + model.drawdown_sensitivity * path_drawdown)
        weights = np.zeros(asset_count)
        weights[selected] = mean_variance_weights(moments, aversion, model)
        return weights

    return simulate(market, columns, start, execution, model.drawdown_halflife, target, monthly=True)


def metrics(daily, cash_returns):
    returns = daily["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Expected at least two observations in a reporting period.")
    excess = returns - cash_returns.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility) if volatility else None

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def split_results(daily, is_end, cash_returns):
    in_sample = daily.index <= is_end
    return {"is": metrics(daily.loc[in_sample], cash_returns),
            "oos": metrics(daily.loc[~in_sample], cash_returns),
            "full": metrics(daily, cash_returns)}


def validate_config(symbols, asset_count, dates, model, execution):
    if len(symbols) != len(set(symbols)) or not all(symbol.isalpha() for symbol in symbols):
        raise ValueError("Expected distinct alphabetic US ETF tickers.")
    if not 2 <= model.clusters < asset_count:
        raise ValueError("Cluster count must be at least two and below the universe size.")
    if not dates["data_start"] < dates["backtest_start"] < dates["is_end"] < dates["backtest_end"]:
        raise ValueError("Expected ordered data, backtest, and evaluation dates.")
    if min(model.cluster_lookback, model.moment_lookback, model.anneal_steps) < 2:
        raise ValueError("Estimation windows and the annealing schedule require at least two steps.")
    if not 0 < model.anneal_end_temperature < model.anneal_start_temperature:
        raise ValueError("Expected strictly positive descending annealing temperatures.")
    if model.anneal_restarts < 1 or model.seed < 0:
        raise ValueError("Expected a positive restart count and a nonnegative seed.")
    if not all(0 <= value <= 1 for value in (model.cumulative_similarity_weight,
                                           model.mean_shrinkage, model.diagonal_shrinkage)):
        raise ValueError("Similarity and shrinkage weights must lie in [0, 1].")
    if (not 0 < model.max_weight <= 1 or model.base_risk_aversion <= 0
            or model.drawdown_halflife <= 0 or model.drawdown_sensitivity < 0):
        raise ValueError("Invalid weight or path-dependent risk setting.")
    if (execution.signal_lag_sessions < 1 or min(execution.cost_bps, execution.slippage_bps) < 0
            or execution.friction >= 1):
        raise ValueError("Require a positive session lag and valid, nonnegative trading friction.")


def robustness_cases(model, execution, settings):
    cases = [(f"moment_lookback_{days}", replace(model, moment_lookback=days), execution)
             for days in settings["moment_lookbacks"]]
    cases += [(f"drawdown_sensitivity_{strength:g}",
               replace(model, drawdown_sensitivity=strength), execution)
              for strength in settings["drawdown_sensitivities"]]
    cases.append(("constant_risk_aversion", replace(model, drawdown_sensitivity=0.0), execution))
    multiplier = settings["higher_friction_multiplier"]
    cases.append(("higher_friction", model,
                  replace(execution, cost_bps=execution.cost_bps * multiplier,
                          slippage_bps=execution.slippage_bps * multiplier)))
    return cases


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    dates = config["dates"]
    start = pd.Timestamp(dates["backtest_start"])
    split = pd.Timestamp(dates["is_end"])
    end = pd.Timestamp(dates["backtest_end"])
    asset_count = len(config["universe"])
    symbols = (*config["universe"], config["benchmark"], config["cash_reference"])
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    cases = robustness_cases(model, execution, config["robustness"])
    validate_config(symbols, asset_count, dates, model, execution)
    for _, case_model, case_execution in cases:
        validate_config(symbols, asset_count, dates, case_model, case_execution)

    raw, fetched_at = fetch_raw_prices(symbols, dates["data_start"], dates["backtest_end"])
    market = prepare_market(raw, symbols, config["benchmark"]).through(end)
    if market.dates[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance history does not reach the requested sample end.")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    official = run_strategy(market, asset_count, start, execution, model)
    benchmark = simulate(market, np.array([asset_count]), start, execution,
                         model.drawdown_halflife, lambda *_: np.ones(1), monthly=False)
    cash_returns = pd.Series(market.returns[:, -1], index=market.dates)
    result = split_results(official, split, cash_returns)
    benchmark_result = split_results(benchmark, split, cash_returns)
    if any(result[key]["n_trades"] == 0 for key in ("is", "oos")):
        raise RuntimeError("Official configuration must execute fills in both periods.")

    print("ROBUSTNESS (IS only)")
    in_sample_market = market.through(split)
    in_sample_cash = cash_returns.loc[:split]
    trials = 1
    for name, case_model, case_execution in cases:
        daily = run_strategy(in_sample_market, asset_count, start, case_execution, case_model)
        trials += 1
        print_metrics(name, metrics(daily, in_sample_cash))
    print(f"PARAM_COMBOS_TRIED: {trials}")

    for key, statistics in result.items():
        print_metrics(key.upper(), statistics)
        print_metrics(f"BENCHMARK {config['benchmark']} {key.upper()}", benchmark_result[key])
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **result,
        "benchmark": benchmark_result["full"],
    }
    print("已回测")
    print_metrics("RESULTS_JSON", output)


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

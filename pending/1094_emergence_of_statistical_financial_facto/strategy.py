"""C554: sector allocation with a rolling graph factor covariance model.

Paper: Emergence of Statistical Financial Factors by a Diffusion Process,
Jose Negrete Jr, Jaime Joel Ramos (2026), arXiv v2, CC BY 4.0.
https://arxiv.org/abs/2604.12197
https://arxiv.org/html/2604.12197v2

Research references for ideas, with independent implementation:
Authors' replication notebook (CC BY 4.0).
https://colab.research.google.com/drive/1NrQKD1ibd9M9t3S5f7-7BoHWocIkz2aO?usp=sharing
https://zenodo.org/records/22034059
stock-embeddings (MIT).
https://github.com/tomaszrymaszewski/stock_embeddings
https://pypi.org/project/stock-embeddings/

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo Finance split-adjusted Open and Close via yfinance auto_adjust=False, "
    "with explicit ex-date distributions"
)


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Return the raw yfinance table and the UTC time captured in its CSV."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbol_key = "-".join(sorted(symbols))
    path = cache_dir / f"yahoo_daily_{symbol_key}_{start:%Y%m%d}_{end:%Y%m%d}.csv"
    if not path.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as provider_cache:
            yf.set_tz_cache_location(provider_cache)
            raw = yf.download(
                symbols,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                back_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                threads=True,
                progress=False,
                ignore_tz=True,
                timeout=8,
            )
        if raw is None or raw.empty or "Close" not in raw:
            raise RuntimeError("Yahoo Finance returned no daily prices")
        columns = raw["Close"].reindex(columns=symbols)
        if columns.isna().any().any():
            incomplete = columns.columns[columns.isna().any()].tolist()
            raise RuntimeError(f"Yahoo Finance returned incomplete closes for {incomplete}")

        # yfinance returns a table. Preserve its complete, unmodified CSV serialization.
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        header = f"# fetched_at={fetched_at}\n".encode("utf-8")
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".csv.tmp", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(header)
                temporary.write(payload)
                temporary.close()
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)

    with path.open("rb") as stream:
        header = stream.readline().decode("utf-8").strip()
        prefix = "# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix(prefix)).isoformat()
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    n_modes: int
    affinity_bandwidth: float
    max_weight: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    distribution_lag_sessions: int
    commission_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    log_returns: np.ndarray

    def through(self, stop):
        return Market(
            self.dates[:stop], self.opens[:stop], self.closes[:stop],
            self.distributions[:stop], self.log_returns[:stop],
        )


def prepare_market(raw, symbols, data_start, end):
    raw = raw.sort_index()
    dates = raw.index
    if (
        not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates or dates.hasnans
        or len(dates) < 2 or dates[0] < data_start or dates[-1] > end
        or dates[0] - data_start > pd.Timedelta(days=7)
        or end - dates[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo Finance table does not cover the configured date range")

    opens = raw["Open"].reindex(columns=symbols).to_numpy(dtype=float)
    closes = raw["Close"].reindex(columns=symbols).to_numpy(dtype=float)
    if not (np.isfinite(opens).all() and np.isfinite(closes).all()
            and (opens > 0).all() and (closes > 0).all()):
        raise ValueError("Missing or invalid open/close quotes in the configured universe")

    distributions = raw["Dividends"].reindex(columns=symbols).to_numpy(dtype=float)
    if "Capital Gains" in raw:
        capital_gains = raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)
        distributions = distributions + capital_gains.to_numpy(dtype=float)
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Invalid cash distributions in the configured universe")

    log_returns = np.full_like(closes, np.nan)
    log_returns[1:] = np.log((closes[1:] + distributions[1:]) / closes[:-1])
    return Market(dates, opens, closes, distributions, log_returns)


def graph_factor_covariance(history, model):
    centered = history - history.mean(axis=0)
    volatility = centered.std(axis=0, ddof=1)
    if (volatility <= 0).any() or not np.isfinite(volatility).all():
        raise ValueError("A signal window has a missing or constant return series")

    standardized = centered / volatility
    degrees_of_freedom = len(history) - 1
    correlation = standardized.T @ standardized / degrees_of_freedom
    affinity = np.exp((np.clip(correlation, -1.0, 1.0) - 1.0) / model.affinity_bandwidth)
    np.fill_diagonal(affinity, 0.0)
    inverse_root = 1.0 / np.sqrt(affinity.sum(axis=1))
    laplacian = np.eye(len(volatility)) - affinity * np.outer(inverse_root, inverse_root)
    eigenvalues, modes = np.linalg.eigh(laplacian)
    selected = eigenvalues <= eigenvalues[model.n_modes - 1] + 1e-10

    factor_returns = standardized @ modes[:, selected]
    loadings = np.linalg.lstsq(factor_returns, centered, rcond=None)[0]
    fitted = factor_returns @ loadings
    residual = centered - fitted
    factor_covariance = fitted.T @ fitted / degrees_of_freedom
    return factor_covariance + np.diag(np.square(residual).sum(axis=0) / degrees_of_freedom)


def minimum_variance_weights(covariance, max_weight):
    n_assets = len(covariance)
    scaled = covariance / np.diag(covariance).mean()
    initial = np.full(n_assets, 1.0 / n_assets)
    result = minimize(
        lambda weights: 0.5 * float(weights @ scaled @ weights),
        initial,
        jac=lambda weights: scaled @ weights,
        bounds=[(0.0, max_weight)] * n_assets,
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        },
        method="SLSQP",
        options={"ftol": 1e-11, "maxiter": 100},
    )
    weights = result.x
    if (not result.success or abs(weights.sum() - 1.0) > 1e-9
            or weights.min() < 0.0 or weights.max() > max_weight + 1e-9):
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    return weights / weights.sum()


def monthly_targets(market, n_assets, first, model, lag):
    """Map fill-session indexes to weights formed at prior month-end closes."""
    months = market.dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    for month_start in month_starts:
        signal_session = month_start - 1
        fill_session = signal_session + lag
        if first <= fill_session < len(months):
            left = signal_session + 1 - model.lookback_sessions
            if left < 1:
                raise ValueError("Extend data_start to provide a complete first signal window")
            history = market.log_returns[left:signal_session + 1, :n_assets]
            covariance = graph_factor_covariance(history, model)
            targets[fill_session] = minimum_variance_weights(covariance, model.max_weight)
    return targets


def rebalance_at_open(open_values, cash, weights, friction):
    opening_value = float(open_values.sum()) + cash

    def spending_error(target_fraction):
        targets = target_fraction * opening_value * weights
        traded = np.abs(targets - open_values).sum()
        return target_fraction + friction * traded / opening_value - 1.0

    # The final target plus friction on both sides uses the opening value.
    target_value = opening_value * brentq(spending_error, 0.0, 1.0, xtol=1e-14)
    change = target_value * weights - open_values
    sales = np.maximum(-change, 0.0)
    buy = np.maximum(change, 0.0)
    available = cash + float(sales.sum()) * (1.0 - friction)
    expected_spend = float(buy.sum()) * (1.0 + friction)
    if expected_spend > available:
        buy *= np.nextafter(available / expected_spend, 0.0)
    cash = max(0.0, available - float(buy.sum()) * (1.0 + friction))
    traded = buy + sales
    return open_values - sales + buy, cash, traded


def simulate(market, n_assets, first, model, execution):
    targets = monthly_targets(market, n_assets, first, model, execution.signal_lag_sessions)
    positions = np.zeros(n_assets)
    cash = 1.0
    previous_value = cash
    payment_queue = deque([0.0] * execution.distribution_lag_sessions)
    daily_results = []

    for session in range(first, len(market.dates)):
        opening_prices = market.opens[session, :n_assets]
        previous_positions = positions
        cash += payment_queue.popleft()
        turnover = 0.0
        trades = 0
        if session in targets:
            open_values = positions * opening_prices
            opening_value = open_values.sum() + cash + sum(payment_queue)
            new_values, cash, traded = rebalance_at_open(
                open_values, cash, targets[session], execution.friction,
            )
            positions = new_values / opening_prices
            turnover = float(traded.sum() / opening_value)
            trades = int(np.count_nonzero(traded > 1e-10 * opening_value))

        distribution = float(previous_positions @ market.distributions[session, :n_assets])
        payment_queue.append(distribution)
        value = float(positions @ market.closes[session, :n_assets]) + cash + sum(payment_queue)
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

    return pd.DataFrame(daily_results, index=market.dates[first:],
                        columns=["return", "turnover", "trades"])


def benchmark_results(market, column, first, friction):
    daily_returns = np.expm1(market.log_returns[first:, column])
    entry = 1.0 / (1.0 + friction)
    daily_returns[0] = entry * market.closes[first, column] / market.opens[first, column] - 1.0
    daily_results = pd.DataFrame({"return": daily_returns, "turnover": 0.0, "trades": 0},
                                 index=market.dates[first:])
    daily_results.iloc[0, 1:] = (entry, 1)
    return daily_results


def annualized_sharpe(daily_returns):
    daily_volatility = daily_returns.std(ddof=1)
    if daily_volatility <= 0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * daily_returns.mean() / daily_volatility)


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period must contain at least two observations")
    excess_returns = returns - risk_free_returns.loc[daily_results.index].to_numpy()
    value_path = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(value_path[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(excess_returns),
        "max_drawdown": float((value_path / np.maximum.accumulate(value_path) - 1.0).min()),
        "total_return": float(value_path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, oos_start):
    before_split = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[before_split], risk_free_returns),
        "oos": metrics(daily_results.loc[~before_split], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start, backtest_start, oos_start, end = (
        pd.Timestamp(config["dates"][key])
        for key in ("data_start", "backtest_start", "oos_start", "end")
    )
    sectors = config["universe"]
    benchmark = config["benchmark"]
    symbols = sectors + [benchmark, config["risk_free"]]
    n_assets = len(sectors)
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robustness = config["robustness"]
    multiplier = robustness["higher_cost_multiplier"]
    variants = [
        (f"lookback={value}", replace(model, lookback_sessions=value), execution)
        for value in robustness["lookback_sessions"]
    ]
    variants.extend(
        (f"modes={value}", replace(model, n_modes=value), execution)
        for value in robustness["n_modes"]
    )
    higher_cost = replace(
        execution, commission_bps=execution.commission_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )
    variants.append((f"costs={multiplier}x", model, higher_cost))
    if (not data_start < backtest_start < oos_start <= end or len(set(symbols)) != len(symbols)
            or any(not symbol.isascii() or not symbol.isalpha() for symbol in symbols)
            or n_assets < 2 or not 1 / n_assets <= model.max_weight <= 1.0
            or model.affinity_bandwidth < 0.01 or execution.signal_lag_sessions < 1
            or execution.distribution_lag_sessions < 1 or multiplier <= 1):
        raise ValueError("Invalid dates, universe, graph, or lag parameters")
    for _, case_model, case_execution in [("default", model, execution), *variants]:
        if (not 1 <= case_model.n_modes < n_assets
                or case_model.lookback_sessions <= n_assets
                or min(case_execution.commission_bps, case_execution.slippage_bps) < 0
                or not 0 <= case_execution.friction < 1):
            raise ValueError("Invalid model window, mode count, or execution costs")

    raw, fetched_at = fetch_raw_prices(symbols, data_start, end)
    market = prepare_market(raw, symbols, data_start, end)
    first = int(market.dates.searchsorted(backtest_start))
    split = int(market.dates.searchsorted(oos_start))
    if not 1 <= first <= split - 2 or len(market.dates) - split < 2:
        raise ValueError("Invalid evaluation dates after matching observed sessions")
    risk_free_returns = pd.Series(np.expm1(market.log_returns[:, -1]), index=market.dates)

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS: IS only; each variant changes one default choice")
    is_market = market.through(split)
    for label, case_model, case_execution in variants:
        trial = simulate(is_market, n_assets, first, case_model, case_execution)
        print_metrics(f"IS {label}", metrics(trial, risk_free_returns.iloc[:split]))

    daily_results = simulate(market, n_assets, first, model, execution)
    report = period_metrics(daily_results, risk_free_returns, oos_start)
    if report["full"]["n_trades"] <= 0:
        raise RuntimeError("The default strategy generated no fills")

    benchmark_daily = benchmark_results(market, n_assets, first, execution.friction)
    benchmark_report = period_metrics(benchmark_daily, risk_free_returns, oos_start)
    for period in report:
        print_metrics(period.upper(), report[period])
        print_metrics(f"BENCHMARK {benchmark} {period.upper()}", benchmark_report[period])
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("已回测")
    print_metrics("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(),
                       daily_results.index[-1].date().isoformat()],
        **report,
        "benchmark": benchmark_report["full"],
    })


if __name__ == "__main__":
    main()

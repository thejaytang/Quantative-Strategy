"""Monthly ETF minimum variance using clustered factor residuals.

Paper: Lucija Žignić, Stjepan Begušić and Zvonko Kostanjčar (2024),
Block-diagonal idiosyncratic covariance estimation in high-dimensional factor
models for financial time series. https://arxiv.org/abs/2407.03781
arXiv non-exclusive distribution license, https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Open-source references, consulted without copying code:
covFactorModel (GPL-3), https://github.com/dppalomar/covFactorModel
https://raw.githubusercontent.com/dppalomar/covFactorModel/master/R/factorModel.R
https://raw.githubusercontent.com/dppalomar/covFactorModel/master/R/covFactorModel.R
POET (GPL-2), https://cran.r-project.org/package=POET
https://cran.rstudio.org/web/packages/POET/refman/POET.html
PyPortfolioOpt (MIT), https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt
QuantConnect discussion (no explicit code license found, read only),
https://www.quantconnect.com/forum/discussion/7330
scikit-learn LedoitWolf (BSD-3-Clause),
https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html
Data source: Yahoo Finance, https://finance.yahoo.com, via yfinance (Apache-2.0),
https://github.com/ranaroussi/yfinance
Yahoo Finance adjustment methodology: https://help.yahoo.com/kb/SLN28256.html
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import minimize
from sklearn.covariance import ledoit_wolf
from threadpoolctl import threadpool_limits
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted OHLC (yfinance auto_adjust=False), "
    "explicit ex-date distributions"
)


@dataclass(frozen=True)
class Specification:
    lookback: int
    factor_count: int
    cluster_cutoff: float | None
    max_weight: float
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class MarketData:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    risk_free: np.ndarray

    def through(self, end):
        stop = self.dates.searchsorted(end, side="right")
        return MarketData(
            self.dates[:stop], self.opens[:stop], self.closes[:stop],
            self.distributions[:stop], self.returns[:stop], self.risk_free[:stop],
        )


# --- DATA FETCH (network) ---
def fetch_market_table(symbols, start, end):
    """Return the unfiltered yfinance table and its original fetch time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = json.dumps([symbols, start, end]).encode("utf-8")
    digest = sha256(cache_key).hexdigest()[:16]
    path = cache_dir / f"yahoo_daily_{digest}.csv"

    if not path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            table = yf.download(
                symbols, start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, ignore_tz=True, threads=6,
                progress=False, timeout=10,
            )
            if table is None or table.empty or "Close" not in table.columns:
                raise RuntimeError("Yahoo Finance returned no daily price table")
            close = table["Close"].reindex(columns=symbols)
            first_limit = pd.Timestamp(start) + pd.Timedelta(days=7)
            last_limit = pd.Timestamp(end) - pd.Timedelta(days=7)
            incomplete = [
                symbol for symbol in symbols
                if close[symbol].first_valid_index() is None
                or close[symbol].first_valid_index() > first_limit
                or close[symbol].last_valid_index() < last_limit
            ]
            if incomplete:
                raise RuntimeError(f"Incomplete Yahoo Finance histories: {', '.join(incomplete)}")

            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
            staged = Path(scratch) / path.name
            staged.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
            staged.replace(path)

    with path.open(encoding="utf-8", newline="") as source:
        prefix = "# fetched_at="
        header = source.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        fetched_at = header.removeprefix(prefix)
        datetime.fromisoformat(fetched_at)
        raw_table = pd.read_csv(source, header=[0, 1], index_col=0)
    return raw_table, fetched_at
# --- END DATA FETCH ---


def prepare_market_data(raw_table, universe, risk_free_ticker):
    symbols = [*universe, risk_free_ticker]
    table = raw_table.copy()
    table.index = pd.DatetimeIndex(pd.to_datetime(table.index)).normalize()
    if table.index.has_duplicates or not table.index.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing daily price dates")

    opens = table["Open"].reindex(columns=symbols)
    closes = table["Close"].reindex(columns=symbols)
    if any(not np.isfinite(column.to_numpy()).all() or (column <= 0).any().any()
           for column in (opens, closes)):
        raise ValueError("The configured ETFs must have positive open and close prices on every session")

    distributions = table["Dividends"].reindex(columns=symbols)
    if "Capital Gains" in table.columns:
        capital_gains = table["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        distributions = distributions + capital_gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Missing or invalid distribution data")

    total_returns = (closes + distributions) / closes.shift(1) - 1.0
    return MarketData(
        dates=table.index,
        opens=opens[universe].to_numpy(),
        closes=closes[universe].to_numpy(),
        distributions=distributions[universe].to_numpy(),
        returns=total_returns[universe].to_numpy(),
        risk_free=total_returns[risk_free_ticker].to_numpy(),
    )


def residual_clusters(residuals, cutoff):
    n_days, n_assets = residuals.shape
    row, col = np.triu_indices(n_assets, k=1)
    covariances = (residuals.T @ residuals / n_days)[row, col]
    squared = residuals ** 2
    product_variances = (squared.T @ squared / n_days)[row, col] - covariances ** 2
    noise = np.sqrt(np.maximum(product_variances, 0.0) * np.log(n_assets) / n_days)
    distances = np.divide(
        noise, np.abs(covariances), out=np.full_like(noise, 1e12),
        where=np.abs(covariances) > 0.0,
    )
    tree = linkage(distances, method="average")
    return fcluster(tree, t=cutoff, criterion="distance")


def estimate_covariance(window_returns, spec):
    centered = window_returns - window_returns.mean(axis=0)
    n_days, n_assets = centered.shape
    sample = centered.T @ centered / (n_days - 1)
    eigenvalues, eigenvectors = np.linalg.eigh(sample)
    factors = eigenvectors[:, -spec.factor_count:]
    common = (factors * eigenvalues[-spec.factor_count:]) @ factors.T
    residuals = centered - (centered @ factors) @ factors.T

    cutoff = spec.cluster_cutoff
    clusters = np.arange(n_assets) if cutoff is None else residual_clusters(residuals, cutoff)
    specific = np.zeros_like(common)
    for group in np.unique(clusters):
        members = np.flatnonzero(clusters == group)
        block = residuals[:, members]
        scale = np.maximum(block.std(axis=0, ddof=1), 1e-8)
        shrunk, _ = ledoit_wolf(block / scale, assume_centered=True)
        specific[np.ix_(members, members)] = (
            shrunk * np.outer(scale, scale) * n_days / (n_days - 1)
        )

    return common + specific + np.eye(n_assets) * 1e-10


def minimum_variance_weights(covariance, max_weight):
    n_assets = len(covariance)
    equal = np.full(n_assets, 1 / n_assets)
    scaled = covariance / np.mean(np.diag(covariance))
    result = minimize(
        lambda weights: weights @ scaled @ weights,
        equal,
        jac=lambda weights: 2 * (scaled @ weights),
        bounds=[(0.0, max_weight)] * n_assets,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 300},
    )
    if not result.success or not np.isclose(result.x.sum(), 1.0, atol=1e-9, rtol=0.0):
        raise RuntimeError(f"Minimum variance solve failed: {result.message}")
    return np.clip(result.x, 0.0, max_weight)


def rebalance(positions, cash, prices, weights, friction):
    """Size with opening quotes and fund purchases from sales and available cash."""
    open_values = positions * prices
    opening_value = open_values.sum() + cash
    changes = opening_value * weights - open_values
    changes[np.abs(changes) < opening_value * 1e-10] = 0.0
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    cash += sells.sum() * (1.0 - friction)
    buy_requirement = buys.sum() * (1.0 + friction)
    if buy_requirement > cash:
        buys *= cash / buy_requirement
    cash -= buys.sum() * (1.0 + friction)
    if cash < -opening_value * 1e-12:
        raise RuntimeError("Insufficient cash after rebalancing")
    positions = (open_values - sells + buys) / prices
    trade_amounts = sells + buys
    turnover = trade_amounts.sum() / opening_value
    return positions, max(cash, 0.0), turnover, int(np.count_nonzero(trade_amounts))


def backtest(market, start, lag, spec, equal_weight=False):
    dates = market.dates
    first_session = dates.searchsorted(start)
    n_assets = market.opens.shape[1]
    positions = np.zeros(n_assets)
    cash = previous_value = 1.0
    pending = {}
    rows = []

    for session in range(first_session, len(dates)):
        ex_date_cash = positions @ market.distributions[session]
        turnover = 0.0
        trades = 0
        if session in pending:
            positions, cash, turnover, trades = rebalance(
                positions, cash, market.opens[session], pending.pop(session), spec.friction,
            )

        cash += ex_date_cash
        closing_value = positions @ market.closes[session] + cash
        rows.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value

        if dates[session].month != dates[session - 1].month:
            left = session - spec.lookback + 1
            if left < 1:
                raise ValueError("Insufficient warm-up data before the first signal")
            if equal_weight:
                weights = np.full(n_assets, 1 / n_assets)
            else:
                window = market.returns[left:session + 1]
                weights = minimum_variance_weights(estimate_covariance(window, spec), spec.max_weight)
            pending[session + lag] = weights

    daily_results = pd.DataFrame(rows, columns=["return", "turnover", "trades"], index=dates[first_session:])
    daily_results["risk_free"] = market.risk_free[first_session:]
    return daily_results


def summarize(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["risk_free"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1.0 + returns)))
    years = len(returns) / SESSIONS_PER_YEAR
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    return {
        "cagr": growth[-1] ** (1.0 / years) - 1.0,
        "ann_vol": std * annualization,
        "sharpe": returns.mean() / std * annualization if std > 0 else None,
        "sharpe_excess": excess.mean() / excess_std * annualization if excess_std > 0 else None,
        "max_drawdown": (growth / np.maximum.accumulate(growth) - 1.0).min(),
        "total_return": growth[-1] - 1.0,
        "turnover": daily_results["turnover"].sum() / years,
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, is_end):
    return {
        "is": summarize(daily_results.loc[:is_end]),
        "oos": summarize(daily_results.loc[daily_results.index > is_end]),
        "full": summarize(daily_results),
    }


def run_robustness(market_is, start, lag, spec, settings):
    alternatives = [
        (f"lookback_{days}", replace(spec, lookback=days)) for days in settings["lookbacks"]
    ]
    alternatives.extend(
        (f"cluster_cutoff_{cutoff}", replace(spec, cluster_cutoff=cutoff))
        for cutoff in settings["cluster_cutoffs"]
    )
    multiplier = settings["cost_multiplier"]
    alternatives.extend([
        ("diagonal_residuals", replace(spec, cluster_cutoff=None)),
        (f"friction_x{multiplier:g}", replace(
            spec, cost_bps=spec.cost_bps * multiplier, slippage_bps=spec.slippage_bps * multiplier,
        )),
    ])

    print("ROBUSTNESS (IS only)")
    for label, alternative in alternatives:
        metrics = summarize(backtest(market_is, start, lag, alternative))
        print(f"  {label} {json.dumps(metrics, allow_nan=False)}")
    return len(alternatives)


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)

    start = pd.Timestamp(config["backtest_start"])
    is_end = pd.Timestamp(config["is_end"])
    end = pd.Timestamp(config["end"])
    lag = config["lag_sessions"]
    universe = config["universe"]
    risk_free = config["risk_free_ticker"]
    spec = Specification(
        config["lookback"], config["factor_count"], config["cluster_cutoff"],
        config["max_weight"], config["cost_bps"], config["slippage_bps"],
    )
    if not pd.Timestamp(config["data_start"]) < start < is_end < end:
        raise ValueError("Expected data_start < backtest_start < is_end < end")
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Execution lag must be at least one session")
    if len(set(universe + [risk_free])) != len(universe) + 1:
        raise ValueError("ETF symbols and cash proxy must be distinct")
    if not 0 < spec.factor_count < len(universe) or not spec.factor_count < spec.lookback:
        raise ValueError("Factor count must be below window length and universe size")
    if not 1 / len(universe) <= spec.max_weight <= 1 or spec.cluster_cutoff <= 0:
        raise ValueError("Invalid weight cap or cluster cutoff")
    if min(spec.cost_bps, spec.slippage_bps) < 0 or not 0 <= spec.friction < 1:
        raise ValueError("Invalid cost or slippage")

    exclusive_end = (end + pd.Timedelta(days=1)).date().isoformat()
    raw_table, fetched_at = fetch_market_table([*universe, risk_free], config["data_start"], exclusive_end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    market = prepare_market_data(raw_table, universe, risk_free).through(end)

    trials = run_robustness(market.through(is_end), start, lag, spec, config["robustness"])
    daily_results = backtest(market, start, lag, spec)
    benchmark_results = backtest(market, start, lag, spec, equal_weight=True)
    official = period_metrics(daily_results, is_end)
    benchmark = period_metrics(benchmark_results, is_end)
    if any(official[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("Expected investment activity in both reporting periods")

    print(f"PARAM_COMBOS_TRIED: {1 + trials}")
    for period, metrics in official.items():
        print(f"{period.upper()}: {json.dumps(metrics, allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} (equal-weight ETF basket): "
              f"{json.dumps(benchmark[period], allow_nan=False)}")
    print("LOOK_AHEAD_CHECK: close lag; open sizing; ex-date cash after fills; "
          "split-normalized units; IS-only variants")
    print("已回测 · 待审")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **official,
        "benchmark": benchmark["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        with threadpool_limits(limits=1, user_api="blas"):
            main()
    finally:
        signal.alarm(0)

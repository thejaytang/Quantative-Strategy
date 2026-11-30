"""Rolling sample-average mean-CVaR allocation across US-listed ETFs.

Data source: Yahoo Finance (finance.yahoo.com via yfinance).
Paper: Lelong, Maume-Deschamps and Thevenot (2024), arXiv non-exclusive distribution license.
https://arxiv.org/abs/2410.10239
https://arxiv.org/pdf/2410.10239
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Method cross-checks, with independent strategy code:
PyPortfolioOpt (MIT):
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_cvar.py
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Riskfolio-Lib (BSD-3-Clause):
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
QuantConnect forum discussion (no standalone code license stated, read only):
https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/p1
"""

import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy import sparse
from scipy.optimize import brentq, linprog


SESSIONS_PER_YEAR = 252
TOLERANCE = 1e-8
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized OHLC, "
    "ex-date distributions added explicitly"
)


@dataclass(frozen=True)
class Model:
    lookback: int
    confidence: float
    cvar_limit: float
    max_weight: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if (not isinstance(self.lookback, int) or self.lookback < 2
                or not 0 < self.confidence < 1 or not 0 < self.cvar_limit < 1
                or not 0 < self.max_weight <= 1):
            raise ValueError("Invalid lookback, confidence, CVaR limit or weight cap")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps
                and self.cost_bps + self.slippage_bps < 10_000):
            raise ValueError("Invalid cost or slippage")


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])

    def total_returns(self):
        return (self.closes + self.distributions) / self.closes.shift(1) - 1


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    """Return the full yfinance daily table and its download timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    tickers = sorted(tickers)
    tickers_key = "-".join(tickers)
    cache_path = cache_dir / f"yahoo_{tickers_key}_{start.date()}_{end.date()}.csv"
    if cache_path.exists():
        return read_snapshot(cache_path)

    import yfinance as yf

    # Keep the library's transient timezone/cookie state in the same sandbox.
    with TemporaryDirectory(dir=cache_dir) as temporary:
        yf.set_tz_cache_location(temporary)
        raw = yf.download(
            tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
            interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True,
            rounding=False, ignore_tz=True, progress=False, threads=3, timeout=12,
            group_by="column", multi_level_index=True,
        )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if raw is None or raw.empty or raw.index[0] != start or raw.index[-1] != end:
            raise RuntimeError("Yahoo daily bars do not cover the configured start and end")
        for field in ("Open", "Close", "Dividends", "Stock Splits"):
            if raw.reindex(columns=[(field, ticker) for ticker in tickers]).isna().any().any():
                raise RuntimeError(f"Yahoo returned incomplete {field} data")

        # Yahoo returns JSON through the library. Preserve the unmodified table as CSV.
        staged = Path(temporary) / "raw.csv"
        staged.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode())
        staged.replace(cache_path)
    return read_snapshot(cache_path)


def read_snapshot(path):
    with path.open(encoding="utf-8") as snapshot:
        prefix, _, fetched_at = snapshot.readline().strip().partition("=")
        if prefix != "# fetched_at" or datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError(f"Missing timezone-aware fetch time in {path}")
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, tickers, start, end):
    dates = raw.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.hasnans or dates.has_duplicates
            or not dates.is_monotonic_increasing or dates.empty
            or dates[0] != start or dates[-1] != end):
        raise ValueError("Unexpected date index in Yahoo data")

    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    for frame in (opens, closes):
        if not np.isfinite(frame.to_numpy()).all() or (frame <= 0).any().any():
            raise ValueError("Yahoo data contains a missing or nonpositive open or close")

    # A ticker without capital-gain events may lack the entire optional field.
    gains = pd.DataFrame(0.0, index=dates, columns=tickers)
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=tickers, fill_value=0.0)
    distributions = raw["Dividends"].loc[:, tickers] + gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Unexpected ETF distribution data")
    return Market(opens, closes, distributions)


def solve_weights(scenarios, model):
    """Maximize historical mean return for a fixed empirical CVaR budget."""
    n, assets = scenarios.shape
    tail_mass = n * (1 - model.confidence)
    objective = np.r_[-scenarios.mean(axis=0), np.zeros(n + 1)]
    # Variables are ETF weights, a free loss threshold, and one excess per scenario.
    scenario_rows = sparse.hstack((-scenarios, -np.ones((n, 1)), -sparse.eye(n)))
    tail_row = np.r_[np.zeros(assets), 1.0, np.full(n, 1 / tail_mass)]
    budget_row = np.r_[np.ones(assets), np.zeros(n + 1)]
    solution = linprog(
        objective,
        A_ub=sparse.vstack((scenario_rows, tail_row, budget_row), format="csr"),
        b_ub=np.r_[np.zeros(n), model.cvar_limit, 1.0],
        bounds=[(0, model.max_weight)] * assets + [(None, None)] + [(0, None)] * n,
        method="highs", options={"time_limit": 5.0},
    )
    if not solution.success:
        raise RuntimeError(f"Mean-CVaR linear program failed: {solution.message}")

    weights = solution.x[:assets].clip(0, model.max_weight)
    if weights.sum() > 1 + TOLERANCE:
        raise RuntimeError("ETF target weights exceed the cash budget")
    weights /= max(1.0, weights.sum())
    # Check the empirical tail directly, including the fractional boundary scenario.
    losses = np.sort(-(scenarios @ weights))[::-1]
    threshold = losses[int(np.ceil(tail_mass)) - 1]
    cvar = threshold + np.maximum(losses - threshold, 0).sum() / tail_mass
    if cvar > model.cvar_limit + TOLERANCE:
        raise RuntimeError("ETF target weights exceed the CVaR limit")
    return weights, cvar


def fill_at_open(positions, cash, weights, rate):
    opening_value = positions.sum() + cash
    opening_weights = positions / opening_value

    def budget(post_cost_fraction):
        traded_fraction = np.abs(post_cost_fraction * weights - opening_weights).sum()
        return post_cost_fraction + rate * traded_fraction - 1

    # Solve for the post-cost value so fully invested targets remain affordable.
    post_cost_fraction = brentq(budget, 0.0, 1.0, xtol=1e-14)
    changes = opening_value * post_cost_fraction * weights - positions
    changes[np.abs(changes) < opening_value * 1e-12] = 0.0
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + (1 - rate) * sales.sum()
    spending = (1 + rate) * buys.sum()
    if spending > available:
        buys *= available / spending
        spending = available
    traded = buys + sales
    return (positions - sales + buys, available - spending,
            traded.sum() / opening_value, int(np.count_nonzero(traded)))


def simulate(market, tickers, start, lag, model, equal_weight=False):
    dates = market.closes.index
    opens = market.opens.loc[:, tickers].to_numpy()
    closes = market.closes.loc[:, tickers].to_numpy()
    distributions = market.distributions.loc[:, tickers].to_numpy()
    total_returns = market.total_returns().loc[:, tickers].to_numpy()
    first = dates.searchsorted(start)
    if first >= len(dates) or first < model.lookback + lag:
        raise ValueError("Backtest needs a sample and sufficient data before its first fill")

    positions = np.zeros(len(tickers))
    cash = 1.0
    previous_value = 1.0
    rate = (model.cost_bps + model.slippage_bps) / 10_000
    benchmark_weights = np.full(len(tickers), 1 / len(tickers))
    rows = []
    for i in range(first, len(dates)):
        previous_units = positions / closes[i - 1]
        positions = previous_units * opens[i]
        turnover, trades, target_cvar = 0.0, 0, np.nan

        if dates[i].month != dates[i - 1].month:
            if equal_weight:
                weights = benchmark_weights
            else:
                signal_end = i - lag + 1  # exclusive; the most recent row is i - lag
                scenarios = total_returns[signal_end - model.lookback:signal_end]
                weights, target_cvar = solve_weights(scenarios, model)
            positions, cash, turnover, trades = fill_at_open(positions, cash, weights, rate)

        positions *= closes[i] / opens[i]
        cash += previous_units @ distributions[i]
        current_value = positions.sum() + cash
        if cash < 0 or not np.isfinite(current_value) or current_value <= 0:
            raise RuntimeError(f"Invalid portfolio state on {dates[i].date()}")
        rows.append((current_value / previous_value - 1, turnover, trades,
                     cash / current_value, target_cvar))
        previous_value = current_value

    return pd.DataFrame(rows, index=dates[first:], columns=[
        "return", "turnover", "n_trades", "cash_weight", "target_cvar",
    ])


def metrics(daily_results, reference):
    daily = daily_results["return"].to_numpy()
    if len(daily) < 2:
        raise ValueError("Performance metrics require at least two sessions per period")
    values = np.r_[1.0, np.cumprod(1 + daily)]
    excess = daily - reference.loc[daily_results.index].to_numpy()

    def sharpe(returns):
        volatility = returns.std(ddof=1)
        return float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None

    annualizer = SESSIONS_PER_YEAR / len(daily)
    return {
        "cagr": float(values[-1] ** annualizer - 1),
        "ann_vol": float(daily.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(daily),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def by_period(daily_results, reference, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def diagnostics(daily_results, model):
    target_cvars = daily_results["target_cvar"].dropna()
    return {
        "mean_close_cash_weight": float(daily_results["cash_weight"].mean()),
        "risk_cap_binding_rebalances": int((target_cvars >= model.cvar_limit - TOLERANCE).sum()),
        "scheduled_rebalances": len(target_cvars),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    tickers = config["universe"]
    risk_free_proxy = config["risk_free_proxy"]
    symbols = [*tickers, risk_free_proxy]
    if (not tickers or risk_free_proxy != "BIL" or len(symbols) != len(set(symbols))
            or any(not re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols)):
        raise ValueError("Use distinct ETF tickers and BIL as the separate cash proxy")
    start_data, start, is_end, end = (pd.Timestamp(config[key]) for key in
                                     ("data_start", "backtest_start", "is_end", "data_end"))
    lag = config["signal_lag_sessions"]
    if not start_data < start <= is_end < end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Invalid sample boundaries or signal lag")

    official = Model(**config["model"])
    variants = {name: replace(official, **changes) for name, changes in config["robustness"].items()}
    raw, fetched_at = fetch_data(symbols, start_data, end)
    market = prepare_market(raw, symbols, start_data, end)
    reference = market.total_returns()[risk_free_proxy]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    print("ROBUSTNESS (IS only)")
    in_sample_market = market.through(is_end)
    in_sample_reference = reference.loc[:is_end]
    trials = 0
    for name, model in variants.items():
        daily_results = simulate(in_sample_market, tickers, start, lag, model)
        trials += 1
        result = metrics(daily_results, in_sample_reference) | diagnostics(daily_results, model)
        print(f"  {name} {json.dumps(result, allow_nan=False)}")

    daily_results = simulate(market, tickers, start, lag, official)
    trials += 1
    performance = by_period(daily_results, reference, is_end)
    if min(performance["is"]["n_trades"], performance["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Official run must have simulated fills in both periods")
    benchmark_results = simulate(market, tickers, start, lag, official, equal_weight=True)
    benchmark = {"name": "Same ETFs, monthly equal weight"}
    benchmark.update(by_period(benchmark_results, reference, is_end))

    data_range = f"{daily_results.index[0].date()} to {daily_results.index[-1].date()}"
    print(f"Data range: {data_range}")
    for name, performance_metrics in performance.items():
        print(f"{name.upper()}: {json.dumps(performance_metrics, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark, allow_nan=False)}")
    print(f"OFFICIAL_DIAGNOSTICS: {json.dumps(diagnostics(daily_results, official), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {"strategy": config["strategy"], "data_range": data_range,
              **performance, "benchmark": benchmark}
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

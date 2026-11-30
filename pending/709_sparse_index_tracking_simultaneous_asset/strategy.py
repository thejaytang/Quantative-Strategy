"""Research backtest for Yamagata and Ono's portfolio-sparse ETE formulation.

Paper: https://arxiv.org/abs/2309.10152
Research references, with no source code incorporated:
  GPL-3.0 sparseIndexTracking: https://github.com/dppalomar/sparseIndexTracking
  sparseIndexTracking source: https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R
  BSD-3-Clause skfolio: https://github.com/skfolio/skfolio
  skfolio BenchmarkTracker: https://skfolio.org/_modules/skfolio/optimization/convex/_benchmark_tracker.html
  Python comparison: https://github.com/n0xet3rnal/portfolio-replication
  Python comparison source: https://github.com/n0xet3rnal/portfolio-replication/blob/main/methods.py
  Research tutorial: https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
"""

import hashlib
import json
import signal
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    max_assets: int
    weight_cap_multiplier: float
    cost_bps: float
    slippage_bps: float

    def fill_multipliers(self):
        cost = self.cost_bps / 10_000
        slippage = self.slippage_bps / 10_000
        if not (0 <= cost < 1 and 0 <= slippage < 1):
            raise ValueError("Cost and slippage must be in [0, 10000) bps.")
        return (1 + slippage) * (1 + cost), (1 - slippage) * (1 - cost)


def download_quotes(config):
    tickers = [*config["universe"], config["benchmark"], config["cash_proxy"]]
    if len(set(tickers)) != len(tickers):
        raise ValueError("Universe, benchmark and cash proxy must be distinct.")
    start = pd.Timestamp(config["data_start"])
    end = pd.Timestamp(config["data_end"])
    columns = pd.MultiIndex.from_product([FIELDS, tickers], names=["Price", "Ticker"])
    cache_key = hashlib.sha256(repr((tickers, str(start), str(end), FIELDS)).encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_{cache_key}.csv"

    def check_quotes(quotes):
        if (
            quotes.empty or not quotes.index.is_monotonic_increasing or quotes.index.has_duplicates
            or not quotes.columns.equals(columns)
            or not start <= quotes.index[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= quotes.index[-1] <= end
        ):
            raise ValueError("Yahoo data do not cover the requested schema and dates.")
        if not np.isfinite(quotes.to_numpy()).all():
            missing = quotes.columns[quotes.isna().any()].tolist()
            raise ValueError(f"Incomplete Yahoo quote panel: {missing}")
        if (quotes[["Open", "Close"]] <= 0).any().any() or (quotes[list(FIELDS[2:])] < 0).any().any():
            raise ValueError("Yahoo data contain invalid prices or corporate actions.")

    CACHE.mkdir(exist_ok=True)
    if path.exists():
        with path.open(encoding="utf-8") as cached:
            fetched_at = cached.readline().strip()
            datetime.fromisoformat(fetched_at)
            quotes = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=[0])
        check_quotes(quotes)
        return quotes, fetched_at

    # Any downloader session files live only for this fetch.
    with TemporaryDirectory(dir=CACHE) as session_dir:
        yf.set_tz_cache_location(session_dir)
        for attempt in range(2):
            quotes = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, back_adjust=False,
                repair=False, keepna=True, ignore_tz=True, progress=False,
                threads=False, timeout=10,
            )
            if "Capital Gains" not in quotes.columns.get_level_values(0):
                for ticker in tickers:
                    quotes["Capital Gains", ticker] = 0.0
            quotes = quotes.reindex(columns=columns)
            try:
                check_quotes(quotes)
                break
            except ValueError:
                if attempt == 1:
                    raise

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE,
                            prefix=".quotes_", delete=False) as temporary:
        temp_path = Path(temporary.name)
        try:
            temporary.write(fetched_at + "\n")
            quotes.to_csv(temporary, index_label="Date")
            temporary.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)
    return quotes, fetched_at


def distribution_amounts(quotes):
    return quotes["Dividends"] + quotes["Capital Gains"]


def total_returns(quotes):
    closes = quotes["Close"]
    return (closes + distribution_amounts(quotes)) / closes.shift(1) - 1


def sparse_weights(asset_returns, benchmark_returns, supports, upper):
    # With sum(w) = 1, the ETE objective equals the second moment of active returns.
    active = 100 * (asset_returns - benchmark_returns[:, None])
    second_moment = active.T @ active / len(active)
    size = supports[0].size
    initial = np.full(size, 1 / size)
    ones = np.ones(size)
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: ones}
    best_weights = np.zeros(active.shape[1])
    best_loss = float("inf")

    # Every portfolio with at most K names is represented in a size-K subset.
    for support in supports:
        moment = second_moment[np.ix_(support, support)]

        def objective(weights):
            product = moment @ weights
            return weights @ product, 2 * product

        fit = minimize(objective, initial, jac=True, method="SLSQP",
                       bounds=[(0.0, upper)] * size, constraints=budget,
                       options={"ftol": 1e-12, "maxiter": 100})
        if not fit.success or not np.isfinite(fit.fun):
            raise RuntimeError(f"Subset optimization failed: {fit.message}")
        if fit.fun < best_loss:
            best_loss = fit.fun
            best_weights.fill(0)
            best_weights[support] = fit.x

    best_weights[best_weights < 1e-12] = 0
    best_weights /= best_weights.sum()
    if (not np.isclose(best_weights.sum(), 1.0) or best_weights.max() > upper + 1e-10
            or np.count_nonzero(best_weights) > size):
        raise RuntimeError("Sparse weights violate their constraints.")
    return best_weights


def execute_rebalance(positions, cash, opening_prices, weights, buy_multiplier, sell_multiplier):
    opening_values = positions * opening_prices
    opening_total = float(opening_values.sum() + cash)

    def cash_after(invested):
        change = invested * weights - opening_values
        sell_proceeds = np.maximum(-change, 0).sum() * sell_multiplier
        buy_spend = np.maximum(change, 0).sum() * buy_multiplier
        return float(cash + sell_proceeds - buy_spend)

    # Solve for the largest affordable target, preserving the target proportions.
    affordable, ceiling = 0.0, opening_total
    for _ in range(50):
        midpoint = (affordable + ceiling) / 2
        if cash_after(midpoint) >= 0:
            affordable = midpoint
        else:
            ceiling = midpoint

    remaining = cash_after(affordable)
    target_values = affordable * weights
    traded = np.abs(target_values - opening_values)
    trades = int(np.count_nonzero(traded > opening_total * 1e-12))
    if remaining < 0 or remaining > opening_total * 1e-12:
        raise RuntimeError("Rebalance cash differs from the self-financing target.")
    return target_values / opening_prices, remaining, traded.sum() / opening_total, trades


def simulate(quotes, config, spec):
    universe = config["universe"]
    dates = quotes.index
    start = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    lag = config["signal_lag_sessions"]
    size = spec.max_assets
    upper = min(1.0, spec.weight_cap_multiplier / size) if size > 0 else 0.0
    if not (1 <= size <= len(universe) and upper * size >= 1 and spec.lookback_sessions >= 2):
        raise ValueError("Infeasible cardinality, weight cap or lookback.")
    if lag < 1 or start < lag + spec.lookback_sessions or start >= len(dates):
        raise ValueError("Asset history must cover a full fit before the lagged opening fill.")

    period = dates.to_period(config["rebalance_frequency"])
    closing_rows = np.flatnonzero(period[1:] != period[:-1])
    fill_rows = {start, *(row + lag for row in closing_rows if row >= start and row + lag < len(dates))}
    supports = [np.array(support) for support in combinations(range(len(universe)), size)]
    buy_multiplier, sell_multiplier = spec.fill_multipliers()

    asset_returns = total_returns(quotes)
    benchmark_returns = asset_returns[config["benchmark"]].to_numpy()
    asset_returns = asset_returns[universe].to_numpy()
    opens = quotes["Open"][universe].to_numpy()
    closes = quotes["Close"][universe].to_numpy()
    distributions = distribution_amounts(quotes)[universe].to_numpy()
    delay_days = config["distribution_cash_delay_days"]
    if delay_days < 1:
        raise ValueError("Distributions cannot fund fills on the ex-date.")
    distribution_delay = pd.Timedelta(days=delay_days)

    positions = np.zeros(len(universe))
    cash = previous_value = float(config["initial_capital"])
    if not np.isfinite(cash) or cash <= 0:
        raise ValueError("Initial capital must be positive and finite.")
    distributions_due = deque()
    daily_results = []
    for row in range(start, len(dates)):
        date = dates[row]
        while distributions_due and distributions_due[0][0] <= date:
            cash += distributions_due.popleft()[1]

        # Ex-date entitlements belong to positions carried into the session.
        prior_positions = positions
        turnover, trades, signal_date = 0.0, 0, pd.NaT
        if row in fill_rows:
            signal_row = row - lag
            window = slice(signal_row - spec.lookback_sessions + 1, signal_row + 1)
            weights = sparse_weights(asset_returns[window], benchmark_returns[window], supports, upper)
            positions, cash, turnover, trades = execute_rebalance(
                positions, cash, opens[row], weights, buy_multiplier, sell_multiplier,
            )
            signal_date = dates[signal_row]

        earned = float(prior_positions @ distributions[row])
        if earned > 0:
            distributions_due.append((date + distribution_delay, earned))
        receivables = sum(amount for _, amount in distributions_due)
        value = float(positions @ closes[row] + cash + receivables)
        daily_results.append((value / previous_value - 1, turnover, trades, cash, signal_date))
        previous_value = value

    return pd.DataFrame(daily_results, index=dates[start:],
                        columns=["return", "turnover", "n_trades", "cash", "signal_date"])


def benchmark_path(quotes, dates, ticker, spec):
    buy_multiplier, _ = spec.fill_multipliers()
    benchmark = total_returns(quotes).loc[dates, ticker].to_frame(name="return")
    benchmark["turnover"] = 0.0
    benchmark["n_trades"] = 0
    first = dates[0]
    first_open = quotes.at[first, ("Open", ticker)]
    first_close = quotes.at[first, ("Close", ticker)]
    benchmark.loc[first] = (first_close / (first_open * buy_multiplier) - 1, 1 / buy_multiplier, 1)
    return benchmark


def summarize(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.loc[returns.index]
    growth = (1 + returns).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    years = len(returns) / SESSIONS_PER_YEAR
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(growth.iloc[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_periods(daily_results, is_end):
    return {"is": daily_results.loc[:is_end], "oos": daily_results.loc[daily_results.index > is_end],
            "full": daily_results}


def tracking_error(strategy_returns, benchmark_returns):
    return float((strategy_returns - benchmark_returns).std() * np.sqrt(SESSIONS_PER_YEAR))


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    default = Specification(**config["specification"])
    variants = {name: Specification(**(config["specification"] | override))
                for name, override in config["robustness"].items()}
    if len(set(variants.values()) | {default}) != 1 + len(variants):
        raise ValueError("Robustness specifications must be distinct.")
    quotes, fetched_at = download_quotes(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized Open/Close (auto_adjust=False); "
          "total returns with explicit ex-date cash distributions", flush=True)

    is_end = pd.Timestamp(config["is_end"])
    is_quotes = quotes.loc[:is_end]
    official_is = simulate(is_quotes, config, default)
    is_benchmark = benchmark_path(is_quotes, official_is.index, config["benchmark"], default)
    is_cash_returns = total_returns(is_quotes)[config["cash_proxy"]]
    print("ROBUSTNESS (IS only)")
    for label, spec in {"default": default, **variants}.items():
        daily = official_is if label == "default" else simulate(is_quotes, config, spec)
        metrics = summarize(daily, is_cash_returns)
        error = tracking_error(daily["return"], is_benchmark["return"])
        print(f"  {label}: {json.dumps({'tracking_error': error, **metrics}, allow_nan=False)}", flush=True)

    official = simulate(quotes, config, default)
    periods = split_periods(official, is_end)
    pd.testing.assert_frame_equal(periods["is"], official_is, check_exact=True)
    if any(len(periods[label]) < 2 or periods[label]["n_trades"].sum() <= 0 for label in ("is", "oos")):
        raise RuntimeError("Both IS and OOS need completed fills and at least two sessions.")
    fill_rows = official["signal_date"].dropna()
    lag = config["signal_lag_sessions"]
    if (official["cash"] < 0).any() or not np.all(
        quotes.index.get_indexer(fill_rows.index) - quotes.index.get_indexer(fill_rows) == lag
    ):
        raise RuntimeError("Signal-lag or cash check failed.")

    benchmark = benchmark_path(quotes, official.index, config["benchmark"], default)
    benchmark_periods = split_periods(benchmark, is_end)
    cash_returns = total_returns(quotes)[config["cash_proxy"]]
    results = {label: summarize(daily, cash_returns) for label, daily in periods.items()}
    benchmark_results = {label: summarize(daily, cash_returns) for label, daily in benchmark_periods.items()}
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "warmup_start": quotes.index[0].date().isoformat(),
            "start": official.index[0].date().isoformat(),
            "is_end": periods["is"].index[-1].date().isoformat(),
            "oos_start": periods["oos"].index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": config["benchmark"], **benchmark_results},
    }
    print(f"LOOK_AHEAD_CHECK: {len(fill_rows)} lagged open rebalances, after-close input, "
          "split-normalized quantities, exact IS-only prefix match, nonnegative cash")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        print(f"{label.upper()} BENCHMARK: {json.dumps(benchmark_results[label], allow_nan=False)}")
        error = tracking_error(periods[label]["return"], benchmark_periods[label]["return"])
        print(f"{label.upper()} TRACKING_ERROR: {error:.8f}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

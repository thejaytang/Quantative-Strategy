"""Rolling empirical CoCVaR risk budgeting for a fixed Dow stock universe.

Paper: Portfolio Optimization with Relative Tail Risk, Young Shin Kim (2023).
https://arxiv.org/abs/2303.12209 (arXiv perpetual non-exclusive distribution license)

Research references, with no code or datasets copied:
PyPortfolioOpt EfficientCVaR (MIT) https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
skfolio RiskBudgeting (BSD 3-Clause) https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py
https://github.com/skfolio/skfolio/blob/main/LICENSE
https://pypi.org/project/skfolio/

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance, daily bars and actions.
"""

import json
from dataclasses import dataclass
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import Bounds, LinearConstraint, minimize
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
from datetime import datetime, timezone
from hashlib import sha256
from tempfile import NamedTemporaryFile

import yfinance as yf
from curl_cffi.requests import Session
from curl_cffi.requests.exceptions import ConnectionError as TransportError


class YahooFinanceSession(Session):
    def request(self, method, url, **kwargs):
        allowed = (
            "https://finance.yahoo.com/",
            "https://query1.finance.yahoo.com/",
            "https://query2.finance.yahoo.com/",
        )
        if not url.startswith(allowed):
            raise TransportError("Only Yahoo Finance endpoints are allowed")
        kwargs["allow_redirects"] = False
        return super().request(method, url, **kwargs)


def fetch_prices(tickers, start, end):
    """Return the raw yfinance table and its UTC fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = sha256(f"daily-actions-v1|{start}|{end}|{','.join(tickers)}".encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{key}.csv"
    if not snapshot.exists():
        yf.set_tz_cache_location(str(cache_dir / "yfinance"))
        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with YahooFinanceSession(impersonate="chrome") as session:
            raw = yf.download(
                tickers, start=start, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, progress=False,
                threads=6, timeout=10, session=session, group_by="column",
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no rows")
        for field in ("Open", "Close", "Dividends"):
            if field not in raw or raw[field].reindex(columns=tickers).isna().any().any():
                raise RuntimeError(f"Yahoo Finance returned incomplete {field} data")
        if pd.Timestamp(end) not in raw.index:
            raise RuntimeError(f"Yahoo Finance did not return the requested end session {end}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".part", delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary.write(csv_bytes)
        Path(temporary.name).replace(snapshot)

    with snapshot.open(encoding="utf-8", newline="") as source:
        prefix = "# fetched_at="
        header = source.readline().strip()
        if not header.startswith(prefix):
            raise ValueError("Snapshot is missing its fetch timestamp")
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, header.removeprefix(prefix)


# --- END DATA FETCH ---

ANNUAL_SESSIONS = 252


@dataclass(frozen=True)
class DailyPrices:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    returns: pd.DataFrame


def prepare_prices(raw, tickers):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Expected unique session dates")
    raw = raw.sort_index()
    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    distributions = raw["Dividends"].loc[:, tickers].copy()
    if "Capital Gains" in raw:
        # Yahoo supplies this action only for instruments that support it.
        distributions += raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    for field in (opens, closes, distributions):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("Prices or distributions are missing or non-finite")
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("Open and close prices must be positive")
    returns = (closes + distributions).div(closes.shift()) - 1.0
    return DailyPrices(opens, closes, distributions, returns)


def distress_rows(benchmark_returns, market_tail):
    count = ceil(len(benchmark_returns) * market_tail)
    return np.argsort(benchmark_returns, kind="stable")[:count]


def risk_budget_weights(stress_returns, portfolio_tail):
    """Solve an empirical expected-shortfall risk budget in positive exposures."""
    # Percentage points improve conditioning without changing normalized weights.
    scenario_returns = 100.0 * stress_returns
    scenario_count, asset_count = scenario_returns.shape
    budget = np.full(asset_count, 1.0 / asset_count)
    mass = scenario_count * portfolio_tail
    if mass <= 1:
        raise ValueError("CoCVaR requires more than one scenario's worth of tail mass")

    # Variables are exposures, free loss threshold, and nonnegative excess losses.
    def objective(vector):
        tail_loss = vector[asset_count] + vector[asset_count + 1:].sum() / mass
        return tail_loss - budget @ np.log(vector[:asset_count])

    def gradient(vector):
        return np.r_[-budget / vector[:asset_count], 1.0, np.full(scenario_count, 1.0 / mass)]

    equal_losses = -(scenario_returns @ budget)
    threshold = np.quantile(equal_losses, 1.0 - portfolio_tail)
    initial = np.r_[budget, threshold, np.maximum(equal_losses - threshold, 0.0)]
    scenario_constraint = LinearConstraint(
        np.column_stack((scenario_returns, np.ones(scenario_count), np.eye(scenario_count))),
        lb=0.0, ub=np.inf,
    )
    result = minimize(
        objective, initial, jac=gradient, method="SLSQP", constraints=[scenario_constraint],
        bounds=Bounds(np.r_[np.full(asset_count, 1e-9), -np.inf, np.zeros(scenario_count)], np.inf),
        options={"ftol": 1e-11, "maxiter": 250},
    )
    exposures = result.x[:asset_count]
    tail_masses = result.multipliers
    losses = -(scenario_returns @ exposures)
    ordered = np.sort(losses)[::-1]
    whole = int(mass)
    expected_shortfall = (ordered[:whole].sum() + (mass - whole) * ordered[whole]) / mass
    contributions = exposures * (-scenario_returns.T @ tail_masses)
    budget_error = float(np.max(np.abs(contributions - budget)))
    # Check the dual tail distribution and stationarity independently of the exit flag.
    tolerance = 1e-5
    if (
        not np.isfinite(result.x).all() or not np.isfinite(tail_masses).all()
        or np.min(exposures) <= 0.0 or abs(tail_masses.sum() - 1.0) > tolerance
        or np.min(tail_masses) < -tolerance or np.max(tail_masses) > 1.0 / mass + tolerance
        or abs(tail_masses @ losses - expected_shortfall) > tolerance
        or budget_error > tolerance
    ):
        raise RuntimeError(
            f"CoCVaR solver certificate failed with budget residual {budget_error:.3g} "
            f"and solver status {result.message}"
        )
    return exposures / exposures.sum(), budget_error


def month_open_targets(prices, config):
    dates = prices.closes.index
    first_fill = dates.get_loc(config["backtest_start"])
    lag = config["signal_lag_sessions"]
    lookback = config["lookback_sessions"]
    if lag < 1 or first_fill - lag < lookback:
        raise ValueError("A positive signal lag and enough warm-up data are required")
    if dates[first_fill - lag] < pd.Timestamp(config["universe_as_of"]):
        raise ValueError("The first signal precedes the published stock universe")
    if not 0 < config["market_tail"] < 1 or not 0 < config["portfolio_tail"] < 1:
        raise ValueError("Tail fractions must lie between zero and one")

    months = dates.to_period("M")
    targets = {}
    largest_error = 0.0
    for fill_index in range(first_fill, len(dates)):
        if fill_index != first_fill and months[fill_index] == months[fill_index - 1]:
            continue
        signal_index = fill_index - lag
        window = prices.returns.iloc[signal_index - lookback + 1:signal_index + 1]
        stress_indices = distress_rows(window[config["benchmark"]].to_numpy(), config["market_tail"])
        scenarios = window[config["universe"]].to_numpy()[stress_indices]
        try:
            targets[dates[fill_index]], error = risk_budget_weights(scenarios, config["portfolio_tail"])
        except RuntimeError as exc:
            raise RuntimeError(f"Signal on {dates[signal_index].date()}: {exc}") from exc
        largest_error = max(largest_error, error)
    return targets, largest_error


def rebalance_at_open(positions, cash, opening, weights, fee_rate, slippage_rate):
    current = positions * opening
    value_before = cash + current.sum()
    combined_rate = fee_rate + slippage_rate

    # Allocate the post-cost value. The lower bracket always fits the open budget.
    low, high = 0.0, value_before
    for _ in range(52):
        middle = (low + high) / 2.0
        gross = np.abs(middle * weights - current).sum()
        if middle + combined_rate * gross <= value_before:
            low = middle
        else:
            high = middle

    desired = low * weights
    changes = desired - current
    gross = np.abs(changes).sum()
    cash_left = value_before - desired.sum() - fee_rate * gross - slippage_rate * gross
    tolerance = value_before * 1e-12
    if cash_left < -tolerance:
        raise RuntimeError("Open rebalance needs more cash than is available")
    trades = int(np.count_nonzero(np.abs(changes) > tolerance))
    return desired / opening, max(0.0, cash_left), gross / (2.0 * value_before), trades


def simulate(prices, tickers, targets, config):
    fee_rate = config["cost_bps"] / 10_000.0
    slippage_rate = config["slippage_bps"] / 10_000.0
    if min(fee_rate, slippage_rate) < 0 or fee_rate + slippage_rate >= 1:
        raise ValueError("Invalid execution costs")

    opens = prices.opens.loc[config["backtest_start"]:, tickers]
    closes = prices.closes.loc[opens.index, tickers].to_numpy()
    distributions = prices.distributions.loc[opens.index, tickers].to_numpy()
    positions = np.zeros(len(tickers))
    cash = previous_value = 1.0
    records = []
    for date, opening, closing, distributions_today in zip(
        opens.index, opens.to_numpy(), closes, distributions, strict=True,
    ):
        # Ex-date entitlements follow the prior close's positions and are credited at the close.
        distribution_today = positions @ distributions_today
        turnover = 0.0
        trades = 0
        if date in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, opening, targets[date], fee_rate, slippage_rate,
            )
        cash += distribution_today
        value = positions @ closing + cash
        if cash < 0 or value <= 0:
            raise RuntimeError(f"Invalid simulated value or cash on {date.date()}")
        records.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(records, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("A metrics period lacks usable daily returns")
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = ANNUAL_SESSIONS / len(returns)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** annualizer - 1.0),
        "ann_vol": float(volatility * np.sqrt(ANNUAL_SESSIONS)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(ANNUAL_SESSIONS)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(ANNUAL_SESSIONS)) if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, is_end, bill_returns):
    cutoff = pd.Timestamp(is_end)
    return {
        "is": metrics(daily_results.loc[:cutoff], bill_returns),
        "oos": metrics(daily_results.loc[daily_results.index > cutoff], bill_returns),
        "full": metrics(daily_results, bill_returns),
    }


def run_robustness(raw_is, tickers, config):
    print("ROBUSTNESS (IS only)")
    prices = prepare_prices(raw_is, tickers)
    bill_returns = prices.returns[config["risk_free_proxy"]]
    trials = 0
    for item in config["robustness"]:
        overrides = {key: value for key, value in item.items() if key != "label"}
        variant = {**config, **overrides}
        targets, _ = month_open_targets(prices, variant)
        results = simulate(prices, config["universe"], targets, variant)
        print(f"  {item['label']} {json.dumps(overrides)} {json.dumps(metrics(results, bill_returns))}")
        trials += 1
    return trials


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    tickers = [*config["universe"], config["benchmark"], config["risk_free_proxy"]]
    if len(tickers) != len(set(tickers)):
        raise ValueError("Duplicate symbols in configuration")
    raw, fetched_at = fetch_prices(tickers, config["data_start"], config["backtest_end"])
    raw = raw.sort_index().loc[config["data_start"]:config["backtest_end"]]
    if pd.Timestamp(config["backtest_end"]) not in raw.index:
        raise ValueError("Backtest end session is absent")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted open/close with explicit ex-date cash distributions")

    trials = run_robustness(raw.loc[:config["is_end"]], tickers, config)
    prices = prepare_prices(raw, tickers)
    targets, budget_error = month_open_targets(prices, config)
    daily_results = simulate(prices, config["universe"], targets, config)
    benchmark_targets = {daily_results.index[0]: np.ones(1)}
    benchmark = simulate(prices, [config["benchmark"]], benchmark_targets, config)
    bill_returns = prices.returns[config["risk_free_proxy"]]
    strategy_stats = period_metrics(daily_results, config["is_end"], bill_returns)
    benchmark_stats = period_metrics(benchmark, config["is_end"], bill_returns)
    if min(strategy_stats["is"]["n_trades"], strategy_stats["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Both strategy periods must contain simulated fills")

    print(f"PARAM_COMBOS_TRIED: {trials + 1}")
    print(f"MONTHLY_REBALANCES: {len(targets)}")
    print(f"MAX_RISK_BUDGET_RESIDUAL: {budget_error:.3g}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()} {json.dumps(strategy_stats[period])}")
        print(f"{config['benchmark']} {period.upper()} {json.dumps(benchmark_stats[period])}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": daily_results.loc[:config["is_end"]].index[-1].date().isoformat(),
            "warmup_start": raw.index[0].date().isoformat(),
        },
        **strategy_stats,
        "benchmark": benchmark_stats,
    }
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    # The monthly problems are small, so multithreaded BLAS adds overhead.
    with threadpool_limits(limits=1, user_api="blas"):
        main()

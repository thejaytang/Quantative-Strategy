"""Two-stage, cardinality-constrained enhanced index tracking on sector ETFs.

Paper: Meade, Valle and Beasley (2025), https://arxiv.org/abs/2503.18609
2025 paper text: https://arxiv.org/pdf/2503.18609v1
Author data archive (reference only): https://github.com/cristianoarbex/cardinalityPortfolioData
Method comparisons, with independent Python code:
https://github.com/dppalomar/sparseIndexTracking (GPL-3.0)
https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R
https://dppalomar.r-universe.dev/sparseIndexTracking/doc/SparseIndexTracking.html
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
https://pypi.org/project/skfolio/ (BSD-3-Clause)
https://skfolio.org/generated/skfolio.optimization.BenchmarkTracker.html
"""

import gzip
import hashlib
import json
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def read_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = [config[key] for key in ("data_start", "backtest_start", "is_end", "backtest_end")]
    if dates != sorted(set(dates)):
        raise ValueError("Expected data start, backtest start, IS end, and backtest end in order.")
    if config["lag_sessions"] < 1 or config["distribution_delay_days"] < 1:
        raise ValueError("Execution and cash distribution delays must be positive.")
    if not config["rebalance_months"] or not set(config["rebalance_months"]) <= set(range(1, 13)):
        raise ValueError("Rebalance months must be calendar months in 1–12.")
    if set(config["universe"]) & {config["benchmark"], config["risk_free_proxy"]}:
        raise ValueError("Keep the benchmark and risk-free proxy outside the candidate universe.")
    return config


def read_market_data(config):
    symbols = sorted([*config["universe"], config["benchmark"], config["risk_free_proxy"]])
    start = pd.Timestamp(config["data_start"])
    end = pd.Timestamp(config["backtest_end"])
    download_end = end + pd.Timedelta(days=1)
    identity = f"yfinance.actions.v1|{start.date()}|{end.date()}|{','.join(symbols)}"
    digest = hashlib.sha256(identity.encode()).hexdigest()[:16]
    path = CACHE / f"market_{digest}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            data = pd.read_csv(source, header=[0, 1], index_col=0)
        data.index = pd.to_datetime(data.index)
    else:
        CACHE.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=CACHE) as download_cache:
            yf.set_tz_cache_location(download_cache)
            data = yf.download(
                symbols, start=start.date().isoformat(), end=download_end.date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, progress=False, threads=4,
                timeout=12,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if data.empty or not data.index.is_unique or not data.index.is_monotonic_increasing:
        raise ValueError("Missing, duplicated, or unordered Yahoo Finance dates.")
    if data.index[0] > start + pd.Timedelta(days=5) or data.index[-1] != end:
        raise ValueError("Yahoo Finance did not cover the configured dates; use a session for backtest_end.")
    fields = data.columns.get_level_values(0)
    if not {"Open", "Close", "Dividends", "Stock Splits"} <= set(fields):
        raise ValueError("Yahoo Finance did not supply required prices and corporate actions.")
    opens = data["Open"].reindex(columns=symbols)
    closes = data["Close"].reindex(columns=symbols)
    if not (np.isfinite(opens) & np.isfinite(closes) & opens.gt(0) & closes.gt(0)).any().all():
        raise ValueError("Yahoo Finance did not return price coverage for every configured ticker.")
    reference_symbols = [config["benchmark"], config["risk_free_proxy"]]
    for prices in (opens[reference_symbols], closes[reference_symbols]):
        if not (np.isfinite(prices) & prices.gt(0)).all().all():
            raise ValueError("Missing benchmark or risk-free proxy prices on a data session.")

    distributions = data["Dividends"].reindex(columns=symbols).fillna(0.0)
    if "Capital Gains" in fields:
        distributions += data["Capital Gains"].reindex(columns=symbols).fillna(0.0)
    if not (np.isfinite(distributions) & distributions.ge(0)).all().all():
        raise ValueError("Invalid cash distribution in Yahoo Finance data.")

    if not path.exists():
        with NamedTemporaryFile(dir=CACHE, suffix=".gz", delete=False) as destination:
            temporary_path = Path(destination.name)
        try:
            with gzip.open(temporary_path, "wt", encoding="utf-8") as destination:
                destination.write(fetched_at + "\n")
                data.to_csv(destination)
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return opens, closes, distributions, fetched_at


def backward_eliminate(asset_returns, target_returns, cardinality):
    """Remove the smallest absolute OLS t-statistic and refit at each step."""
    selected = np.arange(asset_returns.shape[1])
    while len(selected) > cardinality:
        q, r = np.linalg.qr(asset_returns[:, selected], mode="reduced")
        if r.shape[0] != r.shape[1] or np.linalg.matrix_rank(r) != len(selected):
            raise ValueError("The backward OLS regression requires a full-rank estimation window.")
        beta = np.linalg.solve(r, q.T @ target_returns)
        # The residual standard deviation is shared by all coefficients in this fit.
        relative_errors = np.linalg.norm(np.linalg.solve(r, np.eye(len(selected))), axis=1)
        selected = np.delete(selected, np.argmin(np.abs(beta) / relative_errors))
    return selected


def optimize_tracking_weights(price_relatives, target_returns, penalty):
    """Fit a buy-and-hold value path to enhanced daily log returns."""
    n_assets = price_relatives.shape[1]

    def objective(weights):
        values = price_relatives @ weights
        errors = target_returns - np.diff(np.log(values))
        mean_error = errors.mean()
        value = 1e4 * (np.mean(errors ** 2) + penalty * mean_error ** 2)
        daily_gradient = np.diff(price_relatives / values[:, None], axis=0)
        gradient = -2e4 * ((errors + penalty * mean_error) @ daily_gradient) / len(errors)
        return value, gradient

    solution = minimize(
        objective, np.full(n_assets, 1.0 / n_assets), method="SLSQP", jac=True,
        bounds=[(0.0, 1.0)] * n_assets,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"maxiter": 200, "ftol": 1e-12},
    )
    if not solution.success or not np.isfinite(solution.x).all():
        raise RuntimeError(f"Tracking-weight optimizer failed: {solution.message}")
    weights = np.where(solution.x > 1e-10, solution.x, 0.0)
    if not np.isclose(weights.sum(), 1.0):
        raise RuntimeError("Tracking-weight optimizer returned an invalid budget.")
    return weights / weights.sum()


def allocation_schedule(log_returns, config):
    """Each key is a fill row, with its strictly earlier signal row and target."""
    dates = log_returns.index
    universe = list(config["universe"])
    launch_dates = pd.Series(config["universe"], dtype="datetime64[ns]")
    start = pd.Timestamp(config["backtest_start"])
    lookback = config["lookback_sessions"]
    cardinality = config["cardinality"]
    penalty = config["mean_error_penalty"]
    enhancement = config["annual_enhancement"]
    if not 1 <= cardinality < len(universe) or lookback <= len(universe):
        raise ValueError("Set a feasible cardinality and more return observations than candidates.")
    if not np.isfinite([penalty, enhancement]).all() or penalty < 0 or enhancement <= -1:
        raise ValueError("Invalid mean-error penalty or enhancement target.")
    drift = np.log1p(enhancement) / SESSIONS_PER_YEAR
    month_starts = np.flatnonzero(dates.to_period("M")[1:] != dates.to_period("M")[:-1]) + 1
    schedule = {}
    for new_month in month_starts:
        signal_row = new_month - 1
        fill_row = signal_row + config["lag_sessions"]
        if (dates[new_month].month not in config["rebalance_months"] or fill_row >= len(dates)
                or dates[fill_row] < start):
            continue
        signal_day = dates[signal_row]
        window = log_returns.iloc[max(1, signal_row - lookback + 1):signal_row + 1]
        if len(window) != lookback:
            raise ValueError(f"Insufficient pre-signal history on {signal_day.date()}.")
        base_day = dates[signal_row - lookback]
        sector_window = window[universe]
        eligible = (launch_dates.le(base_day) & np.isfinite(sector_window).all()).loc[universe]
        candidates = sector_window.columns[eligible]
        if len(candidates) < cardinality:
            raise ValueError(f"Too few eligible funds at the close of {signal_day.date()}.")

        asset_returns = sector_window[candidates].to_numpy()
        target = window[config["benchmark"]].to_numpy() + drift
        selected = backward_eliminate(asset_returns, target, cardinality)
        selected_returns = asset_returns[:, selected]
        price_relatives = np.vstack((np.ones(len(selected)), np.exp(selected_returns.cumsum(axis=0))))
        weights = optimize_tracking_weights(price_relatives, target, penalty)
        target_weights = pd.Series(0.0, index=universe)
        target_weights.loc[candidates[selected]] = weights
        schedule[fill_row] = (signal_row, target_weights.to_numpy())
    if not schedule:
        raise ValueError("The requested dates contain no scheduled fills.")
    return schedule


def execution_multipliers(config):
    commission = config["commission_bps"] / 10_000
    slippage = config["slippage_bps"] / 10_000
    if not 0 <= commission < 1 or not 0 <= slippage < 1:
        raise ValueError("Commission and slippage must be in [0, 10000) basis points.")
    return (1 + slippage) * (1 + commission), (1 - slippage) * (1 - commission)


def rebalance(shares, cash, opens, target_weights, buy_multiplier, sell_multiplier):
    needs_open = (shares > 0) | (target_weights > 0)
    if not (np.isfinite(opens[needs_open]) & (opens[needs_open] > 0)).all():
        raise ValueError("Missing execution price for an existing or targeted fund.")
    opens = np.where(needs_open, opens, 1.0)
    open_value = cash + shares @ opens

    def purchases_at(target_value):
        new_shares = target_value * target_weights / opens
        trade_amounts = (new_shares - shares) * opens
        buys = np.maximum(trade_amounts, 0.0).sum()
        sales = -np.minimum(trade_amounts, 0.0).sum()
        cash_left = cash + sales * sell_multiplier - buys * buy_multiplier
        return new_shares, cash_left, trade_amounts

    # Keep the lower endpoint feasible, including roundoff in the cash check.
    lower, upper = 0.0, open_value
    for _ in range(56):
        middle = (lower + upper) / 2
        if purchases_at(middle)[1] >= 0:
            lower = middle
        else:
            upper = middle
    shares, cash, trade_amounts = purchases_at(lower)
    turnover = np.abs(trade_amounts).sum() / open_value
    trade_count = np.count_nonzero(np.abs(trade_amounts) > open_value * 1e-10)
    return shares, cash, turnover, trade_count


def simulate(opens, closes, distributions, schedule, config):
    dates = closes.index
    assets = list(config["universe"])
    open_prices = opens[assets].to_numpy()
    close_prices = closes[assets].to_numpy()
    payouts = distributions[assets].to_numpy()
    delay = pd.Timedelta(days=config["distribution_delay_days"])
    buy_multiplier, sell_multiplier = execution_multipliers(config)
    first_fill = min(schedule)
    shares = np.zeros(len(assets))
    cash = 1.0
    prior_value = cash
    pending_distributions = deque()
    daily_rows = []
    for row in range(first_fill, len(dates)):
        day = dates[row]
        while pending_distributions and pending_distributions[0][0] <= day:
            cash += pending_distributions.popleft()[1]
        # Ex-date entitlement belongs to shares carried from the previous close.
        distribution = shares @ payouts[row]
        turnover = 0.0
        trade_count = 0
        if row in schedule:
            signal_row, target = schedule[row]
            if row - signal_row != config["lag_sessions"] or np.count_nonzero(target) > config["cardinality"]:
                raise RuntimeError("Execution timing or cardinality limit failed.")
            shares, cash, turnover, trade_count = rebalance(
                shares, cash, open_prices[row], target, buy_multiplier, sell_multiplier,
            )

        if distribution:
            pending_distributions.append((day + delay, distribution))
        invested = shares > 0
        marks = close_prices[row, invested]
        if not (np.isfinite(marks) & (marks > 0)).all():
            raise ValueError(f"Missing close for a fund in the portfolio on {day.date()}.")
        value = shares[invested] @ marks + cash + sum(amount for _, amount in pending_distributions)
        if cash < 0 or value <= 0 or not np.isfinite(value):
            raise RuntimeError(f"Invalid cash or total value on {day.date()}.")
        daily_rows.append((value / prior_value - 1, turnover, trade_count, cash))
        prior_value = value
    return pd.DataFrame(daily_rows, index=dates[first_fill:], columns=["return", "turnover", "trades", "cash"])


def reference_returns(opens, closes, daily_gross, dates, symbol):
    returns = daily_gross.loc[dates, symbol] - 1
    first = dates[0]
    returns.loc[first] = closes.loc[first, symbol] / opens.loc[first, symbol] - 1
    return returns


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    wealth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annual_factor = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    active = returns - risk_free.loc[returns.index]
    active_volatility = active.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annual_factor),
        "sharpe": float(returns.mean() / volatility * annual_factor) if volatility > 0 else None,
        "sharpe_excess": float(active.mean() / active_volatility * annual_factor) if active_volatility > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def summarize(daily_results, risk_free, spy_returns):
    raw_results = metrics(daily_results, risk_free)
    difference = daily_results["return"] - spy_returns.loc[daily_results.index]
    tracking = {
        "active_return_annualized": float(difference.mean() * SESSIONS_PER_YEAR),
        "tracking_rmse_annualized": float(np.sqrt(np.mean(difference ** 2) * SESSIONS_PER_YEAR)),
    }
    return raw_results, tracking


def main():
    config = read_config()
    opens, closes, distributions, fetched_at = read_market_data(config)
    daily_gross = (closes + distributions) / closes.shift(1)
    daily_gross = daily_gross.where(daily_gross.gt(0) & np.isfinite(daily_gross))
    log_returns = np.log(daily_gross)
    is_end = pd.Timestamp(config["is_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized prices and explicit ex-date distributions")

    opens_is = opens.loc[:is_end]
    closes_is = closes.loc[:is_end]
    distributions_is = distributions.loc[:is_end]
    log_returns_is = log_returns.loc[:is_end]
    daily_gross_is = daily_gross.loc[:is_end]
    is_schedule = allocation_schedule(log_returns_is, config)
    default_is = simulate(opens_is, closes_is, distributions_is, is_schedule, config)
    print("ROBUSTNESS (IS only)")
    count = 1
    for case in config["robustness"]:
        overrides = {key: value for key, value in case.items() if key != "name"}
        variant = {**config, **overrides}
        schedule = allocation_schedule(log_returns_is, variant)
        results = simulate(opens_is, closes_is, distributions_is, schedule, variant)
        risk_free = reference_returns(opens_is, closes_is, daily_gross_is, results.index, config["risk_free_proxy"])
        spy_returns = reference_returns(opens_is, closes_is, daily_gross_is, results.index, config["benchmark"])
        performance, tracking = summarize(results, risk_free, spy_returns)
        print(f"{case['name']}: {json.dumps({**performance, **tracking}, allow_nan=False)}")
        count += 1

    schedule = allocation_schedule(log_returns, config)
    full = simulate(opens, closes, distributions, schedule, config)
    sample_is = full.loc[:is_end]
    sample_oos = full.loc[full.index > is_end]
    pd.testing.assert_frame_equal(default_is, sample_is, check_exact=True)
    for period in (sample_is, sample_oos):
        if len(period) < 2 or period["trades"].sum() == 0:
            raise RuntimeError("Each sample must contain multiple sessions and at least one fill.")

    risk_free = reference_returns(opens, closes, daily_gross, full.index, config["risk_free_proxy"])
    spy_returns = reference_returns(opens, closes, daily_gross, full.index, config["benchmark"])
    benchmark = pd.DataFrame({"return": spy_returns, "turnover": 0.0, "trades": 0})
    buy_multiplier, _ = execution_multipliers(config)
    benchmark.loc[full.index[0]] = [(1 + spy_returns.iloc[0]) / buy_multiplier - 1, 1 / buy_multiplier, 1]
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": full.index[0].date().isoformat(), "end": full.index[-1].date().isoformat()},
    }
    for label, period in (("is", sample_is), ("oos", sample_oos), ("full", full)):
        performance, tracking = summarize(period, risk_free, spy_returns)
        results[label] = performance
        print(f"{label.upper()}: {json.dumps({**performance, **tracking}, allow_nan=False)}")
    results["benchmark"] = metrics(benchmark, risk_free)
    print(f"BENCHMARK ({config['benchmark']}): {json.dumps(results['benchmark'], allow_nan=False)}")
    print(f"EXECUTION_CHECK: {len(schedule)} scheduled fills, minimum available cash {full['cash'].min():.12g}")
    print("LOOK_AHEAD_CHECK: signal lag enforced, ex-date recognition and delayed cash, independent IS replay matched")
    print(f"PARAM_COMBOS_TRIED: {count}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

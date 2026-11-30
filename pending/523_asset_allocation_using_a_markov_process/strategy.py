"""Walk-forward allocation from clustered monthly efficient frontiers."""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.optimize import brentq, nnls


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-8


def check_prices(prices, tickers, start, end):
    if prices.empty or prices.columns.tolist() != tickers:
        raise ValueError("Missing adjusted prices or unexpected ticker columns.")
    dates = prices.index
    if dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Adjusted prices must have unique, ascending session dates.")
    if not (start <= dates[0] <= start + pd.Timedelta(days=7) and
            end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("Adjusted prices do not cover the requested dates.")
    values = prices.to_numpy()
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("At least one ticker has missing or invalid adjusted closes.")


def adjusted_prices(tickers, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    request = json.dumps([tickers, start.date().isoformat(), end.date().isoformat()])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    cache_file = CACHE_DIR / f"adjusted_close_{key}.csv"
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip().removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
        check_prices(prices, tickers, start, end)
        return prices, fetched_at

    # Keep the public data snapshot and discard the downloader's session cache.
    with TemporaryDirectory(dir=CACHE_DIR, prefix="yfinance_") as client_cache:
        yf.set_tz_cache_location(client_cache)
        for attempt in range(2):
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=True, ignore_tz=True,
                progress=False, threads=False, timeout=12,
            )
            try:
                prices = raw["Close"].reindex(columns=tickers).rename_axis("Date")
                check_prices(prices, tickers, start, end)
            except (ValueError, KeyError, TypeError) as error:
                if attempt == 1:
                    raise RuntimeError("yfinance did not return a complete price panel.") from error
            else:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, encoding="utf-8", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            temp.write(f"# fetched_at={fetched_at}\n")
            prices.to_csv(temp)
            temp.close()
            temp_path.replace(cache_file)
        finally:
            temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def regularized_covariance(returns, shrinkage):
    covariance = np.cov(returns, rowvar=False, ddof=1)
    variances = np.diag(covariance)
    # A small diagonal floor also covers an ETF with flat closes in a state.
    diagonal = variances * shrinkage + max(variances.max() * 1e-10, 1e-16)
    return (1.0 - shrinkage) * covariance + np.diag(diagonal)


def frontier_features(returns, shrinkage):
    """Section 1.1's minimum-variance mean, volatility and frontier curvature."""
    covariance = regularized_covariance(returns, shrinkage)
    mean = returns.mean(axis=0)
    ones = np.ones(len(mean))
    precision_ones = np.linalg.solve(covariance, ones)
    a = ones @ precision_ones
    minimum_mean = mean @ precision_ones / a
    centered_mean = mean - minimum_mean
    # Centering avoids subtracting nearly equal terms in C - B² / A.
    curvature_sq = centered_mean @ np.linalg.solve(covariance, centered_mean)
    return np.array([minimum_mean, 1 / np.sqrt(a), np.sqrt(max(curvature_sq, 0.0))])


def tangency_weights(returns, cash, shrinkage):
    covariance = regularized_covariance(returns, shrinkage)
    excess = returns.mean(axis=0) - cash.mean()
    if excess.max() <= 0:
        # With all excess means nonpositive, the best long-only Sharpe is a vertex.
        weights = np.zeros(len(excess))
        weights[np.argmax(excess / np.sqrt(np.diag(covariance)))] = 1.0
        return weights

    # The positive Sharpe direction solves the nonnegative quadratic problem
    # min 0.5 * x' covariance x - excess' x. Then normalize to the simplex.
    chol = np.linalg.cholesky(covariance)
    direction, _ = nnls(chol.T, np.linalg.solve(chol, excess))
    return direction / direction.sum()


def markov_weights(features, risky_months, cash_months, states, shrinkage, pseudocount):
    scale = features.std(axis=0)
    standardized = (features - features.mean(axis=0)) / np.where(scale > 0, scale, 1.0)
    clusters = linkage(standardized, method="ward")
    labels = cut_tree(clusters, n_clusters=[states]).ravel()
    transitions = np.full((states, states), pseudocount)
    np.add.at(transitions, (labels[:-1], labels[1:]), 1.0)
    current_row = transitions[labels[-1]]
    probabilities = current_row / current_row.sum()

    pooled_risky = np.concatenate(risky_months)
    pooled_cash = np.concatenate(cash_months)
    daily_labels = np.repeat(labels, [len(month) for month in risky_months])
    state_weights = []
    for state in range(states):
        mask = daily_labels == state
        state_weights.append(tangency_weights(pooled_risky[mask], pooled_cash[mask], shrinkage))
    return probabilities @ np.array(state_weights)


def monthly_targets(returns, tickers, config, states):
    targets = {}
    risky_months, cash_months, features = [], [], []
    first_month = pd.Period(config["download_start"], freq="M") + 1
    start = pd.Timestamp(config["start"])
    shrinkage = config["covariance_shrinkage"]
    for month, block in returns.groupby(returns.index.to_period("M"), sort=True):
        if month < first_month:
            continue
        # The final partial month has no later session and produces no fill.
        close = block.index[-1]
        execution_row = returns.index.get_loc(close) + config["signal_lag_sessions"]
        if execution_row >= len(returns):
            break
        risky = block[tickers].to_numpy()
        if len(risky) <= len(tickers):
            raise ValueError(f"Insufficient daily returns to estimate the frontier for {month}.")
        risky_months.append(risky)
        cash_months.append(block[config["risk_free"]].to_numpy())
        features.append(frontier_features(risky, shrinkage))
        fill = returns.index[execution_row]
        if fill >= start and len(features) >= config["warmup_months"]:
            targets[fill] = markov_weights(
                np.array(features), risky_months, cash_months, states,
                shrinkage, config["transition_pseudocount"],
            )
    if not targets:
        raise ValueError("No eligible rebalances after warm-up and execution lag.")
    return targets


def simulate(returns, targets, cost_bps, slippage_bps):
    rate = (cost_bps + slippage_bps) / 10_000.0
    weights = np.zeros(returns.shape[1])
    rows = []
    for date, daily in zip(returns.index, returns.to_numpy()):
        grown = weights * (1.0 + daily)
        gross_growth = 1.0 + weights @ daily
        drifted = grown / gross_growth
        growth, turnover, trades = gross_growth, 0.0, 0
        target = targets.get(date)
        if target is not None:
            # Fill at this close after marking the previous weights. Solve for
            # the target dollars remaining after costs on actual purchases and sales.
            def cost_balance(remaining):
                return remaining - 1.0 + rate * np.abs(remaining * target - drifted).sum()

            remaining = brentq(cost_balance, 0.0, 1.0, xtol=1e-14)
            changes = np.abs(remaining * target - drifted)
            turnover = changes.sum()
            trades = np.count_nonzero(changes > TRADE_TOLERANCE)
            growth *= remaining
            weights = target
        else:
            weights = drifted
        rows.append((growth - 1.0, turnover, trades))
    return pd.DataFrame(rows, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    daily = daily_results["return"].to_numpy()
    if len(daily) < 2:
        raise ValueError("Every evaluation period needs at least two sessions.")
    excess = daily - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + daily)]
    years = len(daily) / SESSIONS_PER_YEAR
    vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(scale * vol),
        "sharpe": float(scale * daily.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], cash_returns),
        "oos": metrics(daily_results.loc[~in_sample], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    download_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("download_start", "start", "is_end", "end")
    )
    if not download_start < start <= is_end < end:
        raise ValueError("Dates must be ordered from warm-up through IS and OOS.")
    tickers = config["universe"]
    cash = config["risk_free"]
    if (len(set(tickers)) != len(tickers) or len(tickers) < 2 or cash in tickers or cash != "BIL"
            or any(not (ticker.isascii() and ticker.isalpha() and ticker.isupper()) for ticker in tickers)):
        raise ValueError("Use unique U.S. ETF symbols, with BIL solely as the cash proxy.")
    lag = config["signal_lag_sessions"]
    warmup = config["warmup_months"]
    if type(lag) is not int or lag < 1 or type(warmup) is not int or warmup < 3:
        raise ValueError("Specify positive execution lag and at least three warm-up months.")
    if not 0 < config["covariance_shrinkage"] <= 1 or not config["transition_pseudocount"] > 0:
        raise ValueError("Covariance shrinkage and transition pseudocount must be positive.")

    default = (config["states"], config["cost_bps"], config["slippage_bps"])
    states, cost, slippage = default
    robust = config["robustness"]
    cases = dict.fromkeys([
        default,
        *((count, cost, slippage) for count in robust["states"]),
        (states, robust["higher_cost_bps"], robust["higher_slippage_bps"]),
    ])
    for count, cost_case, slippage_case in cases:
        if type(count) is not int or not 2 <= count < warmup:
            raise ValueError("State count must be between two and the warm-up month count.")
        if not (cost_case >= 0 and slippage_case >= 0 and cost_case + slippage_case < 10_000):
            raise ValueError("Costs and slippage must be nonnegative and total less than 100%.")

    prices, fetched_at = adjusted_prices([*tickers, cash], download_start, end)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    cash_returns = returns[cash]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return", flush=True)

    print("ROBUSTNESS (IS only, fixed cases)", flush=True)
    is_history = returns.loc[:is_end]
    is_daily = is_history.loc[start:, tickers]
    for count, cost_case, slippage_case in cases:
        if (count, cost_case, slippage_case) == default:
            continue
        targets = monthly_targets(is_history, tickers, config, count)
        daily_results = simulate(is_daily, targets, cost_case, slippage_case)
        summary = metrics(daily_results, is_history[cash])
        print(f"  states={count}, cost_bps={cost_case}, slippage_bps={slippage_case} "
              + json.dumps(summary, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")

    targets = monthly_targets(returns, tickers, config, states)
    evaluation = returns.loc[start:, tickers]
    daily_results = simulate(evaluation, targets, cost, slippage)
    official = period_metrics(daily_results, cash_returns, is_end)
    equal_weights = np.full(len(tickers), 1.0 / len(tickers))
    bench_targets = dict.fromkeys(targets, equal_weights)
    bench_daily = simulate(evaluation, bench_targets, cost, slippage)
    benchmark = period_metrics(bench_daily, cash_returns, is_end)
    data_range = f"{evaluation.index[0].date()} to {evaluation.index[-1].date()}"
    print(f"Date Range: {data_range}")
    print(f"Price history: {prices.index[0].date()} to {prices.index[-1].date()}")
    for period, summary in official.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    benchmark_name = "Monthly equal weight, same ETFs, fills and costs"
    for period, summary in benchmark.items():
        print(f"BENCHMARK {period.upper()}: {json.dumps(summary, allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": data_range,
        **official,
        "benchmark": {"name": benchmark_name, **benchmark["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_at_deadline(_signum, _frame):
    raise SystemExit("Backtest stopped at the 13-minute runtime limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(13 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

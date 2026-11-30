"""Monthly long-only ETF allocation using variance of asset-to-portfolio correlations.

Chakraborty (2025), equations (2) and (3): https://arxiv.org/abs/2508.03704
Third-party rolling example, license unspecified, ideas only:
https://github.com/akaraman29-lab/-equal-correlation-portfolio
https://github.com/akaraman29-lab/-equal-correlation-portfolio/blob/main/equal%20weight%20portfolio.py
skfolio maximum diversification tutorial, BSD-3-Clause, ideas only:
https://skfolio.org/auto_examples/maximum_diversification/plot_1_maximum_diversification.html
https://pypi.org/project/skfolio/
"""

import hashlib
import json
import signal
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.optimize import brentq, minimize
from scipy.spatial.distance import squareform


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
FIELDS = ("Open", "Close", "Dividends", "Capital Gains")


def validate_history(history, columns, start, end):
    if history.empty or not history.index.is_unique or not history.index.is_monotonic_increasing:
        raise ValueError("Expected complete, ordered, unique daily observations")
    if not (start <= history.index[0] <= start + pd.Timedelta(days=4)
            and end - pd.Timedelta(days=4) <= history.index[-1] <= end):
        raise ValueError("Yahoo Finance history does not cover the requested dates")
    if history.index.to_series().diff().gt(pd.Timedelta(days=7)).any():
        raise ValueError("Unexpected gap in the daily market calendar")
    history = history.reindex(columns=columns)
    incomplete = ~np.isfinite(history.to_numpy(dtype=float)).all(axis=0)
    if incomplete.any():
        raise ValueError(f"Missing daily data for {list(columns[incomplete])}")
    for field in ("Open", "Close"):
        if (history.xs(field, axis=1, level="field") <= 0).to_numpy().any():
            raise ValueError(f"Nonpositive {field} price")
    for field in ("Dividends", "Capital Gains"):
        if (history.xs(field, axis=1, level="field") < 0).to_numpy().any():
            raise ValueError(f"Negative {field} distribution")
    return history


def load_history(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request_id = f"yf-split-ohlc-actions-v1|{','.join(symbols)}|{start.date()}|{end.date()}"
    key = hashlib.sha256(request_id.encode()).hexdigest()[:16]
    cache_file = cache_dir / f"history_{key}.csv"
    columns = pd.MultiIndex.from_product([symbols, FIELDS], names=["symbol", "field"])
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as handle:
            fetched_at = datetime.fromisoformat(handle.readline().strip().removeprefix("# "))
            history = pd.read_csv(handle, header=[0, 1], index_col=0)
        history.index = pd.DatetimeIndex(history.index)
        return validate_history(history, columns, start, end), fetched_at

    options = dict(start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                   auto_adjust=False, actions=True, group_by="ticker", ignore_tz=True,
                   multi_level_index=True, progress=False, timeout=12)
    with TemporaryDirectory(dir=cache_dir, prefix="yf_") as session_directory:
        yf.set_tz_cache_location(session_directory)
        history = yf.download(symbols, threads=8, **options).reindex(columns=columns)
        retry_symbols = [symbol for symbol in symbols if history.empty or history[symbol].isna().any().any()]
        if retry_symbols:
            retry = yf.download(retry_symbols, threads=False, **options)
            history = history.combine_first(retry.reindex(columns=columns)).sort_index()
    history = validate_history(history, columns, start, end)
    fetched_at = datetime.now(timezone.utc).replace(microsecond=0)
    with NamedTemporaryFile(mode="w", dir=cache_dir, encoding="utf-8", delete=False) as handle:
        temporary_file = Path(handle.name)
        try:
            handle.write(f"# {fetched_at.isoformat()}\n")
            history.to_csv(handle, date_format="%Y-%m-%d")
            handle.close()
            temporary_file.replace(cache_file)
        finally:
            temporary_file.unlink(missing_ok=True)
    return history, fetched_at


def select_assets(window, clusters):
    correlation = window.corr(method="spearman").to_numpy()
    if not np.isfinite(correlation).all():
        raise ValueError("Spearman clustering requires nonconstant returns for every ETF")
    distance = np.clip(1 - correlation, 0, 2)
    np.fill_diagonal(distance, 0)
    tree = linkage(squareform(distance), method="average")
    labels = cut_tree(tree, n_clusters=clusters).ravel()
    scores = (window.mean() / window.std(ddof=1)).to_numpy()
    selected = []
    for label in np.unique(labels):
        members = np.flatnonzero(labels == label)
        selected.append(members[np.argmax(scores[members])])
    return np.sort(selected)


def equal_correlation_weights(returns, shrinkage):
    count = returns.shape[1]
    sample_covariance = np.cov(returns, rowvar=False)
    volatility = np.sqrt(np.diag(sample_covariance))
    scale = np.outer(volatility, volatility)
    mean_correlation = ((sample_covariance / scale).sum() - count) / (count * (count - 1))
    # Keep the constant-correlation target positive definite at degenerate endpoints.
    mean_correlation = np.clip(mean_correlation, -1 / (count - 1) + 1e-8, 1 - 1e-8)
    shrinkage_target = mean_correlation * scale
    np.fill_diagonal(shrinkage_target, volatility**2)
    covariance = (1 - shrinkage) * sample_covariance + shrinkage * shrinkage_target

    # Equation (2) has exactly zero correlation variance when feasible on the simplex.
    direction = np.linalg.solve(covariance, volatility)
    if (direction >= 0).all():
        return direction / direction.sum()

    standardized = covariance / volatility[:, None]
    centered = standardized - standardized.mean(axis=0)
    dispersion = centered.T @ centered / count

    def objective(weights):
        numerator_gradient = dispersion @ weights
        denominator_gradient = covariance @ weights
        denominator = weights @ denominator_gradient
        value = (weights @ numerator_gradient) / denominator
        gradient = 2 * (numerator_gradient - value * denominator_gradient) / denominator
        return value, gradient

    constraint = {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)}
    inverse_volatility = 1 / volatility
    starts = (np.full(count, 1 / count), inverse_volatility / inverse_volatility.sum())
    solutions = []
    for initial in starts:
        result = minimize(objective, initial, jac=True, method="SLSQP", constraints=constraint,
                          bounds=[(0, 1)] * count, options={"ftol": 1e-12, "maxiter": 150})
        if result.success and np.isfinite(result.x).all() and abs(result.x.sum() - 1) < 1e-8:
            weights = result.x.clip(0, 1)
            solutions.append(weights / weights.sum())
    if not solutions:
        raise RuntimeError("Long-only correlation-variance optimization did not converge")
    return min(solutions, key=lambda weights: objective(weights)[0])


def monthly_targets(returns, start, lag, model):
    dates = returns.index
    months = dates.to_period("M")
    lookback = model["lookback_sessions"]
    targets = {}
    for fill_index in range(max(lag, dates.searchsorted(start)), len(dates)):
        signal_index = fill_index - lag
        if months[signal_index] == months[signal_index + 1]:
            continue
        if signal_index < lookback:
            raise ValueError(f"Insufficient warmup for {dates[fill_index].date()}")
        window = returns.iloc[signal_index - lookback + 1:signal_index + 1]
        selected = select_assets(window, model["clusters"])
        weights = np.zeros(returns.shape[1])
        weights[selected] = equal_correlation_weights(window.to_numpy()[:, selected], model["covariance_shrinkage"])
        targets[dates[fill_index]] = (dates[signal_index], weights)
    return targets


def opening_fill(positions, opening_prices, cash, weights, fee_rate, slippage_rate):
    open_values = positions * opening_prices
    spendable = open_values.sum() + cash
    friction = fee_rate + slippage_rate

    def capital_gap(invested):
        return invested + friction * np.abs(weights * invested - open_values).sum() - spendable

    invested = brentq(capital_gap, 0, spendable, xtol=1e-13)
    changes = weights * invested - open_values
    changes[np.abs(changes) < 1e-12 * spendable] = 0
    sales = (-changes).clip(0)
    buys = changes.clip(0)
    cash += sales.sum() * (1 - friction)
    buy_outlay = buys.sum() * (1 + friction)
    if buy_outlay > cash:
        buys *= cash / buy_outlay
        buy_outlay = cash
    cash -= buy_outlay
    traded = buys + sales
    return (open_values - sales + buys) / opening_prices, cash, traded.sum(), np.count_nonzero(traded)


def simulate(opens, closes, distributions, start, targets, execution):
    opens = opens.loc[start:]
    dates = opens.index
    opening_prices = opens.to_numpy()
    closing_prices = closes.loc[dates].to_numpy()
    cash_distributions = distributions.loc[dates].to_numpy()
    fee_rate = execution["cost_bps"] / 10_000
    slippage_rate = execution["slippage_bps"] / 10_000
    payment_delay = pd.Timedelta(days=execution["distribution_delay_days"])
    receivables = deque()
    pending = 0.0
    cash = previous_value = 1.0
    positions = np.zeros(opens.shape[1])
    daily_rows = []
    for i, date in enumerate(dates):
        while receivables and receivables[0][0] <= date:
            _, payment = receivables.popleft()
            cash += payment
            pending -= payment
        if not receivables:
            pending = 0.0
        # Only positions carried from the previous close earn today's distribution.
        earned = positions @ cash_distributions[i]
        if earned:
            receivables.append((date + payment_delay, earned))
            pending += earned

        turnover = 0.0
        trades = 0
        if date in targets:
            signal_date, weights = targets[date]
            if signal_date >= date:
                raise RuntimeError("Signal date must precede the opening fill")
            opening_value = positions @ opening_prices[i] + cash + pending
            positions, cash, traded, trades = opening_fill(
                positions, opening_prices[i], cash, weights, fee_rate, slippage_rate
            )
            if cash < 0 or (positions < 0).any():
                raise RuntimeError("Opening fill breached cash or position constraints")
            turnover = traded / opening_value

        closing_value = positions @ closing_prices[i] + cash + pending
        daily_rows.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(daily_rows, index=dates, columns=["return", "turnover", "n_trades"])


def summarize(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    calendar_days = (daily_results.index[-1] - daily_results.index[0]).days + 1
    return {
        "cagr": float(growth[-1] ** (365.2425 / calendar_days) - 1),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else 0.0,
        "sharpe_excess": (float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR))
                          if excess_volatility else 0.0),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report(label, metrics):
    print(f"{label} | CAGR {metrics['cagr']:.2%} | annual volatility {metrics['ann_vol']:.2%} | "
          f"Sharpe {metrics['sharpe']:.3f} | excess Sharpe {metrics['sharpe_excess']:.3f} | "
          f"max drawdown {metrics['max_drawdown']:.2%} | total return {metrics['total_return']:.2%} | "
          f"annual turnover {metrics['turnover']:.2%} | fills {metrics['n_trades']}")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    reference = config["cash_reference"]
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    dates = config["dates"]
    data_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("data_start", "start", "is_end", "end"))
    symbols = [*universe, reference]
    lag = execution["lag_sessions"]
    stressed = {**execution, **robustness["stressed_execution"]}
    if not data_start < start < is_end < end or len(set(symbols)) != len(symbols):
        raise ValueError("Expected ordered dates and distinct strategy and reference ETFs")
    if not 2 <= model["clusters"] <= len(universe) or lag < 1 or execution["distribution_delay_days"] < 1:
        raise ValueError("Invalid cluster count, execution lag or distribution delay")
    if min(model["lookback_sessions"], *robustness["lookback_sessions"]) <= model["clusters"]:
        raise ValueError("Covariance window must exceed the number of selected assets")
    if not all(0 < strength <= 1 for strength in [model["covariance_shrinkage"], *robustness["covariance_shrinkage"]]):
        raise ValueError("Covariance shrinkage must be in (0, 1]")
    for settings in (execution, stressed):
        rates = (settings["cost_bps"], settings["slippage_bps"])
        if min(rates) < 0 or not sum(rates) < 10_000:
            raise ValueError("Invalid trading friction")

    history, fetched_at = load_history(symbols, data_start, end)
    opens = history.xs("Open", level="field", axis=1)[universe]
    all_closes = history.xs("Close", level="field", axis=1)
    all_distributions = (history.xs("Dividends", level="field", axis=1)
                         + history.xs("Capital Gains", level="field", axis=1))
    daily_returns = (all_closes + all_distributions) / all_closes.shift(1) - 1
    closes = all_closes[universe]
    distributions = all_distributions[universe]
    returns = daily_returns[universe]
    bill_returns = daily_returns[reference]
    is_opens, is_closes = opens.loc[:is_end], closes.loc[:is_end]
    is_distributions = distributions.loc[:is_end]
    is_returns = returns.loc[:is_end]
    is_bill_returns = bill_returns.loc[:is_end]

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted open/close; "
          "explicit ex-date distributions and delayed cash availability", flush=True)
    print(f"ROBUSTNESS | IS only through {is_end.date()} | excess Sharpe vs {reference}", flush=True)
    is_targets = monthly_targets(is_returns, start, lag, model)
    official_is = simulate(is_opens, is_closes, is_distributions, start, is_targets, execution)
    report("IS default", summarize(official_is, is_bill_returns))
    trials = 1
    for parameter in ("lookback_sessions", "covariance_shrinkage"):
        for value in robustness[parameter]:
            targets = monthly_targets(is_returns, start, lag, {**model, parameter: value})
            variant = simulate(is_opens, is_closes, is_distributions, start, targets, execution)
            report(f"IS {parameter}={value}", summarize(variant, is_bill_returns))
            trials += 1
    stressed_results = simulate(is_opens, is_closes, is_distributions, start, is_targets, stressed)
    report(f"IS stress {stressed['cost_bps']:g}+{stressed['slippage_bps']:g} bps per side",
           summarize(stressed_results, is_bill_returns))
    trials += 1

    targets = monthly_targets(returns, start, lag, model)
    daily_results = simulate(opens, closes, distributions, start, targets, execution)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], official_is, check_exact=True)
    fill_indices = returns.index.get_indexer(list(targets))
    signal_indices = returns.index.get_indexer([date for date, _ in targets.values()])
    if not np.all(fill_indices - signal_indices == lag):
        raise RuntimeError("Signal-to-fill lag differs from configuration")
    equal_weights = np.full(len(universe), 1 / len(universe))
    benchmark_targets = {fill: (date, equal_weights) for fill, (date, _) in targets.items()}
    benchmark = simulate(opens, closes, distributions, start, benchmark_targets, execution)

    is_sample = daily_results.loc[:is_end]
    oos_sample = daily_results.loc[daily_results.index > is_end]
    if min(len(is_sample), len(oos_sample)) < 2:
        raise ValueError("IS and OOS must each contain at least two daily observations")
    results = {
        "strategy": config["strategy"],
        "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())],
        "is": summarize(is_sample, bill_returns),
        "oos": summarize(oos_sample, bill_returns),
        "full": summarize(daily_results, bill_returns),
        "benchmark": summarize(benchmark, bill_returns),
    }
    if any(results[period]["n_trades"] == 0 for period in ("is", "oos", "full", "benchmark")):
        raise RuntimeError("A reported period has no simulated fills")

    first_fill = daily_results.index[daily_results["n_trades"] > 0][0]
    first_signal = targets[first_fill][0]
    print(f"EXECUTION: first signal {first_signal.date()} close | first fill {first_fill.date()} open | "
          f"lag {lag} session(s) | cost {execution['cost_bps']:g} bps and "
          f"slippage {execution['slippage_bps']:g} bps per side")
    print("LOOKAHEAD_SELF_CHECK: exact prior-close lag; market prices and ex-date actions only; "
          "consistent split units; IS prefix equality; IS-only sensitivity and cost stress")
    for period in ("is", "oos", "full"):
        report(period.upper(), results[period])
    report("BENCHMARK IS monthly equal weight", summarize(benchmark.loc[:is_end], bill_returns))
    report("BENCHMARK OOS monthly equal weight", summarize(benchmark.loc[benchmark.index > is_end], bill_returns))
    report("BENCHMARK FULL monthly equal weight", results["benchmark"])
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RUN_STATUS: 已回测 | 确有交易（模拟成交） | 待审")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

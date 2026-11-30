"""C282 research implementation of Kato (2024), with chronological split calibration.

Paper: https://arxiv.org/abs/2410.16333
First version: https://arxiv.org/html/2410.16333v1
Author's paper page: https://masakat0.github.io/papers/conformal-predictive-portfolio-selection.html
Related code and documentation consulted for ideas only:
  MAPIE (BSD-3-Clause): https://github.com/scikit-learn-contrib/MAPIE
  https://github.com/scikit-learn-contrib/MAPIE/blob/master/doc/content/conformal-prediction/split-cross-conformal.md
  https://mapie.readthedocs.io/en/stable/generated/regression/1-quickstart/plot_ts-tutorial/
  https://pypi.org/project/MAPIE/
  Conformal trading examples (MIT): https://github.com/suenot/036-conformal-prediction-trading
  QuantConnect conditional allocation example (screened, no reuse):
  https://github.com/QuantConnect/HandsOnAITradingBook/blob/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py
"""

from datetime import UTC, datetime
from hashlib import sha256
from itertools import combinations_with_replacement
import json
from math import ceil
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(f"yfinance-daily-actions-v1:{tickers}:{start}:{end}".encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yfinance-{key}.csv"
    from_cache = snapshot.exists()
    if from_cache:
        with snapshot.open() as handle:
            fetched_at = handle.readline().strip()
            datetime.fromisoformat(fetched_at)
            history = pd.read_csv(handle, index_col="date", parse_dates=["date"])
    else:
        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=False, actions=True, multi_level_index=True,
                threads=False, progress=False, timeout=12,
            )
        if raw is None or raw.empty:
            raise RuntimeError("No daily bars returned by yfinance")
        history = pd.DataFrame(index=raw.index)
        for ticker in tickers:
            history[f"{ticker}_open"] = raw[("Open", ticker)]
            history[f"{ticker}_close"] = raw[("Close", ticker)]
            history[f"{ticker}_distribution"] = raw[("Dividends", ticker)]
            if ("Capital Gains", ticker) in raw.columns:
                history[f"{ticker}_distribution"] += raw[("Capital Gains", ticker)].fillna(0.0)
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")

    for field in ("open", "close", "distribution"):
        values = history[[f"{ticker}_{field}" for ticker in tickers]].to_numpy()
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Incomplete or invalid {field} observations")
        if field != "distribution" and (values == 0).any():
            raise ValueError(f"Zero {field} price")
    dates = history.index
    if history.empty or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Expected nonempty daily bars on unique, ordered session dates")
    expected_months = pd.period_range(start, end, freq="M")
    if (not 0 <= (dates[0] - start).days <= 7 or not 0 <= (end - dates[-1]).days <= 7
            or not dates.to_period("M").unique().equals(expected_months)):
        raise ValueError("Daily bars do not cover the requested date range")

    if not from_cache:
        with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as handle:
            partial = Path(handle.name)
            try:
                handle.write(fetched_at + "\n")
                history.to_csv(handle, index_label="date", date_format="%Y-%m-%d")
                handle.flush()
                partial.replace(snapshot)
            finally:
                partial.unlink(missing_ok=True)
    return history, fetched_at


def total_return_prices(history, tickers):
    opens = history[[f"{ticker}_open" for ticker in tickers]].to_numpy()
    closes = history[[f"{ticker}_close" for ticker in tickers]].to_numpy()
    distributions = history[[f"{ticker}_distribution" for ticker in tickers]].to_numpy()
    # Ex-date reinvestment uses the open. Future multiplicative split scaling cancels on rebasing.
    scale = np.cumprod(1.0 + distributions / opens, axis=0) / opens[0]
    return opens * scale, closes * scale


def candidate_weights(n_assets, units, cap):
    grid = []
    for allocation in combinations_with_replacement(range(n_assets), units):
        counts = np.bincount(allocation, minlength=n_assets)
        if counts.max() <= cap:
            grid.append(counts / units)
    equal_weight = np.full(n_assets, 1.0 / n_assets)
    if not any(np.array_equal(equal_weight, weights) for weights in grid):
        grid.append(equal_weight)
    return np.stack(grid)


def calibration_rank(model):
    n = model["calibration_months"]
    rank = ceil((n + 1) * (1.0 - model["alpha"]))
    if not 1 <= rank <= n:
        raise ValueError("Calibration window and alpha must give a finite conformal radius")
    return rank


def choose_portfolio(features, labels, query, model):
    """Fit a batch of AR-style models and apply the paper's lower/upper ranking."""
    train_size = model["training_months"]
    fit_design = features[:, :train_size]
    coefficients = (np.linalg.pinv(fit_design) @ labels[:, :train_size, None]).squeeze(-1)
    predicted = (features[:, train_size:] @ coefficients[..., None]).squeeze(-1)
    errors = np.abs(labels[:, train_size:] - predicted)
    index = calibration_rank(model) - 1
    radius = np.partition(errors, index, axis=1)[:, index]
    center = np.einsum("ij,ij->i", query, coefficients)
    lower, upper = center - radius, center + radius
    count = ceil(model["shortlist_fraction"] * len(lower))
    shortlist = np.argsort(-lower, kind="stable")[:count]
    return shortlist[np.argmax(upper[shortlist])]


def monthly_targets(dates, opens, closes, candidates, evaluation_start, lag, model):
    month_ids = dates.to_period("M").asi8
    month_starts = np.flatnonzero(month_ids[1:] != month_ids[:-1]) + 1
    signal_rows = month_starts - 1
    fill_rows = signal_rows + lag
    exists = fill_rows < len(dates)
    signal_rows, fill_rows = signal_rows[exists], fill_rows[exists]
    if len(fill_rows) == 0:
        return {}

    month_closes = closes[signal_rows]
    month_returns = month_closes[1:] / month_closes[:-1] - 1.0
    portfolio_returns = (month_returns @ candidates.T).T
    order = model["ar_order"]
    lagged = np.lib.stride_tricks.sliding_window_view(portfolio_returns, order, axis=1)
    # Column zero is the intercept. Design row j-order is known at signal j.
    design = np.concatenate((np.ones((*lagged.shape[:2], 1)), lagged), axis=2)

    targets = {}
    window = model["training_months"] + model["calibration_months"]
    first_fill = dates.searchsorted(evaluation_start)
    for j in range(np.searchsorted(fill_rows, first_fill), len(fill_rows)):
        signal = signal_rows[j]
        # Label i ends at fill i+1. The current fill is still in the future at this close.
        mature = np.searchsorted(fill_rows[1:], signal, side="right")
        first_label = mature - window
        if first_label < order:
            raise ValueError(f"Insufficient matured labels for signal at {dates[signal].date()}")
        past_opens = opens[fill_rows[first_label:mature + 1]]
        realized = past_opens[1:] / past_opens[:-1] - 1.0
        labels = (realized @ candidates.T).T
        fit_calibration = design[:, first_label - order:mature - order]
        selected = choose_portfolio(fit_calibration, labels, design[:, j - order], model)
        targets[dates[fill_rows[j]]] = candidates[selected]
    return targets


def rebalance(open_values, cash, weights, friction):
    """Find self-funded target values after both charges, using opening values only."""
    before = open_values.sum() + cash
    low, high = 0.0, before
    for _ in range(45):
        mid = (low + high) / 2.0
        gross_fill = np.abs(mid * weights - open_values).sum()
        if mid + friction * gross_fill > before:
            high = mid
        else:
            low = mid

    next_values = low * weights
    fills = np.abs(next_values - open_values)
    remaining_cash = low * max(0.0, 1.0 - weights.sum())
    if not np.isclose(next_values.sum() + remaining_cash + friction * fills.sum(), before,
                      rtol=1e-12, atol=0.0):
        raise ArithmeticError("Opening rebalance failed the cash conservation check")
    n_trades = int(np.count_nonzero(fills > before * 1e-12))
    return next_values, remaining_cash, fills.sum() / before, n_trades


def simulate(dates, opens, closes, targets, initial_capital, friction):
    positions = np.zeros(opens.shape[1])
    previous_value = cash = initial_capital
    records = []
    for date, opening, closing in zip(dates, opens, closes, strict=True):
        turnover, n_trades = 0.0, 0
        if date in targets:
            next_values, cash, turnover, n_trades = rebalance(
                positions * opening, cash, targets[date], friction,
            )
            positions = next_values / opening
        end_value = positions @ closing + cash
        records.append((end_value / previous_value - 1.0, turnover, n_trades))
        previous_value = end_value
    return pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions aligned with the BIL proxy")
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(scale * volatility),
        "sharpe": float(scale * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, risk_free, oos_start):
    is_mask = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_mask], risk_free),
        "oos": metrics(daily_results.loc[~is_mask], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def print_json(label, payload):
    print(f"{label}: " + json.dumps(payload, allow_nan=False), flush=True)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    universe = config["universe"]
    benchmark_ticker, risk_free_ticker = config["benchmark"], config["risk_free"]
    tickers = [*universe, benchmark_ticker, risk_free_ticker]
    if len(set(tickers)) != len(tickers) or not all(t.isascii() and t.isalpha() for t in tickers):
        raise ValueError("Use distinct US ETF symbols for the universe, benchmark and risk-free proxy")
    start, evaluation_start, oos_start, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "evaluation_start", "oos_start", "end")
    )
    if not start < evaluation_start < oos_start <= end:
        raise ValueError("Dates must progress from warm-up through the end of OOS")

    model = config["model"]
    order, training, calibration = (model[key] for key in ("ar_order", "training_months", "calibration_months"))
    units, cap = model["weight_units"], model["max_units_per_asset"]
    if not (1 <= order < training - 1 and calibration >= 2 and 0.0 < model["shortlist_fraction"] <= 1.0
            and 1 <= cap <= units <= len(universe) * cap):
        raise ValueError("Invalid AR model, calibration window, shortlist or candidate grid")
    calibration_rank(model)
    execution = config["execution"]
    lag, initial_capital = execution["lag_sessions"], execution["initial_capital"]
    cost_bps, slippage_bps = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost_bps + slippage_bps) / 10_000.0
    if type(lag) is not int or lag < 1 or initial_capital <= 0 or min(cost_bps, slippage_bps) < 0:
        raise ValueError("Invalid execution lag, capital, cost or slippage")

    robust = config["robustness"]
    variants = [(f"alpha={alpha}", {**model, "alpha": alpha}, friction) for alpha in robust["alpha"]]
    alternate_training = robust["alternate_training_months"]
    multiplier = robust["friction_multiplier"]
    variants.extend([
        (f"training_months={alternate_training}", {**model, "training_months": alternate_training}, friction),
        (f"friction_multiplier={multiplier}", model, friction * multiplier),
    ])
    if not 0 <= friction < 1 or not friction * multiplier < 1 or multiplier <= 1:
        raise ValueError("Friction must be below 10000 bps and the stress multiplier must exceed one")

    history, fetched_at = load_prices(tickers, start, end)
    dates = history.index
    first = dates.searchsorted(evaluation_start)
    split = dates.searchsorted(oos_start)
    all_opens, all_closes = total_return_prices(history, tickers)
    n_assets = len(universe)
    opens, closes = all_opens[:, :n_assets], all_closes[:, :n_assets]
    candidates = candidate_weights(n_assets, units, cap)
    risk_free = pd.Series(all_closes[:, -1], index=dates).pct_change()
    risk_free.iloc[first] = all_closes[first, -1] / all_opens[first, -1] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, distributions reinvested at ex-date open", flush=True)
    print("ROBUSTNESS (IS ONLY)", flush=True)
    for label, variant, charges in variants:
        targets = monthly_targets(dates[:split], opens[:split], closes[:split], candidates,
                                  evaluation_start, lag, variant)
        daily = simulate(dates[first:split], opens[first:split], closes[first:split],
                         targets, initial_capital, charges)
        print_json(f"IS {label}", metrics(daily, risk_free.iloc[:split]))

    targets = monthly_targets(dates, opens, closes, candidates, evaluation_start, lag, model)
    daily_results = simulate(dates[first:], opens[first:], closes[first:], targets, initial_capital, friction)
    benchmark_results = simulate(
        dates[first:], all_opens[first:, n_assets:n_assets + 1], all_closes[first:, n_assets:n_assets + 1],
        {dates[first]: np.ones(1)}, initial_capital, friction,
    )
    official = split_metrics(daily_results, risk_free, oos_start)
    benchmark = split_metrics(benchmark_results, risk_free, oos_start)
    if official["full"]["n_trades"] == 0:
        raise RuntimeError("The official simulation produced zero fills")

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}", flush=True)
    for period in ("is", "oos", "full"):
        print_json(f"STRATEGY {period.upper()}", official[period])
        print_json(f"BENCHMARK {benchmark_ticker} {period.upper()}", benchmark[period])
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[first].date()), "end": str(dates[-1].date())},
        **official,
        "benchmark": {"ticker": benchmark_ticker, **benchmark},
    })


if __name__ == "__main__":
    main()

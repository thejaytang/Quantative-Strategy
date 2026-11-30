"""Monthly credible-radius Wasserstein mean–variance allocation.

Paper: Miquel Noguer i Alonso (2026), https://arxiv.org/abs/2605.30464
Full text: https://arxiv.org/html/2605.30464v1
Related research: https://arxiv.org/abs/1802.04885
Implementation references, with independently written code here:
  https://github.com/skfolio/skfolio (BSD-3-Clause)
  https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py
  https://skfolio.org/auto_examples/distributionally_robust_cvar/plot_1_distributionally_robust_cvar.html
  https://pypi.org/project/skfolio/
  https://github.com/naderatrchin/Robust-portfolio-selection (no license listed)
  https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
Paper companion search: https://arxiv.org/src/2605.30464v1
  https://github.com/MiquelNoguerAlonso?tab=repositories
Universe report: https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/d41971dn30d.htm
"""

import signal

if __name__ == "__main__":
    signal.alarm(840)

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from scipy.special import ndtri
from scipy.stats import qmc
from sklearn.covariance import LedoitWolf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
FIELDS = ("Open", "Close", "Dividends", "Stock Splits", "Capital Gains")


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    key = json.dumps(["yahoo_daily_actions_v1", tickers, start_text, end_exclusive])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_{digest}.csv.gz"
    column_index = pd.MultiIndex.from_product([FIELDS, tickers])
    columns = [f"{field}:{ticker}" for field, ticker in column_index]
    cached = path.exists()
    if cached:
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = source.readline().strip().removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(source, index_col="Date", parse_dates=["Date"],
                               converters=dict.fromkeys(columns, float))
    else:
        with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            quotes = yf.download(
                tickers, start=start_text, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, ignore_tz=True,
                keepna=True, progress=False, threads=6, timeout=15,
            )
        if quotes is None or quotes.empty:
            raise RuntimeError("Yahoo Finance returned no daily prices.")
        bars = quotes.reindex(columns=column_index).copy()
        for ticker in tickers:
            if ("Capital Gains", ticker) not in quotes.columns:
                bars["Capital Gains", ticker] = 0.0
        bars.columns = columns
        bars.index.name = "Date"
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    bars = bars.reindex(columns=columns).sort_index()
    bars.index = pd.DatetimeIndex(bars.index, name="Date")
    if bars.empty or bars.index.hasnans or not bars.index.is_unique:
        raise RuntimeError("Daily prices need unique, dated sessions.")
    week = pd.Timedelta(days=7)
    if not (start <= bars.index[0] <= start + week and end - week <= bars.index[-1] <= end):
        raise RuntimeError("Daily prices do not span the requested period.")
    missing_rows, missing_cols = np.where(~np.isfinite(bars.to_numpy(dtype=float)))
    if len(missing_rows):
        raise RuntimeError(f"Missing {bars.columns[missing_cols[0]]} on {bars.index[missing_rows[0]].date()}.")
    bars.columns = column_index
    if (bars[["Open", "Close"]] <= 0).any().any() or (bars[list(FIELDS[2:])] < 0).any().any():
        raise RuntimeError("Nonpositive prices or negative distributions / split factors.")

    if not cached:
        with NamedTemporaryFile(dir=CACHE, delete=False) as scratch:
            temporary_path = Path(scratch.name)
        try:
            with gzip.open(temporary_path, "wt", encoding="utf-8") as target:
                target.write(f"# fetched_at={fetched_at}\n")
                bars.set_axis(columns, axis=1).to_csv(target)
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return bars, fetched_at


def credible_radius(covariance, observations, normal_draws, probability):
    # Flat mean prior conditional on the shrinkage covariance. For Gaussian
    # laws sharing covariance, the Euclidean W2 distance is the mean shift.
    eigenvalues = np.linalg.eigvalsh(covariance)
    squared_shifts = (normal_draws ** 2) @ (eigenvalues / observations)
    return float(np.quantile(np.sqrt(squared_shifts), probability))


def target_weights(window, model, normal_draws):
    count, assets = window.shape
    estimator = LedoitWolf().fit(window)
    mean, covariance = estimator.location_, estimator.covariance_
    radius = model["radius_scale"] * credible_radius(
        covariance, count, normal_draws, model["credible_probability"],
    ) if model["radius_scale"] else 0.0
    aversion = model["risk_aversion"]

    def loss_and_gradient(weights):
        cov_times_weights = covariance @ weights
        sigma = np.sqrt(weights @ cov_times_weights)
        norm = np.linalg.norm(weights)
        budget = radius * norm
        # The projected mean decrease and standard-deviation increase share
        # a disk of radius budget. The inner maximum is on its boundary.
        def boundary_derivative(fraction):
            return fraction - aversion * (sigma + budget * fraction) * np.sqrt(1 - fraction ** 2)

        fraction = brentq(boundary_derivative, 0.0, 1.0) if radius else 0.0
        mean_fraction = np.sqrt(1 - fraction ** 2)
        adverse_sigma = sigma + budget * fraction
        loss = -(mean @ weights) + budget * mean_fraction + 0.5 * aversion * adverse_sigma ** 2
        gradient = (-mean + aversion * adverse_sigma * cov_times_weights / sigma
                    + (mean_fraction + aversion * adverse_sigma * fraction) * radius * weights / norm)
        return SESSIONS_PER_YEAR * loss, SESSIONS_PER_YEAR * gradient

    equal = np.full(assets, 1.0 / assets)
    constraint = {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)}
    fit = minimize(loss_and_gradient, equal, method="SLSQP", jac=True,
                   bounds=[(0.0, 1.0)] * assets, constraints=[constraint],
                   options={"ftol": 1e-11, "maxiter": 200})
    if not fit.success or not np.isfinite(fit.x).all() or abs(fit.x.sum() - 1) > 1e-7:
        raise RuntimeError(f"Portfolio optimization failed: {fit.message}")
    weights = np.maximum(fit.x, 0.0)
    return weights / weights.sum()


def open_rebalance(positions, cash, prices, weights, friction):
    open_values = positions * prices
    before = cash + open_values.sum()
    current = open_values / before

    def budget_gap(invested):
        return invested + friction * np.abs(invested * weights - current).sum() - 1.0

    invested = brentq(budget_gap, 0.0, 1.0, xtol=1e-14) - 1e-13
    new_positions = (before * invested * weights) / prices
    trade_values = (new_positions - positions) * prices
    gross = np.abs(trade_values).sum()
    cash_after = cash - trade_values.sum() - gross * friction
    if cash_after < 0:
        raise RuntimeError("Simulated open rebalance produced negative cash.")
    trades = np.count_nonzero(np.abs(trade_values) > before * 1e-8)
    return new_positions, cash_after, gross / before, trades


def simulate(bars, distributions, close_returns, start, execution, model=None, normal_draws=None):
    sessions = bars.index
    start_row = sessions.searchsorted(start)
    months = sessions.to_period("M")
    lag = execution["lag_sessions"]
    opens, closes = bars["Open"].to_numpy(), bars["Close"].to_numpy()
    payouts, samples = distributions.to_numpy(), close_returns.to_numpy()
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    schedule = {}
    for month_open in range(max(1, start_row), len(sessions) - lag + 1):
        if months[month_open] == months[month_open - 1]:
            continue
        signal_row, fill_row = month_open - 1, month_open + lag - 1
        if model is None:
            schedule[fill_row] = np.full(opens.shape[1], 1.0 / opens.shape[1])
        else:
            first = signal_row + 1 - model["lookback_sessions"]
            window = samples[first:signal_row + 1]
            if first < 1 or not np.isfinite(window).all():
                raise RuntimeError(f"Incomplete trailing returns through {sessions[signal_row].date()}.")
            schedule[fill_row] = target_weights(window, model, normal_draws)

    if not schedule:
        raise RuntimeError("No monthly open fills in the requested dates.")

    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    rows = []
    for row in range(start_row, len(sessions)):
        cash += positions @ payouts[row]
        turnover, trades = 0.0, 0
        if row in schedule:
            positions, cash, turnover, trades = open_rebalance(
                positions, cash, opens[row], schedule[row], friction,
            )
        value = positions @ closes[row] + cash
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=sessions[start_row:], columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.reindex(returns.index)
    path = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    terminal = float(path[-1])
    drawdown = path / np.maximum.accumulate(path) - 1.0
    daily_vol = float(returns.std())
    excess_vol = float(excess.std())
    root_year = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": terminal ** (SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": daily_vol * root_year,
        "sharpe": float(returns.mean() / daily_vol * root_year) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * root_year) if excess_vol > 0 else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": terminal - 1.0,
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    start, is_end, end = dates["start"], dates["is_end"], dates["end"]
    model, execution, robustness = (config[name] for name in ("model", "execution", "robustness"))
    universe, risk_free_ticker = config["universe"], config["risk_free"]
    tickers = [*universe, risk_free_ticker]
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Use a unique equity universe and a separate risk-free proxy.")
    if not dates["price_start"] < dates["universe_available"] < start < is_end < end:
        raise ValueError("Check the chronology of warmup, universe publication and evaluation dates.")
    lag = execution["lag_sessions"]
    if type(lag) is not int or not 1 <= lag <= 20:
        raise ValueError("Execution lag must be 1–20 trading sessions.")
    cases = [
        (f"lookback_{days}", {**model, "lookback_sessions": days}, execution)
        for days in robustness["lookback_sessions"]
    ] + [
        (f"radius_scale_{scale:g}", {**model, "radius_scale": scale}, execution)
        for scale in robustness["radius_scales"]
    ] + [("higher_cost", model, {**execution, "cost_bps": robustness["high_cost_bps"]})]
    signatures = set()
    for _, case_model, case_execution in [("default", model, execution), *cases]:
        days, scale = case_model["lookback_sessions"], case_model["radius_scale"]
        cost, slippage = case_execution["cost_bps"], case_execution["slippage_bps"]
        if (type(days) is not int or days <= len(universe) or not 0 <= scale < np.inf
                or not 0 <= cost or not 0 <= slippage or not cost + slippage < 10_000):
            raise ValueError("Invalid lookback, radius scale, cost or slippage.")
        signatures.add((days, scale, cost, slippage))
    if len(signatures) != len(cases) + 1 or robustness["high_cost_bps"] <= execution["cost_bps"]:
        raise ValueError("Use distinct robustness cases including a higher cost.")
    if not (0 < model["credible_probability"] < 1 and 0 < model["risk_aversion"] < np.inf
            and type(model["sobol_power"]) is int and 1 <= model["sobol_power"] <= 18):
        raise ValueError("Invalid posterior or utility configuration.")

    bars, fetched_at = load_prices(tickers, dates["price_start"], end)
    distributions = bars["Dividends"] + bars["Capital Gains"]
    close_returns = (bars["Close"] + distributions) / bars["Close"].shift(1) - 1
    risk_free = close_returns[risk_free_ticker]
    equity_bars = bars.loc[:, (slice(None), universe)]
    equity_distributions = distributions[universe]
    equity_returns = close_returns[universe]
    first_row = bars.index.searchsorted(start)
    if first_row == 0 or bars.index[first_row - 1] <= dates["universe_available"]:
        raise RuntimeError("The universe must be public before the first possible signal.")
    sampler = qmc.Sobol(d=len(universe), scramble=True, seed=model["sobol_seed"])
    normal_draws = ndtri(sampler.random_base2(model["sobol_power"]))
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, ex-date cash distributions", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    is_inputs = (equity_bars.loc[:is_end], equity_distributions.loc[:is_end], equity_returns.loc[:is_end])
    for name, variant, variant_execution in cases:
        trial = simulate(*is_inputs, start, variant_execution, variant, normal_draws)
        print(f"ROBUSTNESS_IS {name}: {json.dumps(metrics(trial, risk_free.loc[:is_end]), allow_nan=False)}", flush=True)

    full_inputs = (equity_bars, equity_distributions, equity_returns)
    daily_results = simulate(*full_inputs, start, execution, model, normal_draws)
    benchmark = simulate(*full_inputs, start, execution)
    results = period_metrics(daily_results, risk_free, is_end)
    benchmark_summary = period_metrics(benchmark, risk_free, is_end)
    if any(results[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise RuntimeError("The default configuration needs simulated trades in both periods.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    print("LOOK_AHEAD_CHECK: lagged close signals, timed universe source, ex-date adjustments, IS-only variations")
    print("已回测")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_summary[period], allow_nan=False)}")
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **results,
        "benchmark": {"name": "monthly_equal_weight", **benchmark_summary},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    main()

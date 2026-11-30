"""Monthly ETF allocation inspired by decision-induced ranking.

Paper: Decision-Induced Ranking Explains Prediction Inflation and Excessive
Turnover in SPO-Based Portfolio Optimization.
Yi Wang and Takashi Hasuike (2026), CC BY 4.0.
https://arxiv.org/abs/2605.01176
https://arxiv.org/html/2605.01176v4
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html

Research references (ideas only, independently implemented):
SmartPredictThenOptimize (MIT), the original SPO+ portfolio oracle:
https://github.com/paulgrigas/SmartPredictThenOptimize
https://raw.githubusercontent.com/paulgrigas/SmartPredictThenOptimize/master/oracles/portfolio_oracle.jl
Cvxportfolio (GPL-3.0), its ranking and single-period optimization example:
https://github.com/cvxgrp/cvxportfolio
https://www.cvxportfolio.com/en/1.3.1/examples/paper_examples/rank_and_spo.html
https://pypi.org/project/cvxportfolio/
PyEPO (MIT), reference implementation of the oracle-based training loop:
https://github.com/khalil-research/PyEPO
https://pypi.org/project/pyepo/
QuantConnect research tutorial (read-only, page license unspecified):
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
"""

import json
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from signal import alarm

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, minimize
from sklearn.linear_model import Ridge


@dataclass(frozen=True)
class Portfolio:
    risk_aversion: float
    turnover_penalty_bps: float
    score_transform: str
    score_limit: float
    adjustment: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    distribution_cash_delay_days: int

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame


@dataclass(frozen=True)
class Forecast:
    fill_row: int
    scores: np.ndarray
    covariance: np.ndarray


# --- DATA FETCH (network) ---
def fetch_raw_bars(symbols, start, end):
    import yfinance as yf
    from tempfile import TemporaryDirectory

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    snapshot_paths = {
        symbol: cache / f"yahoo_{symbol}_{start.date()}_{end.date()}.csv"
        for symbol in symbols
    }
    if any(not path.exists() for path in snapshot_paths.values()):
        with TemporaryDirectory(dir=cache) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            yf.config.debug.hide_exceptions = False
            for symbol, path in snapshot_paths.items():
                if path.exists():
                    continue
                table = yf.Ticker(symbol).history(
                    start=str(start.date()),
                    end=str((end + pd.Timedelta(days=1)).date()),
                    interval="1d",
                    auto_adjust=False,
                    actions=True,
                    repair=False,
                    timeout=10,
                )
                if table.empty or not {"Open", "Close", "Dividends"} <= set(table):
                    raise RuntimeError(f"Yahoo returned no usable daily bars for {symbol}")
                fetched_at = datetime.now(UTC).isoformat()
                raw_csv = table.to_csv().encode("utf-8")
                temporary_path = Path(yf_cache) / path.name
                temporary_path.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw_csv)
                temporary_path.replace(path)

    bars, fetch_times = {}, []
    for symbol, path in snapshot_paths.items():
        metadata, raw_csv = path.read_bytes().split(b"\n", 1)
        prefix = b"# fetched_at="
        if not metadata.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetch_times.append(datetime.fromisoformat(metadata[len(prefix):].decode()))
        bars[symbol] = pd.read_csv(BytesIO(raw_csv))
    return bars, max(fetch_times)
# --- END DATA FETCH ---


def prepare_market(raw_bars, symbols, risk_free, start, end):
    bars, distributions = {}, {}
    for symbol, raw_table in raw_bars.items():
        table = raw_table.copy()
        # Keep the U.S. session date across both EST and EDT timestamps.
        table.index = pd.DatetimeIndex(pd.to_datetime(table.pop("Date").str[:10]))
        table = table.sort_index().loc[start:end]
        prices = table[["Open", "Close"]]
        payouts = table["Dividends"] + table.get("Capital Gains", 0.0)
        if (
            not table.index.is_unique
            or not np.isfinite(prices.to_numpy()).all()
            or (prices <= 0).any().any()
            or not np.isfinite(payouts).all()
            or (payouts < 0).any()
        ):
            raise ValueError(f"Invalid daily bars or distributions for {symbol}")
        bars[symbol], distributions[symbol] = prices, payouts

    calendar = bars[symbols[0]].index
    if (
        calendar.empty
        or calendar[0] - start > pd.Timedelta(days=7)
        or end - calendar[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo daily bars do not cover the requested date range")
    for symbol, prices in bars.items():
        if not prices.index.equals(calendar):
            raise ValueError(f"{symbol} has a different session calendar from {symbols[0]}")

    def frame(column):
        return pd.DataFrame({symbol: bars[symbol][column] for symbol in symbols})

    bil = bars[risk_free]["Close"]
    risk_free_returns = (bil + distributions[risk_free]) / bil.shift(1) - 1
    return Market(frame("Open"), frame("Close"), pd.DataFrame(distributions)[symbols]), risk_free_returns


def monthly_fill_rows(dates, start, end, lag):
    months = dates.to_period("M")
    rows = np.flatnonzero(months[1:] != months[:-1]) + 1
    return rows[(rows >= lag) & (dates[rows] >= start) & (dates[rows] <= end)]


def make_forecasts(market, model, start, end, lag):
    closes = market.closes.loc[:end]
    opens = market.opens.loc[:end]
    distributions = market.distributions.loc[:end]
    dates = closes.index

    # Each factor uses price ratios or return volatility available at that close.
    close_returns = (closes + distributions) / closes.shift(1) - 1
    close_index = (1 + close_returns.fillna(0)).cumprod()
    factors = [close_index.pct_change(window) for window in model["momentum_sessions"]]
    factors.append(close_returns.rolling(model["volatility_sessions"]).std())
    features = np.stack([factor.sub(factor.mean(axis=1), axis=0) for factor in factors], axis=-1)

    fill_rows = monthly_fill_rows(dates, dates[0], end, lag)
    signal_rows = fill_rows - lag
    # An entry at the open excludes a payout whose ex-date was the entry day.
    open_growth = ((opens + distributions) / opens.shift(1)).fillna(1).cumprod()
    monthly_growth = open_growth.iloc[fill_rows].to_numpy()
    labels = monthly_growth[1:] / monthly_growth[:-1] - 1
    labels -= labels.mean(axis=1, keepdims=True)
    label_end_rows = fill_rows[1:]

    forecasts = {}
    training_months = model["training_months"]
    covariance_sessions = model["covariance_sessions"]
    for fill_row, signal_row in zip(fill_rows, signal_rows):
        if dates[fill_row] < start:
            continue
        completed = np.searchsorted(label_end_rows, signal_row, side="right")
        first = completed - training_months
        if first < 0 or signal_row < covariance_sessions:
            raise ValueError(f"Insufficient warm-up by {dates[signal_row].date()}")
        training_signals = signal_rows[first:completed]
        training_features = features[training_signals].reshape(-1, len(factors))
        if not np.isfinite(training_features).all() or not np.isfinite(features[signal_row]).all():
            raise ValueError(f"Incomplete feature history by {dates[signal_row].date()}")

        scale = training_features.std(axis=0)
        scale[scale == 0] = 1
        ridge = Ridge(alpha=model["ridge_alpha"], fit_intercept=False)
        ridge.fit(training_features / scale, labels[first:completed].ravel())
        scores = ridge.predict(features[signal_row] / scale)

        recent = close_returns.iloc[signal_row - covariance_sessions + 1:signal_row + 1]
        covariance = recent.cov().to_numpy() * model["monthly_sessions"]
        covariance += model["covariance_ridge"] * np.eye(len(scores))
        forecasts[signal_row] = Forecast(fill_row, scores, covariance)
    return forecasts


def stabilize_scores(scores, portfolio):
    if portfolio.score_transform == "clip":
        return np.clip(scores, -portfolio.score_limit, portfolio.score_limit)
    if portfolio.score_transform == "rescale":
        width = np.ptp(scores)
        if width < 1e-12:
            return np.zeros_like(scores)
        return portfolio.score_limit * (2 * (scores - scores.min()) / width - 1)
    raise ValueError(f"Unknown score transform {portfolio.score_transform}")


def target_weights(forecast, current, portfolio):
    scores = stabilize_scores(forecast.scores, portfolio)
    risk = portfolio.risk_aversion * forecast.covariance
    friction = portfolio.turnover_penalty_bps / 10_000
    size = len(current)
    identity = np.eye(size)
    budget = LinearConstraint(np.r_[np.ones(size), np.zeros(size)], 1, 1)
    # The auxiliary variable bounds the absolute change in each weight.
    change = LinearConstraint(
        np.block([[identity, -identity], [-identity, -identity]]),
        np.full(2 * size, -np.inf),
        np.r_[current, -current],
    )

    def objective(variables):
        weights = variables[:size]
        return 100 * (weights @ risk @ weights - scores @ weights + friction * variables[size:].sum())

    def gradient(variables):
        return 100 * np.r_[2 * risk @ variables[:size] - scores, np.full(size, friction)]

    optimum = minimize(
        objective,
        np.r_[current, np.zeros(size)],
        jac=gradient,
        method="SLSQP",
        bounds=[(0, 1)] * (2 * size),
        constraints=[budget, change],
        options={"ftol": 1e-10, "maxiter": 200},
    )
    weights, absolute_changes = np.split(optimum.x, 2)
    if (
        not optimum.success
        or not np.isfinite(optimum.x).all()
        or abs(weights.sum() - 1) > 1e-8
        or np.any(np.abs(weights - current) > absolute_changes + 1e-8)
    ):
        raise RuntimeError(f"Portfolio optimization failed: {optimum.message}")
    target = np.clip(weights, 0, 1)
    return current + portfolio.adjustment * (target / target.sum() - current)


def fill_at_open(positions, cash, prices, weights, friction):
    before = positions * prices
    opening_value = before.sum() + cash
    desired = weights * opening_value - before
    desired[np.abs(desired) < 1e-10 * opening_value] = 0
    sales = np.minimum(np.maximum(-desired, 0), before)
    cash += sales.sum() * (1 - friction)
    buys = np.maximum(desired, 0)
    buy_cost = buys.sum() * (1 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash -= buys.sum() * (1 + friction)
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Opening purchases exceed cash")

    positions = (before - sales + buys) / prices
    turnover = (sales.sum() + buys.sum()) / opening_value
    fills = int(np.count_nonzero(sales) + np.count_nonzero(buys))
    return positions, max(cash, 0.0), turnover, fills


def simulate(market, execution, start, end, forecasts=None, portfolio=None):
    dates = market.opens.index
    first_row = dates.searchsorted(start)
    stop_row = dates.searchsorted(end, side="right")
    opens = market.opens.to_numpy()
    closes = market.closes.to_numpy()
    distributions = market.distributions.to_numpy()
    equal = np.full(opens.shape[1], 1 / opens.shape[1])
    positions = np.zeros_like(equal)
    cash, receivables, previous_value = 1.0, 0.0, 1.0
    payout_release_rows = dates.searchsorted(dates + pd.Timedelta(days=execution.distribution_cash_delay_days))
    pending_payouts = np.zeros(len(dates))
    pending_weights = {}

    if forecasts is None:
        signals = {
            fill_row - execution.signal_lag_sessions: fill_row
            for fill_row in monthly_fill_rows(dates, start, end, execution.signal_lag_sessions)
        }
    else:
        signals = {row: forecast.fill_row for row, forecast in forecasts.items()}

    daily_results = []
    for row in range(min(first_row, min(signals, default=first_row)), stop_row):
        turnover, fills = 0.0, 0
        if row >= first_row:
            cash += pending_payouts[row]
            receivables -= pending_payouts[row]
            # Ex-date entitlement belongs to the positions carried into the open.
            entitlement = positions @ distributions[row]
            receivables += entitlement
            release_row = payout_release_rows[row]
            if release_row < len(dates):
                pending_payouts[release_row] += entitlement

            if row in pending_weights:
                positions, cash, turnover, fills = fill_at_open(
                    positions, cash, opens[row], pending_weights.pop(row), execution.friction
                )
            close_values = positions * closes[row]
            close_value = close_values.sum() + cash + receivables
            daily_results.append((close_value / previous_value - 1, turnover, fills))
            previous_value = close_value

        if row in signals:
            target = equal
            if forecasts is not None and row >= first_row and positions.any():
                current = close_values / close_values.sum()
                target = target_weights(forecasts[row], current, portfolio)
            pending_weights[signals[row]] = target

    return pd.DataFrame(
        daily_results, index=dates[first_row:stop_row], columns=["return", "turnover", "n_trades"]
    )


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Insufficient daily results or BIL history")

    annualization = 252
    scale = np.sqrt(annualization)
    value = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(value[-1] ** (annualization / len(returns)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() / volatility * scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else None,
        "max_drawdown": float((value / np.maximum.accumulate(value) - 1).min()),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run_robustness(market, risk_free_returns, cfg, portfolio, execution, start, is_end, forecasts):
    robustness = cfg["robustness"]
    cases = [
        (f"adjustment={value:g}", replace(portfolio, adjustment=value), execution)
        for value in robustness["adjustments"]
    ]
    cases.extend(
        (f"risk_aversion={value:g}", replace(portfolio, risk_aversion=value), execution)
        for value in robustness["risk_aversions"]
    )
    transform = robustness["score_transform"]
    cases.append((f"score_transform={transform}", replace(portfolio, score_transform=transform), execution))
    multiplier = robustness["friction_multiplier"]
    cases.append((
        f"friction_multiplier={multiplier:g}",
        replace(portfolio, turnover_penalty_bps=portfolio.turnover_penalty_bps * multiplier),
        replace(execution, cost_bps=execution.cost_bps * multiplier, slippage_bps=execution.slippage_bps * multiplier),
    ))
    print("ROBUSTNESS (IS only, fixed alternatives)")
    for name, variant, execution_variant in cases:
        daily_results = simulate(market, execution_variant, start, is_end, forecasts, variant)
        print(f"{name}: {json.dumps(metrics(daily_results, risk_free_returns), allow_nan=False)}")
    return len(cases)


def main():
    cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(value) for name, value in cfg["dates"].items()}
    warmup, start, split, end = (dates[name] for name in ("warmup_start", "start", "oos_start", "end"))
    if not warmup < start < split < end:
        raise ValueError("Dates must be ordered warm-up, start, OOS start, end")
    is_end = split - pd.Timedelta(days=1)
    execution = Execution(**cfg["execution"])
    portfolio = Portfolio(**cfg["portfolio"])
    if (
        execution.signal_lag_sessions < 1
        or execution.distribution_cash_delay_days < 1
        or min(execution.cost_bps, execution.slippage_bps) < 0
        or execution.friction >= 1
    ):
        raise ValueError("Invalid lag or execution friction")

    symbols, risk_free = cfg["universe"], cfg["risk_free"]
    download_symbols = [*symbols, risk_free]
    if len(symbols) < 2 or len(set(download_symbols)) != len(download_symbols):
        raise ValueError("Use at least two distinct ETFs and a separate risk-free symbol")
    if any(not symbol.isascii() or not symbol.isalpha() for symbol in download_symbols):
        raise ValueError("ETF symbols must consist of ASCII letters")
    raw_bars, fetched_at = fetch_raw_bars(download_symbols, warmup, end)
    market, risk_free_returns = prepare_market(raw_bars, symbols, risk_free, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC plus explicit ex-date distributions")

    is_forecasts = make_forecasts(market, cfg["model"], start, is_end, execution.signal_lag_sessions)
    variants = run_robustness(market, risk_free_returns, cfg, portfolio, execution, start, is_end, is_forecasts)
    forecasts = make_forecasts(market, cfg["model"], start, end, execution.signal_lag_sessions)
    daily_results = simulate(market, execution, start, end, forecasts, portfolio)
    benchmark = simulate(market, execution, start, end)

    results = {
        "strategy": cfg["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
    }
    for label, first, last in (("is", start, is_end), ("oos", split, end), ("full", start, end)):
        official_metrics = metrics(daily_results.loc[first:last], risk_free_returns)
        benchmark_metrics = metrics(benchmark.loc[first:last], risk_free_returns)
        if not official_metrics["n_trades"]:
            raise RuntimeError(f"No simulated fills in {label.upper()}")
        results[label] = official_metrics
        print(f"{label.upper()}: {json.dumps(official_metrics, allow_nan=False)}")
        print(f"BENCHMARK ETF_A EQUAL WEIGHT {label.upper()}: {json.dumps(benchmark_metrics, allow_nan=False)}")
        if label == "full":
            results["benchmark"] = benchmark_metrics
    print(f"PARAM_COMBOS_TRIED: {1 + variants}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    alarm(14 * 60)
    main()

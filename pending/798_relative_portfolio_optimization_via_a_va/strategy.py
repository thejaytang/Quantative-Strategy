"""Rolling ETF allocation with an empirical benchmark-relative chance constraint.

Paper: https://arxiv.org/abs/2503.20340
Full text: https://arxiv.org/pdf/2503.20340
Publication: https://doi.org/10.1007/s10203-025-00541-w

Method references, with an independent implementation:
PyPortfolioOpt EfficientCVaR (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
skfolio tracking-error example (BSD-3-Clause):
https://skfolio.org/auto_examples/mean_risk/plot_10_tracking_error.html
https://github.com/skfolio/skfolio/blob/main/LICENSE
https://pypi.org/project/skfolio/
yfinance daily history: https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
"""

import gzip
import json
import math
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import NamedTuple

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Distributions", "Stock Splits")
SESSIONS_PER_YEAR = 252


class Market(NamedTuple):
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray

    def through(self, date):
        stop = self.dates.searchsorted(date, side="right")
        return Market(*(field[:stop] for field in self))

    def close_gross_returns(self):
        # Reinvest ex-date distributions at the open. Yahoo already adjusts all fields for splits.
        daily_gross = np.full_like(self.closes, np.nan)
        daily_gross[1:] = (
            (1.0 + self.distributions[1:] / self.opens[1:])
            * (self.closes[1:] / self.closes[:-1])
        )
        return daily_gross


def read_config():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    symbols = [*cfg["universe"], cfg["risk_free_proxy"]]
    if len(symbols) != 4 or len(set(symbols)) != 4 or any(
        not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in symbols
    ):
        raise ValueError("Configure three distinct US ETF symbols and a separate BIL proxy.")
    if cfg["risk_free_proxy"] != "BIL" or set(cfg["benchmark_weights"]) != set(cfg["universe"]):
        raise ValueError("Use BIL and specify a benchmark weight for every strategy ETF.")
    benchmark = np.array([cfg["benchmark_weights"][ticker] for ticker in cfg["universe"]], dtype=float)
    if np.any(benchmark < 0) or not math.isclose(benchmark.sum(), 1.0, abs_tol=1e-12, rel_tol=0):
        raise ValueError("Benchmark weights must be long-only and sum to one.")
    for key in ("history_start", "backtest_start", "is_end", "backtest_end"):
        cfg[key] = pd.Timestamp(cfg[key])
    if not cfg["history_start"] < cfg["backtest_start"] < cfg["is_end"] < cfg["backtest_end"]:
        raise ValueError("Configure chronological history, backtest start, IS end and backtest end dates.")
    model = cfg["model"]
    if not (
        isinstance(cfg["signal_lag_sessions"], int) and cfg["signal_lag_sessions"] >= 1
        and isinstance(model["lookback_sessions"], int) and isinstance(model["scenario_sessions"], int)
        and 0 < model["scenario_sessions"] < model["lookback_sessions"]
        and isinstance(model["weight_grid_divisions"], int) and 2 <= model["weight_grid_divisions"] <= 200
    ):
        raise ValueError("Set a positive lag, a scenario shorter than the lookback, and 2–200 grid divisions.")
    robustness = cfg["robustness"]
    for key, variants in (("benchmark_fraction", robustness["benchmark_fractions"]),
                          ("confidence", robustness["confidences"])):
        values = [model[key], *variants]
        if len(variants) != 2 or len(set(values)) != len(values) or not all(0 < x <= 1 for x in values):
            raise ValueError(f"Set a default and two distinct sensitivity values in (0, 1] for {key}.")
    commission = cfg["execution"]["commission_bps"]
    slippage = cfg["execution"]["slippage_bps"]
    multiple = robustness["friction_multiple"]
    if not (commission >= 0 and slippage >= 0 and multiple > 1
            and 0 < (commission + slippage) * multiple < 10_000):
        raise ValueError("Configure positive combined trading friction below 10,000 bps even when stressed.")
    return cfg, symbols, benchmark / benchmark.sum()


def download_panel(symbols, start, end):
    columns = {}
    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as tmp:
        yf.set_tz_cache_location(tmp)
        for ticker in symbols:
            data = yf.Ticker(ticker).history(
                start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True, timeout=12,
            )
            if data.empty or not {"Open", "Close", "Dividends", "Stock Splits"}.issubset(data.columns):
                raise RuntimeError(f"yfinance returned incomplete prices or corporate actions for {ticker}.")
            data.index = data.index.tz_localize(None).normalize().rename("date")
            data["Distributions"] = data["Dividends"] + data.get("Capital Gains", 0.0)
            for field in FIELDS:
                columns[f"{ticker}.{field}"] = data[field]
    return pd.DataFrame(columns).sort_index()


def load_market(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    key = "_".join(("-".join(symbols), str(start.date()), str(end.date())))
    path = CACHE / f"yfinance_split_actions_{key}.csv.gz"
    cached = path.exists()
    if cached:
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            panel = pd.read_csv(source, index_col="date", parse_dates=["date"])
    else:
        panel = download_panel(symbols, start, end)
        fetched_at = datetime.now(timezone.utc)

    dates = panel.index
    opens, closes, distributions, splits = (
        panel[[f"{ticker}.{field}" for ticker in symbols]].to_numpy(dtype=float) for field in FIELDS
    )
    if (len(dates) < 2 or not dates.is_unique or not dates.is_monotonic_increasing
        or not start <= dates[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= dates[-1] <= end
        or not np.isfinite([opens, closes, distributions, splits]).all()
        or np.any(opens <= 0) or np.any(closes <= 0) or np.any(distributions < 0) or np.any(splits < 0)):
        raise ValueError("Require aligned, complete and valid prices and actions across the requested span.")
    if not cached:
        with NamedTemporaryFile(dir=CACHE, prefix=".prices-", delete=False) as pending:
            pending_path = Path(pending.name)
        try:
            with gzip.open(pending_path, "wt", encoding="utf-8") as target:
                target.write(fetched_at.isoformat() + "\n")
                panel.to_csv(target, index_label="date")
            pending_path.replace(path)
        finally:
            pending_path.unlink(missing_ok=True)

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC with distributions reinvested at the ex-date open")
    print("SPLIT_EVENTS: " + json.dumps(dict(zip(symbols, (splits > 0).sum(axis=0).tolist()))))
    return Market(dates, opens, closes, distributions)


def weight_grid(divisions, benchmark):
    weights = np.array([
        (first, second, divisions - first - second)
        for first in range(divisions + 1)
        for second in range(divisions - first + 1)
    ], dtype=float) / divisions
    # Place the exact benchmark first so a feasible candidate always exists and ties favor it.
    return np.vstack((benchmark, weights[np.any(weights != benchmark, axis=1)]))


def monthly_fills(dates, start):
    months = dates.to_period("M")
    return np.flatnonzero(np.r_[True, months[1:] != months[:-1]] & (dates >= start))


def select_weights(scenarios, grid, confidence, benchmark_fraction):
    candidate_gross = np.einsum("wa,sa->ws", grid, scenarios)
    threshold = benchmark_fraction * candidate_gross[0]
    failures = (candidate_gross < threshold).sum(axis=1)
    allowed_failures = len(scenarios) - math.ceil(confidence * len(scenarios))
    feasible = np.flatnonzero(failures <= allowed_failures)
    scores = np.log(candidate_gross).mean(axis=1)
    chosen = feasible[np.argmax(scores[feasible])]
    constrained = failures[np.argmax(scores)] > allowed_failures
    return grid[chosen], int(failures[chosen]), bool(constrained)


def build_targets(gross_returns, fills, lag, model, grid):
    lookback = model["lookback_sessions"]
    horizon = model["scenario_sessions"]
    targets, failures, constrained_count = {}, [], 0
    if not len(fills) or fills[0] - lag < lookback:
        raise ValueError("Require a scheduled fill and a full signal lookback before the first fill.")
    for fill in fills:
        signal_day = fill - lag
        window = gross_returns[signal_day - lookback + 1:signal_day + 1, :3]
        growth = np.vstack((np.ones(3), np.cumprod(window, axis=0)))
        scenarios = growth[horizon:] / growth[:-horizon]
        weights, fail_count, constrained = select_weights(
            scenarios, grid, model["confidence"], model["benchmark_fraction"],
        )
        targets[fill] = weights
        failures.append(fail_count / len(scenarios))
        constrained_count += constrained
    return targets, {"signals": len(targets), "constrained_signals": constrained_count,
                     "max_training_failure_rate": max(failures)}


def rebalance_at_open(positions, opening_prices, cash, weights, friction):
    opening_positions = positions * opening_prices
    opening_value = opening_positions.sum() + cash

    def trades_at(scale):
        desired = scale * weights
        trades = desired - opening_positions
        sold = -np.minimum(trades, 0.0).sum()
        bought = np.maximum(trades, 0.0).sum()
        traded = sold + bought
        remaining = (cash + sold) - (bought + traded * friction)
        return desired, trades, traded, remaining

    desired, trades, traded, remaining = trades_at(opening_value)
    if remaining < 0:
        # Keep the lower bracket affordable, including commissions and slippage on both sides.
        lower, upper = 0.0, opening_value
        for _ in range(52):
            midpoint = (lower + upper) / 2.0
            if trades_at(midpoint)[-1] >= 0:
                lower = midpoint
            else:
                upper = midpoint
        desired, trades, traded, remaining = trades_at(lower)
    if remaining < 0:
        raise RuntimeError("The opening transaction budget went below zero.")
    trade_count = int(np.count_nonzero(np.abs(trades) > opening_value * 1e-10))
    return desired / opening_prices, remaining, traded / opening_value, trade_count


def simulate(market, start, targets, friction):
    first = market.dates.searchsorted(start)
    positions = np.zeros(3)
    cash, previous_value = 1.0, 1.0
    daily_results = []
    for day in range(first, len(market.dates)):
        opening_prices = market.opens[day, :3]
        positions *= 1.0 + market.distributions[day, :3] / opening_prices
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, opening_prices, cash, targets[day], friction,
            )
        closing_value = positions @ market.closes[day, :3] + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(daily_results, index=market.dates[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metrics period needs at least two sessions.")
    excess = returns - risk_free.loc[daily.index].to_numpy()
    path = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualization = math.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() * annualization / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annualization / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, risk_free, is_end):
    return {
        "is": metrics(daily.loc[:is_end], risk_free),
        "oos": metrics(daily.loc[daily.index > is_end], risk_free),
        "full": metrics(daily, risk_free),
    }


def main():
    cfg, symbols, benchmark = read_config()
    market = load_market(symbols, cfg["history_start"], cfg["backtest_end"])
    start, is_end, lag = cfg["backtest_start"], cfg["is_end"], cfg["signal_lag_sessions"]
    model = cfg["model"]
    friction = (cfg["execution"]["commission_bps"] + cfg["execution"]["slippage_bps"]) / 10_000
    grid = weight_grid(model["weight_grid_divisions"], benchmark)

    is_market = market.through(is_end)
    is_gross = is_market.close_gross_returns()
    is_bil = pd.Series(is_gross[:, -1] - 1.0, index=is_market.dates)
    is_fills = monthly_fills(is_market.dates, start)
    is_targets, _ = build_targets(is_gross, is_fills, lag, model, grid)
    is_daily = simulate(is_market, start, is_targets, friction)
    print("ROBUSTNESS (IS ONLY)")
    print("default: " + json.dumps(metrics(is_daily, is_bil), allow_nan=False))
    trials = 1
    checks = cfg["robustness"]
    for key, values in (("benchmark_fraction", checks["benchmark_fractions"]),
                        ("confidence", checks["confidences"])):
        for value in values:
            targets, diagnostics = build_targets(is_gross, is_fills, lag, {**model, key: value}, grid)
            stress_daily = simulate(is_market, start, targets, friction)
            report = {**metrics(stress_daily, is_bil), **diagnostics}
            print(f"{key}={value}: " + json.dumps(report, allow_nan=False))
            trials += 1
    multiple = checks["friction_multiple"]
    stress_daily = simulate(is_market, start, is_targets, friction * multiple)
    print(f"commission_and_slippage_x{multiple:g}: " + json.dumps(metrics(stress_daily, is_bil), allow_nan=False))
    trials += 1

    gross = market.close_gross_returns()
    risk_free = pd.Series(gross[:, -1] - 1.0, index=market.dates)
    fills = monthly_fills(market.dates, start)
    targets, diagnostics = build_targets(gross, fills, lag, model, grid)
    daily = simulate(market, start, targets, friction)
    pd.testing.assert_frame_equal(daily.loc[:is_end], is_daily, check_exact=True)
    benchmark_daily = simulate(market, start, dict.fromkeys(fills, benchmark), friction)
    official = period_metrics(daily, risk_free, is_end)
    benchmark_periods = period_metrics(benchmark_daily, risk_free, is_end)
    if any(official[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy must have actual fills in both periods.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"LOOK_AHEAD_CHECK: close signal uses a {lag}-session lag; sizing uses the fill open; "
          "no release-lag inputs; split-consistent quotes with forward ex-date distributions; "
          "fixed model and exact IS prefix match against physically truncated data")
    print("OFFICIAL_CONSTRAINT: " + json.dumps(diagnostics, allow_nan=False))
    print("BENCHMARK_WEIGHTS: " + json.dumps(cfg["benchmark_weights"]))
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK_{period.upper()}: " + json.dumps(benchmark_periods[period], allow_nan=False))

    results = {
        "strategy": cfg["strategy"],
        "data_range": {
            "start": str(daily.index[0].date()),
            "end": str(daily.index[-1].date()),
            "is_end": str(is_daily.index[-1].date()),
            "oos_start": str(daily.index[len(is_daily)].date()),
        },
        **official,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_at_deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded its 14-minute runtime limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

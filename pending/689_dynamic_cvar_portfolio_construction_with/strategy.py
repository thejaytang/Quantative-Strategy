"""Monthly conditional CVaR allocation using rolling PCA and block bootstrap.

Paper: Sun, Wu and Yan (2023), https://arxiv.org/abs/2301.07318
Data-source note in the first version: https://arxiv.org/pdf/2301.07318v1
PyPortfolioOpt EfficientCVaR (MIT), sample CVaR formulation:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Riskfolio-Lib Tutorial 8 (BSD-3-Clause), PCA in a factor risk model:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%208%20-%20Portfolio%20Optimization%20using%20Risk%20Factors%20and%20Principal%20Components%20Regression%20%28PCR%29.ipynb
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
Related volatility-rescaling example, consulted for comparison:
https://raw.githubusercontent.com/rene-math97/factor-driven-cvar-portfolio/main/Phase2/2.3/Historical_Simulation_with_Volatility.py
Independent implementation with rolling ETF factors, SciPy LP and opening fills.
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
from scipy.optimize import linprog
from scipy.sparse import csc_matrix, eye, hstack
from sklearn.decomposition import PCA
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
FIELDS = ("Open", "Close", "Dividends", "Capital Gains")
PRICE_ADJUSTMENT = "yfinance auto_adjust=False, split-adjusted OHLC and explicit cash distributions"
SESSIONS_PER_YEAR = 252


def validate_history(frame, columns, start, end):
    frame = frame.reindex(columns=columns)
    dates = frame.index
    if frame.empty or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Daily observations are missing, duplicated or unordered")
    if (dates[0] < start or dates[-1] > end or dates[0] > start + pd.Timedelta(days=4)
            or dates[-1] < end - pd.Timedelta(days=4)):
        raise ValueError(f"Incomplete history for requested interval {start.date()} through {end.date()}")
    incomplete = ~np.isfinite(frame.to_numpy(dtype=float)).all(axis=0)
    if incomplete.any():
        raise ValueError(f"Incomplete daily fields: {list(columns[incomplete])}")
    prices = frame.loc[:, (slice(None), ["Open", "Close"])]
    distributions = frame.loc[:, (slice(None), ["Dividends", "Capital Gains"])]
    if (prices <= 0).to_numpy().any() or (distributions < 0).to_numpy().any():
        raise ValueError("Nonpositive prices or negative distributions in daily history")
    return frame


def load_history(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    query = f"yfinance-ohlc-actions-v1|{','.join(symbols)}|{start.date()}|{end.date()}"
    key = hashlib.sha256(query.encode()).hexdigest()[:16]
    cache = cache_dir / f"history_{key}.csv"
    columns = pd.MultiIndex.from_product([symbols, FIELDS], names=["Ticker", "Price"])
    if cache.exists():
        with cache.open(encoding="utf-8") as handle:
            fetched = handle.readline().strip().removeprefix("# ")
            datetime.fromisoformat(fetched)
            frame = pd.read_csv(handle, header=[0, 1], index_col=0)
        frame.index = pd.DatetimeIndex(frame.index)
        return validate_history(frame, columns, start, end), fetched

    request = dict(start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                   auto_adjust=False, actions=True, ignore_tz=True, group_by="ticker",
                   progress=False, timeout=15)
    with TemporaryDirectory(dir=cache_dir, prefix="yf_") as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        frame = yf.download(list(symbols), **request)
        if frame is None or frame.empty:
            frame = yf.download(list(symbols), threads=False, **request)
        if frame is None or frame.empty:
            raise RuntimeError("yfinance returned no daily history")
        frame = frame.reindex(columns=columns)
        missing = [symbol for symbol in symbols if frame[symbol].isna().any().any()]
        if missing:
            retry = yf.download(missing, threads=False, **request)
            if retry is not None and not retry.empty:
                frame = frame.combine_first(retry.reindex(columns=columns)).sort_index()
    frame = validate_history(frame, columns, start, end)
    fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as handle:
        temp_path = Path(handle.name)
        try:
            handle.write(f"# {fetched}\n")
            frame.to_csv(handle, float_format="%.17g", date_format="%Y-%m-%d")
            handle.close()
            temp_path.replace(cache)
        finally:
            temp_path.unlink(missing_ok=True)
    return frame, fetched


def block_sums(shocks, starts, lengths):
    prefix = np.vstack([np.zeros(shocks.shape[1]), np.cumsum(shocks, axis=0)])
    return (prefix[starts + lengths] - prefix[starts]).sum(axis=1)


def monthly_scenarios(window, model, signal_day, paired_blocks):
    warmup = model["volatility_seed_sessions"]
    decay = 0.5 ** (1 / model["volatility_half_life"])
    variance = np.mean(window[:warmup] ** 2, axis=0)
    innovations = np.empty_like(window[warmup:])
    for i, observed in enumerate(window[warmup:]):
        innovations[i] = observed / np.sqrt(np.maximum(variance, 1e-12))
        variance = decay * variance + (1 - decay) * observed ** 2
    forecast_scale = np.sqrt(np.maximum(variance, 1e-12))

    pca = PCA(n_components=model["factors"], svd_solver="full")
    scores = pca.fit_transform(innovations)
    residuals = innovations - pca.inverse_transform(scores)
    # Remove the estimated daily location before resampling the shocks.
    scores -= scores.mean(axis=0)
    residuals -= residuals.mean(axis=0)

    horizon = model["horizon_sessions"]
    block = model["block_sessions"]
    lengths = np.minimum(block, horizon - np.arange(0, horizon, block))
    seed = np.random.SeedSequence([model["seed"], signal_day.toordinal()])
    rng = np.random.default_rng(seed)
    draw_shape = (model["scenarios"], len(lengths))
    start_limits = len(innovations) - lengths + 1
    factor_starts = rng.integers(start_limits, size=draw_shape)
    residual_starts = factor_starts if paired_blocks else rng.integers(start_limits, size=draw_shape)
    common = block_sums(scores, factor_starts, lengths) @ pca.components_
    specific = block_sums(residuals, residual_starts, lengths)
    return np.expm1((common + specific) * forecast_scale)


def minimum_cvar(scenarios, confidence, max_weight):
    count, assets = scenarios.shape
    # Variables are weights, the loss threshold, and one excess loss per scenario.
    # Work in percentage points to improve numerical scaling.
    tail_constraints = hstack([
        csc_matrix(-100 * scenarios), csc_matrix(-np.ones((count, 1))), -eye(count, format="csc")
    ], format="csc")
    objective = np.r_[np.zeros(assets), 1, np.full(count, 1 / ((1 - confidence) * count))]
    budget = np.r_[np.ones(assets), np.zeros(count + 1)][None, :]
    solved = linprog(objective, A_ub=tail_constraints, b_ub=np.zeros(count),
                     A_eq=budget, b_eq=[1],
                     bounds=[(0, max_weight)] * assets + [(None, None)] + [(0, None)] * count,
                     method="highs-ipm", options={"time_limit": 5.0})
    if not solved.success:
        raise RuntimeError(f"CVaR optimizer failed: {solved.message}")
    weights = np.clip(solved.x[:assets], 0, max_weight)
    return weights / weights.sum()


def monthly_signals(dates, start, lag):
    dates_by_fill = {}
    for i in range(1, len(dates) - lag + 1):
        if dates[i].month != dates[i - 1].month and dates[i + lag - 1] >= start:
            dates_by_fill[dates[i + lag - 1]] = dates[i - 1]
    return dates_by_fill


def make_targets(log_returns, dates_by_fill, model, paired_blocks=False):
    targets = {}
    lookback = model["lookback_sessions"]
    for fill_day, signal_day in dates_by_fill.items():
        window = log_returns.loc[:signal_day].tail(lookback).to_numpy()
        if len(window) != lookback or not np.isfinite(window).all():
            raise ValueError(f"Insufficient pre-fill history for signal on {signal_day.date()}")
        scenarios = monthly_scenarios(window, model, signal_day, paired_blocks)
        targets[fill_day] = minimum_cvar(scenarios, model["cvar_confidence"], model["max_weight"])
    return targets


def rebalance_at_open(positions, cash, open_prices, weights, friction):
    existing = positions * open_prices
    liquid = cash + existing.sum()
    low, high = 0.0, liquid
    # Find the largest affordable target exposure including costs on both sides.
    for _ in range(52):
        exposure = (low + high) / 2
        desired = exposure * weights
        traded = np.abs(desired - existing).sum()
        if desired.sum() + friction * traded <= liquid:
            low = exposure
        else:
            high = exposure
    desired = low * weights
    changes = np.abs(desired - existing)
    traded = changes.sum()
    remaining = liquid - (desired.sum() + friction * traded)
    if remaining < 0:
        raise RuntimeError("Opening rebalance produced negative cash")
    trades = int(np.count_nonzero(changes > 1e-10 * liquid))
    return desired / open_prices, remaining, traded, trades


def backtest(opens, closes, distributions, sample, targets, friction, delay):
    positions = np.zeros(opens.shape[1])
    value = cash = 1.0
    pending_payouts = deque()
    pending_total = 0.0
    rows = []
    for day, open_prices, close_prices, payouts in zip(
        sample, opens.loc[sample].to_numpy(), closes.loc[sample].to_numpy(),
        distributions.loc[sample].to_numpy(), strict=True,
    ):
        while pending_payouts and pending_payouts[0][0] <= day:
            _, amount = pending_payouts.popleft()
            cash += amount
            pending_total -= amount
        # Ex-date payouts belong to the positions carried into the session.
        payout = float(positions @ payouts)
        if payout:
            pending_payouts.append((day + delay, payout))
            pending_total += payout
        opening_value = cash + positions @ open_prices + pending_total
        traded = trades = 0
        if day in targets:
            positions, cash, traded, trades = rebalance_at_open(
                positions, cash, open_prices, targets[day], friction
            )
        new_value = cash + positions @ close_prices + pending_total
        rows.append((new_value / value - 1, traded / opening_value, trades))
        value = new_value
    return pd.DataFrame(rows, index=sample, columns=["daily_return", "turnover", "n_trades"])


def summarize(label, daily_results, bill_returns):
    returns = daily_results["daily_return"].to_numpy()
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    std = float(returns.std(ddof=1))
    excess_std = float(excess.std(ddof=1))
    result = {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(std * annualizer),
        "sharpe": float(annualizer * returns.mean() / std) if std else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_std) if excess_std else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }
    first, last = daily_results.index[[0, -1]]
    print(f"{label} {first.date()}..{last.date()} {json.dumps(result, allow_nan=False)}", flush=True)
    return result


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    reference = config["cash_reference"]
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    dates = config["dates"]
    source_start, start, is_end, end = (pd.Timestamp(dates[k]) for k in ("data_start", "start", "is_end", "end"))
    if not source_start < start <= is_end < end:
        raise ValueError("Expected data warmup, IS and OOS in chronological order")
    if len(set(universe + [reference])) != len(universe) + 1 or not universe:
        raise ValueError("Expected unique allocation symbols and a separate cash reference")
    if not (0 < model["max_weight"] <= 1 and len(universe) * model["max_weight"] >= 1):
        raise ValueError("Weight cap must permit a fully invested long-only target")
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost + slippage) / 10_000
    lag, delay_days = execution["lag_sessions"], execution["distribution_delay_days"]
    if min(cost, slippage) < 0 or friction >= 1 or lag < 1 or delay_days < 1:
        raise ValueError("Invalid opening execution settings")
    delay = pd.Timedelta(days=delay_days)

    history, fetched = load_history(universe + [reference], source_start, end)
    opens = history.xs("Open", axis=1, level="Price")[universe]
    all_closes = history.xs("Close", axis=1, level="Price")
    all_payouts = (history.xs("Dividends", axis=1, level="Price")
                   + history.xs("Capital Gains", axis=1, level="Price"))
    closes, payouts = all_closes[universe], all_payouts[universe]
    daily_growth = (all_closes + all_payouts) / all_closes.shift(1)
    log_returns = np.log(daily_growth[universe]).iloc[1:]
    bill_returns = daily_growth[reference] - 1
    sample = closes.loc[start:end].index
    is_dates, oos_dates = sample[sample <= is_end], sample[sample > is_end]
    if min(len(is_dates), len(oos_dates)) < 2:
        raise ValueError("IS and OOS both require at least two daily observations")

    print(f"DATA_FETCHED_AT: {fetched}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    is_signals = monthly_signals(closes.loc[:is_end].index, start, lag)
    if not is_signals:
        raise ValueError("IS requires opening rebalances")
    is_log_returns = log_returns.loc[:is_end]

    print("ROBUSTNESS (IS only)", flush=True)
    official_is_targets = make_targets(is_log_returns, is_signals, model)
    official_is = backtest(opens, closes, payouts, is_dates, official_is_targets, friction, delay)
    summarize("IS default", official_is, bill_returns)
    trials = 1
    for parameter in ("factors", "cvar_confidence"):
        for value in robustness[parameter]:
            variant = {**model, parameter: value}
            targets = make_targets(is_log_returns, is_signals, variant)
            daily_results = backtest(opens, closes, payouts, is_dates, targets, friction, delay)
            summarize(f"IS {parameter}={value}", daily_results, bill_returns)
            trials += 1
    if robustness["paired_blocks"]:
        targets = make_targets(is_log_returns, is_signals, model, paired_blocks=True)
        daily_results = backtest(opens, closes, payouts, is_dates, targets, friction, delay)
        summarize("IS paired block bootstrap", daily_results, bill_returns)
        trials += 1

    all_signals = monthly_signals(closes.index, start, lag)
    oos_signals = {fill: day for fill, day in all_signals.items() if fill > is_end}
    if not oos_signals:
        raise ValueError("OOS requires opening rebalances")
    targets = official_is_targets | make_targets(log_returns, oos_signals, model)
    daily_results = backtest(opens, closes, payouts, sample, targets, friction, delay)
    pd.testing.assert_frame_equal(daily_results.loc[is_dates], official_is, check_exact=True)
    equal_weight = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(all_signals, equal_weight)
    benchmark = backtest(opens, closes, payouts, sample, benchmark_targets, friction, delay)
    first_fill = min(all_signals)
    print(f"EXECUTION: signal {all_signals[first_fill].date()} close, first fill {first_fill.date()} open, "
          f"lag {lag} session(s), cost {cost:g} bps and slippage {slippage:g} bps per side", flush=True)
    print(f"PARAM_COMBOS_TRIED: {trials}", flush=True)
    results = {
        "strategy": config["strategy"],
        "data_range": [str(sample[0].date()), str(sample[-1].date())],
        "is": summarize("IS", daily_results.loc[is_dates], bill_returns),
        "oos": summarize("OOS", daily_results.loc[oos_dates], bill_returns),
        "full": summarize("FULL", daily_results, bill_returns),
        "benchmark": summarize("BENCHMARK monthly equal weight", benchmark, bill_returns),
    }
    if min(results[p]["n_trades"] for p in ("is", "oos", "full", "benchmark")) <= 0:
        raise RuntimeError("Expected simulated opening fills in every reported period")
    print("RUN_STATUS: 已回测 | 确有交易（模拟成交） | 待审", flush=True)
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(840)
    main()

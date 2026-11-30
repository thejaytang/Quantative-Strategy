"""Monthly adaptive expected-return allocation on public ETF bars.

Paper: https://arxiv.org/abs/2409.13608
Method references, with independent implementation:
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
PyPortfolioOpt package: https://pypi.org/project/pyportfolioopt/
QuantConnect LEAN (Apache-2.0): https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
QuantConnect LEAN optimizer: https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MinimumVariancePortfolioOptimizer.py
"""

import gzip
import json
import signal
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import Bounds, LinearConstraint, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


def load_prices(config):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    yf.config.debug.hide_exceptions = False
    start, end = config["data_start"], config["end"]
    symbols = config["universe"]
    frames, timestamps = {}, []
    for symbol in symbols:
        path = cache / f"yf_ohlc_actions_v1_{symbol}_{start}_{end}.json.gz"
        new_snapshot = not path.exists()
        if new_snapshot:
            bars = yf.Ticker(symbol).history(
                start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False, timeout=10,
            )
            if bars.empty:
                raise ValueError(f"{symbol}: no daily bars returned by yfinance")
            if "Capital Gains" not in bars:
                bars["Capital Gains"] = 0.0
            bars = bars.loc[:, PRICE_FIELDS]
            bars.index = bars.index.tz_localize(None)
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        else:
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                snapshot = json.load(stream)
            fetched_at = snapshot["fetched_at"]
            bars = pd.DataFrame(snapshot["bars"], index=pd.to_datetime(snapshot["dates"]))

        if (bars.empty or bars.index.has_duplicates or not bars.index.is_monotonic_increasing
                or not start <= bars.index[0].date() <= start + timedelta(days=7)
                or not end - timedelta(days=7) <= bars.index[-1].date() <= end
                or not np.isfinite(bars[PRICE_FIELDS].to_numpy()).all()
                or (bars[["Open", "Close"]] <= 0.0).any().any()
                or (bars[["Dividends", "Capital Gains", "Stock Splits"]] < 0.0).any().any()):
            raise ValueError(f"{symbol}: incomplete or invalid daily bars")
        if frames and not bars.index.equals(frames[symbols[0]].index):
            raise ValueError(f"{symbol}: session index differs from {symbols[0]}")
        check_split_basis(symbol, bars)
        if new_snapshot:
            snapshot = {
                "fetched_at": fetched_at,
                "dates": bars.index.strftime("%Y-%m-%d").tolist(),
                "bars": bars.to_dict(orient="list"),
            }
            with NamedTemporaryFile(dir=cache, delete=False) as temporary:
                temporary_path = Path(temporary.name)
            try:
                with gzip.open(temporary_path, "wt", encoding="utf-8") as stream:
                    json.dump(snapshot, stream, allow_nan=False, separators=(",", ":"))
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)
        frames[symbol] = bars
        timestamps.append(fetched_at)

    panel = pd.concat(frames, axis=1).swaplevel(axis=1)
    opened, closed = panel["Open"], panel["Close"]
    distributions = panel["Dividends"] + panel["Capital Gains"]
    return opened, closed, distributions, max(timestamps)


def check_split_basis(symbol, bars):
    ratios = bars["Stock Splits"].replace(0.0, 1.0)
    split_move = -np.log(ratios)
    overnight_move = np.log(bars["Open"] / bars["Close"].shift())
    unadjusted = ((split_move.abs() >= np.log(1.25))
                  & ((overnight_move - split_move).abs() < split_move.abs() / 2.0))
    if unadjusted.any():
        raise ValueError(f"{symbol}: likely unadjusted split on {bars.index[unadjusted][0].date()}")


def buy_and_sell(positions, cash, target, opened, commission_rate, slippage_rate):
    current = positions * opened
    pre_fill = float(current.sum() + cash)
    desired = pre_fill * target - current
    desired[np.abs(desired) <= pre_fill * 1e-10] = 0.0
    sells = np.maximum(-desired, 0.0)
    buys = np.maximum(desired, 0.0)
    rate = commission_rate + slippage_rate
    available = cash + float(sells.sum()) * (1.0 - rate)
    buy_cost = float(buys.sum()) * (1.0 + rate)
    if buy_cost > available:
        buys *= available / buy_cost
    traded = float((sells + buys).sum())
    cash_after = available - float(buys.sum()) * (1.0 + rate)
    new_positions = (current - sells + buys) / opened
    if cash_after < -pre_fill * 1e-12 or np.any(new_positions < 0.0):
        raise RuntimeError("Open execution breached the cash or long-only constraint")
    expected_value = pre_fill - traded * rate
    if not np.isclose(new_positions @ opened + cash_after, expected_value, rtol=1e-12, atol=0):
        raise RuntimeError("Open execution failed the transaction-cost reconciliation")
    n_trades = int(np.count_nonzero((sells + buys) > pre_fill * 1e-10))
    return new_positions, max(0.0, cash_after), traded / pre_fill, n_trades


def weights_for_window(window, model):
    """Solve the long-only form of paper equation (7) after eliminating rho."""
    expected = window.mean(axis=0) * 12.0
    centered = window - window.mean(axis=0)
    covariance = centered.T @ centered / len(window)
    shrink = model["covariance_shrinkage"]
    covariance = (1.0 - shrink) * covariance + shrink * np.diag(np.diag(covariance))
    covariance /= max(float(np.diag(covariance).mean()), 1e-12)

    n_assets = len(expected)
    cap = model["max_weight"]
    asset_min = np.zeros(n_assets)
    asset_max = np.full(n_assets, cap)
    joint_budget = LinearConstraint(np.ones(n_assets), 1.0, 1.0)
    constraints = [joint_budget]
    initial = np.full(n_assets, 1.0 / n_assets)
    floor = model["annual_return_floor"]
    ceiling = model["annual_return_ceiling"]
    clipped = False
    if floor is not None:
        budget_order = np.clip(1.0 - cap * np.arange(n_assets), 0.0, cap)
        order = np.argsort(expected, kind="stable")
        low_weights, high_weights = np.empty(n_assets), np.empty(n_assets)
        low_weights[order] = budget_order
        high_weights[order[::-1]] = budget_order
        attainable_min, attainable_max = expected @ low_weights, expected @ high_weights
        clipped = ceiling < attainable_min or floor > attainable_max
        width = attainable_max - attainable_min
        if width > 1e-10:
            lower, upper = np.clip([floor, ceiling], attainable_min, attainable_max)
            if lower == attainable_max or upper == attainable_min:
                # At an endpoint only assets tied at the marginal return can vary.
                prefer_high = lower == attainable_max
                ranked = order[::-1] if prefer_high else order
                marginal = expected[ranked[np.count_nonzero(budget_order) - 1]]
                better = expected > marginal if prefer_high else expected < marginal
                asset_min[better] = cap
                asset_max[~(better | (expected == marginal))] = 0.0
                initial = high_weights if prefer_high else low_weights
                if np.count_nonzero(expected == marginal) == 1:
                    return initial, bool(clipped)
            else:
                scale = max(float(np.ptp(expected)), 1e-10)
                constraints.append(LinearConstraint(
                    (expected - attainable_min) / scale,
                    (lower - attainable_min) / scale, (upper - attainable_min) / scale,
                ))
                blend = ((lower + upper) / 2.0 - attainable_min) / width
                initial = (1.0 - blend) * low_weights + blend * high_weights

    result = minimize(
        lambda weights: float(weights @ covariance @ weights), initial,
        jac=lambda weights: 2.0 * (covariance @ weights), method="SLSQP",
        bounds=Bounds(asset_min, asset_max), constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = np.clip(result.x, asset_min, asset_max)
    if not result.success or abs(weights.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Adaptive allocation solver failed: {result.message}")
    weights /= weights.sum()
    for constraint in constraints:
        exposure = constraint.A @ weights
        if np.any(exposure < constraint.lb - 1e-8) or np.any(exposure > constraint.ub + 1e-8):
            raise RuntimeError("Adaptive allocation solver returned an infeasible weight vector")
    return weights, bool(clipped)


def daily_gross_returns(opened, closed, distributions):
    return (opened + distributions) / closed.shift(1) * (closed / opened)


def plan_rebalances(daily_gross, config, model):
    dates = daily_gross.index
    months = dates.to_period("M")
    monthly_returns = daily_gross.groupby(months).prod().iloc[1:] - 1.0
    first_fill = int(dates.searchsorted(pd.Timestamp(config["start"])))
    lookback = model["lookback_months"]
    lag = config["signal_lag_sessions"]
    plans = {}
    clipped_count = 0
    for signal_day in np.flatnonzero(months[:-1] != months[1:]):
        fill_day = signal_day + lag
        if not first_fill <= fill_day < len(dates):
            continue
        window = monthly_returns.loc[:months[signal_day]].tail(lookback)
        if len(window) != lookback:
            raise ValueError(f"Insufficient warm-up for {dates[fill_day].date()}")
        try:
            weights, clipped = weights_for_window(window.to_numpy(), model)
        except RuntimeError as error:
            raise RuntimeError(f"{dates[signal_day].date()}: {error}") from error
        plans[fill_day] = weights
        clipped_count += clipped
    if not plans:
        raise ValueError("No eligible rebalances")
    return plans, clipped_count


def replay(opened, closed, distributions, plans, config, cost_multiplier=1.0):
    dates = opened.index
    first_fill = int(dates.searchsorted(pd.Timestamp(config["start"])))
    open_array, close_array, dist_array = (bars.to_numpy() for bars in (opened, closed, distributions))
    positions = np.zeros(opened.shape[1])
    cash, previous_value = 1.0, 1.0
    commission = config["commission_bps"] * cost_multiplier / 10_000.0
    slippage = config["slippage_bps"] * cost_multiplier / 10_000.0
    rows = []
    for day in range(first_fill, len(dates)):
        prices_at_open = open_array[day]
        # Total-return convention: only prior-close positions earn ex-date distributions.
        positions *= 1.0 + dist_array[day] / prices_at_open
        turnover, trades = 0.0, 0
        if day in plans:
            positions, cash, turnover, trades = buy_and_sell(
                positions, cash, plans[day], prices_at_open, commission, slippage,
            )
        close_value = float(positions @ close_array[day] + cash)
        rows.append((close_value / previous_value - 1.0, turnover, trades, cash))
        previous_value = close_value
    return pd.DataFrame(rows, index=dates[first_fill:], columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualization * volatility),
        "sharpe": float(annualization * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": (
            float(annualization * excess.mean() / excess_volatility) if excess_volatility else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    model = config["model"]
    checks = config["robustness"]
    symbols = config["universe"]
    count = len(symbols)
    if (count < 2 or len(set(symbols)) != count or config["risk_free"] not in symbols
            or not config["data_start"] < config["start"] <= config["is_end"] < config["end"]
            or type(config["signal_lag_sessions"]) is not int or config["signal_lag_sessions"] < 1
            or not 1.0 / count < model["max_weight"] <= 1.0
            or not 0.0 <= model["covariance_shrinkage"] <= 1.0
            or model["annual_return_floor"] >= model["annual_return_ceiling"]
            or min(config["commission_bps"], config["slippage_bps"]) < 0
            or not 0 < checks["cost_multiplier"]
            or max(1.0, checks["cost_multiplier"]) * (config["commission_bps"] + config["slippage_bps"]) >= 10_000):
        raise ValueError("Invalid dates, symbols, model bounds, lag or transaction costs")

    variants = [
        ("default", model, 1.0),
        *((f"lookback_{value}m", {**model, "lookback_months": value}, 1.0)
          for value in checks["lookback_months"]),
        *((f"floor_{value:g}", {**model, "annual_return_floor": value}, 1.0)
          for value in checks["annual_return_floor"]),
        ("no_return_band", {**model, "annual_return_floor": None, "annual_return_ceiling": None}, 1.0),
        ("higher_cost", model, checks["cost_multiplier"]),
    ]
    if len({(tuple(settings.items()), multiplier) for _, settings, multiplier in variants}) != len(variants):
        raise ValueError("Parameter variants must be distinct")
    for _, settings, _ in variants:
        if (type(settings["lookback_months"]) is not int or settings["lookback_months"] < 2
                or (settings["annual_return_floor"] is not None
                    and settings["annual_return_floor"] >= settings["annual_return_ceiling"])):
            raise ValueError("Invalid return band or lookback variant")

    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="yf-session-", dir=cache) as session_cache:
        yf.set_tz_cache_location(session_cache)
        opened, closed, distributions, fetched_at = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted open and close, "
          "ex-date distributions reinvested at the open")
    cut = pd.Timestamp(config["is_end"])
    is_bars = tuple(bars.loc[:cut] for bars in (opened, closed, distributions))
    is_gross = daily_gross_returns(*is_bars)
    is_risk_free = is_gross[config["risk_free"]] - 1.0
    in_sample = {}
    print("ROBUSTNESS (IS only)")
    for label, settings, multiplier in variants:
        plans, clipped = plan_rebalances(is_gross, config, settings)
        results = replay(*is_bars, plans, config, multiplier)
        in_sample[label] = results
        summary = metrics(results, is_risk_free)
        print(f"{label}: {json.dumps(summary, allow_nan=False)} "
              f"rebalance_count={len(plans)} unattainable_band_count={clipped}")
    print(f"PARAM_COMBOS_TRIED: {len(variants)}")

    gross = daily_gross_returns(opened, closed, distributions)
    risk_free = gross[config["risk_free"]] - 1.0
    plans, clipped = plan_rebalances(gross, config, model)
    full = replay(opened, closed, distributions, plans, config)
    pd.testing.assert_frame_equal(full.loc[:cut], in_sample["default"], check_exact=True)
    is_mask = full.index <= cut
    if full["cash"].min() < 0 or not full.loc[is_mask, "trades"].sum() or not full.loc[~is_mask, "trades"].sum():
        raise RuntimeError("Default run lacks fills or failed the cash check")

    equal_weights = np.full(count, 1.0 / count)
    benchmark = replay(opened, closed, distributions, dict.fromkeys(plans, equal_weights), config)
    result = {
        "strategy": config["strategy"],
        "data_range": [full.index[0].date().isoformat(), full.index[-1].date().isoformat()],
        "is": metrics(full.loc[is_mask], risk_free),
        "oos": metrics(full.loc[~is_mask], risk_free),
        "full": metrics(full, risk_free),
        "benchmark": metrics(benchmark, risk_free),
    }
    print(f"DEFAULT_REBALANCES: {len(plans)} UNATTAINABLE_BANDS: {clipped}")
    print("LOOKAHEAD_CHECK: monthly close to delayed open; ex-date actions; "
          "split-consistent open and close; exact independent IS replay match")
    for label in ("is", "oos", "full", "benchmark"):
        name = "BENCHMARK (monthly equal weight)" if label == "benchmark" else label.upper()
        print(f"{name}: {json.dumps(result[label], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(12 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

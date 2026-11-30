"""C211: long-only ETF adaptation of the static-plus-rotation hedge.

Paper: https://arxiv.org/abs/2607.06702
Author's synthetic experiments (MIT, design reference):
https://github.com/AlejandroRodriguezDominguez/Dynamic-Causal-Portfolio-Choice-Manifold-Hedging-and-the-Geometry-of-Information
https://doi.org/10.5281/zenodo.21226184
Quantopian rolling regressions (Apache-2.0, design reference):
https://github.com/quantopian/pyfolio/blob/master/pyfolio/timeseries.py
Independent implementation with no copied source code.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.linalg import null_space, orth
from scipy.optimize import LinearConstraint, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def prepare_prices(history, config):
    universe = config["universe"]
    factors = config["factors"]
    closes = history["Close"].sort_index()
    closes = closes.loc[closes[universe[0]].notna()]
    opens = history["Open"].reindex(closes.index)[universe]
    if closes.empty or not closes.index.is_unique:
        raise ValueError("Missing or duplicate session dates")
    if (closes.index[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7)
            or closes.index[-1] < pd.Timestamp(config["backtest_end"]) - pd.Timedelta(days=7)):
        raise ValueError("Price history does not cover requested dates")
    bond_etfs = factors["inflation_proxy"] + factors["credit_proxy"]
    etf_closes = closes[universe + bond_etfs + [config["risk_free"]]]
    for prices in (opens, etf_closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Missing or nonpositive ETF prices on the trading calendar")

    long_yield, short_yield = factors["yield_curve"]
    etf_returns = etf_closes.pct_change(fill_method=None)
    tip, nominal = factors["inflation_proxy"]
    high_yield, treasury = factors["credit_proxy"]
    shocks = pd.DataFrame({
        "yield_curve": (closes[long_yield] - closes[short_yield]).diff(),
        "inflation_proxy": etf_returns[tip] - etf_returns[nominal],
        "credit_proxy": etf_returns[high_yield] - etf_returns[treasury],
    })
    # An absent Treasury quote also invalidates the next one-session difference.
    samples = pd.concat([shocks, etf_returns[universe]], axis=1).dropna()
    if not np.isfinite(samples.to_numpy()).all():
        raise ValueError("Nonfinite macro shock or ETF return")
    return opens, closes[universe], etf_returns[config["risk_free"]], samples


def load_prices(config):
    tickers = sorted(set(config["universe"] + [config["risk_free"]]
                         + [ticker for pair in config["factors"].values() for ticker in pair]))
    start = config["data_start"]
    end = (pd.Timestamp(config["backtest_end"]) + pd.Timedelta(days=1)).date().isoformat()
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(json.dumps([tickers, start, end]).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_adjusted_ohlc_{cache_key}.csv"
    if cache_path.exists():
        with cache_path.open() as source:
            fetched_at = source.readline().strip()
            history = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return prepare_prices(history, config), fetched_at

    # Keep yfinance's working files local and transient. Cache only market prices.
    with TemporaryDirectory(dir=cache_dir, prefix=".yahoo_") as vendor_cache:
        yf.set_tz_cache_location(vendor_cache)
        history = yf.download(tickers, start=start, end=end, auto_adjust=True,
                              multi_level_index=True, progress=False, threads=4, timeout=12)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    history = history[["Open", "Close"]]
    prepared = prepare_prices(history, config)
    with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as target:
        temporary_path = Path(target.name)
        target.write(fetched_at + "\n")
        history.to_csv(target)
    temporary_path.replace(cache_path)
    return prepared, fetched_at


def fit_window(samples, end, length):
    window = samples[end - length:end]
    x = window[:, :3] - window[:, :3].mean(axis=0)
    y = window[:, 3:] - window[:, 3:].mean(axis=0)
    scale = x.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("Degenerate driver variation in rolling sample")
    shocks = x / scale
    estimates, _, rank, _ = np.linalg.lstsq(shocks, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Collinear macro drivers in rolling sample")
    residual = y - shocks @ estimates
    return estimates.T, scale, shocks.T @ shocks / (length - 1), residual.var(axis=0, ddof=1)


def target_weights(current_fit, past_fit, model):
    loadings, scale, driver_cov, residual_var = current_fit
    asset_count = len(loadings)
    weights_equal = np.full(asset_count, 1.0 / asset_count)
    cap = model["max_weight"]
    covariance = loadings @ driver_cov @ loadings.T + np.diag(residual_var)
    variance_scale = np.trace(covariance) / asset_count
    risk = covariance / variance_scale
    regularizer = model["diversification_penalty"]

    def static_value(weights):
        deviation = weights - weights_equal
        return 0.5 * (weights @ risk @ weights + regularizer * (deviation @ deviation))

    static_fit = minimize(
        static_value, weights_equal,
        jac=lambda w: risk @ w + regularizer * (w - weights_equal),
        method="SLSQP", bounds=[(0, cap)] * asset_count,
        constraints=[LinearConstraint(np.ones(asset_count), 1.0, 1.0)],
        options={"ftol": 1e-12},
    )
    if not static_fit.success:
        raise RuntimeError(f"Static optimization failed: {static_fit.message}")
    static = np.clip(static_fit.x, 0.0, cap)
    static /= static.sum()
    strength = model["hedge_strength"]
    if strength == 0:
        return static

    old_loadings, old_scale, _, _ = past_fit
    change = loadings - old_loadings * (scale / old_scale)
    span = orth(loadings)
    # Separate movement of the span from changes inside the current span.
    rotation = change - span @ (span.T @ change)
    forecast = loadings + rotation
    future_risk = forecast @ driver_cov @ forecast.T / variance_scale

    # The overlay is fully funded and preserves all of the current factor betas.
    feasible = null_space(np.vstack([np.ones(asset_count), span.T]))
    if feasible.shape[1] == 0:
        return static
    curvature = feasible.T @ (risk + regularizer * np.eye(asset_count)
                              + strength * future_risk) @ feasible
    gradient = strength * (feasible.T @ future_risk @ static)
    overlay = minimize(
        lambda x: 0.5 * x @ curvature @ x + gradient @ x,
        np.zeros(feasible.shape[1]), jac=lambda x: curvature @ x + gradient,
        method="SLSQP", constraints=[LinearConstraint(feasible, -static, cap - static)],
        options={"ftol": 1e-12},
    )
    if not overlay.success:
        raise RuntimeError(f"Rotation optimization failed: {overlay.message}")
    weights = np.clip(static + feasible @ overlay.x, 0.0, cap)
    return weights / weights.sum()


def rebalance_schedule(index, backtest_start, execution_lag):
    month_numbers = index.year * 12 + index.month
    signal_rows = np.flatnonzero(month_numbers[:-1] != month_numbers[1:])
    fill_rows = signal_rows + execution_lag
    take = (fill_rows >= index.searchsorted(backtest_start)) & (fill_rows < len(index))
    return zip(signal_rows[take], fill_rows[take])


def build_targets(index, samples, schedule, factor_lag, model):
    targets = {}
    length = model["beta_window"]
    inputs = samples.to_numpy()
    for signal_row, fill_row in schedule:
        cutoff = signal_row - factor_lag
        old_cutoff = cutoff - model["rotation_lag_sessions"]
        if old_cutoff < 0:
            raise ValueError("Insufficient pre-sample sessions for rotation fit")
        ends = samples.index.searchsorted([index[cutoff], index[old_cutoff]], side="right")
        if ends[1] < length:
            raise ValueError("Insufficient complete pre-sample data for rolling regressions")
        current_fit = fit_window(inputs, ends[0], length)
        past_fit = fit_window(inputs, ends[1], length)
        targets[fill_row] = target_weights(current_fit, past_fit, model)
    return targets


def fill_at_open(positions, cash, target, friction):
    # Values and orders are in open dollars for fractional total-return units.
    opening_value = cash + positions.sum()
    trade = target * opening_value - positions
    sells = np.maximum(-trade, 0.0)
    requested_buys = np.maximum(trade, 0.0)
    cash += (1.0 - friction) * sells.sum()
    requested_funding = (1.0 + friction) * requested_buys.sum()
    fill_fraction = min(1.0, cash / requested_funding) if requested_funding else 0.0
    buys = requested_buys * fill_fraction
    cash -= (1.0 + friction) * buys.sum()
    if cash < -1e-12 * opening_value:
        raise ArithmeticError("Open fills require more cash than available")
    traded = buys + sells
    return (positions + buys - sells, max(cash, 0.0), traded.sum() / opening_value,
            np.count_nonzero(traded > 1e-10 * opening_value))


def simulate(opens, closes, targets, start, friction):
    first = opens.index.searchsorted(start)
    open_values = opens.to_numpy()
    close_values = closes.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = value = 1.0
    records = []
    for row in range(first, len(opens)):
        previous_value = value
        positions *= open_values[row] / close_values[row - 1]
        turnover, trades = 0.0, 0
        if row in targets:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, targets[row], friction)
        positions *= close_values[row] / open_values[row]
        value = cash + positions.sum()
        records.append((value / previous_value - 1.0, turnover, trades))
    return pd.DataFrame(records, columns=["return", "turnover", "trades"], index=opens.index[first:])


def sharpe(returns):
    daily_vol = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / daily_vol) if daily_vol > 0 else None


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two trading sessions")
    cash_returns = risk_free.reindex(returns.index)
    if cash_returns.isna().any():
        raise ValueError("Missing BIL reference returns")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(np.sqrt(SESSIONS_PER_YEAR) * returns.std(ddof=1)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - cash_returns),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    backtest_start = pd.Timestamp(config["backtest_start"])
    is_end = pd.Timestamp(config["is_end"])
    factor_lag = config["factor_lag_sessions"]
    fill_lag = config["execution_lag_sessions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    if not backtest_start < is_end < pd.Timestamp(config["backtest_end"]):
        raise ValueError("Require chronological, nonempty IS and OOS periods")
    if not (factor_lag >= 1 and fill_lag >= 1 and 0 <= friction < 1
            and min(config["cost_bps"], config["slippage_bps"]) >= 0):
        raise ValueError("Require positive lags and nonnegative execution friction below 100%")
    model = config["model"]

    (opens, closes, risk_free, samples), fetched_at = load_prices(config)
    if opens.index.searchsorted(backtest_start) == 0:
        raise ValueError("Need price history before the backtest start")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and dividend-adjusted total-return OHLC")

    print("ROBUSTNESS (IS ONLY)")
    opens_is = opens.loc[:is_end]
    closes_is = closes.loc[:is_end]
    samples_is = samples.loc[:is_end]
    risk_free_is = risk_free.loc[:is_end]
    schedule_is = list(rebalance_schedule(opens_is.index, backtest_start, fill_lag))
    trials = 0
    for variant in config["robustness"]:
        variant_cost = friction * variant.get("cost_multiplier", 1.0)
        if not 0 <= variant_cost < 1:
            raise ValueError(f"Invalid execution friction for {variant['name']}")
        targets = build_targets(opens_is.index, samples_is, schedule_is, factor_lag,
                                model | variant.get("model", {}))
        daily = simulate(opens_is, closes_is, targets, backtest_start, variant_cost)
        trials += 1
        print(variant["name"] + ": " + json.dumps(metrics(daily, risk_free_is), allow_nan=False))

    schedule = list(rebalance_schedule(opens.index, backtest_start, fill_lag))
    official_targets = build_targets(opens.index, samples, schedule, factor_lag, model)
    daily_results = simulate(opens, closes, official_targets, backtest_start, friction)
    trials += 1
    weights_equal = np.full(opens.shape[1], 1.0 / opens.shape[1])
    equal_targets = dict.fromkeys((fill_row for _, fill_row in schedule), weights_equal)
    benchmark = simulate(opens, closes, equal_targets, backtest_start, friction)

    sessions = daily_results.index
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": sessions[0].date().isoformat(), "end": sessions[-1].date().isoformat()},
    }
    for label, rows in (("is", sessions <= is_end), ("oos", sessions > is_end), ("full", slice(None))):
        result[label] = metrics(daily_results.loc[rows], risk_free)
        reference = metrics(benchmark.loc[rows], risk_free)
        print(f"{label.upper()} STRATEGY: " + json.dumps(result[label], allow_nan=False))
        print(f"{label.upper()} EQUAL-WEIGHT BENCHMARK: " + json.dumps(reference, allow_nan=False))
    result["benchmark"] = reference
    if min(result["is"]["n_trades"], result["oos"]["n_trades"]) <= 0:
        raise RuntimeError("An evaluation period contains no trades")
    print("LOOK_AHEAD_CHECK: past-only rolling fits, lagged public market closes, next-session open "
          "sizing, split/dividend-adjusted price ratios, and IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测 · 待审")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

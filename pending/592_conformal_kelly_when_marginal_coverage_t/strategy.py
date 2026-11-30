"""Long-only implementation of Ryan (2026), Conformal Kelly.

Paper: https://arxiv.org/abs/2608.01494
Reproduction notes: https://arxiv.org/html/2608.01494v3#A1
Research references (ideas only):
MAPIE (BSD-3-Clause): https://github.com/scikit-learn-contrib/MAPIE/blob/master/mapie/regression/time_series_regression.py
https://mapie.readthedocs.io/en/stable/api/regression/
https://pypi.org/project/MAPIE/
opes (MIT): https://github.com/opes-core/opes/blob/main/opes/objectives/utility_theory.py
Yahoo price basis: https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html
"""

import json
import os
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"


def download_prices(universe, risk_free, start, end):
    symbols = [*universe, risk_free]
    # Keep anonymous downloader state in memory and persist only market data.
    yf.set_tz_cache_location(os.devnull)
    history = yf.download(
        symbols, start=start.date().isoformat(),
        end=(end + pd.Timedelta(days=1)).date().isoformat(),
        auto_adjust=False, actions=True, repair=False, group_by="ticker", interval="1d",
        progress=False, timeout=15, threads=4, ignore_tz=True,
    )
    if history.empty:
        raise RuntimeError("Yahoo Finance returned no data")
    series = {}
    for symbol in universe:
        bars = history[symbol]
        series[f"{symbol}_open"] = bars["Open"]
        series[f"{symbol}_close"] = bars["Close"]
        distributions = bars["Dividends"].fillna(0.0)
        if "Capital Gains" in bars:
            distributions = distributions + bars["Capital Gains"].fillna(0.0)
        series[f"{symbol}_distribution"] = distributions
    series["risk_free_close"] = history[risk_free]["Adj Close"]
    return pd.DataFrame(series).sort_index()


def prepare_prices(prices, universe, dates):
    if prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("The price cache must have unique, ordered session dates")
    if not (dates["fetch_start"] <= prices.index[0] <= dates["fetch_start"] + pd.Timedelta(days=7)
            and dates["sample_end"] - pd.Timedelta(days=7) <= prices.index[-1] <= dates["sample_end"]):
        raise ValueError("Yahoo Finance data do not cover the requested dates")
    opens, closes = {}, {}
    for symbol in universe:
        opening = prices[f"{symbol}_open"]
        closing = prices[f"{symbol}_close"]
        distribution = prices[f"{symbol}_distribution"]
        if not (np.isfinite(opening).all() and opening.gt(0).all()
                and np.isfinite(closing).all() and closing.gt(0).all()
                and np.isfinite(distribution).all() and distribution.ge(0).all()):
            raise ValueError(f"Missing or invalid prices or distributions for {symbol}")

        # Reinvest today's ex-date distribution at today's open. The opening
        # index uses the previous index close and never uses today's close.
        overnight = (opening + distribution) / closing.shift(1)
        intraday = closing / opening
        close_relative = overnight * intraday
        close_relative.iloc[0] = intraday.iloc[0]
        total_close = close_relative.cumprod()
        total_open = total_close.shift(1) * overnight
        total_open.iloc[0] = 1.0
        opens[symbol], closes[symbol] = total_open, total_close

    proxy = prices["risk_free_close"]
    evaluation_start = proxy.index.searchsorted(dates["sample_start"])
    if not 0 < evaluation_start < len(proxy):
        raise ValueError("Both a warmup and an evaluation window are required")
    proxy = proxy.iloc[evaluation_start - 1:]
    if not (np.isfinite(proxy).all() and proxy.gt(0).all()):
        raise ValueError("Missing or invalid BIL observations in the evaluation window")
    return pd.DataFrame(opens), pd.DataFrame(closes), proxy.pct_change().iloc[1:]


def load_prices(universe, risk_free, dates):
    start, end = dates["fetch_start"], dates["sample_end"]
    key = "-".join([*universe, risk_free])
    path = CACHE / f"yfinance_split_adjusted_{key}_{start:%Y%m%d}_{end:%Y%m%d}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, index_col=0, parse_dates=[0])
        return (*prepare_prices(prices, universe, dates), fetched_at)

    prices = download_prices(universe, risk_free, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    prepared = prepare_prices(prices, universe, dates)
    CACHE.mkdir(exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(f"{fetched_at}\n")
            prices.to_csv(output)
            output.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return (*prepared, fetched_at)


def expanding_forecasts(closes, spec):
    daily_returns = closes.pct_change()
    momentum = [closes.pct_change(days) for days in spec["momentum_days"]]
    volatility = daily_returns.ewm(span=spec["volatility_span"], adjust=False).std()
    features = np.stack([*momentum, volatility], axis=-1)
    warmup = max(*spec["momentum_days"], 2)
    first = warmup + max(spec["horizons"]) + spec["min_train_rows"] - 1
    refit = spec["refit_days"]
    reference_days = spec["reference_days"]
    reference_outcome = daily_returns.rolling(reference_days).sum().shift(-reference_days)
    forecasts = []
    model = Ridge(alpha=spec["ridge_alpha"], solver="cholesky")
    for horizon in spec["horizons"]:
        outcomes = daily_returns.rolling(horizon).sum().shift(-horizon).to_numpy()
        prediction = np.full(closes.shape, np.nan)
        for as_of in range(first, len(closes), refit):
            # Last training row's outcome ends at this refit close.
            fit_stop = as_of - horizon + 1
            prediction_rows = slice(as_of, as_of + refit)
            for asset in range(closes.shape[1]):
                model.fit(features[warmup:fit_stop, asset], outcomes[warmup:fit_stop, asset])
                prediction[prediction_rows, asset] = model.predict(features[prediction_rows, asset])
        standardized = prediction * (reference_days / horizon)
        forecasts.append(pd.DataFrame(standardized, index=closes.index, columns=closes.columns))
    return forecasts, reference_outcome


def position_targets(forecasts, reference_outcome, reference_days, params):
    coverage = params["coverage"]
    window = params["calibration_days"]
    weighted_predictions, precisions = [], []
    for forecast in forecasts:
        landed = (reference_outcome - forecast).abs().shift(reference_days)
        width = landed.rolling(window).quantile(coverage).clip(lower=1e-8)
        precision = width.pow(-2)
        weighted_predictions.append(forecast * precision)
        precisions.append(precision)
    forecast = sum(weighted_predictions) / sum(precisions)

    landed = (reference_outcome - forecast).shift(reference_days)
    absolute = landed.abs()
    rolling = absolute.rolling(window).quantile(coverage)
    anchor = absolute.expanding(min_periods=window).quantile(coverage)
    refresh = anchor.iloc[::params["anchor_refit_days"]]
    anchor = refresh.reindex(anchor.index, method="ffill")
    anchor_weight = params["anchor_weight"]
    width = rolling.pow(1 - anchor_weight) * anchor.pow(anchor_weight)

    if params["sizing_scale"] == "residual_std":
        scale = landed.rolling(window).std().where(width.notna())
    else:
        scale = width / params["gaussian_scale"]
    fractional = params["kelly_fraction"] * forecast / scale.clip(lower=1e-8).pow(2)
    bounded = fractional.clip(lower=0, upper=params["per_asset_cap"])
    smoothed = bounded.rolling(params["sleeve_days"]).mean()
    gross = smoothed.sum(axis=1)
    targets = smoothed.div((gross / params["gross_cap"]).clip(lower=1), axis=0)
    return targets, forecast, width


def simulate(opens, closes, targets, params, start):
    # Ignore signals with no calibration history and shift completed signals to the fill row.
    scheduled = targets.shift(params["lag_sessions"]).loc[start:]
    evaluation = scheduled.index
    if scheduled.isna().any(axis=None):
        raise RuntimeError("Insufficient warmup to generate a complete target for every fill")
    opening_prices = opens.loc[evaluation].to_numpy()
    closing_prices = closes.loc[evaluation].to_numpy()
    fee_rate = (params["cost_bps"] + params["slippage_bps"]) / 10_000
    positions = np.zeros(opens.shape[1])
    cash, prior_value = 1.0, 1.0
    daily_results = []
    for opening, closing, weights in zip(opening_prices, closing_prices, scheduled.to_numpy(), strict=True):
        marked_positions = positions * opening
        opening_value = cash + marked_positions.sum()

        def budget(value):
            trade_amounts = np.abs(weights * value - marked_positions)
            return value + fee_rate * trade_amounts.sum() - opening_value

        after_fees = brentq(budget, 0.0, opening_value, xtol=1e-14)
        next_positions_value = weights * after_fees
        trade_amounts = np.abs(next_positions_value - marked_positions)
        cash = opening_value - fee_rate * trade_amounts.sum() - next_positions_value.sum()
        if cash < -1e-12 * opening_value:
            raise RuntimeError("Opening rebalance exceeded available cash")
        cash = max(cash, 0.0)
        positions = next_positions_value / opening

        closing_value = cash + positions @ closing
        trades = np.count_nonzero(trade_amounts > 1e-12 * opening_value)
        daily_results.append((closing_value / prior_value - 1, trade_amounts.sum() / opening_value, trades))
        prior_value = closing_value
    return pd.DataFrame(daily_results, index=evaluation, columns=["return", "turnover", "n_trades"])


def metrics(daily, proxy, sessions):
    returns = daily["return"].to_numpy()
    excess = returns - proxy.loc[daily.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(values[-1] ** (sessions / len(returns)) - 1),
        "ann_vol": float(vol * np.sqrt(sessions)),
        "sharpe": float(returns.mean() / vol * np.sqrt(sessions)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(sessions)) if excess_vol > 0 else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily["turnover"].mean() * sessions),
        "n_trades": int(daily["n_trades"].sum()),
    }


def summarize(daily, proxy, dates, sessions):
    return {
        "is": metrics(daily.loc[:dates["is_end"]], proxy, sessions),
        "oos": metrics(daily.loc[dates["oos_start"]:], proxy, sessions),
        "full": metrics(daily, proxy, sessions),
    }


def interval_coverage(errors, widths, horizon):
    # Origins and maturities are both required to be inside the reported period.
    errors = errors.iloc[:-horizon].to_numpy()
    widths = widths.iloc[:-horizon].to_numpy()
    valid = np.isfinite(errors) & np.isfinite(widths)
    count = int(valid.sum())
    covered = np.count_nonzero(errors[valid] <= widths[valid])
    return {"coverage": float(covered / count) if count else None, "observations": count}


def validate_parameters(params, dates):
    if not (dates["fetch_start"] < dates["sample_start"] < dates["is_end"]
            < dates["oos_start"] < dates["sample_end"]
            and dates["oos_start"] == dates["is_end"] + pd.Timedelta(days=1)):
        raise ValueError("Use ordered dates and contiguous IS and OOS windows")
    if not (1 <= params["lag_sessions"] and 0 < params["per_asset_cap"] <= params["gross_cap"] <= 1
            and 0 < params["coverage"] < 1 and 0 <= params["anchor_weight"] <= 1
            and params["gaussian_scale"] > 0 and 0 < params["kelly_fraction"] <= 1
            and params["calibration_days"] > 1 and params["anchor_refit_days"] >= 1
            and params["sleeve_days"] >= 1 and params["cost_bps"] >= 0
            and params["slippage_bps"] >= 0 and params["cost_bps"] + params["slippage_bps"] < 10_000
            and params["sizing_scale"] in {"conformal", "residual_std"}):
        raise ValueError("Invalid lag, exposure, calibration, sizing or fee parameters")


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    universe, proxy_ticker = config["universe"], config["risk_free_proxy"]
    if not universe or len(set(universe)) != len(universe) or proxy_ticker != "BIL" or proxy_ticker in universe:
        raise ValueError("Use distinct universe tickers and BIL as the excess-return proxy")
    forecast_spec = config["forecast"]
    reference_days = forecast_spec["reference_days"]
    horizons = forecast_spec["horizons"]
    momentum_days = forecast_spec["momentum_days"]
    if not (horizons and momentum_days and min(horizons) > 0 and min(momentum_days) > 0
            and reference_days > 0 and forecast_spec["volatility_span"] > 1
            and forecast_spec["min_train_rows"] > 1 and forecast_spec["refit_days"] > 0
            and forecast_spec["ridge_alpha"] > 0 and config["annualization"] > 0):
        raise ValueError("Use positive forecast horizons, feature windows and refit settings")
    official = config["parameters"]
    variants = [
        (case["name"], official | {key: value for key, value in case.items() if key != "name"})
        for case in config["robustness"]
    ]
    for params in [official, *(params for _, params in variants)]:
        validate_parameters(params, dates)
    sessions = config["annualization"]
    start, is_end = dates["sample_start"], dates["is_end"]
    opens, closes, proxy, fetched_at = load_prices(universe, proxy_ticker, dates)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distributions reinvested at the open; BIL Adj Close")

    is_opens, is_closes = opens.loc[:is_end], closes.loc[:is_end]
    is_forecasts, is_outcome = expanding_forecasts(is_closes, forecast_spec)
    print(f"ROBUSTNESS (IS ONLY, through {is_end.date()}):")
    trials = 0
    for name, params in variants:
        targets, _, _ = position_targets(is_forecasts, is_outcome, reference_days, params)
        daily = simulate(is_opens, is_closes, targets, params, start)
        trials += 1
        print(f"ROBUSTNESS_{name}: {json.dumps(metrics(daily, proxy.loc[:is_end], sessions), allow_nan=False)}")

    forecasts, outcome = expanding_forecasts(closes, forecast_spec)
    targets, forecast, width = position_targets(forecasts, outcome, reference_days, official)
    is_outputs = position_targets(is_forecasts, is_outcome, reference_days, official)
    for prefix, full in zip(is_outputs, (targets, forecast, width), strict=True):
        pd.testing.assert_frame_equal(prefix, full.loc[:is_end])
    print("LOOKAHEAD_SELF_CHECK: IS prefix matches; matured labels only; lagged signals and split-adjusted open sizing")

    daily = simulate(opens, closes, targets, official, start)
    trials += 1
    reports = summarize(daily, proxy, dates, sessions)
    if reports["is"]["n_trades"] == 0 or reports["oos"]["n_trades"] == 0:
        raise RuntimeError("The default specification must execute trades in both windows")

    equal_weights = pd.DataFrame(1.0 / len(universe), index=opens.index, columns=universe)
    benchmark_daily = simulate(opens, closes, equal_weights, official, start)
    benchmark = {"name": "Daily equal weight, same ETF universe", **summarize(benchmark_daily, proxy, dates, sessions)}
    for label, report in reports.items():
        print(f"{label.upper()}: {json.dumps(report, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark, allow_nan=False)}")

    error = (outcome - forecast).abs().loc[daily.index]
    width = width.loc[daily.index]
    coverage = {
        "nominal": official["coverage"],
        "is": interval_coverage(error.loc[:is_end], width.loc[:is_end], reference_days),
        "oos": interval_coverage(error.loc[dates["oos_start"]:], width.loc[dates["oos_start"]:], reference_days),
        "by_year": {
            str(year): interval_coverage(group, width.loc[group.index], reference_days)
            for year, group in error.groupby(error.index.year)
        },
    }
    print(f"INTERVAL_COVERAGE: {json.dumps(coverage, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": daily.index[0].date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **reports,
        "benchmark": benchmark,
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        with threadpool_limits(limits=1, user_api="blas"):
            main()
    finally:
        signal.alarm(0)

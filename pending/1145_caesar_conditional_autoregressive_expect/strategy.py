"""1145 | CAESar-inspired asymmetric tail-risk timing for SPY.

Paper: CAESar: Conditional Autoregressive Expected Shortfall (2024),
Federico Gatta, Fabrizio Lillo, Piero Mazzarisi, CC BY 4.0.
https://arxiv.org/abs/2407.06619
https://arxiv.org/html/2407.06619v1

Research references for comparison, with no reused code or data:
https://github.com/fgt996/CAESar (no published repository license)
https://github.com/QuantLet/HMD_ES (no published repository license)
https://www.quantconnect.com/docs/v2/research-environment/indicators/custom-indicators
    (read-only tutorial; documentation repository Apache-2.0)
https://github.com/QuantConnect/Documentation (Apache-2.0)
https://pypi.org/project/asr-var-cvar-tail-risk/1.0.0/ (MIT)

Data source: Yahoo Finance daily SPY and BIL bars via yfinance.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, minimize
from scipy.signal import lfilter


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted OHLC, forward total return using ex-date distributions"
)


# --- DATA FETCH (network) ---
def fetch_data(universe, start, end):
    from datetime import datetime, timezone
    from io import BytesIO
    from tempfile import TemporaryDirectory

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {symbol: cache / f"yfinance_{symbol}_{start}_{end}.csv"
             for symbol in universe.values()}
    if any(not path.exists() for path in paths.values()):
        import yfinance as yf

        with TemporaryDirectory(dir=cache) as transport_cache:
            yf.set_tz_cache_location(transport_cache)
            for symbol, path in paths.items():
                if path.exists():
                    continue
                frame = yf.Ticker(symbol).history(
                    start=str(start), end=str(end), interval="1d", actions=True,
                    auto_adjust=False, repair=False, timeout=15,
                )
                if frame.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily bars for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat()
                header = f"# fetched_at={fetched_at}\n".encode("utf-8")
                staged = Path(transport_cache) / path.name
                staged.write_bytes(header + frame.to_csv().encode("utf-8"))
                staged.replace(path)

    tables, timestamps = {}, {}
    for symbol, path in paths.items():
        header, csv_bytes = path.read_bytes().split(b"\n", 1)
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamps[symbol] = datetime.fromisoformat(header[len(prefix):].decode())
        tables[symbol] = pd.read_csv(BytesIO(csv_bytes))
    return tables, timestamps
# --- END DATA FETCH ---


def total_return_prices(raw):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"], utc=True))
    dates = dates.tz_convert("America/New_York").tz_localize(None).normalize()
    if dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Daily bars must have unique, increasing session dates")
    bars = raw.set_index(dates)
    dividends = bars["Dividends"] + bars["Capital Gains"]
    if not np.isfinite(bars[["Open", "Close"]]).all().all():
        raise ValueError("Missing or non-finite Yahoo open or close")
    if (bars[["Open", "Close"]] <= 0).any().any():
        raise ValueError("Open and close prices must be positive")
    if not np.isfinite(dividends).all() or (dividends < 0).any():
        raise ValueError("Invalid Yahoo cash distribution")

    # Yahoo OHLC already uses split-adjusted units. Apply each distribution
    # forward, from its ex-date open, to a price series anchored at the first close.
    ex_dividend_close = bars["Close"].shift() - dividends
    if (ex_dividend_close.iloc[1:] <= 0).any():
        raise ValueError("Ex-date adjustment would make the previous close non-positive")
    close_growth = bars["Close"] / ex_dividend_close
    close_growth.iloc[0] = 1.0
    close = close_growth.cumprod()
    open_price = close.shift() * bars["Open"] / ex_dividend_close
    open_price.iloc[0] = bars["Open"].iloc[0] / bars["Close"].iloc[0]
    return pd.DataFrame({"Open": open_price, "Close": close}, index=dates)


def shock_features(returns):
    return np.stack((np.ones_like(returns), np.maximum(returns, 0),
                     np.maximum(-returns, 0)), axis=-1)


def joint_path(parameters, features, initial):
    """Filter a two-state VAR(1) using its scalar characteristic polynomial."""
    persistence = parameters[:, 3:]
    drivers = np.column_stack((initial, parameters[:, :3] @ features.T))
    trace = np.trace(persistence)
    determinant = (persistence[0, 0] * persistence[1, 1]
                   - persistence[0, 1] * persistence[1, 0])
    numerator = drivers.copy()
    numerator[:, 1:] += (persistence - trace * np.eye(2)) @ drivers[:, :-1]
    return lfilter([1.0], [1.0, -trace, determinant], numerator, axis=1)


def fit_tail_model(returns, model):
    """Fit CAViaR, the tail gap, then jointly refine both forecasts."""
    alpha = model["alpha"]
    floor = model["loss_floor_pct"]
    seed_count = int(len(returns) * model["seed_fraction"])
    seed_returns = returns[:seed_count]
    seed_quantile = np.quantile(seed_returns, alpha)
    initial = np.array([
        max(floor, -seed_quantile),
        max(floor, seed_quantile - seed_returns[seed_returns <= seed_quantile].mean()),
    ])
    features = shock_features(returns[seed_count - 1:])
    losses = -returns[seed_count:]

    def minimize_stage(objective, start, intercepts, persistence_rows):
        bounds = [(floor if i in intercepts else 0, None) for i in range(len(start))]
        constraint = LinearConstraint(persistence_rows, 0, model["max_persistence"])
        result = minimize(
            objective, start, method="SLSQP", bounds=bounds, constraints=constraint,
            options={"maxiter": model["optimizer_max_iterations"], "ftol": 1e-8},
        )
        if (result.success and np.isfinite(result.fun)
                and result.fun <= objective(start) + 1e-8):
            return result.x, 0
        return start, 1

    def var_path(parameters):
        drivers = np.r_[initial[0], features @ parameters[:3]]
        return lfilter([1.0], [1.0, -parameters[3]], drivers)

    def quantile_loss(parameters):
        error = losses - var_path(parameters)[1:-1]
        # A lower-tail quantile of returns is an upper-tail quantile of losses.
        return ((1 - alpha) * np.maximum(error, 0) + alpha * np.maximum(-error, 0)).mean()

    var_params, var_fallback = minimize_stage(
        quantile_loss, np.array([max(floor, initial[0] * 0.10), 0.04, 0.08, 0.85]),
        [0], [[0, 0, 0, 1]],
    )
    fitted_var = var_path(var_params)
    gap_target = np.maximum(losses - fitted_var[1:-1], 0) / alpha

    def gap_loss(parameters):
        drivers = np.r_[initial[1], features @ parameters[:3] + parameters[3] * fitted_var[:-1]]
        fitted_gap = lfilter([1.0], [1.0, -parameters[4]], drivers)[1:-1]
        return np.mean((fitted_gap - gap_target) ** 2)

    gap_params, gap_fallback = minimize_stage(
        gap_loss, np.array([max(floor, initial[1] * 0.10), 0.02, 0.04, 0.02, 0.80]),
        [0], [[0, 0, 0, 1, 1]],
    )
    staged = np.r_[var_params, 0.0, gap_params]

    def joint_loss(parameters):
        var, gap = joint_path(parameters.reshape(2, 5), features, initial)[:, 1:-1]
        es = var + gap
        if np.any(var <= 0) or np.any(gap <= 0):
            return 1e10
        tail = np.maximum(losses - var, 0) / alpha
        return np.mean((tail + var) / es + np.log(es) - 1)

    refined, joint_fallback = minimize_stage(
        joint_loss, staged, [0, 5],
        [[0, 0, 0, 1, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]],
    )
    parameters = refined.reshape(2, 5)
    forecast = joint_path(parameters, features, initial)[:, -1]
    return parameters, forecast, (var_fallback, gap_fallback, joint_fallback)


def forecast_losses(returns, model, is_end):
    """Index each next-session forecast by the close when it becomes available."""
    values = returns.to_numpy() * 100
    dates = returns.index
    last_fit_session = dates.searchsorted(is_end, side="right") - 1
    window = model["fit_sessions"]
    if last_fit_session < window - 1:
        raise ValueError("The IS cutoff precedes the first complete training window")

    forecasts = np.full(len(dates), np.nan)
    fallbacks = np.zeros(3, dtype=int)
    fit_dates = []
    for i in range(window - 1, len(dates)):
        annual_refit = dates[i].year != dates[i - 1].year
        if i == window - 1 or i == last_fit_session or (i < last_fit_session and annual_refit):
            parameters, state, fit_fallbacks = fit_tail_model(values[i + 1 - window:i + 1], model)
            fallbacks += fit_fallbacks
            fit_dates.append(dates[i])
        else:
            state = parameters[:, :3] @ shock_features(values[i]) + parameters[:, 3:] @ state
        if not np.isfinite(state).all() or np.any(state <= 0):
            raise RuntimeError(f"Invalid tail forecast on {dates[i].date()}")
        forecasts[i] = state.sum() / 100

    print(f"FIT_DIAGNOSTICS: alpha={model['alpha']:.3f} fits={len(fit_dates)} "
          f"last_fit={fit_dates[-1].date()} fallbacks_var_gap_joint={fallbacks.tolist()}")
    return pd.Series(forecasts, index=dates)


def target_exposure(forecast, signal):
    cutoff = forecast.shift(1).rolling(signal["threshold_sessions"]).quantile(
        signal["threshold_quantile"]
    )
    weeks = pd.Series(forecast.index.to_period("W-FRI"), index=forecast.index)
    first_session = weeks.ne(weeks.shift())
    targets = forecast.le(cutoff).astype(float).where(first_session & cutoff.notna())
    return targets.shift(signal["lag_sessions"]).ffill()


def backtest(prices, targets, execution):
    commission = execution["commission_bps"] / 10_000
    slippage = execution["slippage_bps"] / 10_000
    cash, units, previous_value = 1.0, 0.0, 1.0
    rows = []
    for day, prices_at_day in prices.iterrows():
        opening = prices_at_day["Open"]
        before_fill = cash + units * opening
        weight = targets.at[day]
        trade_size = 0.0
        if weight == 1 and cash > 0:
            buy_price = opening * (1 + slippage)
            trade_size = cash / (buy_price * (1 + commission))
            units += trade_size
            cash = 0.0
        elif weight == 0 and units > 0:
            sell_price = opening * (1 - slippage)
            trade_size = units
            cash += units * sell_price * (1 - commission)
            units = 0.0
        closing_value = cash + units * prices_at_day["Close"]
        if cash < 0 or not np.isfinite(closing_value) or closing_value <= 0:
            raise RuntimeError(f"Invalid simulated balance on {day.date()}")
        rows.append((closing_value / previous_value - 1,
                     trade_size * opening / before_fill, int(trade_size > 0)))
        previous_value = closing_value
    return pd.DataFrame(rows, index=prices.index, columns=["return", "turnover", "trade"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"]
    excess = returns - bill_returns.loc[returns.index]
    values = (1 + returns.to_numpy()).cumprod()
    peaks = np.maximum.accumulate(np.r_[1.0, values])[1:]

    def sharpe(series):
        std = series.std(ddof=1)
        return series.mean() * np.sqrt(SESSIONS_PER_YEAR) / std if std > 0 else None

    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(values)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(values / peaks - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trade"].sum()),
    }


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe, dates = config["universe"], config["dates"]
    model, signal, execution = config["model"], config["signal"], config["execution"]
    is_end = pd.Timestamp(dates["is_end"])
    if universe != {"risk_asset": "SPY", "cash_proxy": "BIL"}:
        raise ValueError("The configured universe must consist of SPY and BIL")
    if signal["lag_sessions"] < 1:
        raise ValueError("Execution lag must be positive")
    if not all(0 <= x < 10_000 for x in execution.values()):
        raise ValueError("Commission and slippage must be non-negative and below 10,000 bps")

    raw, timestamps = fetch_data(universe, dates["download_start"], dates["download_end_exclusive"])
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}")
    for symbol, timestamp in timestamps.items():
        print(f"DATA_SOURCE_TIMESTAMP: {symbol} {timestamp.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    risk_symbol, bill_symbol = universe["risk_asset"], universe["cash_proxy"]
    prices = total_return_prices(raw[risk_symbol])
    bill_prices = total_return_prices(raw[bill_symbol])
    if not prices.index.equals(bill_prices.index):
        raise ValueError("SPY and BIL session dates differ")
    returns = prices["Close"].pct_change().iloc[1:]
    bill_returns = bill_prices["Close"].pct_change().iloc[1:]
    sample = prices.loc[pd.Timestamp(dates["backtest_start"]):]
    is_sample, oos_sample = sample.loc[:is_end], sample.loc[sample.index > is_end]
    if min(len(is_sample), len(oos_sample)) < 2:
        raise ValueError("The configured sample must include IS and OOS sessions")
    first_session = sample.index[0]
    bill_first = bill_prices.loc[first_session]
    bill_returns.at[first_session] = bill_first["Close"] / bill_first["Open"] - 1

    # Evaluate changes on truncated data before computing the official OOS path.
    print("ROBUSTNESS (IS ONLY)")
    is_returns = returns.loc[:is_end]
    is_forecast = forecast_losses(is_returns, model, is_end)
    is_targets = target_exposure(is_forecast, signal).reindex(is_sample.index)
    if is_targets.isna().any():
        raise ValueError("Insufficient warm-up before the configured backtest start")
    is_results = backtest(is_sample, is_targets, execution)
    print_metrics("ROBUSTNESS_BASELINE", metrics(is_results, bill_returns))
    combos = 1
    for alpha in config["robustness"]["alpha"]:
        variant = forecast_losses(is_returns, {**model, "alpha": alpha}, is_end)
        targets = target_exposure(variant, signal).reindex(is_sample.index)
        print_metrics(f"ROBUSTNESS_ALPHA_{alpha:.2f}",
                      metrics(backtest(is_sample, targets, execution), bill_returns))
        combos += 1
    for quantile in config["robustness"]["threshold_quantile"]:
        targets = target_exposure(is_forecast, {**signal, "threshold_quantile": quantile})
        print_metrics(f"ROBUSTNESS_THRESHOLD_{quantile:.2f}",
                      metrics(backtest(is_sample, targets.reindex(is_sample.index), execution),
                              bill_returns))
        combos += 1
    multiplier = config["robustness"]["cost_multiplier"]
    higher_cost = {key: cost * multiplier for key, cost in execution.items()}
    print_metrics(f"ROBUSTNESS_COST_{multiplier:g}X",
                  metrics(backtest(is_sample, is_targets, higher_cost), bill_returns))
    combos += 1

    forecast = forecast_losses(returns, model, is_end)
    targets = target_exposure(forecast, signal).reindex(sample.index)
    daily_results = backtest(sample, targets, execution)
    pd.testing.assert_frame_equal(is_results, daily_results.loc[:is_end], check_exact=True)
    if daily_results["trade"].sum() < 2:
        raise RuntimeError("The default strategy did not complete an exposure change")
    benchmark_results = backtest(sample, pd.Series(1.0, index=sample.index), execution)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(sample.index[0].date()), "end": str(sample.index[-1].date())},
        "is": metrics(daily_results.loc[:is_end], bill_returns),
        "oos": metrics(daily_results.loc[oos_sample.index], bill_returns),
        "full": metrics(daily_results, bill_returns),
        "benchmark": {"symbol": risk_symbol, **metrics(benchmark_results, bill_returns)},
    }
    print("LOOKAHEAD_CHECK: close signals lagged to the open; open-only sizing; ex-date "
          "adjustments; no release-lag inputs; IS fitted coefficients frozen for OOS; "
          "IS path identical with OOS data removed")
    print(f"PARAM_COMBOS_TRIED: {combos}")
    for period in ("is", "oos", "full", "benchmark"):
        print_metrics(period.upper(), results[period])
    for label, subset in (("IS", is_sample), ("OOS", oos_sample)):
        print_metrics(f"BENCHMARK_{label}", metrics(benchmark_results.loc[subset.index], bill_returns))
    print_metrics("RESULTS_JSON", results)


if __name__ == "__main__":
    main()

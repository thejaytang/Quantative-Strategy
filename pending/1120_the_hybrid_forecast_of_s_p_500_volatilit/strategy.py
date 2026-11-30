"""C580. Walk-forward GARCH and implied-volatility forecast for SPY sizing.

Paper: Natalia Roszyk and Robert Ślepaczuk (2024), The Hybrid Forecast of S&P 500
Volatility ensembled from VIX, GARCH and LSTM models. CC BY-NC-ND 4.0.
https://arxiv.org/abs/2407.16780
https://arxiv.org/html/2407.16780v1
Data source: Yahoo Finance via yfinance (SPY, ^GSPC, ^VIX, ^IRX).

Research references (ideas only):
- arch analytical and recursive forecasts, NCSA license.
  https://arch.readthedocs.io/en/latest/univariate/forecasting.html
  https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_forecasting.html
  https://pypi.org/project/arch/
  https://github.com/bashtage/arch/blob/main/LICENSE.md
- VolatilityForecast, public repository with no stated license.
  https://github.com/r0gerthaaat/VolatilityForecast
  https://github.com/r0gerthaaat/VolatilityForecast/blob/master/src/models/rolling_garch.py
  https://github.com/r0gerthaaat/VolatilityForecast/blob/master/src/data/data_preprocessor.py
- sp500-realized-vol, MIT license.
  https://github.com/kaikiikeda/sp500-realized-vol
  https://github.com/kaikiikeda/sp500-realized-vol/blob/main/src/volforecast/backtest.py
"""

import json
from collections import deque
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.signal import lfilter
from sklearn.ensemble import RandomForestRegressor


# --- DATA FETCH (network) ---
def fetch_market_tables(config):
    """Return unadjusted yfinance tables and their snapshot timestamps."""
    import yfinance as yf

    dates = config["dates"]
    end = pd.Timestamp(dates["end_inclusive"]) + pd.Timedelta(days=1)
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tables = {}
    timestamps = {}

    with TemporaryDirectory(prefix="yfinance-", dir=cache) as runtime_cache:
        yf.set_tz_cache_location(runtime_cache)
        for role, symbol in config["universe"].items():
            if not symbol.lstrip("^").isalnum():
                raise ValueError(f"Unsupported ticker for {role}")
            start_key = "index_history_start" if role == "price_index" else "feature_history_start"
            start = pd.Timestamp(dates[start_key])
            cache_path = cache / f"yahoo_{symbol}_{start:%Y-%m-%d}_{end:%Y-%m-%d}.csv"
            if cache_path.is_file():
                payload = cache_path.read_bytes()
            else:
                table = yf.Ticker(symbol).history(
                    start=str(start.date()), end=str(end.date()), interval="1d",
                    auto_adjust=False, back_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=15,
                )
                if table.empty or table["Close"].dropna().empty:
                    raise RuntimeError(f"Yahoo Finance returned no prices for {symbol}")
                first, last = table.index[0].date(), table.index[-1].date()
                if (first - start.date()).days > 7 or (end.date() - last).days > 7:
                    raise RuntimeError(f"Incomplete Yahoo Finance date range for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # The Yahoo chart response is JSON; preserve the complete yfinance table as CSV.
                payload = f"# fetched_at={fetched_at}\n".encode() + table.to_csv().encode()
                staging = cache_path.with_suffix(".part")
                staging.write_bytes(payload)
                staging.replace(cache_path)

            header = payload.split(b"\n", 1)[0]
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing snapshot timestamp in {cache_path}")
            timestamps[role] = datetime.fromisoformat(header.decode().removeprefix("# fetched_at="))
            tables[role] = pd.read_csv(BytesIO(payload), skiprows=1)

    return tables, timestamps
# --- END DATA FETCH ---


def dated(table):
    # Keep the vendor's exchange date, independently of DST or the exchange time zone.
    dates = pd.to_datetime(table["Date"].str[:10], format="%Y-%m-%d")
    result = table.drop(columns="Date").set_index(dates)
    if not result.index.is_unique or not result.index.is_monotonic_increasing:
        raise ValueError("Invalid daily bar dates")
    return result


def prepare_market(tables, config):
    dates = config["dates"]
    index_close = dated(tables["price_index"])["Close"].dropna()
    if not np.isfinite(index_close).all() or (index_close <= 0).any():
        raise ValueError("Invalid S&P 500 close")
    equity = dated(tables["equity"])
    implied = dated(tables["implied_volatility"])["Close"] / 100
    bill_discount = dated(tables["risk_free"])["Close"].dropna() / 100

    market = pd.DataFrame(index=index_close.index)
    market["log_return"] = np.log(index_close).diff()
    market["vix"] = implied
    market["open"] = equity["Open"]
    market["close"] = equity["Close"]
    market["distribution"] = equity["Dividends"] + equity.get("Capital Gains", 0.0)
    weekly_period = market.index.to_series().dt.to_period("W-SUN")
    market["first_of_week"] = weekly_period.ne(weekly_period.shift())

    # Use a lagged available 13-week discount quote to proxy the close-to-close hurdle.
    prior_quote = bill_discount.reindex(market.index, method="ffill", tolerance=pd.Timedelta(days=7))
    prior_quote = prior_quote.shift(config["execution"]["risk_free_lag_sessions"])
    calendar_gap = market.index.to_series().diff().dt.days
    market["risk_free"] = np.expm1(-np.log1p(-prior_quote * 91 / 360) * calendar_gap / 91)

    evaluation = market.loc[dates["backtest_start"]:dates["end_inclusive"]]
    equity_dates = equity.loc[dates["backtest_start"]:dates["end_inclusive"]].index
    if evaluation.empty or not evaluation.index.equals(equity_dates):
        raise ValueError("SPY and S&P 500 backtest sessions differ")
    if not np.isfinite(evaluation[["open", "close", "distribution", "risk_free"]]).all().all():
        raise ValueError("Missing SPY prices, distributions or lagged risk-free quotes")
    if (evaluation[["open", "close"]] <= 0).any().any():
        raise ValueError("Invalid SPY prices")
    return market


def conditional_variances(shocks, coefficients, starting_variance):
    """Gaussian GARCH(2,2) variance recursion on percentage-return shocks."""
    constant, alpha_1, alpha_2, beta_1, beta_2 = coefficients
    padded = np.r_[starting_variance, starting_variance, shocks]
    inputs = constant + alpha_1 * padded[1:-1] + alpha_2 * padded[:-2]
    initial_state = [(beta_1 + beta_2) * starting_variance, beta_2 * starting_variance]
    variances, _ = lfilter([1.0], [1.0, -beta_1, -beta_2], inputs, zi=initial_state)
    return variances


def fit_garch(shocks, initial_coefficients, starting_variance):
    def objective(coefficients):
        variances = conditional_variances(shocks, coefficients, starting_variance)
        return 0.5 * np.mean(np.log(variances) + shocks / variances)

    result = minimize(
        objective, initial_coefficients, method="SLSQP",
        bounds=[(1e-6, None)] + [(0, 0.999)] * 4,
        constraints=[{"type": "ineq", "fun": lambda p: 0.999 - p[1:].sum()}],
        options={"maxiter": 160, "ftol": 1e-10},
    )
    if not result.success or not np.isfinite(result.fun) or result.x[1:].sum() >= 1:
        raise RuntimeError(f"GARCH fit failed: {result.message}")
    return result.x


def garch_feature(market, config, horizon):
    model = config["model"]
    returns = market["log_return"].dropna()
    shocks = (100 * returns.to_numpy()) ** 2
    first_origin = returns.index.searchsorted(pd.Timestamp(config["dates"]["feature_history_start"]))
    if first_origin < 252:
        raise ValueError("GARCH requires at least one year of earlier history")
    coefficients = np.array([0.025 * shocks[:first_origin].mean(), 0.04, 0.04, 0.65, 0.24])
    prediction = np.full(len(shocks), np.nan)

    for start in range(first_origin, len(shocks), model["refit_sessions"]):
        stop = min(start + model["refit_sessions"], len(shocks))
        seed_variance = shocks[:start].mean()
        coefficients = fit_garch(shocks[:start], coefficients, seed_variance)
        constant, alpha_1, alpha_2, beta_1, beta_2 = coefficients
        filtered = conditional_variances(shocks[:stop], coefficients, seed_variance)
        recent_shock, prior_shock = shocks[start:stop], shocks[start - 1:stop - 1]
        recent_var, prior_var = filtered[start:stop], filtered[start - 1:stop - 1]
        variance_sum = np.zeros(stop - start)
        for _ in range(horizon):
            next_var = constant + alpha_1 * recent_shock + alpha_2 * prior_shock
            next_var += beta_1 * recent_var + beta_2 * prior_var
            variance_sum += next_var
            recent_shock, prior_shock = next_var, recent_shock
            recent_var, prior_var = next_var, recent_var
        prediction[start:stop] = np.sqrt(variance_sum * model["sessions_per_year"] / horizon) / 100

    return pd.Series(prediction, index=returns.index)


def predict_volatility(market, config, horizon):
    model = config["model"]
    lag = config["execution"]["signal_lag_sessions"]
    returns = market["log_return"]
    features = pd.DataFrame({"log_return": returns, "vix": market["vix"]})
    for window in model["realized_vol_windows"]:
        features[f"vol_{window}"] = returns.rolling(window).std() * np.sqrt(model["sessions_per_year"])
    features["garch"] = garch_feature(market, config, horizon)
    target = np.sqrt(returns.pow(2).rolling(horizon).mean().shift(-horizon) * model["sessions_per_year"])
    first_fill = market.index.searchsorted(pd.Timestamp(config["dates"]["backtest_start"]))
    first_origin = first_fill - lag
    if first_origin < 0 or first_fill >= len(market):
        raise ValueError("Backtest lacks warmup or evaluation sessions")
    if not np.isfinite(features.iloc[first_origin:]).all().all():
        raise ValueError("Missing volatility feature during the backtest")

    forecasts = pd.Series(np.nan, index=market.index)
    for origin in range(first_origin, len(market), model["refit_sessions"]):
        # The response attached to origin i uses returns for sessions i+1 through i+horizon.
        training = features.iloc[:origin - horizon + 1].dropna()
        if len(training) < model["min_training_rows"]:
            raise ValueError("Insufficient fully observed forward-volatility labels")
        learner = RandomForestRegressor(
            n_estimators=model["forest_trees"], max_depth=model["forest_depth"],
            min_samples_leaf=model["forest_min_leaf"], random_state=model["seed"], n_jobs=1,
        )
        learner.fit(training, target.loc[training.index])
        stop = min(origin + model["refit_sessions"], len(market))
        forecasts.iloc[origin:stop] = learner.predict(features.iloc[origin:stop])

    return forecasts


def target_weights(market, forecasts, config, target_volatility):
    execution = config["execution"]
    if target_volatility <= 0:
        raise ValueError("Volatility target must be positive")
    fill_volatility = forecasts.shift(execution["signal_lag_sessions"]).loc[market.index]
    if not np.isfinite(fill_volatility).all() or (fill_volatility <= 0).any():
        raise ValueError("Missing or nonpositive forecast at fill lag")
    rebalance = market["first_of_week"].copy()
    rebalance.iloc[0] = True
    return (target_volatility / fill_volatility).clip(upper=execution["max_weight"]).where(rebalance)


def simulate(evaluation, weights, execution, friction_multiplier=1.0):
    cost_bps, slippage_bps = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost_bps + slippage_bps) * friction_multiplier / 10_000
    distribution_delay = pd.Timedelta(days=execution["distribution_cash_lag_days"])
    cash, shares, prior_value = 1.0, 0.0, 1.0
    pending_distributions = deque()
    receivable = 0.0
    daily_results = []
    bars = evaluation[["open", "close", "distribution"]].itertuples()
    for (date, opening, closing, distribution), target in zip(bars, weights, strict=True):
        while pending_distributions and pending_distributions[0][0] <= date:
            _, amount = pending_distributions.popleft()
            cash += amount
            receivable -= amount
        earned_distribution = shares * distribution
        pre_fill_value = cash + shares * opening + receivable
        traded_value = 0.0
        if pd.notna(target):
            # Solve the post-friction weight equation using only the open and pre-fill balances.
            gap = target * pre_fill_value - shares * opening
            if gap > pre_fill_value * 1e-12:
                traded_value = min(gap / (1 + target * friction), cash / (1 + friction))
            elif gap < -pre_fill_value * 1e-12:
                traded_value = max(gap / (1 - target * friction), -shares * opening)
            cash -= traded_value + abs(traded_value) * friction
            shares += traded_value / opening
            if cash < -pre_fill_value * 1e-12 or shares * opening < -pre_fill_value * 1e-12:
                raise RuntimeError("Fill exceeds available cash or shares")
            cash, shares = max(cash, 0.0), max(shares, 0.0)
        if earned_distribution:
            pending_distributions.append((date + distribution_delay, earned_distribution))
            receivable += earned_distribution
        marked_value = cash + shares * closing + receivable
        daily_results.append((marked_value / prior_value - 1, abs(traded_value) / pre_fill_value,
                              int(traded_value != 0), cash))
        prior_value = marked_value

    return pd.DataFrame(daily_results, index=evaluation.index,
                        columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, risk_free, sessions):
    returns = daily_results["return"]
    equity_curve = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    excess = returns - risk_free.loc[returns.index]

    def annual_sharpe(series):
        volatility = series.std()
        return float(np.sqrt(sessions) * series.mean() / volatility) if volatility > 0 else None

    return {
        "cagr": float(equity_curve[-1] ** (sessions / len(returns)) - 1),
        "ann_vol": float(returns.std() * np.sqrt(sessions)),
        "sharpe": annual_sharpe(returns),
        "sharpe_excess": annual_sharpe(excess),
        "max_drawdown": float((equity_curve / np.maximum.accumulate(equity_curve) - 1).min()),
        "total_return": float(equity_curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * sessions),
        "n_trades": int(daily_results["trades"].sum()),
    }


def run_robustness(market_is, evaluation_is, forecasts_is, config):
    cases = config["robustness"]
    execution = config["execution"]
    target = execution["target_volatility"]
    sessions = config["model"]["sessions_per_year"]
    variants = []
    for horizon in cases["forecast_sessions"]:
        forecast = predict_volatility(market_is, config, horizon)
        variants.append((f"horizon_{horizon}", forecast, target, 1.0))
    for value in cases["target_volatilities"]:
        variants.append((f"target_vol_{value:.2f}", forecasts_is, value, 1.0))
    variants.append(("higher_cost", forecasts_is, target, cases["friction_multiplier"]))

    print("ROBUSTNESS (IS only)")
    for name, forecast, target, multiplier in variants:
        weights = target_weights(evaluation_is, forecast, config, target)
        daily_results = simulate(evaluation_is, weights, execution, multiplier)
        print(name, json.dumps(metrics(daily_results, evaluation_is["risk_free"], sessions), allow_nan=False))
    return len(variants)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates, execution, model = config["dates"], config["execution"], config["model"]
    config["dates"] = dates = {key: pd.Timestamp(value) for key, value in dates.items()}
    lag, rate_lag = execution["signal_lag_sessions"], execution["risk_free_lag_sessions"]
    if not isinstance(lag, int) or not isinstance(rate_lag, int) or min(lag, rate_lag) < 1:
        raise ValueError("Signal and risk-free lags must be positive session counts")
    if not 0 < execution["max_weight"] <= 1 or execution["target_volatility"] <= 0:
        raise ValueError("Expected a positive volatility target and an unlevered long-only cap")
    if execution["distribution_cash_lag_days"] < 1:
        raise ValueError("Expected a positive distribution cash lag")
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    multiplier = config["robustness"]["friction_multiplier"]
    if min(cost, slippage) < 0 or multiplier <= 1 or (cost + slippage) * multiplier >= 10_000:
        raise ValueError("Invalid execution costs")

    tables, timestamps = fetch_market_tables(config)
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}")
    print("PRICE_ADJUSTMENT: SPY Yahoo split-adjusted OHLC; separate distributions; index closes unadjusted")

    market = prepare_market(tables, config)
    evaluation = market.loc[dates["backtest_start"]:dates["end_inclusive"]]
    split = pd.Timestamp(dates["oos_start"])
    before_split = market.index < split
    market_is = market.loc[before_split]
    evaluation_is = evaluation.loc[evaluation.index < split]
    evaluation_oos = evaluation.loc[evaluation.index >= split]
    if min(len(evaluation_is), len(evaluation_oos)) < 2:
        raise ValueError("IS and OOS must each contain at least two sessions")

    horizon, target = model["forecast_sessions"], execution["target_volatility"]
    forecasts_is = predict_volatility(market_is, config, horizon)
    trials = 1 + run_robustness(market_is, evaluation_is, forecasts_is, config)
    forecasts = predict_volatility(market, config, horizon)
    np.testing.assert_allclose(forecasts.loc[market_is.index], forecasts_is, rtol=1e-12, atol=1e-14)
    weights = target_weights(evaluation, forecasts, config, target)
    daily_results = simulate(evaluation, weights, execution)
    weights_is = target_weights(evaluation_is, forecasts_is, config, target)
    prefix_results = simulate(evaluation_is, weights_is, execution)
    pd.testing.assert_frame_equal(daily_results.loc[evaluation_is.index], prefix_results)
    if daily_results["trades"].sum() == 0:
        raise RuntimeError("The strategy made no fills")

    benchmark_weights = pd.Series(np.nan, index=evaluation.index)
    benchmark_weights.iloc[0] = 1.0
    benchmark_results = simulate(evaluation, benchmark_weights, execution)
    periods = {"is": evaluation_is.index, "oos": evaluation_oos.index, "full": evaluation.index}
    report = {
        "strategy": config["strategy"],
        "data_range": [str(evaluation.index[0].date()), str(evaluation.index[-1].date())],
        **{period: metrics(daily_results.loc[index], evaluation["risk_free"], model["sessions_per_year"])
           for period, index in periods.items()},
        "benchmark": {period: metrics(benchmark_results.loc[index], evaluation["risk_free"],
                                      model["sessions_per_year"]) for period, index in periods.items()},
    }
    for period in periods:
        print(period.upper(), json.dumps(report[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}", json.dumps(report["benchmark"][period], allow_nan=False))
    print("LOOK_AHEAD_CHECK: IS prefix invariant; lagged open fills and nonnegative cash")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(report, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

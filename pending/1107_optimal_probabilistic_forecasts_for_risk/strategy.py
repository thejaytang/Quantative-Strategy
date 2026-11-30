"""C567 research backtest with tail-calibrated SPY and VIX forecasts.

Paper (CC BY-NC-ND 4.0): https://arxiv.org/abs/2303.01651
Open-source references, consulted without copying:
- arch, NCSA: https://github.com/bashtage/arch
- arch VaR tutorial, NCSA:
  https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_forecasting.html
- arch package, NCSA: https://pypi.org/project/arch/
- scoringrules weighted scores, Apache-2.0:
  https://github.com/frazane/scoringrules/blob/main/docs/weighted_scores.md
- Related Focused Bayesian Prediction replication entry, CC BY 4.0:
  https://bridges.monash.edu/articles/dataset/Focused_Bayesian_Prediction/13078409
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(Apache-2.0, https://github.com/ranaroussi/yfinance), daily SPY, SHY, ^VIX, BIL.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import log_ndtr, ndtri


SESSIONS_PER_YEAR = 252
VIX_CENTER = 20.0
VIX_SCALE = 10.0
LOG_SQRT_2PI = 0.5 * np.log(2.0 * np.pi)


# --- DATA FETCH (network) ---
def fetch_data(universe, start, end):
    """Return unmodified history tables and their cache timestamps."""
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    history = {}
    timestamps = []
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as metadata_dir:
        yf.set_tz_cache_location(metadata_dir)
        for ticker in universe.values():
            if not re.fullmatch(r"\^?[A-Z][A-Z0-9.]{0,9}", ticker):
                raise ValueError(f"Expected a Yahoo US equity ETF or index ticker: {ticker!r}")
            path = cache_dir / f"{ticker}_{start.date()}_{end.date()}_1d_raw.csv"
            if not path.is_file():
                table = yf.Ticker(ticker).history(
                    start=start.date().isoformat(), end=end_exclusive, interval="1d",
                    auto_adjust=False, actions=True, repair=False, keepna=True, timeout=10,
                )
                if table.empty or not {"Open", "Close"}.issubset(table.columns):
                    raise RuntimeError(f"Yahoo Finance returned no daily OHLC for {ticker}")
                stamp = datetime.now(timezone.utc).isoformat()
                csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
                    temporary_path = Path(pending.name)
                    try:
                        pending.write(f"# fetched_at={stamp}\n".encode("utf-8"))
                        pending.write(csv_bytes)
                        pending.flush()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)

            with path.open("rb") as cached:
                header = cached.readline().decode("utf-8").strip()
                if not header.startswith("# fetched_at="):
                    raise ValueError(f"Missing fetch timestamp in {path}")
                timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
                history[ticker] = pd.read_csv(cached, index_col="Date")
    return history, max(timestamps).isoformat()
# --- END DATA FETCH ---


def prepare_prices(raw_history, universe, evaluation_start, end):
    bars_by_ticker = {}
    for ticker, table in raw_history.items():
        # Yahoo writes each daily bar with its exchange-local date and UTC offset.
        dates = pd.DatetimeIndex(table.index.astype(str).str[:10], name="Date")
        if not dates.is_monotonic_increasing or not dates.is_unique:
            raise ValueError(f"Unexpected date order or duplicates in {ticker}")
        bars_by_ticker[ticker] = table.set_axis(dates)

    equity = universe["equity"]
    defensive = universe["defensive"]
    risk_free = universe["risk_free_proxy"]
    sessions = bars_by_ticker[equity].index
    if sessions.empty or sessions[-1] > end or (end - sessions[-1]).days > 7:
        raise ValueError("Equity history does not cover the requested end date")
    report_sessions = sessions[sessions >= evaluation_start]
    opens, closes, distributions = {}, {}, {}
    for ticker in (equity, defensive, risk_free):
        table = bars_by_ticker[ticker].reindex(sessions)
        required = ["Open", "Close", "Dividends", "Stock Splits"]
        if not set(required).issubset(table.columns):
            raise ValueError(f"Missing daily prices or actions in {ticker}")
        required_sessions = sessions if ticker == equity else report_sessions
        bars = table.loc[required_sessions, required].to_numpy(dtype=float)
        if not np.isfinite(bars).all() or (bars[:, :2] <= 0).any():
            raise ValueError(f"Missing or invalid prices/actions on required sessions in {ticker}")
        amount = table["Dividends"] + table.get("Capital Gains", 0.0)
        if not np.isfinite(amount.loc[required_sessions]).all() or (amount < 0).any():
            raise ValueError(f"Invalid distributions in {ticker}")
        opens[ticker] = table["Open"]
        closes[ticker] = table["Close"]
        distributions[ticker] = amount

    open_price = pd.DataFrame(opens, index=sessions)
    close_price = pd.DataFrame(closes, index=sessions)
    cash_distribution = pd.DataFrame(distributions, index=sessions)
    intraday = close_price / open_price
    overnight = (open_price + cash_distribution) / close_price.shift(1)
    total_growth = overnight * intraday
    vix_close = bars_by_ticker[universe["volatility_index"]]["Close"].reindex(sessions)
    if not np.isfinite(vix_close).all() or (vix_close <= 0).any():
        raise ValueError("Missing or invalid VIX closes on equity sessions")
    return overnight, intraday, total_growth, vix_close


def variance_path(residual, log_long_variance, persistence, shock_share):
    long_variance = np.exp(log_long_variance)
    shock = persistence * shock_share
    memory = persistence * (1.0 - shock_share)
    intercept = long_variance * (1.0 - persistence)
    # Each filtered value is the forecast for the following session.
    next_variance, _ = lfilter(
        [1.0], [1.0, -memory], intercept + shock * residual**2,
        zi=[memory * long_variance],
    )
    return long_variance, next_variance


def model_fit(initial, bounds, objective, method):
    options = {"maxiter": 180}
    result = minimize(objective, initial, method=method, bounds=bounds, options=options)
    if not result.success and method != "Powell":
        result = minimize(objective, initial, method="Powell", bounds=bounds, options=options)
    if not result.success or not np.isfinite(result.fun) or result.fun > objective(initial):
        raise RuntimeError(f"Volatility calibration failed: {result.message}")
    return result.x


def quantile_loss(error, probability):
    return (probability - (error < 0)) * error


def equity_parameters(returns, quantile, probability, use_log_score):
    bounds = [(-7.0, 5.0), (0.05, 0.995), (0.005, 0.995)]
    start = [float(np.clip(np.log(np.mean(returns**2)), -7.0, 5.0)), 0.95, 0.08]

    def objective(parameters):
        initial, forward = variance_path(returns, *parameters)
        variance = np.r_[initial, forward[:-1]]
        if use_log_score:
            return np.mean(0.5 * (np.log(variance) + returns**2 / variance))
        error = returns - quantile * np.sqrt(variance)
        return np.mean(quantile_loss(error, probability))

    return model_fit(start, bounds, objective, "L-BFGS-B" if use_log_score else "Powell")


def vix_parameters(outcomes, regressors, percentile, use_log_score):
    bounds = [(-7.0, 5.0), (0.05, 0.995), (0.005, 0.995),
              (-3.0, 3.0), (-0.5, 1.5), (-0.5, 1.5), (-0.5, 1.5)]
    coefficients = np.linalg.lstsq(regressors, outcomes, rcond=None)[0]
    coefficients = np.clip(coefficients, [-3.0, -0.5, -0.5, -0.5], [3.0, 1.5, 1.5, 1.5])
    variance = np.mean((outcomes - np.einsum("ij,j->i", regressors, coefficients))**2)
    start = np.r_[np.clip(np.log(variance), -7.0, 5.0), 0.95, 0.08, coefficients]
    cutoff = np.quantile(outcomes, percentile)
    upper_tail = outcomes > cutoff

    def objective(parameters):
        mean = np.einsum("ij,j->i", regressors, parameters[3:])
        residual = outcomes - mean
        initial, forward = variance_path(residual, *parameters[:3])
        variance = np.r_[initial, forward[:-1]]
        log_density = -LOG_SQRT_2PI - 0.5 * (np.log(variance) + residual**2 / variance)
        if use_log_score:
            return -np.mean(log_density)
        censored_log_probability = log_ndtr((cutoff - mean) / np.sqrt(variance))
        return -np.mean(np.where(upper_tail, log_density, censored_log_probability))

    return model_fit(start, bounds, objective, "L-BFGS-B")


def forecast_returns(equity_growth, vix_close, first_origin, last_origin, settings,
                     use_log_score=False):
    sessions = equity_growth.index
    scaled_returns = 100.0 * np.log(equity_growth.to_numpy())
    scaled_vix = VIX_SCALE * np.log(vix_close / VIX_CENTER)
    har = np.column_stack([
        np.ones(len(sessions)), scaled_vix,
        scaled_vix.rolling(5).mean(), scaled_vix.rolling(22).mean(),
    ])
    vix_values = scaled_vix.to_numpy()
    lookback = settings["lookback_sessions"]
    refit_interval = settings["refit_every_sessions"]
    if first_origin - lookback + 1 < 22:
        raise ValueError("Insufficient price history for the first forecast origin")
    tail_probability = settings["equity_tail_probability"]
    vix_percentile = settings["vix_percentile"]
    z_equity = ndtri(tail_probability)
    z_vix = ndtri(vix_percentile)
    es_factor = np.exp(-0.5 * z_equity**2 - LOG_SQRT_2PI) / tail_probability

    blocks = []
    for origin in range(first_origin, last_origin + 1, refit_interval):
        start = origin - lookback + 1
        end = min(origin + refit_interval - 1, last_origin)
        equity_fit = equity_parameters(
            scaled_returns[start:origin + 1], z_equity, tail_probability, use_log_score,
        )
        vix_fit = vix_parameters(
            vix_values[start:origin + 1], har[start - 1:origin], vix_percentile, use_log_score,
        )

        # Forward filtering within a refit block only propagates earlier shocks.
        _, equity_variances = variance_path(scaled_returns[start:end + 1], *equity_fit)
        vix_residuals = vix_values[start:end + 1] - np.einsum(
            "ij,j->i", har[start - 1:end], vix_fit[3:],
        )
        _, vix_variances = variance_path(vix_residuals, *vix_fit[:3])
        equity_scale = np.sqrt(equity_variances[origin - start:])
        vix_scale = np.sqrt(vix_variances[origin - start:])
        vix_mean = np.einsum("ij,j->i", har[origin:end + 1], vix_fit[3:])
        blocks.append(np.column_stack([
            z_equity * equity_scale,
            es_factor * equity_scale,
            VIX_CENTER * np.exp((vix_mean + z_vix * vix_scale) / VIX_SCALE),
        ]))

    return pd.DataFrame(
        np.vstack(blocks), index=sessions[first_origin:last_origin + 1],
        columns=["equity_var_pct", "equity_es_loss_pct", "vix_quantile"],
    )


def targets_at_open(forecasts, sessions, evaluation, lag, settings, equity_tickers):
    # Shift by actual equity sessions. The opening schedule uses the current and prior
    # session's week labels and cannot depend on prices or holidays later in the week.
    aligned = forecasts.reindex(sessions).shift(lag).loc[evaluation]
    if not np.isfinite(aligned.to_numpy()).all():
        raise ValueError("Missing a lagged forecast during evaluation")
    equity_flag = aligned["equity_es_loss_pct"] > settings["equity_expected_shortfall_limit_pct"]
    vix_flag = aligned["vix_quantile"] > settings["vix_limit_points"]
    count = equity_flag.to_numpy(dtype=int) + vix_flag.to_numpy(dtype=int)
    fractions = np.asarray(settings["equity_weights"])[count]
    targets = pd.DataFrame(
        np.column_stack([fractions, 1.0 - fractions]),
        index=evaluation, columns=equity_tickers,
    )
    weeks = pd.Series(evaluation.to_period("W-FRI"), index=evaluation)
    return targets.loc[weeks.ne(weeks.shift())]


def fill_at_open(current_values, cash, target, friction):
    before = current_values.sum() + cash
    lower, upper = 0.0, before
    # Find the largest target dollar allocation that leaves enough cash for both sides.
    for _ in range(48):
        middle = (lower + upper) / 2.0
        desired = target * middle
        fees = friction * np.abs(desired - current_values).sum()
        if desired.sum() <= before - fees:
            lower = middle
        else:
            upper = middle

    updated = target * lower
    changes = np.abs(updated - current_values)
    fees = friction * changes.sum()
    remaining_cash = (before - fees) - updated.sum()
    if remaining_cash < 0.0:
        raise ArithmeticError("Opening rebalance would overspend available cash")
    return updated, remaining_cash, changes.sum() / before, int((changes > 1e-10 * before).sum())


def backtest(overnight, intraday, targets, friction):
    positions = np.zeros(len(intraday.columns))
    cash = 1.0
    close_value = cash
    daily_results = []
    openings = overnight.to_numpy()
    closings = intraday.to_numpy()
    by_date = dict(zip(targets.index, targets.to_numpy(), strict=True))
    for i, date in enumerate(intraday.index):
        turnover = 0.0
        trades = 0
        if i > 0:
            positions *= openings[i]
        if date in by_date:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, by_date[date], friction,
            )
        positions *= closings[i]
        marked_value = positions.sum() + cash
        daily_results.append((marked_value / close_value - 1.0, turnover, trades))
        close_value = marked_value
    return pd.DataFrame(daily_results, index=intraday.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    if len(returns) < 2 or not np.isfinite(risk_free_returns.loc[returns.index]).all():
        raise ValueError("Insufficient observations for period metrics")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess = returns - risk_free_returns.loc[returns.index]
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1]**(SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def summarize_periods(daily_results, risk_free, oos_start):
    return {
        "is": metrics(daily_results.loc[daily_results.index < oos_start], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index >= oos_start], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def forecast_diagnostics(forecasts, equity_growth, vix_close, period, settings):
    # The prediction horizon is one session, independent of the execution lag.
    predictions = forecasts.reindex(equity_growth.index).shift(1).loc[period]
    equity_error = 100.0 * np.log(equity_growth.loc[period]) - predictions["equity_var_pct"]
    vix_error = vix_close.loc[period] - predictions["vix_quantile"]
    return {
        "equity_var_breach_rate": float((equity_error < 0).mean()),
        "equity_pinball_loss_pct": float(
            quantile_loss(equity_error, settings["equity_tail_probability"]).mean()
        ),
        "vix_quantile_coverage": float((vix_error <= 0).mean()),
        "vix_pinball_loss_points": float(
            quantile_loss(vix_error, settings["vix_percentile"]).mean()
        ),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    start, evaluation_start, oos_start, end = [
        pd.Timestamp(dates[key]) for key in ("fetch_start", "evaluation_start", "oos_start", "end")
    ]
    if not start < evaluation_start < oos_start < end:
        raise ValueError("Expected fetch_start < evaluation_start < oos_start < end")
    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    stressed_slippage = config["robustness"]["stressed_slippage_bps"]
    if type(lag) is not int or lag < 1:
        raise ValueError("The execution lag must be a positive integer number of sessions")
    if not (0 <= cost and 0 <= slippage < stressed_slippage and cost + stressed_slippage < 10000):
        raise ValueError("Costs must be nonnegative and the stress case must increase slippage")
    settings = config["model"]
    if not (0 < settings["equity_tail_probability"] < 0.5 < settings["vix_percentile"] < 1):
        raise ValueError("Expected a lower equity quantile and an upper VIX quantile")
    if (len(settings["equity_weights"]) != 3
            or not 0 <= settings["equity_weights"][2] <= settings["equity_weights"][1]
            <= settings["equity_weights"][0] <= 1):
        raise ValueError("The three long equity weights must fall as risk alerts increase")
    lookbacks = config["robustness"]["lookback_sessions"]
    if (len(set([settings["lookback_sessions"], *lookbacks])) != len(lookbacks) + 1
            or min([settings["lookback_sessions"], *lookbacks]) < 100
            or settings["refit_every_sessions"] < 1):
        raise ValueError("Expected distinct lookbacks of at least 100 and a positive refit interval")

    universe = config["universe"]
    history, fetched_at = fetch_data(universe, start, end)
    overnight, intraday, growth, vix = prepare_prices(history, universe, evaluation_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at open")

    equity = universe["equity"]
    tickers = [equity, universe["defensive"]]
    sessions = growth.index
    evaluation = sessions[sessions >= evaluation_start]
    in_sample = evaluation[evaluation < oos_start]
    first_origin = sessions.get_loc(evaluation[0]) - lag
    last_origin = sessions.get_loc(evaluation[-1]) - 1
    last_is_origin = sessions.get_loc(in_sample[-1]) - 1
    is_sessions = sessions[sessions < oos_start]
    is_equity_growth, is_vix = growth.loc[is_sessions, equity], vix.loc[is_sessions]
    proxy = universe["risk_free_proxy"]
    risk_free = growth.loc[evaluation, proxy] - 1.0
    risk_free.iloc[0] = intraday.loc[evaluation[0], proxy] - 1.0
    friction = (cost + slippage) / 10000.0

    def simulate(targets, period, rate):
        return backtest(
            overnight.loc[period, tickers], intraday.loc[period, tickers], targets, rate,
        )

    # Fix the official specification and run the alternatives on IS sessions only.
    official_is = forecast_returns(is_equity_growth, is_vix, first_origin, last_is_origin, settings)
    is_targets = targets_at_open(official_is, is_sessions, in_sample, lag, settings, tickers)
    print("ROBUSTNESS (IS only)", flush=True)
    robustness = {
        "official_is": metrics(simulate(is_targets, in_sample, friction), risk_free),
    }
    for lookback in lookbacks:
        alternative = forecast_returns(
            is_equity_growth, is_vix, first_origin, last_is_origin,
            settings | {"lookback_sessions": lookback},
        )
        targets = targets_at_open(alternative, is_sessions, in_sample, lag, settings, tickers)
        robustness[f"lookback_{lookback}"] = metrics(simulate(targets, in_sample, friction), risk_free)
    log_score = forecast_returns(
        is_equity_growth, is_vix, first_origin, last_is_origin, settings, use_log_score=True,
    )
    log_score_targets = targets_at_open(log_score, is_sessions, in_sample, lag, settings, tickers)
    robustness["gaussian_log_score"] = metrics(
        simulate(log_score_targets, in_sample, friction), risk_free,
    )
    robustness[f"slippage_{stressed_slippage:g}_bps"] = metrics(
        simulate(is_targets, in_sample, (cost + stressed_slippage) / 10000.0), risk_free,
    )
    for variant, result in robustness.items():
        print(f"  {variant}: {json.dumps(result, allow_nan=False)}")
    for variant, forecasts in (("official_is", official_is), ("gaussian_log_score", log_score)):
        diagnostic = forecast_diagnostics(forecasts, is_equity_growth, is_vix, in_sample, settings)
        print(f"  {variant} forecast diagnostics: {json.dumps(diagnostic, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(robustness)}")

    official = forecast_returns(growth[equity], vix, first_origin, last_origin, settings)
    if not np.allclose(official.loc[official_is.index], official_is, atol=1e-12, rtol=1e-12):
        raise ArithmeticError("Official forecast history changed when OOS rows were appended")
    targets = targets_at_open(official, sessions, evaluation, lag, settings, tickers)
    baseline = pd.DataFrame([[1.0, 0.0]], index=evaluation[:1], columns=tickers)
    result = summarize_periods(simulate(targets, evaluation, friction), risk_free, oos_start)
    benchmark = summarize_periods(simulate(baseline, evaluation, friction), risk_free, oos_start)
    if result["full"]["n_trades"] <= 1:
        raise RuntimeError("The strategy did not rebalance during the official period")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(result[period], allow_nan=False)}")
        print(f"BENCHMARK {equity} {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    out_of_sample = evaluation[evaluation >= oos_start]
    diagnostic = forecast_diagnostics(official, growth[equity], vix, out_of_sample, settings)
    print(f"FORECAST DIAGNOSTICS OOS: {json.dumps(diagnostic, allow_nan=False)}")

    payload = {
        "strategy": config["strategy"],
        "data_range": [evaluation[0].date().isoformat(), evaluation[-1].date().isoformat()],
        **result,
        "benchmark": benchmark["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(payload, allow_nan=False)}")


if __name__ == "__main__":
    main()

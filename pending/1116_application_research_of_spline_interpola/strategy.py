"""Weekly SPY exposure from cubic smoothing splines and rolling ARIMA forecasts.

Paper: Application Research of Spline Interpolation and ARIMA in the Field of
Stock Market Forecasting, Xitai Yu, 2023. https://arxiv.org/abs/2311.10759
Full text: https://arxiv.org/pdf/2311.10759
Paper license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (query2.finance.yahoo.com), via yfinance daily history.

Open-source and read-only references (no source copied):
- SciPy smoothing spline, BSD-3-Clause:
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.make_smoothing_spline.html
  https://github.com/scipy/scipy/blob/v1.18.0/scipy/interpolate/_bsplines.py
  https://github.com/scipy/scipy/blob/main/LICENSE.txt
- statsmodels rolling forecast tutorial and ARIMA, BSD-3-Clause:
  https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_forecasting.html
  https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html
  https://pypi.org/project/statsmodels/
  https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
- yfinance daily data interface, Apache-2.0:
  https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
  https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
- QuantConnect community ARIMA example, license unspecified, read only:
  https://www.quantconnect.com/forum/discussion/12511/arima-models-on-forecasting/
"""

import json
import signal
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.interpolate import make_smoothing_spline
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.arima.model import ARIMA
from threadpoolctl import threadpool_limits


PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False split-adjusted daily OHLC; forward total return "
    "with cash distributions reinvested at the ex-date open"
)
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
class YahooDailyChart:
    """Transport for yfinance's daily parser on Yahoo's public chart route."""

    def __init__(self, session, symbol):
        self.session = session
        self.url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"

    def get(self, url, params, timeout):
        if url != self.url:
            raise ValueError(f"Unexpected Yahoo chart route: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code} from {url}")
        return response

    cache_get = get


def fetch_raw_data(config):
    import re
    from tempfile import NamedTemporaryFile

    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    start = str(config["dates"]["data_start"])
    end = str((pd.Timestamp(config["dates"]["evaluation_end"]) + pd.Timedelta(days=1)).date())
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    raw_tables, fetch_times = {}, []

    for symbol in config["universe"].values():
        if not re.fullmatch(r"[A-Z]{1,6}", symbol):
            raise ValueError(f"Expected a US ETF symbol: {symbol!r}")
        snapshot = cache / f"yahoo_{symbol}_{start}_{end}.csv"
        if not snapshot.is_file():
            with new_session() as session:
                history = PriceHistory(YahooDailyChart(session, symbol), symbol, "America/New_York")
                table = history.history(
                    start=start, end=end, interval="1d", actions=True,
                    auto_adjust=False, repair=False, keepna=True, timeout=15,
                )
            if table.empty or not {"Open", "Close", "Dividends", "Stock Splits"} <= set(table):
                raise RuntimeError(f"No complete download for {symbol}.")
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            payload = table.to_csv(index_label="Date").encode("utf-8")
            with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as temporary:
                temporary_path = Path(temporary.name)
                try:
                    temporary.write(f"# fetched_at={stamp}\n".encode("utf-8") + payload)
                    temporary.close()
                    temporary_path.replace(snapshot)
                finally:
                    temporary_path.unlink(missing_ok=True)

        with snapshot.open("rb") as source:
            prefix = b"# fetched_at="
            header = source.readline().rstrip(b"\r\n")
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch time in {snapshot}.")
            fetch_times.append(datetime.fromisoformat(header[len(prefix):].decode("utf-8")))
            raw_tables[symbol] = pd.read_csv(source)

    return raw_tables, max(fetch_times).isoformat()
# --- END DATA FETCH ---


def total_return_bars(table):
    dates = pd.DatetimeIndex(pd.to_datetime(table["Date"].str.slice(stop=10), format="%Y-%m-%d"))
    if dates.empty or dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing US trading-session dates.")
    prices = table[["Open", "Close"]].set_axis(dates)
    distributions = table["Dividends"] + table.get("Capital Gains", 0.0)
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise ValueError("Missing or nonpositive daily quote.")
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Missing or negative cash distribution.")

    # Open and Close already use Yahoo's common split-adjusted share basis.
    # Shares held overnight receive D/Open new shares at the ex-date open.
    # The multiplier used for the opening quote has no fill-day close input.
    share_scale = (1.0 + distributions.to_numpy() / prices["Open"].to_numpy()).cumprod()
    return prices.mul(share_scale, axis=0)


def forecast_return(values, order, lag, horizon, max_iterations):
    model = ARIMA(values, order=order, trend="n", concentrate_scale=True)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.filterwarnings("ignore", message=r"Non-(stationary|invertible) starting .*", category=UserWarning)
            result = model.fit(cov_type="none", method_kwargs={"maxiter": max_iterations})
        if not result.mle_retvals["converged"]:
            return np.nan
        projected = result.forecast(steps=lag + horizon)
        value = np.expm1((projected[-1] - projected[lag - 1]) / 100.0)
    except (np.linalg.LinAlgError, FloatingPointError):
        return np.nan
    return value if np.isfinite(value) else np.nan


def weekly_fill_forecasts(bars, model, lag, first_fill):
    """Forecast at the first session's close each week, then shift to fill dates."""
    weeks = pd.Series(bars.index.to_period("W-SUN"), index=bars.index)
    first_session = weeks.ne(weeks.shift()).to_numpy()
    window = model["window_sessions"]
    time_steps = np.arange(window)
    orders = [tuple(model["open_order"]), tuple(model["close_order"])]
    log_prices = np.log(bars[["Open", "Close"]].to_numpy())
    scores = pd.Series(np.nan, index=bars.index, dtype=float)
    events = {"origins": 0, "open_failures": 0, "close_failures": 0, "both_failed": 0}
    for origin in range(max(window - 1, first_fill - lag), len(bars) - lag):
        if not first_session[origin]:
            continue
        events["origins"] += 1
        values = log_prices[origin - window + 1:origin + 1]
        values = 100.0 * (values - values[-1])
        if model["spline_lambda"] > 0:
            spline = make_smoothing_spline(time_steps, values, lam=model["spline_lambda"], axis=0)
            values = spline(time_steps)

        projections = [
            forecast_return(series, order, lag, model["horizon_sessions"], model["max_iterations"])
            for series, order in zip(values.T, orders, strict=True)
        ]
        available = np.isfinite(projections)
        events["open_failures"] += int(not available[0])
        events["close_failures"] += int(not available[1])
        events["both_failed"] += int(not available.any())
        if available.any():
            scores.iloc[origin] = float(np.nanmean(projections))
    return scores.shift(lag), events


def fill_cost_factors(execution):
    commission = execution["commission_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    buy_factor = (1.0 + slippage) * (1.0 + commission)
    sell_factor = (1.0 - slippage) * (1.0 - commission)
    return buy_factor, sell_factor


def simulate_forecasts(bars, fill_forecasts, execution):
    buy_factor, sell_factor = fill_cost_factors(execution)
    threshold = buy_factor / sell_factor - 1.0
    targets = fill_forecasts.gt(threshold).astype("boolean").where(fill_forecasts.notna())
    return simulate(bars, targets, buy_factor, sell_factor)


def simulate(bars, fill_targets, buy_factor, sell_factor):
    cash, units, previous_value = 1.0, 0.0, 1.0
    rows = []
    for (opening, closing), target in zip(
        bars[["Open", "Close"]].itertuples(index=False, name=None),
        fill_targets.reindex(bars.index),
        strict=True,
    ):
        before_fill = cash + units * opening
        trading_value = 0.0
        if pd.notna(target):
            if target and units == 0.0:
                units = cash / (opening * buy_factor)
                trading_value = units * opening
                cash = 0.0
            elif not target and units > 0.0:
                trading_value = units * opening
                cash += trading_value * sell_factor
                units = 0.0
        closing_value = cash + units * closing
        rows.append((closing_value / previous_value - 1.0, trading_value / before_fill,
                     int(trading_value > 0.0)))
        previous_value = closing_value

    return pd.DataFrame(rows, index=bars.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    if daily_results.empty:
        raise ValueError("Cannot measure an empty backtest period.")
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = (1.0 + returns).cumprod()
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(growth)) - 1.0),
        "ann_vol": vol * annual_scale,
        "sharpe": float(returns.mean() * annual_scale / vol) if vol > 0.0 else None,
        "sharpe_excess": float(excess.mean() * annual_scale / excess_vol) if excess_vol > 0.0 else None,
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    model, execution = config["model"], config["execution"]
    lag = execution["signal_lag_sessions"]
    if lag < 1 or model["horizon_sessions"] < 1 or model["window_sessions"] < 5:
        raise ValueError("A positive execution lag and horizon and at least five training observations are required.")
    axes = config["robustness"]
    rates = [execution["commission_bps"], execution["slippage_bps"], axes["higher_slippage_bps"]]
    if not all(0.0 <= rate < 10_000.0 for rate in rates):
        raise ValueError("Fee and slippage bps must be nonnegative and below 10,000.")

    tables, fetched_at = fetch_raw_data(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    equity = config["universe"]["equity"]
    bars = total_return_bars(tables[equity])
    risk_bars = total_return_bars(tables[config["universe"]["risk_free"]])
    if not bars.index.equals(risk_bars.index):
        raise ValueError("The equity and risk-free proxy have different daily session dates.")
    risk_free = risk_bars["Close"].pct_change()

    dates = config["dates"]
    end = pd.Timestamp(dates["evaluation_end"])
    if bars.index[-1] < end - pd.Timedelta(days=4) or bars.index[-1] > end:
        raise ValueError("Daily history did not reach the configured evaluation end.")
    first_fill = bars.index.searchsorted(pd.Timestamp(dates["evaluation_start"]))
    split = bars.index.searchsorted(pd.Timestamp(dates["oos_start"]))
    if not model["window_sessions"] + lag - 1 <= first_fill < split < len(bars):
        raise ValueError("History must include the full warm-up and both evaluation periods.")
    is_history = bars.iloc[:split]
    is_bars = is_history.iloc[first_fill:]
    is_forecasts, is_diagnostics = weekly_fill_forecasts(is_history, model, lag, first_fill)
    print("FIT_DIAGNOSTICS IS: " + json.dumps(is_diagnostics), flush=True)

    trials = 1
    print("ROBUSTNESS (IS ONLY)", flush=True)
    for strength in axes["spline_lambdas"]:
        if strength < 0:
            raise ValueError("Spline penalties must be nonnegative.")
        variant = {**model, "spline_lambda": strength}
        variant_forecasts, diagnostics = weekly_fill_forecasts(is_history, variant, lag, first_fill)
        variant_results = simulate_forecasts(is_bars, variant_forecasts, execution)
        print(f"spline_lambda={strength:g} | " + json.dumps(metrics(variant_results, risk_free), allow_nan=False)
              + " | fits=" + json.dumps(diagnostics), flush=True)
        trials += 1
    higher_slippage = axes["higher_slippage_bps"]
    stress = simulate_forecasts(is_bars, is_forecasts, {**execution, "slippage_bps": higher_slippage})
    print(f"slippage_bps={higher_slippage:g} | " + json.dumps(metrics(stress, risk_free), allow_nan=False), flush=True)
    trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}", flush=True)

    oos_forecasts, oos_diagnostics = weekly_fill_forecasts(bars, model, lag, split)
    print("FIT_DIAGNOSTICS OOS: " + json.dumps(oos_diagnostics), flush=True)
    official_forecasts = is_forecasts.combine_first(oos_forecasts)
    evaluation_bars = bars.iloc[first_fill:]
    daily_results = simulate_forecasts(evaluation_bars, official_forecasts, execution)
    buy_and_hold = pd.Series(True, index=evaluation_bars.index)
    benchmark = simulate(evaluation_bars, buy_and_hold, *fill_cost_factors(execution))
    oos_date = bars.index[split]
    summary = {
        "strategy": config["strategy"],
        "data_range": [str(evaluation_bars.index[0].date()), str(evaluation_bars.index[-1].date())],
        "is": metrics(daily_results.loc[daily_results.index < oos_date], risk_free),
        "oos": metrics(daily_results.loc[oos_date:], risk_free),
        "full": metrics(daily_results, risk_free),
        "benchmark": metrics(benchmark, risk_free),
    }
    if summary["full"]["n_trades"] == 0:
        raise RuntimeError("The configured strategy had no executed trades.")
    for period in ("is", "oos", "full", "benchmark"):
        label = f"BENCHMARK ({equity} buy and hold)" if period == "benchmark" else period.upper()
        print(f"{label}: " + json.dumps(summary[period], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(summary, allow_nan=False))


def stop_on_timeout(_signum, _frame):
    raise TimeoutError("The research run reached its 14-minute limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.alarm(14 * 60)
    try:
        with threadpool_limits(limits=1, user_api="blas"):
            main()
    finally:
        signal.alarm(0)

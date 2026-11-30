"""C604 research strategy applying conditional tail forecasts to SPY exposure.

Paper: Tail risk forecasting with semi-parametric regression models by incorporating
overnight information, Cathy W.S. Chen, Takaaki Koike, Wei-Hsuan Shau (2024).
https://arxiv.org/abs/2402.07134 and https://arxiv.org/html/2402.07134v1
(arXiv non-exclusive distribution license 1.0). Journal: https://doi.org/10.1002/for.3090.

Research references:
- CAViaR example, BSD-3-Clause: https://github.com/yatshunlee/CAViaR
- scikit-learn conditional quantile estimator, BSD-3-Clause:
  https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.QuantileRegressor.html
  https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/linear_model/_quantile.py
- statsmodels tutorial and package, BSD-3-Clause:
  https://www.statsmodels.org/stable/examples/notebooks/generated/quantile_regression.html
  https://pypi.org/project/statsmodels/
- Other implementations reviewed at the project or example level:
  https://cran.r-project.org/web/packages/QuantileModels/index.html (GPL-3.0-or-later)
  https://github.com/steinarv/quantileVaR (GPL-2 or GPL-3)
  https://github.com/jstriaukas/dynquant (no license found)
  https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_24b53666be948d9d2aa03a6b00c93647.html
  (QuantConnect community example, no reuse license found).
No reference code was copied. The strategy calls the installed scikit-learn estimator.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF bars and actions.
yfinance, Apache-2.0: https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import QuantileRegressor
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_yahoo(symbols, start, end, cache):
    import yfinance as yf
    from curl_cffi.requests import Session

    class PublicChartSession(Session):
        def request(self, method, url, *args, **kwargs):
            chart_urls = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method.upper() != "GET" or not url.startswith(chart_urls):
                raise ConnectionError("Only public Yahoo Finance Chart endpoints are allowed")
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    with TemporaryDirectory(dir=cache) as session_cache:
        yf.set_tz_cache_location(session_cache)
        yf.config.network.retries = 0
        with PublicChartSession(impersonate="chrome") as session:
            return yf.download(
                symbols, start=str(start), end=str(end), interval="1d", actions=True,
                auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
                threads=False, progress=False, timeout=10, session=session,
                multi_level_index=True,
            )


def fetch_raw_table(symbols, start, end):
    """Preserve the full yfinance result as CSV before selecting or adjusting bars."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    snapshot = cache / f"yahoo_daily_{'-'.join(sorted(symbols))}_{start}_{end}.csv"
    if not snapshot.is_file():
        raw = download_yahoo(symbols, start, end, cache)
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")
        for symbol in symbols:
            for field in ("Open", "High", "Low", "Close", "Dividends", "Stock Splits"):
                if (field, symbol) not in raw or raw[field, symbol].isna().any():
                    raise RuntimeError(f"Yahoo Finance returned incomplete {field} for {symbol}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Yahoo Chart responds with JSON. The CSV payload is the unchanged yfinance table.
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache, suffix=".tmp", delete=False) as temporary:
            pending = Path(temporary.name)
            try:
                temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                temporary.write(payload)
                temporary.close()
                pending.replace(snapshot)
            finally:
                pending.unlink(missing_ok=True)

    marker = b"# fetched_at="
    with snapshot.open("rb") as source:
        header = source.readline()
        if not header.startswith(marker):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = datetime.fromisoformat(header[len(marker):].decode("ascii").strip())
        if fetched_at.tzinfo is None:
            raise ValueError(f"Missing time zone in {snapshot} fetch timestamp")
        raw = pd.read_csv(BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at.isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    tail_probability: float
    training_sessions: int
    refit_every_sessions: int
    range_sessions: int
    tail_state_sessions: int
    threshold_sessions: int
    threshold_quantile: float

    def __post_init__(self):
        if not 0 < self.tail_probability < 0.5 or not 0 < self.threshold_quantile < 1:
            raise ValueError("Expected a lower-tail probability and an interior risk threshold")
        windows = (self.training_sessions, self.refit_every_sessions, self.range_sessions,
                   self.tail_state_sessions, self.threshold_sessions)
        if any(type(length) is not int or length < 1 for length in windows):
            raise ValueError("Model windows must be positive integer session counts")
        if self.training_sessions * self.tail_probability < 10:
            raise ValueError("The training window must contain at least ten expected tail observations")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lag_sessions) is not int or self.lag_sessions < 1:
            raise ValueError("Signals must lag by at least one session")
        if not 0 <= self.cost_bps < 10_000 or not 0 <= self.slippage_bps < 10_000:
            raise ValueError("Execution charges must be nonnegative and below 10,000 bps")


def prepare_bars(raw, symbol):
    bars = raw.xs(symbol, axis=1, level=1)
    quotes = bars[["Open", "High", "Low", "Close"]].astype(float)
    distributions = bars["Dividends"] + bars.get("Capital Gains", 0.0)
    actions = np.column_stack((distributions, bars["Stock Splits"]))
    if (not np.isfinite(quotes.to_numpy()).all() or (quotes <= 0).any().any()
            or (quotes["High"] < quotes["Low"]).any()
            or not np.isfinite(actions).all() or (actions < 0).any()):
        raise ValueError(f"Missing or invalid Yahoo Finance bars or actions for {symbol}")

    # Yahoo normalizes quotes and distributions to the same split basis.
    # Reinvest each distribution at its ex-date open in forward total-return units.
    reinvestment = (1 + distributions / quotes["Open"]).cumprod()
    return quotes.mul(reinvestment, axis=0)


def risk_forecast(bars, model, lag):
    previous_close = bars["Close"].shift(1)
    gap = 100 * np.log(bars["Open"] / previous_close)
    close_return = 100 * np.log(bars["Close"] / previous_close)
    range_variance = np.log(bars["High"] / bars["Low"]) ** 2 / (4 * np.log(2))
    features = pd.DataFrame({
        "positive_gap": gap.clip(lower=0),
        "negative_gap": -gap.clip(upper=0),
        "range_volatility": 100 * np.sqrt(range_variance.rolling(model.range_sessions).mean()),
        "recent_tail": close_return.rolling(model.tail_state_sessions).quantile(model.tail_probability),
    }, index=bars.index)

    opening = bars["Open"]
    # For an origin i the label covers opens i+lag and i+lag+1.
    target = 100 * np.log(opening.shift(-lag - 1) / opening.shift(-lag))
    feature_start = max(model.range_sessions - 1, model.tail_state_sessions)
    first_fit = feature_start + model.training_sessions + lag
    predictor_inputs = features.to_numpy()
    observed_targets = target.to_numpy()
    forecast = pd.Series(np.nan, index=bars.index, name="return_quantile")
    for origin in range(first_fit, len(bars), model.refit_every_sessions):
        # Exclusive endpoint, so even the newest training label ends at this origin's open.
        train_end = origin - lag
        train_start = train_end - model.training_sessions
        estimator = QuantileRegressor(quantile=model.tail_probability, alpha=0.0, solver="highs")
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            estimator.fit(predictor_inputs[train_start:train_end], observed_targets[train_start:train_end])
        next_refit = min(origin + model.refit_every_sessions, len(bars))
        forecast.iloc[origin:next_refit] = estimator.predict(predictor_inputs[origin:next_refit])
    return forecast


def exposure_at_open(forecast, model, lag):
    loss_var = (-forecast).clip(lower=0)
    cutoff = loss_var.shift(1).rolling(model.threshold_sessions).quantile(model.threshold_quantile)
    close_target = loss_var.le(cutoff).where(cutoff.notna() & loss_var.notna())
    return close_target.shift(lag)


def simulate(bars, invested, execution):
    cost = execution.cost_bps / 10_000
    slippage = execution.slippage_bps / 10_000
    cash, units, previous_value = 1.0, 0.0, 1.0
    rows = []
    for (opening, closing), target in zip(bars[["Open", "Close"]].to_numpy(), invested, strict=True):
        opening_value = cash + units * opening
        traded_value = 0.0
        if target and units == 0:
            # Spend the available cash inclusive of commission and adverse open slippage.
            units = cash / (opening * (1 + slippage) * (1 + cost))
            traded_value = units * opening
            cash = 0.0
        elif not target and units > 0:
            traded_value = units * opening
            cash += traded_value * (1 - slippage) * (1 - cost)
            units = 0.0

        value = cash + units * closing
        rows.append((value / previous_value - 1, traded_value / opening_value, int(traded_value > 0)))
        previous_value = value
    return pd.DataFrame(rows, index=bars.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"]
    excess = returns - bill_returns.loc[returns.index]
    growth = (1 + returns).cumprod().to_numpy()
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    daily_vol = returns.std(ddof=1)
    daily_excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(daily_vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / daily_vol * np.sqrt(SESSIONS_PER_YEAR)) if daily_vol > 0 else None,
        "sharpe_excess": (float(excess.mean() / daily_excess_vol * np.sqrt(SESSIONS_PER_YEAR))
                          if daily_excess_vol > 0 else None),
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bill_returns, oos_start):
    is_mask = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_mask], bill_returns),
        "oos": metrics(daily_results.loc[~is_mask], bill_returns),
        "full": metrics(daily_results, bill_returns),
    }


def run_strategy(bars, first_session, model, execution):
    forecast = risk_forecast(bars, model, execution.lag_sessions)
    targets = exposure_at_open(forecast, model, execution.lag_sessions).loc[first_session:]
    if targets.isna().any():
        raise ValueError("Insufficient warmup for the configured training and risk threshold windows")
    return simulate(bars.loc[targets.index], targets.to_numpy(dtype=bool), execution)


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    [symbol] = config["universe"]
    bill_symbol = config["risk_free_ticker"]
    if bill_symbol != "BIL" or symbol == bill_symbol or not (symbol.isascii() and symbol.isalpha() and symbol.isupper()):
        raise ValueError("Expected one equity ETF ticker and BIL as the excess-return reference")

    dates = config["dates"]
    download_start, first_session, oos_start, last_session = (
        pd.Timestamp(dates[key]) for key in ("download_start", "first_session", "oos_start", "last_session")
    )
    if not download_start < first_session < oos_start < last_session:
        raise ValueError("Expected chronological warmup, IS and OOS dates")
    download_end = last_session + pd.Timedelta(days=1)
    raw, fetched_at = fetch_raw_table([symbol, bill_symbol], download_start.date(), download_end.date())
    if raw.index.hasnans or not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance session dates must be unique and increasing")
    raw = raw.loc[download_start:last_session]
    if (not all(day in raw.index for day in (first_session, oos_start, last_session))
            or raw.index[0] > download_start + pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance history does not cover the configured dates")
    bars = prepare_bars(raw, symbol)
    bill_returns = prepare_bars(raw, bill_symbol)["Close"].pct_change()
    model = Model(**config["model"])
    execution = Execution(**config["execution"])

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with forward ex-date open reinvestment")
    print("ROBUSTNESS IS only", flush=True)
    combos_tried = 0
    is_bars = bars.loc[bars.index < oos_start]
    for name, changes in config["robustness"].items():
        variant_model = replace(model, **changes.get("model", {}))
        variant_execution = replace(execution, **changes.get("execution", {}))
        trial = run_strategy(is_bars, first_session, variant_model, variant_execution)
        combos_tried += 1
        print(f"ROBUSTNESS IS {name}: " + json.dumps(metrics(trial, bill_returns), allow_nan=False), flush=True)

    daily_results = run_strategy(bars, first_session, model, execution)
    combos_tried += 1
    periods = period_metrics(daily_results, bill_returns, oos_start)
    if any(periods[period]["n_trades"] < 1 for period in ("is", "oos")):
        raise RuntimeError("The official run must contain trades in both IS and OOS")

    benchmark_bars = bars.loc[daily_results.index]
    benchmark_daily = simulate(benchmark_bars, np.ones(len(benchmark_bars), dtype=bool), execution)
    benchmark = period_metrics(benchmark_daily, bill_returns, oos_start)
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(periods[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark[period], allow_nan=False))

    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    print("已回测 | 仅供研究 | 待审查")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())],
        **periods,
        "benchmark": {"name": f"{symbol} buy and hold", **benchmark},
    }, allow_nan=False))


if __name__ == "__main__":
    main()

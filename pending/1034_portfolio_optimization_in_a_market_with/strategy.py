"""Weekly ETF allocation using a one-sided Gaussian drift filter.

Paper: Abdelali Gabih, Ralf Wunderlich (2023), Portfolio Optimization in a
Market with Hidden Gaussian Drift and Randomly Arriving Expert Opinions:
Modeling and Theoretical Results. https://arxiv.org/abs/2308.02049
First edition PDF (arXiv non-exclusive distribution license):
https://arxiv.org/pdf/2308.02049v1
Journal edition (CC BY 4.0): https://link.springer.com/article/10.1007/s10479-025-06796-1

Open-source method references; the implementation below is independently written.
statsmodels local linear trend example (BSD-3-Clause):
https://github.com/statsmodels/statsmodels/blob/main/examples/python/statespace_local_linear_trend.py
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
pykalman sequential filter update (BSD-3-Clause):
https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py
https://github.com/pykalman/pykalman/blob/main/LICENSE
https://pypi.org/project/pykalman/

Data source: Yahoo Finance via yfinance (SPY, SHV, BIL) and FRED (T10Y2Y).
https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y
"""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC; forward total-return units with ex-date open reinvestment"


# --- DATA FETCH (network) ---
def fetch_data(tickers, macro_series, start, end):
    from datetime import UTC, datetime
    from io import BytesIO
    from tempfile import NamedTemporaryFile, TemporaryDirectory
    from urllib.parse import urlsplit

    import yfinance as yf
    from curl_cffi.requests import Session

    class PublicDataSession(Session):
        def request(self, method, url, **kwargs):
            endpoint = urlsplit(url)
            host = endpoint.hostname or ""
            if endpoint.scheme != "https" or not (
                host in {"finance.yahoo.com", "fred.stlouisfed.org"}
                or host.endswith(".finance.yahoo.com")
            ):
                raise ConnectionError(f"Data request outside permitted hosts: {host}")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    def read_snapshot(path, download):
        if path.is_file():
            with path.open("rb") as snapshot:
                stamp = snapshot.readline().decode("ascii").strip()
                if not stamp.startswith("# fetched_at="):
                    raise ValueError(f"Missing fetch timestamp in {path}")
                fetched_at = datetime.fromisoformat(stamp.removeprefix("# fetched_at="))
                return pd.read_csv(snapshot), fetched_at

        payload = download()
        fetched_at = datetime.now(UTC)
        raw = pd.read_csv(BytesIO(payload))
        if raw.empty:
            raise ValueError(f"Empty source table for {path.name}")
        with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as staging:
            try:
                staging.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii"))
                staging.write(payload)
                staging.close()
                Path(staging.name).replace(path)
            finally:
                Path(staging.name).unlink(missing_ok=True)
        return raw, fetched_at

    def download_prices(ticker):
        raw = yf.Ticker(ticker, session=session).history(
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            keepna=True,
            timeout=12,
        )
        if raw.empty or not {"Open", "Close", "Dividends", "Stock Splits"} <= set(raw):
            raise ValueError(f"Missing Yahoo price or action data for {ticker}")
        # Yahoo chart responses are JSON. Preserve the returned yfinance table as CSV.
        return raw.to_csv().encode("utf-8")

    def download_macro():
        response = session.get(
            "https://fred.stlouisfed.org/graph/fredgraph.csv",
            params={"id": macro_series},
            timeout=20,
        )
        response.raise_for_status()
        if response.status_code != 200 or not response.content.startswith(
            (f"observation_date,{macro_series}".encode(), f"DATE,{macro_series}".encode())
        ):
            raise ValueError(f"Unexpected FRED response for {macro_series}")
        return response.content

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    yf.config.debug.hide_exceptions = False
    with TemporaryDirectory(dir=cache) as yf_cache, PublicDataSession(impersonate="chrome") as session:
        yf.set_tz_cache_location(yf_cache)
        raw_macro, macro_timestamp = read_snapshot(cache / f"fred_{macro_series}.csv", download_macro)
        raw_prices = {}
        timestamps = [macro_timestamp]
        for ticker in tickers:
            path = cache / f"yf_{ticker}_{start.date()}_{end.date()}.csv"
            raw_prices[ticker], timestamp = read_snapshot(path, lambda: download_prices(ticker))
            timestamps.append(timestamp)
    return raw_prices, raw_macro, max(timestamps)
# --- END DATA FETCH ---


def total_return_prices(raw, ticker):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str[:10]), name="date")
    raw = raw.set_index(dates)
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError(f"Unordered or duplicate Yahoo dates for {ticker}")

    opens = raw["Open"]
    closes = raw["Close"]
    splits = raw["Stock Splits"]
    distributions = raw["Dividends"] + raw.get("Capital Gains", 0.0)
    if not np.isfinite(raw[["Open", "Close", "Stock Splits"]]).all().all():
        raise ValueError(f"Missing price or split fields for {ticker}")
    if (opens <= 0).any() or (closes <= 0).any():
        raise ValueError(f"Nonpositive Yahoo price for {ticker}")
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError(f"Invalid Yahoo cash distribution for {ticker}")
    if (splits < 0).any():
        raise ValueError(f"Invalid Yahoo split ratio for {ticker}")

    # Yahoo prices and distributions already share a split-adjusted basis.
    # On a split day reject an opening gap that is closer to an unadjusted split.
    split_gap = np.log(opens / closes.shift(1)).loc[splits.ne(0)]
    if ((split_gap + np.log(splits.loc[split_gap.index])).abs() < split_gap.abs()).any():
        raise ValueError(f"Unexpected Yahoo opening price around a split for {ticker}")

    # An incumbent receives the distribution before the open switch. A new
    # position earns only the intraday price ratio on that date.
    intraday_growth = closes / opens
    overnight_growth = (opens + distributions) / closes.shift(1)
    overnight_growth.iloc[0] = 1.0
    adjusted_close = (overnight_growth * intraday_growth).cumprod()
    adjusted_open = adjusted_close.shift(1, fill_value=1.0) * overnight_growth
    return adjusted_open, adjusted_close


def macro_observations(raw_macro, macro_series):
    dates = pd.to_datetime(raw_macro.iloc[:, 0])
    values = pd.to_numeric(raw_macro[macro_series].replace(".", np.nan), errors="raise")
    observations = pd.Series(values.to_numpy(), index=pd.DatetimeIndex(dates)).dropna().sort_index()
    if not observations.index.is_unique or not np.isfinite(observations).all():
        raise ValueError("Invalid or duplicate FRED observations")
    return observations


def released_spread(observations, sessions, lag):
    # Pre-sample values can seed the first session. Each later observation
    # first enters on the requested session strictly after its source date.
    positions = sessions.searchsorted(observations.index, side="right") + lag - 1
    available = positions < len(sessions)
    dated = pd.Series(observations.to_numpy()[available], index=sessions[positions[available]])
    return dated.loc[~dated.index.duplicated(keep="last")].reindex(sessions).ffill()


def weekly_targets(closes, observations, equity, defensive, risk_free, model, execution):
    excess_log = np.log(closes[equity]).diff() - np.log(closes[risk_free]).diff()
    loading = model["macro_loading_annual_per_pp"]
    equilibrium = pd.Series(0.0, index=closes.index)
    if loading:
        macro = released_spread(observations, closes.index, execution["macro_lag_sessions"])
        equilibrium = macro * loading / SESSIONS_PER_YEAR
    noise = excess_log.rolling(model["volatility_window_sessions"]).std().shift(1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    noise = noise.fillna(model["initial_volatility_annual"] / annualizer)
    obs_var = noise.clip(lower=model["volatility_floor_annual"] / annualizer).pow(2)

    persistence = np.exp(-np.log(2) / model["half_life_sessions"])
    mean = 0.0
    variance = (model["drift_std_annual"] / SESSIONS_PER_YEAR) ** 2
    innovation_var = (1.0 - persistence**2) * variance
    scores = np.full(len(closes), np.nan)

    for i, (observation, center, measurement_var) in enumerate(zip(excess_log, equilibrium, obs_var)):
        if not np.isfinite(observation) or not np.isfinite(center):
            continue
        prior_mean = persistence * mean + (1 - persistence) * center
        prior_var = persistence**2 * variance + innovation_var
        gain = prior_var / (prior_var + measurement_var)
        mean = prior_mean + gain * (observation - prior_mean)
        variance = (1 - gain) * prior_var

        forecast_mean = persistence * mean + (1 - persistence) * center
        forecast_var = persistence**2 * variance + innovation_var
        scores[i] = forecast_mean / np.sqrt(forecast_var)

    week = pd.Series(closes.index.to_period("W-SUN"), index=closes.index)
    signal_dates = week.ne(week.shift(1)) & np.isfinite(scores)
    targets = pd.Series(np.where(scores > model["entry_z"], equity, defensive), index=closes.index)
    return targets.where(signal_dates).shift(execution["signal_lag_sessions"]).ffill()


def backtest(opens, closes, targets, cost_bps, slippage_bps):
    fee = cost_bps / 10_000
    slip = slippage_bps / 10_000
    target_columns = opens.columns.get_indexer(targets)
    if (target_columns < 0).any():
        raise ValueError("Missing allocation target; more warm-up data may be needed")

    position = None
    units = 0.0
    cash = previous_value = 1.0
    daily_results = []
    for open_row, close_row, target in zip(opens.to_numpy(), closes.to_numpy(), target_columns):
        gross_traded = 0.0
        trades = 0
        pretrade_value = cash if position is None else cash + units * open_row[position]
        if target != position:
            if position is not None:
                gross_sale = units * open_row[position]
                cash += gross_sale * (1 - slip) * (1 - fee)
                gross_traded += gross_sale
                trades += 1
            units = cash / (open_row[target] * (1 + slip) * (1 + fee))
            gross_traded += units * open_row[target]
            cash = 0.0
            position = target
            trades += 1

        value = cash + units * close_row[position]
        daily_results.append((value / previous_value - 1, gross_traded / pretrade_value, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "traded", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reported period requires at least two sessions")

    def sharpe(series):
        volatility = series.std()
        return float(series.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None

    growth = (1 + returns).cumprod()
    drawdowns = growth / growth.cummax().clip(lower=1.0) - 1
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth.iloc[-1] ** (1 / years) - 1),
        "ann_vol": float(returns.std() * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[returns.index]),
        "max_drawdown": float(drawdowns.min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(daily_results["traded"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    equity, defensive, risk_free_ticker = (universe[key] for key in ("equity", "defensive", "risk_free"))
    tickers = (equity, defensive, risk_free_ticker)
    macro_series = config["macro_series"]
    if len(set(tickers)) != 3 or not all(re.fullmatch(r"[A-Z][A-Z0-9]{0,5}", t) for t in tickers):
        raise ValueError("Specify three distinct US ETF symbols")
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", macro_series):
        raise ValueError("Specify a single FRED series identifier")
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    warmup, start, is_end, end = (dates[key] for key in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start < is_end < end:
        raise ValueError("Warm-up, evaluation start, IS end and evaluation end must be ordered")
    execution = config["execution"]
    if execution["signal_lag_sessions"] < 1 or execution["macro_lag_sessions"] < 2:
        raise ValueError("Signal lag must be at least one session and release lag at least two sessions")
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    robust = config["robustness"]
    higher_cost, higher_slippage = robust["higher_cost_bps"], robust["higher_slippage_bps"]
    if not (0 <= cost < higher_cost < 10_000 and 0 <= slippage < higher_slippage < 10_000):
        raise ValueError("Invalid base or stress-case trading frictions")

    model = config["model"]
    if min(model[key] for key in ("half_life_sessions", "drift_std_annual", "volatility_floor_annual")) <= 0:
        raise ValueError("Model half-life, drift dispersion and volatility floor must be positive")
    if model["volatility_window_sessions"] < 2 or min(robust["half_life_sessions"]) <= 0:
        raise ValueError("Invalid volatility window or half-life sensitivity")

    raw_prices, raw_macro, fetched_at = fetch_data(tickers, macro_series, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    # The reference ticker defines the session grid. Reject unequal ETF coverage.
    series = {ticker: total_return_prices(raw_prices[ticker], ticker) for ticker in tickers}
    sessions = series[equity][0].index
    if not all(part[0].index.equals(sessions) for part in series.values()):
        raise ValueError("Yahoo ETF session calendars disagree")
    if sessions[0] > warmup + pd.Timedelta(days=7) or sessions[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Yahoo ETF history does not cover the configured window")

    opens = pd.DataFrame({ticker: pair[0] for ticker, pair in series.items()}).loc[warmup:end]
    closes = pd.DataFrame({ticker: pair[1] for ticker, pair in series.items()}).loc[warmup:end]
    observations = macro_observations(raw_macro, macro_series).loc[:end]
    if observations.empty or observations.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("FRED observations do not cover the configured window")

    risk_free = closes[risk_free_ticker].pct_change().loc[start:]
    first = risk_free.index[0]
    risk_free.loc[first] = closes.loc[first, risk_free_ticker] / opens.loc[first, risk_free_ticker] - 1

    def targets(close_data, macro_data, settings):
        return weekly_targets(close_data, macro_data, equity, defensive, risk_free_ticker, settings, execution)

    close_is = closes.loc[:is_end]
    macro_is = observations.loc[:is_end]
    full_targets = targets(closes, observations, model)
    is_targets = targets(close_is, macro_is, model)
    pd.testing.assert_series_equal(full_targets.loc[:is_end], is_targets)
    print("LOOKAHEAD_CHECK: IS target prefix agrees with the truncated-input rerun")

    official = backtest(opens.loc[start:], closes.loc[start:], full_targets.loc[start:], cost, slippage)
    if min(official.loc[:is_end, "trades"].sum(), official.loc[official.index > is_end, "trades"].sum()) == 0:
        raise RuntimeError("The official strategy must have fills in both periods")
    if official["trades"].sum() < 3:
        raise RuntimeError("The official strategy must switch between the two ETFs")

    benchmark_targets = pd.Series(equity, index=official.index)
    benchmark = backtest(opens.loc[start:], closes.loc[start:], benchmark_targets, cost, slippage)

    print("ROBUSTNESS (IS only)")
    variants = [
        *[(f"half_life_sessions={v}", {"half_life_sessions": v}, cost, slippage) for v in robust["half_life_sessions"]],
        *[(f"entry_z={v}", {"entry_z": v}, cost, slippage) for v in robust["entry_z"]],
        ("returns_only", {"macro_loading_annual_per_pp": 0.0}, cost, slippage),
        (f"cost_bps={higher_cost}, slippage_bps={higher_slippage}", {}, higher_cost, higher_slippage),
    ]
    trials = 1
    risk_free_is = risk_free.loc[:is_end]
    for label, changes, fee, slip in variants:
        variant_targets = targets(close_is, macro_is, model | changes).loc[start:]
        variant = backtest(opens.loc[start:is_end], close_is.loc[start:], variant_targets, fee, slip)
        trials += 1
        print(f"  {label}: {json.dumps(metrics(variant, risk_free_is), allow_nan=False)}")

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first.date().isoformat(), "end": official.index[-1].date().isoformat()},
    }
    for name, mask in (("is", official.index <= is_end), ("oos", official.index > is_end), ("full", slice(None))):
        results[name] = metrics(official.loc[mask], risk_free)
        print(f"STRATEGY {name.upper()}: {json.dumps(results[name], allow_nan=False)}")
        benchmark_result = metrics(benchmark.loc[mask], risk_free)
        print(f"BENCHMARK {equity} {name.upper()}: {json.dumps(benchmark_result, allow_nan=False)}")
    results["benchmark"] = benchmark_result
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

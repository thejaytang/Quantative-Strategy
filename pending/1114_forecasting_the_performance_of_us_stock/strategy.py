"""Weekly SPY and IWM exposure from walk-forward random forest forecasts.

Paper: Forecasting the Performance of US Stock Market Indices During COVID-19: RF vs LSTM
Reza Nematirad, Amin Ahmadisharaf, Ali Lashgari (2023).
https://arxiv.org/abs/2306.03620 | https://arxiv.org/pdf/2306.03620
arXiv non-exclusive distribution license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Research references, methodology only:
- market-direction (MIT): https://github.com/madeiragab/market-direction
  https://github.com/madeiragab/market-direction/blob/main/src/marketdir/backtest.py
  https://github.com/madeiragab/market-direction/blob/main/scripts/check_leakage.py
- scikit-learn lagged forecasting example (BSD-3-Clause):
  https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html
- Stock Movement Prediction Algorithm (no public license shown):
  https://github.com/hb494/stock-movement-prediction
- QuantConnect Random Forest Regression (example license unspecified, read only):
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/random-forest-regression
- skforecast (BSD-3-Clause software, CC BY-NC-SA 4.0 documentation):
  https://pypi.org/project/skforecast/

Data source: Yahoo Finance (finance.yahoo.com), using yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
Yahoo Help (no open license stated): https://help.yahoo.com/kb/SLN28256.html
"""

import io
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestRegressor


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC; forward total return with distributions reinvested at the ex-date open"


# --- DATA FETCH (network) ---
class YahooChartTransport:
    """Limit yfinance's daily-history parser to the public Finance chart route."""

    def __init__(self, session, symbol):
        self.session = session
        self.chart_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"

    def get(self, url, *, params, timeout):
        if url != self.chart_url:
            raise ValueError(f"Unexpected URL requested by yfinance: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo Finance returned HTTP {response.status_code} for {url}")
        return response

    cache_get = get


def fetch_data(config):
    from curl_cffi.requests import Session
    from yfinance.scrapers.history import PriceHistory

    dates = config["dates"]
    start = str(pd.Timestamp(dates["data_start"]).date())
    end = str((pd.Timestamp(dates["evaluation_end"]) + timedelta(days=1)).date())
    universe = config["universe"]
    symbols = [*universe["equity_etfs"], universe["risk_free"]]
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    raw_tables, timestamps = {}, []
    with Session(impersonate="chrome") as session:
        for symbol in symbols:
            if re.fullmatch(r"[A-Z]{1,6}", symbol) is None:
                raise ValueError(f"Expected a US ETF ticker, got {symbol!r}")
            path = cache / f"yahoo_{symbol}_{start}_{end}.csv"
            if path.is_file():
                header, payload = path.read_bytes().split(b"\n", 1)
                if not header.startswith(b"# fetched_at=") or not payload:
                    raise ValueError(f"Invalid snapshot: {path}")
                stamp = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode())
            else:
                history = PriceHistory(YahooChartTransport(session, symbol), symbol, "America/New_York")
                table = history.history(start=start, end=end, interval="1d", auto_adjust=False,
                                        actions=True, repair=False, keepna=True, timeout=12)
                if table.empty or not {"Open", "Close", "Dividends", "Stock Splits"} <= set(table.columns):
                    raise ValueError(f"Incomplete Yahoo Finance daily history for {symbol}")
                payload = table.to_csv().encode("utf-8")
                stamp = datetime.now(timezone.utc)
                with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as temp:
                    temp_path = Path(temp.name)
                    try:
                        temp.write(f"# fetched_at={stamp.isoformat()}\n".encode() + payload)
                        temp.close()
                        temp_path.replace(path)
                    finally:
                        temp_path.unlink(missing_ok=True)
            raw_tables[symbol] = pd.read_csv(io.BytesIO(payload))
            timestamps.append(stamp)
    return raw_tables, max(timestamps)
# --- END DATA FETCH ---


def total_return_prices(raw_tables):
    openings, closings = {}, {}
    common_dates = None
    for symbol, table in raw_tables.items():
        dates = pd.DatetimeIndex(pd.to_datetime(table["Date"].str[:10], format="%Y-%m-%d"))
        if dates.empty or not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid session index for {symbol}")
        if common_dates is not None and not dates.equals(common_dates):
            raise ValueError(f"Yahoo Finance session calendar does not match for {symbol}")
        common_dates = dates
        fields = table.set_index(dates)
        opening, closing = fields["Open"], fields["Close"]
        distributions = fields["Dividends"] + fields.get("Capital Gains", 0.0)
        prices = fields[["Open", "Close"]].to_numpy()
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError(f"Missing or nonpositive price for {symbol}")
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Invalid cash distribution for {symbol}")

        # Yahoo's Open and Close already share a split-adjusted share basis.
        # An existing position earns the distribution across the overnight step.
        overnight = (opening + distributions) / closing.shift(1)
        overnight.iloc[0] = 1.0
        close_index = (overnight * (closing / opening)).cumprod()
        openings[symbol] = close_index.shift(1, fill_value=1.0) * overnight
        closings[symbol] = close_index
    return pd.DataFrame(openings), pd.DataFrame(closings)


def build_features(openings, closings, settings):
    one_day_returns = closings.pct_change(fill_method=None)
    volatility_window = settings["volatility_window"]
    left, right = closings.columns
    columns = {}
    for days in settings["return_windows"]:
        trailing = closings.pct_change(days, fill_method=None)
        for symbol in closings.columns:
            columns[f"{symbol}_return_{days}"] = trailing[symbol]
        columns[f"relative_return_{days}"] = trailing[left] - trailing[right]
    for symbol in closings.columns:
        columns[f"{symbol}_volatility"] = one_day_returns[symbol].rolling(volatility_window).std()
        columns[f"{symbol}_intraday_return"] = closings[symbol] / openings[symbol] - 1.0
    columns["return_correlation"] = one_day_returns[left].rolling(volatility_window).corr(one_day_returns[right])
    return pd.DataFrame(columns, index=closings.index)


def forecast_weights(openings, features, evaluation, execution, settings):
    dates = openings.index
    lag = execution["lag_sessions"]
    horizon = settings["horizon_sessions"]
    label_delay = lag + horizon
    labels = openings.shift(-label_delay) / openings.shift(-lag) - 1.0
    complete = np.isfinite(features).all(axis=1) & np.isfinite(labels).all(axis=1)
    signal_indices = np.flatnonzero(dates.day_of_week == execution["signal_weekday"])
    targets = {}
    fitted_period = None
    models = []
    for signal_idx in signal_indices:
        fill_idx = signal_idx + lag
        if fill_idx >= len(dates) or dates[fill_idx] not in evaluation:
            continue
        signal_date, fill_date = dates[signal_idx], dates[fill_idx]
        if fill_date <= signal_date:
            raise RuntimeError("A forecast must precede its fill session")
        refit_period = signal_date.to_period(settings["refit_period"])
        if refit_period != fitted_period:
            # The last permitted label finishes at the open of the refit session.
            train_end = signal_idx - label_delay + 1
            if train_end <= 0:
                raise ValueError("Insufficient elapsed label history at the first refit")
            train = np.flatnonzero(complete.iloc[:train_end].to_numpy())
            if len(train) < settings["min_training_rows"]:
                raise ValueError(f"Insufficient training rows at {signal_date.date()}")
            if dates[train[-1] + label_delay] > signal_date:
                raise RuntimeError("Training label finishes after the refit session")
            models = []
            for symbol in openings.columns:
                model = RandomForestRegressor(
                    n_estimators=settings["n_estimators"], max_depth=settings["max_depth"],
                    min_samples_leaf=settings["min_samples_leaf"], max_features=settings["max_features"],
                    random_state=settings["random_state"], n_jobs=1,
                )
                model.fit(features.iloc[train], labels[symbol].iloc[train])
                models.append(model)
            fitted_period = refit_period
        current = features.iloc[[signal_idx]]
        if not np.isfinite(current.to_numpy()).all():
            raise ValueError(f"Incomplete features at {signal_date.date()}")
        forecasts = np.array([model.predict(current)[0] for model in models])
        targets[fill_date] = (forecasts > settings["long_threshold"]) / len(models)
    return targets


def trade_at_open(positions, cash, at_open, weights, friction):
    current_values = positions * at_open
    opening_value = cash + current_values.sum()
    changes = weights * opening_value - current_values
    changes[np.abs(changes) <= opening_value * 1e-12] = 0.0
    sold = np.maximum(-changes, 0.0)
    bought = np.maximum(changes, 0.0)
    cash += sold.sum() * (1.0 - friction)
    purchase_cost = bought.sum() * (1.0 + friction)
    if purchase_cost > cash:
        bought *= cash / purchase_cost
    cash -= bought.sum() * (1.0 + friction)
    if cash < -opening_value * 1e-12:
        raise RuntimeError("Opening fills exceeded available cash")
    positions = (current_values - sold + bought) / at_open
    traded_notional = (sold + bought).sum()
    trades = np.count_nonzero(sold + bought)
    return positions, max(0.0, cash), traded_notional / opening_value, trades


def simulate(openings, closings, targets, friction):
    cash, previous_value = 1.0, 1.0
    positions = np.zeros(len(openings.columns))
    rows = []
    for date, at_open, at_close in zip(openings.index, openings.to_numpy(), closings.to_numpy()):
        turnover, trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, trades = trade_at_open(positions, cash, at_open, targets[date], friction)
        value = cash + positions @ at_close
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=openings.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = (1.0 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    elapsed = len(daily_results) / SESSIONS_PER_YEAR
    annualize_vol = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(growth[-1] ** (1.0 / elapsed) - 1.0),
        "ann_vol": float(volatility * annualize_vol),
        "sharpe": float(annualize_vol * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualize_vol * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / peaks - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / elapsed),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def check_price_prefix(raw_tables, split, symbols, openings, closings, full_features, settings):
    # Truncate future sessions and emulate a uniform later split rebasing the prefix.
    prefix = {}
    for symbol, table in raw_tables.items():
        past = table.loc[table["Date"].str[:10] <= str(split.date())].copy()
        for field in ("Open", "Close", "Dividends", "Capital Gains"):
            if field in past:
                past[field] = past[field] * 0.5
        prefix[symbol] = past
    past_open, past_close = total_return_prices(prefix)
    past_features = build_features(past_open[symbols], past_close[symbols], settings)
    pd.testing.assert_frame_equal(past_open, openings.loc[:split], rtol=1e-12, atol=1e-12)
    pd.testing.assert_frame_equal(past_close, closings.loc[:split], rtol=1e-12, atol=1e-12)
    pd.testing.assert_frame_equal(past_features, full_features.loc[:split], rtol=1e-12, atol=1e-12)
    return past_open[symbols], past_close[symbols], past_features


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    symbols = config["universe"]["equity_etfs"]
    risk_free_symbol = config["universe"]["risk_free"]
    if len(symbols) != 2 or len(set(symbols)) != 2 or risk_free_symbol != "BIL" or "BIL" in symbols:
        raise ValueError("Set two distinct equity ETFs and BIL as the risk-free proxy")
    execution = config["execution"]
    settings = config["model"]
    robustness = config["robustness"]
    friction = (execution["commission_bps"] + execution["slippage_bps"]) / 10_000.0
    stressed_friction = friction * robustness["friction_multiplier"]
    if not 0 < friction < stressed_friction < 1 or min(execution["commission_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Invalid configured trading frictions")
    if execution["lag_sessions"] < 1 or settings["horizon_sessions"] < 1:
        raise ValueError("Execution lag and forecast horizon must be at least one session")
    leaves = robustness["min_samples_leaf"]
    if len(set([settings["min_samples_leaf"], *leaves])) != len(leaves) + 1 or len(leaves) < 2:
        raise ValueError("Robustness requires at least two distinct alternatives to the default leaf size")

    dates = config["dates"]
    data_start, start, split, end = (pd.Timestamp(dates[key]) for key in
                                     ("data_start", "evaluation_start", "is_end", "evaluation_end"))
    if not data_start < start < split < end:
        raise ValueError("Require chronological data start, evaluation start, IS end and evaluation end")
    raw_tables, fetched_at = fetch_data(config)
    openings, closings = total_return_prices(raw_tables)
    if not (data_start <= openings.index[0] <= data_start + timedelta(days=7)
            and end - timedelta(days=7) <= openings.index[-1] <= end):
        raise ValueError("Yahoo Finance history does not cover the requested date range")
    evaluation = openings.loc[start:end].index
    insample = evaluation[evaluation <= split]
    outsample = evaluation[evaluation > split]
    if min(len(insample), len(outsample)) < 2:
        raise ValueError("Both evaluation periods require at least two sessions")

    risk_free = closings[risk_free_symbol].pct_change(fill_method=None)
    features = build_features(openings[symbols], closings[symbols], settings)
    past_open, past_close, past_features = check_price_prefix(
        raw_tables, split, symbols, openings, closings, features, settings,
    )
    equity_open, equity_close = openings[symbols], closings[symbols]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    is_targets = forecast_weights(past_open, past_features, insample, execution, settings)
    sample_open, sample_close = past_open.loc[insample], past_close.loc[insample]
    is_risk_free = risk_free.loc[insample]
    is_default = simulate(sample_open, sample_close, is_targets, friction)
    print_metrics(f"IS baseline min_samples_leaf={settings['min_samples_leaf']}", metrics(is_default, is_risk_free))
    trials = 1
    for leaf in leaves:
        variant_settings = {**settings, "min_samples_leaf": leaf}
        targets = forecast_weights(past_open, past_features, insample, execution, variant_settings)
        sample = simulate(sample_open, sample_close, targets, friction)
        trials += 1
        print_metrics(f"IS min_samples_leaf={leaf}", metrics(sample, is_risk_free))
    stressed = simulate(sample_open, sample_close, is_targets, stressed_friction)
    trials += 1
    print_metrics(f"IS commission and slippage x{robustness['friction_multiplier']:g}", metrics(stressed, is_risk_free))

    targets = forecast_weights(equity_open, features, evaluation, execution, settings)
    full_open, full_close = equity_open.loc[evaluation], equity_close.loc[evaluation]
    daily_results = simulate(full_open, full_close, targets, friction)
    pd.testing.assert_frame_equal(is_default, daily_results.loc[insample], rtol=1e-12, atol=1e-12)
    print("LOOK_AHEAD: delayed opening fills; close-known inputs; matured labels; split/rebased price and IS-prefix checks passed")
    buy_and_hold = {evaluation[0]: np.full(len(symbols), 1.0 / len(symbols))}
    benchmark = simulate(full_open, full_close, buy_and_hold, friction)
    periods = {"is": insample, "oos": outsample, "full": evaluation}
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation[0].date()), "end": str(evaluation[-1].date())},
        **{name: metrics(daily_results.loc[index], risk_free) for name, index in periods.items()},
        "benchmark": metrics(benchmark, risk_free),
    }
    if any(not results[period]["n_trades"] for period in periods):
        raise RuntimeError("The default strategy has a period with no executed trades")
    for period, index in periods.items():
        print_metrics(period.upper(), results[period])
        print_metrics(f"BENCHMARK equal-weight buy-and-hold {period.upper()}", metrics(benchmark.loc[index], risk_free))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print_metrics("RESULTS_JSON", results)


if __name__ == "__main__":
    main()

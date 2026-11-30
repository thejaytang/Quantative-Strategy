"""Research backtest of weekly equity ETF forecasts with macro policy proxies."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import requests
from sklearn.tree import DecisionTreeRegressor
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"
SESSIONS_PER_YEAR = 252


def save_csv(frame, path):
    """Publish a complete cache file even if two runs download it concurrently."""
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temp:
        temporary_path = Path(temp.name)
        try:
            frame.to_csv(temp, index_label="date")
            temp.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def load_prices(config, start, end, tickers):
    yf.set_tz_cache_location(str(CACHE / "yfinance"))
    path = CACHE / f"yahoo_adjusted_{'-'.join(tickers)}_{start.date()}_{end.date()}.csv"
    cached = path.is_file()
    if cached:
        prices = pd.read_csv(path, index_col=0, parse_dates=True, header=[0, 1])
    else:
        history = yf.download(
            tickers,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=True,
            progress=False,
            threads=False,
            timeout=config["request_timeout_seconds"],
        )
        if history is None or history.empty:
            raise ValueError("Yahoo Finance returned no price history")
        prices = history.loc[:, ["Close", "Volume"]]

    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    prices = prices.sort_index().loc[start:end]
    close = prices["Close"].reindex(columns=tickers)
    volume = prices["Volume"].reindex(columns=config["universe"])
    if close.empty or not close.index.is_unique:
        raise ValueError("Yahoo Finance price dates are empty or duplicated")
    if close.index[0] > start + pd.Timedelta(days=7) or close.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance prices do not cover the requested date range")
    if not np.isfinite(close).all().all() or (close <= 0).any().any():
        raise ValueError("Missing or invalid adjusted close in the ETF universe")
    if not np.isfinite(volume).all().all() or (volume < 0).any().any():
        raise ValueError("Missing or invalid Yahoo Finance volume in the ETF universe")

    if not cached:
        save_csv(prices, path)
    return close, volume, path.stat().st_mtime


def load_fred_series(spec, start, end, timeout):
    series_id = spec["id"]
    path = CACHE / f"fred_{series_id}_{start.date()}_{end.date()}.csv"
    cached = path.is_file()
    if cached:
        frame = pd.read_csv(path, index_col=0, parse_dates=True)
    else:
        response = requests.get(
            FRED_CSV,
            params={"id": series_id, "cosd": start.date(), "coed": end.date()},
            timeout=timeout,
        )
        response.raise_for_status()
        frame = pd.read_csv(BytesIO(response.content), index_col=0, parse_dates=True, na_values=".")
    series = pd.to_numeric(frame[series_id], errors="raise").sort_index().loc[start:end]
    if not series.index.is_unique or not np.isfinite(series.dropna()).all():
        raise ValueError(f"Invalid data for FRED series {series_id}")
    if series.count() == 0:
        raise ValueError(f"FRED returned no observations for {series_id}")
    if not cached:
        save_csv(series, path)
    return series, path.stat().st_mtime


def available_on_sessions(series, spec, sessions):
    known = series.dropna().copy()
    if "lag_days_after_month_end" in spec:
        month_end = known.index + pd.offsets.MonthEnd(0)
        known.index = month_end + pd.Timedelta(days=spec["lag_days_after_month_end"])
    else:
        known.index += pd.Timedelta(days=spec["lag_calendar_days"])
    return known.reindex(sessions, method="ffill")


def macro_features(config, sessions, start, end):
    specs = config["fred"]
    # CPI year-over-year changes require observations before the price warm-up.
    fred_start = start - pd.DateOffset(years=2)
    with ThreadPoolExecutor(max_workers=len(specs)) as pool:
        futures = {
            name: pool.submit(load_fred_series, spec, fred_start, end, config["request_timeout_seconds"])
            for name, spec in specs.items()
        }
        fetched = {name: future.result() for name, future in futures.items()}

    aligned = {}
    for name, (series, _) in fetched.items():
        if name == "cpi":
            # Keep missing observation months in the index before taking the annual change.
            series = series.asfreq("MS").pct_change(periods=12, fill_method=None) * 100
        aligned[name] = available_on_sessions(series, specs[name], sessions)

    effective = aligned["policy_rate"]
    one_month = aligned["treasury_1m"]
    three_month = aligned["treasury_3m"]
    # Linear yield approximation to the two-month forward rate starting in one month.
    forward_rate = (3 * three_month - one_month) / 2
    features = pd.DataFrame({
        "effective_fed_funds": effective,
        "one_month_minus_policy": one_month - effective,
        "forward_minus_policy": forward_rate - effective,
        "cpi_year_on_year": aligned["cpi"],
        "unemployment": aligned["unemployment"],
    }, index=sessions)
    return features, max(timestamp for _, timestamp in fetched.values())


def weekly_schedule(sessions, lag):
    """Decide at the first session's close and map to the next weekly holding interval."""
    weeks = sessions.to_period("W-SUN")
    signal_positions = np.flatnonzero(~weeks.duplicated())
    signal_positions = signal_positions[signal_positions + lag < len(sessions)]
    executions = pd.Series(sessions[signal_positions + lag], index=sessions[signal_positions])
    executions.index.name = "signal_date"
    return pd.DataFrame({"execution": executions, "label_end": executions.shift(-1)})


def weekly_panel(close, volume, macro, schedule, config):
    settings = config["features"]
    universe = config["universe"]
    samples = []
    for ticker in universe:
        price = close[ticker]
        lagged = price.shift(settings["price_lag_sessions"])
        features = macro.copy()
        features["recent_price_return"] = price / lagged - 1
        # Scale the paper's lagged price statistics so they are comparable across ETFs.
        for window in settings["mean_windows"]:
            features[f"lagged_price_to_mean_{window}"] = lagged / lagged.rolling(window).mean() - 1
        for window in settings["std_windows"]:
            features[f"lagged_price_std_{window}"] = lagged.rolling(window).std() / lagged
        features["log_volume"] = np.log1p(volume[ticker])
        features["month"] = price.index.month
        features["weekday"] = price.index.day_of_week
        features["ticker"] = ticker

        sample = features.reindex(schedule.index).join(schedule)
        entry_close = price.reindex(schedule["execution"]).to_numpy()
        exit_close = price.reindex(schedule["label_end"]).to_numpy()
        sample["target"] = exit_close / entry_close - 1
        samples.append(sample)

    panel = pd.concat(samples).set_index("ticker", append=True).sort_index()
    feature_columns = panel.columns.difference(["execution", "label_end", "target"]).tolist()
    panel = panel.dropna(subset=feature_columns)
    # Categories are calendar constants or config tickers, independent of observed outcomes.
    features = pd.get_dummies(panel[feature_columns].assign(
        month=pd.Categorical(panel["month"], categories=range(1, 13)),
        weekday=pd.Categorical(panel["weekday"], categories=range(5)),
        ticker=pd.Categorical(panel.index.get_level_values("ticker"), categories=universe),
    ), dtype=float)
    return panel, features


def select_and_forecast(panel, features, config, is_start, selection_end, is_end):
    model_config = config["model"]
    depths = model_config["depths"]
    minimum_rows = model_config["min_training_weeks"] * len(config["universe"])
    signal_dates = panel.index.get_level_values("signal_date")
    in_sample = panel["execution"].ge(is_start) & (signal_dates <= is_end)
    calibration = in_sample & (signal_dates <= selection_end)
    post_calibration = in_sample & (signal_dates > selection_end)
    oos_signals = signal_dates > is_end
    last_is_signal = signal_dates[in_sample & panel["execution"].le(is_end)].max()
    if not post_calibration.any() or not oos_signals.any() or not last_is_signal > selection_end:
        raise ValueError("Insufficient feature history in the configured research periods")

    def fit(depth, as_of):
        mature = panel["label_end"].le(as_of) & panel["target"].notna()
        if mature.sum() < minimum_rows:
            raise ValueError(f"Insufficient completed training weeks as of {as_of.date()}")
        model = DecisionTreeRegressor(
            max_depth=depth,
            min_samples_leaf=model_config["min_samples_leaf"],
            random_state=model_config["random_state"],
        )
        return model.fit(features.loc[mature], panel.loc[mature, "target"])

    def walk_forward(depth, rows):
        forecasts = pd.Series(index=panel.index[rows], dtype=float)
        for day in signal_dates[rows].unique():
            day_rows = forecasts.index[forecasts.index.get_level_values("signal_date") == day]
            forecasts.loc[day_rows] = fit(depth, day).predict(features.loc[day_rows])
        return forecasts

    forecast_by_depth = {}
    errors = {}
    scored = calibration & panel["label_end"].le(selection_end)
    if not scored.any():
        raise ValueError("No completed in-sample forecasts to score")
    print(f"PARAM_COMBOS_TRIED: {len(depths)}")
    for depth in depths:
        forecasts = walk_forward(depth, calibration)
        forecast_by_depth[depth] = forecasts
        errors[depth] = ((forecasts.loc[panel.index[scored]] - panel.loc[scored, "target"]) ** 2).mean()

    selected_depth = min(depths, key=lambda depth: (errors[depth], depth))
    print(f"SELECTED_TREE_DEPTH: {selected_depth}")
    model = fit(selected_depth, is_end)
    oos_features = features.loc[oos_signals]
    oos = pd.Series(model.predict(oos_features), index=oos_features.index)
    return pd.concat([forecast_by_depth[selected_depth], walk_forward(selected_depth, post_calibration), oos])


def target_weights(forecasts, schedule, tickers, config):
    equity = forecasts.unstack("ticker").reindex(columns=config["universe"])
    if equity.isna().any().any():
        raise ValueError("A weekly signal is missing a universe member")
    weights = equity.gt(0).astype(float) / len(equity.columns)
    weights[config["cash_proxy"]] = 1 - weights.sum(axis=1)
    weights.index = pd.DatetimeIndex(schedule.loc[weights.index, "execution"])
    return weights.reindex(columns=tickers, fill_value=0)


def simulate(close, targets, charge):
    """Mark the old holdings to the close, then trade and charge both sides of turnover."""
    weights = np.zeros(len(close.columns))
    returns = close.pct_change(fill_method=None).fillna(0)
    orders = dict(zip(targets.index, targets.to_numpy(), strict=True))
    records = []
    for day, move in zip(returns.index, returns.to_numpy(), strict=True):
        marked = weights * (1 + move)
        gross = marked.sum() + (1 - weights.sum())
        weights = marked / gross
        net_of_charge = 1.0
        turnover = 0.0
        trades = 0
        if day in orders:
            target = orders[day]
            # Desired holdings are fractions of post-fee NAV. Solve the fee equation
            # in units of pre-fee NAV so purchases and sales are self-financing.
            for _ in range(12):
                net_of_charge = 1 - charge * np.abs(net_of_charge * target - weights).sum()
            traded = np.abs(net_of_charge * target - weights)
            turnover = traded.sum()
            trades = int(np.count_nonzero(traded > 1e-10))
            weights = target
        records.append((gross * net_of_charge - 1, turnover, trades))
    return pd.DataFrame(records, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(ledger, risk_free):
    returns = ledger["return"]
    if len(returns) < 2:
        raise ValueError("Each performance period needs at least two sessions")
    nav = (1 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, nav])[1:]
    volatility = returns.std()
    excess = returns - risk_free.loc[returns.index]
    excess_volatility = excess.std()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(nav[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() * scale / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * scale / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((nav / peaks - 1).min()),
        "total_return": float(nav[-1] - 1),
        "turnover": float(ledger["turnover"].sum()),
        "n_trades": int(ledger["n_trades"].sum()),
    }


def period_metrics(ledger, risk_free, is_end):
    return {
        "is": metrics(ledger.loc[:is_end], risk_free),
        "oos": metrics(ledger.loc[ledger.index > is_end], risk_free),
        "full": metrics(ledger, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    start, is_start, is_end, end = (dates[key] for key in ("data_start", "is_start", "is_end", "end"))
    selection_end = dates["selection_end"]
    if not start < is_start < selection_end < is_end < end:
        raise ValueError("Dates must satisfy data_start < is_start < selection_end < is_end < end")
    execution = config["execution"]
    lag = execution["lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Signal execution lag must be at least one session")
    costs = execution["costs_bps"]
    slippage = execution["slippage_bps"]
    charge = (costs + slippage) / 10_000
    if not (costs >= 0 and slippage >= 0 and charge < 0.05):
        raise ValueError("Costs and slippage must be nonnegative and total less than 500 bps")
    universe, cash, benchmark = config["universe"], config["cash_proxy"], config["benchmark"]
    if not universe or len(set(universe)) != len(universe) or cash in universe or benchmark == cash:
        raise ValueError("Use distinct equity tickers and a separate cash proxy")
    depths = config["model"]["depths"]
    if not depths or len(set(depths)) != len(depths):
        raise ValueError("Provide distinct candidate tree depths")
    tickers = list(dict.fromkeys([*universe, cash, benchmark]))

    CACHE.mkdir(exist_ok=True)
    close, volume, price_time = load_prices(config, start, end, tickers)
    macro, macro_time = macro_features(config, close.index, start, end)
    fetched_at = datetime.fromtimestamp(max(price_time, macro_time), tz=timezone.utc)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close (total-return basis)")

    schedule = weekly_schedule(close.index, lag)
    panel, features = weekly_panel(close, volume, macro, schedule, config)
    forecasts = select_and_forecast(panel, features, config, is_start, selection_end, is_end)
    targets = target_weights(forecasts, schedule, tickers, config)
    evaluation_close = close.loc[targets.index[0]:]
    risk_free = evaluation_close[cash].pct_change(fill_method=None).fillna(0)
    strategy = period_metrics(simulate(evaluation_close, targets, charge), risk_free, is_end)

    buy_and_hold = pd.DataFrame(0.0, index=evaluation_close.index[:1], columns=tickers)
    buy_and_hold[benchmark] = 1.0
    benchmark_results = period_metrics(simulate(evaluation_close, buy_and_hold, charge), risk_free, is_end)
    for name, periods in (("Strategy", strategy), (f"Benchmark ({benchmark})", benchmark_results)):
        print(name)
        print(pd.DataFrame.from_dict(periods, orient="index").to_string(float_format=lambda x: f"{x:.6f}"))

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation_close.index[0].date()), "end": str(evaluation_close.index[-1].date())},
        **strategy,
        "benchmark": {"name": benchmark, **benchmark_results["full"], **benchmark_results},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

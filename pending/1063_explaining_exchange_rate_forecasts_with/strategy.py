"""C505 Canadian dollar forecasting research.

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
Paper: Explaining Exchange Rate Forecasts with Macroeconomic Fundamentals Using
Interpretive Machine Learning, Davood Pirayesh Neghab, Mucahit Cevik, M. I. M. Wahab
(2023), https://arxiv.org/abs/2303.16149 (arXiv non-exclusive distribution license).

Research references (no reference code or data copied):
https://github.com/rahulgathani/Macro-Impact-FX-Prediction-EURUSD-ML-SHAP (MIT)
https://github.com/dmodjeska/predict_fx_rate_movements (GPL-3.0)
https://github.com/AaronSkinner489/Exploring-the-Impact-of-Oil-Prices-on-the-USD-CAD-Evidence-from-VAR-and-ARIMAX-models (no license stated)
https://data.mendeley.com/datasets/yxystdn2hz/2 (CC BY 4.0)
https://github.com/QuantConnect/Tutorials (Apache-2.0)
https://pypi.org/project/scikit-learn/ (BSD-3-Clause, model dependency)
"""

from collections import deque
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
import yaml


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    """Return each unmodified Yahoo daily table and the latest cache timestamp."""
    start = pd.Timestamp(start).date().isoformat()
    end = pd.Timestamp(end).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    if any(not re.fullmatch(r"\^?[A-Z0-9.]+(?:=F)?", ticker) for ticker in tickers):
        raise ValueError("Expected Yahoo ETF, index or futures tickers")
    paths = {ticker: cache_dir / f"yahoo_{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]

    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yahoo-") as scratch:
            yf.set_tz_cache_location(scratch)
            yf.config.debug.hide_exceptions = False
            yf.config.network.retries = 0
            end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
            for ticker in missing:
                raw = yf.Ticker(ticker).history(
                    start=start, end=end_exclusive, interval="1d", auto_adjust=False,
                    actions=True, keepna=True, repair=False, timeout=10,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo returned no daily prices for {ticker}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # yfinance returns a table, so CSV is its first serialization.
                payload = raw.to_csv().encode("utf-8")
                pending = Path(scratch) / paths[ticker].name
                pending.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + payload)
                pending.replace(paths[ticker])

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open(encoding="utf-8", newline="") as cached:
            header = cached.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing source timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.split("=", 1)[1]))
            tables[ticker] = pd.read_csv(cached)
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


def prepare_tables(raw_tables, start, end):
    tables = {}
    for ticker, raw in raw_tables.items():
        # Retain each exchange's local trading date across UTC offset changes.
        dates = pd.to_datetime(raw["Date"].str.slice(0, 10), format="%Y-%m-%d")
        table = raw.drop(columns="Date").set_index(pd.DatetimeIndex(dates)).sort_index()
        table = table.loc[start:end]
        if table.empty or not table.index.is_unique:
            raise ValueError(f"Empty or duplicate daily bars for {ticker}")
        tables[ticker] = table
    return tables


def etf_prices(tables, tickers, end):
    first, second = (tables[ticker].loc[:end] for ticker in tickers)
    if not first.index.equals(second.index):
        raise ValueError("FXC and reserve fund must have the same trading sessions")

    prices = {}
    for field in ("Open", "Close", "Dividends"):
        prices[field] = pd.concat([first[field], second[field]], axis=1, keys=tickers)
    for ticker, bars in zip(tickers, (first, second), strict=True):
        # Yahoo's OHLC and cash distributions use split-normalized share units.
        if "Capital Gains" in bars:
            prices["Dividends"][ticker] += bars["Capital Gains"]

    for field in ("Open", "Close"):
        values = prices[field].to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError(f"Missing or invalid ETF {field} price")
    distributions = prices["Dividends"].to_numpy()
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Missing or invalid ETF distribution")
    return prices["Open"], prices["Close"], prices["Dividends"]


def feature_matrix(tables, config, close, distributions, end, long_lookback):
    universe, timing, model = (config[key] for key in ("universe", "timing", "model"))
    sessions = close.index
    lag = pd.Timedelta(days=timing["factor_lag_calendar_days"])
    max_age = pd.Timedelta(days=timing["max_factor_age_calendar_days"]) - lag
    factor_close = {}
    for name, ticker in universe["factors"].items():
        published = tables[ticker].loc[:end, "Close"].dropna().copy()
        published.index = published.index + lag
        factor_close[name] = published.reindex(sessions, method="ffill", tolerance=max_age)

    currency = universe["currency"]
    currency_return = np.log((close[currency] + distributions[currency]) / close[currency].shift())
    features = {}
    for lookback in (model["short_lookback_sessions"], long_lookback):
        for name, price in factor_close.items():
            previous = price.shift(lookback)
            if name == "oil":
                # A signed symmetric change stays defined around negative oil prices.
                scale = (price.abs() + previous.abs()).replace(0, np.nan)
                change = 2 * (price - previous) / scale
            else:
                change = np.log(price / previous)
            features[f"{name}_{lookback}"] = change
        features[f"currency_{lookback}"] = currency_return.rolling(lookback).sum()
    return pd.DataFrame(features, index=sessions).replace([np.inf, -np.inf], np.nan)


def weekly_forecasts(features, open_prices, distributions, config, alpha):
    model = config["model"]
    execution_lag = config["timing"]["execution_lag_sessions"]
    horizon = model["horizon_sessions"]
    sessions = features.index
    start = pd.Timestamp(config["dates"]["backtest_start"])

    # The response starts at the eligible entry open. Its final open determines
    # when this row can first enter a training set.
    open_returns = np.log((open_prices + distributions) / open_prices.shift())
    forward_returns = open_returns.rolling(horizon).sum().shift(-(execution_lag + horizon))
    target = forward_returns.iloc[:, 0] - forward_returns.iloc[:, 1]
    target_end = sessions.to_series().shift(-(execution_lag + horizon))
    complete = features.notna().all(axis=1) & target.notna()

    weeks = sessions.to_period("W-SUN")
    weekly_rows = np.flatnonzero(~weeks.duplicated())
    signals = {}
    first_explanation = None
    for row in weekly_rows:
        fill_row = row + execution_lag
        if fill_row >= len(sessions) or sessions[fill_row] < start:
            continue
        signal_date = sessions[row]
        if features.iloc[row].isna().any():
            continue
        cutoff = signal_date - pd.DateOffset(months=model["train_months"])
        eligible = complete & (sessions >= cutoff) & (target_end <= signal_date)
        training = features.loc[eligible]
        if len(training) < model["min_train_samples"]:
            continue
        scaler = StandardScaler()
        estimator = Ridge(alpha=alpha)
        estimator.fit(scaler.fit_transform(training), target.loc[eligible])
        current = scaler.transform(features.iloc[[row]])[0]
        contributions = estimator.coef_ * current
        prediction = float(estimator.intercept_ + contributions.sum())
        fill_date = sessions[fill_row]
        signals[fill_date] = prediction
        if first_explanation is None:
            first_explanation = {
                "signal_date": signal_date.date().isoformat(),
                "fill_date": fill_date.date().isoformat(),
                "most_recent_label_end": target_end.loc[eligible].max().date().isoformat(),
                "intercept": float(estimator.intercept_),
                "contributions": dict(zip(features.columns, contributions.tolist(), strict=True)),
                "forecast": prediction,
            }
    return pd.Series(signals, dtype=float), first_explanation


def simulate(open_prices, close, distributions, targets, execution, cash_lag_days):
    """Switch funds at the reference open and value remaining positions at close."""
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    settle_after = pd.Timedelta(days=cash_lag_days)
    cash = 1.0
    position = None
    shares = 0.0
    prior_value = 1.0
    pending_value = 0.0
    pending_distributions = deque()
    targets_by_date = targets.to_dict()
    records = []

    for date, opens, closes, payouts in zip(
        open_prices.index, open_prices.itertuples(index=False, name=None),
        close.itertuples(index=False, name=None),
        distributions.itertuples(index=False, name=None), strict=True,
    ):
        if position is not None and payouts[position]:
            payment = shares * payouts[position]
            pending_distributions.append((date + settle_after, payment))
            pending_value += payment
        while pending_distributions and pending_distributions[0][0] <= date:
            _, payment = pending_distributions.popleft()
            cash += payment
            pending_value -= payment

        traded = 0.0
        fills = 0
        value_at_open = cash + pending_value
        if position is not None:
            value_at_open += shares * opens[position]

        target = targets_by_date.get(date)
        if target is not None and target != position:
            if position is not None:
                sale = shares * opens[position]
                cash += sale * (1 - friction)
                traded += sale
                fills += 1
            purchase = cash / (1 + friction)
            shares = purchase / opens[target]
            cash = 0.0
            position = target
            traded += purchase
            fills += 1

        value = cash + pending_value
        if position is not None:
            value += shares * closes[position]
        records.append((value / prior_value - 1, traded / value_at_open, fills))
        prior_value = value

    return pd.DataFrame(records, index=open_prices.index, columns=["return", "turnover", "n_trades"])


def summarize(daily, reference):
    returns = daily["return"]
    if len(returns) < 2 or returns.isna().any():
        raise ValueError("Metrics require at least two complete sessions")
    curve = (1 + returns).cumprod()
    volatility = returns.std()
    excess = returns - reference.loc[returns.index]
    excess_volatility = excess.std()
    return {
        "cagr": float(curve.iloc[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(np.sqrt(252) * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": (
            float(np.sqrt(252) * excess.mean() / excess_volatility) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((curve / curve.cummax().clip(lower=1.0) - 1).min()),
        "total_return": float(curve.iloc[-1] - 1),
        "turnover": float(daily["turnover"].mean() * 252),
        "n_trades": int(daily["n_trades"].sum()),
    }


def run_period(tables, config, end, lookback, alpha, execution, include_benchmark=False):
    universe = config["universe"]
    tickers = [universe["currency"], universe["reserve"]]
    open_prices, close, distributions = etf_prices(tables, tickers, end)
    features = feature_matrix(tables, config, close, distributions, end, lookback)
    forecasts, explanation = weekly_forecasts(features, open_prices, distributions, config, alpha)
    if forecasts.empty:
        raise ValueError("The sample did not support any eligible model signals")
    start = config["dates"]["backtest_start"]
    open_prices, close, distributions = (table.loc[start:] for table in (open_prices, close, distributions))
    cash_lag_days = config["timing"]["distribution_cash_lag_days"]
    targets = forecasts.le(0).astype(int)
    daily = simulate(open_prices, close, distributions, targets, execution, cash_lag_days)

    reserve = tickers[1]
    reference = (close[reserve] + distributions[reserve]) / close[reserve].shift() - 1
    reference.iloc[0] = close[reserve].iloc[0] / open_prices[reserve].iloc[0] - 1
    benchmark = None
    if include_benchmark:
        first_open = pd.Series(0, index=close.index[:1])
        benchmark = simulate(open_prices, close, distributions, first_open, execution, cash_lag_days)
    return daily, reference, benchmark, explanation


def validate_config(config):
    dates = config["dates"]
    bounds = [pd.Timestamp(dates[key]) for key in ("download_start", "backtest_start", "oos_start", "backtest_end")]
    if any(left >= right for left, right in zip(bounds, bounds[1:])):
        raise ValueError("Expected download_start < backtest_start < oos_start < backtest_end")
    timing = config["timing"]
    if timing["execution_lag_sessions"] < 1 or timing["factor_lag_calendar_days"] < 1:
        raise ValueError("Execution and factor availability both require a positive lag")
    if timing["max_factor_age_calendar_days"] < timing["factor_lag_calendar_days"]:
        raise ValueError("Factor age limit must cover the availability lag")
    if timing["distribution_cash_lag_days"] < 0:
        raise ValueError("Cash distribution lag must be nonnegative")
    model, robustness = config["model"], config["robustness"]
    lookbacks = [model["long_lookback_sessions"], *robustness["long_lookback_sessions"]]
    alphas = [model["ridge_alpha"], *robustness["ridge_alpha"]]
    if model["short_lookback_sessions"] < 1 or min(lookbacks) <= model["short_lookback_sessions"]:
        raise ValueError("Lookbacks must be positive and ordered")
    if min(alphas) <= 0 or min(model["horizon_sessions"], model["train_months"], model["min_train_samples"]) < 1:
        raise ValueError("Ridge and training parameters must be positive")
    if len(lookbacks) != len(set(lookbacks)) or len(alphas) != len(set(alphas)):
        raise ValueError("Sensitivity values must be distinct from each other and the official value")
    execution = config["execution"]
    multiplier = robustness["friction_multiplier"]
    friction = execution["cost_bps"] + execution["slippage_bps"]
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or not 0 < friction * multiplier < 10_000:
        raise ValueError("Costs and slippage must define valid positive aggregate friction")
    if multiplier <= 1:
        raise ValueError("The friction stress must exceed the official assumptions")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    dates, universe, model = (config[key] for key in ("dates", "universe", "model"))
    execution, robustness = (config[key] for key in ("execution", "robustness"))
    tickers = [universe["currency"], universe["reserve"], *universe["factors"].values()]
    raw_tables, fetched_at = fetch_data(tickers, dates["download_start"], dates["backtest_end"])
    tables = prepare_tables(raw_tables, dates["download_start"], dates["backtest_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC, auto_adjust=False; cash distributions modeled explicitly")

    lookback, alpha = model["long_lookback_sessions"], model["ridge_alpha"]
    is_end = (pd.Timestamp(dates["oos_start"]) - pd.Timedelta(days=1)).date().isoformat()
    trials = [(f"lookback_{value}", value, alpha, execution) for value in robustness["long_lookback_sessions"]]
    trials.extend((f"alpha_{value:g}", lookback, value, execution) for value in robustness["ridge_alpha"])
    stressed = {key: value * robustness["friction_multiplier"] for key, value in execution.items()}
    trials.append(("higher_friction", lookback, alpha, stressed))

    print("ROBUSTNESS (IS ONLY)")
    for name, trial_lookback, trial_alpha, trial_execution in trials:
        daily, reference, _, _ = run_period(tables, config, is_end, trial_lookback, trial_alpha, trial_execution)
        print(f"ROBUSTNESS {name}: {json.dumps(summarize(daily, reference), allow_nan=False)}")

    daily, reference, benchmark, explanation = run_period(
        tables, config, dates["backtest_end"], lookback, alpha, execution, include_benchmark=True,
    )
    split = pd.Timestamp(dates["oos_start"])
    in_sample = daily.index < split
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": summarize(daily.loc[in_sample], reference),
        "oos": summarize(daily.loc[~in_sample], reference),
        "full": summarize(daily, reference),
        "benchmark": summarize(benchmark, reference),
    }
    print(f"FIRST_FORECAST: {json.dumps(explanation, allow_nan=False)}")
    print(f"BENCHMARK: buy and hold {universe['currency']}; excess returns versus {universe['reserve']}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

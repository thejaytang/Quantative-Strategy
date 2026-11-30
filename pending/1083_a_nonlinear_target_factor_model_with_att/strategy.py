"""Mixed-frequency target factor for monthly SPY/SHY allocation.

Alessio Brini and Ekaterina Seregina (2026), A Nonlinear Target-Factor Model
with Attention Mechanism for Mixed-Frequency Data, arXiv non-exclusive
distribution license. https://arxiv.org/abs/2601.16274
Revised text, same license. https://arxiv.org/html/2601.16274v2
Authors' MPTE reference, no code license stated, read only.
https://github.com/Alessiobrini/mixed-panels-transformer-encoder
Statsmodels DynamicFactorMQ, BSD-3-Clause, read only.
https://www.statsmodels.org/stable/_modules/statsmodels/tsa/statespace/dynamic_factor_mq.html
https://pypi.org/project/statsmodels/
Chad Fulton tutorial, no separate license stated, read only.
https://www.chadfulton.com/topics/statespace_large_dynamic_factor_models.html
Scikit-learn PLSRegression, BSD-3-Clause, called through its public interface.
https://scikit-learn.org/stable/modules/generated/sklearn.cross_decomposition.PLSRegression.html
https://github.com/scikit-learn/scikit-learn/blob/main/COPYING
Data source: Yahoo Finance via yfinance and FRED public graph CSV.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
import yaml


FRED_SERIES = ("DGS3MO", "DGS2", "DGS10", "DFF", "DEXJPUS", "DEXUSUK", "DEXCAUS")
TRADING_DAYS = 252


# --- DATA FETCH (network) ---
def parse_fred(csv_bytes):
    table = pd.read_csv(BytesIO(csv_bytes), index_col=0, parse_dates=True, na_values=".")
    if table.empty or not isinstance(table.index, pd.DatetimeIndex):
        raise ValueError("Missing FRED observations or invalid dates")
    return table


def parse_yahoo(csv_bytes):
    table = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    if table.empty or not isinstance(table.index, pd.DatetimeIndex):
        raise ValueError("Missing Yahoo observations or invalid dates")
    return table


def cached_csv(path, download, parse):
    from tempfile import NamedTemporaryFile

    if path.exists():
        first_line, payload = path.read_bytes().split(b"\n", 1)
        prefix = b"# fetched_at="
        if not first_line.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(first_line[len(prefix):].decode("ascii"))
        return parse(payload), fetched_at

    payload = download()
    table = parse(payload)
    fetched_at = datetime.now(timezone.utc)
    header = f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii")
    with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as output:
        temporary = Path(output.name)
        output.write(header + payload)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return table, fetched_at


def fetch_data(tickers, start, end):
    from concurrent.futures import ThreadPoolExecutor
    from tempfile import TemporaryDirectory

    import requests
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_text = end.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()

    def download_yahoo():
        with TemporaryDirectory(dir=cache_dir) as yahoo_state:
            yf.set_tz_cache_location(yahoo_state)
            raw = yf.download(
                tickers, start=start_text, end=end_exclusive, auto_adjust=False,
                actions=True, repair=False, progress=False, threads=False,
                timeout=12, multi_level_index=True,
            )
        for ticker in tickers:
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                if (field, ticker) not in raw or raw[field, ticker].dropna().empty:
                    raise RuntimeError(f"Incomplete Yahoo download for {ticker} ({field})")
        # yfinance exposes a table. Serialize all returned rows and fields directly.
        return raw.to_csv().encode("utf-8")

    def fetch_fred(series):
        def download_fred():
            url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
            query = {"id": series, "cosd": start_text, "coed": end_text}
            response = requests.get(url, params=query, timeout=(8, 20), allow_redirects=False)
            if response.status_code != 200:
                raise RuntimeError(f"FRED {series} returned HTTP {response.status_code}")
            return response.content

        path = cache_dir / f"fred_{series}_{start_text}_{end_text}.csv"
        table, fetched_at = cached_csv(path, download_fred, parse_fred)
        return table[series], fetched_at

    ticker_names = "_".join(tickers)
    yahoo_path = cache_dir / f"yfinance_{ticker_names}_{start_text}_{end_text}.csv"
    with ThreadPoolExecutor(max_workers=5) as pool:
        fred_tasks = [pool.submit(fetch_fred, series) for series in FRED_SERIES]
        yahoo, yahoo_at = cached_csv(yahoo_path, download_yahoo, parse_yahoo)
        fred, fred_times = zip(*(task.result() for task in fred_tasks))
    return yahoo, pd.concat(fred, axis=1, sort=True), max(yahoo_at, *fred_times)


# --- END DATA FETCH ---


@dataclass(frozen=True)
class Contexts:
    signals: pd.DatetimeIndex
    fills: pd.DatetimeIndex
    monthly: np.ndarray
    quarterly: np.ndarray
    relative_returns: np.ndarray


def total_return_prices(raw, tickers):
    raw = raw.sort_index()
    if not raw.index.is_unique:
        raise ValueError("Duplicate price dates")
    opens, closes = {}, {}
    for ticker in tickers:
        bars = raw.xs(ticker, level=1, axis=1)
        valid = bars[["Open", "Close"]].notna().all(axis=1)
        bars = bars.loc[valid]
        if bars.empty or (bars[["Open", "Close"]] <= 0).any().any():
            raise ValueError(f"Missing or invalid prices for {ticker}")
        if bars[["Dividends", "Stock Splits"]].isna().any().any():
            raise ValueError(f"Missing corporate action fields for {ticker}")
        distributions = bars["Dividends"]
        if "Capital Gains" in bars:
            distributions = distributions + bars["Capital Gains"].fillna(0.0)

        # Yahoo OHLC and per-share distributions already use a common split basis.
        # At the ex-date opening print, reinvest that day's distribution in the ETF.
        factor = (1.0 + distributions / bars["Open"]).cumprod()
        opens[ticker] = bars["Open"] * factor
        closes[ticker] = bars["Close"] * factor
    return pd.DataFrame(opens), pd.DataFrame(closes)


def macro_features(raw):
    if not raw.index.is_unique:
        raise ValueError("Duplicate FRED observation dates")
    yields = raw[["DGS3MO", "DGS2", "DGS10"]].dropna()
    daily_monthly = pd.DataFrame({
        "long_short": yields["DGS10"] - yields["DGS3MO"],
        "long_two_year": yields["DGS10"] - yields["DGS2"],
        "short_policy": yields["DGS3MO"] - raw["DFF"].reindex(yields.index),
        "long_yield_change": yields["DGS10"],
    })
    monthly_groups = daily_monthly.groupby(daily_monthly.index.to_period("M"))
    months = pd.period_range(daily_monthly.index.min(), daily_monthly.index.max(), freq="M")
    monthly = monthly_groups.mean().where(monthly_groups.count() >= 15).reindex(months)
    monthly["long_yield_change"] = monthly["long_yield_change"].diff()

    currency = ["DEXJPUS", "DEXUSUK", "DEXCAUS"]
    quarterly_groups = raw[["DFF", *currency]].groupby(raw.index.to_period("Q"))
    quarters = pd.period_range(raw.index.min(), raw.index.max(), freq="Q")
    quarterly = quarterly_groups.mean().where(quarterly_groups.count() >= 45).reindex(quarters)
    if (quarterly[currency] <= 0).any().any():
        raise ValueError("Non-positive exchange rate")
    quarterly[currency] = np.log(quarterly[currency])
    return monthly, quarterly.diff()


def available_windows(table, signal_dates, days, length):
    available_dates = table.index.to_timestamp(how="end").normalize() + pd.Timedelta(days=days)
    stops = available_dates.searchsorted(signal_dates, side="right")
    windows = np.full((len(signal_dates), length, len(table.columns)), np.nan)
    values = table.to_numpy()
    for row, stop in enumerate(stops):
        if stop >= length:
            windows[row] = values[stop - length:stop]
            if available_dates[stop - 1] > signal_dates[row]:
                raise RuntimeError("Macro observation precedes its modeled availability")
    return windows


def prepare_contexts(opens, monthly, quarterly, lags, context_months):
    dates = opens.index
    months = dates.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    fill_rows = signal_rows + lags["execution_sessions"]
    active = fill_rows < len(dates)
    signals, fills = dates[signal_rows[active]], dates[fill_rows[active]]

    # Compute realized targets from consecutive fill opens. Training applies a
    # separate end-of-label cutoff, because the next open is future at signal time.
    at_fill = opens.loc[fills].to_numpy()
    asset_returns = at_fill[1:] / at_fill[:-1] - 1.0
    relative_returns = asset_returns[:, 0] - asset_returns[:, 1]
    return Contexts(
        signals, fills,
        available_windows(monthly, signals, lags["monthly_publication_days"], context_months),
        available_windows(quarterly, signals, lags["quarterly_publication_days"], context_months // 3),
        relative_returns,
    )


def pooled_features(windows, center, scale, half_life, period_months, temperature):
    values = (windows - center) / scale
    recent = values[:, -1, :]
    history = values[:, :-1, :]
    ages = np.arange(history.shape[1], 0, -1) * period_months
    logits = np.broadcast_to(-np.log(2.0) * ages / half_life, history.shape[:2]).copy()
    if temperature is not None:
        distances = np.mean(np.square(history - recent[:, None, :]), axis=2)
        logits -= distances / temperature
    weights = np.exp(logits - logits.max(axis=1, keepdims=True))
    weights /= weights.sum(axis=1, keepdims=True)
    pooled = np.einsum("ij,ijk->ik", weights, history)
    return np.column_stack([recent, pooled])


def target_weights(contexts, model, performance_start, split):
    windows = (contexts.monthly, contexts.quarterly)
    filled_context = np.logical_and.reduce([np.isfinite(block).all(axis=(1, 2)) for block in windows])
    row_ids = np.flatnonzero(contexts.fills >= performance_start)
    targets = pd.Series(index=contexts.fills[row_ids], dtype=float)
    last_cutoff = None
    for row in row_ids:
        signal_date, fill_date = contexts.signals[row], contexts.fills[row]
        if signal_date >= fill_date or not filled_context[row]:
            raise ValueError(f"Missing causal signal context for {fill_date.date()}")
        cutoff = min(signal_date, split)
        if cutoff != last_cutoff:
            end_of_label = contexts.fills[1:]
            train_rows = np.flatnonzero(filled_context[:-1] & (end_of_label <= cutoff))
            if len(train_rows) < model["minimum_training_months"]:
                raise ValueError(f"Insufficient training observations at {signal_date.date()}")
            if train_rows[-1] >= row:
                raise RuntimeError("Training includes an unresolved strategy return")
            training_features, transforms = [], []
            for block, period_months in zip(windows, (1, 3)):
                history = block[train_rows]
                center = history.mean(axis=(0, 1))
                scale = np.maximum(history.std(axis=(0, 1)), 1e-8)
                parameters = (
                    center, scale, model["recency_half_life_months"], period_months,
                    model["similarity_temperature"],
                )
                transforms.append(parameters)
                training_features.append(pooled_features(history, *parameters))
            regression = PLSRegression(n_components=model["components"], scale=True)
            regression.fit(np.column_stack(training_features), contexts.relative_returns[train_rows])
            last_cutoff = cutoff

        current = np.column_stack([
            pooled_features(block[row:row + 1], *parameters)
            for block, parameters in zip(windows, transforms)
        ])
        forecast = float(regression.predict(current).item())
        targets.at[fill_date] = np.clip(0.5 + forecast / (2.0 * model["full_tilt_return"]), 0.0, 1.0)
    if targets.empty or not np.isfinite(targets).all():
        raise ValueError("No finite monthly allocation targets")
    return targets


def friction_rate(execution):
    return (execution["costs_bps"] + execution["slippage_bps"]) / 10_000.0


def fill_at_open(positions, cash, opening, weights, friction):
    opening_values = positions * opening
    gross_value = opening_values.sum() + cash
    # Solve V_after + friction * sum(abs(target_weights * V_after - current)) = V_before.
    # Keep the affordable endpoint of the interval so fractional buys fit the cash.
    affordable, upper = 0.0, gross_value
    for _ in range(52):
        candidate = (affordable + upper) / 2.0
        traded = np.abs(weights * candidate - opening_values).sum()
        if candidate + friction * traded <= gross_value:
            affordable = candidate
        else:
            upper = candidate
    new_values = weights * affordable
    traded = np.abs(new_values - opening_values)
    cash = gross_value - (new_values.sum() + friction * traded.sum())
    if cash < -1e-12 * gross_value:
        raise RuntimeError("Opening rebalance would require negative cash")
    return new_values / opening, max(0.0, cash), traded / gross_value


def simulate(opens, closes, targets, execution):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily = []
    friction = friction_rate(execution)
    for date, opening, closing in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover, trades = 0.0, 0
        if date in targets.index:
            weights = targets.loc[date].to_numpy()
            positions, cash, traded = fill_at_open(positions, cash, opening, weights, friction)
            turnover, trades = float(traded.sum()), int(np.count_nonzero(traded > 1e-10))
        value = float(positions @ closing + cash)
        daily.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily, index=opens.index, columns=["return", "turnover", "n_trades"])


def portfolio_targets(risk_weights, assets):
    return pd.DataFrame({assets[0]: risk_weights, assets[1]: 1.0 - risk_weights})


def metrics(daily, risk_free):
    returns = daily["return"]
    if daily.empty or risk_free.reindex(returns.index).isna().any():
        raise ValueError("Incomplete performance or risk-free sample")
    annualization = TRADING_DAYS / len(daily)
    growth = (1.0 + returns).cumprod()

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(np.sqrt(TRADING_DAYS) * series.mean() / volatility) if volatility > 0 else 0.0

    return {
        "cagr": float(growth.iloc[-1] ** annualization - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.reindex(returns.index)),
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() * annualization),
        "n_trades": int(daily["n_trades"].sum()),
    }


def segmented_metrics(daily, risk_free, split):
    return {
        "is": metrics(daily.loc[:split], risk_free),
        "oos": metrics(daily.loc[daily.index > split], risk_free),
        "full": metrics(daily, risk_free),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    data_start, performance_start, split, end = (
        dates[key] for key in ("data_start", "performance_start", "is_end", "end")
    )
    if not data_start < performance_start <= split < end:
        raise ValueError("Invalid data and performance ranges")
    lags, model, execution = (config[key] for key in ("lags", "model", "execution"))
    if min(lags.values()) < 1 or model["context_months"] < 6 or model["context_months"] % 3:
        raise ValueError("Use positive lags and a context of at least two complete quarters")
    if min(model["similarity_temperature"], model["full_tilt_return"], model["recency_half_life_months"]) <= 0:
        raise ValueError("Similarity, tilt and half-life parameters must be positive")
    robustness = config["robustness"]
    alternatives = robustness["similarity_temperatures"]
    multiplier = robustness["higher_friction_multiplier"]
    if (len(set([model["similarity_temperature"], *alternatives])) != len(alternatives) + 1
            or not alternatives or min(alternatives) <= 0 or multiplier <= 1):
        raise ValueError("Use distinct positive temperatures and a friction multiplier above one")
    if min(execution.values()) <= 0 or multiplier * friction_rate(execution) >= 1:
        raise ValueError("Invalid execution costs or slippage")

    universe = config["universe"]
    assets = [universe["risk"], universe["defensive"]]
    benchmark, risk_free_ticker = universe["benchmark"], universe["risk_free"]
    tickers = sorted(set(universe.values()))
    if assets[0] == assets[1] or any(re.fullmatch(r"[A-Z]{1,6}", ticker) is None for ticker in tickers):
        raise ValueError("Use distinct risk and defensive US ETF symbols")
    raw_yahoo, raw_fred, fetched_at = fetch_data(tickers, data_start, end)
    opens, closes = total_return_prices(raw_yahoo, tickers)
    opens, closes = opens.loc[data_start:end], closes.loc[data_start:end]
    if opens[assets].isna().any().any() or closes[assets].isna().any().any():
        raise ValueError("Incomplete risk or defensive daily bars")
    trade_opens = opens.loc[performance_start:end, assets]
    trade_closes = closes.loc[trade_opens.index, assets]
    benchmark_open = opens.loc[trade_opens.index, [benchmark]]
    benchmark_close = closes.loc[trade_opens.index, [benchmark]]
    if trade_opens.empty or benchmark_open.isna().any().any() or benchmark_close.isna().any().any():
        raise ValueError("Missing evaluation dates or benchmark bars")

    cash_equivalent = closes[risk_free_ticker].pct_change(fill_method=None).loc[trade_opens.index].copy()
    first = trade_opens.index[0]
    cash_equivalent.loc[first] = closes.at[first, risk_free_ticker] / opens.at[first, risk_free_ticker] - 1.0
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward total return with ex-date open reinvestment")

    # Rebuild the IS path from clipped raw inputs, independently of the full run.
    is_open, is_close = total_return_prices(raw_yahoo.loc[:split], tickers)
    is_monthly, is_quarterly = macro_features(raw_fred.loc[:split])
    is_contexts = prepare_contexts(is_open[assets], is_monthly, is_quarterly, lags, model["context_months"])
    is_opens = is_open.loc[first:split, assets]
    is_closes = is_close.loc[first:split, assets]
    is_cash_equivalent = cash_equivalent.loc[:split]
    is_risk_weights = target_weights(is_contexts, model, performance_start, split)
    is_targets = portfolio_targets(is_risk_weights, assets)
    is_daily = simulate(is_opens, is_closes, is_targets, execution)
    print("ROBUSTNESS (IS only)")
    trials = [("fixed_recency_only", None), *[(f"temperature_{value:g}", value) for value in alternatives]]
    for label, temperature in trials:
        variant = {**model, "similarity_temperature": temperature}
        weights = target_weights(is_contexts, variant, performance_start, split)
        daily = simulate(is_opens, is_closes, portfolio_targets(weights, assets), execution)
        print(f"{label}: {json.dumps(metrics(daily, is_cash_equivalent), allow_nan=False)}")
    higher_friction = {key: value * multiplier for key, value in execution.items()}
    daily = simulate(is_opens, is_closes, is_targets, higher_friction)
    print(f"friction_x{multiplier:g}: {json.dumps(metrics(daily, is_cash_equivalent), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials) + 2}")

    monthly, quarterly = macro_features(raw_fred)
    contexts = prepare_contexts(opens[assets], monthly, quarterly, lags, model["context_months"])
    risk_weights = target_weights(contexts, model, performance_start, split)
    daily = simulate(trade_opens, trade_closes, portfolio_targets(risk_weights, assets), execution)
    pd.testing.assert_series_equal(risk_weights.loc[:split], is_risk_weights)
    pd.testing.assert_frame_equal(daily.loc[:split], is_daily)
    if daily["n_trades"].sum() <= 2:
        raise RuntimeError("No simulated rebalance after the initial investment")
    print("LOOK_AHEAD_CHECK: identical IS paths with and without later inputs; lagged contexts and resolved labels")

    benchmark_weights = pd.DataFrame({benchmark: [1.0]}, index=[first])
    buy_and_hold = simulate(benchmark_open, benchmark_close, benchmark_weights, execution)
    strategy_metrics = segmented_metrics(daily, cash_equivalent, split)
    benchmark_metrics = segmented_metrics(buy_and_hold, cash_equivalent, split)
    for period, summary in strategy_metrics.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    print(f"BENCHMARK ({benchmark}): {json.dumps(benchmark_metrics, allow_nan=False)}")
    print("已回测")
    results = {
        "strategy": config["strategy"],
        "data_range": [first.date().isoformat(), daily.index[-1].date().isoformat()],
        **strategy_metrics,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

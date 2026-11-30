"""VolTS, a chronological daily-bar study of cross-stock volatility predictability.

Paper: Ivan Letteri (2023), VolTS: A Volatility-based Trading System to forecast
Stock Markets Trend using Statistics and Machine Learning. CC BY 4.0.
https://arxiv.org/abs/2307.13422 and https://arxiv.org/html/2307.13422
Related implementation: Frankline Misango's VolTS strategy, MIT. Read for
comparison of scalar clustering and execution timing. No source code copied.
https://github.com/FranklineMisango/Algorithmic_Trading_and_HFT_Research
Library references: scikit-learn KMeans and statsmodels Granger test, BSD-3-Clause.
https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html
https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.grangercausalitytests.html
Data source: Yahoo Finance daily OHLC for the paper's equities, SPY and BIL,
via yfinance (Apache-2.0). https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from sklearn.cluster import KMeans
from statsmodels.tools.sm_exceptions import InfeasibleTestError
from statsmodels.tsa.stattools import grangercausalitytests
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ("Open", "High", "Low", "Close")


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end_exclusive):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(
        "|".join(("yf-daily-adjusted-v1", start, end_exclusive, *symbols)).encode()
    ).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_{cache_key}.csv"
    if cache_path.is_file():
        with cache_path.open("rb") as snapshot:
            prefix = b"# fetched_at="
            header = snapshot.readline()
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {cache_path}")
            fetched_at = header[len(prefix):].decode().strip()
            prices = pd.read_csv(
                snapshot, header=[0, 1], index_col=0, parse_dates=True,
            )
        return prices, fetched_at

    import yfinance as yf

    with TemporaryDirectory(dir=cache_dir) as library_cache:
        yf.set_tz_cache_location(library_cache)
        prices = yf.download(
            list(symbols), start=start, end=end_exclusive, interval="1d",
            auto_adjust=True, repair=False, keepna=True, ignore_tz=True,
            group_by="column", multi_level_index=True, threads=False,
            progress=False, timeout=10,
        )
    if prices is None or prices.empty:
        raise RuntimeError("Yahoo Finance returned no daily bars")
    fields = pd.MultiIndex.from_product([PRICE_FIELDS, symbols])
    if prices.reindex(columns=fields).isna().any().any():
        raise RuntimeError("Yahoo Finance returned missing OHLC values in the requested panel")
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # The provider library exposes a table. Keep its entire unmodified CSV serialization.
    with NamedTemporaryFile(mode="wb", dir=cache_dir, delete=False) as snapshot:
        snapshot.write(f"# fetched_at={fetched_at}\n".encode())
        snapshot.write(prices.to_csv().encode())
    Path(snapshot.name).replace(cache_path)
    return prices, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw_prices, symbols, start, end):
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, symbols])
    prices = raw_prices.loc[start:end].reindex(columns=columns)
    if prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Expected a nonempty panel of unique, ascending session dates")
    values = prices.to_numpy()
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Expected complete positive OHLC values for every symbol and session")
    open_prices, high, low, close = (prices[field] for field in PRICE_FIELDS)
    if ((high < open_prices) | (high < close) | (high < low)).any().any():
        raise ValueError("Daily high must cover the other prices")
    if ((low > open_prices) | (low > close)).any().any():
        raise ValueError("Daily low must cover open and close")
    if prices.index[-1] != end:
        raise ValueError(f"Expected final session {end.date()}, received {prices.index[-1].date()}")
    # Per-symbol price units anchored before any fitted or evaluated session.
    return prices.div(prices["Close"].iloc[0], axis="columns", level=1)


def realized_volatility(prices, window):
    open_prices, high, low, close = (prices[field] for field in PRICE_FIELDS)
    high_low = np.log(high / low)
    open_close = np.log(close / open_prices)
    overnight = np.log(open_prices / close.shift(1))
    parkinson = (high_low ** 2 / (4 * np.log(2))).rolling(window).mean()
    garman_klass = (
        0.5 * high_low ** 2 - (2 * np.log(2) - 1) * open_close ** 2
    ).rolling(window).mean()
    rogers_satchell = (
        np.log(high / close) * np.log(high / open_prices)
        + np.log(low / close) * np.log(low / open_prices)
    ).rolling(window).mean()
    k = 0.34 / (1.34 + (window + 1) / (window - 1))
    yang_zhang = (
        overnight.rolling(window).var() + k * open_close.rolling(window).var()
        + (1 - k) * rogers_satchell
    )
    estimators = (parkinson, garman_klass, rogers_satchell, yang_zhang)
    return sum(np.sqrt(variance.clip(lower=0) * SESSIONS_PER_YEAR) for variance in estimators) / 4


def select_leaders(history, settings):
    means = history.mean().to_numpy().reshape(-1, 1)
    n_clusters = settings["n_clusters"]
    if np.unique(means).size < n_clusters:
        return {}
    model = KMeans(n_clusters=n_clusters, init="k-means++", n_init=10,
                   random_state=settings["random_seed"])
    labels = model.fit_predict(means)
    middle = np.argsort(model.cluster_centers_.ravel())[n_clusters // 2]
    members = history.columns[labels == middle]

    lag = settings["granger_lag"]
    leaders = {}
    for target in members:
        best_p = settings["granger_p_threshold"]
        for leader in members:
            if leader == target:
                continue
            try:
                result = grangercausalitytests(history[[target, leader]].to_numpy(), [lag])
            except InfeasibleTestError:
                continue
            p_value = result[lag][0]["ssr_ftest"][1]
            if p_value < best_p:
                leaders[target] = leader
                best_p = p_value
    return leaders


def execution_weights(prices, settings):
    symbols = settings["universe"]
    equity_prices = prices.loc[:, (slice(None), symbols)]
    close = equity_prices["Close"]
    window = settings["trend_window"]
    rising = close >= close.rolling(window).mean()
    volatility = realized_volatility(equity_prices, settings["volatility_window"])
    weights = pd.DataFrame(np.nan, index=close.index, columns=close.columns)

    fridays = close.index[(close.index.day_of_week == 4) & (close.index >= settings["backtest_start"])]
    fitted_month = None
    leaders = {}
    for date in fridays:
        month = date.to_period("M")
        if month != fitted_month:
            history = volatility.loc[:date].tail(settings["fit_window"])
            if len(history) != settings["fit_window"] or history.isna().any().any():
                raise ValueError(f"Insufficient volatility warm-up at {date.date()}")
            leaders = select_leaders(history, settings)
            fitted_month = month
        active = [target for target, leader in leaders.items() if rising.at[date, leader]]
        weights.loc[date] = 0.0
        if active:
            weights.loc[date, active] = min(settings["max_target_weight"], 1 / len(active))
    return weights.shift(settings["execution_lag_sessions"]).loc[settings["backtest_start"]:]


def simulate(prices, weights, settings):
    columns = list(weights.columns)
    opens = prices["Open"].loc[weights.index, columns].to_numpy()
    closes = prices["Close"].loc[weights.index, columns].to_numpy()
    signals = weights.to_numpy()
    commission = settings["commission_bps"] / 10_000
    slippage = settings["slippage_bps"] / 10_000
    cash = float(settings["initial_capital"])
    positions = np.zeros(len(columns))
    previous_value = cash
    records = []

    for open_prices, close_prices, target_weights in zip(opens, closes, signals, strict=True):
        gross_turnover = 0.0
        trades = 0
        if np.isfinite(target_weights).all():
            open_value = cash + positions @ open_prices
            desired = target_weights * open_value / open_prices
            sell = np.maximum(positions - desired, 0.0)
            buy = np.maximum(desired - positions, 0.0)
            minimum = open_value * 1e-12
            sell[sell * open_prices <= minimum] = 0.0
            buy[buy * open_prices <= minimum] = 0.0
            cash += (sell @ open_prices) * (1 - slippage) * (1 - commission)
            debit = (buy @ open_prices) * (1 + slippage) * (1 + commission)
            if debit > cash:
                buy *= cash / debit
                debit = cash
            cash -= debit
            positions += buy - sell
            gross_turnover = ((buy + sell) @ open_prices) / open_value
            trades = int(np.count_nonzero(buy) + np.count_nonzero(sell))

        value = cash + positions @ close_prices
        records.append((value / previous_value - 1, gross_turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(records, index=weights.index,
                        columns=["return", "turnover", "n_trades", "cash"])


def summarize(daily_results, reference):
    returns = daily_results["return"]
    excess = returns - reference.loc[returns.index]
    wealth = (1 + returns).cumprod()
    drawdown = wealth / wealth.cummax().clip(lower=1.0) - 1
    annualizer = SESSIONS_PER_YEAR / len(returns)
    volatility = returns.std(ddof=0)
    excess_volatility = excess.std(ddof=0)
    return {
        "cagr": float(wealth.iloc[-1] ** annualizer - 1),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR)) if excess_volatility else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": float(wealth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def robustness_cases(settings):
    robustness = settings["robustness"]
    yield "default", settings
    for key in ("volatility_window", "granger_lag"):
        for value in robustness[f"{key}s"]:
            yield f"{key}={value}", {**settings, key: value}
    multiple = robustness["cost_multiplier"]
    yield f"costs_x{multiple}", {
        **settings,
        "commission_bps": settings["commission_bps"] * multiple,
        "slippage_bps": settings["slippage_bps"] * multiple,
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config:
        settings = yaml.safe_load(config)
    for key in ("data_start", "backtest_start", "oos_start", "end_inclusive"):
        settings[key] = pd.Timestamp(settings[key])
    start, first, split, end = (settings[key] for key in (
        "data_start", "backtest_start", "oos_start", "end_inclusive",
    ))
    if not start < first < split <= end or settings["execution_lag_sessions"] < 1:
        raise ValueError("Expected ordered sample dates and a positive execution lag")
    if not 0 < settings["max_target_weight"] <= 1 or settings["initial_capital"] <= 0:
        raise ValueError("Expected a positive weight limit and starting capital")
    if not all(0 <= settings[key] < 10_000 for key in ("commission_bps", "slippage_bps")):
        raise ValueError("Cost rates must be nonnegative and below 100%")

    benchmark_symbol = settings["benchmark"]
    reference_symbol = settings["excess_reference"]
    symbols = [*settings["universe"], benchmark_symbol, reference_symbol]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Expected distinct universe, benchmark and reference symbols")
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    raw_prices, fetched_at = fetch_prices(symbols, start.date().isoformat(), end_exclusive)
    prices = prepare_prices(raw_prices, symbols, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, total-return OHLC")

    reference = prices["Close"][reference_symbol].pct_change().loc[first:].copy()
    first_session = reference.index[0]
    reference.iloc[0] = (prices["Close"].at[first_session, reference_symbol]
                         / prices["Open"].at[first_session, reference_symbol] - 1)

    prices_is = prices.loc[prices.index < split]
    reference_is = reference.loc[reference.index < split]
    print("ROBUSTNESS (IS only):")
    cases_run = 0
    with threadpool_limits(limits=1):
        for label, case in robustness_cases(settings):
            weights_is = execution_weights(prices_is, case)
            daily_is = simulate(prices_is, weights_is, case)
            if label == "default":
                default_is_weights, default_is_daily = weights_is, daily_is
            cases_run += 1
            print(f"  {label}: {json.dumps(summarize(daily_is, reference_is), allow_nan=False)}")
        weights = execution_weights(prices, settings)

    daily = simulate(prices, weights, settings)
    is_mask = daily.index < split
    pd.testing.assert_frame_equal(default_is_weights, weights.loc[is_mask])
    pd.testing.assert_frame_equal(default_is_daily, daily.loc[is_mask])
    if (daily["cash"] < 0).any() or not daily["n_trades"].any():
        raise RuntimeError("Expected nonnegative cash and actual simulated executions")

    benchmark_weights = pd.DataFrame(np.nan, index=daily.index, columns=[benchmark_symbol])
    benchmark_weights.iloc[0] = 1.0
    benchmark = simulate(prices, benchmark_weights, settings)
    results = {
        "strategy": settings["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": summarize(daily.loc[is_mask], reference),
        "oos": summarize(daily.loc[~is_mask], reference),
        "full": summarize(daily, reference),
        "benchmark": summarize(benchmark, reference),
    }
    print(f"PARAM_COMBOS_TRIED: {cases_run}")
    print("IS_PREFIX_CHECK: matching signals and daily results with OOS bars removed")
    for key in ("is", "oos", "full", "benchmark"):
        label = f"BENCHMARK {benchmark_symbol}" if key == "benchmark" else key.upper()
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

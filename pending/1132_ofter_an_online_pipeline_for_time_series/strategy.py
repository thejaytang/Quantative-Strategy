"""Walk-forward sector ETF ranking inspired by OFTER.

Paper: OFTER: An Online Pipeline for Time Series Forecasting, Nikolas Michael,
Mihai Cucuringu, Sam Howison (2023), CC BY 4.0.
https://arxiv.org/abs/2304.03877
https://arxiv.org/pdf/2304.03877

Open-source research references (ideas only):
sktime sliding-window reduction and kNN tutorial, BSD-3-Clause.
https://github.com/sktime/sktime/blob/main/sktime/forecasting/compose/_reduce.py
https://www.sktime.org/en/latest/examples/01_forecasting.html
scikit-learn chronological lagged-feature evaluation example, BSD-3-Clause.
https://github.com/scikit-learn/scikit-learn/blob/main/examples/applications/plot_time_series_lagged_features.py

Data source: Yahoo Finance (https://finance.yahoo.com/ via yfinance), daily OHLCV and
corporate actions for sector ETFs, SPY, ^VIX and BIL.
yfinance library (Apache-2.0): https://github.com/ranaroussi/yfinance
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_snapshot(symbols, start, end, snapshot):
    import yfinance as yf

    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    # yfinance's temporary session and exchange-timezone caches stay here too.
    with TemporaryDirectory(dir=snapshot.parent) as work_dir:
        yf.set_tz_cache_location(work_dir)
        raw = yf.download(
            symbols, start=start, end=end_exclusive, interval="1d", actions=True,
            auto_adjust=False, repair=False, group_by="ticker", ignore_tz=True,
            multi_level_index=True, threads=4, progress=False, timeout=8,
        )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily data.")
        for symbol in symbols:
            if (symbol, "Close") not in raw or raw[(symbol, "Close")].dropna().empty:
                raise RuntimeError(f"Yahoo Finance returned no closing prices for {symbol}.")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temporary_snapshot = Path(work_dir) / "quotes.csv"
        with temporary_snapshot.open("w", encoding="utf-8", newline="") as stream:
            stream.write("# fetched_at=" + fetched_at + "\n")
            raw.to_csv(stream, lineterminator="\n")
        temporary_snapshot.replace(snapshot)


def fetch_data(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    symbol_key = "_".join(sorted(symbols))
    snapshot = cache / f"yahoo_daily_{start}_{end}_{symbol_key}.csv"
    if not snapshot.is_file():
        download_snapshot(symbols, start, end, snapshot)
    # Run from the same representation on first and subsequent invocations.
    with snapshot.open("r", encoding="utf-8", newline="") as stream:
        prefix = "# fetched_at="
        first_line = stream.readline().rstrip()
        if not first_line.startswith(prefix):
            raise ValueError(f"Missing download timestamp in {snapshot}")
        fetched_at = first_line[len(prefix):]
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def positive_column(table, field, symbol):
    values = table[field].astype(float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError(f"Missing or nonpositive {field} for {symbol} on the SPY calendar.")
    return values


def prepare_market(raw, config):
    dates = config["dates"]
    benchmark = config["benchmark"]
    volatility_index = config["volatility_index"]
    etfs = [*config["universe"], benchmark]
    funds = [*etfs, config["risk_free_proxy"]]
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.has_duplicates:
        raise ValueError("Expected unique daily Yahoo Finance dates.")
    raw = raw.sort_index().loc[dates["download_start"]:dates["backtest_end"]]
    calendar = raw.index[raw[(benchmark, "Close")].notna()]
    other_quotes = raw.loc[raw.index.difference(calendar), [(symbol, "Close") for symbol in funds]]
    if other_quotes.notna().any().any():
        raise ValueError("Market data contains fund quotes on dates with missing SPY quotes.")
    if (
        calendar.empty
        or calendar[0] > pd.Timestamp(dates["download_start"]) + pd.Timedelta(days=7)
        or calendar[-1] < pd.Timestamp(dates["backtest_end"]) - pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo Finance data do not cover the requested range.")

    opens = pd.DataFrame(index=calendar)
    closes = pd.DataFrame(index=calendar)
    volumes = pd.DataFrame(index=calendar)
    for symbol in funds:
        table = raw[symbol].reindex(calendar)
        raw_open = positive_column(table, "Open", symbol)
        raw_close = positive_column(table, "Close", symbol)
        distributions = table["Dividends"].astype(float)
        if "Capital Gains" in table:
            distributions = distributions + table["Capital Gains"].astype(float)
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Missing or negative distribution for {symbol}.")
        # Build forward in time from ex-date cash amounts and prior closes.
        # Both prices use Yahoo's split-adjusted share units.
        daily_factor = 1.0 - distributions / raw_close.shift(1)
        daily_factor.iloc[0] = 1.0
        if (daily_factor <= 0).any():
            raise ValueError(f"Distribution exceeds prior closing price for {symbol}.")
        forward_scale = (1.0 / daily_factor).cumprod()
        opens[symbol] = raw_open * forward_scale
        closes[symbol] = raw_close * forward_scale
        if symbol in etfs:
            volumes[symbol] = positive_column(table, "Volume", symbol)

    vix = positive_column(raw[volatility_index].reindex(calendar), "Close", volatility_index)
    log_volumes = np.log(volumes)
    feature_blocks = []
    for lag in config["model"]["feature_lags"]:
        returns = closes[etfs].pct_change(lag)
        feature_blocks.extend([
            returns.add_suffix(f"_return_{lag}"),
            returns.abs().add_suffix(f"_abs_return_{lag}"),
            log_volumes.diff(lag).add_suffix(f"_log_volume_change_{lag}"),
            vix.pct_change(lag).rename(f"vix_return_{lag}"),
        ])
    return opens, closes, pd.concat(feature_blocks, axis=1)


def neighbor_scores(train_features, train_targets, current_features, model):
    feature_mean = train_features.mean(axis=0)
    feature_scale = train_features.std(axis=0)
    feature_scale[feature_scale == 0.0] = 1.0
    pca = PCA(n_components=model["pca_explained_variance"], svd_solver="full")
    embedding = pca.fit_transform((train_features - feature_mean) / feature_scale)
    query = pca.transform((current_features[None, :] - feature_mean) / feature_scale)[0]

    centered = embedding - embedding.mean(axis=0)
    centered_targets = train_targets - train_targets.mean(axis=0)
    denominator = np.outer(
        np.linalg.norm(centered, axis=0), np.linalg.norm(centered_targets, axis=0)
    )
    correlation = np.divide(
        centered.T @ centered_targets, denominator,
        out=np.zeros_like(denominator), where=denominator > 0.0,
    )
    weights = np.where(
        np.abs(correlation) >= model["minimum_abs_correlation"], correlation**2, 0.0
    )
    weights[:, weights.sum(axis=0) == 0.0] = 1.0

    # Uniformly average the k nearest historical outcomes for each target.
    distance_squared = (embedding - query)**2 @ weights
    nearest_rows = np.argsort(distance_squared, axis=0, kind="stable")[:model["neighbors"]]
    return np.take_along_axis(train_targets, nearest_rows, axis=0).mean(axis=0)


def make_rebalances(opens, features, config, model):
    universe = config["universe"]
    lag = config["execution"]["signal_lag_sessions"]
    label_delay = lag + model["target_horizon_sessions"]
    forward = opens.shift(-label_delay) / opens.shift(-lag) - 1.0
    excess = forward[universe].sub(forward[config["benchmark"]], axis=0).to_numpy()
    inputs = features.to_numpy()
    calendar = opens.index
    first_fill = calendar.searchsorted(config["dates"]["backtest_start"])
    n_long = math.ceil(len(universe) * model["long_fraction"])
    weeks = calendar.isocalendar()
    first_session = weeks[["year", "week"]].ne(weeks[["year", "week"]].shift()).any(axis=1)
    rebalances = {}

    for signal_row in np.flatnonzero(first_session.to_numpy()):
        fill_row = signal_row + lag
        if fill_row < first_fill or fill_row >= len(calendar):
            continue
        # A label's exit open must be known by this signal close.
        train_end = signal_row - label_delay + 1
        train_start = train_end - model["lookback_sessions"]
        if train_start < max(model["feature_lags"]):
            raise ValueError("Download more warm-up data before the backtest start.")
        scores = neighbor_scores(
            inputs[train_start:train_end], excess[train_start:train_end],
            inputs[signal_row], model,
        )
        if not np.isfinite(scores).all():
            raise ValueError("A rebalance has nonfinite forecast scores.")
        selection = np.argsort(-scores, kind="stable")[:n_long]
        weights = np.zeros(len(universe))
        weights[selection] = 1.0 / n_long
        rebalances[calendar[fill_row]] = weights
    return rebalances


def rebalance(positions, cash, open_prices, target_weights, rate):
    open_values = positions * open_prices
    pretrade_value = cash + open_values.sum()
    # Find the largest asset base affordable after charging both sides.
    low, high = 0.0, pretrade_value
    for _ in range(48):
        candidate = (low + high) / 2.0
        gross = np.abs(target_weights * candidate - open_values).sum()
        if candidate + rate * gross <= pretrade_value:
            low = candidate
        else:
            high = candidate

    new_values = target_weights * low
    changes = new_values - open_values
    gross = np.abs(changes).sum()
    cash = pretrade_value - new_values.sum() - rate * gross
    tolerance = 1e-12 * pretrade_value
    if cash < -tolerance:
        raise ArithmeticError("Rebalance would spend more cash than available.")
    trades = int(np.count_nonzero(np.abs(changes) > tolerance))
    return new_values / open_prices, max(cash, 0.0), gross / pretrade_value, trades


def simulate(opens, closes, rebalances, execution):
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0.0 or rate >= 1.0:
        raise ValueError("Invalid proportional costs.")
    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    rows = []
    for date, open_prices, close_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover, trades = 0.0, 0
        if date in rebalances:
            positions, cash, turnover, trades = rebalance(
                positions, cash, open_prices, rebalances[date], rate
            )
        value = cash + positions @ close_prices
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "n_trades"])


def run_strategy(opens, closes, features, config, model, execution):
    start = config["dates"]["backtest_start"]
    universe = config["universe"]
    rebalances = make_rebalances(opens, features, config, model)
    return simulate(opens.loc[start:, universe], closes.loc[start:, universe], rebalances, execution)


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    excess = returns - risk_free_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Incomplete daily return observations in the requested period.")
    scale = math.sqrt(SESSIONS_PER_YEAR)
    volatility = float(returns.std(ddof=1))
    excess_volatility = float(excess.std(ddof=1))
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": volatility * scale,
        "sharpe": float(returns.mean() / volatility * scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, split):
    is_mask = daily_results.index <= pd.Timestamp(split)
    return {
        "is": metrics(daily_results.loc[is_mask], risk_free_returns),
        "oos": metrics(daily_results.loc[~is_mask], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def validate_config(config):
    dates = config["dates"]
    model = config["model"]
    if not dates["download_start"] < dates["backtest_start"] < dates["is_end"] < dates["backtest_end"]:
        raise ValueError("Expected ordered download, backtest and split dates.")
    if config["execution"]["signal_lag_sessions"] < 1 or model["target_horizon_sessions"] < 1:
        raise ValueError("Signal lag and label horizon must be positive.")
    if not 0.0 < model["pca_explained_variance"] < 1.0 or not 0.0 < model["long_fraction"] <= 1.0:
        raise ValueError("Invalid explained variance or long fraction.")
    if not model["feature_lags"] or min(model["feature_lags"]) < 1:
        raise ValueError("At least one positive feature lag is required.")
    settings = config["robustness"]
    neighbor_values = [model["neighbors"], *settings["neighbors"]]
    window_values = [model["lookback_sessions"], *settings["lookback_sessions"]]
    if (
        min(neighbor_values) < 1
        or max(neighbor_values) > model["lookback_sessions"]
        or model["neighbors"] > min(window_values)
    ):
        raise ValueError("The training window must contain at least k observations.")


def run_robustness(opens, closes, features, risk_free_returns, config, default_is):
    split = config["dates"]["is_end"]
    model = config["model"]
    execution = config["execution"]
    settings = config["robustness"]
    print("ROBUSTNESS (IS ONLY)")
    print("  default " + json.dumps(default_is, allow_nan=False))
    trials = 0
    for parameter in ("neighbors", "lookback_sessions"):
        for value in settings[parameter]:
            variant = {**model, parameter: value}
            daily_results = run_strategy(
                opens.loc[:split], closes.loc[:split], features.loc[:split], config, variant, execution
            )
            result = metrics(daily_results, risk_free_returns.loc[:split])
            trials += 1
            print(f"  {parameter}={value} " + json.dumps(result, allow_nan=False))
    multiplier = settings["execution_cost_multiplier"]
    higher_cost = {
        **execution,
        "cost_bps": execution["cost_bps"] * multiplier,
        "slippage_bps": execution["slippage_bps"] * multiplier,
    }
    daily_results = run_strategy(
        opens.loc[:split], closes.loc[:split], features.loc[:split], config, model, higher_cost
    )
    result = metrics(daily_results, risk_free_returns.loc[:split])
    print(f"  execution_cost_multiplier={multiplier} " + json.dumps(result, allow_nan=False))
    return trials + 1


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    dates = config["dates"]
    benchmark = config["benchmark"]
    symbols = [*config["universe"], benchmark, config["volatility_index"], config["risk_free_proxy"]]
    if not config["universe"] or len(set(symbols)) != len(symbols):
        raise ValueError("Each ticker in the universe, predictors and comparisons must be distinct.")
    raw, fetched_at = fetch_data(symbols, dates["download_start"], dates["backtest_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted open/close with forward ex-date distribution adjustment")
    opens, closes, features = prepare_market(raw, config)
    risk_free_returns = closes[config["risk_free_proxy"]].pct_change()

    with threadpool_limits(limits=1):
        daily_results = run_strategy(opens, closes, features, config, config["model"], config["execution"])
        is_results = metrics(daily_results.loc[:dates["is_end"]], risk_free_returns)
        trials = 1 + run_robustness(opens, closes, features, risk_free_returns, config, is_results)

    results = period_metrics(daily_results, risk_free_returns, dates["is_end"])
    if not results["is"]["n_trades"] or not results["oos"]["n_trades"]:
        raise RuntimeError("Default parameters must produce actual fills in both periods.")
    start = dates["backtest_start"]
    benchmark_results = simulate(
        opens.loc[start:, [benchmark]], closes.loc[start:, [benchmark]],
        {daily_results.index[0]: np.ones(1)}, config["execution"],
    )
    comparison = period_metrics(benchmark_results, risk_free_returns, dates["is_end"])
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(results[period], allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: " + json.dumps(comparison[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"symbol": benchmark, **comparison},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    main()

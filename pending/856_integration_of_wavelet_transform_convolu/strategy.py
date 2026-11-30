"""Causal multiscale equity return prediction, research backtest.

Paper: Junjie Guo (2025), Integration of Wavelet Transform Convolution and
Channel Attention with LSTM for Stock Price Prediction based Portfolio Allocation.
https://arxiv.org/abs/2507.01973 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/)
Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/.

Reference implementations and documentation (no source code copied):
- BGU-CS-VIL WTConv1d (MIT), https://github.com/BGU-CS-VIL/WTConv/blob/main/wtconv/wtconv1d.py
- cxmko SP500-Price-Prediction (no public license identified),
  https://github.com/cxmko/SP500-Price-Prediction
  https://github.com/cxmko/SP500-Price-Prediction/blob/main/scripts/preprocess.py
- QuantConnect SVM Wavelet Forecasting (no license stated on the forum page),
  https://www.quantconnect.com/forum/discussion/9540/strategy-library-addition-svm-wavelet-forecasting/
- PyWavelets (MIT; distribution metadata also lists BSD-3-Clause), https://pypi.org/project/PyWavelets/
- SciPy (BSD-3-Clause), https://pypi.org/project/scipy/
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_coeffs.html
"""

import json
import signal
from dataclasses import dataclass
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import savgol_coeffs
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Return cached or freshly downloaded raw daily tables and their timestamps."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    files = {}
    for symbol in symbols:
        if not symbol.isascii() or not symbol.isalpha():
            raise ValueError(f"Expected a US stock or ETF symbol: {symbol!r}")
        files[symbol] = cache_dir / f"yahoo_{symbol}_{start}_{end}.csv"

    missing = [symbol for symbol, path in files.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        with TemporaryDirectory(prefix="yfinance-", dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            try:
                for symbol in missing:
                    table = yf.Ticker(symbol).history(
                        start=start, end=end_exclusive, interval="1d", auto_adjust=False,
                        actions=True, keepna=True, timeout=10, raise_errors=True,
                    )
                    fields = {"Open", "High", "Low", "Close", "Dividends"}
                    if table.empty or not fields.issubset(table):
                        raise ValueError(f"Yahoo Finance returned incomplete bars for {symbol}")
                    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
                    csv_bytes = table.to_csv(index_label="Date").encode("utf-8")
                    temporary_file = Path(yf_cache) / files[symbol].name
                    temporary_file.write_bytes(f"# fetched_at={fetched_at}\n".encode() + csv_bytes)
                    temporary_file.replace(files[symbol])
            finally:
                yf.set_tz_cache_location(str(cache_dir))

    tables, timestamps = {}, {}
    for symbol, path in files.items():
        header, body = path.read_bytes().split(b"\n", maxsplit=1)
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        timestamps[symbol] = datetime.fromisoformat(header[len(prefix):].decode())
        tables[symbol] = pd.read_csv(BytesIO(body), index_col="Date")
    return tables, timestamps
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Prices:
    dates: pd.DatetimeIndex
    openings: np.ndarray
    closings: np.ndarray
    intraday: np.ndarray
    daily_range: np.ndarray
    cash_returns: np.ndarray


def total_return_marks(table):
    """Make open and close marks in forward-linked total-return units."""
    open_quotes = table["Open"].to_numpy(dtype=float)
    close_quotes = table["Close"].to_numpy(dtype=float)
    distribution = table["Dividends"].to_numpy(dtype=float)
    if "Capital Gains" in table:
        distribution = distribution + table["Capital Gains"].to_numpy(dtype=float)
    if not np.all(np.isfinite(distribution) & (distribution >= 0)):
        raise ValueError("Invalid distribution data")

    # Yahoo's quote series already use a common split-adjusted share basis.
    # Distributions belong to the position brought into the ex-date opening.
    overnight = np.ones(len(table))
    overnight[1:] = (open_quotes[1:] + distribution[1:]) / close_quotes[:-1]
    intraday = close_quotes / open_quotes
    close_marks = np.cumprod(overnight * intraday)
    open_marks = np.r_[1.0, close_marks[:-1]] * overnight
    return open_marks, close_marks


def prepare_prices(tables, universe, cash_proxy, fetch_start, end):
    normalized = {}
    for symbol, raw in tables.items():
        table = raw.copy()
        table.index = pd.to_datetime(raw.index.astype(str).str[:10], format="%Y-%m-%d")
        if (table.empty or not table.index.is_unique or not table.index.is_monotonic_increasing
                or table.index[0] != fetch_start or table.index[-1] != end):
            raise ValueError(f"Unexpected date coverage for {symbol}")
        quote_columns = ["Open", "High", "Low", "Close"]
        quotes = table[quote_columns].to_numpy(dtype=float)
        if not np.all(np.isfinite(quotes) & (quotes > 0)):
            raise ValueError(f"Missing or invalid price for {symbol}")
        normalized[symbol] = table

    dates = normalized[cash_proxy].index
    for symbol, table in normalized.items():
        if not dates.equals(table.index):
            raise ValueError(f"Session dates differ for {symbol}")

    open_marks, close_marks, intraday, daily_range = [], [], [], []
    for symbol in universe:
        table = normalized[symbol]
        asset_open, asset_close = total_return_marks(table)
        open_marks.append(asset_open)
        close_marks.append(asset_close)
        intraday.append(np.log(table["Close"] / table["Open"]))
        daily_range.append(np.log(table["High"] / table["Low"]))
    _, cash_close = total_return_marks(normalized[cash_proxy])
    cash_returns = np.r_[0.0, cash_close[1:] / cash_close[:-1] - 1.0]
    return Prices(dates, np.column_stack(open_marks), np.column_stack(close_marks),
                  np.column_stack(intraday), np.column_stack(daily_range), cash_returns)


def make_features(prices, model, stop):
    lookback = model["feature_sessions"]
    smoothing = model["smoothing_sessions"]
    trends = model["trend_sessions"]
    scales = model["wavelet_scales"]
    if not 0 <= model["polynomial_order"] < smoothing <= lookback - max(trends):
        raise ValueError("Smoothing and trend horizons must fit inside the feature window")
    if any(s < 2 or s > lookback or s & (s - 1) for s in scales):
        raise ValueError("Wavelet scales must be powers of two within the feature window")

    close_windows = sliding_window_view(np.log(prices.closings[:stop]), lookback, axis=0)
    intraday_windows = sliding_window_view(prices.intraday[:stop], lookback, axis=0)
    range_windows = sliding_window_view(prices.daily_range[:stop], lookback, axis=0)
    coefficients = savgol_coeffs(smoothing, model["polynomial_order"], pos=smoothing - 1, use="dot")

    # Each polynomial estimate uses a trailing window and evaluates its right edge.
    latest_smooth = np.einsum("...k,k->...", close_windows[..., -smoothing:], coefficients)
    columns = []
    for horizon in trends:
        earlier = close_windows[..., -(smoothing + horizon):-horizon]
        earlier_smooth = np.einsum("...k,k->...", earlier, coefficients)
        columns.extend((latest_smooth - earlier_smooth,
                        intraday_windows[..., -horizon:].mean(axis=-1),
                        range_windows[..., -horizon:].mean(axis=-1)))

    # Haar details contrast consecutive halves of fully observed blocks.
    for scale in scales:
        blocks = lookback // scale
        trailing = close_windows[..., -(blocks * scale):]
        halves = trailing.reshape(*trailing.shape[:2], blocks, 2, scale // 2).mean(axis=-1)
        details = halves[..., 1] - halves[..., 0]
        columns.extend((details[..., -1], np.sqrt(np.mean(details**2, axis=-1))))

    features = np.full((*prices.closings[:stop].shape, len(columns)), np.nan)
    features[lookback - 1:] = np.stack(columns, axis=-1)
    return features


def monthly_targets(prices, model, lag, first, split, stop):
    if lag < 1 or model["forecast_sessions"] < 1 or model["training_sessions"] < 1:
        raise ValueError("Signal lag, forecast horizon and training length must be positive")
    features = make_features(prices, model, stop)
    months = prices.dates[:stop].to_period("M")
    month_openings = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    fill_days = month_openings[month_openings >= first]
    horizon = model["forecast_sessions"]
    label_delay = lag + horizon
    n_assets, n_features = features.shape[1:]
    targets = np.full((stop - first, n_assets), np.nan)

    fitted_cutoff = None
    for fill_day in fill_days:
        signal_day = fill_day - lag
        cutoff = min(signal_day, split - 1)
        if cutoff != fitted_cutoff:
            train_stop = cutoff - label_delay + 1
            train_start = train_stop - model["training_sessions"]
            if train_start < model["feature_sessions"] - 1:
                raise ValueError("Insufficient history to fit with fully observed labels")
            training = features[train_start:train_stop].reshape(-1, n_features)
            entry = prices.openings[train_start + lag:train_stop + lag]
            exit_marks = prices.openings[train_start + label_delay:train_stop + label_delay]
            labels = np.log(exit_marks / entry).ravel()
            predictor = make_pipeline(StandardScaler(), Ridge(alpha=model["ridge_alpha"], solver="cholesky"))
            predictor.fit(training, labels)
            fitted_cutoff = cutoff

        scores = predictor.predict(features[signal_day])
        positive = scores > 0.0
        targets[fill_day - first] = positive / max(int(positive.sum()), 1)
    return targets


def rebalance(open_values, cash, weights, rate):
    before = float(open_values.sum() + cash)
    lower, upper = 0.0, before
    # Solve post-cost value plus costs on all opening fills = pre-fill value.
    # Keep the feasible lower bound so opening buys fit the available cash.
    for _ in range(48):
        midpoint = (lower + upper) / 2.0
        turnover = np.abs(midpoint * weights - open_values).sum()
        if midpoint + rate * turnover <= before:
            lower = midpoint
        else:
            upper = midpoint
    target_values = lower * weights
    changes = target_values - open_values
    gross = float(np.abs(changes).sum())
    remaining_cash = before - float(target_values.sum()) - rate * gross
    if remaining_cash < -1e-12 * before:
        raise ArithmeticError("Opening fills require more cash than available")
    trade_count = int(np.count_nonzero(np.abs(changes) > 1e-12 * before))
    return target_values, max(remaining_cash, 0.0), gross / before, trade_count


def simulate(prices, targets, first, rate):
    if not 0 <= rate < 1:
        raise ValueError("Total cost and slippage must be between zero and 100%")
    units = np.zeros(targets.shape[1])
    cash, previous_value = 1.0, 1.0
    daily = []
    for offset, weights in enumerate(targets):
        day = first + offset
        opening = prices.openings[day]
        turnover, count = 0.0, 0
        if np.isfinite(weights).all():
            open_values = units * opening
            target_values, cash, turnover, count = rebalance(open_values, cash, weights, rate)
            units = target_values / opening
        value = float(units @ prices.closings[day] + cash)
        daily.append((value / previous_value - 1, turnover, count))
        previous_value = value
    return pd.DataFrame(daily, index=prices.dates[first:first + len(targets)],
                        columns=["return", "turnover", "trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    daily_vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    return {
        "cagr": float(wealth[-1] ** (252.0 / len(returns)) - 1.0),
        "ann_vol": daily_vol * np.sqrt(252.0),
        "sharpe": float(returns.mean() * np.sqrt(252.0) / daily_vol) if daily_vol else 0.0,
        "sharpe_excess": float(excess.mean() * np.sqrt(252.0) / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252.0),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily, prices, first, split):
    cut = split - first
    cash_proxy = prices.cash_returns[first:first + len(daily)]
    return {
        "is": metrics(daily.iloc[:cut], cash_proxy[:cut]),
        "oos": metrics(daily.iloc[cut:], cash_proxy[cut:]),
        "full": metrics(daily, cash_proxy),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    dates = {key: pd.Timestamp(day) for key, day in config["dates"].items()}
    universe = config["universe"]
    cash_proxy = config["cash_proxy"]
    symbols = [*universe, cash_proxy]
    if not universe or len(set(symbols)) != len(symbols):
        raise ValueError("Universe and cash proxy must contain distinct symbols")
    tables, timestamps = fetch_prices(symbols, dates["fetch_start"].date().isoformat(),
                                     dates["end"].date().isoformat())
    prices = prepare_prices(tables, universe, cash_proxy, dates["fetch_start"], dates["end"])
    first = prices.dates.searchsorted(dates["backtest_start"])
    split = prices.dates.searchsorted(dates["oos_start"])
    stop = len(prices.dates)
    if not (0 < first < split - 1 and split < stop - 1):
        raise ValueError("Evaluation needs warm-up and at least two observations in each period")

    model = config["model"]
    lag = config["execution"]["lag_sessions"]
    cost, slippage = (config["execution"][item] for item in ("cost_bps", "slippage_bps"))
    if min(cost, slippage) < 0:
        raise ValueError("Costs and slippage must be nonnegative")
    rate = (cost + slippage) / 10_000.0
    targets = monthly_targets(prices, model, lag, first, split, stop)
    daily = simulate(prices, targets, first, rate)
    official = period_metrics(daily, prices, first, split)
    if official["full"]["n_trades"] == 0:
        raise ValueError("The official strategy generated no fills")

    benchmark_targets = np.full_like(targets, np.nan)
    benchmark_targets[0] = 1.0 / len(universe)
    benchmark = period_metrics(simulate(prices, benchmark_targets, first, rate), prices, first, split)

    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-restated OHLC with distributions reinvested at ex-date open")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()} (initially equal-weight buy and hold): "
              f"{json.dumps(benchmark[period], allow_nan=False)}")

    print("ROBUSTNESS (IS only)")
    tested = 1
    for parameter in ("smoothing_sessions", "ridge_alpha"):
        for value in config["robustness"][parameter]:
            variant = {**model, parameter: value}
            variant_targets = monthly_targets(prices, variant, lag, first, split, split)
            trial = simulate(prices, variant_targets, first, rate)
            print(f"{parameter}={value}: "
                  f"{json.dumps(metrics(trial, prices.cash_returns[first:split]), allow_nan=False)}")
            tested += 1
    cost_multiplier = config["robustness"]["cost_multiplier"]
    trial = simulate(prices, targets[:split - first], first, rate * cost_multiplier)
    print(f"cost_and_slippage_multiplier={cost_multiplier}: "
          f"{json.dumps(metrics(trial, prices.cash_returns[first:split]), allow_nan=False)}")
    tested += 1

    print(f"PARAM_COMBOS_TRIED: {tested}")
    print("STATUS: 已回测")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": prices.dates[first].date().isoformat(),
                       "end": prices.dates[-1].date().isoformat()},
        **official,
        "benchmark": benchmark["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

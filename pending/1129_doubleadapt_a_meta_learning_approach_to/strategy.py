"""C589 DoubleAdapt-inspired walk-forward U.S. equity research.

Data source: https://finance.yahoo.com/ via yfinance (daily bars and actions).
Paper: Lifan Zhao, Shuming Kong, Yanyan Shen (2023),
DoubleAdapt: A Meta-learning Approach to Incremental Learning for Stock Trend Forecasting.
https://arxiv.org/abs/2306.09862 and https://arxiv.org/html/2306.09862
arXiv non-exclusive distribution license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Conference publication: https://doi.org/10.1145/3580305.3599315 (author copyright, licensed to ACM).

Reference implementations, read for design and timing. The code below is original.
https://github.com/SJTU-Quant/qlib/ (paper's Qlib fork URL, MIT)
https://github.com/SJTU-DMTai/qlib/tree/main/examples/benchmarks_dynamic/incremental (MIT)
https://github.com/SJTU-DMTai/qlib/blob/main/LICENSE
https://github.com/microsoft/qlib/pull/1560/files (submission to MIT-licensed Microsoft Qlib)
https://github.com/SJTU-DMTai/DoubleAdapt (no license stated)
https://pypi.org/project/pyqlib/ (MIT)
https://github.com/yukunlin1124/deep_learning_stock_trading (no license stated)
https://github.com/graceyangfan/DoubleAdapt (no license stated)
"""

import json
import math
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def read_snapshot(path):
    with path.open(encoding="utf-8", newline="") as stream:
        prefix = "# fetched_at="
        header = stream.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing snapshot timestamp in {path}")
        fetched_at = datetime.fromisoformat(header[len(prefix):])
        table = pd.read_csv(stream, index_col=0, parse_dates=True)
    return table, fetched_at


def fetch_data(symbols, start, end):
    """Return untouched daily tables and their source snapshot timestamp."""
    import yfinance as yf

    if any(not re.fullmatch(r"[A-Z]{1,5}(?:-[AB])?", symbol) for symbol in symbols):
        raise ValueError("Expected Yahoo equity or ETF symbols")
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {
        symbol: cache_dir / f"yahoo_{symbol}_{start:%Y%m%d}_{end:%Y%m%d}.csv"
        for symbol in symbols
    }
    raw = {}
    timestamps = {}
    for symbol, path in paths.items():
        if path.is_file():
            raw[symbol], timestamps[symbol] = read_snapshot(path)

    missing = [symbol for symbol in symbols if symbol not in raw]
    if missing:
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as transport_cache:
            yf.set_tz_cache_location(transport_cache)
            for workers in (4, False):
                download = yf.download(
                    missing, start=start, end=end, actions=True, auto_adjust=False,
                    repair=False, keepna=True, group_by="ticker", threads=workers,
                    ignore_tz=True, progress=False, timeout=8, multi_level_index=True,
                )
                fetched_at = datetime.now(timezone.utc)
                for symbol in missing:
                    if download is None or symbol not in download.columns.get_level_values(0):
                        continue
                    table = download[symbol]
                    if "Close" not in table or not table["Close"].notna().any():
                        continue
                    # Yahoo returns JSON to yfinance. Store the exact returned table as CSV
                    # before selecting fields, normalizing dates or applying adjustments.
                    path = paths[symbol]
                    with NamedTemporaryFile(dir=cache_dir, mode="wb", delete=False) as stream:
                        temporary = Path(stream.name)
                        stream.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("utf-8"))
                        stream.write(table.to_csv().encode("utf-8"))
                    temporary.replace(path)
                    raw[symbol], timestamps[symbol] = read_snapshot(path)
                missing = [symbol for symbol in missing if symbol not in raw]
                if not missing:
                    break
        if missing:
            raise RuntimeError(f"Yahoo Finance download failed for {', '.join(missing)}")
    return raw, max(timestamps.values()).isoformat()
# --- END DATA FETCH ---


MAX_FEATURE_SESSIONS = 60
TRADING_DAYS = 252


def load_config():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        settings = yaml.safe_load(stream)
    date_keys = ("data_start", "evaluation_start", "oos_start", "end_exclusive")
    for key in date_keys:
        settings[key] = pd.Timestamp(settings[key])
    dates = [settings[key] for key in date_keys]
    if dates != sorted(set(dates)):
        raise ValueError("Expected data_start < evaluation_start < oos_start < end_exclusive")
    symbols = settings["universe"] + [settings["benchmark"], settings["risk_free_proxy"]]
    if len(settings["universe"]) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Expected distinct symbols, with at least two stocks")
    if not 0 < settings["top_fraction"] <= 1:
        raise ValueError("top_fraction must be in (0, 1]")
    model = settings["model"]
    session_counts = [settings["signal_lag_sessions"], settings["rebalance_sessions"],
                      model["support_sessions"], model["query_sessions"], model["horizon_sessions"],
                      model["heads"], *settings["robustness"]["support_sessions"]]
    if any(type(value) is not int or value < 1 for value in session_counts):
        raise ValueError("Session and head counts must be positive integers")
    for key in ("temperature", "inner_rate", "model_rate", "data_rate"):
        if not math.isfinite(model[key]) or model[key] <= 0:
            raise ValueError(f"{key} must be finite and positive")
    if not math.isfinite(model["label_penalty"]) or model["label_penalty"] < 0:
        raise ValueError("label_penalty must be finite and nonnegative")
    multiplier = settings["robustness"]["cost_multiplier"]
    if not math.isfinite(multiplier) or multiplier <= 1:
        raise ValueError("The robustness cost multiplier must exceed one")
    windows = [model["support_sessions"], *settings["robustness"]["support_sessions"]]
    if len(windows) < 3 or len(set(windows)) != len(windows):
        raise ValueError("Expected at least two distinct alternative support windows")
    for key in ("commission_bps", "slippage_bps"):
        if not 0 <= settings[key] * multiplier < 10_000:
            raise ValueError(f"Invalid {key}, including the robustness multiplier")
    if settings["commission_bps"] + settings["slippage_bps"] == 0:
        raise ValueError("Positive friction is required for the higher-cost case")
    return settings, symbols


def adjusted_market(raw, symbols, start, end):
    fields = ("Open", "High", "Low", "Close", "Volume", "Stock Splits", "Dividends")
    tables = {symbol: raw[symbol].loc[(raw[symbol].index >= start) & (raw[symbol].index < end)]
              for symbol in symbols}
    for symbol, table in tables.items():
        if not table.index.is_monotonic_increasing or not table.index.is_unique:
            raise ValueError(f"Invalid dates in {symbol} daily table")
        if not set(fields).issubset(table.columns):
            raise ValueError(f"Incomplete daily fields for {symbol}")
    market = {field: pd.DataFrame({symbol: table[field] for symbol, table in tables.items()})
              for field in fields}
    dates = market["Close"].dropna(how="all").index
    if (dates.empty or (dates[0] - start).days > 7 or (end - dates[-1]).days > 7):
        raise ValueError("The downloaded tables do not span the configured dates")
    for field in fields:
        frame = market[field].reindex(dates)
        invalid = ~np.isfinite(frame) | (frame < 0)
        if field in ("Open", "High", "Low", "Close", "Volume"):
            invalid |= frame == 0
        if invalid.to_numpy().any():
            row, column = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {field} for {symbols[column]} on {dates[row].date()}")
        market[field] = frame

    # Yahoo OHLC and distributions share Yahoo's split-normalized share units.
    # Roll distributions forward from the ex-date using the previous close.
    distributions = market["Dividends"].copy()
    for symbol, table in tables.items():
        if "Capital Gains" in table:
            distributions[symbol] += table["Capital Gains"].reindex(dates).fillna(0.0)
    distribution_fraction = distributions.div(market["Close"].shift()).fillna(0.0)
    if ((distribution_fraction < 0) | (distribution_fraction >= 1)).to_numpy().any():
        raise ValueError("Distribution outside the range supported by the adjustment")
    factor = (1.0 / (1.0 - distribution_fraction)).cumprod()
    for field in ("Open", "High", "Low", "Close"):
        market[field] = market[field] * factor
    return market


def cross_section_z(frame):
    centered = frame.sub(frame.mean(axis=1), axis=0)
    scale = frame.std(axis=1, ddof=0).replace(0.0, 1.0)
    return centered.div(scale, axis=0).clip(-4.0, 4.0)


def make_examples(market, universe, lag, horizon):
    close = market["Close"][universe]
    opening = market["Open"][universe]
    high = market["High"][universe]
    low = market["Low"][universe]
    log_close = np.log(close)
    log_volume = np.log(market["Volume"][universe])
    volume_change = log_volume - log_volume.rolling(20).median()
    # Avoid comparing volume across a split; use a neutral relative volume during reset.
    recent_split = market["Stock Splits"][universe].ne(0).rolling(19).max().eq(1)
    volume_change = volume_change.mask(recent_split, 0.0)
    day_range = high - low
    close_location = ((close - low) / day_range.where(day_range > 0)).fillna(0.5)
    features = [
        log_close.diff(5),
        log_close.diff(20),
        log_close.diff(MAX_FEATURE_SESSIONS),
        log_close.diff().rolling(20).std(ddof=0),
        (np.log(opening) - log_close.shift()).rolling(5).mean(),
        np.log(high / low).rolling(5).mean(),
        close_location.rolling(5).mean(),
        volume_change,
    ]
    feature_array = np.stack([cross_section_z(frame).to_numpy() for frame in features], axis=-1)
    # A sample indexed by signal close i can be used at close i + lag + horizon.
    log_returns = np.log(opening.shift(-(lag + horizon)) / opening.shift(-lag))
    return feature_array, cross_section_z(log_returns).to_numpy()


class MetaLearner:
    """One linear gradient step within a task, with a learned data transform and start."""

    def __init__(self, width, settings):
        self.settings = settings
        heads = settings["heads"]
        rng = np.random.default_rng(settings["seed"])
        prototypes = rng.normal(size=(heads, width))
        self.prototypes = prototypes / np.linalg.norm(prototypes, axis=1, keepdims=True)
        self.parameters = {
            "initial": np.zeros(width + 1),
            "feature_scale": np.zeros((heads, width)),
            "feature_shift": np.zeros((heads, width)),
            "label_log_scale": np.zeros(heads),
            "label_shift": np.zeros(heads),
        }
        self.first_moments = {name: np.zeros_like(value) for name, value in self.parameters.items()}
        self.second_moments = {name: np.zeros_like(value) for name, value in self.parameters.items()}
        self.steps = 0

    def transform(self, features):
        parameters = self.parameters
        norm = np.linalg.norm(features, axis=1, keepdims=True).clip(min=1e-12)
        cosine = (features / norm) @ self.prototypes.T
        logits = cosine / self.settings["temperature"]
        mixture = np.exp(logits - logits.max(axis=1, keepdims=True))
        mixture /= mixture.sum(axis=1, keepdims=True)
        scaled = features * (1 + mixture @ parameters["feature_scale"])
        adapted = scaled + mixture @ parameters["feature_shift"]
        design = np.column_stack((np.ones(len(features)), adapted))
        label_scale = np.exp(mixture @ parameters["label_log_scale"])
        label_shift = mixture @ parameters["label_shift"]
        return design, label_scale, label_shift, mixture

    def inner_step(self, design, transformed_labels):
        initial = self.parameters["initial"]
        error = design @ initial - transformed_labels
        fitted = initial - self.settings["inner_rate"] * (design.T @ error) / len(error)
        return fitted, error

    def predict(self, support, support_labels, current):
        design, scale, shift, _ = self.transform(support)
        fitted, _ = self.inner_step(design, support_labels * scale + shift)
        design, scale, shift, _ = self.transform(current)
        return (design @ fitted - shift) / scale

    def meta_gradients(self, support, support_labels, query, query_labels):
        support_design, support_scale, support_shift, support_mix = self.transform(support)
        transformed_labels = support_labels * support_scale + support_shift
        fitted, support_error = self.inner_step(support_design, transformed_labels)

        query_design, query_scale, query_shift, query_mix = self.transform(query)
        prediction = (query_design @ fitted - query_shift) / query_scale
        query_error = (prediction - query_labels) / len(query_labels)
        query_mid_grad = query_error / query_scale
        fitted_grad = query_design.T @ query_mid_grad
        query_design_grad = np.outer(query_mid_grad, fitted[1:])

        # Differentiate through the single support gradient step, including its Hessian.
        initial = self.parameters["initial"]
        step = self.settings["inner_rate"] / len(support_labels)
        support_projection = support_design @ fitted_grad
        initial_grad = fitted_grad - step * (support_design.T @ support_projection)
        support_design_grad = -step * (np.outer(support_error, fitted_grad[1:])
                                       + np.outer(support_projection, initial[1:]))
        label_drift = transformed_labels - support_labels
        support_label_grad = (step * support_projection
                              + self.settings["label_penalty"] * label_drift / len(support_labels))
        return {
            "initial": initial_grad,
            "feature_scale": (support_mix.T @ (support_design_grad * support)
                              + query_mix.T @ (query_design_grad * query)),
            "feature_shift": support_mix.T @ support_design_grad + query_mix.T @ query_design_grad,
            "label_log_scale": (support_mix.T @ (support_label_grad * support_labels * support_scale)
                                - query_mix.T @ (query_error * prediction)),
            "label_shift": support_mix.T @ support_label_grad - query_mix.T @ query_mid_grad,
        }

    def update(self, support, support_labels, query, query_labels):
        gradients = self.meta_gradients(support, support_labels, query, query_labels)
        self.steps += 1
        for name, gradient in gradients.items():
            first = self.first_moments[name]
            second = self.second_moments[name]
            first[:] = 0.9 * first + 0.1 * gradient
            second[:] = 0.999 * second + 0.001 * gradient**2
            mean = first / (1 - 0.9**self.steps)
            variance = second / (1 - 0.999**self.steps)
            rate = self.settings["model_rate"] if name == "initial" else self.settings["data_rate"]
            self.parameters[name] -= rate * mean / (np.sqrt(variance) + 1e-8)
        log_scale = self.parameters["label_log_scale"]
        np.clip(log_scale, -1.5, 1.5, out=log_scale)


def model_targets(dates, features, labels, settings, support_sessions):
    model_settings = settings["model"]
    lag = settings["signal_lag_sessions"]
    delay = lag + model_settings["horizon_sessions"]
    query_sessions = model_settings["query_sessions"]
    rebalance = settings["rebalance_sessions"]
    first_fill = dates.searchsorted(settings["evaluation_start"])
    first_signal = first_fill - lag
    # Keep the task phase fixed across support-window sensitivities. A longer
    # window waits for the first scheduled task with enough support history.
    first_update = MAX_FEATURE_SESSIONS + model_settings["support_sessions"] + 2 * delay + query_sessions - 1
    extra_history = max(0, support_sessions - model_settings["support_sessions"])
    first_update += math.ceil(extra_history / query_sessions) * query_sessions
    if first_signal < first_update or first_fill >= len(dates):
        raise ValueError("Insufficient warm-up or evaluation data")

    _, universe_size, width = features.shape
    learner = MetaLearner(width, model_settings)
    top_count = math.ceil(universe_size * settings["top_fraction"])
    fill_targets = {}
    for close_row in range(first_update, len(dates) - lag):
        mature_end = close_row - delay + 1  # exclusive feature-row bound
        if (close_row - first_update) % query_sessions == 0:
            query_start = mature_end - query_sessions
            # At the historical query anchor, even the support labels had to be mature.
            support_end = query_start - delay
            support_rows = slice(support_end - support_sessions, support_end)
            query_rows = slice(query_start, mature_end)
            learner.update(features[support_rows].reshape(-1, width), labels[support_rows].ravel(),
                           features[query_rows].reshape(-1, width), labels[query_rows].ravel())

        if close_row < first_signal or (close_row - first_signal) % rebalance != 0:
            continue
        support = slice(mature_end - support_sessions, mature_end)
        scores = learner.predict(features[support].reshape(-1, width), labels[support].ravel(),
                                 features[close_row])
        if not np.isfinite(scores).all():
            raise ValueError(f"Nonfinite model score at {dates[close_row].date()}")
        selected = np.argsort(-scores, kind="stable")[:top_count]
        weights = np.zeros(universe_size)
        weights[selected] = 1.0 / top_count
        fill_targets[close_row + lag - first_fill] = weights
    return fill_targets


def simulate(opening, closing, targets, settings, cost_multiplier=1.0):
    """Simulate open fills and mark positions at the close, starting with one dollar."""
    commission = settings["commission_bps"] * cost_multiplier / 10_000
    slippage = settings["slippage_bps"] * cost_multiplier / 10_000
    open_prices = opening.to_numpy()
    close_prices = closing.to_numpy()
    positions = np.zeros(open_prices.shape[1])
    cash = previous_value = 1.0
    daily_returns = np.empty(len(opening))
    daily_turnover = np.zeros(len(opening))
    daily_trades = np.zeros(len(opening), dtype=int)

    for row, price in enumerate(open_prices):
        if row in targets:
            opening_value = cash + positions @ price
            desired = targets[row] * opening_value / price
            sells = np.maximum(positions - desired, 0.0)
            buys = np.maximum(desired - positions, 0.0)
            sells[sells * price < opening_value * 1e-12] = 0.0
            buys[buys * price < opening_value * 1e-12] = 0.0

            cash += sells @ price * (1 - slippage) * (1 - commission)
            buy_prices = price * (1 + slippage) * (1 + commission)
            requested = buys @ buy_prices
            if requested > cash:
                buys *= cash / requested
            cash -= buys @ buy_prices
            if cash < -1e-12 * opening_value:
                raise ValueError("Fill would use more cash than is available")
            cash = max(cash, 0.0)  # rounding tolerance only
            positions += buys - sells
            daily_turnover[row] = (buys + sells) @ price / opening_value
            daily_trades[row] = np.count_nonzero(buys) + np.count_nonzero(sells)

        closing_value = cash + positions @ close_prices[row]
        daily_returns[row] = closing_value / previous_value - 1
        previous_value = closing_value

    return pd.DataFrame({"return": daily_returns, "turnover": daily_turnover,
                         "trades": daily_trades}, index=opening.index)


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Every reporting period must include at least two sessions")
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (TRADING_DAYS / len(returns)) - 1),
        "ann_vol": float(volatility * math.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() * math.sqrt(TRADING_DAYS) / volatility) if volatility else None,
        "sharpe_excess": (float(excess.mean() * math.sqrt(TRADING_DAYS) / excess_volatility)
                          if excess_volatility else None),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, oos_start):
    is_rows = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_rows], risk_free),
        "oos": metrics(daily_results.loc[~is_rows], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def run_backtest(raw, symbols, settings):
    universe = settings["universe"]
    evaluation_start = settings["evaluation_start"]
    oos_start = settings["oos_start"]
    lag = settings["signal_lag_sessions"]
    model = settings["model"]
    support = model["support_sessions"]
    horizon = model["horizon_sessions"]
    proxy = settings["risk_free_proxy"]

    is_market = adjusted_market(raw, symbols, settings["data_start"], oos_start)
    is_features, is_labels = make_examples(is_market, universe, lag, horizon)
    is_open = is_market["Open"].loc[evaluation_start:, universe]
    is_close = is_market["Close"].loc[evaluation_start:, universe]
    is_risk_free = is_market["Close"][proxy].pct_change()
    is_dates = is_market["Close"].index
    is_targets = model_targets(is_dates, is_features, is_labels, settings, support)
    is_default = simulate(is_open, is_close, is_targets, settings)

    print("ROBUSTNESS: IS only, fixed default plus prespecified alternatives")
    print(f"  default: {json.dumps(metrics(is_default, is_risk_free), allow_nan=False)}")
    trials = 1
    for window in settings["robustness"]["support_sessions"]:
        targets = model_targets(is_dates, is_features, is_labels, settings, window)
        daily_results = simulate(is_open, is_close, targets, settings)
        print(f"  support_sessions={window}: "
              f"{json.dumps(metrics(daily_results, is_risk_free), allow_nan=False)}")
        trials += 1
    multiplier = settings["robustness"]["cost_multiplier"]
    stress = simulate(is_open, is_close, is_targets, settings, multiplier)
    print(f"  commission_and_slippage_multiplier={multiplier}: "
          f"{json.dumps(metrics(stress, is_risk_free), allow_nan=False)}")
    trials += 1

    market = adjusted_market(raw, symbols, settings["data_start"], settings["end_exclusive"])
    features, labels = make_examples(market, universe, lag, horizon)
    targets = model_targets(market["Close"].index, features, labels, settings, support)
    open_prices = market["Open"].loc[evaluation_start:]
    close_prices = market["Close"].loc[evaluation_start:]
    daily_results = simulate(open_prices[universe], close_prices[universe], targets, settings)
    # Rebuilding the panel and trading through the IS cutoff must give identical IS results.
    pd.testing.assert_frame_equal(daily_results.loc[daily_results.index < oos_start],
                                  is_default, check_exact=True)
    for row, weights in is_targets.items():
        np.testing.assert_array_equal(targets[row], weights)
    benchmark = settings["benchmark"]
    benchmark_daily = simulate(open_prices[[benchmark]], close_prices[[benchmark]],
                               {0: np.ones(1)}, settings)
    risk_free = market["Close"][proxy].pct_change()
    results = {
        "strategy": settings["strategy"],
        "data_range": {"start": close_prices.index[0].date().isoformat(),
                       "end": close_prices.index[-1].date().isoformat()},
        **period_metrics(daily_results, risk_free, oos_start),
        "benchmark": {"symbol": benchmark, **period_metrics(benchmark_daily, risk_free, oos_start)},
    }
    if any(results[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise ValueError("Expected fills in both IS and OOS")
    print("LOOK_AHEAD_SELF_CHECK: signal at close, lagged open fills sized at that open; "
          "price and volume through signal close, labels mature through their exit session; "
          "Yahoo split units and forward ex-date adjustment; IS prefix equals full-run IS")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(results['benchmark'], allow_nan=False)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


def main():
    settings, symbols = load_config()
    raw, fetched_at = fetch_data(symbols, settings["data_start"], settings["end_exclusive"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus forward ex-date total-return factors")
    with threadpool_limits(limits=1, user_api="blas"):
        run_backtest(raw, symbols, settings)


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

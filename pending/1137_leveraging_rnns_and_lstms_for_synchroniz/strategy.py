"""Cross-recurrence diversification research on Indian equities.

Paper: Leveraging RNNs and LSTMs for Synchronization Analysis in the Indian
Stock Market: A Threshold-Based Classification Approach.
Sanjay Sathish, Charu C Sharma (2024).
https://arxiv.org/abs/2409.06728 (arXiv non-exclusive distribution license 1.0).
Data source: Yahoo Finance (https://finance.yahoo.com/), through yfinance.

Read-only implementation references; implementation and fits are original:
https://github.com/SanjaySathish/Cross-Recurrence-Quantification-Analysis
    (no repository license found; reviewed the forecast and evaluation notebooks).
https://github.com/pik-copan/pyunicorn (BSD-3-Clause; cross distances and radii).
https://www.pik-potsdam.de/~donges/pyunicorn/_modules/pyunicorn/timeseries/cross_recurrence_plot.html
    (BSD-3-Clause; CrossRecurrencePlot source documentation).
https://pypi.org/project/PyRQA/ (Apache-2.0; cross-recurrence comparison).
https://github.com/QuantConnect/Research (Apache-2.0; research notebook index).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
import pandas as pd
from scipy.special import expit
import yaml


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo Finance yfinance auto_adjust=True total-return Open and Close"


# --- DATA FETCH (network) ---
def fetch_history(symbols, start, end, required_start):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    request = [symbols, start.isoformat(), end_exclusive.isoformat(), "1d", "auto_adjust=True"]
    key = sha256(json.dumps(request).encode()).hexdigest()[:16]
    snapshot = cache / f"yahoo_daily_{key}.csv"

    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(prefix="yfinance_", dir=cache) as transport_cache:
            yf.set_tz_cache_location(transport_cache)
            quotes = yf.download(
                symbols, start=start.date().isoformat(), end=end_exclusive.date().isoformat(),
                interval="1d", auto_adjust=True, ignore_tz=True, threads=False, timeout=10,
                progress=False, multi_level_index=True,
            )
        check_history(quotes, symbols, required_start, end)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = quotes.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache, suffix=".partial", delete=False) as pending:
            pending.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            pending.write(payload)
        Path(pending.name).replace(snapshot)

    with snapshot.open("rb") as source:
        prefix = b"# fetched_at="
        header = source.readline()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {snapshot.name}.")
        fetched_at = header[len(prefix):].decode("utf-8").strip()
        datetime.fromisoformat(fetched_at)
        quotes = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    check_history(quotes, symbols, required_start, end)
    return quotes, fetched_at


def check_history(quotes, symbols, required_start, end):
    if quotes is None or quotes.empty or not isinstance(quotes.columns, pd.MultiIndex):
        raise RuntimeError("Yahoo Finance returned no daily data.")
    if not {"Open", "Close", "Volume"} <= set(quotes.columns.get_level_values(0)):
        raise RuntimeError("Yahoo Finance daily data is missing price or volume fields.")
    if not quotes.index.is_unique or not quotes.index.is_monotonic_increasing:
        raise ValueError("Expected unique, ascending dates in the daily data.")
    for symbol in symbols:
        close = quotes["Close"].get(symbol, pd.Series(dtype=float))
        positive = close[np.isfinite(close) & close.gt(0)]
        if (
            positive.empty
            or positive.index[0] > required_start + pd.Timedelta(days=7)
            or positive.index[-1] < end - pd.Timedelta(days=7)
        ):
            raise RuntimeError(f"Yahoo Finance returned incomplete sample coverage for {symbol}.")
# --- END DATA FETCH ---


@dataclass
class Market:
    opening: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    usd_inr: pd.Series
    risk_free: pd.Series


def load_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    for key in dates:
        dates[key] = pd.Timestamp(dates[key])
    if not dates["data_start"] < dates["evaluation_start"] < dates["oos_start"] < dates["end"]:
        raise ValueError("Expected data start, evaluation start, OOS start and end in time order.")
    if dates["end"] >= pd.Timestamp.now(tz="UTC").tz_localize(None).normalize():
        raise ValueError("The effective end must precede the current UTC date.")
    names = config["universe"]
    if len(names) != len(set(names)) or any(
        not re.fullmatch(r"[A-Z][A-Z0-9&-]*\.NS", name) for name in names
    ):
        raise ValueError("Use distinct NSE stock tickers.")
    if (config["calendar"], config["usd_inr"], config["risk_free"]) != ("^NSEI", "INR=X", "BIL"):
        raise ValueError("This NSE backtest expects ^NSEI, INR=X and BIL as reference series.")
    execution = config["execution"]
    model = config["model"]
    for name in ("signal_lag_sessions", "rebalance_sessions", "portfolio_size"):
        if type(execution[name]) is not int or execution[name] < 1:
            raise ValueError(f"Expected a positive integer for execution.{name}.")
    if not 2 <= execution["portfolio_size"] <= len(config["universe"]):
        raise ValueError("The portfolio must hold at least two stocks from the configured universe.")
    for name in (
        "feature_window", "embedding", "block", "sequence", "training_sessions",
        "training_stride", "hidden_units", "epochs", "batch_size",
    ):
        if type(model[name]) is not int or model[name] < 1:
            raise ValueError(f"Expected a positive integer for model.{name}.")
    if model["feature_window"] < 2 or model["training_sessions"] <= model["sequence"]:
        raise ValueError("The feature and training windows are too short.")
    for name in ("feature_clip", "learning_rate"):
        if not np.isfinite(model[name]) or model[name] <= 0:
            raise ValueError(f"Expected a positive number for model.{name}.")
    if not 0 < model["recurrence_quantile"] < 1:
        raise ValueError("The recurrence quantile must be strictly between zero and one.")
    return config


def prepare_market(quotes, config):
    names = config["universe"]
    opening = quotes["Open"].where(np.isfinite(quotes["Open"]) & quotes["Open"].gt(0))
    close = quotes["Close"].where(np.isfinite(quotes["Close"]) & quotes["Close"].gt(0))
    sessions = opening.index[opening[[*names, config["calendar"]]].notna().any(axis=1)]
    fx = prior_reference(close[config["usd_inr"]], sessions)
    bil = prior_reference(close[config["risk_free"]], sessions)
    volume = quotes["Volume"][config["universe"]]
    volume = volume.where(np.isfinite(volume) & volume.gt(0))
    return Market(
        opening.loc[sessions, names],
        close.loc[sessions, names],
        volume.loc[sessions],
        fx,
        bil.pct_change(fill_method=None),
    )


def prior_reference(series, sessions):
    # Reference bars may close after the NSE. Use only earlier provider dates.
    previous_dates = sessions - pd.Timedelta(days=1)
    prior = series.dropna().reindex(previous_dates, method="ffill", tolerance=pd.Timedelta(days=7))
    return prior.set_axis(sessions)


def build_states(market, model):
    price_change = np.log(market.close[market.volume.columns]).diff()
    log_volume = np.log(market.volume)
    features = []
    for source in (price_change, log_volume):
        rolling = source.rolling(model["feature_window"])
        deviation = rolling.std(ddof=0)
        normalized = (source - rolling.mean()) / deviation.where(deviation > 0)
        features.append(normalized.clip(-model["feature_clip"], model["feature_clip"]).to_numpy())
    embedded = [
        sliding_window_view(feature, model["embedding"], axis=0) for feature in features
    ]
    first_state = model["embedding"] - 1
    return np.pad(np.concatenate(embedded, axis=2), ((first_state, 0), (0, 0), (0, 0)),
                  constant_values=np.nan)


def block_distances(states, pairs, block):
    """Average trailing diagonal squares of each cross-distance matrix."""
    left, right = states[:, pairs[:, 0]], states[:, pairs[:, 1]]
    mean_distances = np.zeros(left.shape[:2])
    length = len(states)
    for offset in range(block):
        opposite = np.linalg.norm(left[:length - offset] - right[offset:], axis=2)
        if offset:
            opposite += np.linalg.norm(left[offset:] - right[:length - offset], axis=2)
        # Each cross-distance diagonal contributes a rolling sum of its
        # intersection with the trailing square, aligned to the last row.
        width = block - offset
        mean_distances[offset:] += pd.DataFrame(opposite).rolling(width).sum().to_numpy()
    return mean_distances / block**2


class DistanceLSTM:
    """Single-layer, scalar-input LSTM for the next standardized distance."""

    def __init__(self, settings):
        self.rng = np.random.default_rng(settings["seed"])
        width = self.width = settings["hidden_units"]
        kernels = self.rng.normal(0, 1 / np.sqrt(width + 1), (width + 1, 4 * width))
        gate_bias = np.zeros(4 * width, dtype=np.float32)
        gate_bias[width:2 * width] = 1
        readout = self.rng.normal(0, 1 / np.sqrt(width), width)
        self.parameters = [
            kernels.astype(np.float32), gate_bias, readout.astype(np.float32),
            np.zeros(1, dtype=np.float32),
        ]
        self.settings = settings

    def forward(self, sequences, training=False):
        kernels, gate_bias, readout, output_bias = self.parameters
        hidden = np.zeros((len(sequences), self.width), dtype=np.float32)
        memory = np.zeros_like(hidden)
        history = []
        for observation in sequences.T:
            joint = np.column_stack((observation, hidden))
            gates = joint @ kernels + gate_bias
            write, retain, expose, candidate = np.split(gates, 4, axis=1)
            write, retain, expose = expit(write), expit(retain), expit(expose)
            candidate = np.tanh(candidate)
            old_memory = memory
            memory = retain * old_memory + write * candidate
            activated = np.tanh(memory)
            hidden = expose * activated
            if training:
                history.append((joint, old_memory, write, retain, expose, candidate, activated))
        return hidden @ readout + output_bias, hidden, history

    def gradients(self, sequences, labels):
        prediction, hidden, history = self.forward(sequences, training=True)
        kernels, _, readout, _ = self.parameters
        error = (prediction - labels) * (2 / len(labels))
        output_gradient = hidden.T @ error
        hidden_gradient = error[:, None] * readout
        memory_gradient = np.zeros_like(hidden_gradient)
        kernel_gradient = np.zeros_like(kernels)
        bias_gradient = np.zeros_like(self.parameters[1])
        for joint, old_memory, write, retain, expose, candidate, activated in reversed(history):
            memory_gradient += hidden_gradient * expose * (1 - activated**2)
            derivatives = np.concatenate((
                memory_gradient * candidate * write * (1 - write),
                memory_gradient * old_memory * retain * (1 - retain),
                hidden_gradient * activated * expose * (1 - expose),
                memory_gradient * write * (1 - candidate**2),
            ), axis=1)
            kernel_gradient += joint.T @ derivatives
            bias_gradient += derivatives.sum(axis=0)
            hidden_gradient = derivatives @ kernels[1:].T
            memory_gradient *= retain
        return kernel_gradient, bias_gradient, output_gradient, np.array([error.sum()])

    def fit(self, sequences, labels):
        first = [np.zeros_like(parameter) for parameter in self.parameters]
        second = [np.zeros_like(parameter) for parameter in self.parameters]
        step = 0
        batch_size = self.settings["batch_size"]
        for _ in range(self.settings["epochs"]):
            shuffled = self.rng.permutation(len(labels))
            for begin in range(0, len(labels), batch_size):
                selected = shuffled[begin:begin + batch_size]
                gradients = self.gradients(sequences[selected], labels[selected])
                step += 1
                scale = self.settings["learning_rate"] * np.sqrt(1 - 0.999**step) / (1 - 0.9**step)
                for parameter, moment, squared_moment, gradient in zip(
                    self.parameters, first, second, gradients
                ):
                    moment *= 0.9
                    moment += 0.1 * gradient
                    squared_moment *= 0.999
                    squared_moment += 0.001 * gradient**2
                    parameter -= scale * moment / (np.sqrt(squared_moment) + 1e-8)


@dataclass
class Forecasts:
    dates: pd.DatetimeIndex
    predictions: np.ndarray
    fit_distances: dict
    fit_stops: np.ndarray


def forecast_distances(distances, dates, config):
    dates_config, execution, model = config["dates"], config["execution"], config["model"]
    first = dates.searchsorted(dates_config["evaluation_start"])
    cutoff = dates.searchsorted(dates_config["oos_start"])
    lag = execution["signal_lag_sessions"]
    signal_rows = np.arange(first, len(dates) - lag, execution["rebalance_sessions"])
    signal_dates = dates[signal_rows]
    year_starts = pd.to_datetime(signal_dates.year.astype(str) + "-01-01")
    fit_stops = np.minimum(dates.searchsorted(year_starts), cutoff)
    if np.any(fit_stops > signal_rows):
        raise ValueError("A model fit would include observations after its signal.")

    predictions = np.full((len(signal_rows), distances.shape[1]), np.nan)
    fit_distances = {}
    sequence = model["sequence"]
    for stop in np.unique(fit_stops):
        begin = max(0, stop - model["training_sessions"])
        fit_data = distances[begin:stop]
        if len(fit_data) <= sequence or np.any(np.isfinite(fit_data).sum(axis=0) <= sequence):
            raise ValueError(f"Insufficient distance history before {dates[stop].date()}.")
        fit_distances[stop] = fit_data
        center = np.nanmean(fit_data, axis=0)
        deviation = np.nanstd(fit_data, axis=0)
        deviation = np.where(deviation > 0, deviation, 1)
        scaled = ((distances - center) / deviation).astype(np.float32)
        windows = sliding_window_view(scaled, sequence, axis=0)

        label_rows = np.arange(begin + sequence, stop, model["training_stride"])
        inputs = windows[label_rows - sequence]
        labels = scaled[label_rows]
        valid = np.isfinite(inputs).all(axis=2) & np.isfinite(labels)
        if not valid.any():
            raise ValueError("No complete training sequences.")
        estimator = DistanceLSTM(model)
        estimator.fit(inputs[valid], labels[valid])

        signal_group = fit_stops == stop
        signal_inputs = windows[signal_rows[signal_group] - sequence + 1]
        valid = np.isfinite(signal_inputs).all(axis=2)
        predicted = np.full(signal_inputs.shape[:2], np.nan)
        if valid.any():
            predicted[valid] = estimator.forward(signal_inputs[valid])[0]
        predictions[signal_group] = predicted * deviation + center

    return Forecasts(signal_dates, predictions, fit_distances, fit_stops)


def portfolio_signals(forecasts, names, pairs, size, recurrence_quantile):
    baskets = np.array(list(combinations(range(len(names)), size)))
    pair_indexes = {tuple(pair): i for i, pair in enumerate(pairs)}
    edges = np.array([
        [pair_indexes[edge] for edge in combinations(basket, 2)] for basket in baskets
    ])
    thresholds = np.stack([
        np.nanquantile(forecasts.fit_distances[stop], recurrence_quantile, axis=0)
        for stop in sorted(forecasts.fit_distances)
    ])
    margin = forecasts.predictions / thresholds[np.searchsorted(
        sorted(forecasts.fit_distances), forecasts.fit_stops
    )]
    weights = np.zeros((len(forecasts.dates), len(names)))
    for row, scores in zip(weights, margin):
        group_scores = scores[edges]
        eligible = np.flatnonzero(np.isfinite(group_scores).all(axis=1))
        if not len(eligible):
            continue
        available = group_scores[eligible]
        order = np.lexsort((-available.mean(axis=1), (available <= 1).sum(axis=1)))
        row[baskets[eligible[order[0]]]] = 1 / size
    return pd.DataFrame(weights, columns=names, index=forecasts.dates)


def simulate(opening, close, targets, fx, cost_bps, slippage_bps):
    """Execute dated targets at the open and value the resulting positions at the close."""
    cost, slippage = cost_bps / 10_000, slippage_bps / 10_000
    if not (0 <= cost < 1 and 0 <= slippage < 1):
        raise ValueError("Execution frictions must each be between zero and 10,000 bps.")
    cash = 1.0
    positions = np.zeros(opening.shape[1])
    previous_marks = np.zeros_like(positions)
    previous_value = cash / fx.iloc[0]
    results = []
    for open_px, close_px, target, usd_inr in zip(
        opening.to_numpy(), close.to_numpy(), targets.reindex(opening.index).to_numpy(), fx
    ):
        turnover, trades = 0.0, 0
        if np.isfinite(target).all():
            available = np.isfinite(open_px)
            open_marks = np.where(available, open_px, previous_marks)
            open_value = cash + positions @ open_marks
            safe_open = np.where(available, open_px, 1.0)
            desired = open_value * target / safe_open
            delta = np.where(available, desired - positions, 0.0)
            sold = np.where(delta < -1e-12, -delta, 0.0)
            bought = np.where(delta > 1e-12, delta, 0.0)
            cash += (sold @ safe_open) * (1 - slippage) * (1 - cost)
            buy_total = (bought @ safe_open) * (1 + slippage) * (1 + cost)
            if buy_total > cash:
                bought *= cash / buy_total
                buy_total = cash
            cash -= buy_total
            positions += bought - sold
            turnover = ((sold + bought) @ safe_open) / open_value
            trades = int(np.count_nonzero(sold) + np.count_nonzero(bought))
            previous_marks = open_marks

        previous_marks = np.where(np.isfinite(close_px), close_px, previous_marks)
        close_value = (cash + positions @ previous_marks) / usd_inr
        if cash < 0 or np.any(positions < -1e-12) or not np.isfinite(close_value) or close_value <= 0:
            raise RuntimeError("Invalid simulated cash, positions or portfolio value.")
        results.append((close_value / previous_value - 1, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(results, columns=["return", "turnover", "trades"], index=opening.index)


def run_signals(market, signals, config, friction_multiplier=1):
    execution = config["execution"]
    names = signals.columns
    dates = market.close.index
    fill_rows = dates.get_indexer(signals.index) + execution["signal_lag_sessions"]
    if len(fill_rows) and (np.any(fill_rows >= len(dates)) or np.any(dates[fill_rows] <= signals.index)):
        raise ValueError("A simulated fill is outside the sample or precedes its signal.")
    fills = signals.set_axis(dates[fill_rows])
    sample = dates[dates >= config["dates"]["evaluation_start"]]
    fx = market.usd_inr.loc[sample]
    if fx.isna().any():
        raise RuntimeError("Missing prior-date USD/INR reference in the evaluation sample.")
    return simulate(
        market.opening.loc[sample, names], market.close.loc[sample, names], fills, fx,
        execution["cost_bps"] * friction_multiplier, execution["slippage_bps"] * friction_multiplier,
    )


def measure(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2 or risk_free.reindex(returns.index).isna().any():
        raise ValueError("Insufficient returns or missing BIL observations for metrics.")
    curve = np.r_[1.0, np.cumprod(1 + returns.to_numpy())]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess = returns - risk_free.loc[returns.index]
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(curve[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility else None,
        "max_drawdown": float(np.min(curve / np.maximum.accumulate(curve) - 1)),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = load_config()
    dates, model = config["dates"], config["model"]
    symbols = [
        *config["universe"], config["calendar"], config["usd_inr"], config["risk_free"],
    ]
    quotes, fetched_at = fetch_history(symbols, dates["data_start"], dates["end"],
                                       dates["evaluation_start"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    market = prepare_market(quotes, config)
    session_dates = market.close.index
    pairs = np.array(list(combinations(range(len(config["universe"])), 2)))
    cutoff = session_dates.searchsorted(dates["oos_start"])
    is_market = Market(
        market.opening.iloc[:cutoff], market.close.iloc[:cutoff], market.volume.iloc[:cutoff],
        market.usd_inr.iloc[:cutoff], market.risk_free.iloc[:cutoff],
    )
    is_states = build_states(is_market, model)
    robustness = config["robustness"]
    base_block, base_quantile = model["block"], model["recurrence_quantile"]
    alternatives = [
        *((block, base_quantile, 1) for block in robustness["blocks"]),
        *((base_block, quantile, 1) for quantile in robustness["recurrence_quantiles"]),
        (base_block, base_quantile, robustness["friction_multiplier"]),
    ]
    print("ROBUSTNESS (IS only)", flush=True)
    forecast_by_block = {}
    for block, quantile, multiplier in alternatives:
        if block not in forecast_by_block:
            distances = block_distances(is_states, pairs, block)
            forecast_by_block[block] = forecast_distances(distances, is_market.close.index, config)
        signals = portfolio_signals(
            forecast_by_block[block], config["universe"], pairs,
            config["execution"]["portfolio_size"], quantile,
        )
        variant = run_signals(is_market, signals, config, multiplier)
        print(json.dumps({
            "block": block, "recurrence_quantile": quantile, "friction_multiplier": multiplier,
            **measure(variant, is_market.risk_free),
        }, allow_nan=False), flush=True)

    states = build_states(market, model)
    distances = block_distances(states, pairs, base_block)
    forecasts = forecast_distances(distances, session_dates, config)
    signals = portfolio_signals(
        forecasts, config["universe"], pairs, config["execution"]["portfolio_size"], base_quantile
    )
    daily_results = run_signals(market, signals, config)
    benchmark = pd.DataFrame(
        1 / len(config["universe"]), columns=config["universe"], index=signals.index[:1]
    )
    benchmark_results = run_signals(market, benchmark, config)

    before = daily_results.index < dates["oos_start"]
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        "is": measure(daily_results.loc[before], market.risk_free),
        "oos": measure(daily_results.loc[~before], market.risk_free),
        "full": measure(daily_results, market.risk_free),
        "benchmark": {
            "name": config["benchmark"], **measure(benchmark_results, market.risk_free),
        },
    }
    if not all(result[period]["n_trades"] > 0 for period in ("is", "oos", "benchmark")):
        raise RuntimeError("The default strategy or benchmark has no fills in a required period.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: {json.dumps(result[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

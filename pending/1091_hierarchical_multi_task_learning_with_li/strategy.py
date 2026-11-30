"""LiMT-inspired A-share forecasts and liquidity-aware monthly allocation.

Paper: Yang et al. (2026), Hierarchical Multi-Task Learning with Liquidity-Aware
Signals for Stock Forecasting, https://arxiv.org/abs/2609.25617 (CC BY 4.0).
Full text: https://arxiv.org/html/2609.25617v1 (CC BY 4.0).
Author code pointer: https://anonymous.4open.science/r/LiMT-F039
(access unavailable, license unknown).
Research references: https://github.com/SJTU-DMTai/MASTER (MIT),
https://github.com/microsoft/qlib (MIT), https://pypi.org/project/pyqlib/ (MIT).
PLS2: https://scikit-learn.org/stable/modules/cross_decomposition.html and
https://pypi.org/project/scikit-learn/ (BSD-3-Clause). No source code copied.
Data source: https://finance.yahoo.com/ via https://github.com/ranaroussi/yfinance
(Apache-2.0).
"""

import hashlib
import io
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from sklearn.cross_decomposition import PLSRegression
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def download_yahoo(tickers, start, stop, cache):
    import yfinance as yf

    options = {
        "start": start, "end": stop, "interval": "1d", "timeout": 8,
        "auto_adjust": False, "actions": True, "repair": False, "progress": False,
        "threads": False, "group_by": "column",
    }
    with TemporaryDirectory(dir=cache) as session_cache:
        yf.set_tz_cache_location(session_cache)
        raw = yf.download(tickers, **options)
        for ticker in tickers:
            if ("Close", ticker) in raw.columns and raw["Close", ticker].notna().any():
                continue
            retry = yf.download(ticker, **options)
            if ("Close", ticker) not in retry.columns or retry["Close", ticker].isna().all():
                raise RuntimeError(f"No Yahoo Finance daily history for {ticker}")
            raw = pd.concat([raw.drop(columns=ticker, level=1, errors="ignore"), retry], axis=1)
    return raw


def fetch_raw(config):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tickers = [*config["universe"], config["benchmark"], config["risk_free"]]
    start = config["dates"]["data_start"]
    stop = (pd.Timestamp(config["dates"]["end"]) + pd.Timedelta(days=1)).date().isoformat()
    snapshot_key = json.dumps([tickers, start, stop], separators=(",", ":"))
    cache_key = hashlib.sha256(snapshot_key.encode()).hexdigest()[:16]
    path = cache / f"yahoo_daily_{cache_key}.csv"
    if path.exists():
        snapshot = path.read_bytes()
    else:
        raw = download_yahoo(tickers, start, stop, cache)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table. Save its unmodified CSV serialization before processing.
        snapshot = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
        with NamedTemporaryFile(dir=cache, suffix=".tmp", delete=False) as temporary:
            temporary.write(snapshot)
        Path(temporary.name).replace(path)

    header, csv_bytes = snapshot.split(b"\n", 1)
    if not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {path}")
    fetched_at = header.removeprefix(b"# fetched_at=").decode()
    raw = pd.read_csv(
        io.BytesIO(csv_bytes), header=[0, 1], index_col=0,
        parse_dates=True,
    )
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass
class Prices:
    open: pd.DataFrame
    close: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    volume: pd.DataFrame
    split: pd.DataFrame
    overnight: pd.DataFrame
    intraday: pd.DataFrame


def make_prices(raw, symbols, sessions):
    def field(name):
        return raw[name].reindex(index=sessions, columns=symbols)

    volume = field("Volume")
    # Yahoo can carry OHLC forward on a suspension. Zero volume means there
    # was no opening print. The magnitude of fill-day volume is never used.
    open_price = field("Open").where(lambda x: x > 0).mask(volume.eq(0))
    close = field("Close").where(lambda x: x > 0).mask(volume.eq(0))
    distributions = field("Dividends").fillna(0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += field("Capital Gains").fillna(0)
    close_mark = close.combine_first(open_price).ffill()
    previous_close = close_mark.shift()
    open_mark = open_price.combine_first(previous_close)
    overnight = (open_mark + distributions).div(previous_close).fillna(1)
    intraday = close_mark.div(open_mark).fillna(1)
    return Prices(
        open_price, close, field("High").where(close.notna()),
        field("Low").where(close.notna()), volume, field("Stock Splits").fillna(0),
        overnight, intraday,
    )


def cross_section_z(values):
    average = values.mean(axis=1)
    deviation = values.std(axis=1, ddof=0).replace(0, 1)
    return values.sub(average, axis=0).div(deviation, axis=0)


@dataclass
class ForecastInputs:
    features: np.ndarray
    targets: np.ndarray
    mean_log_volume: pd.DataFrame
    volume_shock: pd.DataFrame
    price_range: pd.DataFrame
    capacity: pd.DataFrame


def make_inputs(prices, settings, lag):
    window = settings["lookback"]
    volume_window = settings["volume_lookback"]
    recent_split = prices.split.ne(0).rolling(volume_window + 1, min_periods=1).max()
    split_safe = recent_split.eq(0)
    log_volume = np.log(prices.volume.where((prices.volume > 0) & prices.close.notna()))
    volume_mean = log_volume.rolling(volume_window).mean()
    volume_shock = (log_volume - volume_mean.shift()).where(split_safe)
    price_range = (prices.high - prices.low).div(prices.close)
    daily_return = (prices.overnight * prices.intraday - 1).where(prices.close.notna() & split_safe)
    turnover = (prices.close * prices.volume).where(prices.volume.gt(0))

    # Encode each session's peer information before per-stock time aggregation.
    relatives = [
        cross_section_z(daily_return).clip(-4, 4),
        cross_section_z(price_range).clip(-4, 4),
        cross_section_z(volume_shock).clip(-4, 4),
    ]
    features = []
    min_days = math.ceil(window * 0.75)
    for relative in relatives:
        features.extend([relative, relative.rolling(window, min_periods=min_days).mean()])
    strength = ((daily_return > 0).where(daily_return.notna()).mean(axis=1) - 0.5)
    dispersion = daily_return.std(axis=1, ddof=0)
    dispersion = dispersion.div(dispersion.rolling(window).mean()).clip(0, 3) - 1
    momentum = daily_return.rolling(window, min_periods=min_days).mean()
    volatility = daily_return.rolling(window, min_periods=min_days).std()
    features.extend([
        cross_section_z(momentum).clip(-4, 4),
        cross_section_z(volatility).clip(-4, 4),
        relatives[0].mul(strength.rolling(window).mean(), axis=0),
        relatives[2].mul(dispersion, axis=0),
        cross_section_z(np.log(turnover.rolling(volume_window).mean())).clip(-4, 4),
    ])

    # A label dated t is usable once the open-to-open return has matured at t+lag+1.
    usable_opens = prices.open.notna() & split_safe
    has_entry_and_exit = usable_opens.shift(-lag, fill_value=False) & usable_opens.shift(
        -lag - 1, fill_value=False,
    )
    forward_return = prices.intraday.shift(-lag) * prices.overnight.shift(-lag - 1) - 1
    target_frames = [
        cross_section_z(forward_return.where(has_entry_and_exit)),
        cross_section_z(volume_shock.shift(-lag)),
        cross_section_z(price_range.shift(-lag)),
    ]
    return ForecastInputs(
        np.stack(features, axis=-1),
        np.stack(target_frames, axis=-1),
        volume_mean,
        volume_shock,
        price_range,
        turnover.rolling(volume_window, min_periods=1).mean() * settings["participation"],
    )


def fit_forecaster(inputs, latest_label_session, lag, settings):
    # Exclusive row bound for features whose labels have all matured.
    stop = latest_label_session - lag
    matrix = inputs.features[:stop]
    targets = inputs.targets[:stop]
    valid = np.isfinite(matrix).all(axis=2) & np.isfinite(targets).all(axis=2)
    enough_stocks = valid.sum(axis=1) >= settings["min_cross_section"]
    if np.count_nonzero(enough_stocks) < settings["min_training_sessions"]:
        raise ValueError("Insufficient history for the first model fit")
    valid &= enough_stocks[:, None]
    model = PLSRegression(n_components=settings["components"])
    model.fit(matrix[valid], targets[valid])
    return model


def normalize_preference(values):
    shifted = values - values.min()
    total = shifted.sum()
    if total == 0:
        return np.full(len(values), 1 / len(values))
    return shifted / total


@dataclass
class Rebalance:
    weights: np.ndarray
    max_trade: np.ndarray


def make_schedule(inputs, prices, sessions, config, settings):
    lag = config["signal_lag"]
    first = pd.Timestamp(config["dates"]["evaluation_start"])
    is_end = pd.Timestamp(config["dates"]["is_end"])
    is_last = sessions.searchsorted(is_end, side="right") - 1
    starts = sessions.to_period("M") != sessions.to_series().shift().dt.to_period("M").array
    signals = np.flatnonzero(starts & (sessions >= first))
    schedule = {}
    active_fit = None
    model = None
    fit_count = 0
    for signal in signals:
        fill = signal + lag
        if fill >= len(sessions):
            break
        day = sessions[signal]
        fit_period = day.year if day <= is_end else "frozen"
        if fit_period != active_fit:
            fit_as_of = min(signal, is_last)
            model = fit_forecaster(inputs, fit_as_of, lag, settings)
            active_fit = fit_period
            fit_count += 1
        features = inputs.features[signal]
        log_volume = inputs.mean_log_volume.iloc[signal].to_numpy()
        close = prices.close.iloc[signal].to_numpy()
        eligible = np.isfinite(features).all(axis=1) & np.isfinite(log_volume) & np.isfinite(close)
        candidates = np.flatnonzero(eligible)
        if len(candidates) < settings["min_cross_section"]:
            continue
        predicted = model.predict(features[candidates])
        count = math.ceil(len(candidates) * settings["top_fraction"])
        rank = np.argsort(-predicted[:, 0], kind="stable")[:count]
        picked = candidates[rank]

        shock_today = inputs.volume_shock.iloc[signal]
        range_today = inputs.price_range.iloc[signal]
        predicted_shock = predicted[rank, 1] * shock_today.std(ddof=0) + shock_today.mean()
        predicted_range = predicted[rank, 2] * range_today.std(ddof=0) + range_today.mean()
        predicted_turnover = np.exp(log_volume[picked] + predicted_shock) * close[picked]
        liquidity = normalize_preference(predicted_turnover)
        lower_risk = normalize_preference(-predicted_range)
        weights = np.zeros(len(eligible))
        risk_weight = settings["risk_weight"]
        weights[picked] = (1 - risk_weight) * liquidity + risk_weight * lower_risk
        caps = inputs.capacity.iloc[signal].fillna(0).to_numpy()
        schedule[sessions[fill]] = Rebalance(weights, caps)
    return schedule, fit_count


def execute_at_open(positions, cash, instruction, has_open, friction):
    opening_value = positions.sum() + cash
    wanted = instruction.weights * opening_value - positions
    possible = np.where(has_open, np.clip(wanted, -instruction.max_trade, instruction.max_trade), 0)
    sales = np.minimum(-possible.clip(max=0), positions)
    cash += sales.sum() * (1 - friction)
    buys = possible.clip(min=0)
    buy_cost = buys.sum() * (1 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    remaining_cash = cash - buys.sum() * (1 + friction)
    if remaining_cash < -1e-12 * opening_value:
        raise ArithmeticError("Buys exceeded cash after costs")
    traded = sales + buys
    return positions - sales + buys, max(0.0, remaining_cash), traded / opening_value


def simulate(prices, schedule, config, cost_multiplier=1):
    first = pd.Timestamp(config["dates"]["evaluation_start"])
    dates = prices.open.index[prices.open.index >= first]
    has_open = prices.open.loc[dates].notna().to_numpy()
    overnight = prices.overnight.loc[dates].to_numpy()
    intraday = prices.intraday.loc[dates].to_numpy()
    positions = np.zeros(prices.open.shape[1])
    cash = previous_value = float(config["initial_capital_cny"])
    friction = cost_multiplier * (config["cost_bps"] + config["slippage_bps"]) / 10_000
    daily_results = []
    for row, day in enumerate(dates):
        positions = positions * overnight[row]
        turnover = 0.0
        n_trades = 0
        if day in schedule:
            positions, cash, traded = execute_at_open(
                positions, cash, schedule[day], has_open[row], friction,
            )
            turnover = traded.sum()
            n_trades = int(np.count_nonzero(traded > 0))
        positions *= intraday[row]
        total_value = positions.sum() + cash
        daily_results.append((total_value / previous_value - 1, turnover, n_trades))
        previous_value = total_value
    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "n_trades"])


def risk_free_returns(raw, symbol, sessions):
    adjusted = raw["Adj Close", symbol].dropna()
    # A US close on date t occurs after the China close on t.
    available = adjusted.reindex(adjusted.index.union(sessions)).sort_index().ffill().shift()
    rates = available.reindex(sessions).pct_change(fill_method=None)
    return rates


def metrics(daily_results, risk_free):
    annual = 252
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if returns.empty or excess.isna().any():
        raise ValueError("Missing daily returns or risk-free coverage")
    growth = (1 + returns).cumprod()
    running_peak = growth.cummax().clip(lower=1)
    annual_vol = returns.std(ddof=1) * math.sqrt(annual)
    excess_vol = excess.std(ddof=1) * math.sqrt(annual)
    return {
        "cagr": float(growth.iloc[-1] ** (annual / len(returns)) - 1),
        "ann_vol": float(annual_vol),
        "sharpe": float(annual * returns.mean() / annual_vol) if annual_vol > 0 else None,
        "sharpe_excess": float(annual * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / running_peak - 1).min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(annual * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def evaluate_periods(daily_results, rates, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], rates),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], rates),
        "full": metrics(daily_results, rates),
    }


def run_strategy(raw, config, settings, cost_multiplier=1):
    sessions = raw["Close", config["benchmark"]].dropna().index.sort_values()
    prices = make_prices(raw, config["universe"], sessions)
    inputs = make_inputs(prices, settings, config["signal_lag"])
    schedule, fit_count = make_schedule(inputs, prices, sessions, config, settings)
    if not schedule:
        raise RuntimeError("No usable monthly forecasts")
    return simulate(prices, schedule, config, cost_multiplier), fit_count


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    settings = config["model"]
    if config["signal_lag"] < 1:
        raise ValueError("signal_lag must be at least one session")
    raw, fetched_at = fetch_raw(config)
    raw = raw.sort_index().loc[config["dates"]["data_start"]:config["dates"]["end"]]
    is_end = pd.Timestamp(config["dates"]["is_end"])
    raw_is = raw.loc[:is_end]
    sessions = raw["Close", config["benchmark"]].dropna().index
    rates = risk_free_returns(raw, config["risk_free"], sessions)
    rates_is = risk_free_returns(raw_is, config["risk_free"], sessions[sessions <= is_end])
    robustness = config["robustness"]
    variants = [
        (f"lookback={value}", {**settings, "lookback": value}, 1)
        for value in robustness["lookbacks"]
    ] + [
        (f"risk_weight={value}", {**settings, "risk_weight": value}, 1)
        for value in robustness["risk_weights"]
    ] + [(f"friction_x{robustness['friction_multiplier']}", settings, robustness["friction_multiplier"])]

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC and ex-date distributions; BIL Adj Close", flush=True)
    with threadpool_limits(limits=1):
        official, fit_count = run_strategy(raw, config, settings)
        official_is, _ = run_strategy(raw_is, config, settings)
        pd.testing.assert_frame_equal(official.loc[:is_end], official_is, check_exact=True)
        print(f"LOOK_AHEAD_CHECK: exact IS prefix match; {fit_count} chronological model fits")
        print("ROBUSTNESS (IS only)")
        for name, parameters, cost_multiplier in variants:
            daily_results, _ = run_strategy(raw_is, config, parameters, cost_multiplier)
            print(f"  {name} {json.dumps(metrics(daily_results, rates_is), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")

    first_fill = official.index[official["n_trades"].gt(0)][0]
    benchmark_symbol = config["benchmark"]
    benchmark = make_prices(raw, [benchmark_symbol], sessions)
    benchmark_schedule = {first_fill: Rebalance(np.ones(1), np.full(1, np.inf))}
    benchmark_daily = simulate(benchmark, benchmark_schedule, config)
    official_metrics = evaluate_periods(official, rates, is_end)
    benchmark_metrics = evaluate_periods(benchmark_daily, rates, is_end)
    if official_metrics["is"]["n_trades"] < 1 or official_metrics["oos"]["n_trades"] < 1:
        raise RuntimeError("Both evaluation periods must contain fills")
    for period, values in official_metrics.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    for period, values in benchmark_metrics.items():
        print(f"BENCHMARK {benchmark_symbol} {period.upper()}: {json.dumps(values, allow_nan=False)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **official_metrics,
        "benchmark": {"ticker": benchmark_symbol, **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

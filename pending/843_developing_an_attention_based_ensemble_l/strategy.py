"""Monthly sector allocation using directional change and an attention ensemble.

Paper: Zhenglong Li and Vincent Tam (2024), Developing An Attention-Based
Ensemble Learning Framework for Financial Portfolio Optimisation.
https://arxiv.org/abs/2404.08935 (CC BY-NC-SA 4.0); full text:
https://arxiv.org/html/2404.08935v1
Research references, with independent implementation:
https://github.com/SteamerLee/MASA (Apache-2.0)
https://github.com/SteamerLee/MASA/blob/main/entrance.py (Apache-2.0)
https://github.com/jbn/ZigZag/blob/main/zigzag/core.pyx (BSD-3-Clause)
https://pypi.org/project/zigzag/ (BSD-3-Clause)
Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/
Universe background: public fund filing at
https://www.sec.gov/Archives/edgar/data/1064641/000095012310111115/b82348a1nvcsr.htm
"""

import hashlib
import json
import math
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def load_market_data(config):
    tickers = [*config["universe"], config["benchmark"], config["risk_free_proxy"]]
    start = config["dates"]["download_start"]
    end = (pd.Timestamp(config["dates"]["end"]) + pd.Timedelta(days=1)).date().isoformat()
    cache_key = hashlib.sha256("|".join([start, end, *tickers]).encode()).hexdigest()[:16]
    cache_dir = Path("data_cache")
    cache_path = cache_dir / f"yahoo_daily_{cache_key}.csv"

    if not cache_path.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as request_cache:
            yf.set_tz_cache_location(request_cache)
            raw = yf.download(
                tickers,
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                progress=False,
                threads=False,
                timeout=8,
            )
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned no daily data.")
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                if field not in raw.columns.get_level_values(0):
                    raise RuntimeError(f"Yahoo Finance omitted {field}.")
                missing = raw[field].reindex(columns=tickers).isna().any()
                if missing.any():
                    raise RuntimeError(f"Yahoo Finance returned incomplete {field}: {list(missing[missing].index)}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            temporary_path = Path(request_cache) / "snapshot.csv"
            temporary_path.write_bytes(f"# fetched_at={fetched_at}\n".encode() + csv_bytes)
            temporary_path.replace(cache_path)

    with cache_path.open("rb") as source:
        timestamp = source.readline().decode().strip()
        prefix = "# fetched_at="
        if not timestamp.startswith(prefix):
            raise ValueError(f"Missing snapshot timestamp in {cache_path}.")
        fetched_at = timestamp[len(prefix):]
        datetime.fromisoformat(fetched_at)
        frame = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    return frame, fetched_at


# --- END DATA FETCH ---


def total_return_prices(raw, tickers):
    """Apply each cash distribution at its ex-date open to split-adjusted quotes."""
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Daily bars need unique, chronological session dates.")
    opened = raw["Open"][tickers].to_numpy(dtype=float)
    closed = raw["Close"][tickers].to_numpy(dtype=float)
    distributions = raw["Dividends"][tickers].to_numpy(dtype=float)
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
        distributions = distributions + gains.to_numpy(dtype=float)
    if not np.isfinite(opened).all() or not np.isfinite(closed).all():
        raise ValueError("Incomplete opening or closing prices in the configured universe.")
    if (opened <= 0).any() or (closed <= 0).any():
        raise ValueError("Opening and closing prices must be positive.")
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Invalid cash distribution in the configured universe.")
    scale = np.cumprod(1.0 + distributions / opened, axis=0) / opened[0]
    return opened * scale, closed * scale


def directional_change(log_prices, threshold_bps):
    """Record state, confirmation sign and excursion using only observed closes."""
    threshold = np.log1p(threshold_bps / 10_000.0)
    direction = np.zeros(log_prices.shape[1])
    peak = log_prices[0].copy()
    trough = peak.copy()
    confirmation = peak.copy()
    features = np.empty((*log_prices.shape, 3))

    for day, price in enumerate(log_prices):
        rises = (direction <= 0) & (price - trough >= threshold)
        falls = (direction >= 0) & (peak - price >= threshold)
        event = rises.astype(float) - falls.astype(float)
        changed = rises | falls
        direction = np.where(changed, event, direction)
        confirmation = np.where(changed, price, confirmation)
        peak = np.where(changed, price, np.maximum(peak, price))
        trough = np.where(changed, price, np.minimum(trough, price))
        excursion = np.clip((price - confirmation) / threshold, -4.0, 4.0)
        features[day] = np.column_stack((direction, event, excursion))
    return features


def token_windows(values, observation, token_size):
    windows = np.lib.stride_tricks.sliding_window_view(values, observation, axis=0)
    windows = np.moveaxis(windows, -1, 1)
    return windows.reshape(len(windows), observation // token_size, token_size, *values.shape[1:])


def unit_vectors(values):
    return values / np.maximum(np.linalg.norm(values, axis=-1, keepdims=True), 1e-12)


def pooled_features(tokens, temperature):
    """Apply temporal and peer attention inside each trailing window."""
    normalized = unit_vectors(tokens)
    similarity = np.einsum("dtak,dak->dta", normalized, normalized[:, -1])
    recency = np.sin(np.linspace(0.0, np.pi / 2.0, tokens.shape[1]))
    temporal_weights = np.exp(temperature * similarity) * recency[None, :, None]
    temporal_weights /= temporal_weights.sum(axis=1, keepdims=True)
    pooled = np.einsum("dta,dtak->dak", temporal_weights, tokens)

    paths = tokens - tokens.mean(axis=1, keepdims=True)
    paths = paths.swapaxes(1, 2).reshape(tokens.shape[0], tokens.shape[2], -1)
    paths = unit_vectors(paths)
    peer_similarity = np.einsum("dak,dbk->dab", paths, paths)
    diagonal = np.arange(tokens.shape[2])
    peer_similarity[:, diagonal, diagonal] = -np.inf
    peer_weights = np.exp(temperature * peer_similarity)
    peer_weights /= peer_weights.sum(axis=2, keepdims=True)
    peers = np.einsum("dab,dbk->dak", peer_weights, pooled)
    return np.concatenate((tokens[:, -1], pooled, peers, pooled - peers), axis=2)


def make_features(closed, settings, threshold_scale=1.0):
    """Return one feature array per agent, aligned to the input close dates."""
    observation = settings["observation_sessions"]
    token_size = settings["token_sessions"]
    log_prices = np.log(closed)
    returns = np.diff(log_prices, axis=0, prepend=log_prices[:1])
    return_windows = token_windows(returns, observation, token_size)
    return_scale = 0.02 * math.sqrt(token_size)
    price_tokens = np.stack(
        (return_windows.sum(axis=2), np.sqrt(np.square(return_windows).sum(axis=2))), axis=-1
    ) / return_scale
    groups = [price_tokens]
    for threshold_bps in settings["dc_threshold_bps"]:
        daily = directional_change(log_prices, threshold_bps * threshold_scale)
        windows = token_windows(daily, observation, token_size)
        tokens = windows.mean(axis=2)
        tokens[..., 1] *= math.sqrt(token_size)
        tokens[..., 2] /= 2.0
        groups.append(tokens)

    all_features = []
    for tokens in groups:
        features = pooled_features(tokens, settings["attention_temperature"])
        all_features.append(np.pad(features, ((observation - 1, 0), (0, 0), (0, 0)), constant_values=np.nan))
    return all_features


def training_targets(is_opened, lag, horizon):
    """Targets indexed by signal day, with every outcome ending inside IS."""
    outcomes = is_opened[lag + horizon:] / is_opened[lag:-horizon] - 1.0
    return outcomes - outcomes.mean(axis=1, keepdims=True)


def fit_agents(features, labels, cutoff, config):
    settings = config["model"]
    maturity = config["execution"]["lag_sessions"] + settings["horizon_sessions"]
    last_day = min(cutoff - maturity, len(labels) - 1)
    first_day = last_day - settings["train_sessions"] + 1
    if first_day < settings["observation_sessions"]:
        raise ValueError("Insufficient warm-up for the configured training window.")
    sample_days = np.arange(last_day, first_day - 1, -settings["train_stride_sessions"])[::-1]
    target = labels[sample_days].ravel()
    agents = []
    for feature in features:
        design = feature[sample_days].reshape(-1, feature.shape[-1])
        scaler = StandardScaler()
        design = scaler.fit_transform(design)
        ridge = Ridge(alpha=settings["ridge_alpha"]).fit(design, target)
        svr = SVR(C=settings["svr_c"], epsilon=settings["svr_epsilon"], gamma="scale").fit(design, target)
        agents.append((scaler, ridge, svr))
    return agents


def allocation_schedule(features, labels, fill_days, config, frozen=None):
    lag = config["execution"]["lag_sessions"]
    asset_count = features[0].shape[1]
    selected_count = math.ceil(asset_count * config["execution"]["long_fraction"])
    plan = {}
    for fill_day in fill_days:
        signal_day = fill_day - lag
        if frozen is None or signal_day < frozen[0]:
            agents = fit_agents(features, labels, signal_day, config)
        else:
            agents = frozen[1]

        scores = []
        for feature, (scaler, ridge, svr) in zip(features, agents, strict=True):
            design = scaler.transform(feature[signal_day])
            forecast = (ridge.predict(design) + svr.predict(design)) / 2.0
            scores.append(pd.Series(forecast).rank(method="average", pct=True).to_numpy())
        ensemble = np.mean(scores, axis=0)
        preferred = np.argsort(-ensemble, kind="stable")[:selected_count]
        weights = np.zeros(asset_count)
        weights[preferred] = 1.0 / selected_count
        plan[fill_day] = weights
    return plan


def trade_at_open(positions, cash, prices, weights, friction):
    market_value = positions * prices
    before = market_value.sum() + cash
    desired = before * weights
    change = desired - market_value
    change[np.abs(change) < before * 1e-12] = 0.0
    sales = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sales.sum() * (1.0 - friction)
    buy_charge = buys.sum() * (1.0 + friction)
    if buy_charge > cash:
        buys *= cash / buy_charge
    cash -= buys.sum() * (1.0 + friction)
    if cash < -before * 1e-12:
        raise ArithmeticError("Cash fell below zero after opening fills.")
    # Work in dollars until the last division so a full exit leaves zero units.
    positions = (market_value - sales + buys) / prices
    turnover = (sales.sum() + buys.sum()) / before
    trades = np.count_nonzero(sales) + np.count_nonzero(buys)
    return positions, max(0.0, cash), turnover, trades


def simulate(dates, opened, closed, first, last, plan, friction):
    positions = np.zeros(opened.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, last + 1):
        turnover = trades = 0
        if day in plan:
            positions, cash, turnover, trades = trade_at_open(positions, cash, opened[day], plan[day], friction)
        value = cash + positions @ closed[day]
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=dates[first:last + 1], columns=["return", "turnover", "trades"])


def performance(daily_results, reference_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - reference_returns.loc[daily_results.index].to_numpy()
    curve = np.cumprod(1.0 + returns)
    peaks = np.maximum.accumulate(np.r_[1.0, curve])[1:]
    deviation = np.std(returns, ddof=1)
    excess_deviation = np.std(excess, ddof=1)
    return {
        "cagr": float(curve[-1] ** (252.0 / len(returns)) - 1.0),
        "ann_vol": float(deviation * math.sqrt(252.0)),
        "sharpe": float(returns.mean() / deviation * math.sqrt(252.0)) if deviation > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_deviation * math.sqrt(252.0)) if excess_deviation > 0 else None,
        "max_drawdown": float(np.min(curve / peaks - 1.0)),
        "total_return": float(curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252.0),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_results(daily_results, reference_returns, is_end):
    return {
        "is": performance(daily_results.loc[:is_end], reference_returns),
        "oos": performance(daily_results.loc[daily_results.index > is_end], reference_returns),
        "full": performance(daily_results, reference_returns),
    }


def validate_config(config):
    tickers = [*config["universe"], config["benchmark"], config["risk_free_proxy"]]
    execution = config["execution"]
    settings = config["model"]
    if len(config["universe"]) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Configure distinct strategy, benchmark and reference symbols.")
    if execution["lag_sessions"] < 1 or not 0 < execution["long_fraction"] <= 1:
        raise ValueError("Use at least one session of lag and a positive long fraction up to one.")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative.")
    token_size = settings["token_sessions"]
    observation = settings["observation_sessions"]
    if token_size < 1 or observation < 2 * token_size or observation % token_size:
        raise ValueError("The observation period needs at least two equal-sized tokens.")
    if min(settings["train_sessions"], settings["train_stride_sessions"], settings["horizon_sessions"]) < 1:
        raise ValueError("Training window, stride and target horizon must be positive.")
    if not settings["dc_threshold_bps"] or min(settings["dc_threshold_bps"]) <= 0:
        raise ValueError("Directional-change thresholds must be positive.")
    approaches = config["robustness"]
    scales = approaches["dc_threshold_scales"]
    if len(scales) < 2 or any(s <= 0 or s == 1.0 for s in scales) or len(set(scales)) != len(scales):
        raise ValueError("Provide at least two distinct, positive threshold scales away from one.")
    if approaches["friction_scale"] <= 1:
        raise ValueError("The higher-friction case needs a scale above one.")
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if not 0 < friction * approaches["friction_scale"] < 1:
        raise ValueError("The higher-friction case needs a positive rate below 100%.")
    return tickers, friction


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    tickers, friction = validate_config(config)
    raw, fetched_at = load_market_data(config)
    dates = raw.index
    start_date = pd.Timestamp(config["dates"]["start"])
    is_end_date = pd.Timestamp(config["dates"]["is_end"])
    end_date = pd.Timestamp(config["dates"]["end"])
    first = dates.searchsorted(start_date)
    cutoff = dates.searchsorted(is_end_date, side="right") - 1
    last = dates.searchsorted(end_date, side="right") - 1
    if not 1 <= first < cutoff < last - 1 or dates[last] < end_date - pd.Timedelta(days=7):
        raise ValueError("Need complete, nonempty IS and OOS date ranges with earlier warm-up data.")

    opened, closed = total_return_prices(raw.iloc[:last + 1], tickers)
    dates = dates[:last + 1]
    asset_count = len(config["universe"])
    reference_end = closed[first:, -1]
    reference_start = np.r_[opened[first, -1], closed[first:-1, -1]]
    reference_returns = pd.Series(reference_end / reference_start - 1.0, index=dates[first:])
    months = dates.to_period("M")
    first_of_month = np.flatnonzero(months[1:] != months[:-1]) + 1
    is_fills = first_of_month[(first_of_month >= first) & (first_of_month <= cutoff)]
    oos_fills = first_of_month[first_of_month > cutoff]
    if len(is_fills) == 0 or len(oos_fills) == 0:
        raise ValueError("Both IS and OOS need a scheduled monthly rebalance.")
    asset_opened = opened[:, :asset_count]
    asset_closed = closed[:, :asset_count]
    settings = config["model"]
    is_opened = asset_opened[:cutoff + 1]
    is_closed = asset_closed[:cutoff + 1]
    lag = config["execution"]["lag_sessions"]
    if lag > is_fills[0]:
        raise ValueError("The first signal needs earlier warm-up data for the configured lag.")
    labels = training_targets(is_opened, lag, settings["horizon_sessions"])

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus ex-date opening reinvestment of cash distributions")

    with threadpool_limits(limits=1):
        is_features = make_features(is_closed, settings)
        is_plan = allocation_schedule(is_features, labels, is_fills, config)
        frozen_agents = fit_agents(is_features, labels, cutoff, config)

        print("ROBUSTNESS (IS only)")
        trials = 1
        for scale in config["robustness"]["dc_threshold_scales"]:
            alternate_features = make_features(is_closed, settings, threshold_scale=scale)
            alternate_plan = allocation_schedule(alternate_features, labels, is_fills, config)
            alternate = simulate(dates, is_opened, is_closed, first, cutoff, alternate_plan, friction)
            print(f"DC thresholds x{scale:g}: {json.dumps(performance(alternate, reference_returns))}")
            trials += 1
        friction_scale = config["robustness"]["friction_scale"]
        higher_cost = simulate(dates, is_opened, is_closed, first, cutoff, is_plan, friction * friction_scale)
        print(f"Costs and slippage x{friction_scale:g}: {json.dumps(performance(higher_cost, reference_returns))}")
        trials += 1

        full_features = make_features(asset_closed, settings)
        oos_plan = allocation_schedule(full_features, labels, oos_fills, config, frozen=(cutoff, frozen_agents))

    daily_results = simulate(dates, asset_opened, asset_closed, first, last, is_plan | oos_plan, friction)
    benchmark = simulate(
        dates, opened[:, -2:-1], closed[:, -2:-1], first, last, {first: np.ones(1)}, friction
    )
    results = period_results(daily_results, reference_returns, dates[cutoff])
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official strategy must have simulated fills in both IS and OOS.")
    benchmark_results = period_results(benchmark, reference_returns, dates[cutoff])
    summary = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[first].date().isoformat(), "end": dates[last].date().isoformat()},
        **results,
        "benchmark": benchmark_results["full"],
    }
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {period.upper()}: {json.dumps(benchmark_results[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(summary, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

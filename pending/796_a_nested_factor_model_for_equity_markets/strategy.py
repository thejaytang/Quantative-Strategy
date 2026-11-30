#!/usr/bin/env python3
"""C327 research backtest using a sector-based common volatility proxy.

Nested factor model: https://arxiv.org/abs/2505.02678
Rough variance predictor: https://arxiv.org/abs/1410.3394
Research references, with independently written code:
https://github.com/fbourgey/RoughVolatilityWorkshop2024/blob/main/QM2024_1_Econometrics.ipynb (GPL-3.0)
https://github.com/Michaellumor/roughvollab/blob/main/layer1c_roughness_audit.py (MIT)
https://pypi.org/project/hurst-estimators/
"""

import gzip
import hashlib
import json
import signal
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.special import betainc, gamma


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
OHLC = ("Open", "High", "Low", "Close")


def validate_prices(prices, columns, first, last):
    prices = prices.reindex(columns=columns).sort_index()
    if prices.empty or not prices.index.is_unique:
        raise ValueError("Missing or duplicate Yahoo Finance session dates")
    if not (first <= prices.index[0] <= first + pd.Timedelta(days=7)):
        raise ValueError(f"Yahoo Finance data starts outside the requested range: {prices.index[0]}")
    if not (last - pd.Timedelta(days=7) <= prices.index[-1] <= last):
        raise ValueError(f"Yahoo Finance data ends outside the requested range: {prices.index[-1]}")
    values = prices.to_numpy(dtype=float)
    bad = ~(np.isfinite(values) & (values > 0))
    if bad.any():
        row, col = np.argwhere(bad)[0]
        raise ValueError(f"Missing or invalid {columns[col]} bar on {prices.index[row].date()}")
    if (prices["High"] < prices["Low"]).any().any():
        raise ValueError("Yahoo Finance returned a session high below its low")
    return prices


def load_prices(config):
    tickers = [config["market"], *config["universe"], config["risk_free_proxy"]]
    columns = pd.MultiIndex.from_product([OHLC, tickers], names=["Price", "Ticker"])
    first, last = pd.Timestamp(config["warmup_start"]), pd.Timestamp(config["end"])
    key = json.dumps(["yfinance-adjusted-daily-v1", tickers, str(first), str(last)])
    cache_path = CACHE_DIR / f"yfinance-{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv.gz"
    CACHE_DIR.mkdir(exist_ok=True)
    if cache_path.is_file():
        try:
            with gzip.open(cache_path, "rt", encoding="utf-8") as cached:
                fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
                prices = pd.read_csv(cached, index_col=0, header=[0, 1], parse_dates=[0])
            return validate_prices(prices, columns, first, last), fetched_at
        except (OSError, EOFError, TypeError, ValueError) as exc:
            print(f"CACHE_REFRESH: {exc}", flush=True)

    # Keep yfinance's transient HTTP and timezone caches within the strategy directory.
    with tempfile.TemporaryDirectory(dir=CACHE_DIR, prefix=".yf-") as transient_cache:
        yf.set_tz_cache_location(transient_cache)
        for attempt in range(3):
            try:
                prices = yf.download(
                    tickers, start=first.date().isoformat(),
                    end=(last + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=True, ignore_tz=True, threads=4,
                    progress=False, timeout=12,
                )
                if prices is None:
                    raise ValueError("Yahoo Finance returned no data")
                prices = validate_prices(prices, columns, first, last)
                break
            except (ValueError, OSError) as exc:
                if attempt == 2:
                    raise RuntimeError(f"Could not download the full Yahoo Finance panel: {exc}") from exc
                print(f"DATA_RETRY: {exc}", flush=True)
                time.sleep(2 ** (attempt + 1))

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with tempfile.NamedTemporaryFile(dir=CACHE_DIR, suffix=".tmp", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as cached:
            cached.write(fetched_at + "\n")
            prices.to_csv(cached)
        temp_path.replace(cache_path)
    finally:
        temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def forecast_variance(variance, model, horizons):
    """Estimate the second-order scaling law and discretize the fractional kernel."""
    log_variance = np.log(np.maximum(variance, 1e-12))
    lags = model["structure_lags"]
    log_lags = np.log(lags)
    moments = [np.mean(np.square(log_variance[lag:] - log_variance[:-lag])) for lag in lags]
    log_moments = np.log(np.maximum(moments, 1e-12))
    raw_hurst = np.polyfit(log_lags, log_moments, 1)[0] / 2.0
    prior_weight = model["hurst_prior_weight"]
    hurst = (1.0 - prior_weight) * raw_hurst + prior_weight * model["hurst_prior"]
    hurst = np.clip(hurst, *model["hurst_bounds"])
    increment_scale = np.exp(np.mean(log_moments - 2.0 * hurst * log_lags))

    # Integrate over each lag bin with z = age / (age + horizon).
    ages = np.arange(log_variance.size + 1, dtype=float)
    z = ages / (ages + horizons[:, None])
    cumulative_mass = betainc(0.5 - hurst, 0.5 + hurst, z)
    weights = np.diff(cumulative_mass, axis=1) / cumulative_mass[:, -1, None]
    expected_log_variance = weights @ log_variance[::-1]
    variance_factor = gamma(1.5 - hurst) / (gamma(0.5 + hurst) * gamma(2.0 - 2.0 * hurst))
    forecast = np.exp(expected_log_variance + 0.5 * variance_factor * increment_scale * horizons ** (2.0 * hurst))
    return float(np.mean(forecast))


def make_targets(prices, config):
    model = config["model"]
    lookback = model["lookback_sessions"]
    signal_lag = config["signal_lag_sessions"]
    lags = model["structure_lags"]
    if signal_lag < 1 or model["forecast_sessions"] < 1:
        raise ValueError("The signal lag and forecast horizon must be positive")
    if len(set(lags)) < 2 or min(lags) < 1 or max(lags) >= lookback:
        raise ValueError("The structure function needs distinct positive lags shorter than the lookback")
    lower, upper = model["hurst_bounds"]
    proportions = [model["sector_weight"], model["hurst_prior_weight"]]
    if not 0.0 < lower < upper < 0.5 or not all(0.0 <= p <= 1.0 for p in proportions):
        raise ValueError("Hurst bounds or model weights are outside the supported range")
    if model["target_annual_vol"] <= 0:
        raise ValueError("The target annual volatility must be positive")

    days = prices.index[prices.index >= pd.Timestamp(config["start"])]
    if days.empty:
        raise ValueError("No simulation dates after the warmup")
    weeks = days.to_period("W-SUN")
    fills = days[~weeks.duplicated()]
    signal_rows = prices.index.get_indexer(fills) - signal_lag
    if signal_rows[0] < lookback:  # Row zero lacks a previous close.
        raise ValueError("Insufficient warmup for the configured signal lookback and lag")
    horizons = np.arange(signal_lag, signal_lag + model["forecast_sessions"], dtype=float)

    market = config["market"]
    sectors = config["universe"]
    close = prices["Close"]
    log_returns = np.log(close / close.shift())
    market_returns = log_returns[market].to_numpy()
    sector_returns = log_returns[sectors].to_numpy()
    gap_variance = np.square(np.log(prices["Open"][market] / close[market].shift())).to_numpy()
    log_range = np.log(prices["High"] / prices["Low"])
    log_session = np.log(close / prices["Open"])
    gk = (0.5 * log_range.pow(2) - (2.0 * np.log(2.0) - 1.0) * log_session.pow(2)).clip(lower=0.0)
    market_gk = gk[market].to_numpy()
    sector_gk = gk[sectors].to_numpy()

    weights = []
    sector_weight = model["sector_weight"]
    for row in signal_rows:
        window = slice(row - lookback + 1, row + 1)
        variance = market_gk[window] + gap_variance[window]
        if sector_weight:
            market_window = market_returns[window]
            centered = market_window - market_window.mean()
            market_sum_squares = centered @ centered
            if market_sum_squares <= 0:
                raise ValueError(f"No market return variation through {prices.index[row].date()}")
            beta_squared = np.square(centered @ sector_returns[window] / market_sum_squares)
            normalization = beta_squared @ beta_squared
            if normalization <= 0:
                raise ValueError(f"No sector exposure to the market through {prices.index[row].date()}")
            sector_proxy = sector_gk[window] @ beta_squared / normalization
            variance += sector_weight * (sector_proxy - market_gk[window])
        annual_vol = np.sqrt(SESSIONS_PER_YEAR * forecast_variance(variance, model, horizons))
        weights.append(min(1.0, model["target_annual_vol"] / annual_vol))

    return pd.DataFrame({"signal_date": prices.index[signal_rows], "weight": weights}, index=fills)


def simulate(prices, targets, config):
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    friction = (cost_bps + slippage_bps) / 10_000.0
    if min(cost_bps, slippage_bps) < 0 or friction >= 1:
        raise ValueError("Costs and slippage must be nonnegative and total less than 100%")
    market = config["market"]
    opens, closes = prices["Open"][market], prices["Close"][market]
    dates = closes.index[closes.index >= pd.Timestamp(config["start"])]
    gaps = (opens / closes.shift()).loc[dates].to_numpy()
    sessions = (closes / opens).loc[dates].to_numpy()
    weights = targets.reindex(dates).to_numpy()
    cash, equity_value = 1.0, 0.0
    rows = []
    for gap, session, weight in zip(gaps, sessions, weights, strict=True):
        previous_total = cash + equity_value
        equity_value *= gap
        opening_total = cash + equity_value
        trade_value = 0.0
        if np.isfinite(weight):
            # Solve for a post-fee weight at the open, before applying the session return.
            difference = weight * opening_total - equity_value
            if difference > 1e-12 * opening_total:
                trade_value = min(difference / (1 + weight * friction), cash / (1 + friction))
                cash -= trade_value * (1 + friction)
            elif difference < -1e-12 * opening_total:
                trade_value = max(difference / (1 - weight * friction), -equity_value)
                cash -= trade_value * (1 - friction)
            equity_value += trade_value
            if cash < -1e-12 * opening_total or equity_value < -1e-12 * opening_total:
                raise RuntimeError("An opening fill exceeded available cash or position size")
            cash = max(cash, 0.0)
        equity_value *= session
        daily_return = (cash + equity_value) / previous_total - 1.0
        rows.append((daily_return, abs(trade_value) / opening_total, int(trade_value != 0.0)))

    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bil_returns):
    returns = daily_results["return"]
    excess_returns = returns - bil_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess_returns).all():
        raise ValueError("At least two sessions with BIL returns are needed for period metrics")
    annualizer = SESSIONS_PER_YEAR / len(returns)
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    daily_vol, daily_excess_vol = returns.std(), excess_returns.std()
    return {
        "cagr": float(growth[-1] ** annualizer - 1.0),
        "ann_vol": float(daily_vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / daily_vol * np.sqrt(SESSIONS_PER_YEAR)) if daily_vol > 0 else None,
        "sharpe_excess": (
            float(excess_returns.mean() / daily_excess_vol * np.sqrt(SESSIONS_PER_YEAR))
            if daily_excess_vol > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def check_for_lookahead(prices, config, targets, daily_results, is_prices):
    gaps = prices.index.get_indexer(targets.index) - prices.index.get_indexer(targets["signal_date"])
    if not np.all(gaps == config["signal_lag_sessions"]):
        raise RuntimeError("Signal and opening fill do not respect the configured lag")

    is_targets = make_targets(is_prices, config)
    end = is_prices.index[-1]
    pd.testing.assert_frame_equal(is_targets, targets.loc[:end])
    pd.testing.assert_frame_equal(simulate(is_prices, is_targets["weight"], config), daily_results.loc[:end])

    # A later adjustment scales each ticker's earlier OHLC by a common constant.
    factors = np.linspace(0.5, 0.9, len(prices.columns.get_level_values("Ticker").unique()))
    scales = np.tile(factors, len(OHLC))
    rescaled = is_prices * scales
    rescaled_targets = make_targets(rescaled, config)
    pd.testing.assert_frame_equal(is_targets, rescaled_targets, rtol=1e-10, atol=1e-12)
    pd.testing.assert_frame_equal(
        daily_results.loc[:end], simulate(rescaled, rescaled_targets["weight"], config),
        rtol=1e-10, atol=1e-12,
    )

    traded_in_is = daily_results.loc[:end, "n_trades"].astype(bool)
    fill = traded_in_is.index[traded_in_is][-1]
    changed = is_prices.loc[:fill].copy()
    for field, factor in [("High", 1.25), ("Low", 0.8), ("Close", 1.15)]:
        changed.loc[fill, field] *= factor
    changed_targets = make_targets(changed, config)
    pd.testing.assert_frame_equal(is_targets.loc[:fill], changed_targets)
    changed_daily = simulate(changed, changed_targets["weight"], config)
    pd.testing.assert_series_equal(
        daily_results.loc[fill, ["turnover", "n_trades"]],
        changed_daily.loc[fill, ["turnover", "n_trades"]],
    )


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    if not (pd.Timestamp(config["warmup_start"]) < pd.Timestamp(config["start"])
            <= pd.Timestamp(config["is_end"]) < pd.Timestamp(config["end"])):
        raise ValueError("Expected warmup_start < start <= is_end < end")

    prices, fetched_at = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC; price ratios and fractional exposure")
    cutoff = pd.Timestamp(config["is_end"])
    is_prices = prices.loc[:cutoff]
    bil_returns = prices["Close"][config["risk_free_proxy"]].pct_change(fill_method=None)

    print("ROBUSTNESS: in-sample only")
    trials = 0
    for name, overrides in config["robustness_is"].items():
        variant = config | overrides | {"model": config["model"] | overrides.get("model", {})}
        weights = make_targets(is_prices, variant)["weight"]
        daily = simulate(is_prices, weights, variant)
        print(f"ROBUSTNESS {name}: {json.dumps(metrics(daily, bil_returns.loc[:cutoff]), allow_nan=False)}")
        trials += 1

    targets = make_targets(prices, config)
    daily_results = simulate(prices, targets["weight"], config)
    trials += 1
    is_daily = daily_results.loc[:cutoff]
    oos_daily = daily_results.loc[daily_results.index > cutoff]
    benchmark_weights = pd.Series(1.0, index=daily_results.index[:1])
    benchmark = simulate(prices, benchmark_weights, config)

    check_for_lookahead(prices, config, targets, daily_results, is_prices)
    periods = {
        "is": metrics(is_daily, bil_returns),
        "oos": metrics(oos_daily, bil_returns),
        "full": metrics(daily_results, bil_returns),
        "benchmark": metrics(benchmark, bil_returns),
    }
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("The default strategy must have opening trades in both sample periods")
    date_range = {
        "start": daily_results.index[0].date().isoformat(),
        "end": daily_results.index[-1].date().isoformat(),
        "warmup_start": prices.index[0].date().isoformat(),
        "is_end": is_daily.index[-1].date().isoformat(),
        "oos_start": oos_daily.index[0].date().isoformat(),
    }

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOKAHEAD_CHECK: configured session lag and opening-only fill; OHLC after its close; "
          "BIL used for reporting only; adjusted-price scale and IS prefix checks passed.")
    print("已回测 | 待审查")
    labels = {"is": "IS", "oos": "OOS", "full": "FULL", "benchmark": f"BENCHMARK {config['market']}"}
    for name, result in periods.items():
        print(f"{labels[name]}: {json.dumps(result, allow_nan=False)}")
    output = {"strategy": config["strategy"], "data_range": date_range, **periods}
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

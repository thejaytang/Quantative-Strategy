"""C296 research backtest for an H0 persistence-based equity risk overlay.

Paper: Amit Kumar Jha (2023), https://arxiv.org/abs/2310.14604
Author code (README declares MIT):
    https://github.com/AIM-IT4/Topological-Risk-Measure-for-Equities
Related notebook (AGPL-3.0): https://github.com/giotto-ai/stock-market-crashes
Other related work reviewed:
    https://github.com/khshalnuaimi/tda-market-crashes
    https://pypi.org/project/tda-finance-mapper/
    https://pypi.org/project/ripser/
    https://pypi.org/project/giotto-tda/
The author repository describes the finite H0 death scales. The related
notebook illustrates successive point-cloud comparisons. No code was copied.
"""

from datetime import UTC, datetime
import json
from math import ceil
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
TRADING_DAYS = 252
PROFILE_QUANTILES = np.linspace(0.05, 0.95, 19)


def load_config():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    for field in ("data_start", "start", "oos_start", "end"):
        cfg[field] = pd.Timestamp(cfg[field])
    if not cfg["data_start"] < cfg["start"] < cfg["oos_start"] <= cfg["end"]:
        raise ValueError("Dates must satisfy data_start < start < oos_start <= end.")
    if cfg["execution_lag_sessions"] < 1 or cfg["initial_capital"] <= 0:
        raise ValueError("Use a positive signal lag and initial capital.")
    symbols = [*cfg["universe"], cfg["risk_free_ticker"]]
    if len(cfg["universe"]) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Use distinct equity tickers and a separate risk-free ticker.")
    return cfg


def check_quotes(quotes, config, symbols):
    required = [f"{field}_{symbol}" for field in ("Open", "Close", "Payout") for symbol in symbols]
    quotes = quotes[required].sort_index()
    if quotes.empty or quotes.index.has_duplicates or quotes.index.hasnans:
        raise ValueError("Yahoo observations are empty or have invalid dates.")
    start, end = config["data_start"], config["end"]
    if not start <= quotes.index[0] <= start + pd.Timedelta(days=7):
        raise ValueError(f"Yahoo history did not cover the start date {start.date()}.")
    if not end - pd.Timedelta(days=7) <= quotes.index[-1] <= end:
        raise ValueError(f"Yahoo history did not cover the end date {end.date()}.")
    invalid = ~np.isfinite(quotes.to_numpy())
    if invalid.any():
        row, col = np.argwhere(invalid)[0]
        raise ValueError(f"Missing {quotes.columns[col]} on {quotes.index[row].date()}.")
    if (quotes.iloc[:, : 2 * len(symbols)] <= 0).any().any():
        raise ValueError("Yahoo returned a nonpositive opening or closing quote.")
    return quotes


def fetch_quotes(config):
    symbols = [*config["universe"], config["risk_free_ticker"]]
    start = config["data_start"].date()
    end = config["end"].date()
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"yfinance_ohlc_actions_v1_{'_'.join(symbols)}_{start}_{end}.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as cached:
            fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
            quotes = pd.read_csv(cached, index_col="Date", parse_dates=["Date"])
        return check_quotes(quotes, config, symbols), fetched_at

    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as client_cache:
        yf.set_tz_cache_location(client_cache)
        for attempt in range(3):
            try:
                raw = yf.download(
                    symbols, start=start.isoformat(),
                    end=(config["end"] + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", group_by="ticker", auto_adjust=False, actions=True,
                    ignore_tz=True, threads=False, progress=False, timeout=12,
                )
                columns = {}
                for symbol in symbols:
                    ticker = raw[symbol]
                    columns[f"Open_{symbol}"] = ticker["Open"]
                    columns[f"Close_{symbol}"] = ticker["Close"]
                    columns[f"Payout_{symbol}"] = ticker["Dividends"] + ticker.get("Capital Gains", 0.0)
                quotes = check_quotes(pd.DataFrame(columns), config, symbols)
                break
            except (KeyError, OSError, ValueError) as exc:
                if attempt == 2:
                    raise RuntimeError(f"Could not obtain complete daily Yahoo data: {exc}") from exc
                time.sleep(2 ** attempt)

    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(f"{fetched_at}\n")
            quotes.to_csv(temporary, index_label="Date")
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return quotes, fetched_at


def total_return_prices(quotes, symbols):
    opening, closing, payout = [
        quotes[[f"{field}_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)
        for field in ("Open", "Close", "Payout")
    ]
    # Yahoo's OHLC is already on a common split basis. The ex-date multiplier
    # uses only the preceding close and the distribution effective at this open.
    ex_date_multiplier = (1.0 - payout.div(closing.shift())).iloc[1:]
    if (ex_date_multiplier <= 0).any().any() or (payout < 0).any().any():
        raise ValueError("Cash distribution is incompatible with the split-adjusted price basis.")
    factor = (1.0 / ex_date_multiplier).cumprod()
    factor = factor.reindex(closing.index, fill_value=1.0)
    return opening * factor, closing * factor


def persistence_profile(points):
    # Single-linkage merge distances are the finite Vietoris–Rips H0 death
    # scales. Coincident points have zero-length bars and are omitted.
    unique = np.unique(points, axis=0)
    deaths = linkage(unique, method="single")[:, 2] if len(unique) > 1 else np.zeros(1)
    return np.quantile(deaths, PROFILE_QUANTILES)


def regime_features(returns, cloud_sessions, es_tail):
    if cloud_sessions < 20 or cloud_sessions % 2 or not 0 < es_tail < 1:
        raise ValueError("Use two equal rolling windows and an expected-shortfall tail in (0, 1).")
    values = returns.to_numpy()
    basket = values.mean(axis=1)
    half = cloud_sessions // 2
    tail_days = ceil(half * es_tail)
    profiles = np.full((len(values), len(PROFILE_QUANTILES)), np.nan)
    es = np.full(len(values), np.nan)
    for idx in range(half - 1, len(values)):
        window = slice(idx + 1 - half, idx + 1)
        profiles[idx] = persistence_profile(values[window])
        es[idx] = -np.partition(basket[window], tail_days - 1)[:tail_days].mean()

    distances = np.linalg.norm(profiles[half:] - profiles[:-half], axis=1) / np.sqrt(len(PROFILE_QUANTILES))
    return pd.DataFrame(
        {"h0": distances, "expected_shortfall": es[half:] - es[:-half]},
        index=returns.index[half:],
    )


def close_exposure(features, config):
    history = config["threshold_history_sessions"]
    quantile = config["trigger_quantile"]
    reduced_weight = config["stress_equity_weight"]
    if history < 2 or not 0 < quantile < 1 or not 0 <= reduced_weight < 1:
        raise ValueError("Invalid threshold calibration or stress allocation.")
    score = features[config.get("score", "h0")]
    threshold = score.shift(1).rolling(history, min_periods=history).quantile(quantile)
    in_stress = (score > threshold) & (features["expected_shortfall"] > 0)
    return pd.Series(np.where(in_stress, reduced_weight, 1.0), index=features.index).where(
        threshold.notna() & score.notna()
    )


def opening_targets(exposure, dates, config):
    months = dates.to_period("M")
    monthly_open = np.r_[True, months[1:] != months[:-1]]
    target_dates = dates[monthly_open]
    return exposure.shift(config["execution_lag_sessions"]).reindex(target_dates)


def rebalance(positions, cash, prices, exposure, friction):
    opening_value = cash + float(positions @ prices)
    target_notional = opening_value * exposure / len(positions)
    order_sizes = target_notional / prices - positions
    sales = np.minimum(order_sizes, 0.0)
    sale_value = float(-sales @ prices)
    cash += sale_value * (1.0 - friction)
    buys = np.maximum(order_sizes, 0.0)
    buy_cost = float(buys @ prices) * (1.0 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    buy_value = float(buys @ prices)
    cash -= buy_value * (1.0 + friction)
    if cash < -1e-10 * opening_value:
        raise ArithmeticError("Rebalance produced a cash deficit.")
    fills = int(np.count_nonzero(np.abs(sales + buys) * prices > 1e-10 * opening_value))
    return positions + sales + buys, max(0.0, cash), (sale_value + buy_value) / opening_value, fills


def simulate(opening, closing, targets, config):
    commission = config["commission_bps"]
    slippage = config["slippage_bps"]
    friction = (commission + slippage) / 10_000
    if min(commission, slippage) < 0 or friction >= 1.0:
        raise ValueError("Commission and slippage must define a nonnegative friction below 100%.")
    dates = opening.index[opening.index >= config["start"]]
    first = dates[0]
    opening_exposure = targets.reindex(dates).to_numpy()
    open_prices = opening.loc[first:].to_numpy()
    close_prices = closing.loc[first:].to_numpy()
    positions = np.zeros(open_prices.shape[1])
    cash = last_value = float(config["initial_capital"])
    output = []
    for idx, (at_open, at_close, exposure) in enumerate(zip(open_prices, close_prices, opening_exposure)):
        turnover = 0.0
        fills = 0
        if np.isfinite(exposure):
            positions, cash, turnover, fills = rebalance(positions, cash, at_open, exposure, friction)
        elif idx == 0:
            raise ValueError("Warm-up data is insufficient for the first strategy fill.")
        end_value = cash + float(positions @ at_close)
        output.append((end_value / last_value - 1.0, turnover, fills, cash, exposure))
        last_value = end_value
    return pd.DataFrame(output, index=dates, columns=["return", "turnover", "fills", "cash", "target"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two trading days.")
    cumulative = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    vol = float(returns.std(ddof=1)) * np.sqrt(TRADING_DAYS)
    excess = returns - risk_free.loc[returns.index]
    excess_vol = float(excess.std(ddof=1)) * np.sqrt(TRADING_DAYS)
    return {
        "cagr": float(cumulative[-1] ** (TRADING_DAYS / len(returns)) - 1.0),
        "ann_vol": float(vol),
        "sharpe": float(returns.mean() * TRADING_DAYS / vol) if vol else None,
        "sharpe_excess": float(excess.mean() * TRADING_DAYS / excess_vol) if excess_vol else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["fills"].sum()),
    }


def period_metrics(daily_results, risk_free, split):
    in_sample = daily_results.index < split
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def run():
    cfg = load_config()
    quotes, fetched_at = fetch_quotes(cfg)
    universe, rf_symbol = cfg["universe"], cfg["risk_free_ticker"]
    opening, closing = total_return_prices(quotes, [*universe, rf_symbol])
    returns = closing[universe].pct_change().iloc[1:]
    evaluation_dates = quotes.index[quotes.index >= cfg["start"]]
    equity_open, equity_close = opening[universe], closing[universe]
    risk_free = closing[rf_symbol].pct_change()
    first = evaluation_dates[0]
    risk_free.loc[first] = closing.loc[first, rf_symbol] / opening.loc[first, rf_symbol] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward ex-date total return", flush=True)

    split = cfg["oos_start"]
    sample_dates = evaluation_dates[evaluation_dates < split]
    sample_returns = returns.loc[returns.index < split]
    sample_open = equity_open.loc[equity_open.index < split]
    sample_close = equity_close.loc[equity_close.index < split]
    sample_risk_free = risk_free.loc[risk_free.index < split]
    feature_cache = {}
    trials = 0
    print("ROBUSTNESS: IS only. Variants are fixed diagnostics.")
    for variant in cfg["robustness"]:
        case = cfg | variant
        feature_key = (case["point_cloud_sessions"], case["expected_shortfall_tail"])
        if feature_key not in feature_cache:
            feature_cache[feature_key] = regime_features(sample_returns, *feature_key)
        exposure = close_exposure(feature_cache[feature_key], case)
        targets = opening_targets(exposure, sample_dates, case)
        daily = simulate(sample_open, sample_close, targets, case)
        trials += 1
        print(f"  IS {case['name']} {json.dumps(metrics(daily, sample_risk_free), allow_nan=False)}", flush=True)

    features = regime_features(returns, cfg["point_cloud_sessions"], cfg["expected_shortfall_tail"])
    exposure = close_exposure(features, cfg)
    targets = opening_targets(exposure, evaluation_dates, cfg)
    daily = simulate(equity_open, equity_close, targets, cfg)
    trials += 1
    benchmark_daily = simulate(equity_open, equity_close, pd.Series(1.0, index=targets.index), cfg)
    official = period_metrics(daily, risk_free, split)
    benchmark = period_metrics(benchmark_daily, risk_free, split)
    if official["full"]["n_trades"] < 1:
        raise RuntimeError("Official simulation produced no fills.")

    for period in official:
        print(f"{period.upper()} {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} {json.dumps(benchmark[period], allow_nan=False)}")
    print(
        f"FILL_AUDIT: monthly_rebalances={int(targets.notna().sum())} "
        f"stress_rebalances={int(targets.lt(1).sum())} min_cash={daily['cash'].min():.8f}"
    )
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": cfg["strategy"],
        "data_range": {"start": first.date().isoformat(), "end": evaluation_dates[-1].date().isoformat()},
        **official,
        "benchmark": {"name": f"Monthly equal weight ({', '.join(universe)})", **benchmark},
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    run()

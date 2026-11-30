"""Research backtest of a discrete path-signature allocation policy.

Paper: https://arxiv.org/abs/2308.15135
Research references, with independently written code:
https://github.com/owenfutter/signature_trading (no license located)
https://github.com/gaetanX21/sig-trading (MIT, Gaëtan Ecrepont)
https://raw.githubusercontent.com/gaetanX21/sig-trading/main/LICENSE
https://pypi.org/project/iisignature/ (MIT)
https://pypi.org/project/signatory/ (Apache-2.0)
https://signatory.readthedocs.io/en/stable/pages/examples/online.html
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import hashlib
import json

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    overnight: np.ndarray
    intraday: np.ndarray
    reference_returns: np.ndarray
    reference_intraday: np.ndarray
    increments: np.ndarray


def download_prices(symbols, start, end, cache_dir):
    exclusive_end = (end + pd.Timedelta(days=1)).date().isoformat()
    result = {}
    with TemporaryDirectory(dir=cache_dir) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        for symbol in symbols:
            for _ in range(2):
                bars = yf.download(
                    symbol, start=start.date().isoformat(), end=exclusive_end,
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    progress=False, threads=False, multi_level_index=False, timeout=12,
                )
                if bars is not None and not bars.empty:
                    break
            if bars is None or bars.empty:
                raise RuntimeError(f"No Yahoo Finance data for {symbol}")
            if result and not bars.index.equals(next(iter(result.values())).index):
                raise ValueError(f"Daily session coverage differs for {symbol}")
            result[symbol] = pd.DataFrame({
                "open": bars["Open"],
                "close": bars["Close"],
                "distribution": bars["Dividends"] + bars.get("Capital Gains", 0.0),
            })
    return pd.concat(result, axis=1)


def load_prices(config):
    symbols = (*config["universe"], config["excess_return_reference"], config["volatility_signal"])
    dates = config["dates"]
    start, end = pd.Timestamp(dates["download_start"]), pd.Timestamp(dates["end"])
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(repr((symbols, dates["download_start"], dates["end"])).encode())
    cache = cache_dir / f"yahoo_{key.hexdigest()[:16]}.csv"
    if cache.exists():
        with cache.open() as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        prices = download_prices(symbols, start, end, cache_dir)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if (
        not prices.index.is_monotonic_increasing or prices.index.has_duplicates
        or prices.index[0] < start or prices.index[-1] > end
        or (prices.index[0] - start).days > 7 or (end - prices.index[-1]).days > 7
        or not np.isfinite(prices.to_numpy()).all()
        or (prices.xs("open", axis=1, level=1) <= 0).any().any()
        or (prices.xs("close", axis=1, level=1) <= 0).any().any()
        or (prices.xs("distribution", axis=1, level=1) < 0).any().any()
    ):
        raise ValueError("Invalid prices or incomplete sample")
    if not cache.exists():
        with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as stream:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream)
        Path(stream.name).replace(cache)
    return prices, fetched_at


def prepare_market(prices, config):
    etfs = [*config["universe"], config["excess_return_reference"]]
    opens = prices.xs("open", axis=1, level=1)[etfs].to_numpy()
    closes = prices.xs("close", axis=1, level=1)[etfs].to_numpy()
    distributions = prices.xs("distribution", axis=1, level=1)[etfs].to_numpy()
    # On the split-adjusted price scale, reinvest distributions at the ex-date.
    # The opening mark needs today's open and distribution, and yesterday's close.
    previous_basis = closes[:-1] - distributions[1:]
    if (previous_basis <= 0).any():
        raise ValueError("A distribution exhausts the previous close")
    overnight = np.ones_like(opens)
    overnight[1:] = opens[1:] / previous_basis
    intraday = closes / opens
    close_to_close = overnight * intraday
    volatility = prices[config["volatility_signal"]]["close"]
    volatility_change = np.log(volatility).diff().shift(config["volatility_lag_sessions"])
    increments = np.column_stack((np.log(close_to_close[:, :-1]), volatility_change))
    return Market(
        prices.index, opens[:, :-1], overnight[:, :-1], intraday[:, :-1],
        close_to_close[:, -1] - 1, intraday[:, -1] - 1, increments,
    )


def signature_features(increments, lookback, order):
    """Level one, geometric Lévy areas, and Hoff lead-lag covariations."""
    n_days, channels = increments.shape
    area_coords = np.triu_indices(channels + 1, k=1)
    covariance_coords = np.triu_indices(channels)
    width = channels
    if order == 2:
        width += len(area_coords[0]) + len(covariance_coords[0])
    features = np.full((n_days, width), np.nan)
    time_steps = np.full(lookback, 1.0 / lookback)
    for end in range(lookback, n_days):
        path_steps = increments[end - lookback + 1:end + 1]
        if not np.isfinite(path_steps).all():
            continue
        features[end, :channels] = path_steps.sum(axis=0)
        if order == 2:
            time_augmented = np.column_stack((time_steps, path_steps))
            prefix = np.cumsum(time_augmented, axis=0) - time_augmented
            ordered_products = prefix.T @ time_augmented
            area = 0.5 * (ordered_products - ordered_products.T)
            covariation = path_steps.T @ path_steps
            features[end, channels:] = np.r_[area[area_coords], covariation[covariance_coords]]
    return features


def fit_policy(features, asset_returns, first_open, cutoff, model):
    """Fit mean and covariance of daily policy gains summed over completed blocks."""
    horizon = model["horizon_sessions"]
    n_blocks = (cutoff - first_open) // horizon
    if n_blocks < model["min_training_blocks"]:
        raise ValueError("Increase pre-evaluation history for the configured training blocks")
    stop = first_open + n_blocks * horizon
    training_features = features[first_open:stop]
    center = training_features.mean(axis=0)
    scale = np.maximum(training_features.std(axis=0), 1e-12)
    standardized = (training_features - center) / scale
    design = np.column_stack((np.ones(len(standardized)), standardized))

    returns = asset_returns[first_open:stop]
    equal_returns = returns.mean(axis=1)
    active_returns = returns - equal_returns[:, None]
    basis = (design[:, :, None] * active_returns[:, None, :]).reshape(len(design), -1)
    blocks = basis.reshape(n_blocks, horizon, -1).cumsum(axis=1)
    base_path = equal_returns.reshape(n_blocks, horizon).cumsum(axis=1)
    terminal_mean = blocks[:, -1].mean(axis=0)
    prefix_indices = horizon * np.arange(1, 4) // 4 - 1
    snapshots = blocks[:, np.r_[horizon - 1, prefix_indices]]
    base_snapshots = base_path[:, np.r_[horizon - 1, prefix_indices]]

    # Penalize terminal and interim gain variance including their equal-weight exposure.
    variance_weights = np.sqrt(np.r_[1.0, np.repeat(model["interim_risk_weight"] / 3, 3)])
    centered = (snapshots - snapshots.mean(axis=0)) * variance_weights[None, :, None]
    centered_base = (base_snapshots - base_snapshots.mean(axis=0)) * variance_weights
    rows = centered.reshape(-1, basis.shape[1])
    covariance = rows.T @ rows / (n_blocks - 1)
    base_covariance = rows.T @ centered_base.ravel() / (n_blocks - 1)
    ridge = model["covariance_ridge"] * max(np.trace(covariance) / len(covariance), 1e-12)
    risk = model["risk_aversion"]
    coefficients = np.linalg.solve(
        risk * (covariance + ridge * np.eye(len(covariance))),
        terminal_mean - risk * base_covariance,
    ).reshape(design.shape[1], returns.shape[1])
    return center, scale, coefficients


def target_weights(feature, fit, equal, cap):
    center, scale, coefficients = fit
    tilt = np.r_[1.0, (feature - center) / scale] @ coefficients
    tilt -= tilt.mean()
    # Scale the entire direction until every weight fits inside its bounds.
    fraction = min(1.0, equal[0] / max(-tilt.min(), 1e-12),
                   (cap - equal[0]) / max(tilt.max(), 1e-12))
    return np.clip(equal + fraction * tilt, 0.0, cap)


def rebalance(open_positions, cash, open_prices, weights, execution):
    opening_value = cash + open_positions.sum()
    units = (opening_value * weights - open_positions) / open_prices
    trade_values = units * open_prices
    if np.abs(trade_values).sum() < opening_value * execution["turnover_band"]:
        return open_positions, cash, 0.0, 0

    cost = execution["cost_bps"] / 10_000
    slippage = execution["slippage_bps"] / 10_000
    sales = np.maximum(-trade_values, 0.0)
    buys = np.maximum(trade_values, 0.0)
    available = cash + sales.sum() * (1.0 - slippage) * (1.0 - cost)
    requested = buys.sum() * (1.0 + slippage) * (1.0 + cost)
    fraction = min(1.0, available / requested) if requested > 0 else 1.0
    buys *= fraction
    # The reserved debit cannot exceed the funds available after sales.
    cash = available - min(requested, available)
    turnover = (sales.sum() + buys.sum()) / opening_value
    trades = np.count_nonzero(sales + buys > opening_value * 1e-12)
    return open_positions - sales + buys, cash, turnover, trades


def simulate(market, config, model, execution, *, benchmark=False):
    start = market.dates.searchsorted(config["dates"]["evaluation_start"])
    last_is = market.dates.searchsorted(config["dates"]["is_end"], side="right") - 1
    equal = np.full(market.opens.shape[1], 1.0 / market.opens.shape[1])
    if not benchmark:
        features = signature_features(
            market.increments, model["lookback_sessions"], model["signature_order"],
        )
        lag = config["signal_lag_sessions"]
        filled_features = np.full_like(features, np.nan)
        filled_features[lag:] = features[:-lag]
        first_open = np.flatnonzero(np.isfinite(filled_features).all(axis=1))[0]
        # Row i ends at opening i+1 and may only enter a fit with cutoff >= i+1.
        asset_returns = market.intraday[:-1] * market.overnight[1:] - 1
        quarters = market.dates.to_period("Q")
        fit_key = None

    positions = np.zeros_like(equal)
    cash, previous_value = 1.0, 1.0
    daily_results = []
    for day in range(start, len(market.dates)):
        weights = equal
        if not benchmark:
            signal = day - lag
            cutoff = min(signal, last_is)
            next_key = "fixed" if cutoff == last_is else quarters[cutoff]
            if next_key != fit_key:
                fit = fit_policy(filled_features, asset_returns, first_open, cutoff, model)
                fit_key = next_key
            weights = target_weights(filled_features[day], fit, equal, model["max_asset_weight"])

        at_open = positions * market.overnight[day]
        at_open, cash, turnover, trades = rebalance(
            at_open, cash, market.opens[day], weights, execution,
        )
        positions = at_open * market.intraday[day]
        value = cash + positions.sum()
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value

    result = pd.DataFrame(daily_results, index=market.dates[start:],
                          columns=["return", "turnover", "n_trades"])
    result["risk_free"] = market.reference_returns[start:]
    result.iloc[0, result.columns.get_loc("risk_free")] = market.reference_intraday[start]
    return result


def metrics(result):
    returns = result["return"]
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    excess = returns - result["risk_free"]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std() * annualizer),
        "sharpe": float(returns.mean() / returns.std() * annualizer),
        "sharpe_excess": float(excess.mean() / excess.std() * annualizer),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(result["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(result["n_trades"].sum()),
    }


def check_parameters(config):
    dates = config["dates"]
    if not dates["download_start"] < dates["evaluation_start"] < dates["is_end"] < dates["end"]:
        raise ValueError("Require download start, evaluation start, IS end, and end in order")
    if min(config["signal_lag_sessions"], config["volatility_lag_sessions"]) < 1:
        raise ValueError("Both signal and VIX lags must be at least one session")
    assets = config["universe"]
    model = config["model"]
    if (
        len(set(assets)) != len(assets) or len(assets) < 2
        or not 1 / len(assets) < model["max_asset_weight"] <= 1
        or model["horizon_sessions"] < 4 or model["min_training_blocks"] < 2
        or model["signature_order"] not in (1, 2) or model["lookback_sessions"] < 2
        or min(model["risk_aversion"], model["covariance_ridge"]) <= 0
        or model["interim_risk_weight"] < 0
    ):
        raise ValueError("Invalid universe or model parameters")
    execution = config["execution"]
    if (
        not 0 <= execution["turnover_band"] < 1
        or not 0 <= execution["cost_bps"] < 10_000
        or not 0 <= execution["slippage_bps"] < 10_000
    ):
        raise ValueError("Invalid execution parameters")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    check_parameters(config)
    prices, fetched_at = load_prices(config)
    market = prepare_market(prices, config)
    model, execution = config["model"], config["execution"]
    is_end = config["dates"]["is_end"]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with causal ex-date total-return factors")

    # Complete all sensitivity runs on the truncated dataset before any OOS simulation.
    in_sample = prepare_market(prices.loc[:is_end], config)
    robustness = config["robustness"]
    variants = []
    for parameter in ("lookback_sessions", "risk_aversion"):
        variants.extend((f"{parameter}={value}", {**model, parameter: value}, execution)
                        for value in robustness[parameter])
    if robustness["first_order_only"]:
        variants.append(("first_order_only", {**model, "signature_order": 1}, execution))
    multiplier = robustness["cost_multiplier"]
    high_cost = {**execution, "cost_bps": execution["cost_bps"] * multiplier,
                 "slippage_bps": execution["slippage_bps"] * multiplier}
    variants.append((f"cost_and_slippage_x{multiplier:g}", model, high_cost))

    print("ROBUSTNESS (pre-specified IS-only variants):")
    for label, variant_model, variant_execution in variants:
        result = simulate(in_sample, config, variant_model, variant_execution)
        print(f"  {label} {json.dumps(metrics(result), allow_nan=False)}")

    official = simulate(market, config, model, execution)
    benchmark = simulate(market, config, model, execution, benchmark=True)
    is_mask = official.index <= pd.Timestamp(is_end)
    periods = {
        "is": metrics(official.loc[is_mask]),
        "oos": metrics(official.loc[~is_mask]),
        "full": metrics(official),
        "benchmark": metrics(benchmark),
    }
    if any(periods[key]["n_trades"] == 0 for key in ("is", "oos", "full")):
        raise RuntimeError("The official run requires executed trades in both samples")

    for name, values in periods.items():
        print(f"{name.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK: Equal-weight {', '.join(config['universe'])}, same fill and cost rules")
    print("BENCHMARK_IS: " + json.dumps(metrics(benchmark.loc[is_mask]), allow_nan=False))
    print("BENCHMARK_OOS: " + json.dumps(metrics(benchmark.loc[~is_mask]), allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(variants) + 1}")
    print("RUN_STATUS: 已回测 | pending review")
    result = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        **periods,
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Monthly, long-only allocation from discrete path signatures.

Research: Futter, Horvath and Wiese (2023), https://arxiv.org/abs/2308.15135
Author implementation (no license terms found): https://github.com/owenfutter/signature_trading
Ecrepont implementation (MIT, research reference): https://github.com/gaetanX21/sig-trading
MIT license: https://raw.githubusercontent.com/gaetanX21/sig-trading/main/LICENSE
Signature packages: https://pypi.org/project/signatory/ and https://pypi.org/project/iisignature/
Tutorial: https://signatory.readthedocs.io/en/stable/pages/examples/online.html
Platform reference: https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
This implementation was written independently.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
MONTHS_PER_YEAR = 12


def load_prices(universe, dates):
    assets = universe["assets"]
    signal = universe["volatility_signal"]
    cash_reference = universe["cash_reference"]
    tickers = [*assets, signal, cash_reference]
    if len(set(tickers)) != len(tickers) or len(assets) < 2:
        raise ValueError("Use unique tickers and at least two assets.")

    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key_material = json.dumps([tickers, dates["data_start"], dates["end"]]).encode()
    key = hashlib.sha256(key_material).hexdigest()[:12]
    cache_file = cache_dir / f"yfinance_adjusted_{key}.csv"
    columns = [("Open", ticker) for ticker in assets]
    columns += [("Close", ticker) for ticker in tickers]
    expected_columns = [f"{ticker}:{field}" for field, ticker in columns]

    if cache_file.exists():
        with cache_file.open() as cached:
            fetched_at = json.loads(cached.readline())["fetched_at"]
            prices = pd.read_csv(cached, index_col=0, parse_dates=True)
    else:
        end_exclusive = pd.Timestamp(dates["end"]) + pd.Timedelta(days=1)
        with TemporaryDirectory(prefix="yf_session_", dir=cache_dir) as session_dir:
            yf.set_tz_cache_location(session_dir)
            source = yf.download(
                tickers,
                start=dates["data_start"],
                end=end_exclusive.strftime("%Y-%m-%d"),
                auto_adjust=True,
                ignore_tz=True,
                progress=False,
                threads=False,
                timeout=15,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if source is None or source.empty or any(column not in source for column in columns):
            raise RuntimeError("Yahoo Finance did not return the requested price fields.")
        prices = source.loc[:, columns].copy()
        prices.columns = expected_columns

    values = prices.to_numpy(dtype=float)
    if (list(prices.columns) != expected_columns or prices.empty
            or not prices.index.is_monotonic_increasing or not prices.index.is_unique
            or not np.isfinite(values).all() or (values <= 0).any()):
        raise ValueError("Missing, invalid, or misaligned market data for the configured universe.")
    if not cache_file.exists():
        # Publish only complete snapshots, keeping the original retrieval time with the prices.
        with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as snapshot:
            temporary_file = Path(snapshot.name)
            snapshot.write(json.dumps({"fetched_at": fetched_at}) + "\n")
            prices.to_csv(snapshot)
        temporary_file.replace(cache_file)
    return prices, fetched_at


def check_config(config):
    dates = config["dates"]
    if not dates["data_start"] < dates["backtest_start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Date ranges must contain a warm-up, an IS period, and a later OOS period.")

    model = config["model"]
    if (model["lookback_sessions"] < 2 or model["signature_order"] not in (1, 2)
            or model["min_training_months"] < 2 or not 0 < model["covariance_shrinkage"] <= 1
            or model["target_annual_volatility"] <= 0 or not 0 < model["max_asset_weight"] <= 1
            or not 0 <= model["drawdown_start"] < model["drawdown_stop"] <= 1
            or not 0 <= model["min_risky_scale"] <= 1):
        raise ValueError("Invalid model parameters.")
    execution = config["execution"]
    if execution["signal_lag_sessions"] < 1 or execution["volatility_publication_lag_sessions"] < 1:
        raise ValueError("Both session lags must be positive.")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative.")


def monthly_open_rows(dates):
    months = dates.to_period("M")
    return np.flatnonzero(~months.duplicated())


def signature_features(window, order):
    """Level-one increments and the independent antisymmetric level-two coordinates."""
    increments = np.diff(window, axis=0)
    first_level = np.sum(increments, axis=0)[1:]  # The time increment is constant.
    if order == 1:
        return first_level

    # Chen's identity for successive line segments. The within-segment term is symmetric.
    prefix = window[:-1] - window[0]
    ordered_products = prefix.T @ increments
    area = (ordered_products - ordered_products.T) / 2
    return np.concatenate((first_level, area[np.triu_indices(window.shape[1], k=1)]))


def fit_policy(features, asset_returns, model):
    center = features.mean(axis=0)
    scale = features.std(axis=0, ddof=1)
    scale[scale < 1e-12] = 1.0
    design = np.column_stack((np.ones(len(features)), (features - center) / scale))
    basis_pnl = (asset_returns[:, :, None] * design[:, None, :]).reshape(len(features), -1)
    mean = basis_pnl.mean(axis=0)
    covariance = np.cov(basis_pnl, rowvar=False)
    shrinkage = model["covariance_shrinkage"]
    regularized = (1 - shrinkage) * covariance + shrinkage * np.diag(covariance.diagonal())
    regularized.flat[:: len(mean) + 1] += 1e-12

    coefficients = np.linalg.solve(regularized, mean)
    monthly_risk = np.sqrt(coefficients @ regularized @ coefficients)
    if monthly_risk > 0:
        target = model["target_annual_volatility"] / np.sqrt(MONTHS_PER_YEAR)
        coefficients *= target / monthly_risk
    return center, scale, coefficients.reshape(asset_returns.shape[1], design.shape[1])


def policy_targets(prices, opens, closes, config, model):
    execution = config["execution"]
    signal_lag = execution["signal_lag_sessions"]
    vix_column = f"{config['universe']['volatility_signal']}:Close"
    published_vix = prices[vix_column].shift(execution["volatility_publication_lag_sessions"])
    path = np.column_stack((np.log(closes), np.log(published_vix)))
    lookback = model["lookback_sessions"]
    time = np.linspace(0, 1, lookback + 1)

    entries = monthly_open_rows(prices.index)
    entries = entries[entries - signal_lag - lookback >= execution["volatility_publication_lag_sessions"]]
    signals = entries - signal_lag
    features = np.array([
        signature_features(np.column_stack((time, path[row - lookback : row + 1])),
                           model["signature_order"])
        for row in signals
    ])

    # Each label spans the holding interval of its signal, with an explicit maturity row.
    exits = entries[1:]
    monthly_returns = opens[exits] / opens[entries[:-1]] - 1
    dates = config["dates"]
    cutoff = prices.index.searchsorted(pd.Timestamp(dates["is_end"]), side="right") - 1
    start = prices.index.searchsorted(pd.Timestamp(dates["backtest_start"]))
    targets = {}
    last_training_count = None
    for i in np.flatnonzero(entries >= start):
        latest_allowed_row = min(signals[i], cutoff)
        training_count = np.searchsorted(exits, latest_allowed_row, side="right")
        if training_count < model["min_training_months"]:
            raise ValueError(f"Insufficient completed training months at {prices.index[signals[i]].date()}.")
        if training_count != last_training_count:
            center, scale, coefficients = fit_policy(
                features[:training_count], monthly_returns[:training_count], model,
            )
            last_training_count = training_count

        standardized = np.r_[1.0, (features[i] - center) / scale]
        target = np.clip(coefficients @ standardized, 0.0, model["max_asset_weight"])
        targets[entries[i]] = signals[i], target / max(1.0, target.sum())

    if not targets:
        raise ValueError("No monthly rebalances in the requested evaluation dates.")
    return targets


def rebalance(positions, cash, opening_prices, target, fee_rate):
    current = positions * opening_prices
    opening_value = cash + current.sum()
    desired = opening_value * target
    sales = np.maximum(current - desired, 0.0)
    cash_after_sales = cash + sales.sum() * (1 - fee_rate)

    buys = np.maximum(desired - current, 0.0)
    proposed_cost = buys.sum() * (1 + fee_rate)
    if proposed_cost > cash_after_sales:
        buys *= cash_after_sales / proposed_cost
    remaining_cash = cash_after_sales - buys.sum() * (1 + fee_rate)
    if remaining_cash < -1e-12 * opening_value:
        raise ArithmeticError("Opening trades exceeded available cash.")

    traded = sales + buys
    positions = (current - sales + buys) / opening_prices
    return (positions, max(0.0, remaining_cash), traded.sum() / opening_value,
            np.count_nonzero(traded > 1e-12 * opening_value))


def simulate(prices, opens, closes, targets, config, model, fee_rate):
    if not 0 <= fee_rate < 1:
        raise ValueError("The combined cost and slippage rate must be in [0, 1).")
    dates = prices.index
    start = dates.searchsorted(pd.Timestamp(config["dates"]["backtest_start"]))
    positions = np.zeros(opens.shape[1])
    cash = peak = previous_value = 1.0
    drawdowns = np.zeros(len(dates))
    rows = []

    for row in range(start, len(dates)):
        turnover, trades = 0.0, 0
        if row in targets:
            signal_row, target = targets[row]
            if model is not None:
                drawdown_fraction = np.clip(
                    (drawdowns[signal_row] - model["drawdown_start"])
                    / (model["drawdown_stop"] - model["drawdown_start"]), 0, 1,
                )
                target = target * (1 - drawdown_fraction * (1 - model["min_risky_scale"]))
            positions, cash, turnover, trades = rebalance(positions, cash, opens[row], target, fee_rate)

        closing_value = cash + positions @ closes[row]
        peak = max(peak, closing_value)
        drawdowns[row] = 1 - closing_value / peak
        rows.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value

    daily_results = pd.DataFrame(rows, columns=["return", "turnover", "trades"], index=dates[start:])
    reference = config["universe"]["cash_reference"]
    daily_results["reference_return"] = prices[f"{reference}:Close"].pct_change()
    return daily_results


def summarize(daily_results):
    returns = daily_results["return"].to_numpy()
    reference_returns = daily_results["reference_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(reference_returns).all():
        raise ValueError("Metrics require at least two sessions and a daily cash reference.")
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    excess = returns - reference_returns
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(returns.mean() / volatility * annual_scale) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annual_scale) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def asset_prices(prices, assets):
    return (prices[[f"{ticker}:Open" for ticker in assets]].to_numpy(),
            prices[[f"{ticker}:Close" for ticker in assets]].to_numpy())


def main():
    with (ROOT / "config.yaml").open() as stream:
        config = yaml.safe_load(stream)
    check_config(config)
    universe, dates, model = config["universe"], config["dates"], config["model"]
    execution = config["execution"]
    assets = universe["assets"]
    prices, fetched_at = load_prices(universe, dates)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return (open and close)")

    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    opens, closes = asset_prices(prices, assets)
    is_prices = prices.loc[: dates["is_end"]]
    is_opens, is_closes = asset_prices(is_prices, assets)
    robustness = config["robustness"]
    variants = [
        (f"lookback_{window}", {**model, "lookback_sessions": window}, fee_rate)
        for window in robustness["lookback_sessions"]
    ]
    order = robustness["alternative_signature_order"]
    variants.extend([
        (f"signature_order_{order}", {**model, "signature_order": order}, fee_rate),
        (f"cost_multiplier_{robustness['cost_multiplier']:g}", model,
         fee_rate * robustness["cost_multiplier"]),
    ])
    trials = 0
    print("ROBUSTNESS: IS only (fixed alternatives)")
    for name, variant, variant_fee in variants:
        targets = policy_targets(is_prices, is_opens, is_closes, config, variant)
        metrics = summarize(simulate(is_prices, is_opens, is_closes, targets, config, variant, variant_fee))
        trials += 1
        print(f"{name}: {json.dumps(metrics, allow_nan=False)}")

    targets = policy_targets(prices, opens, closes, config, model)
    daily_results = simulate(prices, opens, closes, targets, config, model, fee_rate)
    trials += 1

    equal_weights = np.full(len(assets), 1.0 / len(assets))
    benchmark_targets = {row: (signal_row, equal_weights) for row, (signal_row, _) in targets.items()}
    benchmark = simulate(prices, opens, closes, benchmark_targets, config, None, fee_rate)
    in_sample = daily_results.index <= pd.Timestamp(dates["is_end"])
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        "is": summarize(daily_results.loc[in_sample]),
        "oos": summarize(daily_results.loc[~in_sample]),
        "full": summarize(daily_results),
        "benchmark": summarize(benchmark),
    }
    if results["full"]["n_trades"] == 0:
        raise RuntimeError("The default strategy generated no trades.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for key, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL")):
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print(f"BENCHMARK: monthly equal weight ({', '.join(assets)})")
    print(f"BENCHMARK_IS: {json.dumps(summarize(benchmark.loc[in_sample]), allow_nan=False)}")
    print(f"BENCHMARK_OOS: {json.dumps(summarize(benchmark.loc[~in_sample]), allow_nan=False)}")
    print(f"BENCHMARK_FULL: {json.dumps(results['benchmark'], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

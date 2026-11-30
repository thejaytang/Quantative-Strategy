"""Rolling two-regime minimum-variance backtest for C270.

Paper: https://arxiv.org/abs/2507.15111
Research references (independent implementation):
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
skfolio (BSD-3-Clause):
https://skfolio.org/auto_examples/online_learning/plot_3_online_portfolio_optimization_evaluation.html
https://skfolio.org/user_guide/backtesting_and_evaluation.html
https://pypi.org/project/skfolio/
QuantConnect LEAN (Apache-2.0):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MinimumVariancePortfolioOptimizer.cs
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def validate_prices(prices, config):
    index = prices.index
    if index.empty or not index.is_unique or not index.is_monotonic_increasing:
        raise ValueError("Expected a nonempty, increasing series of unique US sessions")
    if (
        index[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7)
        or index[-1] < pd.Timestamp(config["end"]) - pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo history does not cover the requested date range")
    bad = ~np.isfinite(prices) | prices.le(0)
    if bad.any().any():
        failures = [
            f"{field}/{ticker}: {count}"
            for (field, ticker), count in bad.sum().items()
            if count
        ]
        raise ValueError("Invalid prices on the combined US-session calendar: " + ", ".join(failures))


def load_prices(config):
    universe = list(config["universe"])
    tickers = list(dict.fromkeys([*universe, config["regime_ticker"], config["risk_free_ticker"]]))
    start = config["data_start"]
    end_exclusive = config["end"] + timedelta(days=1)
    fields = pd.MultiIndex.from_tuples(
        [("open", ticker) for ticker in universe] + [("close", ticker) for ticker in tickers]
    )
    key = f"yahoo-auto-adjust-v1:{fields.tolist()}:{start}:{end_exclusive}"
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"prices_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if cache_file.is_file():
        with cache_file.open() as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip()).isoformat()
            prices = pd.read_csv(
                stream, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip"
            )
        prices = prices.reindex(columns=fields)
        validate_prices(prices, config)
        return prices, fetched_at

    # Keep the request library's temporary session files out of the price cache.
    with TemporaryDirectory(dir=cache_dir) as scratch:
        yf.set_tz_cache_location(scratch)
        downloaded = yf.download(
            tickers,
            start=start.isoformat(),
            end=end_exclusive.isoformat(),
            interval="1d",
            auto_adjust=True,
            actions=False,
            repair=False,
            ignore_tz=True,
            progress=False,
            timeout=12,
        )
        downloaded = downloaded.rename(columns={"Open": "open", "Close": "close"}, level=0)
        prices = downloaded.reindex(columns=fields)
        validate_prices(prices, config)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        pending_cache = Path(scratch) / cache_file.name
        with pending_cache.open("w") as stream:
            stream.write(f"{fetched_at}\n")
            prices.to_csv(stream)
        pending_cache.replace(cache_file)
    return prices, fetched_at


def covariance_scenarios(window, regime_ticker, stress_quantile):
    market_returns = window[regime_ticker]
    asset_returns = window.drop(columns=regime_ticker).to_numpy()
    if stress_quantile is None:
        return np.array([np.cov(asset_returns, rowvar=False)])

    stress = market_returns.le(market_returns.quantile(stress_quantile)).to_numpy()
    if min(stress.sum(), (~stress).sum()) <= asset_returns.shape[1]:
        raise ValueError("Too few observations to estimate both regime covariances")
    return np.array([np.cov(asset_returns[mask], rowvar=False) for mask in (stress, ~stress)])


def minimum_variance_weights(covariances):
    count = covariances.shape[1]
    # Common scaling improves numerical conditioning without changing the minimizer.
    scale = np.diagonal(covariances, axis1=1, axis2=2).max()
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Covariance scenarios must have finite, positive scale")
    scaled = covariances / scale
    equal = np.full(count, 1 / count)

    # Minimize a variance bound that must cover each scenario's quadratic risk.
    def variance_slack(candidate):
        weights = candidate[:-1]
        return candidate[-1] - (scaled @ weights) @ weights

    def variance_jacobian(candidate):
        return np.column_stack((-2 * (scaled @ candidate[:-1]), np.ones(len(scaled))))

    budget = np.r_[np.ones(count), 0.0]
    objective = np.r_[np.zeros(count), 1.0]
    initial = np.r_[equal, ((scaled @ equal) @ equal).max()]
    solved = minimize(
        lambda candidate: candidate[-1],
        initial,
        method="SLSQP",
        jac=lambda candidate: objective,
        bounds=[(0.0, 1.0)] * count + [(0.0, None)],
        constraints=[
            {"type": "eq", "fun": lambda candidate: budget @ candidate - 1, "jac": lambda candidate: budget},
            {"type": "ineq", "fun": variance_slack, "jac": variance_jacobian},
        ],
        options={"ftol": 1e-11, "maxiter": 150},
    )
    weights = solved.x[:-1]
    if (
        not solved.success
        or not np.isfinite(solved.x).all()
        or abs(weights.sum() - 1) > 1e-8
        or weights.min() < -1e-10
        or variance_slack(solved.x).min() < -1e-8
        or solved.x[-1] > initial[-1] + 1e-8
    ):
        raise RuntimeError(f"Minimum-variance optimization failed: {solved.message}")
    weights = weights.clip(0, 1)
    return weights / weights.sum()


def fill_at_open(positions, cash, open_prices, target, fee_rate):
    old_dollars = positions * open_prices
    open_value = old_dollars.sum() + cash
    old_weights = old_dollars / open_value

    # Reserve both trading charges and a tiny cash buffer for numerical precision.
    def budget_error(invested_fraction):
        traded_fraction = np.abs(invested_fraction * target - old_weights).sum()
        return invested_fraction + fee_rate * traded_fraction - (1 - 1e-12)

    invested_fraction = brentq(budget_error, 0.0, 1.0, xtol=1e-14)
    target_dollars = target * (invested_fraction * open_value)
    traded = np.abs(target_dollars - old_dollars)
    cash = open_value - target_dollars.sum() - fee_rate * traded.sum()
    if cash < 0 or not np.isfinite(cash):
        raise RuntimeError("Opening fill breached the cash budget")
    trades = np.count_nonzero(traded > open_value * 1e-10)
    return target_dollars / open_prices, cash, traded.sum() / open_value, trades


def simulate(prices, config, *, equal_weight=False):
    universe = config["universe"]
    regime_ticker = config["regime_ticker"]
    closes = prices["close"][universe].to_numpy()
    opens = prices["open"][universe].to_numpy()
    returns = prices["close"][[*universe, regime_ticker]].pct_change(fill_method=None)
    sessions = prices.index
    months = sessions.to_period("M")
    first_row = sessions.searchsorted(pd.Timestamp(config["start"]))
    if first_row <= config["lookback_sessions"]:
        raise ValueError("Insufficient pre-sample prices for the requested lookback")
    positions = np.zeros(len(universe))
    cash = 1.0
    prev_value = cash
    fee_rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    pending = {}
    daily_results = []

    for row in range(first_row, len(sessions)):
        turnover, trades = 0.0, 0
        if row in pending:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, opens[row], pending.pop(row), fee_rate
            )

        end_value = cash + positions @ closes[row]
        daily_results.append((end_value / prev_value - 1, turnover, trades))
        prev_value = end_value

        if months[row] != months[row - 1]:
            if equal_weight:
                target = np.full(len(universe), 1 / len(universe))
            else:
                window = returns.iloc[row + 1 - config["lookback_sessions"] : row + 1]
                target = minimum_variance_weights(
                    covariance_scenarios(window, regime_ticker, config["stress_quantile"])
                )
            pending[row + config["signal_lag_sessions"]] = target

    return pd.DataFrame(daily_results, index=sessions[first_row:], columns=["return", "turnover", "n_trades"])


def period_metrics(daily, risk_free):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("A metrics period must contain at least two sessions")
    cumulative = (1 + returns).cumprod()
    peak = cumulative.cummax().clip(lower=1.0)
    excess = returns - risk_free.loc[returns.index]
    std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(cumulative.iloc[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(std * annualizer),
        "sharpe": float(returns.mean() / std * annualizer) if std > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_std * annualizer) if excess_std > 0 else None,
        "max_drawdown": float((cumulative / peak - 1).min()),
        "total_return": float(cumulative.iloc[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def in_sample_variants(config):
    cases = config["robustness"]
    for field in ("lookback_sessions", "stress_quantile"):
        for value in cases[field]:
            yield f"{field}={value}", {**config, field: value}
    multiplier = cases["cost_multiplier"]
    yield f"costs_and_slippage_x{multiplier}", {
        **config,
        "cost_bps": config["cost_bps"] * multiplier,
        "slippage_bps": config["slippage_bps"] * multiplier,
    }
    yield "pooled_covariance", {**config, "stress_quantile": None}


def main():
    with (ROOT / "config.yaml").open() as stream:
        config = yaml.safe_load(stream)
    universe = set(config["universe"])
    if len(universe) != len(config["universe"]) or len(universe) < 2:
        raise ValueError("Use at least two distinct investable tickers")
    if {config["regime_ticker"], config["risk_free_ticker"]} & universe:
        raise ValueError("Regime and risk-free tickers must be outside the investment universe")
    if config["signal_lag_sessions"] < 1:
        raise ValueError("Opening fills must follow the signal session")
    if not config["data_start"] < config["start"] <= config["is_end"] < config["end"]:
        raise ValueError("Expected chronological data, in-sample and out-of-sample dates")
    for field in ("cost_bps", "slippage_bps"):
        if not 0 <= config[field] < 5_000:
            raise ValueError(f"Invalid basis-point value for {field}")

    prices, fetched_at = load_prices(config)
    prices = prices.loc[:pd.Timestamp(config["end"])]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close")
    risk_free = prices["close"][config["risk_free_ticker"]].pct_change(fill_method=None)
    is_end = pd.Timestamp(config["is_end"])
    is_prices = prices.loc[:is_end]
    is_risk_free = risk_free.loc[:is_end]
    trials = 0
    print("ROBUSTNESS (IS only)")
    for label, settings in in_sample_variants(config):
        variant = simulate(is_prices, settings)
        trials += 1
        print(f"{label}: {json.dumps(period_metrics(variant, is_risk_free), allow_nan=False)}")

    official = simulate(prices, config)
    trials += 1
    benchmark = simulate(prices, config, equal_weight=True)
    periods = {"is": official.loc[:is_end], "oos": official.loc[official.index > is_end], "full": official}
    result = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
    }
    for label, daily in periods.items():
        result[label] = period_metrics(daily, risk_free)
        if result[label]["n_trades"] == 0:
            raise RuntimeError(f"Official run has no modeled fills in {label}")
        print(f"{label.upper()}: {json.dumps(result[label], allow_nan=False)}")
        comparison = period_metrics(benchmark.loc[daily.index], risk_free)
        print(f"BENCHMARK_EQUAL_WEIGHT_{label.upper()}: {json.dumps(comparison, allow_nan=False)}")
        if label == "full":
            result["benchmark"] = comparison

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

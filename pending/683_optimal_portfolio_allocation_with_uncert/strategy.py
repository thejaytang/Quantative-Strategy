"""Monthly ETF allocation using the Markov & Markov Wishart CARA objective.

Paper, section 4.2: https://arxiv.org/abs/2311.07478
Authors' Appendix C supplement, license unspecified, reference only:
https://github.com/maxmarkov/portfolio-uncertain-covariance/blob/main/notebook-volatility-vs-correlation.ipynb
https://github.com/maxmarkov/portfolio-uncertain-covariance/blob/main/notebook-volatility-vs-correlation-results.ipynb
Related exponential utility solver, license unspecified, reference only:
https://github.com/cvxgrp/exp_util_gm_portfolio_opt
Rolling ETF example, MIT, reference only:
https://github.com/ArturSepp/OptimalPortfolios/blob/main/examples/backtests/minimal_backtest.py
https://pypi.org/project/optimalportfolios/
"""

import json
from collections import deque
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"


@dataclass(frozen=True)
class Parameters:
    risk_aversion: float
    wishart_df: float | None
    commission_bps: float
    slippage_bps: float


def load_market(tickers, start, end):
    identity = json.dumps(["yahoo-ohlc-distributions-v1", tickers, str(start), str(end)])
    key = sha256(identity.encode()).hexdigest()[:16]
    path = CACHE_DIR / f"prices-{key}.csv"
    if path.exists():
        with path.open() as stream:
            fetched = datetime.fromisoformat(stream.readline().strip())
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        CACHE_DIR.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix="yfinance-", dir=CACHE_DIR) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers, start=start.strftime("%Y-%m-%d"),
                end=(end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                interval="1d", auto_adjust=False, actions=True, progress=False,
                threads=False, ignore_tz=True, timeout=10,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no data")
        available = set(raw.columns.get_level_values(0))
        distributions = raw["Dividends"].reindex(columns=tickers).fillna(0.0)
        if "Capital Gains" in available:
            distributions += raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
        bars = pd.concat({"Open": raw["Open"].reindex(columns=tickers),
                          "Close": raw["Close"].reindex(columns=tickers),
                          "Distribution": distributions}, axis=1)
        fetched = datetime.now(UTC)

    if (bars.empty or not bars.index.is_unique or not bars.index.is_monotonic_increasing
            or bars.index[0] < start or bars.index[-1] > end
            or bars.index[0] > start + pd.Timedelta(days=7)
            or bars.index[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Price dates do not cover the requested range")
    prices = bars[["Open", "Close"]].to_numpy()
    distributions = bars["Distribution"].to_numpy()
    if (not np.isfinite(prices).all() or (prices <= 0).any()
            or not np.isfinite(distributions).all() or (distributions < 0).any()):
        raise ValueError("Missing or invalid price or distribution data")

    if not path.exists():
        with NamedTemporaryFile(mode="w", dir=CACHE_DIR, delete=False) as stream:
            temp_path = Path(stream.name)
            try:
                stream.write(fetched.isoformat() + "\n")
                bars.to_csv(stream)
                stream.close()
                temp_path.replace(path)
            finally:
                temp_path.unlink(missing_ok=True)
    return bars, fetched


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    schedule = {}
    for month_start in month_starts:
        signal_index = month_start - 1
        fill_index = signal_index + lag
        if fill_index < len(dates) and dates[fill_index] >= start:
            schedule[dates[fill_index]] = dates[signal_index]
    return schedule


def optimal_weights(window, annualization, params):
    daily = window.to_numpy()
    expected = annualization * daily.mean(axis=0)
    cov = annualization * np.cov(daily, rowvar=False, ddof=1)
    mean_error_var = annualization * np.diag(cov) / len(daily)
    risk_aversion = params.risk_aversion
    df = params.wishart_df
    # Keep the Wishart moment inside its finite domain, with room for numerical error.
    limit = 1.0 - 1e-6

    def objective(weights):
        cov_weights = cov @ weights
        mean_uncertainty = mean_error_var * weights
        value = -expected @ weights + 0.5 * risk_aversion * (weights @ mean_uncertainty)
        gradient = -expected + risk_aversion * mean_uncertainty
        variance = weights @ cov_weights
        if df is None:
            return value + 0.5 * risk_aversion * variance, gradient + risk_aversion * cov_weights

        ratio = risk_aversion**2 * variance / df
        bounded_ratio = min(ratio, limit)
        # The tangent extension keeps trial evaluations finite outside the constraint.
        log_penalty = -np.log1p(-bounded_ratio) + (ratio - bounded_ratio) / (1 - bounded_ratio)
        value += df / (2 * risk_aversion) * log_penalty
        gradient += risk_aversion * cov_weights / (1 - bounded_ratio)
        return value, gradient

    constraints = [{"type": "ineq", "fun": lambda weights: 1 - weights.sum(),
                    "jac": lambda weights: -np.ones_like(weights)}]
    if df is not None:
        scaled_cov = risk_aversion**2 / df * cov
        constraints.append({"type": "ineq", "fun": lambda weights: limit - weights @ scaled_cov @ weights,
                            "jac": lambda weights: -2 * (scaled_cov @ weights)})
    result = minimize(objective, np.zeros(len(expected)), jac=True, method="SLSQP",
                      bounds=[(0.0, 1.0)] * len(expected), constraints=constraints,
                      options={"ftol": 1e-11, "maxiter": 200})
    if not result.success or any(rule["fun"](result.x) < -1e-8 for rule in constraints):
        raise RuntimeError(f"Optimization failed at {window.index[-1].date()}: {result.message}")
    weights = np.maximum(result.x, 0.0)
    return weights / max(1.0, weights.sum())


def make_targets(returns, schedule, cfg, params):
    targets = {}
    lookback = cfg["lookback_sessions"]
    for fill_date, signal_date in schedule.items():
        window = returns.loc[:signal_date].tail(lookback)
        if len(window) != lookback or window.isna().any().any():
            raise ValueError(f"Insufficient complete history at {signal_date.date()}")
        targets[fill_date] = optimal_weights(window, cfg["annualization_sessions"], params)
    return targets


def rebalance(positions, cash, opening, target, params):
    marked = positions * opening
    liquid_value = cash + marked.sum()
    deltas = liquid_value * target - marked
    deltas[np.abs(deltas) <= 1e-8 * liquid_value] = 0.0
    sells = np.maximum(-deltas, 0.0)
    buys = np.maximum(deltas, 0.0)
    commission = params.commission_bps * 1e-4
    slippage = params.slippage_bps * 1e-4
    cash += sells.sum() * (1 - slippage) * (1 - commission)
    required = buys.sum() * (1 + slippage) * (1 + commission)
    if required > cash:
        buys *= cash / required
        required = cash
    cash -= required
    # Subtract sales in marked dollars before converting back to split-adjusted units.
    positions = (marked - sells + buys) / opening
    traded = buys + sells
    return positions, cash, traded.sum() / liquid_value, int(np.count_nonzero(traded))


def simulate(bars, targets, params, cash_delay):
    positions = np.zeros(bars["Open"].shape[1])
    cash = prior_value = 1.0
    payments = deque()
    rows = []
    for date, opening, closing, distribution in zip(
        bars.index, bars["Open"].to_numpy(), bars["Close"].to_numpy(),
        bars["Distribution"].to_numpy(), strict=True,
    ):
        # Ex-date entitlements belong to the units carried across the prior close.
        entitlement = positions @ distribution
        if entitlement > 0:
            payments.append((date + cash_delay, entitlement))
        while payments and payments[0][0] <= date:
            cash += payments.popleft()[1]

        turnover, trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, trades = rebalance(positions, cash, opening, targets[date], params)
        if cash < 0 or (positions < 0).any():
            raise RuntimeError(f"Negative cash or position at {date.date()}")
        closing_value = cash + positions @ closing + sum(amount for _, amount in payments)
        rows.append((closing_value / prior_value - 1, turnover, trades))
        prior_value = closing_value
    return pd.DataFrame(rows, index=bars.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free, annualization):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("At least two sessions are required for period metrics")
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    ann_factor = np.sqrt(annualization)
    vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": growth[-1] ** (annualization / len(returns)) - 1,
        "ann_vol": vol * ann_factor,
        "sharpe": returns.mean() / vol * ann_factor if vol > 0 else None,
        "sharpe_excess": excess.mean() / excess_vol * ann_factor if excess_vol > 0 else None,
        "max_drawdown": (growth / np.maximum.accumulate(growth) - 1).min(),
        "total_return": growth[-1] - 1,
        "turnover": daily_results["turnover"].mean() * annualization,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, split, annualization):
    insample = daily_results.index <= split
    return {"is": metrics(daily_results.loc[insample], risk_free, annualization),
            "oos": metrics(daily_results.loc[~insample], risk_free, annualization),
            "full": metrics(daily_results, risk_free, annualization)}


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    universe = cfg["universe"]
    cash_proxy = cfg["risk_free_ticker"]
    data_start, start, split, end = (
        pd.Timestamp(cfg[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    annualization = cfg["annualization_sessions"]
    lag = cfg["signal_lag_sessions"]
    cash_delay = pd.Timedelta(days=cfg["distribution_cash_delay_days"])
    base = Parameters(**{key: float(cfg[key]) for key in Parameters.__dataclass_fields__})
    robustness = cfg["robustness"]
    variants = [(f"wishart_df={df:g}", replace(base, wishart_df=df)) for df in robustness["wishart_df"]]
    variants += [(f"risk_aversion={a:g}", replace(base, risk_aversion=a)) for a in robustness["risk_aversion"]]
    variants += [
        ("mean_variance_limit", replace(base, wishart_df=None)),
        ("higher_cost", replace(base, commission_bps=robustness["high_commission_bps"],
                                 slippage_bps=robustness["high_slippage_bps"])),
    ]
    if (not data_start < start < split < end or len(set([*universe, cash_proxy])) != len(universe) + 1
            or len(universe) < 2 or cfg["lookback_sessions"] <= len(universe)
            or annualization < 1 or not isinstance(lag, int) or lag < 1 or cash_delay.days < 1):
        raise ValueError("Invalid dates, symbols, lookback, annualization, or lag")
    for params in [base, *(params for _, params in variants)]:
        if (not np.isfinite(params.risk_aversion) or params.risk_aversion <= 0
                or not 0 <= params.commission_bps < 10000 or not 0 <= params.slippage_bps < 10000
                or (params.wishart_df is not None
                    and (not np.isfinite(params.wishart_df) or params.wishart_df <= len(universe) - 1))):
            raise ValueError(f"Invalid model parameters: {params}")

    bars, fetched = load_market([*universe, cash_proxy], data_start, end)
    total_returns = (bars["Close"] + bars["Distribution"]) / bars["Close"].shift(1) - 1
    risk_free = total_returns[cash_proxy]
    universe_bars = bars.loc[:, pd.IndexSlice[:, universe]]
    trading_bars = universe_bars.loc[start:end]
    if trading_bars.empty or not np.isfinite(risk_free.loc[trading_bars.index]).all():
        raise ValueError("Missing trading sessions or BIL returns")

    is_bars = universe_bars.loc[:split]
    is_trading_bars = is_bars.loc[start:]
    is_returns = total_returns.loc[:split, universe]
    is_schedule = monthly_schedule(is_bars.index, start, lag)
    print(f"DATA_FETCHED_AT: {fetched.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC; explicit ex-date distributions")
    print("ROBUSTNESS (IS ONLY)")
    for label, params in variants:
        targets = make_targets(is_returns, is_schedule, cfg, params)
        variant_results = simulate(is_trading_bars, targets, params, cash_delay)
        print(label, json.dumps(metrics(variant_results, risk_free.loc[:split], annualization), allow_nan=False))

    schedule = monthly_schedule(bars.index, start, lag)
    targets = make_targets(total_returns[universe], schedule, cfg, base)
    official = simulate(trading_bars, targets, base, cash_delay)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark = simulate(trading_bars, dict.fromkeys(schedule, equal_weights), base, cash_delay)
    official_metrics = period_metrics(official, risk_free, split, annualization)
    benchmark_metrics = period_metrics(benchmark, risk_free, split, annualization)
    if min(official_metrics[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("No official fills in one or more periods")

    results = {
        "strategy": cfg["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date()),
                       "warmup_start": str(bars.index[0].date())},
        **official_metrics,
        "benchmark": {"name": "same_universe_equal_weight_monthly", **benchmark_metrics},
    }
    for period, values in official_metrics.items():
        print(period.upper(), json.dumps(values, allow_nan=False))
    print("BENCHMARK", json.dumps(results["benchmark"], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

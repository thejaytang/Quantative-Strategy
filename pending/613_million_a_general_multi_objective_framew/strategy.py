#!/usr/bin/env python3
"""Equity-only adaptation of Deng, Wang, Zhao and Zheng (2024).

Paper: https://arxiv.org/abs/2412.03038
Author artifact (no stated code license): https://github.com/LIWEIDENG0830/MILLION
Minimum-variance reference (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
Package reference: https://pypi.org/project/pyportfolioopt/
Related implementation:
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
Research references only. Implementation written independently.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False split-normalized OHLC with ex-date "
    "distributions reinvested at the open"
)
FIELDS = ("Open", "Close", "Dividends", "Capital Gains")


@dataclass(frozen=True)
class Specification:
    feature_days: int
    training_sessions: int
    forecast_sessions: int
    covariance_sessions: int
    ridge_alpha: float
    max_weight: float
    target_volatility: float
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, asset_count):
        if min(self.feature_days, self.covariance_sessions, self.training_sessions) < 2:
            raise ValueError("Feature, covariance and training windows need at least two sessions")
        if min(self.lag_sessions, self.forecast_sessions) < 1:
            raise ValueError("Execution lag and forecast horizon must be positive")
        if not 1 / asset_count <= self.max_weight <= 1:
            raise ValueError("Asset cap is incompatible with full investment")
        if min(self.cost_bps, self.slippage_bps) < 0 or self.friction >= 1:
            raise ValueError("Invalid commission or slippage")
        if self.target_volatility <= 0 or self.ridge_alpha <= 0:
            raise ValueError("Risk target and Ridge penalty must be positive")


def check_prices(prices, symbols, start, end):
    if (
        prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing
        or prices.index[0] < start or prices.index[-1] > end
        or prices.index[0] - start > pd.Timedelta(days=7)
        or end - prices.index[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo price history does not cover the requested dates")
    values = prices.loc[:, pd.MultiIndex.from_product([FIELDS, symbols])].to_numpy()
    if not np.isfinite(values).all() or (values[:, :2 * len(symbols)] <= 0).any():
        raise ValueError("Yahoo price history contains missing or invalid daily bars")


def download_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    key = sha256(repr((symbols, str(start.date()), str(end.date()))).encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_daily_v1_{key}.csv"
    if path.is_file():
        with path.open() as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
        check_prices(prices, symbols, start, end)
        return prices, fetched_at

    columns = pd.MultiIndex.from_product([FIELDS, symbols], names=["Price", "Ticker"])
    with TemporaryDirectory(prefix="yahoo_transport_", dir=CACHE) as transport_cache:
        yf.set_tz_cache_location(transport_cache)
        for attempt in range(2):
            raw = yf.download(
                symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                ignore_tz=True, threads=False, progress=False, timeout=12,
            ).sort_index()
            prices = raw.reindex(columns=columns)
            for field in FIELDS[2:]:
                prices[field] = prices[field].fillna(0.0)
            try:
                check_prices(prices, symbols, start, end)
            except ValueError:
                if attempt == 1:
                    raise
            else:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as stream:
        staged = Path(stream.name)
        try:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream)
            stream.flush()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)
    return prices, fetched_at


def price_relatives(prices):
    opens = prices["Open"]
    closes = prices["Close"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    overnight = (opens + distributions).div(closes.shift(1))
    intraday = closes.div(opens)
    if (overnight.iloc[1:] <= 0).any().any():
        raise ValueError("A corporate action produced a nonpositive overnight relative")
    return overnight, intraday


def make_panel(overnight, intraday, spec):
    close_growth = overnight * intraday
    close_index = close_growth.cumprod()
    momentum = close_index.pct_change(spec.feature_days, fill_method=None)
    volatility = (close_growth - 1).rolling(spec.feature_days).std()
    features = np.stack(
        [factor.sub(factor.mean(axis=1), axis=0) for factor in (momentum, volatility)],
        axis=-1,
    )

    open_growth = intraday.shift(1) * overnight
    open_index = open_growth.cumprod()
    delay = spec.lag_sessions + spec.forecast_sessions
    forward = open_index.shift(-delay).div(open_index.shift(-spec.lag_sessions)) - 1
    labels = forward.sub(forward.mean(axis=1), axis=0).to_numpy()
    return features, labels, close_growth - 1


def fit_forecaster(features, labels, fit_index, spec):
    # The newest label must end at or before the fit date's open.
    stop = fit_index - spec.lag_sessions - spec.forecast_sessions + 1
    start = stop - spec.training_sessions
    if start < 0:
        raise ValueError("Extend prehistory to cover the rolling fit window")
    predictors = features[start:stop].reshape(-1, features.shape[-1])
    responses = labels[start:stop].ravel()
    if not np.isfinite(predictors).all() or not np.isfinite(responses).all():
        raise ValueError("Incomplete training panel. Check warm-up and label maturity")
    return make_pipeline(StandardScaler(), Ridge(alpha=spec.ridge_alpha)).fit(predictors, responses)


def allocation(scores, covariance, spec):
    count = len(scores)
    ranking = np.argsort(-scores, kind="stable")
    high_return = np.empty(count)
    high_return[ranking] = np.clip(1.0 - np.arange(count) * spec.max_weight, 0, spec.max_weight)

    def variance(weights):
        return float(weights @ covariance @ weights)

    optimum = minimize(
        variance, np.full(count, 1.0 / count), jac=lambda weights: 2 * covariance @ weights,
        method="SLSQP", bounds=[(0, spec.max_weight)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not optimum.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {optimum.message}")
    low_risk = optimum.x
    target = spec.target_volatility ** 2
    minimum = variance(low_risk)
    if target <= minimum:
        return low_risk, target < minimum
    if target >= variance(high_return):
        return high_return, False

    direction = high_return - low_risk
    mix = brentq(lambda share: variance(low_risk + share * direction) - target, 0, 1)
    return low_risk + mix * direction, False


def monthly_targets(overnight, intraday, first_day, is_end, spec):
    dates = overnight.index
    features, labels, daily_returns = make_panel(overnight, intraday, spec)
    months = dates.to_period("M")
    first_of_month = np.r_[False, months[1:] != months[:-1]]
    fills = np.flatnonzero(first_of_month & (dates >= first_day))
    last_is_index = dates.searchsorted(is_end, side="right") - 1

    model = None
    previous_fit = -1
    risk_floor_hits = 0
    targets = {}
    for fill in fills:
        decision = fill - spec.lag_sessions
        cutoff = min(decision, last_is_index)
        if cutoff != previous_fit:
            model = fit_forecaster(features, labels, cutoff, spec)
            previous_fit = cutoff
        scores = model.predict(features[decision])
        risk_window = daily_returns.iloc[decision + 1 - spec.covariance_sessions:decision + 1]
        if len(risk_window) != spec.covariance_sessions or risk_window.isna().any().any():
            raise ValueError("Incomplete covariance window")
        covariance = risk_window.cov().to_numpy() * SESSIONS_PER_YEAR
        weights, risk_floor_hit = allocation(scores, covariance, spec)
        targets[dates[fill]] = weights
        risk_floor_hits += risk_floor_hit
    return targets, risk_floor_hits


def rebalance(open_positions, cash, target, friction):
    opening_value = float(open_positions.sum() + cash)

    def value_after_costs(value):
        traded = np.abs(target * value - open_positions).sum()
        return value + friction * traded - opening_value

    investable = brentq(value_after_costs, 0, opening_value)
    change = target * investable - open_positions
    sales = np.maximum(-change, 0)
    purchases = np.maximum(change, 0)
    available = cash + sales.sum() * (1 - friction)
    desired = purchases.sum() * (1 + friction)
    if desired > available:
        purchases *= available / desired
        cash = 0.0
    else:
        cash = available - desired
    traded = sales + purchases
    turnover = traded.sum() / opening_value
    trades = np.count_nonzero(traded > 1e-10 * opening_value)
    return open_positions - sales + purchases, cash, turnover, trades


def simulate(overnight, intraday, targets, first_day, friction):
    dates = overnight.loc[first_day:].index
    overnight_values = overnight.loc[dates].to_numpy()
    intraday_values = intraday.loc[dates].to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    records = []
    for day, overnight_change, intraday_change in zip(dates, overnight_values, intraday_values):
        open_positions = positions * overnight_change
        turnover = 0.0
        trades = 0
        if day in targets:
            open_positions, cash, turnover, trades = rebalance(
                open_positions, cash, targets[day], friction,
            )
        positions = open_positions * intraday_change
        value = positions.sum() + cash
        if cash < 0 or (positions < 0).any() or not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid portfolio state on {day.date()}")
        records.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(records, index=dates, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metrics period needs at least two sessions")
    years = len(returns) / SESSIONS_PER_YEAR
    cumulative = np.r_[1.0, np.cumprod(1 + returns)]
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(cumulative[-1] ** (1 / years) - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() * np.sqrt(SESSIONS_PER_YEAR) / vol) if vol else None,
        "sharpe_excess": (
            float(excess.mean() * np.sqrt(SESSIONS_PER_YEAR) / excess_vol) if excess_vol else None
        ),
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1).min()),
        "total_return": float(cumulative[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def periods(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    settings = yaml.safe_load((ROOT / "config.yaml").read_text())
    assets = settings["universe"]
    benchmark = settings["benchmark"]
    risk_proxy = settings["risk_free_proxy"]
    symbols = [*assets, benchmark, risk_proxy]
    if len(assets) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Universe, benchmark and risk proxy must be distinct")
    dates = settings["dates"]
    start, first_day, is_end, end = [pd.Timestamp(dates[key]) for key in (
        "data_start", "evaluation_start", "is_end", "evaluation_end",
    )]
    if not start < first_day < is_end < end:
        raise ValueError("Expected prehistory, evaluation start, IS end and evaluation end in order")
    spec = Specification(**settings["specification"])
    spec.validate(len(assets))
    alternatives = {name: replace(spec, **change) for name, change in settings["robustness"].items()}
    for alt in alternatives.values():
        alt.validate(len(assets))
    if len({spec, *alternatives.values()}) != 1 + len(alternatives):
        raise ValueError("Robustness cases must specify distinct parameter combinations")

    prices, fetched_at = download_prices(symbols, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    overnight, intraday = price_relatives(prices)
    risk_free = (overnight[risk_proxy] * intraday[risk_proxy]).sub(1)
    asset_overnight, asset_intraday = overnight[assets], intraday[assets]
    targets, risk_floor_hits = monthly_targets(asset_overnight, asset_intraday, first_day, is_end, spec)
    first_fill = min(targets)
    daily_results = simulate(asset_overnight, asset_intraday, targets, first_fill, spec.friction)
    reference = simulate(
        overnight[[benchmark]], intraday[[benchmark]], {first_fill: np.ones(1)},
        first_fill, spec.friction,
    )
    official = periods(daily_results, risk_free, is_end)
    reference_periods = periods(reference, risk_free, is_end)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Official backtest needs real simulated fills in both periods")

    print(f"ROBUSTNESS (IS only): default {json.dumps(official['is'], allow_nan=False)}")
    alt_overnight, alt_intraday = asset_overnight.loc[:is_end], asset_intraday.loc[:is_end]
    is_risk_free = risk_free.loc[:is_end]
    for name, alt in alternatives.items():
        alt_targets, _ = monthly_targets(alt_overnight, alt_intraday, first_day, is_end, alt)
        alt_results = simulate(alt_overnight, alt_intraday, alt_targets, first_fill, alt.friction)
        values = metrics(alt_results, is_risk_free)
        print(f"ROBUSTNESS (IS only): {name} {json.dumps(values, allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    print(f"RISK_TARGET_BELOW_MINIMUM: {risk_floor_hits}/{len(targets)} rebalances")
    for name, values in official.items():
        print(f"{name.upper()}: {json.dumps(values, allow_nan=False)}")
    for name, values in reference_periods.items():
        print(f"BENCHMARK {benchmark} {name.upper()}: {json.dumps(values, allow_nan=False)}")

    oos_start = daily_results.index[daily_results.index > is_end][0]
    results = {
        "strategy": settings["strategy"],
        "data_range": {"start": first_fill.date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat(),
                       "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
                       "oos_start": oos_start.date().isoformat()},
        **official,
        "benchmark": {"ticker": benchmark, **reference_periods},
    }
    print("STATUS: 已回测")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

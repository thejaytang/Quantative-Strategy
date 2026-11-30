"""Exact-cardinality cubic ETF allocation inspired by C552.

Greg Serbarinov (2026), Hyper-Adaptive Momentum Dynamics for Native Cubic
Portfolio Optimization: Avoiding Quadratization Distortion in Higher-Order
Cardinality-Constrained Search. arXiv perpetual non-exclusive license.
https://arxiv.org/abs/2603.15947
https://arxiv.org/html/2603.15947v1

Data source: Yahoo Finance public ETF daily prices and distributions via yfinance.

Research references, read for ideas only:
HAMD Community Edition (Noncommercial Research and Evaluation License v1.0)
https://github.com/symplectic-opt/hamd-community
https://raw.githubusercontent.com/symplectic-opt/hamd-community/main/hamd/core/native_cubic_hamd.py
https://raw.githubusercontent.com/symplectic-opt/hamd-community/main/LICENSE
Riskfolio-Lib Tutorial 57 (BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
CUDA-Native-HUBO (public benchmark description, solver source and license unavailable)
https://github.com/MysticCodingCat/CUDA-Native-HUBO
"""

import hashlib
import json
import math
import re
import signal
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parent
MARKET_TZ = "America/New_York"
SESSIONS_PER_YEAR = 252


def load_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    tickers = [*universe, config["risk_free"]]
    if config["risk_free"] != "BIL" or len(set(tickers)) != len(tickers):
        raise ValueError("Use distinct ETF symbols and a separate BIL series.")
    if any(not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in tickers):
        raise ValueError("Use only US-listed ETF symbols.")
    if not config["data_start"] < config["start"] <= config["is_end"] < config["end"]:
        raise ValueError("Require data_start < start <= is_end < end.")
    if config["rebalance"] != "monthly":
        raise ValueError("This strategy uses month-end signals.")
    for key, minimum in (("lookback_sessions", 20), ("lag_sessions", 1),
                         ("distribution_cash_lag_sessions", 1), ("cardinality", 3)):
        if type(config[key]) is not int or config[key] < minimum:
            raise ValueError(f"{key} must be an integer of at least {minimum}.")
    cardinality = config["cardinality"]
    if len(universe) > 25 or not cardinality < len(universe) or math.comb(len(universe), cardinality) > 100_000:
        raise ValueError("Exact enumeration requires at most 25 ETFs and 100,000 distinct proper subsets.")
    if not 0 <= config["covariance_diagonal_weight"] <= 1:
        raise ValueError("Covariance diagonal weight must be in [0, 1].")
    gamma = config["risk_aversion"]
    if not math.isfinite(gamma) or gamma <= 0:
        raise ValueError("Risk aversion must be positive and finite.")
    robustness = config["robustness"]
    cubic_weights = [config["cubic_weight"], *robustness["cubic_weights"]]
    if (cubic_weights[0] <= 0 or len(set(cubic_weights)) != len(cubic_weights)
            or any(not math.isfinite(weight) or weight < 0 for weight in cubic_weights)
            or 0 not in cubic_weights[1:] or len(cubic_weights) < 4):
        raise ValueError("Use a positive default cubic weight, at least two sensitivities and a zero-cubic control.")
    cost, slip, multiplier = config["cost_bps"], config["slippage_bps"], robustness["friction_multiplier"]
    if not (cost > 0 and slip > 0 and multiplier > 1 and (cost + slip) * multiplier < 10_000):
        raise ValueError("Use positive costs and slippage, with stressed friction below 100%.")
    return config


# --- DATA FETCH (network) ---
class YahooChart:
    """Use the public chart endpoint with yfinance's daily history parser."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=12):
        prefix = "https://query2.finance.yahoo.com/v8/finance/chart/"
        if not url.startswith(prefix):
            raise ValueError("Only Yahoo Finance public chart requests are supported.")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo Finance returned HTTP {response.status_code} for {url}.")
        return response

    cache_get = get


def fetch_data(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = f"yfinance-daily-raw-with-actions-v1/{','.join(tickers)}/{start}/{end}"
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"prices_{digest}.csv"
    if not snapshot.exists():
        import yfinance as yf
        from yfinance._http import new_session
        from yfinance.scrapers.history import PriceHistory

        yf.config.debug.hide_exceptions = False
        tables = {}
        with new_session() as session:
            transport = YahooChart(session)
            for ticker in tickers:
                history = PriceHistory(transport, ticker, MARKET_TZ, session=session)
                bars = history.history(start=start, end=end + timedelta(days=1), interval="1d",
                                       auto_adjust=False, actions=True, repair=False, keepna=True,
                                       timeout=12)
                if bars.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}.")
                tables[ticker] = bars
        # Archive the original table fields before any price or event calculations.
        raw = pd.concat(tables, axis=1, names=["Ticker", "Field"])
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                stream.write(raw.to_csv().encode("utf-8"))
                stream.flush()
                temporary.replace(snapshot)
            finally:
                temporary.unlink(missing_ok=True)

    with snapshot.open("rb") as stream:
        prefix = "# fetched_at="
        header = stream.readline().decode("utf-8").strip()
        if not header.startswith(prefix) or datetime.fromisoformat(header[len(prefix):]).tzinfo is None:
            raise ValueError("Price snapshot requires a timezone-aware fetch timestamp.")
        raw = pd.read_csv(stream, header=[0, 1], index_col=0)
    return raw, header[len(prefix):]


# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    bill_returns: np.ndarray


def prepare_market(raw, config):
    dates = pd.to_datetime(raw.index, utc=True, format="mixed").tz_convert(MARKET_TZ).tz_localize(None)
    if dates.empty or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Expected ordered and distinct market sessions.")
    start, end = config["data_start"], config["end"]
    if not (start <= dates[0].date() <= start + timedelta(days=7)
            and end - timedelta(days=7) <= dates[-1].date() <= end):
        raise ValueError("Price snapshot does not cover the configured interval.")
    tickers = [*config["universe"], config["risk_free"]]
    opens = raw.xs("Open", axis=1, level=1).loc[:, tickers].to_numpy(dtype=float)
    closes = raw.xs("Close", axis=1, level=1).loc[:, tickers].to_numpy(dtype=float)
    distributions = raw.xs("Dividends", axis=1, level=1).loc[:, tickers].to_numpy(dtype=float)
    if "Capital Gains" in raw.columns.get_level_values(1):
        distributions = distributions + raw.xs("Capital Gains", axis=1, level=1).reindex(
            columns=tickers, fill_value=0.0).to_numpy(dtype=float)
    for field, values, invalid in (("open", opens, opens <= 0), ("close", closes, closes <= 0),
                                   ("distribution", distributions, distributions < 0)):
        bad = np.argwhere(~np.isfinite(values) | invalid)
        if len(bad):
            row, col = bad[0]
            raise ValueError(f"Invalid {field} for {tickers[col]} on {dates[row].date()}.")
    # Ex-date distributions belong to the interval from the preceding close.
    returns = np.full_like(closes, np.nan)
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1.0
    return Market(dates, opens[:, :-1], closes[:, :-1], distributions[:, :-1], returns[:, :-1], returns[:, -1])


class CubicOptimizer:
    def __init__(self, universe_size, cardinality):
        self.supports = np.array(list(combinations(range(universe_size), cardinality)))
        local_triples = np.array(list(combinations(range(cardinality), 3)))
        self.triples = np.moveaxis(self.supports[:, local_triples], -1, 0)
        self.universe_size = universe_size
        self.cardinality = cardinality

    def components(self, window, config):
        mean = window.mean(axis=0)
        centered = window - mean
        covariance = centered.T @ centered / len(window)
        shrink = config["covariance_diagonal_weight"]
        covariance = (1 - shrink) * covariance + shrink * np.diag(np.diag(covariance))
        third_moment = np.einsum("ti,tj,tk->ijk", centered, centered, centered, optimize=True) / len(window)
        negative_coskew = np.maximum(-third_moment, 0)

        support = self.supports
        count = self.cardinality
        expected = mean[support].mean(axis=1)
        variance = covariance[support[:, :, None], support[:, None, :]].sum(axis=(1, 2)) / count**2
        downside = negative_coskew[tuple(self.triples)].sum(axis=1) / count**3
        gamma = config["risk_aversion"]
        return -expected + gamma / 2 * variance, gamma**2 * downside

    def select(self, components, cubic_weight):
        quadratic, cubic = components
        best = np.argmin(quadratic + cubic_weight * cubic)
        weights = np.zeros(self.universe_size)
        weights[self.supports[best]] = 1 / self.cardinality
        return weights


def month_end_signals(market, config, optimizer, end):
    stop = market.dates.searchsorted(pd.Timestamp(end), side="right")
    months = market.dates[:stop].to_period("M")
    start = market.dates.searchsorted(pd.Timestamp(config["start"]))
    lookback = config["lookback_sessions"]
    signals = {}
    # The next calendar month on the session schedule identifies the preceding month-end.
    for close in np.flatnonzero(months[:-1] != months[1:]):
        fill = close + config["lag_sessions"]
        if start <= fill < stop:
            if close < lookback:
                raise ValueError("Insufficient history before the first actionable month-end.")
            window = market.returns[close + 1 - lookback:close + 1]
            signals[fill] = optimizer.components(window, config)
    return signals


def rebalance(open_positions, cash, weights, friction):
    available = float(open_positions.sum() + cash)
    lower, upper = 0.0, available
    # Solve for fully invested target dollars after both sides' proportional friction.
    # The lower bracket stays affordable at every step.
    for _ in range(48):
        trial = (lower + upper) / 2
        gross = np.abs(trial * weights - open_positions).sum()
        if trial + friction * gross <= available:
            lower = trial
        else:
            upper = trial
    target = lower * weights
    notionals = np.abs(target - open_positions)
    remaining = available - target.sum() - friction * notionals.sum()
    if remaining < -1e-12 * available:
        raise ArithmeticError("Rebalance exceeded available cash.")
    return target, max(remaining, 0.0), notionals


def simulate(market, targets, config, end, cost_multiplier=1.0):
    cost = config["cost_bps"] * cost_multiplier / 10_000
    slippage = config["slippage_bps"] * cost_multiplier / 10_000
    payout_lag = config["distribution_cash_lag_sessions"]
    start = market.dates.searchsorted(pd.Timestamp(config["start"]))
    stop = market.dates.searchsorted(pd.Timestamp(end), side="right")
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    pending = 0.0
    releases = np.zeros(stop + payout_lag)
    daily_results = []

    for day in range(start, stop):
        release = releases[day]
        cash += release
        payout = float(positions @ market.distributions[day])
        releases[day + payout_lag] += payout
        pending += payout - release

        turnover = 0.0
        trades = 0
        if day in targets:
            open_price = market.opens[day]
            open_positions = positions * open_price
            open_value = open_positions.sum() + cash + pending
            target, cash, notionals = rebalance(open_positions, cash, targets[day], cost + slippage)
            positions = target / open_price
            turnover = float(notionals.sum() / open_value)
            trades = int(np.count_nonzero(notionals > 1e-10 * open_value))

        value = float(positions @ market.closes[day] + cash + pending)
        if not math.isfinite(value) or value <= 0 or cash < 0:
            raise ArithmeticError("Invalid portfolio value or cash balance.")
        daily_results.append((value / previous_value - 1, market.bill_returns[day], turnover, trades))
        previous_value = value

    return pd.DataFrame(daily_results, index=market.dates[start:stop],
                        columns=["return", "bill_return", "turnover", "trades"])


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("Each evaluation period needs at least two sessions.")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["bill_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = math.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annualizer * daily_vol),
        "sharpe": float(annualizer * returns.mean() / daily_vol) if daily_vol else 0.0,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = load_config()
    universe = config["universe"]
    raw, fetched_at = fetch_data([*universe, config["risk_free"]], config["data_start"], config["end"])
    market = prepare_market(raw, config)
    optimizer = CubicOptimizer(len(universe), config["cardinality"])
    is_end, end = config["is_end"], config["end"]
    cutoff = pd.Timestamp(is_end)
    base_weight = config["cubic_weight"]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, explicit ex-date cash distributions")
    print("ROBUSTNESS (IS only)")
    is_signals = month_end_signals(market, config, optimizer, is_end)
    settings = [(weight, 1.0) for weight in config["robustness"]["cubic_weights"]]
    settings.append((base_weight, config["robustness"]["friction_multiplier"]))
    trials = 0
    for cubic_weight, friction_multiplier in settings:
        targets = {day: optimizer.select(scores, cubic_weight) for day, scores in is_signals.items()}
        trial = simulate(market, targets, config, is_end, friction_multiplier)
        trials += 1
        print(f"  cubic_weight={cubic_weight:g}, friction_multiplier={friction_multiplier:g} "
              + json.dumps(metrics(trial), allow_nan=False))

    signals = month_end_signals(market, config, optimizer, end)
    official = simulate(market, {day: optimizer.select(scores, base_weight) for day, scores in signals.items()},
                        config, end)
    trials += 1
    equal_weights = np.full(len(universe), 1 / len(universe))
    baseline = simulate(market, dict.fromkeys(signals, equal_weights), config, end)
    in_sample = metrics(official.loc[:cutoff])
    out_of_sample = metrics(official.loc[official.index > cutoff])
    full = metrics(official)
    benchmark = {"name": "monthly equal weight (same ETF universe)", **metrics(baseline)}
    if in_sample["n_trades"] == 0 or out_of_sample["n_trades"] == 0:
        raise RuntimeError("Official run requires simulated fills in both periods.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    for label, values in (("IS", in_sample), ("OOS", out_of_sample), ("FULL", full), ("BENCHMARK", benchmark)):
        print(f"{label}: " + json.dumps(values, allow_nan=False))
    print("已回测，待审")
    result = {"strategy": config["strategy"],
              "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
              "is": in_sample, "oos": out_of_sample, "full": full, "benchmark": benchmark}
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

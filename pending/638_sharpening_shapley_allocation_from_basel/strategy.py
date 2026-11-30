"""Monthly ETF allocation using historical expected shortfall and exact Shapley values.

Paper: Marco Scaringi and Marco Bianchetti (2025), https://arxiv.org/abs/2511.12391
Related implementations consulted for ideas. The strategy code is independently written.
https://github.com/11D-Beyonder/double-quant (GPL-3.0)
https://github.com/11D-Beyonder/double-quant/blob/main/docs/application/risk.md
https://pypi.org/project/double-quant/
https://github.com/PrincetonUniversity/shapley_allocations/blob/main/shapley_allocations/shapley/shapley.py
https://www.quantconnect.com/docs/v2/research-environment/indicators/custom-indicators
https://pypi.org/project/riskfolio-lib/
https://github.com/skfolio/skfolio/blob/main/docs/user_guide/optimization.rst
"""

import gzip
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from math import comb, sqrt
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    confidence: float
    risk_floor_fraction: float

    def __post_init__(self):
        if (type(self.lookback_sessions) is not int or self.lookback_sessions < 2
                or not 0.5 <= self.confidence < 1 or not 0 < self.risk_floor_fraction <= 1):
            raise ValueError("Invalid lookback, ES confidence, or risk floor")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if (type(self.lag_sessions) is not int or self.lag_sessions < 1
                or not 0 <= self.cost_bps < 10_000 or not 0 <= self.slippage_bps < 10_000):
            raise ValueError("Execution requires a positive session lag and valid basis-point charges")


def validate_prices(prices, symbols, start, end):
    columns = pd.MultiIndex.from_product([["Open", "Close"], symbols])
    prices = prices.reindex(columns=columns)
    dates = prices.index
    if (prices.empty or not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique
            or not dates.is_monotonic_increasing or dates[0] < start or dates[-1] > end
            or dates[0] - start > pd.Timedelta(days=4) or end - dates[-1] > pd.Timedelta(days=4)
            or (dates.day_of_week > 4).any() or (dates[1:] - dates[:-1] > pd.Timedelta(days=5)).any()):
        raise ValueError("Invalid calendar or incomplete range in yfinance daily data")
    invalid = (~np.isfinite(prices) | (prices <= 0)).any()
    if invalid.any():
        raise ValueError(f"Missing or invalid yfinance prices: {list(invalid[invalid].index)}")
    return prices


def load_prices(symbols, start, end):
    symbols = sorted(symbols)
    identity = f"adjusted-open-close-v1|{','.join(symbols)}|{start:%Y-%m-%d}|{end:%Y-%m-%d}"
    key = sha256(identity.encode()).hexdigest()[:16]
    snapshot = CACHE_DIR / f"yfinance_adjusted_{key}.csv.gz"
    if snapshot.exists():
        with gzip.open(snapshot, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return validate_prices(prices, symbols, start, end), fetched_at

    CACHE_DIR.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE_DIR, prefix=".yfinance-") as session_cache:
        yf.set_tz_cache_location(session_cache)
        prices = yf.download(
            symbols, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(), interval="1d",
            auto_adjust=True, repair=False, keepna=True, ignore_tz=True, multi_level_index=True,
            progress=False, threads=4, timeout=12,
        )
    if prices is None or prices.empty:
        raise RuntimeError("Yahoo Finance returned no usable daily bars")
    fetched_at = datetime.now(timezone.utc)
    prices = validate_prices(prices, symbols, start, end)
    with NamedTemporaryFile(dir=CACHE_DIR, delete=False) as staged:
        pending = Path(staged.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8") as target:
            target.write(fetched_at.isoformat() + "\n")
            prices.to_csv(target, index_label="Date")
        pending.replace(snapshot)
    finally:
        pending.unlink(missing_ok=True)
    return prices, fetched_at


class ShapleyCoalitions:
    def __init__(self, size):
        player_bits = 1 << np.arange(size)
        subsets = np.arange(1 << size)
        members = (subsets[:, None] & player_bits) != 0
        self.exposures = members.astype(float) / size
        self.without_player = np.stack([subsets[~present] for present in members.T])
        self.with_player = self.without_player | player_bits[:, None]
        weights_by_size = np.array([1 / (size * comb(size - 1, k)) for k in range(size)])
        self.marginal_weights = weights_by_size[members.sum(axis=1)[self.without_player]]

    def contributions(self, window, confidence):
        losses = -np.einsum("si,ti->st", self.exposures, window)
        tail_mass = (1 - confidence) * len(window)
        full_days = int(tail_mass)
        boundary = len(window) - full_days - 1
        partitioned = np.partition(losses, boundary, axis=1)
        tail_sums = partitioned[:, boundary + 1:].sum(axis=1)
        tail_sums += (tail_mass - full_days) * partitioned[:, boundary]
        es = tail_sums / tail_mass
        changes = es[self.with_player] - es[self.without_player]
        contributions = (self.marginal_weights * changes).sum(axis=1)
        if not np.isclose(contributions.sum(), es[-1], rtol=1e-10, atol=1e-13):
            raise ArithmeticError("Shapley contributions must sum to the full-portfolio ES")
        return contributions


def inverse_risk_weights(contributions, floor_fraction):
    positive = np.maximum(contributions, 0.0)
    total = positive.sum()
    if total == 0:
        return np.full(len(positive), 1.0 / len(positive))
    risk_shares = positive / total
    inverse = 1.0 / np.maximum(risk_shares, floor_fraction / len(risk_shares))
    return inverse / inverse.sum()


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    first_row = dates.searchsorted(start)
    return [(row, row + lag) for row in month_ends if first_row <= row + lag < len(dates)]


def make_targets(closes, schedule, model, coalitions):
    close_returns = closes.pct_change(fill_method=None).to_numpy()
    targets = {}
    for signal_row, fill_row in schedule:
        first_return = signal_row - model.lookback_sessions + 1
        if first_return < 1:
            raise ValueError("Insufficient price warm-up before the first signal")
        window = close_returns[first_return:signal_row + 1]
        contributions = coalitions.contributions(window, model.confidence)
        targets[fill_row] = inverse_risk_weights(contributions, model.risk_floor_fraction)
    return targets


def rebalance(positions, cash, target, sell_proceeds, buy_cost):
    value_at_open = positions.sum() + cash
    delta = value_at_open * target - positions
    tolerance = value_at_open * 1e-12
    sells = np.where(delta < -tolerance, -delta, 0.0)
    buys = np.where(delta > tolerance, delta, 0.0)
    cash += sells.sum() * sell_proceeds

    buy_budget = buys.sum() * buy_cost
    if buy_budget > cash:
        buys *= cash / buy_budget
    buys[buys <= tolerance] = 0.0
    cash -= buys.sum() * buy_cost
    if cash < -tolerance:
        raise ArithmeticError("Simulated fills exhausted available cash")

    positions = positions - sells + buys
    gross_fills = sells.sum() + buys.sum()
    n_trades = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, max(0.0, cash), gross_fills / value_at_open, n_trades


def simulate(opens, closes, start, targets, execution):
    first_row = closes.index.searchsorted(start)
    if first_row == 0 or first_row == len(closes):
        raise ValueError("Performance start requires a preceding close and a session to simulate")
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    fee = execution.cost_bps / 10_000
    slippage = execution.slippage_bps / 10_000
    sell_proceeds = (1 - slippage) * (1 - fee)
    buy_cost = (1 + slippage) * (1 + fee)

    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row in range(first_row, len(closes)):
        positions *= open_prices[row] / close_prices[row - 1]
        turnover = n_trades = 0
        if row in targets:
            positions, cash, turnover, n_trades = rebalance(
                positions, cash, targets[row], sell_proceeds, buy_cost,
            )
        positions *= close_prices[row] / open_prices[row]
        value_at_close = positions.sum() + cash
        daily_results.append((value_at_close / previous_value - 1, turnover, n_trades))
        previous_value = value_at_close
    return pd.DataFrame(daily_results, index=closes.index[first_row:],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("A performance period needs at least two days of aligned returns")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    drawdowns = growth / np.maximum.accumulate(growth) - 1
    scale = sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(scale * volatility),
        "sharpe": float(scale * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(scale * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(drawdowns.min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def periods(daily_results, risk_free, split):
    in_sample = daily_results.index < split
    return {"is": metrics(daily_results.loc[in_sample], risk_free),
            "oos": metrics(daily_results.loc[~in_sample], risk_free),
            "full": metrics(daily_results, risk_free)}


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    strategy = config["strategy"]
    symbols = config["universe"]
    bills = config["risk_free"]
    dates = {name: pd.Timestamp(day) for name, day in config["dates"].items()}
    start, split = dates["start"], dates["oos_start"]
    if not dates["history_start"] < start < split <= dates["end"]:
        raise ValueError("Require chronological warm-up, IS and OOS dates")
    if not 2 <= len(symbols) <= 12 or len(set(symbols)) != len(symbols) or bills in symbols or bills != "BIL":
        raise ValueError("Specify 2–12 distinct ETF symbols and use BIL separately")

    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robust = config["robustness"]
    variants = [
        (f"lookback_{window}", replace(model, lookback_sessions=window), execution)
        for window in robust["lookback_sessions"]
    ] + [
        (f"confidence_{confidence:g}", replace(model, confidence=confidence), execution)
        for confidence in robust["confidence"]
    ]
    multiplier = robust["cost_multiplier"]
    variants.append((f"friction_{multiplier:g}x", model, replace(
        execution, cost_bps=execution.cost_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )))

    prices, fetched_at = load_prices([*symbols, bills], dates["history_start"], dates["end"])
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted total-return Open and Close")
    opens, closes = prices["Open"][symbols], prices["Close"][symbols]
    risk_free = prices["Close"][bills].pct_change(fill_method=None)
    coalitions = ShapleyCoalitions(len(symbols))

    print("ROBUSTNESS (IS ONLY)")
    opens_is = opens.loc[opens.index < split]
    closes_is = closes.loc[closes.index < split]
    schedule_is = monthly_schedule(closes_is.index, start, execution.lag_sessions)
    default_is_targets = make_targets(closes_is, schedule_is, model, coalitions)
    default_is = simulate(opens_is, closes_is, start, default_is_targets, execution)
    print("IS default: " + json.dumps(metrics(default_is, risk_free), allow_nan=False))
    tried = {(model, execution)}
    for label, variant_model, variant_execution in variants:
        specification = (variant_model, variant_execution)
        if specification in tried:
            continue
        tried.add(specification)
        targets = make_targets(closes_is, schedule_is, variant_model, coalitions)
        result = simulate(opens_is, closes_is, start, targets, variant_execution)
        print(f"IS {label}: " + json.dumps(metrics(result, risk_free), allow_nan=False))

    schedule = monthly_schedule(closes.index, start, execution.lag_sessions)
    targets = make_targets(closes, schedule, model, coalitions)
    daily_results = simulate(opens, closes, start, targets, execution)
    pd.testing.assert_frame_equal(daily_results.loc[daily_results.index < split], default_is, check_exact=True)
    equal_weights = np.full(len(symbols), 1.0 / len(symbols))
    benchmark = simulate(opens, closes, start, dict.fromkeys(targets, equal_weights), execution)
    performance = periods(daily_results, risk_free, split)
    if any(performance[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("Expected simulated transactions in both IS and OOS")
    benchmark_performance = periods(benchmark, risk_free, split)

    print("LOOK_AHEAD_CHECK: prior-close window; lagged open sizing; market bars only; "
          "split-adjusted price ratios; standalone IS path matches official IS path")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(performance[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark_performance[period], allow_nan=False))
    result = {
        "strategy": strategy,
        "data_range": f"{daily_results.index[0].date()} to {daily_results.index[-1].date()}",
        **performance,
        "benchmark": {"name": "Same-universe monthly equal weight", **benchmark_performance},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

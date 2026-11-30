"""Dynamic ETF tail-risk allocation inspired by Jaffri et al. (2025).

Paper (arXiv non-exclusive distribution license): https://arxiv.org/abs/2501.13901
Journal version (CC BY 4.0): https://www.mdpi.com/1911-8074/18/3/158
PyPortfolioOpt reference (MIT, formulation only):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Riskfolio-Lib reference (BSD-3-Clause, formulation only):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
Data source: Yahoo Finance (https://finance.yahoo.com), via yfinance daily history.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog
import yaml


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    confidence: float
    ewma_decay: float
    mean_shrink: float
    max_weight: float
    filtered_scenarios: bool

    def validate(self, asset_count):
        if self.lookback_sessions < 30 or not 0 < self.confidence < 1:
            raise ValueError("Invalid scenario window or CVaR confidence")
        if not 0 < self.ewma_decay < 1 or not 0 <= self.mean_shrink <= 1:
            raise ValueError("Invalid EWMA decay or mean shrinkage")
        if not 1 / asset_count <= self.max_weight <= 1:
            raise ValueError("Weight cap must allow a fully invested equal-weight portfolio")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    distribution_settlement_sessions: int

    @property
    def friction(self):
        if self.cost_bps < 0 or self.slippage_bps < 0:
            raise ValueError("Cost and slippage must be nonnegative")
        rate = (self.cost_bps + self.slippage_bps) / 10_000
        if not 0 <= rate < 1:
            raise ValueError("Combined friction must be below one unit per unit traded")
        return rate


@dataclass(frozen=True)
class Prices:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def total_returns(self):
        return (self.closes + self.distributions).div(self.closes.shift()) - 1

    def through(self, end):
        return Prices(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])


# --- DATA FETCH (network) ---
def decode_snapshot(payload):
    header, csv = payload.split(b"\n", 1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError("Snapshot is missing its download timestamp")
    timestamp = header[len(prefix):].decode("ascii")
    datetime.fromisoformat(timestamp)
    raw_table = pd.read_csv(BytesIO(csv), header=[0, 1], index_col=0, parse_dates=True)
    return raw_table, timestamp


def load_raw_prices(symbols, start, end):
    from tempfile import TemporaryDirectory

    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    symbol_key = "-".join(sorted(symbols))
    snapshot = cache / f"yahoo_{start.date()}_{end.date()}_{symbol_key}.csv"
    if snapshot.is_file():
        return decode_snapshot(snapshot.read_bytes())

    with TemporaryDirectory(prefix="yahoo_", dir=cache) as temp:
        # Keep yfinance's internal timezone and service cache in this temporary directory.
        yf.set_tz_cache_location(temp)
        raw = yf.download(
            list(symbols), start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=False, actions=True, keepna=True,
            repair=False, threads=False, progress=False, timeout=8,
            group_by="column", multi_level_index=True,
        )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # A failed ticker download must not leave a reusable snapshot.
        prepare_prices(raw, symbols, start, end)
        csv = raw.to_csv(lineterminator="\n").encode("utf-8")
        payload = f"# fetched_at={fetched_at}\n".encode("ascii") + csv
        temp_csv = Path(temp) / "download.csv"
        temp_csv.write_bytes(payload)
        temp_csv.replace(snapshot)
    return decode_snapshot(payload)
# --- END DATA FETCH ---


def prepare_prices(raw, symbols, start, end):
    if raw.empty or not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo download is empty or has an invalid trading index")
    if raw.index[0] > start + pd.Timedelta(days=4) or end not in raw.index:
        raise ValueError("Yahoo download did not cover the requested dates")
    selected = raw.loc[start:end]
    required = ["Open", "Close", "Dividends", "Stock Splits"]
    for field in required:
        if field not in selected or not np.isfinite(selected[field].reindex(columns=symbols)).all().all():
            raise ValueError(f"Yahoo download is missing {field} observations")
    opens = selected["Open"].loc[:, symbols]
    closes = selected["Close"].loc[:, symbols]
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("Nonpositive price")
    distributions = selected["Dividends"].loc[:, symbols]
    if "Capital Gains" in selected:
        gains = selected["Capital Gains"].reindex(columns=symbols)
        # yfinance omits this field for symbols without capital-gain events.
        reported = gains.columns[gains.notna().any()]
        if not np.isfinite(gains[reported]).all().all():
            raise ValueError("Yahoo download has an incomplete capital-gain series")
        distributions = distributions + gains.fillna(0.0)
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Invalid distribution amount")
    return Prices(opens, closes, distributions)


def tail_risk_weights(scenarios, model):
    """Minimise expected shortfall with an expected-return floor at equal weight."""
    scenario_count, asset_count = scenarios.shape
    # Percentage points keep the linear programme well scaled.
    scenarios = scenarios * 100
    mean = scenarios.mean(axis=0)
    # Unknowns are weights, a free loss threshold, and nonnegative tail losses.
    tail_capacity = (1 - model.confidence) * scenario_count
    objective = np.r_[np.zeros(asset_count), 1.0, np.full(scenario_count, 1 / tail_capacity)]
    tail_constraints = sparse.hstack((
        sparse.csr_matrix(-scenarios),
        sparse.csr_matrix(-np.ones((scenario_count, 1))),
        -sparse.eye(scenario_count),
    ))
    return_constraint = sparse.csr_matrix(np.r_[-mean, np.zeros(1 + scenario_count)])
    result = linprog(
        objective,
        A_ub=sparse.vstack((tail_constraints, return_constraint), format="csr"),
        b_ub=np.r_[np.zeros(scenario_count), -mean.mean()],
        A_eq=sparse.csr_matrix(np.r_[np.ones(asset_count), np.zeros(scenario_count + 1)]),
        b_eq=[1.0],
        bounds=[(0, model.max_weight)] * asset_count + [(None, None)] + [(0, None)] * scenario_count,
        method="highs",
        options={"time_limit": 2.0},
    )
    if not result.success:
        raise RuntimeError(f"CVaR optimisation failed: {result.message}")
    weights = result.x[:asset_count].clip(0, model.max_weight)
    weights /= weights.sum()
    if mean @ weights < mean.mean() - 1e-7 or weights.max() > model.max_weight + 1e-7:
        raise RuntimeError("CVaR solution violates portfolio constraints")
    return weights


def signal_schedule(index, start, lag):
    first = index.searchsorted(start)
    for signal in range(first, len(index) - lag):
        if signal == first or index[signal].month != index[signal - 1].month:
            yield signal, signal + lag


def build_targets(returns, start, lag, model):
    model.validate(returns.shape[1])
    volatility = returns.pow(2).ewm(alpha=1 - model.ewma_decay, adjust=False, min_periods=21).mean()
    scale = volatility.pow(0.5).clip(lower=0.001)
    standardized = returns.div(scale.shift()) if model.filtered_scenarios else returns
    targets = {}
    for signal, fill in signal_schedule(returns.index, start, lag):
        first_row = signal - model.lookback_sessions + 1
        history = returns.iloc[max(0, first_row):signal + 1].to_numpy()
        shocks = standardized.iloc[max(0, first_row):signal + 1].to_numpy()
        if len(shocks) != model.lookback_sessions or not np.isfinite(shocks).all():
            raise ValueError(f"Insufficient signal warm-up at {returns.index[signal].date()}")
        means = history.mean(axis=0)
        means = (1 - model.mean_shrink) * means + model.mean_shrink * means.mean()
        centered = shocks - shocks.mean(axis=0)
        if model.filtered_scenarios:
            centered *= scale.iloc[signal].to_numpy()
        targets[fill] = tail_risk_weights(centered + means, model)
    return targets


def rebalance(positions, cash, open_prices, weights, rate):
    current_values = positions * open_prices
    opening_value = cash + current_values.sum()
    current_fractions = current_values / opening_value
    # Solve for the post-fee amount invested. The lower bracket stays affordable.
    low, high = 0.0, 1.0
    for _ in range(48):
        invested = (low + high) / 2
        gross = np.abs(invested * weights - current_fractions).sum()
        if invested + rate * gross <= 1:
            low = invested
        else:
            high = invested
    new_values = (opening_value * low) * weights
    trades = new_values - current_values
    gross = np.abs(trades).sum()
    remaining_cash = cash - trades.sum() - rate * gross
    if remaining_cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance exceeds available cash")
    trade_count = np.count_nonzero(np.abs(trades) > 1e-10 * opening_value)
    return new_values / open_prices, max(0.0, remaining_cash), gross / opening_value, trade_count


def simulate(prices, start, targets, execution):
    dates = prices.closes.index
    opens = prices.opens.to_numpy()
    closes = prices.closes.to_numpy()
    distributions = prices.distributions.to_numpy()
    start_row = dates.searchsorted(start)
    settlement = execution.distribution_settlement_sessions
    rate = execution.friction
    due = np.zeros(len(dates) + settlement)
    positions = np.zeros(prices.closes.shape[1])
    cash = last_value = 1.0
    daily_results = []
    for row in range(start_row, len(dates)):
        ex_date_positions = positions
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance(positions, cash, opens[row], targets[row], rate)
        due[row + settlement] = ex_date_positions @ distributions[row]
        cash += due[row]
        closing_value = cash + positions @ closes[row] + due[row + 1:row + settlement + 1].sum()
        daily_results.append((closing_value / last_value - 1, turnover, trades))
        last_value = closing_value
    return pd.DataFrame(daily_results, index=dates[start_row:], columns=["return", "turnover", "n_trades"])


def performance(daily, risk_free):
    returns = daily["return"]
    wealth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    vol = returns.std(ddof=1)
    excess = returns - risk_free.loc[daily.index]
    excess_vol = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(vol * annual_scale),
        "sharpe": float(annual_scale * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annual_scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily["turnover"].sum()),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, risk_free, is_end):
    return {
        "is": performance(daily.loc[:is_end], risk_free),
        "oos": performance(daily.loc[daily.index > is_end], risk_free),
        "full": performance(daily, risk_free),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    start_data, start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("price_start", "start", "is_end", "end")
    )
    symbols = config["universe"]
    proxy = config["risk_free_proxy"]
    all_symbols = [*symbols, proxy]
    if len(symbols) < 2 or len(set(all_symbols)) != len(all_symbols):
        raise ValueError("Choose distinct portfolio and risk-free symbols")
    if any(not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,11}", symbol) for symbol in all_symbols):
        raise ValueError("Expected simple Yahoo equity ETF symbols")
    if not start_data < start < is_end < end:
        raise ValueError("Expected ordered warm-up, start, split and end dates")
    execution = Execution(**config["execution"])
    if execution.lag_sessions < 1 or execution.distribution_settlement_sessions < 1:
        raise ValueError("Execution and distribution settlement require at least one session of lag")
    model = Model(**config["model"])

    raw, fetched_at = load_raw_prices(all_symbols, start_data, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC via yfinance auto_adjust=False;"
          " cash distributions handled separately")
    prices = prepare_prices(raw, all_symbols, start_data, end)
    risk_free = prices.total_returns()[proxy]
    prices = Prices(prices.opens[symbols], prices.closes[symbols], prices.distributions[symbols])
    index = prices.closes.index
    if not {start, is_end, end}.issubset(index):
        raise ValueError("Configured backtest boundaries must be trading dates")
    if len(index[(index >= start) & (index <= is_end)]) < 2 or len(index[index > is_end]) < 2:
        raise ValueError("Both periods need at least two trading sessions")

    official_targets = build_targets(prices.total_returns(), start, execution.lag_sessions, model)
    official = simulate(prices, start, official_targets, execution)
    equal_weights = np.full(len(symbols), 1 / len(symbols))
    benchmark_targets = {
        fill: equal_weights for _, fill in signal_schedule(index, start, execution.lag_sessions)
    }
    benchmark = simulate(prices, start, benchmark_targets, execution)
    periods = period_metrics(official, risk_free, is_end)
    benchmark_periods = period_metrics(benchmark, risk_free, is_end)
    if any(period["n_trades"] == 0 for period in periods.values()):
        raise RuntimeError("Default specification must execute trades in both sample periods")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()} (same-universe equal weight): "
              f"{json.dumps(benchmark_periods[period], allow_nan=False)}")

    print("ROBUSTNESS (IS ONLY)")
    trials = 1
    train = prices.through(is_end)
    train_returns = train.total_returns()
    train_risk_free = risk_free.loc[:is_end]
    for variant in config["robustness"]:
        trial_model = replace(model, **variant.get("model", {}))
        multiplier = variant.get("friction_multiplier", 1)
        trial_execution = replace(execution, cost_bps=execution.cost_bps * multiplier,
                                  slippage_bps=execution.slippage_bps * multiplier)
        targets = build_targets(train_returns, start, trial_execution.lag_sessions, trial_model)
        daily = simulate(train, start, targets, trial_execution)
        print(f"{variant['name']}: {json.dumps(performance(daily, train_risk_free), allow_nan=False)}")
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_SELF_CHECK: signal at close, lagged open quantities, ex-date distributions"
          " and split-adjusted prices, fixed default parameters and IS-only sensitivity")
    print("已回测")
    oos_start = official.index[official.index > is_end][0]
    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": str(official.index[0].date()),
            "end": str(official.index[-1].date()),
            "is_end": str(is_end.date()),
            "oos_start": str(oos_start.date()),
        },
        **periods,
        "benchmark": {"name": "Same-universe equal weight", **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(output, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

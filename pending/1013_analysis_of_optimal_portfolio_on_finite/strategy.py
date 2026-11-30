"""C433. Lin and SenGupta (2023), arXiv non-exclusive distribution license.
https://arxiv.org/abs/2302.06778
Data source: https://finance.yahoo.com via yfinance.

Research references, independently implemented:
https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/examples/etfs.py (GPL-3.0-or-later)
https://skfolio.org/auto_examples/online_learning/plot_1_online_covariance_forecast_evaluation.html
    (BSD-3-Clause)
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (yfinance auto_adjust=False); "
    "cash distributions on ex-date for signals and as receivables for simulation"
)


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Load the raw yfinance table and the time it was fetched."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_path = cache_dir / f"yahoo_{'-'.join(symbols)}_{start}_{end}_ohlc_actions.csv"
    if not cache_path.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as temporary:
            yf.set_tz_cache_location(temporary)
            raw = yf.download(
                list(symbols),
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                group_by="column",
                multi_level_index=True,
                ignore_tz=True,
                threads=False,
                progress=False,
                timeout=12,
            )
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                for symbol in symbols:
                    if (field, symbol) not in raw or raw[field, symbol].isna().all():
                        raise RuntimeError(f"Yahoo download lacks {field} for {symbol}")
            fetched_at = datetime.now(UTC).isoformat()
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            staging_path = Path(temporary) / "market.csv"
            staging_path.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
            staging_path.replace(cache_path)

    metadata, csv_bytes = cache_path.read_bytes().split(b"\n", 1)
    prefix = "# fetched_at="
    header = metadata.decode("utf-8")
    if not header.startswith(prefix):
        raise ValueError(f"Missing capture time in {cache_path}")
    fetched_at = header.removeprefix(prefix)
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0)
    raw.index = pd.to_datetime(raw.index, format="%Y-%m-%d")
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    returns: pd.DataFrame

    def through(self, end):
        return MarketData(
            self.opens.loc[:end], self.closes.loc[:end],
            self.distributions.loc[:end], self.returns.loc[:end],
        )


@dataclass(frozen=True)
class Model:
    covariance_sessions: int
    regression_sessions: int
    market_vol_half_life: int
    horizon_sessions: int
    risk_aversion: float
    factor_ridge: float
    max_jacobi_row_sum: float

    def __post_init__(self):
        if (min(self.covariance_sessions, self.regression_sessions) < 2
                or self.market_vol_half_life < 1 or self.horizon_sessions < 0):
            raise ValueError("Invalid rolling windows or horizon")
        if (not np.isfinite([self.risk_aversion, self.factor_ridge]).all()
                or min(self.risk_aversion, self.factor_ridge) <= 0
                or not 0 < self.max_jacobi_row_sum < 1):
            raise ValueError("Invalid utility or regularization settings")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    fee_bps: float
    slippage_bps: float
    distribution_delay_days: int

    @property
    def cost(self):
        return (self.fee_bps + self.slippage_bps) / 10_000


def prepare_data(raw, symbols, warmup_start, end):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo dates must be unique and in ascending order")
    raw = raw.loc[warmup_start:end]
    if (raw.empty or raw.index[0] > pd.Timestamp(warmup_start) + pd.Timedelta(days=7)
            or raw.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=7)):
        raise ValueError("Yahoo prices do not span the configured interval")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    for panel in (opens, closes):
        prices = panel.to_numpy()
        if not np.isfinite(prices).all() or (prices <= 0).any():
            missing = panel.index[panel.isna().any(axis=1)]
            raise ValueError(f"Incomplete or invalid Yahoo prices. Missing dates: {list(missing[:5])}")

    distributions = raw["Dividends"].loc[:, symbols].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        distributions += gains
    actions = distributions.to_numpy()
    if not np.isfinite(actions).all() or (actions < 0).any():
        raise ValueError("Incomplete or invalid Yahoo distributions")
    returns = (closes + distributions) / closes.shift(1) - 1.0
    return MarketData(opens, closes, distributions, returns)


def scheduled_signals(index, lag_sessions, start):
    """Map a fill session to the first close of its signal month."""
    months = index.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    return {
        index[i + lag_sessions]: i for i in first_sessions
        if i + lag_sessions < len(index) and index[i + lag_sessions] >= start
    }


def risk_inputs(window, max_row_sum):
    covariance = np.cov(window, rowvar=False) * SESSIONS_PER_YEAR
    vols = np.sqrt(np.diag(covariance))
    if not np.isfinite(vols).all() or (vols <= 0).any():
        raise ValueError("Nonpositive or invalid rolling volatility")
    identity = np.eye(len(vols))
    off_diagonal = covariance / np.outer(vols, vols) - identity
    np.fill_diagonal(off_diagonal, 0.0)
    # Paper Assumption 2.5 in the Jacobi matrix's weighted row-sum scale.
    row_sum = np.max(np.abs(off_diagonal) @ vols / (2.0 * vols))
    if row_sum > max_row_sum:
        off_diagonal *= max_row_sum / row_sum
    return vols, identity + off_diagonal, covariance


def risky_weights(excess, state, i, model):
    """Evaluate the first-order CRRA policy and project onto a long-only budget."""
    t = i + 1
    n = model.regression_sessions
    if t <= max(n, model.covariance_sessions):
        raise ValueError("Insufficient prices before the first signal")
    history = excess[t - n:t]
    prior_state = state[t - n - 1:t - 1]
    if len(prior_state) != n or not np.isfinite(prior_state).all():
        raise ValueError("Insufficient state history at the first signal")
    vols, correlation, covariance = risk_inputs(
        excess[t - model.covariance_sessions:t], model.max_jacobi_row_sum
    )

    center = prior_state.mean()
    scale = max(prior_state.std(), 1e-8)
    standardized = (prior_state - center) / scale
    centered_returns = history - history.mean(axis=0)
    slope = standardized @ centered_returns / (standardized @ standardized + n * model.factor_ridge)
    current = np.tanh((state[i] - center) / scale)
    annual_mean = (history.mean(axis=0) + slope * current) * SESSIONS_PER_YEAR
    sharpe = annual_mean / vols
    sharpe_slope = slope * ((1.0 - current**2) / scale) * SESSIONS_PER_YEAR / vols

    # Covariance of state increments and standardized return innovations estimates a*omega.
    innovations = centered_returns - standardized[:, None] * slope
    state_moves = state[t - n:t] - prior_state
    state_moves -= state_moves.mean()
    state_loading = (state_moves @ innovations) * SESSIONS_PER_YEAR / ((n - 1) * vols)

    gamma = model.risk_aversion
    jacobi = (3.0 * np.eye(len(vols)) - correlation) / 2.0
    base = jacobi @ sharpe / gamma
    base_slope = jacobi @ sharpe_slope / gamma
    utility_gain = sharpe @ base - gamma / 2.0 * (base @ correlation @ base)
    gain_slope = sharpe_slope @ base + sharpe @ base_slope - gamma * (base_slope @ correlation @ base)
    horizon_scale = (1.0 - gamma) * model.horizon_sessions / SESSIONS_PER_YEAR
    curvature_scale = 1.0 + horizon_scale * utility_gain
    if curvature_scale <= 0 or not np.isfinite(curvature_scale):
        raise ValueError("The first-order approximation lost CRRA curvature")
    hedge = state_loading * (horizon_scale * gain_slope / curvature_scale)
    unconstrained = (jacobi @ (sharpe + hedge)) / (gamma * vols)

    metric = covariance / np.trace(covariance)
    initial = np.maximum(unconstrained, 0.0)
    initial /= max(initial.sum(), 1.0)

    def distance(weights):
        difference = weights - unconstrained
        gradient = metric @ difference
        return 0.5 * (difference @ gradient), gradient

    projection = minimize(
        distance, initial, jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * len(vols),
        constraints={"type": "ineq", "fun": lambda w: 1.0 - w.sum(),
                     "jac": lambda w: -np.ones_like(w)},
        options={"ftol": 1e-12},
    )
    if not projection.success or not np.isfinite(projection.x).all():
        raise RuntimeError(f"Weight projection failed: {projection.message}")
    weights = np.maximum(projection.x, 0.0)
    return weights / max(weights.sum(), 1.0)


def make_targets(data, sectors, market, proxy, model, schedule):
    market_variance = data.returns[market].pow(2).ewm(
        halflife=model.market_vol_half_life, min_periods=model.market_vol_half_life, adjust=False
    ).mean()
    state = (0.5 * np.log(market_variance * SESSIONS_PER_YEAR)).to_numpy()
    excess = data.returns[sectors].sub(data.returns[proxy], axis=0).to_numpy()
    targets = {}
    for fill_date, signal_index in schedule.items():
        weights = risky_weights(excess, state, signal_index, model)
        targets[fill_date] = np.append(weights, max(0.0, 1.0 - weights.sum()))
    return targets


def fill_at_open(positions, cash, opening, weights, cost):
    current = positions * opening
    capital = cash + current.sum()
    desired_change = weights * capital - current
    desired_change[np.abs(desired_change) <= capital * 1e-12] = 0.0
    sales = np.maximum(-desired_change, 0.0)
    buys = np.maximum(desired_change, 0.0)
    available = cash + sales.sum() * (1.0 - cost)
    desired_spend = buys.sum() * (1.0 + cost)
    if desired_spend > available:
        buys *= available / desired_spend
    remaining = available - buys.sum() * (1.0 + cost)
    if remaining < -capital * 1e-12:
        raise AssertionError("Negative cash after opening fills")
    dollars_filled = sales + buys
    return (
        (current - sales + buys) / opening, max(0.0, remaining),
        dollars_filled.sum(), np.count_nonzero(dollars_filled),
    )


def simulate(data, symbols, start, targets, execution):
    dates = data.opens.loc[start:].index
    opens = data.opens.loc[dates, symbols].to_numpy()
    closes = data.closes.loc[dates, symbols].to_numpy()
    distributions = data.distributions.loc[dates, symbols].to_numpy()
    positions = np.zeros(len(symbols))
    cash = 1.0
    unpaid = 0.0
    receivables = deque()
    delay = pd.Timedelta(days=execution.distribution_delay_days)
    previous_value = 1.0
    rows = []
    for date, opening, closing, distribution in zip(dates, opens, closes, distributions):
        while receivables and receivables[0][0] <= date:
            _, payment = receivables.popleft()
            cash += payment
            unpaid -= payment
        # Distribution rights attach to the units present before today's opening fills.
        entitlement = positions @ distribution
        opening_value = positions @ opening + cash + unpaid
        gross_fills = trades = 0
        if date in targets:
            positions, cash, gross_fills, trades = fill_at_open(
                positions, cash, opening, targets[date], execution.cost
            )
        if entitlement:
            receivables.append((date + delay, entitlement))
            unpaid += entitlement
        closing_value = positions @ closing + cash + unpaid
        rows.append((closing_value / previous_value - 1.0, gross_fills / opening_value, trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, proxy_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("At least two sessions are required for reporting")
    excess = returns - proxy_returns.loc[daily_results.index].to_numpy()
    growth = np.cumprod(1.0 + returns)
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(daily_vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / daily_vol * np.sqrt(SESSIONS_PER_YEAR)) if daily_vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol else None,
        "max_drawdown": float(np.min(growth / peaks - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, proxy_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], proxy_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], proxy_returns),
        "full": metrics(daily_results, proxy_returns),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    sectors = config["universe"]
    market = config["market_factor"]
    proxy = config["cash_proxy"]
    portfolio = [*sectors, proxy]
    symbols = [*portfolio, market]
    dates = config["dates"]
    start, is_end = pd.Timestamp(dates["start"]), pd.Timestamp(dates["is_end"])
    execution = Execution(**config["execution"])
    model = Model(**config["model"])
    if (not 0 <= execution.cost < 1 or execution.fee_bps < 0 or execution.slippage_bps < 0
            or execution.lag_sessions < 1 or execution.distribution_delay_days < 1):
        raise ValueError("Invalid execution assumptions")
    if len(sectors) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Use distinct symbols for sectors, the state factor and the cash proxy")
    if not pd.Timestamp(dates["warmup_start"]) < start <= is_end < pd.Timestamp(dates["end"]):
        raise ValueError("Invalid evaluation dates")

    raw, fetched_at = fetch_data(symbols, dates["warmup_start"], dates["end"])
    data = prepare_data(raw, symbols, dates["warmup_start"], dates["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    is_data = data.through(is_end)
    is_schedule = scheduled_signals(is_data.opens.index, execution.lag_sessions, start)
    combos_tried = 0
    print("ROBUSTNESS (IS only)")
    for case in config["robustness"]:
        changes = dict(case)
        name = changes.pop("name")
        multiplier = changes.pop("cost_multiplier", 1.0)
        sensitivity = replace(model, **changes)
        scenario_execution = replace(
            execution, fee_bps=execution.fee_bps * multiplier,
            slippage_bps=execution.slippage_bps * multiplier,
        )
        if not 0 <= scenario_execution.cost < 1:
            raise ValueError(f"Invalid cost sensitivity: {name}")
        scenario_targets = make_targets(is_data, sectors, market, proxy, sensitivity, is_schedule)
        scenario = simulate(is_data, portfolio, start, scenario_targets, scenario_execution)
        combos_tried += 1
        print(f"{name}: {json.dumps(metrics(scenario, is_data.returns[proxy]), allow_nan=False)}")

    schedule = scheduled_signals(data.opens.index, execution.lag_sessions, start)
    targets = make_targets(data, sectors, market, proxy, model, schedule)
    daily_results = simulate(data, portfolio, start, targets, execution)
    combos_tried += 1
    equal_weights = np.full(len(sectors), 1.0 / len(sectors))
    benchmark_targets = dict.fromkeys(schedule, equal_weights)
    benchmark_daily = simulate(data, sectors, start, benchmark_targets, execution)
    baseline = split_metrics(daily_results, data.returns[proxy], is_end)
    benchmark = split_metrics(benchmark_daily, data.returns[proxy], is_end)
    if any(baseline[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The default specification must record fills in each evaluation period")
    result = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **baseline,
        "benchmark": {"name": "Equal-weight sector ETFs, monthly", **benchmark},
    }
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(baseline[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

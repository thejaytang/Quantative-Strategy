"""C367 robust Markowitz allocation with monthly long-only ETF rebalancing.

Data source: Yahoo Finance daily bars and distributions via yfinance.
Paper: Markowitz Portfolio Construction at Seventy, Stephen Boyd, Kasper
Johansson, Ronald Kahn, Philipp Schiele, Thomas Schmelzer (2024),
https://arxiv.org/abs/2401.05080 (arXiv non-exclusive distribution license 1.0).
Read-only implementation references; strategy code was written independently:
markowitz-reference (Apache-2.0), https://github.com/cvxgrp/markowitz-reference
https://raw.githubusercontent.com/cvxgrp/markowitz-reference/main/experiments/markowitz.py
https://raw.githubusercontent.com/cvxgrp/markowitz-reference/main/experiments/utils.py
https://raw.githubusercontent.com/cvxgrp/markowitz-reference/main/experiments/backtest.py
https://raw.githubusercontent.com/cvxgrp/markowitz-reference/main/experiments/taming.py
cvxmarkowitz (MIT), https://github.com/cvxgrp/cvxmarkowitz
https://raw.githubusercontent.com/cvxgrp/cvxmarkowitz/main/experiments/minRisk1.py
cvxportfolio (GPL-3.0), https://github.com/cvxgrp/cvxportfolio
https://pypi.org/project/cvxportfolio/
https://github.com/cvxgrp/cvxportfolio/blob/master/docs/manual.rst
PyPortfolioOpt (MIT), https://pypi.org/project/pyportfolioopt/
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/objective_functions.py
QuantConnect LEAN (Apache-2.0),
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MaximumSharpeRatioPortfolioOptimizer.py
Quantopian tutorial (no applicable license located),
https://github.com/quantopian/research_public/blob/master/research/Markowitz-Quantopian-Research.ipynb
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, minimize
import yaml


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    covariance_halflife_sessions: int
    horizon_sessions: int
    mean_shrinkage: float
    mean_uncertainty: float
    covariance_uncertainty: float
    risk_aversion: float
    max_weight: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    distribution_delay_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def __post_init__(self):
        if self.lag_sessions < 1 or self.distribution_delay_sessions < 1:
            raise ValueError("Execution and distribution lags must be positive")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.fee_rate < 1:
            raise ValueError("Invalid cost or slippage")


# --- DATA FETCH (network) ---
def fetch_yahoo(symbols, start, end):
    """Cache the unchanged daily table returned by yfinance as CSV bytes."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = "|".join(["yahoo-open-close-actions-v1", start, end, *sorted(symbols)])
    snapshot = cache_dir / f"yahoo_{sha256(key.encode()).hexdigest()[:16]}.csv"
    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            table = yf.download(
                list(symbols), start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                ignore_tz=True, keepna=True, group_by="column", multi_level_index=True,
                progress=False, threads=4, timeout=12,
            )
            if table is None or table.empty:
                raise RuntimeError("Yahoo Finance returned no daily prices")
            fields = pd.MultiIndex.from_product(
                [["Open", "Close", "Dividends", "Stock Splits"], symbols]
            )
            missing = table.reindex(columns=fields).isna().any()
            if missing.any():
                raise RuntimeError(f"Incomplete Yahoo Finance download: {list(missing[missing].index)}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
            staged = Path(scratch) / "snapshot.csv"
            staged.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
            staged.replace(snapshot)

    with snapshot.open("rb") as source:
        marker = "# fetched_at="
        first_line = source.readline().decode("utf-8").strip()
        if not first_line.startswith(marker):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = first_line.removeprefix(marker)
        datetime.fromisoformat(fetched_at)
        table = pd.read_csv(BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    open_relative: pd.DataFrame
    intraday_relative: pd.DataFrame
    distribution_relative: pd.DataFrame
    close_returns: pd.DataFrame


def prepare_market(raw, symbols):
    if not raw.index.is_monotonic_increasing or raw.index.has_duplicates:
        raise ValueError("Yahoo dates must be unique and increasing")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    splits = raw["Stock Splits"].loc[:, symbols]
    distributions = raw["Dividends"].loc[:, symbols]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].loc[:, symbols]
    for field in (opens, closes, splits, distributions):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("Yahoo data contain a missing or nonfinite observation")
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("Yahoo prices must be positive")
    if (distributions < 0).any().any() or (splits < 0).any().any():
        raise ValueError("Yahoo distributions and split ratios must be nonnegative")

    previous_close = closes.shift(1)
    open_relative = opens / previous_close
    # Auto-adjust=False still returns Yahoo's split-adjusted Open and Close.
    log_gap = np.log(open_relative)
    raw_split_gap = log_gap + np.log(splits.where(splits > 0, 1.0))
    if ((splits > 0) & (raw_split_gap.abs() + np.log(1.1) < log_gap.abs())).any().any():
        raise ValueError("A reported split appears inconsistent with split-adjusted prices")
    return Market(
        open_relative, closes / opens, distributions / previous_close,
        (closes + distributions) / previous_close - 1.0,
    )


def target_weights(window, previous_weights, model, fee_rate):
    """Solve the convex quadratic utility with an exact absolute-trade penalty."""
    count, assets = window.shape
    daily_mean = window.mean(axis=0)
    shrunken_mean = (
        (1 - model.mean_shrinkage) * daily_mean + model.mean_shrinkage * daily_mean.mean()
    )
    standard_error = window.std(axis=0, ddof=1) / np.sqrt(count)
    worst_mean = (shrunken_mean - model.mean_uncertainty * standard_error) * model.horizon_sessions

    decay = np.exp2(np.arange(1 - count, 1) / model.covariance_halflife_sessions)
    covariance = ((window.T * (decay / decay.sum())) @ window) * model.horizon_sessions
    volatility = np.sqrt(covariance.diagonal())
    worst_covariance = covariance + model.covariance_uncertainty * np.outer(volatility, volatility)
    risk_matrix = model.risk_aversion * worst_covariance

    # Variables are target weights followed by upper bounds on absolute changes.
    identity = np.eye(assets)
    absolute_changes = LinearConstraint(
        np.block([[identity, -identity], [-identity, -identity]]),
        -np.inf, np.r_[previous_weights, -previous_weights],
    )
    budget = LinearConstraint(np.r_[np.ones(assets), np.zeros(assets)], 1.0, 1.0)
    bounds = Bounds(np.zeros(2 * assets), np.r_[np.full(assets, model.max_weight), np.ones(assets)])
    equal = np.full(assets, 1.0 / assets)
    scale = 100.0

    def objective(variables):
        weights = variables[:assets]
        risk_gradient = risk_matrix @ weights
        utility_loss = 0.5 * weights @ risk_gradient - worst_mean @ weights
        cost = fee_rate * variables[assets:].sum()
        gradient = np.r_[risk_gradient - worst_mean, np.full(assets, fee_rate)]
        return scale * (utility_loss + cost), scale * gradient

    solution = minimize(
        objective, np.r_[equal, np.abs(equal - previous_weights)],
        jac=True, method="SLSQP", bounds=bounds, constraints=[budget, absolute_changes],
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not solution.success:
        raise RuntimeError(f"Portfolio optimization failed: {solution.message}")
    weights = np.clip(solution.x[:assets], 0.0, model.max_weight)
    if abs(weights.sum() - 1.0) > 1e-8:
        raise RuntimeError("Optimization returned invalid total weight")
    return weights / weights.sum()


def fill_open(positions, cash, weights, fee_rate):
    """Sell at the open first, then fund buys from cash and net sale proceeds."""
    open_value = positions.sum() + cash
    changes = weights * open_value - positions
    changes[np.abs(changes) <= open_value * TRADE_TOLERANCE] = 0.0
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sells.sum() * (1.0 - fee_rate)
    if buys.sum() > 0.0:
        buys *= min(1.0, available / ((1 + fee_rate) * buys.sum()))
    remaining = available - buys.sum() * (1.0 + fee_rate)
    if remaining < -open_value * 1e-12:
        raise RuntimeError("Opening buys exceeded cash available")
    traded = sells + buys
    return (
        positions - sells + buys, max(0.0, remaining), traded.sum() / open_value,
        int(np.count_nonzero(traded)),
    )


def simulate(market, symbols, start, execution, model=None):
    dates = market.close_returns.index
    opens = market.open_relative.loc[:, symbols].to_numpy()
    intraday = market.intraday_relative.loc[:, symbols].to_numpy()
    distributions = market.distribution_relative.loc[:, symbols].to_numpy()
    past_returns = market.close_returns.loc[:, symbols].to_numpy()
    first = dates.searchsorted(pd.Timestamp(start))
    if not 0 < first < len(dates) or dates[first].date().isoformat() != start:
        raise ValueError("Backtest start must be a quoted session with a prior close")

    month = dates.to_period("M")
    positions = np.zeros(len(symbols))
    equal = np.full(len(symbols), 1.0 / len(symbols))
    cash = closing_value = 1.0
    distributions_scheduled = np.zeros(len(dates) + execution.distribution_delay_sessions)
    distributions_pending = 0.0
    scheduled_targets = {}
    daily = []
    for day in range(first, len(dates)):
        # The prior close positions alone earn today's ex-distributions.
        ex_amount = positions @ distributions[day]
        distributions_scheduled[day + execution.distribution_delay_sessions] += ex_amount
        released = distributions_scheduled[day]
        cash += released
        distributions_pending += ex_amount - released
        positions *= opens[day]

        turnover = trades = 0
        if day in scheduled_targets:
            positions, cash, turnover, trades = fill_open(
                positions, cash, scheduled_targets.pop(day), execution.fee_rate,
            )

        positions *= intraday[day]
        value = positions.sum() + cash + distributions_pending
        daily.append((value / closing_value - 1.0, turnover, trades))
        closing_value = value

        # The first session of a month is identifiable at that session's close.
        if month[day] != month[day - 1]:
            weights = equal
            if model is not None:
                if day < model.lookback_sessions:
                    raise ValueError("Insufficient history for the first rolling estimate")
                window = past_returns[day + 1 - model.lookback_sessions:day + 1]
                previous_weights = positions / (positions.sum() + cash)
                weights = target_weights(window, previous_weights, model, execution.fee_rate)
            scheduled_targets[day + execution.lag_sessions] = weights

    return pd.DataFrame(daily, index=dates[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily, reference):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Each metrics period requires at least two sessions")
    excess = returns - reference.loc[daily.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(annualization * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualization * excess.mean() / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, reference, is_end):
    in_sample = daily.index <= pd.Timestamp(is_end)
    return {
        "is": metrics(daily.loc[in_sample], reference),
        "oos": metrics(daily.loc[~in_sample], reference),
        "full": metrics(daily, reference),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free = config["risk_free"]
    symbols = [*universe, risk_free]
    dates = config["dates"]
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    if len(set(symbols)) != len(symbols) or len(universe) < 2:
        raise ValueError("Universe and risk-free symbol must be distinct")
    if not dates["data_start"] < dates["start"] < dates["is_end"] < dates["end"]:
        raise ValueError("Dates must be ordered as warm-up, start, IS end, and end")

    variants = {}
    for name, override in config["robustness"].items():
        variants[name] = (
            replace(model, **override.get("model", {})),
            replace(execution, **override.get("execution", {})),
        )
    trials = {(model, execution), *variants.values()}
    if len(trials) != 1 + len(variants):
        raise ValueError("Robustness variants must be distinct from each other and the default")
    for specification, _ in trials:
        if (
            specification.lookback_sessions < 2 or specification.covariance_halflife_sessions <= 0
            or specification.horizon_sessions <= 0 or not 0 <= specification.mean_shrinkage <= 1
            or min(specification.mean_uncertainty, specification.covariance_uncertainty) < 0
            or specification.risk_aversion <= 0
            or not 1 / len(universe) <= specification.max_weight <= 1
        ):
            raise ValueError("Invalid model configuration")

    raw, fetched_at = fetch_yahoo(symbols, dates["data_start"], dates["end"])
    market = prepare_market(raw, symbols)
    if raw.index[-1].date().isoformat() != dates["end"]:
        raise ValueError("The requested end session is missing from the Yahoo snapshot")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); "
          "separate ex-date distributions, no backward dividend adjustment")

    is_market = prepare_market(raw.loc[:dates["is_end"]], symbols)
    is_reference = is_market.close_returns[risk_free]
    is_default = simulate(is_market, universe, dates["start"], execution, model)
    print("ROBUSTNESS (IS ONLY)")
    print(f"default: {json.dumps(metrics(is_default, is_reference), allow_nan=False)}")
    for name, (variant_model, variant_execution) in variants.items():
        daily = simulate(is_market, universe, dates["start"], variant_execution, variant_model)
        print(f"{name}: {json.dumps(metrics(daily, is_reference), allow_nan=False)}")

    daily_results = simulate(market, universe, dates["start"], execution, model)
    pd.testing.assert_frame_equal(daily_results.loc[:dates["is_end"]], is_default)
    benchmark = simulate(market, universe, dates["start"], execution)
    reference = market.close_returns[risk_free]
    periods = period_metrics(daily_results, reference, dates["is_end"])
    reference_periods = period_metrics(benchmark, reference, dates["is_end"])
    if any(periods[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise RuntimeError("Official run has no fills in at least one evaluation period")

    for label, values in periods.items():
        print(f"{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print("BENCHMARK: same-universe monthly equal weight")
    for label, values in reference_periods.items():
        print(f"BENCHMARK_{label.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print("LOOK_AHEAD_CHECK: first-session close signals; lagged open sizing and fills; "
          "no delayed-release inputs; split-adjusted price relatives and ex-date distributions; "
          "fixed defaults, IS-only variants and identical isolated IS path")
    print("STATUS: 已回测，待审查")
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": str(daily_results.index[0].date()),
            "end": str(daily_results.index[-1].date()),
        },
        **periods,
        "benchmark": reference_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

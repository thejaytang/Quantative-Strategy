#!/usr/bin/env python3
"""State-conditioned utility and log-variance allocation.

Paper: https://arxiv.org/abs/2511.05861
Full text: https://arxiv.org/html/2511.05861v2

Research references (ideas only, independently implemented):
PyPortfolioOpt, MIT:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Risk-Constrained Kelly Gambling, GPL-3.0 companion code:
https://web.stanford.edu/~boyd/papers/kelly.html
https://github.com/cvxgrp/kelly_code
https://raw.githubusercontent.com/cvxgrp/kelly_code/master/finite_outcome.ipynb
Additional examples screened:
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    signal_lag_sessions: int
    scenario_sessions: int
    scenario_lookback: int
    state_sessions: int
    kernel_bandwidth: float
    kernel_weight: float
    utility_zeta: float
    variance_gamma: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        periods = (self.signal_lag_sessions, self.scenario_sessions,
                   self.scenario_lookback, self.state_sessions)
        if any(type(days) is not int or days < 1 for days in periods):
            raise ValueError("Lag, horizon, and windows must be positive session counts.")
        if self.scenario_lookback < 2 or self.kernel_bandwidth <= 0:
            raise ValueError("The state kernel needs a positive bandwidth and at least two scenarios.")
        if not 0 <= self.kernel_weight <= 1 or self.utility_zeta <= 0 or self.variance_gamma < 0:
            raise ValueError("Invalid kernel mixture or utility parameters.")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Invalid trading friction.")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def load_prices(symbols, first, last):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    identity = json.dumps([symbols, str(first.date()), str(last.date()), "auto_adjust_open_close"])
    cache_path = cache_dir / f"yfinance_{sha256(identity.encode()).hexdigest()[:16]}.csv"
    columns = [f"{field}_{symbol}" for field in ("open", "close") for symbol in symbols]
    if cache_path.exists():
        with cache_path.open() as saved:
            fetched = saved.readline().strip().removeprefix("# DATA_FETCHED_AT: ")
            datetime.fromisoformat(fetched)
            prices = pd.read_csv(saved, index_col="session", parse_dates=True)
    else:
        # Keep yfinance's transient HTTP state out of the saved market data.
        with TemporaryDirectory(prefix="yfinance_", dir=cache_dir) as temporary:
            yf.set_tz_cache_location(temporary)
            bars = yf.download(
                symbols, start=str(first.date()), end=str((last + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=True, actions=False, ignore_tz=True,
                progress=False, threads=True, timeout=12,
            )
        if bars is None or bars.empty:
            raise RuntimeError("Public Yahoo Finance download returned no bars.")
        prices = pd.concat([bars[field].reindex(columns=symbols) for field in ("Open", "Close")], axis=1)
        prices.columns = columns
        prices.index.name = "session"
        fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if list(prices.columns) != columns or not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Unexpected columns or index in the price data.")
    dates = prices.index
    if (len(dates) < 2 or not dates.is_monotonic_increasing or dates.has_duplicates
            or dates[0] < first or dates[0] - first > pd.Timedelta(days=7)
            or dates[-1] > last or last - dates[-1] > pd.Timedelta(days=7)
            or (dates[1:] - dates[:-1]).max() > pd.Timedelta(days=7)):
        raise ValueError("Price data has incomplete or inconsistent session coverage.")
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        bad_symbols = prices.columns[(~np.isfinite(values) | (values <= 0)).any(axis=0)].tolist()
        raise ValueError(f"Missing or nonpositive prices in {bad_symbols}.")

    if not cache_path.exists():
        with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as saved:
            saved.write(f"# DATA_FETCHED_AT: {fetched}\n")
            prices.to_csv(saved)
        Path(saved.name).replace(cache_path)

    opening = prices[[f"open_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)
    closing = prices[[f"close_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)
    return opening, closing, fetched


def weighted_loss(weights, gross, probabilities, model):
    portfolio_gross = gross @ weights
    log_growth = np.log(portfolio_gross)
    centered = log_growth - probabilities @ log_growth
    expected_disutility = (probabilities @ np.expm1(-model.utility_zeta * log_growth)) / model.utility_zeta
    variance = probabilities @ np.square(centered)
    derivative = (
        -np.exp(-model.utility_zeta * log_growth) + model.variance_gamma * centered
    ) / portfolio_gross
    # Scaling improves convergence tolerance for return-sized objectives.
    loss = expected_disutility + model.variance_gamma * variance / 2
    return 100 * loss, 100 * ((probabilities * derivative) @ gross)


def choose_weights(gross, historic_states, current_state, limits, model):
    scale = historic_states.std(axis=0, ddof=1)
    standardized = (historic_states - current_state) / np.maximum(scale, 1e-8)
    log_kernel = -0.5 * np.square(standardized / model.kernel_bandwidth).sum(axis=1)
    kernel = np.exp(log_kernel - log_kernel.max())
    probabilities = (
        model.kernel_weight * kernel / kernel.sum()
        + (1 - model.kernel_weight) / len(historic_states)
    )
    result = minimize(
        weighted_loss, limits / limits.sum(), args=(gross, probabilities, model),
        method="SLSQP", jac=True, bounds=list(zip(np.zeros(len(limits)), limits)),
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"SLSQP could not solve the allocation: {result.message}")
    weights = np.clip(result.x, 0, limits)
    weights[weights < 1e-12] = 0
    weights /= weights.sum()
    if (weights > limits + 1e-8).any() or not np.isfinite(weights).all():
        raise RuntimeError("SLSQP returned an infeasible allocation.")
    return weights


def make_targets(opening, closing, start, limits, state_pairs, model):
    dates = closing.index
    symbols = list(limits)
    opens = opening[symbols].to_numpy()
    closes = closing[symbols].to_numpy()
    ceilings = np.array(list(limits.values()))
    price_change = np.log(closing).diff(model.state_sessions)
    states = np.column_stack([(price_change[long] - price_change[short]).to_numpy()
                              for long, short in state_pairs])
    month = dates.to_period("M")
    first_sessions = np.flatnonzero(np.r_[False, month[1:] != month[:-1]])
    targets = {}
    for signal in first_sessions:
        fill = signal + model.signal_lag_sessions
        if dates[signal] < start or fill >= len(dates):
            continue
        ends = np.arange(signal - model.scenario_lookback + 1, signal + 1)
        entries = ends - model.scenario_sessions + 1
        observations = entries - model.signal_lag_sessions
        if observations[0] < model.state_sessions:
            raise ValueError(f"Insufficient warm-up before signal on {dates[signal].date()}.")
        # Each outcome ends by signal close and each state precedes its outcome's entry.
        try:
            targets[fill] = choose_weights(
                closes[ends] / opens[entries], states[observations], states[signal], ceilings, model
            )
        except RuntimeError as error:
            raise RuntimeError(f"{dates[signal].date()}: {error}") from error
    if not targets:
        raise ValueError("No eligible monthly signals and opening fills in the sample.")
    return targets


def fill_at_open(open_price, positions, cash, weights, friction):
    current_values = positions * open_price
    open_value = current_values.sum() + cash

    def budget_error(invested):
        traded = weights * invested - current_values
        return (invested - open_value) + friction * np.abs(traded).sum()

    # Solve for post-cost investment so that sales fund purchases and all friction.
    invested = brentq(budget_error, 0, open_value, xtol=1e-14 * open_value)
    target_values = weights * invested
    change = target_values - current_values
    cash -= change.sum() + friction * np.abs(change).sum()
    if cash < -1e-11 * open_value:
        raise RuntimeError("Opening rebalance would require borrowing.")
    turnover = float(np.abs(change).sum() / open_value)
    fills = int(np.count_nonzero(np.abs(change) > 1e-10 * open_value))
    return target_values / open_price, max(cash, 0.0), turnover, fills


def simulate(opening, closing, start, targets, friction, risk_free):
    dates = closing.index
    first = dates.searchsorted(start)
    opens = opening.to_numpy()
    closes = closing.to_numpy()
    positions = np.zeros(closing.shape[1])
    cash = previous_value = 1.0
    records = []
    for session in range(first, len(dates)):
        turnover = fills = 0
        if session in targets:
            positions, cash, turnover, fills = fill_at_open(
                opens[session], positions, cash, targets[session], friction
            )
        close_value = float(positions @ closes[session] + cash)
        records.append((close_value / previous_value - 1, turnover, fills))
        previous_value = close_value
    daily_results = pd.DataFrame(records, index=dates[first:], columns=["return", "turnover", "n_trades"])
    daily_results["risk_free"] = risk_free.reindex(daily_results.index)
    return daily_results


def metrics(daily):
    returns = daily["return"].to_numpy()
    excess = returns - daily["risk_free"].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions and a complete BIL comparison.")
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualize = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(growth[-1] ** annualize - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum() * annualize),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, is_end):
    return {"is": metrics(daily.loc[:is_end]),
            "oos": metrics(daily.loc[daily.index > is_end]),
            "full": metrics(daily)}


def print_json(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}", flush=True)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    price_start, start, is_end, end = (pd.Timestamp(config[key]) for key in ("price_start", "start", "is_end", "end"))
    limits = config["universe"]
    state_pairs = config["state_pairs"]
    benchmark = config["benchmark"]
    risk_free = config["risk_free"]
    if not price_start < start < is_end < end:
        raise ValueError("Dates must be in the order price_start, start, is_end, end.")
    if (not limits or benchmark not in limits or any(not 0 < cap <= 1 for cap in limits.values())
            or sum(limits.values()) < 1 or not state_pairs):
        raise ValueError("Infeasible ETF universe, benchmark, or market state configuration.")
    if config["rebalance"] != "first_session_of_month":
        raise ValueError("Rebalance timing must be first_session_of_month.")
    model = Model(**{key: config[key] for key in Model.__dataclass_fields__})
    variants = {}
    for case in config["robustness_is"]:
        label = case["label"]
        variant = replace(model, **{key: value for key, value in case.items() if key != "label"})
        if label in variants or variant in (model, *variants.values()):
            raise ValueError(f"Duplicate robustness case: {label}.")
        variants[label] = variant

    symbols = list(dict.fromkeys([*limits, risk_free, *(symbol for pair in state_pairs for symbol in pair)]))
    opening, closing, fetched = load_prices(symbols, price_start, end)
    print(f"DATA_FETCHED_AT: {fetched}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust split- and dividend-adjusted OHLC total-return basis", flush=True)
    risk_free_returns = closing[risk_free].pct_change()
    assets = list(limits)

    is_opening = opening.loc[:is_end]
    is_closing = closing.loc[:is_end]
    for label, variant in variants.items():
        targets = make_targets(is_opening, is_closing, start, limits, state_pairs, variant)
        sensitivity = simulate(is_opening[assets], is_closing[assets], start, targets,
                               variant.friction, risk_free_returns.loc[:is_end])
        print_json(f"ROBUSTNESS_IS_{label}", metrics(sensitivity))

    targets = make_targets(opening, closing, start, limits, state_pairs, model)
    daily_results = simulate(opening[assets], closing[assets], start, targets, model.friction, risk_free_returns)
    official = period_metrics(daily_results, is_end)
    if official["is"]["n_trades"] == 0 or official["oos"]["n_trades"] == 0:
        raise RuntimeError("The official simulation needs opening fills in both periods.")
    benchmark_weights = np.zeros(len(assets))
    benchmark_weights[assets.index(benchmark)] = 1
    benchmark_daily = simulate(opening[assets], closing[assets], start,
                               {min(targets): benchmark_weights}, model.friction, risk_free_returns)
    benchmark_results = period_metrics(benchmark_daily, is_end)
    for label in ("is", "oos", "full"):
        print_json(label.upper(), official[label])
        print_json(f"BENCHMARK_{label.upper()}", benchmark_results[label])
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}", flush=True)
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()),
                       "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": {"name": f"{benchmark}_buy_and_hold", **benchmark_results},
    })


if __name__ == "__main__":
    main()

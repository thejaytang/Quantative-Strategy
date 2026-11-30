"""Regime-dependent execution of monthly US sector ETF reallocations.

Paper: Xiaoyue Li and John M. Mulvey (2023), CC BY-NC-SA 4.0.
https://arxiv.org/abs/2306.08809
https://arxiv.org/pdf/2306.08809
Related implementations, consulted for ideas only:
Cvxportfolio (GPL-3.0-or-later):
https://github.com/cvxgrp/cvxportfolio
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/policies.py
https://pypi.org/project/cvxportfolio/
Sparsh Gautam, multi-asset Almgren–Chriss example (no license found):
https://github.com/SparshGautam08/optimal-execution
https://github.com/SparshGautam08/optimal-execution/blob/main/execution.py
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
"""

import hashlib
import io
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, minimize


ROOT = Path(__file__).parent
SESSIONS_PER_YEAR = 252
POSITION_EPS = 1e-9


# --- DATA FETCH (network) ---
def fetch_raw_table(config):
    symbols = sorted(set(config["universe"] + [config["regime_ticker"], config["cash_reference"]]))
    start = config["data_start"]
    end = (pd.Timestamp(config["backtest_end"]) + pd.Timedelta(days=1)).date().isoformat()
    key = ",".join([start, end, *symbols])
    cache_dir = ROOT / "data_cache"
    cache_path = cache_dir / f"yahoo_daily_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if not cache_path.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir) as work_dir:
            yf.set_tz_cache_location(work_dir)
            table = yf.download(
                symbols, start=start, end=end, interval="1d", actions=True, auto_adjust=False,
                repair=False, group_by="ticker", multi_level_index=True, ignore_tz=True,
                threads=4, progress=False, timeout=12,
            )
            if table.empty or any(
                (symbol, "Close") not in table or not table[symbol]["Close"].notna().any()
                for symbol in symbols
            ):
                raise RuntimeError("Yahoo Finance did not return a daily history for every configured ETF")
            for symbol in symbols:
                close = table[symbol]["Close"]
                if close.isna().any() or (pd.Timestamp(end) - close.index[-1]).days > 7:
                    raise RuntimeError(f"Incomplete Yahoo Finance history for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance returns a DataFrame from Yahoo's JSON. Save its untouched CSV serialization.
            contents = f"# fetched_at={fetched_at}\n".encode() + table.to_csv().encode("utf-8")
            temporary_path = Path(work_dir) / cache_path.name
            temporary_path.write_bytes(contents)
            temporary_path.replace(cache_path)

    timestamp_line, csv_bytes = cache_path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not timestamp_line.startswith(prefix):
        raise ValueError("Yahoo Finance cache is missing its fetch timestamp")
    fetched_at = timestamp_line[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    table = pd.read_csv(io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    dates: pd.DatetimeIndex
    open_price: np.ndarray
    close_price: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    momentum: np.ndarray
    states: np.ndarray
    relative_range: np.ndarray
    dollar_volume: np.ndarray
    cash_reference: np.ndarray


@dataclass(frozen=True)
class Forecast:
    covariance: np.ndarray
    impact_rate: np.ndarray


@dataclass(frozen=True)
class ScheduledTrade:
    decision: int
    fill: int
    quantity: np.ndarray
    impact_rate: np.ndarray


def validate_config(config):
    if not config["data_start"] < config["backtest_start"] <= config["is_end"] < config["backtest_end"]:
        raise ValueError("Expected warm-up, in-sample and out-of-sample dates in order")
    if config["signal_lag_sessions"] < 1 or config["execution_slices"] < 1:
        raise ValueError("Execution requires a positive session lag and at least one slice")
    if min(config["initial_capital"], config["regime_prior_days"], config["transition_pseudocount"]) <= 0:
        raise ValueError("Capital and regime regularization parameters must be positive")
    universe = config["universe"]
    if len(universe) < 2 or len(set(universe)) != len(universe):
        raise ValueError("Use a universe of distinct ETFs")
    if not 0 < config["target_invested"] <= min(1, len(universe) * config["max_weight"]):
        raise ValueError("The weight cap cannot support the target allocation")
    if not 0 < config["regime_quantile"] < 1 or not 0 <= config["covariance_shrinkage"] <= 1:
        raise ValueError("Invalid regime quantile or covariance shrinkage")
    if min(config["commission_bps"], config["slippage_bps"], config["impact_scale"],
           config["target_risk_aversion"], config["execution_risk_aversion"]) < 0:
        raise ValueError("Costs and risk penalties must be nonnegative")


def prepare_market(raw, config):
    if raw.empty or not raw.index.is_monotonic_increasing or raw.index.has_duplicates:
        raise ValueError("Yahoo Finance history must contain unique dates in ascending order")
    universe = config["universe"]
    symbols = list(dict.fromkeys([*universe, config["regime_ticker"], config["cash_reference"]]))
    data = raw.loc[config["data_start"]:config["backtest_end"]]

    def field(name, selected=symbols):
        values = data.loc[:, [(symbol, name) for symbol in selected]]
        values = values.droplevel(1, axis=1)
        if not np.isfinite(values.to_numpy()).all():
            raise ValueError(f"Incomplete or invalid Yahoo Finance field: {name}")
        return values

    opens = field("Open", universe)
    closes = field("Close")
    highs = field("High", universe)
    lows = field("Low", universe)
    volume = field("Volume", universe)
    distributions = field("Dividends")
    capital_gains = [symbol for symbol in symbols if (symbol, "Capital Gains") in data]
    if capital_gains:
        distributions.loc[:, capital_gains] += field("Capital Gains", capital_gains)
    if (opens.le(0).any().any() or closes.le(0).any().any() or lows.le(0).any().any()
            or highs.lt(lows).any().any() or volume.lt(0).any().any()
            or distributions.lt(0).any().any()):
        raise ValueError("Invalid price, volume or cash distribution")

    returns = (closes + distributions) / closes.shift(1) - 1
    momentum = np.log1p(returns[universe]).rolling(config["momentum_days"]).sum()
    market_vol = returns[config["regime_ticker"]].rolling(config["regime_vol_days"]).std()
    threshold = market_vol.shift(1).rolling(config["regime_threshold_days"]).quantile(config["regime_quantile"])
    states = market_vol.gt(threshold).where(threshold.notna()).to_numpy(dtype=float)
    previous_close = closes[universe].shift(1)
    return MarketData(
        dates=data.index,
        open_price=opens.to_numpy(),
        close_price=closes[universe].to_numpy(),
        distributions=distributions[universe].to_numpy(),
        returns=returns[universe].to_numpy(),
        momentum=momentum.to_numpy(),
        states=states,
        relative_range=((highs - lows) / previous_close).to_numpy(),
        dollar_volume=(closes[universe] * volume).to_numpy(),
        cash_reference=returns[config["cash_reference"]].to_numpy(),
    )


def forecast_market(market, decision, steps, config):
    start = decision - config["estimation_days"] + 1
    if start < 1 or not np.isfinite(market.states[start - 1:decision + 1]).all():
        raise ValueError(f"Insufficient regime history by {market.dates[decision].date()}")
    previous = market.states[start - 1:decision].astype(int)
    observed = market.states[start:decision + 1].astype(int)
    transition = np.full((2, 2), float(config["transition_pseudocount"]))
    np.add.at(transition, (previous, observed), 1)
    transition /= transition.sum(axis=1, keepdims=True)

    window = slice(start, decision + 1)
    returns = market.returns[window]
    ranges = market.relative_range[window]
    volume = market.dollar_volume[window]
    overall_cov = np.cov(returns, rowvar=False)
    overall_range = ranges.mean(axis=0)
    overall_volume = volume.mean(axis=0)
    if (overall_volume <= 0).any():
        raise ValueError(f"No positive trailing dollar volume by {market.dates[decision].date()}")
    covariance = np.empty((2, returns.shape[1], returns.shape[1]))
    impact_rate = np.empty((2, returns.shape[1]))
    for state in range(2):
        selected = previous == state
        count = selected.sum()
        weight = count / (count + config["regime_prior_days"]) if count >= 2 else 0.0
        cov = overall_cov
        typical_range = overall_range
        typical_volume = overall_volume
        if weight:
            cov = (1 - weight) * overall_cov + weight * np.cov(returns[selected], rowvar=False)
            typical_range = (1 - weight) * overall_range + weight * ranges[selected].mean(axis=0)
            typical_volume = (1 - weight) * overall_volume + weight * volume[selected].mean(axis=0)
        shrinkage = config["covariance_shrinkage"]
        covariance[state] = (1 - shrinkage) * cov + shrinkage * np.diag(np.diag(cov))
        impact_rate[state] = config["impact_scale"] * typical_range / typical_volume

    probability = np.eye(2)[observed[-1]]
    lag = config["signal_lag_sessions"]
    projection = np.linalg.matrix_power(transition, lag)
    probability = probability @ np.linalg.matrix_power(transition, lag - 1)
    probabilities = np.empty((steps, 2))
    for step in range(steps):
        probabilities[step] = probability
        probability = probability @ projection
    return Forecast(
        covariance=np.einsum("hs,sij->hij", probabilities, covariance),
        impact_rate=probabilities @ impact_rate,
    )


def choose_target(momentum, covariance, config):
    invested = config["target_invested"]
    baseline = np.full(momentum.size, invested / momentum.size)
    alpha = config["momentum_scale"] * SESSIONS_PER_YEAR / config["momentum_days"]
    expected = alpha * (momentum - momentum.mean())
    risk = config["target_risk_aversion"] * SESSIONS_PER_YEAR * covariance

    def objective(weights):
        risk_gradient = risk @ weights
        return weights @ (0.5 * risk_gradient - expected), risk_gradient - expected

    total = LinearConstraint(np.ones(momentum.size), invested, invested)
    result = minimize(
        objective, baseline, jac=True, method="SLSQP", constraints=[total],
        bounds=[(0, config["max_weight"])] * momentum.size,
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Target allocation failed: {result.message}")
    return result.x


def first_slice(weights, target, value, forecast, config, equal_slices):
    steps = len(forecast.impact_rate)
    change = target - weights
    if equal_slices or steps == 1:
        return change / steps

    active = np.abs(change) > POSITION_EPS
    change = change[active]
    if change.size == 0:
        return np.zeros_like(weights)
    direction = np.sign(change)
    amount = np.abs(change)
    covariance = forecast.covariance[:, active][:, :, active]
    impact = forecast.impact_rate[:, active] * value
    risk_multiplier = config["execution_risk_aversion"] * config["signal_lag_sessions"]

    def objective(vector):
        slices = vector.reshape(steps, change.size)
        remaining = np.cumsum(slices * direction, axis=0) - change
        risk_gradient = np.einsum("hij,hj->hi", covariance, remaining)
        cost = (impact * slices**2).sum() + 0.5 * risk_multiplier * (remaining * risk_gradient).sum()
        future_gradients = np.cumsum(risk_gradient[::-1], axis=0)[::-1]
        gradient = 2 * impact * slices + risk_multiplier * future_gradients * direction
        return 10000 * cost, 10000 * gradient.ravel()

    total = LinearConstraint(np.tile(np.eye(change.size), steps), amount, amount)
    cumulative = np.tril(np.ones((steps - 1, steps)))[:, :, None] * direction
    budget = LinearConstraint(cumulative.reshape(steps - 1, -1), -np.inf, 1 - weights.sum())
    result = minimize(
        objective, np.tile(amount / steps, steps), jac=True, method="SLSQP",
        constraints=[total, budget], bounds=[(0, None)] * (steps * change.size),
        options={"ftol": 1e-9, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Execution schedule failed: {result.message}")
    first = np.zeros_like(weights)
    first[active] = np.clip(result.x[:change.size], 0, amount) * direction
    return first


def fill_at_open(positions, cash, open_price, pending, linear_rate):
    sells = np.minimum(np.maximum(-pending.quantity, 0), positions)
    sale_value = sells * open_price
    sale_cost = linear_rate * sale_value + pending.impact_rate * sale_value**2
    if (sale_cost > sale_value).any():
        raise ValueError("Modeled sale cost exceeds proceeds")
    cash += (sale_value - sale_cost).sum()

    buys = np.maximum(pending.quantity, 0)
    buy_value = buys * open_price
    linear = (1 + linear_rate) * buy_value.sum()
    quadratic = pending.impact_rate @ buy_value**2
    if linear + quadratic > cash:
        # Positive solution of quadratic * scale**2 + linear * scale = cash.
        scale = 2 * cash / (linear + np.sqrt(linear**2 + 4 * quadratic * cash))
        buys *= scale
        linear *= scale
        quadratic *= scale**2
    cash -= linear + quadratic
    if cash < -1e-7:
        raise RuntimeError("Negative cash after simulated fills")
    executed = buys - sells
    return positions + executed, max(0.0, cash), np.abs(executed) @ open_price, np.count_nonzero(executed)


def backtest(market, config, equal_slices=False):
    lag = config["signal_lag_sessions"]
    linear_rate = (config["commission_bps"] + config["slippage_bps"]) / 10000
    start = market.dates.searchsorted(config["backtest_start"])
    if start == len(market.dates):
        raise ValueError("No observations in the backtest interval")
    months = market.dates.to_period("M")
    positions = np.zeros(len(config["universe"]))
    value = cash = float(config["initial_capital"])
    remaining = 0
    pending = None
    daily_results = []

    for day in range(start, len(market.dates)):
        traded = 0.0
        trades = 0
        distribution = positions @ market.distributions[day]
        if pending is not None and pending.fill == day:
            if day - pending.decision != lag:
                raise RuntimeError("Invalid signal-to-fill lag")
            positions, cash, traded, trades = fill_at_open(
                positions, cash, market.open_price[day], pending, linear_rate,
            )
            pending = None
        cash += distribution

        previous_value = value
        close = market.close_price[day]
        value = cash + positions @ close
        daily_results.append((value / previous_value - 1, traded / previous_value, trades))

        new_month = day == start or months[day] != months[day - 1]
        if new_month:
            remaining = config["execution_slices"]
            pending = None
        if pending is not None or remaining == 0:
            continue

        forecast = forecast_market(market, day, remaining, config)
        if new_month:
            target = choose_target(market.momentum[day], forecast.covariance[0], config)
        weights = positions * close / value
        trade_weights = first_slice(weights, target, value, forecast, config, equal_slices)
        quantity = np.where(np.abs(trade_weights) > POSITION_EPS, trade_weights * value / close, 0)
        pending = ScheduledTrade(day, day + lag, quantity, forecast.impact_rate[0])
        remaining -= 1

    results = pd.DataFrame(daily_results, index=market.dates[start:], columns=["return", "turnover", "trades"])
    results["cash_reference"] = market.cash_reference[start:]
    return results


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("Too few sessions to calculate period metrics")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["cash_reference"].to_numpy()
    curve = np.r_[1.0, np.cumprod(1 + returns)]
    ann_vol = returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(curve[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(ann_vol),
        "sharpe": float(SESSIONS_PER_YEAR * returns.mean() / ann_vol) if ann_vol else None,
        "sharpe_excess": float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_vol) if excess_vol else None,
        "max_drawdown": float(np.min(curve / np.maximum.accumulate(curve) - 1)),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["trades"].sum()),
    }


def by_period(daily_results, is_end):
    in_sample = daily_results.index <= pd.Timestamp(is_end)
    return {"is": metrics(daily_results.loc[in_sample]), "oos": metrics(daily_results.loc[~in_sample]),
            "full": metrics(daily_results)}


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    raw, fetched_at = fetch_raw_table(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, cash distributions credited on ex-date", flush=True)

    trials = 0
    print("ROBUSTNESS (IS only)", flush=True)
    for name, overrides in config["robustness"].items():
        variant = {**config, **overrides}
        validate_config(variant)
        in_sample = prepare_market(raw.loc[:config["is_end"]], variant)
        print(f"{name}: {json.dumps(metrics(backtest(in_sample, variant)), allow_nan=False)}", flush=True)
        trials += 1

    market = prepare_market(raw, config)
    official = backtest(market, config)
    benchmark = backtest(market, config, equal_slices=True)
    trials += 2
    periods = by_period(official, config["is_end"])
    benchmark_periods = by_period(benchmark, config["is_end"])
    if any(periods[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official run did not execute trades in both periods")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} (rolling equal slices): "
              f"{json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **periods,
        "benchmark": {"name": "rolling_equal_slices", **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

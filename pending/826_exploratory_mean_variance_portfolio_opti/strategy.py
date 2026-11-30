"""C408: regime-conditioned, entropy-regularized ETF allocation.

Paper: Yuling Max Chen, Bin Li, David Saunders (2025), Exploratory Mean-Variance
Portfolio Optimization with Regime-Switching Market Dynamics (CC BY 4.0).
https://arxiv.org/abs/2501.16659
https://arxiv.org/html/2501.16659v1

Reference implementations and documentation:
https://github.com/MaxGniluynehc/EMVRS (paper repository returned 404; license unknown)
https://github.com/cookfishbro/regime-switching-allocation (no license stated; ideas only)
https://github.com/gcosta151/RS-Portfolio-Opt-Python (Apache-2.0; method comparison)
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html (BSD-3-Clause)
https://pypi.org/project/statsmodels/ (BSD-3-Clause; installed API)
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt (BSD-3-Clause)
https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
(page's code license unknown; read-only comparison)

Data source: Yahoo Finance (finance.yahoo.com via yfinance).
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://ranaroussi.github.io/yfinance/advanced/price_repair.html
"""

import sys

sys.dont_write_bytecode = True

import io
import json
import math
import re
import warnings
from datetime import datetime, timezone
from itertools import combinations_with_replacement
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.special import softmax
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_prices(symbols, dates):
    """Return the unadjusted yfinance tables and the latest snapshot timestamp."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    start = dates["data_start"]
    end = (pd.Timestamp(dates["end"]) + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=cache, prefix=".yfinance-") as temporary_cache:
        yf.set_tz_cache_location(temporary_cache)
        yf.config.network.retries = 0
        yf.config.debug.hide_exceptions = False
        return cached_price_tables(symbols, cache, start, end)


def cached_price_tables(symbols, cache, start, end):
    raw = {}
    timestamps = []

    for symbol in symbols:
        path = cache / f"{symbol}_{start}_{end}.csv"
        if path.is_file():
            with path.open("rb") as source:
                header = source.readline().decode("utf-8").strip()
                if not header.startswith("# fetched_at="):
                    raise ValueError(f"Missing snapshot timestamp in {path}")
                fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
                if fetched_at.tzinfo is None:
                    raise ValueError(f"Missing snapshot timezone in {path}")
                csv_bytes = source.read()
        else:
            table = yf.Ticker(symbol).history(
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                rounding=False,
                timeout=12,
            )
            if table.empty or not {"Open", "Close", "Dividends"}.issubset(table.columns):
                raise RuntimeError(f"Yahoo Finance did not return daily prices and actions for {symbol}")
            fetched_at = datetime.now(timezone.utc)
            # Yahoo supplies chart JSON to yfinance. Serialize its raw table without edits.
            csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as target:
                target.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("utf-8"))
                target.write(csv_bytes)
            Path(target.name).replace(path)

        raw[symbol] = pd.read_csv(io.BytesIO(csv_bytes), index_col="Date")
        timestamps.append(fetched_at)

    return raw, max(timestamps).isoformat()
# --- END DATA FETCH ---


def price_tables(raw, symbols):
    opens, closes, distributions = {}, {}, {}
    for symbol in symbols:
        frame = raw[symbol]
        dates = pd.to_datetime(frame.index.str[:10], format="%Y-%m-%d")
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Duplicate or out-of-order dates for {symbol}")
        frame = frame.set_axis(dates)
        opens[symbol] = frame["Open"]
        closes[symbol] = frame["Close"]
        distributions[symbol] = frame["Dividends"] + frame.get("Capital Gains", 0.0)

    opens = pd.DataFrame(opens)
    closes = pd.DataFrame(closes)
    distributions = pd.DataFrame(distributions)
    for field, table in (("open", opens), ("close", closes), ("distribution", distributions)):
        valid = np.isfinite(table) & (table.ge(0) if field == "distribution" else table.gt(0))
        if not valid.to_numpy().all():
            date, symbol = valid.stack().loc[lambda values: ~values].index[0]
            raise ValueError(f"Invalid or missing {field} on {date.date()} for {symbol}")
    return opens, closes, distributions


def state_estimates(market_returns, lag, horizon):
    """Fit on historical returns and forecast average state occupancy after the signal."""
    model = MarkovRegression(
        market_returns * 100.0, k_regimes=2, trend="c", switching_variance=True
    )
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", RuntimeWarning)
            fit = model.fit(disp=False, maxiter=120, em_iter=8, cov_type="none")
    except (ValueError, RuntimeError, FloatingPointError, np.linalg.LinAlgError):
        return None
    if not fit.mle_retvals["converged"]:
        return None

    transition = np.asarray(fit.regime_transition)[:, :, 0]
    filtered = np.asarray(fit.filtered_marginal_probabilities)[-1]
    historical = np.asarray(fit.smoothed_marginal_probabilities)
    if not all(np.isfinite(values).all() for values in (transition, filtered, historical)):
        return None
    occupancy = np.zeros(2)
    for step in range(1, lag + horizon):
        filtered = transition @ filtered
        if step >= lag:
            occupancy += filtered
    return historical, occupancy / occupancy.sum()


def predictive_moments(returns, regime_column, model, lag, use_regime):
    pooled_mean = returns.mean(axis=0)
    pooled_second = (returns.T @ returns) / len(returns)
    mean = pooled_mean
    second = pooled_second
    fitted = None
    if use_regime:
        fitted = state_estimates(returns[:, regime_column], lag, model["forecast_sessions"])
    if fitted is not None:
        historical, occupancy = fitted
        prior = model["pooled_prior_sessions"]
        mass = historical.sum(axis=0) + prior
        state_means = (historical.T @ returns + prior * pooled_mean) / mass[:, None]
        state_second = np.einsum("ts,ti,tj->sij", historical, returns, returns)
        state_second = (state_second + prior * pooled_second) / mass[:, None, None]
        mean = occupancy @ state_means
        second = np.einsum("s,sij->ij", occupancy, state_second)

    # Subtract the mixture mean outer product after combining raw second moments.
    covariance = second - np.outer(mean, mean)
    shrinkage = model["covariance_shrinkage"]
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    expected = (1 - model["mean_shrinkage"]) * mean * SESSIONS_PER_YEAR
    return expected, covariance * SESSIONS_PER_YEAR, use_regime and fitted is None


def monthly_forecasts(returns, begin, end, config, deadline, use_regime=True):
    dates = returns.index
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    model = config["model"]
    lookback = model["lookback_sessions"]
    lag = config["execution"]["lag_sessions"]
    regime_column = returns.columns.get_loc(config["regime_ticker"])
    daily = returns.to_numpy()
    forecasts = {}
    fallback_count = 0
    for first in first_sessions:
        fill = first + lag - 1
        if not begin <= fill < end or months[fill] != months[first]:
            continue
        if monotonic() > deadline:
            raise TimeoutError("Monthly fitting exceeded the configured run's time budget")
        window = daily[first - lookback : first] if first > lookback else daily[:0]
        if len(window) != lookback or not np.isfinite(window).all():
            raise ValueError(f"Insufficient warm-up before {dates[fill].date()}")
        mean, covariance, used_fallback = predictive_moments(
            window, regime_column, model, lag, use_regime
        )
        forecasts[fill] = (mean, covariance)
        fallback_count += used_fallback
    if not forecasts:
        raise ValueError("No monthly rebalances in the requested period")
    return forecasts, fallback_count


def allocation_grid(size, units, cap):
    if math.comb(size + units - 1, size - 1) > 50_000:
        raise ValueError("The configured action grid is too large")
    grid = []
    for allocation in combinations_with_replacement(range(size), units):
        weights = np.bincount(allocation, minlength=size) / units
        if weights.max() <= cap:
            grid.append(weights)
    if not grid:
        raise ValueError("No feasible allocations with the configured action grid and cap")
    return np.asarray(grid)


def targets_for(forecasts, actions, risk_aversion, temperature):
    targets = {}
    for fill, (mean, covariance) in forecasts.items():
        variance = np.einsum("ij,jk,ik->i", actions, covariance, actions)
        utility = actions @ mean - 0.5 * risk_aversion * variance
        probabilities = softmax(utility / temperature)
        targets[fill] = probabilities @ actions
    return targets


def rebalance_at_open(positions, cash, opening, weights, friction):
    current = positions * opening
    before = current.sum() + cash
    change = before * weights - current
    change[np.abs(change) <= before * 1e-12] = 0.0
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sells.sum() * (1 - friction)
    required = buys.sum() * (1 + friction)
    if required > cash:
        buys *= cash / required
    cash -= buys.sum() * (1 + friction)
    if cash < -before * 1e-12:
        raise RuntimeError("A rebalance used more cash than available")
    positions = (current - sells + buys) / opening
    traded = sells + buys
    return positions, max(cash, 0.0), traded.sum() / before, np.count_nonzero(traded)


def simulate(opens, closes, distributions, targets, begin, end, friction):
    positions = np.zeros(opens.shape[1])
    cash = previous_close_value = 1.0
    daily_results = []
    for session in range(begin, end):
        # Opening buyers do not receive the ex-date distribution.
        income = positions @ distributions[session]
        turnover = trade_count = 0
        if session in targets:
            positions, cash, turnover, trade_count = rebalance_at_open(
                positions, cash, opens[session], targets[session], friction
            )
        cash += income
        close_value = cash + positions @ closes[session]
        daily_results.append((close_value / previous_close_value - 1, turnover, trade_count))
        previous_close_value = close_value
    return np.asarray(daily_results)


def metrics(daily, risk_free):
    returns, turnover, trade_counts = daily.T
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    excess = returns - risk_free
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = math.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(turnover.mean() * SESSIONS_PER_YEAR),
        "n_trades": int(trade_counts.sum()),
    }


def period_metrics(daily, risk_free, is_length):
    return {
        "is": metrics(daily[:is_length], risk_free[:is_length]),
        "oos": metrics(daily[is_length:], risk_free[is_length:]),
        "full": metrics(daily, risk_free),
    }


def validate_config(config, assets, symbols):
    dates = config["dates"]
    if len(set(symbols)) != len(symbols) or config["regime_ticker"] not in assets:
        raise ValueError("Require distinct asset and risk-free symbols, with regime_ticker in universe")
    if len(assets) < 2 or not all(re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols):
        raise ValueError("Configure at least two assets and use US ETF ticker symbols")
    for date in dates.values():
        if datetime.strptime(date, "%Y-%m-%d").date().isoformat() != date:
            raise ValueError("Dates must use YYYY-MM-DD")
    if not dates["data_start"] < dates["start"] < dates["is_end"] < dates["end"]:
        raise ValueError("Dates must be ordered from warm-up through test end")

    execution = config["execution"]
    model = config["model"]
    robust = config["robustness"]
    if not 1 <= execution["lag_sessions"] <= 20:
        raise ValueError("Execution lag must be between one and twenty sessions")
    if not all(execution[key] >= 0 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Cost and slippage must be nonnegative")
    if not robust["cost_multiplier"] > 1 or (
        robust["cost_multiplier"] * (execution["cost_bps"] + execution["slippage_bps"]) >= 10_000
    ):
        raise ValueError("Stressed costs must exceed base costs and stay below 10,000 bps")
    if any(length < 30 for length in [model["lookback_sessions"], *robust["lookbacks"]]):
        raise ValueError("Model lookbacks must have at least thirty sessions")
    if any(temp <= 0 for temp in [model["temperature"], *robust["temperatures"]]):
        raise ValueError("Temperatures must be positive")
    if not (1 <= model["forecast_sessions"] <= 252 and 1 <= model["weight_grid_units"] <= 100):
        raise ValueError("Forecast horizon and grid must be within supported bounds")
    if not (model["pooled_prior_sessions"] > 0 and model["risk_aversion"] > 0):
        raise ValueError("Prior strength and risk aversion must be positive")
    if not (0 < model["max_weight"] <= 1) or not all(
        0 <= model[key] <= 1 for key in ("mean_shrinkage", "covariance_shrinkage")
    ):
        raise ValueError("Invalid weight cap or shrinkage fraction")


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}", flush=True)


def main():
    deadline = monotonic() + 780
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    assets = config["universe"]
    risk_free_symbol = config["risk_free_ticker"]
    symbols = [*assets, risk_free_symbol]
    validate_config(config, assets, symbols)
    dates = config["dates"]
    raw, fetched_at = fetch_prices(symbols, dates)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(
        "PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized open/close, "
        "explicit ex-date cash distributions",
        flush=True,
    )
    opens, closes, distributions = price_tables(raw, symbols)
    sessions = closes.index
    if (pd.Timestamp(dates["end"]) - sessions[-1]).days > 4:
        raise ValueError("Snapshot ends before the configured sample")
    begin = sessions.searchsorted(dates["start"])
    split = sessions.searchsorted(dates["is_end"], side="right")
    end = sessions.searchsorted(dates["end"], side="right")
    if split - begin < 2 or end - split < 2:
        raise ValueError("IS and OOS must each contain at least two sessions")
    total_returns = (closes + distributions).div(closes.shift(1)) - 1
    risk_free = total_returns[risk_free_symbol].iloc[begin:end].to_numpy(copy=True)
    risk_free[0] = closes[risk_free_symbol].iat[begin] / opens[risk_free_symbol].iat[begin] - 1
    is_length = split - begin
    is_risk_free = risk_free[:is_length]
    asset_returns = total_returns[assets]
    prices = tuple(table[assets].to_numpy() for table in (opens, closes, distributions))
    is_prices = tuple(table[:split] for table in prices)
    is_returns = asset_returns.iloc[:split]

    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    actions = allocation_grid(len(assets), model["weight_grid_units"], model["max_weight"])
    print(f"ALLOCATION_ACTIONS: {len(actions)}")
    is_forecasts, is_fallbacks = monthly_forecasts(is_returns, begin, split, config, deadline)
    is_targets = targets_for(is_forecasts, actions, model["risk_aversion"], model["temperature"])

    print("ROBUSTNESS (IS ONLY)", flush=True)
    trials = 1
    for lookback in robustness["lookbacks"]:
        variant = {**config, "model": {**model, "lookback_sessions": lookback}}
        forecasts, fallbacks = monthly_forecasts(is_returns, begin, split, variant, deadline)
        targets = targets_for(forecasts, actions, model["risk_aversion"], model["temperature"])
        sample = simulate(*is_prices, targets, begin, split, friction)
        print_metrics(
            f"LOOKBACK {lookback} (model fallbacks {fallbacks})", metrics(sample, is_risk_free)
        )
        trials += 1
    for temperature in robustness["temperatures"]:
        targets = targets_for(is_forecasts, actions, model["risk_aversion"], temperature)
        sample = simulate(*is_prices, targets, begin, split, friction)
        print_metrics(f"TEMPERATURE {temperature}", metrics(sample, is_risk_free))
        trials += 1
    pooled, _ = monthly_forecasts(is_returns, begin, split, config, deadline, use_regime=False)
    targets = targets_for(pooled, actions, model["risk_aversion"], model["temperature"])
    sample = simulate(*is_prices, targets, begin, split, friction)
    print_metrics("NO REGIME", metrics(sample, is_risk_free))
    trials += 1
    multiplier = robustness["cost_multiplier"]
    sample = simulate(*is_prices, is_targets, begin, split, friction * multiplier)
    print_metrics(f"COST AND SLIPPAGE x{multiplier}", metrics(sample, is_risk_free))
    trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}", flush=True)

    oos_forecasts, oos_fallbacks = monthly_forecasts(asset_returns, split, end, config, deadline)
    oos_targets = targets_for(oos_forecasts, actions, model["risk_aversion"], model["temperature"])
    official_targets = {**is_targets, **oos_targets}
    equal = np.full(len(assets), 1.0 / len(assets))
    benchmark_targets = dict.fromkeys(official_targets, equal)
    daily = simulate(*prices, official_targets, begin, end, friction)
    baseline = simulate(*prices, benchmark_targets, begin, end, friction)
    results = period_metrics(daily, risk_free, is_length)
    benchmark = period_metrics(baseline, risk_free, is_length)
    if not results["is"]["n_trades"] or not results["oos"]["n_trades"]:
        raise RuntimeError("The default strategy needs actual simulated trades in both periods")
    print(f"MODEL_FALLBACKS: IS={is_fallbacks}/{len(is_targets)} OOS={oos_fallbacks}/{len(oos_targets)}")
    for period in results:
        print_metrics(period.upper(), results[period])
        print_metrics(f"BENCHMARK EQUAL WEIGHT {period.upper()}", benchmark[period])

    payload = {
        "strategy": config["strategy"],
        "data_range": [sessions[begin].date().isoformat(), sessions[end - 1].date().isoformat()],
        **results,
        "benchmark": {"name": "Monthly equal weight", **benchmark["full"], **benchmark},
    }
    print_metrics("RESULTS_JSON", payload)


if __name__ == "__main__":
    main()

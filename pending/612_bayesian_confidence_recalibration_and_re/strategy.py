"""C206. Monthly robust sector allocation with Bayesian confidence recalibration.

Paper: https://arxiv.org/abs/2609.03741
Research references (ideas only, independently implemented):
Riskfolio-Lib (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://portfoliooptimization.org/riskfoliolib/portfolio.html
https://pypi.org/project/riskfolio-lib/
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Palomar, Chapter 14 tutorial:
https://portfoliooptimizationbook.com/python-code/python-robust-portfolios.html
QuantConnect LEAN portfolio construction:
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import LinearConstraint, brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10


def validate_prices(prices, symbols, start, end):
    if prices is None or prices.empty:
        raise ValueError("Yahoo Finance returned no price panel")
    clean = prices.reindex(columns=pd.MultiIndex.from_product([["Open", "Close"], symbols]))
    clean.index = clean.index.as_unit("ns").rename("date")
    if (clean.empty or not clean.index.is_unique or not clean.index.is_monotonic_increasing
            or clean.index[0] != start or clean.index[-1] != end
            or not np.isfinite(clean.to_numpy()).all() or (clean <= 0).any().any()):
        raise ValueError("Incomplete or invalid Yahoo Finance open/close panel")
    return clean


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    request = json.dumps([symbols, str(start.date()), str(end.date()), "adjusted-v1"])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    path = CACHE / f"prices_{key}.csv"
    if path.exists():
        with path.open() as cached:
            fetched_at = cached.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        return validate_prices(prices, symbols, start, end), fetched_at

    with TemporaryDirectory(dir=CACHE) as transient_cache:
        yf.set_tz_cache_location(transient_cache)
        for attempt in range(2):
            prices = yf.download(
                symbols, start=start.date().isoformat(), end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=True, threads=False, progress=False, keepna=True, timeout=12,
            )
            try:
                prices = validate_prices(prices, symbols, start, end)
                break
            except ValueError:
                if attempt == 1:
                    raise

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(fetched_at + "\n")
            prices.to_csv(temporary, index_label="date")
            temporary.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


class GaussianVintage:
    def __init__(self, excess, signal_row, settings):
        lookback = settings["lookback_sessions"]
        prior_count = settings["prior_sessions"]
        end = signal_row + 1
        start = end - lookback
        if start <= prior_count:
            raise ValueError("Insufficient warmup observations for the first confidence set")

        sample = excess[start:end]
        sample_covariance = np.cov(sample, rowvar=False, ddof=1)
        shrinkage = settings["covariance_shrinkage"]
        covariance = (1 - shrinkage) * sample_covariance + shrinkage * np.diag(np.diag(sample_covariance))
        eigenvalues, eigenvectors = np.linalg.eigh(covariance)
        if eigenvalues[0] <= 0:
            raise ValueError("The shrunk covariance must be positive definite")
        self.root = (eigenvectors * np.sqrt(eigenvalues)) @ eigenvectors.T
        self.upper_covariance = covariance * (1 + settings["covariance_margin"])

        # The prior mean pools an earlier, disjoint block across all sectors.
        prior_mean = excess[start - prior_count:start].mean()
        self.initial_sum = sample.sum(axis=0) + prior_count * prior_mean
        self.initial_count = lookback + prior_count
        self.end = end

    def posterior(self, excess, signal_row, settings):
        new_sample = excess[self.end:signal_row + 1]
        count = self.initial_count + len(new_sample)
        mean = (self.initial_sum + new_sample.sum(axis=0)) / count
        # In whitened coordinates, V = I / count and the natural displacement
        # budget is z * sqrt(count) for fresh sets. Inheritance freezes that budget.
        radius_count = count if settings["protocol"] == "fresh" else self.initial_count
        radius = settings["confidence_z"] * np.sqrt(radius_count) / count
        return mean, radius


def robust_target(vintage, mean, radius, previous_weights, settings):
    size = len(mean)
    identity = np.eye(size)
    # Express epigraph coordinates in percentage points to condition the solver.
    root = 100 * vintage.root
    budget_row = np.r_[np.ones(size), np.zeros(size)]
    inequalities = np.vstack([
        np.c_[root.T, -identity], np.c_[-root.T, -identity], budget_row,
    ])
    constraints = LinearConstraint(inequalities, -np.inf, np.r_[np.zeros(2 * size), 1.0])
    annual_mean = SESSIONS_PER_YEAR * mean
    risk = settings["risk_aversion"] * SESSIONS_PER_YEAR * vintage.upper_covariance
    penalty = settings["smoothing"]
    ambiguity = SESSIONS_PER_YEAR * radius / 100

    def objective(decision):
        weights, magnitudes = decision[:size], decision[size:]
        change = weights - previous_weights
        marginal_risk = risk @ weights
        loss = (0.5 * weights @ marginal_risk - annual_mean @ weights
                + ambiguity * magnitudes.sum() + 0.5 * penalty * (change @ change))
        gradient = np.r_[marginal_risk - annual_mean + penalty * change, np.full(size, ambiguity)]
        return loss, gradient

    cap = settings["max_sector_weight"]
    initial = np.clip(previous_weights, 0.0, cap)
    result = minimize(
        objective, np.r_[initial, np.abs(root.T @ initial)], jac=True, method="SLSQP",
        bounds=[(0.0, cap)] * size + [(0.0, None)] * size,
        constraints=constraints, options={"ftol": 1e-12, "maxiter": 150},
    )
    if (not result.success or not np.isfinite(result.x).all()
            or np.max(inequalities @ result.x - constraints.ub) > 1e-8):
        raise RuntimeError(f"Robust optimization failed: {result.message}")
    weights = np.clip(result.x[:size], 0.0, cap)
    weights[weights < TRADE_TOLERANCE] = 0.0
    return weights / max(1.0, weights.sum())


def rebalance_at_open(positions, cash, weights, friction):
    """Solve for investable value after costs using only the open marks."""
    before = float(positions.sum() + cash)
    if np.abs(weights * before - positions).sum() <= TRADE_TOLERANCE * before:
        return positions, cash, 0.0, 0

    # Use fractions of the pre-fill value to keep the solver scale independent.
    current = positions / before

    def residual(fraction):
        return fraction + friction * np.abs(fraction * weights - current).sum() - 1.0

    fraction = brentq(residual, 0.0, 1.0, xtol=1e-14)
    after = fraction * before
    updated = weights * after
    trades = np.abs(updated - positions) / before
    remaining = before - (float(updated.sum()) + before * friction * trades.sum())
    if remaining < -TRADE_TOLERANCE * before:
        raise RuntimeError("Rebalance would create negative cash")
    return updated, max(0.0, remaining), float(trades.sum()), int((trades > TRADE_TOLERANCE).sum())


def simulate(opens, closes, start, universe, cash_proxy, settings, execution):
    dates = closes.index
    first = dates.get_loc(start)
    months = dates.to_period("M")
    fills = np.flatnonzero(months[1:] != months[:-1]) + 1
    fills = fills[fills >= first]
    if len(fills) == 0 or fills[0] != first:
        raise ValueError("Evaluation must start on the first exchange session of a month")
    lag = execution["signal_lag_sessions"]
    signals = {fill - lag: fill for fill in fills}
    if min(signals) < 1:
        raise ValueError("Insufficient history for the configured signal lag")

    symbols = universe + [cash_proxy]
    sector_count = len(universe)
    daily = closes[symbols].pct_change()
    excess = daily[universe].sub(daily[cash_proxy], axis=0).to_numpy()
    open_marks = (opens[symbols] / closes[symbols].shift()).to_numpy()
    close_marks = (closes[symbols] / opens[symbols]).to_numpy()
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    positions = np.zeros(len(symbols))
    cash = value = 1.0
    pending = {}
    vintage_key = None
    observations = []

    for row in range(min(signals), len(dates)):
        positions *= open_marks[row]
        turnover = 0.0
        trades = 0
        if row in pending:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, pending.pop(row), friction,
            )
        positions *= close_marks[row]
        new_value = float(positions.sum() + cash)
        if row >= first:
            observations.append((new_value / value - 1.0, turnover, trades))
        value = new_value

        if row in signals:
            fill = signals[row]
            fill_date = dates[fill]
            key = (fill_date.year, (fill_date.month - 1) // settings["vintage_months"])
            if key != vintage_key:
                vintage = GaussianVintage(excess, row, settings)
                vintage_key = key
            mean, radius = vintage.posterior(excess, row, settings)
            sector_weights = robust_target(vintage, mean, radius, positions[:sector_count] / value, settings)
            pending[fill] = np.r_[sector_weights, max(0.0, 1.0 - sector_weights.sum())]

    return pd.DataFrame(observations, index=dates[first:], columns=["return", "turnover", "trades"])


def benchmark_results(opens, closes, start, benchmark, execution):
    prices = closes[benchmark].loc[start:]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    daily_results = pd.DataFrame({"return": prices.pct_change(), "turnover": 0.0, "trades": 0})
    fraction = 1.0 / (1.0 + friction)
    daily_results.loc[start] = [fraction * prices.iloc[0] / opens.at[start, benchmark] - 1.0, fraction, 1]
    return daily_results


def metrics(daily_results, reference):
    returns = daily_results["return"]
    excess = returns - reference.reindex(returns.index)
    if not np.isfinite(excess).all() or len(returns) < 2:
        raise ValueError("Metrics require at least two sessions and a complete risk-free reference")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() * np.sqrt(SESSIONS_PER_YEAR) / volatility) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() * np.sqrt(SESSIONS_PER_YEAR) / excess_volatility) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open() as source:
        config = yaml.safe_load(source)
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    warmup, start, is_end, end = (dates[key] for key in ("warmup_start", "start", "is_end", "end"))
    universe, cash_proxy, benchmark = config["universe"], config["cash_proxy"], config["benchmark"]
    symbols = universe + [cash_proxy, benchmark]
    execution, settings = config["execution"], config["model"]
    robustness = config["robustness"]
    multiplier = robustness["cost_multiplier"]
    protocol = robustness["alternative_protocol"]
    friction_bps = execution["cost_bps"] + execution["slippage_bps"]
    if (len(universe) < 2 or len(set(symbols)) != len(symbols) or any("-" in symbol for symbol in symbols)
            or not warmup < start < is_end < end):
        raise ValueError("Check the ETF universe and chronological sample dates")
    if (not isinstance(execution["signal_lag_sessions"], int) or execution["signal_lag_sessions"] < 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0
            or friction_bps * multiplier >= 10_000):
        raise ValueError("Check the signal lag and execution frictions")
    if (settings["lookback_sessions"] < 2 or settings["prior_sessions"] < 1
            or settings["vintage_months"] not in (1, 2, 3, 4, 6, 12)
            or not 0 < settings["covariance_shrinkage"] <= 1
            or not 0 <= settings["covariance_margin"] <= 1
            or min(settings["confidence_z"], settings["risk_aversion"], settings["smoothing"]) <= 0
            or not 0 < settings["max_sector_weight"] <= 1
            or settings["protocol"] not in {"fresh", "inherited"}):
        raise ValueError("Check the Bayesian model settings")
    if (multiplier <= 1 or protocol not in {"fresh", "inherited"}
            or any(z <= 0 for z in robustness["confidence_z"])):
        raise ValueError("Check the robustness settings")

    prices, fetched_at = load_prices(symbols, warmup, end)
    opens, closes = prices["Open"], prices["Close"]
    if is_end not in closes.index:
        raise ValueError("IS end must be a trading session")
    reference = closes[cash_proxy].pct_change()
    reference.loc[start] = closes.at[start, cash_proxy] / opens.at[start, cash_proxy] - 1.0
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted total-return open and close")
    print("ROBUSTNESS (IS only; default parameters fixed before performance runs)")
    variants = [(f"confidence_z={z}", {**settings, "confidence_z": z}, execution) for z in robustness["confidence_z"]]
    variants.append((f"protocol={protocol}", {**settings, "protocol": protocol}, execution))
    higher_cost = {**execution, "cost_bps": execution["cost_bps"] * multiplier,
                   "slippage_bps": execution["slippage_bps"] * multiplier}
    variants.append((f"frictions={multiplier:g}x", settings, higher_cost))
    configurations = {(json.dumps(settings, sort_keys=True), json.dumps(execution, sort_keys=True))}
    for name, model_variant, execution_variant in variants:
        case = (json.dumps(model_variant, sort_keys=True), json.dumps(execution_variant, sort_keys=True))
        if case in configurations:
            continue
        subset = simulate(opens.loc[:is_end], closes.loc[:is_end], start, universe, cash_proxy,
                          model_variant, execution_variant)
        print(f"  {name} {json.dumps(metrics(subset, reference), allow_nan=False)}")
        configurations.add(case)

    daily_results = simulate(opens, closes, start, universe, cash_proxy, settings, execution)
    benchmark_daily = benchmark_results(opens, closes, start, benchmark, execution)
    inside = daily_results.loc[:is_end]
    outside = daily_results.loc[daily_results.index > is_end]
    results = {
        "strategy": config["strategy"],
        "data_range": [str(daily_results.index[0].date()), str(daily_results.index[-1].date())],
        "is": metrics(inside, reference),
        "oos": metrics(outside, reference),
        "full": metrics(daily_results, reference),
        "benchmark": metrics(benchmark_daily, reference),
    }
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("Default strategy must execute fills in both samples")
    print(f"PARAM_COMBOS_TRIED: {len(configurations)}")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

"""Weekly financial-stock minimum variance with a quenched spectral diagnostic.

Ixandra Achitouv, Vincent Lahoche, and Dine Ousmane Samary (2024),
Signal inference in financial stock return correlations through phase-ordering
kinetics in the quenched regime, CC BY 4.0:
https://arxiv.org/abs/2409.19711
https://arxiv.org/html/2409.19711v1
Journal version (2025), CC BY 4.0: https://doi.org/10.1371/journal.pone.0334436
RN-Finance author replication (no code license found), read for its inverse
spectrum, critical temperature approximation, and numerical dynamics:
https://github.com/Eleo22/RN-Finance
https://github.com/Eleo22/RN-Finance/blob/main/functions_RDW.py
Riskfolio-Lib (BSD-3-Clause), read for residual eigenvalue averaging and
correlation normalization:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
The implementation uses original code and public price data.
Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily equity and
ETF prices, splits and cash distributions.
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
RUN_LIMIT_SECONDS = 14 * 60


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    max_weight: float
    edge_modes: int
    potential_minimum: float
    temperature_fraction: float
    temperature_horizon: float
    null_draws: int
    curvature_quantile: float
    null_seed: int
    keep_bulk_edge: bool = True


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    commission_bps: float
    slippage_bps: float
    distribution_delay_sessions: int

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) * 1e-4


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Keep the complete yfinance table as CSV before any model transforms."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    query = repr((sorted(symbols), start, end_exclusive, "daily_unadjusted_with_actions"))
    snapshot = cache_dir / f"yahoo_{sha256(query.encode()).hexdigest()[:16]}.csv"

    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yfinance_") as library_cache:
            yf.set_tz_cache_location(library_cache)
            raw = yf.download(
                list(symbols), start=start, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, keepna=True, repair=False,
                progress=False, threads=6, timeout=10,
            )
        if raw is None or raw.empty:
            raise ValueError("Yahoo Finance returned no daily bars")
        for field in ("Open", "Close"):
            prices = raw[field].reindex(columns=symbols)
            invalid = ~np.isfinite(prices) | (prices <= 0)
            if invalid.any().any():
                missing = invalid.columns[invalid.any()].tolist()
                raise ValueError(f"Yahoo Finance returned incomplete {field} data for {missing}")
        if raw.index[0] != pd.Timestamp(start) or raw.index[-1] != pd.Timestamp(end):
            raise ValueError("Yahoo Finance bars do not span the configured dates")
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary.write(csv_bytes)
        Path(temporary.name).replace(snapshot)

    with snapshot.open(encoding="utf-8", newline="") as source:
        key, _, fetched_at = source.readline().strip().partition("=")
        if key != "# fetched_at" or datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError("Yahoo Finance cache must have a timezone-aware fetch timestamp")
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


# --- END DATA FETCH ---


def price_tables(raw, symbols, start, end):
    raw = raw.loc[start:end]
    dates = raw.index
    if (dates.empty or not dates.is_unique or not dates.is_monotonic_increasing
            or dates[0] != pd.Timestamp(start) or dates[-1] != pd.Timestamp(end)):
        raise ValueError("Expected ordered, unique sessions spanning the configured dates")
    opening = raw["Open"].reindex(columns=symbols)
    closing = raw["Close"].reindex(columns=symbols)
    for field, prices in (("Open", opening), ("Close", closing)):
        invalid = ~np.isfinite(prices) | (prices <= 0)
        if invalid.any().any():
            raise ValueError(f"Incomplete {field} history for {invalid.columns[invalid.any()].tolist()}")
    distributions = raw["Dividends"].reindex(columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=symbols).fillna(0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Missing or invalid cash distributions")
    return opening, closing, distributions


def quenched_curvature(spectra, model):
    """Return the initial F'' in the shifted inverse spectrum of each bulk."""
    inverse_modes = 1 / spectra - 1 / spectra[..., -1:]
    doubled_modes = 2 * inverse_modes
    horizon = model.temperature_horizon
    integral = np.full_like(inverse_modes, horizon)
    np.divide(-np.expm1(-horizon * doubled_modes), doubled_modes, out=integral, where=doubled_modes > 0)
    critical_temperature = model.potential_minimum / (2 * integral.mean(axis=-1, keepdims=True))
    temperature = model.temperature_fraction * critical_temperature

    # q(0)=1, a=mean(q^2), and ell=-1+a/a*. The Ito term in a'(0) is 2T.
    drift = -1 + 1 / model.potential_minimum
    drift_derivative = (2 / model.potential_minimum) * (
        temperature - drift - inverse_modes.mean(axis=-1, keepdims=True)
    )
    return (inverse_modes[..., -model.edge_modes:] + drift) ** 2 - drift_derivative


@lru_cache(maxsize=128)
def gaussian_bulk_spectra(lookback, bulk_count, draws, seed):
    degrees = lookback - 1
    rng = np.random.default_rng(np.random.SeedSequence([seed, lookback, bulk_count]))
    observations = rng.standard_normal((draws, degrees, bulk_count))
    matrices = observations.transpose(0, 2, 1) @ observations / degrees
    spectra = np.linalg.eigvalsh(matrices)
    return spectra / spectra.mean(axis=-1, keepdims=True)


def cleaned_covariance(window, model):
    centered = window - window.mean(axis=0)
    degrees = len(centered) - 1
    volatility = np.sqrt(np.sum(centered**2, axis=0) / degrees)
    if not (volatility > 0).all():
        raise ValueError("Zero volatility in the risk-estimation window")
    standardized = centered / volatility
    eigenvalues, directions = np.linalg.eigh(standardized.T @ standardized / degrees)
    if eigenvalues[0] <= 0:
        raise ValueError("Expected a positive definite sample correlation matrix")

    bulk_count = len(eigenvalues)
    while bulk_count > model.edge_modes + 1:
        bulk = eigenvalues[:bulk_count]
        mp_edge = bulk.mean() * (1 + np.sqrt(bulk_count / degrees)) ** 2
        if bulk[-1] <= mp_edge:
            break
        bulk_count -= 1

    bulk = eigenvalues[:bulk_count]
    pool = np.ones(bulk_count, dtype=bool)
    if model.keep_bulk_edge:
        null = gaussian_bulk_spectra(model.lookback_sessions, bulk_count, model.null_draws, model.null_seed)
        threshold = np.quantile(quenched_curvature(null * bulk.mean(), model), model.curvature_quantile, axis=0)
        curvature_is_high = quenched_curvature(bulk, model) > threshold
        above_bulk_mean = bulk[-model.edge_modes:] > bulk.mean()
        pool[-model.edge_modes:] = ~(curvature_is_high & above_bulk_mean)

    spectrum = eigenvalues.copy()
    spectrum[np.flatnonzero(pool)] = bulk[pool].mean()
    correlation = (directions * spectrum) @ directions.T
    scale = volatility / np.sqrt(np.diag(correlation))
    return correlation * np.outer(scale, scale), int((~pool).sum())


def minimum_variance(covariance, cap):
    count = len(covariance)
    initial = np.full(count, 1 / count)
    scaled = covariance / np.diag(covariance).mean()
    solution = minimize(
        lambda weights: weights @ scaled @ weights, initial,
        jac=lambda weights: 2 * (scaled @ weights),
        method="SLSQP", bounds=[(0.0, cap)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-11, "maxiter": 250},
    )
    if not solution.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {solution.message}")
    weights = np.clip(solution.x, 0, cap)
    return weights / weights.sum()


def weekly_rows(dates, start):
    weeks = dates.to_period("W-SUN")
    start_row = dates.searchsorted(pd.Timestamp(start))
    return [row for row in range(start_row, len(dates)) if row == start_row or weeks[row] != weeks[row - 1]]


def weekly_targets(closing, distributions, start, model, execution):
    log_returns = np.log((closing + distributions) / closing.shift(1)).to_numpy()
    targets = {}
    retained = 0
    retained_weeks = 0
    for fill_row in weekly_rows(closing.index, start):
        signal_row = fill_row - execution.signal_lag_sessions
        first = signal_row - model.lookback_sessions + 1
        if first < 1:
            raise ValueError("Insufficient pre-start data for the requested rolling window and lag")
        covariance, edge_count = cleaned_covariance(log_returns[first:signal_row + 1], model)
        targets[fill_row] = minimum_variance(covariance, model.max_weight)
        retained += edge_count
        retained_weeks += edge_count > 0
    return targets, {"rebalance_weeks": len(targets), "edge_weeks": retained_weeks, "edge_modes": retained}


def fill_at_open(positions, cash, open_price, weights, friction):
    current = positions * open_price
    investable = cash + current.sum()
    low, high = 0.0, investable
    for _ in range(48):
        proposed = (low + high) / 2
        traded = np.abs(proposed * weights - current).sum()
        if proposed + traded * friction <= investable:
            low = proposed
        else:
            high = proposed

    changes = low * weights - current
    changes[np.abs(changes) < investable * 1e-12] = 0.0
    sales = -np.minimum(changes, 0)
    buys = np.maximum(changes, 0)
    cash += sales.sum() * (1 - friction)
    buy_cost = buys.sum() * (1 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
        buy_cost = cash
    cash -= buy_cost
    return (current - sales + buys) / open_price, cash, (sales + buys).sum(), np.count_nonzero(sales + buys)


def simulate(opening, closing, distributions, targets, start, execution):
    dates = opening.index
    start_row = dates.searchsorted(pd.Timestamp(start))
    open_values = opening.to_numpy()
    close_values = closing.to_numpy()
    payouts = distributions.to_numpy()
    delay = execution.distribution_delay_sessions
    payments = np.zeros(len(dates) + delay)
    positions = np.zeros(open_values.shape[1])
    cash, receivable, previous_value = 1.0, 0.0, 1.0
    daily_results = []
    for row in range(start_row, len(dates)):
        cash += payments[row]
        receivable -= payments[row]
        prior_positions = positions
        traded, fill_count = 0.0, 0
        open_value = cash + receivable + positions @ open_values[row]
        if row in targets:
            positions, cash, traded, fill_count = fill_at_open(
                positions, cash, open_values[row], targets[row], execution.friction
            )
        # Ex-date entitlement belongs to positions going into the session.
        distribution = prior_positions @ payouts[row]
        receivable += distribution
        payments[row + delay] += distribution
        value = cash + receivable + positions @ close_values[row]
        daily_results.append((value / previous_value - 1, traded / open_value, fill_count, cash))
        previous_value = value
    return pd.DataFrame(daily_results, index=dates[start_row:], columns=["return", "turnover", "trades", "cash"])


def metrics(daily, reference_returns):
    returns = daily["return"].to_numpy()
    excess = returns - reference_returns.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualize = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualize),
        "sharpe": float(returns.mean() / volatility * annualize),
        "sharpe_excess": float(excess.mean() / excess_volatility * annualize),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def report(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}", flush=True)


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    data_start, start, split, end = (dates[key] for key in ("data_start", "backtest_start", "is_end", "backtest_end"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    assets = config["universe"]["stocks"]
    benchmark = config["universe"]["benchmark"]
    proxy = config["universe"]["risk_free_proxy"]
    symbols = [*assets, benchmark, proxy]
    if len(set(symbols)) != len(symbols) or len(assets) * model.max_weight < 1:
        raise ValueError("Allocation needs distinct symbols and a feasible weight cap")
    if (model.lookback_sessions <= len(assets) + 1 or not 1 <= model.edge_modes < len(assets)
            or not 0 < model.curvature_quantile < 1 or model.null_draws < 2
            or model.potential_minimum <= 1 or model.temperature_horizon <= 0
            or not 0 <= model.temperature_fraction < 1):
        raise ValueError("Invalid covariance or curvature settings")
    if (not data_start < start < split < end or execution.signal_lag_sessions < 1
            or execution.distribution_delay_sessions < 1 or not 0 <= execution.friction < 1
            or min(execution.commission_bps, execution.slippage_bps) < 0):
        raise ValueError("Invalid calendar, lag, or cost settings")

    raw, fetched_at = fetch_raw_prices(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open and Close with explicit ex-date cash distributions", flush=True)
    opening, closing, distributions = price_tables(raw, symbols, data_start, end)
    if not pd.DatetimeIndex([start, split]).isin(closing.index).all():
        raise ValueError("The configured backtest start and IS end must be trading sessions")
    reference = ((closing[proxy] + distributions[proxy]) / closing[proxy].shift(1) - 1).rename(proxy)
    stock_prices = (opening[assets], closing[assets], distributions[assets])
    is_prices = tuple(prices.loc[:split] for prices in stock_prices)

    robust = config["robustness"]
    if min(robust["lookback_sessions"]) <= len(assets) + 1:
        raise ValueError("Sensitivity windows need more observations than assets")
    higher_cost = replace(
        execution, commission_bps=execution.commission_bps * robust["friction_multiplier"],
        slippage_bps=execution.slippage_bps * robust["friction_multiplier"],
    )
    if not execution.friction < higher_cost.friction < 1:
        raise ValueError("Invalid higher-cost variant")
    variants = [("default", model, execution)]
    variants.extend((f"lookback_{window}", replace(model, lookback_sessions=window), execution)
                    for window in robust["lookback_sessions"])
    variants.extend([("plain_mp_clipping", replace(model, keep_bulk_edge=False), execution),
                     ("higher_friction", model, higher_cost)])
    print("ROBUSTNESS (IS only)", flush=True)
    for label, trial_model, trial_execution in variants:
        targets, counts = weekly_targets(*is_prices[1:], start, trial_model, trial_execution)
        trial_daily = simulate(*is_prices, targets, start, trial_execution)
        if label == "default":
            is_replay = trial_daily
        report(f"ROBUSTNESS {label}", {**metrics(trial_daily, reference.loc[:split]), **counts})

    targets, counts = weekly_targets(*stock_prices[1:], start, model, execution)
    daily = simulate(*stock_prices, targets, start, execution)
    pd.testing.assert_frame_equal(daily.loc[:split], is_replay, check_exact=True)
    if daily["trades"].sum() == 0 or daily["cash"].min() < 0:
        raise RuntimeError("Expected actual simulated fills and nonnegative cash")
    print("LOOK_AHEAD_CHECK: lagged close and ex-date inputs, open-only sizing, split-adjusted units, matched IS prefix replay",
          flush=True)
    report("SPECTRAL_DIAGNOSTICS", counts)
    print(f"PARAM_COMBOS_TRIED: {len(variants)}", flush=True)

    benchmark_targets = {row: np.ones(1) for row in weekly_rows(opening.index, start)}
    benchmark_daily = simulate(opening[[benchmark]], closing[[benchmark]], distributions[[benchmark]],
                               benchmark_targets, start, execution)
    split_date = pd.Timestamp(split)
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(daily.loc[:split], reference),
        "oos": metrics(daily.loc[daily.index > split_date], reference),
        "full": metrics(daily, reference),
        "benchmark": {"name": benchmark, **metrics(benchmark_daily, reference)},
    }
    for label in ("is", "oos", "full", "benchmark"):
        report(label.upper(), results[label])
    report("RESULTS_JSON", results)


if __name__ == "__main__":
    signal.alarm(RUN_LIMIT_SECONDS)
    main()
    signal.alarm(0)

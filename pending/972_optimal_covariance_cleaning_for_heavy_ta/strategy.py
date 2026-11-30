"""Rolling finite-dimensional covariance cleaning and minimum-variance allocation.

Data source: https://finance.yahoo.com/ via yfinance (daily ETF prices and actions).
Paper: Christian Bongiorno and Marco Berritta (2023), Optimal Covariance Cleaning
for Heavy-Tailed Distributions: Insights from Information Theory.
https://arxiv.org/abs/2304.14098 and https://arxiv.org/pdf/2304.14098
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Research references (ideas only, independently implemented):
KL-StudentsT (no explicit license found):
https://gitlab-research.centralesupelec.fr/2019bongiornc/kl-studentst
https://gitlab-research.centralesupelec.fr/2019bongiornc/kl-studentst/-/blob/main/KL.py
pyRMT (MIT): https://github.com/GGiecold/pyRMT and https://pypi.org/project/pyRMT/
fitHeavyTail (GPL-3): https://github.com/convexfi/fitHeavyTail
https://github.com/convexfi/fitHeavyTail/blob/master/R/fit_mvt.R
"""

from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


SESSIONS_PER_YEAR = 252
TRADE_FRACTION_TOL = 1e-10


# --- DATA FETCH (network) ---
def fetch_yahoo(tickers, start, end):
    """Return the unmodified yfinance table and its UTC download time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_key = (sorted(tickers), start.isoformat(), end.isoformat(), "ohlc_actions_v1")
    digest = sha256(json.dumps(request_key).encode()).hexdigest()[:20]
    cache_path = cache_dir / f"yahoo_{digest}.csv"
    stamp_prefix = "# fetched_at="

    if not cache_path.exists():
        from tempfile import TemporaryDirectory

        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers,
                start=start.isoformat(),
                end=(end + timedelta(days=1)).isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                group_by="column",
                multi_level_index=True,
                ignore_tz=True,
                threads=4,
                progress=False,
                timeout=10,
            )
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned no prices")
            for field in ("Open", "Close", "Dividends"):
                columns = raw[field].reindex(columns=tickers)
                missing = columns.columns[columns.isna().any()]
                if len(missing):
                    raise RuntimeError(f"Incomplete Yahoo {field} data for {', '.join(missing)}")
            if raw.index[0].date() != start or raw.index[-1].date() != end:
                raise RuntimeError("Yahoo Finance did not cover both configured endpoint sessions")

            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            staging_path = Path(scratch) / cache_path.name
            with staging_path.open("wb") as destination:
                destination.write(f"{stamp_prefix}{fetched_at}\n".encode())
                destination.write(raw.to_csv(lineterminator="\n").encode())
            staging_path.replace(cache_path)

    with cache_path.open("rb") as source:
        stamp = source.readline().decode().strip()
        if not stamp.startswith(stamp_prefix):
            raise ValueError(f"Missing download time in {cache_path.name}")
        fetched_at = stamp.removeprefix(stamp_prefix)
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    risk_free_returns: np.ndarray


@dataclass(frozen=True)
class Model:
    estimator: str
    lookback: int
    calibration_fraction: float
    degrees_of_freedom: float
    log_spectrum_penalty: float
    eigenvalue_ratio_limit: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    commission_bps: float
    slippage_bps: float
    max_weight: float
    max_bond_weight: float


def prepare_market(raw, tickers, risk_free_ticker):
    dates = pd.DatetimeIndex(raw.index)
    if dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing Yahoo Finance session dates")
    symbols = [*tickers, risk_free_ticker]
    opens = raw["Open"].reindex(columns=symbols)
    closes = raw["Close"].reindex(columns=symbols)
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Expected complete, positive daily ETF prices")

    distributions = raw["Dividends"].reindex(columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        capital_gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        distributions = distributions + capital_gains
    amounts = distributions.to_numpy()
    if not np.isfinite(amounts).all() or (amounts < 0).any():
        raise ValueError("Expected complete, nonnegative cash distributions")

    returns = (closes + distributions) / closes.shift(1) - 1.0
    return Market(
        dates,
        opens[tickers].to_numpy(),
        closes[tickers].to_numpy(),
        distributions[tickers].to_numpy(),
        returns[tickers].to_numpy(),
        returns[risk_free_ticker].to_numpy(),
    )


def fit_log_spectrum(projected_squares, prior, model):
    """Fit a penalized multivariate likelihood in the fixed eigenvector basis."""
    log_prior = np.log(prior)
    log_limit = np.log(model.eigenvalue_ratio_limit)
    bounds = list(zip(log_prior - log_limit, log_prior + log_limit))
    degrees = model.degrees_of_freedom
    dimension = len(prior)

    def objective(log_spectrum):
        scaled_squares = projected_squares * np.exp(-log_spectrum)
        distance = scaled_squares.sum(axis=1)
        prior_deviation = log_spectrum - log_prior
        penalty = model.log_spectrum_penalty

        if model.estimator == "student_t":
            # Using covariance eigenvalues makes the t scale denominator nu - 2.
            radial_loss = (dimension + degrees) * np.log1p(distance / (degrees - 2))
            radial_slope = (dimension + degrees) / (degrees - 2 + distance)
        else:
            radial_loss = distance
            radial_slope = np.ones(len(distance))
        loss = 0.5 * (
            log_spectrum.sum() + radial_loss.mean() + penalty * (prior_deviation @ prior_deviation)
        )
        gradient = 0.5 * (
            1.0 - (scaled_squares * radial_slope[:, None]).mean(axis=0)
        ) + penalty * prior_deviation
        return loss, gradient

    fitted = minimize(
        objective, log_prior, jac=True, bounds=bounds, method="L-BFGS-B",
        options={"ftol": 1e-12, "gtol": 1e-7, "maxiter": 200},
    )
    if not fitted.success:
        raise RuntimeError(f"Spectrum fit failed ({model.estimator}): {fitted.message}")
    return np.exp(fitted.x)


def clean_covariance(window, model):
    calibration_size = round(len(window) * model.calibration_fraction)
    basis_data = window[:-calibration_size]
    calibration_data = window[-calibration_size:]
    location = basis_data.mean(axis=0)
    scale = basis_data.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("Cannot estimate a spectrum for an asset with zero sample variation")

    standardized_basis = (basis_data - location) / scale
    correlation = standardized_basis.T @ standardized_basis / (len(basis_data) - 1)
    eigenvalues, directions = np.linalg.eigh(correlation)
    dimension = len(scale)
    noise_boundary = (1.0 + np.sqrt(dimension / (len(basis_data) - 1))) ** 2
    noise = eigenvalues <= noise_boundary
    if noise.any():
        eigenvalues[noise] = eigenvalues[noise].mean()
    prior = np.maximum(eigenvalues, 1e-8)

    spectrum = prior
    if model.estimator != "mp":
        projected = ((calibration_data - location) / scale) @ directions
        spectrum = fit_log_spectrum(projected**2, prior, model)
    scaled_directions = scale[:, None] * directions
    return (scaled_directions * spectrum) @ scaled_directions.T


def minimum_variance_weights(covariance, bond_mask, execution):
    dimension = len(covariance)
    bond_count = int(bond_mask.sum())
    bond_weight = min(bond_count / dimension, execution.max_bond_weight)
    initial = np.where(
        bond_mask, bond_weight / bond_count, (1.0 - bond_weight) / (dimension - bond_count)
    )
    scaled = covariance / np.diag(covariance).mean()
    all_assets = np.ones(dimension)
    bonds = bond_mask.astype(float)
    constraints = (
        {"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: all_assets},
        {"type": "ineq", "fun": lambda w: execution.max_bond_weight - w @ bonds,
         "jac": lambda w: -bonds},
    )
    fitted = minimize(
        lambda w: 0.5 * w @ scaled @ w,
        initial,
        jac=lambda w: scaled @ w,
        constraints=constraints,
        bounds=[(0.0, execution.max_weight)] * dimension,
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not fitted.success:
        raise RuntimeError(f"Minimum-variance allocation failed: {fitted.message}")
    weights = np.clip(fitted.x, 0.0, execution.max_weight)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, opens, weights, friction):
    open_values = positions * opens
    total_value = cash + open_values.sum()
    current_weights = open_values / total_value

    def budget_gap(invested_fraction):
        changes = invested_fraction * weights - current_weights
        return invested_fraction + friction * np.abs(changes).sum() - 1.0

    invested_fraction = brentq(budget_gap, 0.0, 1.0, xtol=1e-14)
    changes = total_value * invested_fraction * weights - open_values
    changes[np.abs(changes) <= total_value * TRADE_FRACTION_TOL] = 0.0

    sales = np.maximum(-changes, 0.0)
    purchases = np.maximum(changes, 0.0)
    cash_after_sales = cash + sales.sum() * (1.0 - friction)
    purchase_cost = purchases.sum() * (1.0 + friction)
    payment = min(purchase_cost, cash_after_sales)
    if purchase_cost > 0:
        purchases *= payment / purchase_cost
    positions = (open_values - sales + purchases) / opens
    cash = cash_after_sales - payment
    turnover = (sales.sum() + purchases.sum()) / total_value
    trades = int(np.count_nonzero(sales) + np.count_nonzero(purchases))
    return positions, cash, turnover, trades


def simulate(market, start, model, execution, bond_mask):
    dates = market.dates
    first_row = dates.searchsorted(start)
    open_lag = execution.lag_sessions
    signals_begin = first_row - open_lag
    if signals_begin < 1 or first_row >= len(dates) or dates[first_row] != start:
        raise ValueError("Expected a backtest start session with earlier signal history")
    if model is not None and signals_begin < model.lookback:
        raise ValueError("Insufficient warm-up for the configured lookback")

    friction = (execution.commission_bps + execution.slippage_bps) / 10_000
    dimension = market.opens.shape[1]
    equal_weights = np.full(dimension, 1.0 / dimension)
    positions = np.zeros(dimension)
    cash = previous_value = 1.0
    pending = {}
    rows = []

    for row in range(signals_begin, len(dates)):
        if row >= first_row:
            previous_positions = positions
            turnover = trades = 0
            if row in pending:
                positions, cash, turnover, trades = rebalance_at_open(
                    positions, cash, market.opens[row], pending.pop(row), friction
                )
            cash += previous_positions @ market.distributions[row]
            close_value = cash + positions @ market.closes[row]
            rows.append((close_value / previous_value - 1.0, turnover, trades))
            previous_value = close_value

        if dates[row].month != dates[row - 1].month:
            weights = equal_weights
            if model is not None:
                past_returns = market.returns[row + 1 - model.lookback: row + 1]
                covariance = clean_covariance(past_returns, model)
                weights = minimum_variance_weights(covariance, bond_mask, execution)
            pending[row + open_lag] = weights

    daily_results = pd.DataFrame(rows, index=dates[first_row:], columns=["return", "turnover", "trades"])
    daily_results["risk_free"] = market.risk_free_returns[first_row:]
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("A metrics period requires at least two sessions")
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    growth = np.concatenate(([1.0], np.cumprod(1.0 + returns)))
    excess = returns - daily_results["risk_free"].to_numpy()

    def sharpe(series):
        std = series.std(ddof=1)
        return float(annualizer * series.mean() / std) if std > 0 else None

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualizer * returns.std(ddof=1)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, split):
    return {
        "is": metrics(daily_results.loc[:split]),
        "oos": metrics(daily_results.loc[daily_results.index > split]),
        "full": metrics(daily_results),
    }


def validate_model(model, dimension):
    calibration_size = round(model.lookback * model.calibration_fraction)
    if calibration_size < 2 or model.lookback - calibration_size <= dimension:
        raise ValueError("The lookback must support both the basis and calibration blocks")
    if model.estimator not in {"student_t", "gaussian", "mp"}:
        raise ValueError(f"Unknown spectral estimator: {model.estimator}")
    if model.degrees_of_freedom <= 2 or model.log_spectrum_penalty <= 0 or model.eigenvalue_ratio_limit <= 1:
        raise ValueError("Expected finite t covariance, a positive penalty, and a ratio limit above one")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    tickers = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    bonds = set(config["bond_tickers"])
    bond_mask = np.array([ticker in bonds for ticker in tickers])
    if len(set(tickers)) != len(tickers) or risk_free_ticker in tickers:
        raise ValueError("Expected unique universe tickers and a separate cash proxy")
    if not set(tickers) > bonds or not bonds:
        raise ValueError("The bond group must be a nonempty proper subset of the universe")
    execution = Execution(**config["execution"])
    if execution.lag_sessions < 1 or min(execution.commission_bps, execution.slippage_bps) < 0:
        raise ValueError("Expected at least one session of lag and nonnegative friction")
    if (execution.commission_bps + execution.slippage_bps) >= 10_000:
        raise ValueError("Total trading friction must be below 100%")
    bond_capacity = min(execution.max_bond_weight, bond_mask.sum() * execution.max_weight)
    other_capacity = (~bond_mask).sum() * execution.max_weight
    if bond_capacity < 0 or other_capacity + bond_capacity < 1.0:
        raise ValueError("Allocation restrictions cannot support a fully invested portfolio")

    model = Model(**config["model"])
    variants = []
    for variant in config["robustness"]:
        name = variant["name"]
        overrides = {key: value for key, value in variant.items() if key != "name"}
        variants.append((name, replace(model, **overrides)))
    for spec in [model, *(variant for _, variant in variants)]:
        validate_model(spec, len(tickers))

    dates = config["dates"]
    download_start = date.fromisoformat(dates["download_start"])
    start = pd.Timestamp(dates["backtest_start"])
    split = pd.Timestamp(dates["is_end"])
    end = date.fromisoformat(dates["end"])
    if not pd.Timestamp(download_start) < start < split < pd.Timestamp(end):
        raise ValueError("Expected ordered download, backtest, split and end dates")

    raw, fetched_at = fetch_yahoo([*tickers, risk_free_ticker], download_start, end)
    if raw.index[0].date() != download_start or raw.index[-1].date() != end:
        raise ValueError("The Yahoo snapshot does not match the configured endpoint sessions")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC and ex-date cash distributions")

    print("ROBUSTNESS (IS only)")
    is_market = prepare_market(raw.loc[:split], tickers, risk_free_ticker)
    trials = 0
    for name, variant in variants:
        variant_results = simulate(is_market, start, variant, execution, bond_mask)
        print(f"  {name}: " + json.dumps(metrics(variant_results), allow_nan=False))
        trials += 1

    market = prepare_market(raw, tickers, risk_free_ticker)
    official = simulate(market, start, model, execution, bond_mask)
    trials += 1
    official_periods = period_metrics(official, split)
    if any(period["n_trades"] == 0 for period in official_periods.values()):
        raise RuntimeError("The official strategy must record fills in both IS and OOS")
    benchmark = simulate(market, start, None, execution, bond_mask)
    benchmark_periods = period_metrics(benchmark, split)

    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(official_periods[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark_periods[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
            "is_end": official.loc[:split].index[-1].date().isoformat(),
            "oos_start": official.index[official.index > split][0].date().isoformat(),
        },
        **official_periods,
        "benchmark": {"name": "monthly_equal_weight_same_universe", **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

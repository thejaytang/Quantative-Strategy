"""Weekly Gerber-MAD, nested clustering and historical CVaR research backtest.

Data source: Yahoo Finance daily bars and distributions via yfinance.
Paper: Qiqin Zhou (2024), Portfolio Optimization with Robust Covariance and
Conditional Value-at-Risk Constraints, CC BY 4.0, https://arxiv.org/abs/2406.00610
Open-source references (independent implementation):
Riskfolio-Lib, BSD-3-Clause, https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/GerberStatistic.py
PyPortfolioOpt, MIT, https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, brentq, linprog, minimize
from scipy.sparse import eye, hstack
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits
import yaml


@dataclass(frozen=True)
class Model:
    covariance_weeks: int
    cvar_weeks: int
    gerber_threshold: float
    clusters: int
    random_seed: int
    covariance_eigen_floor: float
    cvar_confidence: float
    cvar_limit: float
    turnover_penalty: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def fetch_yahoo(symbols, start, end):
    """Return the original yfinance table and the UTC download time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    signature = "|".join(["yahoo-daily-ohlc-actions-v1", start, end, *sorted(symbols)])
    cache_file = cache_dir / f"yahoo_{sha256(signature.encode()).hexdigest()[:20]}.csv"
    if not cache_file.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as scratch_dir:
            yf.set_tz_cache_location(str(Path(scratch_dir) / "yfinance"))
            table = yf.download(
                list(symbols),
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                keepna=True,
                repair=False,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                progress=False,
                timeout=12,
            )
            if table.empty or not isinstance(table.columns, pd.MultiIndex):
                raise RuntimeError("Yahoo Finance did not return a daily quote table")
            required = pd.MultiIndex.from_product([["Open", "Close", "Dividends"], symbols])
            missing = table.reindex(columns=required).isna().any()
            if missing.any():
                raise RuntimeError(f"Incomplete Yahoo data for {missing[missing].index.tolist()}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
            staged = Path(scratch_dir) / "snapshot.csv"
            staged.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
            staged.replace(cache_file)

    with cache_file.open("rb") as source:
        prefix = "# fetched_at="
        stamp = source.readline().decode("utf-8").strip()
        if not stamp.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_file}")
        fetched_at = stamp.removeprefix(prefix)
        datetime.fromisoformat(fetched_at)
        table = pd.read_csv(
            BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=True,
        )
    return table, fetched_at
# --- END DATA FETCH ---


def market_relatives(raw, symbols):
    """Split-adjusted open and close relatives with forward ex-date distributions."""
    if not raw.index.is_monotonic_increasing or raw.index.has_duplicates:
        raise ValueError("Yahoo dates must be unique and in ascending order")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    distributions = raw["Dividends"].loc[:, symbols]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)
    for field in (opens, closes, distributions):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("Nonfinite price or distribution in Yahoo snapshot")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Invalid price or distribution in Yahoo snapshot")

    # Old positions earn the distribution before any change in exposure at the open.
    overnight = (opens + distributions) / closes.shift()
    intraday = closes / opens
    return overnight, intraday


def completed_week_returns(overnight, intraday):
    gross_returns = overnight * intraday
    # The first downloaded week lacks a previous close. Its endpoint still
    # establishes the week boundary, but its return is excluded.
    week_labels = gross_returns.index.to_period("W-FRI")
    returns = gross_returns.groupby(week_labels).prod() - 1.0
    returns.index = gross_returns.index[~week_labels.duplicated(keep="last")]
    return returns.iloc[1:]


def gerber_covariance(returns, model):
    median = np.median(returns, axis=0)
    mad = 1.4826 * np.median(np.abs(returns - median), axis=0)
    volatility = returns.std(axis=0, ddof=1)
    if np.any(mad <= 0.0) or np.any(volatility <= 0.0):
        raise ValueError("Nonpositive dispersion in the rolling covariance window")
    threshold = model.gerber_threshold * mad
    signed = (returns >= threshold).astype(float) - (returns <= -threshold)
    neutral = (signed == 0.0).astype(float)
    denominator = len(returns) - neutral.T @ neutral
    correlation = np.divide(
        signed.T @ signed, denominator,
        out=np.zeros_like(denominator), where=denominator > 0,
    )
    np.fill_diagonal(correlation, 1.0)
    covariance = correlation * np.outer(volatility, volatility)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    floor = eigenvalues[-1] * model.covariance_eigen_floor
    return (eigenvectors * np.maximum(eigenvalues, floor)) @ eigenvectors.T


def minimum_variance(covariance):
    count = len(covariance)
    if count == 1:
        return np.ones(1)
    scaled = covariance / np.diag(covariance).mean()
    solution = minimize(
        lambda weights: weights @ scaled @ weights,
        np.full(count, 1.0 / count),
        jac=lambda weights: 2.0 * scaled @ weights,
        method="SLSQP",
        bounds=Bounds(0.0, 1.0),
        constraints=LinearConstraint(np.ones(count), 1.0, 1.0),
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not solution.success:
        raise RuntimeError(f"Cluster minimum variance solve failed: {solution.message}")
    weights = np.maximum(solution.x, 0.0)
    return weights / weights.sum()


def cluster_allocations(covariance, model):
    scales = np.sqrt(np.diag(covariance))
    correlation = covariance / np.outer(scales, scales)
    distances = np.sqrt(np.clip((1.0 - correlation) / 2.0, 0.0, 1.0))
    np.fill_diagonal(distances, 0.0)
    labels = KMeans(n_clusters=model.clusters, n_init=10, random_state=model.random_seed).fit_predict(
        distances
    )
    groups = np.unique(labels)
    sleeves = np.zeros((len(covariance), len(groups)))
    for column, group in enumerate(groups):
        indices = np.flatnonzero(labels == group)
        sleeves[indices, column] = minimum_variance(covariance[np.ix_(indices, indices)])
    return sleeves


def tail_loss_vector(losses, weights, tail_mass):
    """Linear loss of the worst empirical tail, including fractional boundary mass."""
    order = np.argsort(-(losses @ weights), kind="stable")
    count = int(tail_mass)
    total = losses[order[:count]].sum(axis=0)
    total += (tail_mass - count) * losses[order[count]]
    return total / tail_mass


def minimum_tail_mix(losses, tail_mass):
    scenarios, count = losses.shape
    # For each scenario u >= losses @ weights - quantile, with u >= 0.
    inequalities = hstack((losses, -np.ones((scenarios, 1)), -eye(scenarios)), format="csc")
    solution = linprog(
        np.r_[np.zeros(count), 1.0, np.full(scenarios, 1.0 / tail_mass)],
        A_ub=inequalities,
        b_ub=np.zeros(scenarios),
        A_eq=np.r_[np.ones(count), np.zeros(1 + scenarios)][None, :],
        b_eq=[1.0],
        bounds=[(0.0, None)] * count + [(None, None)] + [(0.0, None)] * scenarios,
        method="highs",
        options={"time_limit": 3.0},
    )
    if not solution.success:
        raise RuntimeError(f"Minimum CVaR solve failed: {solution.message}")
    weights = np.maximum(solution.x[:count], 0.0)
    return weights / weights.sum()


def constrained_allocation(covariance, sleeves, losses, previous, model):
    cluster_count = sleeves.shape[1]
    asset_count = len(previous)
    annual_covariance = 52.0 * (sleeves.T @ covariance @ sleeves)
    tail_mass = (1.0 - model.cvar_confidence) * len(losses)
    unit_budget = LinearConstraint(np.r_[np.ones(cluster_count), np.zeros(asset_count)], 1.0, 1.0)
    identity = np.eye(asset_count)
    turnover_bounds = LinearConstraint(
        np.block([[sleeves, -identity], [-sleeves, -identity]]),
        -np.inf, np.r_[previous, -previous],
    )

    def objective(variables):
        mix = variables[:cluster_count]
        return mix @ annual_covariance @ mix + model.turnover_penalty * variables[cluster_count:].sum()

    def gradient(variables):
        mix = variables[:cluster_count]
        return np.r_[2.0 * annual_covariance @ mix, np.full(asset_count, model.turnover_penalty)]

    start = np.full(cluster_count, 1.0 / cluster_count)
    constraints = [unit_budget, turnover_bounds]
    for iteration in range(60):
        seed = np.r_[start, np.abs(sleeves @ start - previous)]
        result = minimize(
            objective, seed, jac=gradient, method="SLSQP", bounds=Bounds(0.0, np.inf),
            constraints=constraints, options={"ftol": 1e-11, "maxiter": 150},
        )
        if not result.success:
            raise RuntimeError(f"Constrained variance solve failed: {result.message}")
        mix = np.maximum(result.x[:cluster_count], 0.0)
        mix /= mix.sum()
        cut = tail_loss_vector(losses, mix, tail_mass)
        risk = float(cut @ mix)
        if risk <= model.cvar_limit + 1e-9:
            return sleeves @ mix, risk
        if iteration == 0:
            start = minimum_tail_mix(losses, tail_mass)
            minimum_risk = float(tail_loss_vector(losses, start, tail_mass) @ start)
            if minimum_risk > model.cvar_limit:
                return sleeves @ start * (model.cvar_limit / minimum_risk), model.cvar_limit
        constraints.append(LinearConstraint(np.r_[cut, np.zeros(asset_count)], -np.inf, model.cvar_limit))
    raise RuntimeError("CVaR constraint generation reached its iteration limit")


def signal(weekly, date, previous, model):
    history = weekly.loc[:date]
    if len(history) < max(model.covariance_weeks, model.cvar_weeks):
        raise ValueError(f"Insufficient completed weekly history before {date.date()}")
    covariance = gerber_covariance(history.tail(model.covariance_weeks).to_numpy(), model)
    sleeves = cluster_allocations(covariance, model)
    losses = -(history.tail(model.cvar_weeks).to_numpy() @ sleeves)
    return constrained_allocation(covariance, sleeves, losses, previous, model)


def rebalance_at_open(positions, cash, target, fee_rate):
    open_value = float(positions.sum() + cash)
    before = positions / open_value
    exposure = target.sum()
    if np.any(target < 0.0) or exposure > 1.0 + 1e-12:
        raise ValueError("Target must be long-only and unlevered")
    target = target / max(1.0, exposure)

    # Solve for the fraction of equity remaining after proportional fill costs.
    def budget(fraction):
        return fraction + fee_rate * np.abs(fraction * target - before).sum() - 1.0

    fraction = brentq(budget, 0.0, 1.0, xtol=1e-14)
    traded = np.abs(fraction * target - before)
    cash = max(0.0, 1.0 - target.sum()) * fraction * open_value
    positions = target * fraction * open_value
    return positions, cash, float(traded.sum()), int(np.count_nonzero(traded > 1e-9))


def simulate(overnight, intraday, first, execution, deadline, model=None):
    dates = overnight.index
    first_row = int(dates.searchsorted(first))
    positions = np.zeros(len(overnight.columns))
    cash = 1.0
    prev_value = 1.0
    open_relatives = overnight.to_numpy()
    close_relatives = intraday.to_numpy()
    scheduled = {}
    if model is None:
        scheduled[first_row] = (np.ones(1), np.nan)
        signals = set()
    else:
        weekly = completed_week_returns(overnight, intraday)
        signals = set(dates.get_indexer(weekly.index))

    daily_results = []
    for row in range(max(1, first_row - execution.lag_sessions), len(dates)):
        if monotonic() > deadline:
            raise TimeoutError("Backtest time budget exhausted")
        turnover, trades, risk, target_cash = 0.0, 0, np.nan, np.nan
        if row >= first_row:
            positions *= open_relatives[row]
            if row in scheduled:
                target, risk = scheduled.pop(row)
                positions, cash, turnover, trades = rebalance_at_open(
                    positions, cash, target, execution.fee_rate,
                )
                target_cash = max(0.0, 1.0 - target.sum())
            positions *= close_relatives[row]
            value = float(positions.sum() + cash)
            daily_results.append((value / prev_value - 1.0, turnover, trades, risk, target_cash))
            prev_value = value

        fill_row = row + execution.lag_sessions
        if row in signals and first_row <= fill_row < len(dates):
            date = dates[row]
            scheduled[fill_row] = signal(weekly, date, positions / prev_value, model)

    return pd.DataFrame(
        daily_results, index=dates[first_row:],
        columns=["return", "turnover", "trades", "target_cvar", "target_cash"],
    )


def metrics(daily, risk_free):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Each reported period needs at least two sessions")
    growth = (1.0 + returns.to_numpy()).cumprod()
    with_initial = np.r_[1.0, growth]
    annualizer = np.sqrt(252.0)
    deviation = returns.std()
    excess = returns - risk_free.loc[returns.index]
    excess_deviation = excess.std()
    return {
        "cagr": float(growth[-1] ** (252.0 / len(returns)) - 1.0),
        "ann_vol": float(deviation * annualizer),
        "sharpe": float(annualizer * returns.mean() / deviation) if deviation > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_deviation) if excess_deviation > 0 else None,
        "max_drawdown": float((with_initial / np.maximum.accumulate(with_initial) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * 252.0),
        "n_trades": int(daily["trades"].sum()),
    }


def periods(daily, risk_free, split):
    return {
        "is": metrics(daily.loc[daily.index <= split], risk_free),
        "oos": metrics(daily.loc[daily.index > split], risk_free),
        "full": metrics(daily, risk_free),
    }


def validate_settings(symbols, start, first, split, end, model, execution):
    if len(set(symbols)) != len(symbols):
        raise ValueError("Universe, benchmark and risk-free tickers must be distinct")
    if not start < first < split < end:
        raise ValueError("Dates must be ordered as data start, backtest start, IS end, backtest end")
    if not isinstance(execution.lag_sessions, int) or execution.lag_sessions < 1:
        raise ValueError("lag_sessions must be a positive integer")
    if min(execution.cost_bps, execution.slippage_bps) < 0 or execution.fee_rate >= 1.0:
        raise ValueError("Trading frictions must be nonnegative and sum to less than 100%")
    if not 2 <= model.clusters < len(symbols) - 2:
        raise ValueError("Cluster count must be at least two and less than the universe size")
    if min(model.covariance_weeks, model.cvar_weeks) < 2 or model.gerber_threshold <= 0:
        raise ValueError("Invalid covariance or CVaR window, or Gerber threshold")
    if not 0 < model.cvar_confidence < 1 or not 0 < model.cvar_limit < 1:
        raise ValueError("CVaR confidence and loss cap must both be between zero and one")
    if not 0 < model.covariance_eigen_floor <= 1 or model.turnover_penalty < 0:
        raise ValueError("Invalid eigenvalue floor or turnover penalty")


def main():
    deadline = monotonic() + 840.0
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark, risk_free = config["benchmark"], config["risk_free"]
    symbols = [*universe, benchmark, risk_free]
    dates = config["dates"]
    start, first, split, end = (
        pd.Timestamp(dates[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    validate_settings(symbols, start, first, split, end, model, execution)
    raw, fetched_at = fetch_yahoo(symbols, start.date().isoformat(), end.date().isoformat())
    coverage_tolerance = pd.Timedelta(days=7)
    if raw.empty or not (
        start <= raw.index[0] <= start + coverage_tolerance
        and end - coverage_tolerance <= raw.index[-1] <= end
    ):
        raise ValueError("Yahoo snapshot does not cover the requested date range")
    overnight, intraday = market_relatives(raw, symbols)
    risk_free_returns = overnight[risk_free] * intraday[risk_free] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at open",
          flush=True)
    robustness = config["robustness"]
    multiplier = robustness["cost_multiplier"]
    variants = [
        (f"gerber_threshold={threshold:g}", replace(model, gerber_threshold=threshold), execution)
        for threshold in robustness["gerber_thresholds"]
    ] + [
        (f"cvar_limit={limit:g}", replace(model, cvar_limit=limit), execution)
        for limit in robustness["cvar_limits"]
    ] + [
        (f"cost_and_slippage_multiplier={multiplier:g}", model, replace(
            execution, cost_bps=execution.cost_bps * multiplier,
            slippage_bps=execution.slippage_bps * multiplier,
        )),
    ]
    print("ROBUSTNESS (IS ONLY)", flush=True)
    trials = 0
    with threadpool_limits(limits=1):
        for label, variant_model, variant_execution in variants:
            validate_settings(symbols, start, first, split, end, variant_model, variant_execution)
            daily = simulate(
                overnight.loc[:split, universe], intraday.loc[:split, universe], first,
                variant_execution, deadline, variant_model,
            )
            trials += 1
            print(label, json.dumps(metrics(daily, risk_free_returns.loc[:split]), allow_nan=False), flush=True)
        official = simulate(overnight[universe], intraday[universe], first, execution, deadline, model)
        trials += 1
        reference = simulate(overnight[[benchmark]], intraday[[benchmark]], first, execution, deadline)

    performance = periods(official, risk_free_returns, split)
    if any(performance[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("Official run must have fills in each evaluation period")
    benchmark_performance = periods(reference, risk_free_returns, split)
    for period, values in performance.items():
        print(period.upper(), json.dumps(values, allow_nan=False))
    print(f"BENCHMARK {benchmark}", json.dumps(benchmark_performance, allow_nan=False))
    print("CVaR_TARGETS", json.dumps({
        "filled": int(official["target_cvar"].count()),
        "near_cap": int((official["target_cvar"] >= model.cvar_limit - 1e-7).sum()),
        "reduced_exposure": int((official["target_cash"] > 1e-8).sum()),
    }))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: prior-close signals; next-session-or-later open fills; "
          "no delayed-release inputs; ex-date distributions and split-adjusted price ratios; "
          "fixed defaults and IS-only robustness")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **performance,
        "benchmark": {"name": benchmark, **benchmark_performance["full"], **benchmark_performance},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

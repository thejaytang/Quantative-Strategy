"""Correlation Structures and Regime Shifts in Nordic Stock Markets.

Paper: Maksym A. Girnyk (2025), https://arxiv.org/abs/2601.06090
Full text: https://arxiv.org/html/2601.06090v1
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Method references, independently implemented:
https://github.com/girnyk/NordicStockMarketsCorrelations (Apache-2.0)
https://github.com/girnyk/NordicStockMarketsCorrelations/blob/main/scripts_matlab/ReproduceCorrsAndReturns.m
https://github.com/girnyk/NordicStockMarketsCorrelations/blob/main/LICENSE
https://github.com/dcajasn/Riskfolio-Lib (BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt

Data source: Yahoo Finance (https://finance.yahoo.com/), through yfinance.
"""

import json
import signal
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import linprog, minimize


# --- DATA FETCH (network) ---
import hashlib
import io
from datetime import datetime, timezone
from tempfile import NamedTemporaryFile, TemporaryDirectory

import yfinance as yf


def fetch_prices(settings):
    symbols = settings["universe"] + [settings["risk_free"]]
    end_exclusive = (pd.Timestamp(settings["end"]) + pd.Timedelta(days=1)).date().isoformat()
    request_key = json.dumps([symbols, settings["start"], end_exclusive, "auto_adjust"])
    key = hashlib.sha256(request_key.encode()).hexdigest()[:16]
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    path = directory / f"yahoo_daily_{key}.csv"

    if not path.exists():
        with TemporaryDirectory(dir=directory) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                symbols, start=settings["start"], end=end_exclusive,
                interval="1d", auto_adjust=True, keepna=True, ignore_tz=True,
                group_by="column", multi_level_index=True, progress=False,
                timeout=12,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily prices")
        required = [("Close", symbol) for symbol in symbols]
        required += [("Open", symbol) for symbol in settings["universe"]]
        required_values = raw.reindex(columns=pd.MultiIndex.from_tuples(required))
        if required_values.isna().any().any():
            missing = required_values.columns[required_values.isna().any()].tolist()
            raise RuntimeError(f"Yahoo Finance returned incomplete quotes: {missing}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table, so persist its untouched CSV serialization.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=directory, suffix=".csv", delete=False) as handle:
            handle.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            handle.write(csv_bytes)
        Path(handle.name).replace(path)

    metadata, csv_bytes = path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not metadata.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {path}")
    fetched_at = metadata[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(
        io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True,
    )
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, settings):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Expected unique Yahoo Finance sessions in ascending order")
    if raw.empty or not isinstance(raw.index, pd.DatetimeIndex):
        raise ValueError("Expected dated daily Yahoo Finance quotes")
    start, end = pd.Timestamp(settings["start"]), pd.Timestamp(settings["end"])
    if not (start <= raw.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= raw.index[-1] <= end):
        raise ValueError("Yahoo Finance quotes do not cover the configured dates")
    opens = raw["Open"][settings["universe"]]
    closes = raw["Close"][settings["universe"]]
    bill_closes = raw["Close"][settings["risk_free"]]
    quotes = np.column_stack((opens, closes, bill_closes))
    if not np.isfinite(quotes).all() or (quotes <= 0).any():
        raise ValueError("Missing or nonpositive open or close prices")
    return opens, closes, bill_closes.pct_change()


@dataclass(frozen=True)
class AllocationWindow:
    signal_date: pd.Timestamp
    fill_date: pd.Timestamp
    covariance: np.ndarray
    crisis: bool


def clean_covariance(eigenvalues, eigenvectors, deviations, n_days, shrinkage):
    n_assets = len(deviations)
    upper_edge = (1.0 + np.sqrt(n_assets / n_days)) ** 2
    bulk = eigenvalues <= upper_edge
    clean_spectrum = eigenvalues.copy()
    if bulk.any():
        clean_spectrum[bulk] = eigenvalues[bulk].mean()
    correlation = (eigenvectors * clean_spectrum) @ eigenvectors.T
    adjusted_volatilities = deviations / np.sqrt(correlation.diagonal())
    covariance = correlation * np.outer(adjusted_volatilities, adjusted_volatilities)
    average_covariance = covariance[np.triu_indices(n_assets, k=1)].mean()
    target = np.full_like(covariance, average_covariance)
    np.fill_diagonal(target, covariance.diagonal().mean())
    return (1 - shrinkage) * covariance + shrinkage * target


def build_windows(closes, start, lag, settings):
    index = closes.index
    lookback = settings["correlation_days"]
    spacing = settings["rebalance_every_sessions"]
    detrend = settings["detrend_days"]
    smoothing = settings["smoothing_days"]
    first_signal = index.searchsorted(start) - lag
    if lag < 1 or spacing < 1 or min(detrend, smoothing) < 1:
        raise ValueError("Positive execution lag and window lengths are required")
    if lookback <= closes.shape[1] or first_signal < lookback + detrend + smoothing - 2:
        raise ValueError("Insufficient daily history for the full correlation and signal warm-up")

    rebalance_indices = range(first_signal, len(index) - lag, spacing)
    log_returns = np.diff(np.log(closes.to_numpy()), axis=0)
    ratios = np.full(len(index), np.nan)
    covariances = []
    for day in range(lookback, len(index) - lag):
        sample = log_returns[day - lookback:day]
        deviations = sample.std(axis=0, ddof=1)
        if (deviations <= 0).any():
            raise ValueError(f"Zero return variance in window ending {index[day].date()}")
        correlation = np.corrcoef(sample, rowvar=False)
        eigenvalues, eigenvectors = np.linalg.eigh(correlation)
        if eigenvalues[-2] <= 0:
            raise ValueError(f"Undefined eigenvalue ratio on {index[day].date()}")
        ratios[day] = eigenvalues[-1] / eigenvalues[-2]
        if day in rebalance_indices:
            covariances.append(clean_covariance(
                eigenvalues, eigenvectors, deviations, lookback, settings["covariance_shrinkage"],
            ))

    ratio_series = pd.Series(ratios, index=index)
    detrended = ratio_series - ratio_series.rolling(detrend).mean()
    pressure = detrended.rolling(smoothing).mean()
    return [
        AllocationWindow(index[day], index[day + lag], covariance,
                         bool(pressure.iloc[day] >= settings["crisis_threshold"]))
        for day, covariance in zip(rebalance_indices, covariances, strict=True)
    ]


def minimum_variance(covariance, initial, loadings=None, limits=None):
    covariance = covariance / covariance.diagonal().mean()
    ones = np.ones(len(initial))
    constraints = [{"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: ones}]
    if loadings is not None:
        constraints.append({
            "type": "ineq", "fun": lambda w: limits - loadings @ w,
            "jac": lambda w: -loadings,
        })
    answer = minimize(
        lambda w: w @ covariance @ w, initial, jac=lambda w: 2 * covariance @ w,
        method="SLSQP", bounds=[(0.0, 1.0)] * len(initial), constraints=constraints,
        options={"ftol": 1e-11, "maxiter": 200},
    )
    weights = np.maximum(answer.x, 0.0)
    weights /= weights.sum()
    if not answer.success or not np.isfinite(weights).all():
        raise RuntimeError(f"Minimum-variance solve failed: {answer.message}")
    if loadings is not None and (loadings @ weights > limits + 1e-8).any():
        raise RuntimeError("Minimum-variance solution violated exposure bounds")
    return weights


def crisis_weights(covariance, ordinary, market_mode_cap, second_mode_floor):
    volatilities = np.sqrt(covariance.diagonal())
    _, vectors = np.linalg.eigh(covariance / np.outer(volatilities, volatilities))
    modes = vectors[:, [-1, -2]]
    anchors = modes[np.abs(modes).argmax(axis=0), np.arange(2)]
    modes *= np.sign(anchors)
    loadings = np.stack((modes[:, 0], -modes[:, 1]))
    limits = np.array([market_mode_cap, -second_mode_floor])
    if (loadings @ ordinary <= limits).all():
        return ordinary, 0.0

    n_assets = len(ordinary)
    # Find the smallest common increase in the two upper bounds on the simplex.
    feasibility = linprog(
        np.r_[np.zeros(n_assets), 1.0], A_ub=np.c_[loadings, -np.ones(2)], b_ub=limits,
        A_eq=[np.r_[np.ones(n_assets), 0.0]], b_eq=[1.0], bounds=(0.0, None),
        method="highs", options={"primal_feasibility_tolerance": 1e-9},
    )
    if not feasibility.success:
        raise RuntimeError(f"Exposure feasibility solve failed: {feasibility.message}")
    relaxation = feasibility.x[-1]
    # A minimum-relaxation feasible set can be a single vertex. Leave room for
    # floating-point arithmetic in the quadratic solve at that boundary.
    weights = minimum_variance(covariance, feasibility.x[:-1], loadings, limits + relaxation + 1e-10)
    return weights, relaxation


def make_targets(windows, settings):
    targets, benchmark = {}, {}
    crisis_count = relaxed_count = altered_count = 0
    for window in windows:
        size = len(window.covariance)
        ordinary = minimum_variance(window.covariance, np.full(size, 1.0 / size))
        weights = ordinary
        if window.crisis:
            weights, relaxation = crisis_weights(
                window.covariance, ordinary,
                settings["market_mode_cap"], settings["second_mode_floor"],
            )
            crisis_count += 1
            relaxed_count += int(relaxation > 1e-9)
            altered_count += int(np.abs(weights - ordinary).sum() > 1e-8)
        targets[window.fill_date] = weights
        benchmark[window.fill_date] = ordinary
    return targets, benchmark, (crisis_count, relaxed_count, altered_count)


def fill_at_open(positions, cash, open_prices, weights, fee_rate):
    old_values = positions * open_prices
    opening_value = old_values.sum() + cash
    low, high = 0.0, opening_value
    # Solve the cash budget for post-fee investment using only opening quotes.
    for _ in range(52):
        midpoint = (low + high) / 2.0
        new_values = weights * midpoint
        gross = np.abs(new_values - old_values).sum()
        if new_values.sum() + fee_rate * gross <= opening_value:
            low = midpoint
        else:
            high = midpoint
    new_values = weights * low
    fills = np.abs(new_values - old_values)
    gross = fills.sum()
    cash = opening_value - (new_values.sum() + fee_rate * gross)
    if cash < 0.0:
        raise RuntimeError("Cash would become negative after simulated fills")
    trade_count = int((fills > opening_value * 1e-6).sum())
    return new_values / open_prices, cash, gross / opening_value, trade_count


def simulate(opens, closes, targets, execution):
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or fee_rate >= 1:
        raise ValueError("Each execution charge must be nonnegative and their sum below 100%")
    positions = np.zeros(len(closes.columns))
    cash = previous_value = 1.0
    daily_results = []
    rows = zip(closes.index, opens.to_numpy(), closes.to_numpy(), strict=True)
    for day, open_prices, close_prices in rows:
        turnover = n_trades = 0
        if day in targets:
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, open_prices, targets[day], fee_rate,
            )
        close_value = float(positions @ close_prices + cash)
        daily_results.append((close_value / previous_value - 1, turnover, n_trades))
        previous_value = close_value
    return pd.DataFrame(daily_results, index=closes.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bill_returns, annual_sessions):
    daily_returns = daily_results["return"]
    wealth = np.r_[1.0, (1 + daily_returns).cumprod().to_numpy()]
    excess = daily_returns - bill_returns.loc[daily_results.index]
    years = len(daily_returns) / annual_sessions
    if len(daily_returns) < 2 or excess.isna().any():
        raise ValueError("Evaluation requires at least two days and aligned BIL returns")
    return_std, excess_std = daily_returns.std(), excess.std()
    return {
        "cagr": float(wealth[-1] ** (1 / years) - 1),
        "ann_vol": float(return_std * np.sqrt(annual_sessions)),
        "sharpe": float(daily_returns.mean() / return_std * np.sqrt(annual_sessions)) if return_std else None,
        "sharpe_excess": float(excess.mean() / excess_std * np.sqrt(annual_sessions)) if excess_std else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report(label, daily_results, bill_returns, annual_sessions):
    result = metrics(daily_results, bill_returns, annual_sessions)
    print(f"{label}: {json.dumps(result, allow_nan=False)}")
    return result


def main():
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    raw, fetched_at = fetch_prices(config["data"])
    opens, closes, bill_returns = prepare_prices(raw, config["data"])
    evaluation = config["evaluation"]
    start, is_end = evaluation["start"], evaluation["is_end"]
    annual_sessions = evaluation["trading_days_per_year"]
    model, execution = config["model"], config["execution"]
    lag = execution["lag_sessions"]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close")
    print("BENCHMARK: same-universe clean minimum variance without regime constraints")

    print("ROBUSTNESS (IS only)")
    is_windows = build_windows(closes.loc[:is_end], start, lag, model)
    for name, overrides in config["robustness"].items():
        if name == "higher_cost":
            chosen_model, chosen_execution = model, execution | overrides
        else:
            chosen_model, chosen_execution = model | overrides, execution
        targets, _, _ = make_targets(is_windows, chosen_model)
        days = simulate(opens.loc[start:is_end], closes.loc[start:is_end], targets, chosen_execution)
        report(name, days, bill_returns, annual_sessions)
    print(f"PARAM_COMBOS_TRIED: {2 + len(config['robustness'])}")

    windows = build_windows(closes, start, lag, model)
    targets, benchmark_targets, diagnostics = make_targets(windows, model)
    daily_results = simulate(opens.loc[start:], closes.loc[start:], targets, execution)
    benchmark = simulate(opens.loc[start:], closes.loc[start:], benchmark_targets, execution)
    is_mask = daily_results.index <= pd.Timestamp(is_end)
    index = daily_results.index
    if not is_mask.any() or is_mask.all() or daily_results.loc[~is_mask, "n_trades"].sum() == 0:
        raise RuntimeError("Both periods and actual OOS simulated fills are required")
    crisis_count, relaxed_count, altered_count = diagnostics
    print(f"REBALANCES: {len(windows)} | CRISIS: {crisis_count} | RELAXED: {relaxed_count} | ALTERED: {altered_count}")
    print(f"IS_RANGE: {index[0].date()} to {index[is_mask][-1].date()}")
    print(f"OOS_RANGE: {index[~is_mask][0].date()} to {index[-1].date()}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": index[0].date().isoformat(), "end": index[-1].date().isoformat()},
        "is": report("IS", daily_results.loc[is_mask], bill_returns, annual_sessions),
        "oos": report("OOS", daily_results.loc[~is_mask], bill_returns, annual_sessions),
        "full": report("FULL", daily_results, bill_returns, annual_sessions),
    }
    report("BENCHMARK IS", benchmark.loc[is_mask], bill_returns, annual_sessions)
    report("BENCHMARK OOS", benchmark.loc[~is_mask], bill_returns, annual_sessions)
    result["benchmark"] = report("BENCHMARK FULL", benchmark, bill_returns, annual_sessions)
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()
    signal.alarm(0)

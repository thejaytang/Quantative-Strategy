"""Monthly cost-aware long-only allocation for C521.

Paper: Large-scale portfolio optimization with variational neural annealing
Nishan Ranabhat, Behnam Javanparast, David Goerz, Estelle Inack (2025).
https://arxiv.org/abs/2507.07159 (arXiv non-exclusive distribution license)
https://arxiv.org/html/2507.07159v1 (same preprint and license)

Reference reading (no copied code):
https://github.com/VectorInstitute/VariationalNeuralAnnealing (CC BY-NC-SA 4.0)
https://github.com/VectorInstitute/VariationalNeuralAnnealing/blob/main/tutorials/VNA_1DTRNNs.ipynb
    (CC BY-NC-SA 4.0)
https://github.com/cvxgrp/cvxportfolio (GPL-3.0)
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py
    (GPL-3.0-or-later)
https://pypi.org/project/cvxportfolio/ (GPL-3.0)

Data source: Yahoo Finance daily bars via yfinance.
"""

import hashlib
import json
import os
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

# Small dense subproblems run faster with a single BLAS thread.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).absolute().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    momentum_months: int
    covariance_months: int
    diagonal_shrinkage: float
    risk_aversion: float
    annual_volatility_target: float
    volatility_penalty: float
    max_weight: float
    gross_turnover_limit: float
    turnover_penalty_bps: float
    cost_bps: float
    slippage_bps: float
    signal_lag_sessions: int
    max_stale_sessions: int

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, n_assets):
        if not (2 <= self.momentum_months <= self.covariance_months):
            raise ValueError("Invalid monthly estimation windows")
        if not (0 <= self.diagonal_shrinkage <= 1
                and 0 < self.risk_aversion < np.inf
                and 0 < self.annual_volatility_target < np.inf
                and 0 <= self.volatility_penalty < np.inf):
            raise ValueError("Invalid risk parameters")
        if not (1 / n_assets <= self.max_weight <= 1 and 0 < self.gross_turnover_limit <= 2):
            raise ValueError("Invalid weight or turnover limit")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.fee_rate < 1
                and 0 <= self.turnover_penalty_bps < np.inf):
            raise ValueError("Invalid fee or turnover penalty")
        if not (1 <= self.signal_lag_sessions <= 5 and self.max_stale_sessions >= 0):
            raise ValueError("Invalid signal lag or stale quote limit")


# --- DATA FETCH (network) ---
def raw_prices(symbols, start, end):
    key = json.dumps(["yahoo_daily_auto_adjust_v1", sorted(symbols), str(start.date()), str(end.date())])
    path = CACHE / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if path.exists():
        with path.open("r", encoding="utf-8", newline="") as snapshot:
            stamp = snapshot.readline().strip()
            if not stamp.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path.name}")
            fetched_at = stamp.removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(snapshot, header=[0, 1], index_col=0)
        return raw, fetched_at

    import yfinance as yf

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE) as client_cache:
        yf.set_tz_cache_location(client_cache)
        for threads in (6, 2):
            raw = yf.download(
                symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                interval="1d", auto_adjust=True, actions=True, repair=False,
                ignore_tz=True, threads=threads, progress=False, timeout=10,
                multi_level_index=True,
            )
            missing = [
                ticker for ticker in symbols
                if any((field, ticker) not in raw or not raw[field, ticker].gt(0).any()
                       for field in ("Open", "Close"))
            ]
            if not missing:
                break
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no usable history for {', '.join(missing)}")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=CACHE, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            # Preserve the complete yfinance result before filtering or filling any fields.
            temporary.write(f"# fetched_at={fetched_at}\n")
            raw.to_csv(temporary, lineterminator="\n")
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def price_panels(raw, symbols, benchmark, cash_proxy, start, end):
    source = raw.copy()
    source.index = pd.DatetimeIndex(pd.to_datetime(source.index)).normalize()
    if not source.index.is_unique:
        raise ValueError("Duplicate daily bars in price snapshot")
    source = source.sort_index().loc[start:end]
    opens = source["Open"].reindex(columns=[*symbols, benchmark])
    closes = source["Close"].reindex(columns=[*symbols, benchmark, cash_proxy])
    opens = opens.where(np.isfinite(opens) & opens.gt(0))
    closes = closes.where(np.isfinite(closes) & closes.gt(0))
    seven_days = pd.Timedelta(days=7)
    if (closes.empty or closes.index[0] - start > seven_days
            or end - closes.index[-1] > seven_days
            or (closes.index.to_series().diff() > seven_days).any()
            or closes[benchmark].isna().any()):
        raise ValueError("Incomplete benchmark calendar for the requested period")
    return opens, closes


def target_weights(signal_log_returns, current_weights, parameters):
    n_assets = len(current_weights)
    sample = signal_log_returns[-parameters.covariance_months:]
    if len(sample) < parameters.covariance_months or not np.isfinite(sample).all():
        return None, "unavailable_history"
    mean = sample[-parameters.momentum_months:].mean(axis=0)
    covariance = np.cov(sample, rowvar=False)
    covariance = ((1 - parameters.diagonal_shrinkage) * covariance
                  + parameters.diagonal_shrinkage * np.diag(np.diag(covariance)))
    volatility_target = parameters.annual_volatility_target / np.sqrt(12)
    penalty = parameters.turnover_penalty_bps / 10_000 + parameters.fee_rate
    invested = current_weights.sum() > 0
    starting_weights = current_weights if invested else np.full(n_assets, 1 / n_assets)

    def objective(candidate):
        weights, activity = candidate.reshape(2, n_assets)
        risk_vector = covariance @ weights
        variance = weights @ risk_vector
        volatility = np.sqrt(max(variance, 0.0))
        excess = max(volatility - volatility_target, 0.0)
        value = (-mean @ weights + parameters.risk_aversion * variance
                 + parameters.volatility_penalty * excess**2 + penalty * activity.sum())
        risk_slope = 2 * parameters.risk_aversion
        if excess:
            risk_slope += 2 * parameters.volatility_penalty * excess / volatility
        gradient = np.r_[risk_slope * risk_vector - mean, np.full(n_assets, penalty)]
        return value, gradient

    # Auxiliary variables give an exact L1 cost with smooth linear constraints.
    identity = np.eye(n_assets)
    budget = np.r_[np.ones(n_assets), np.zeros(n_assets)]
    inequalities = np.block([[-identity, identity], [identity, identity]])
    offsets = np.r_[current_weights, -current_weights]
    if invested:
        inequalities = np.vstack([inequalities, np.r_[np.zeros(n_assets), -np.ones(n_assets)]])
        offsets = np.r_[offsets, parameters.gross_turnover_limit]
    upper_weights = np.maximum(parameters.max_weight, current_weights)
    result = minimize(
        objective, np.r_[starting_weights, np.abs(starting_weights - current_weights)],
        jac=True, method="SLSQP",
        bounds=[(0.0, upper) for upper in upper_weights] + [(0.0, 1.0)] * n_assets,
        constraints=[
            {"type": "eq", "fun": lambda x: budget @ x - 1, "jac": lambda x: budget},
            {"type": "ineq", "fun": lambda x: inequalities @ x + offsets,
             "jac": lambda x: inequalities},
        ],
        options={"ftol": 1e-10, "maxiter": 120},
    )
    if not result.success:
        return None, "solver_failure"
    weights = result.x[:n_assets]
    if (not np.isfinite(result.x).all() or abs(weights.sum() - 1) > 1e-8
            or (inequalities @ result.x + offsets < -1e-8).any()):
        return None, "solver_failure"
    return weights / weights.sum(), None


def opening_rebalance(positions, cash, open_prices, target, fee_rate, turnover_limit):
    needed = (positions > 0) | (target > 0)
    if np.isnan(open_prices[needed]).any():
        return positions, cash, 0.0, 0, False
    quotes = np.where(needed, open_prices, 1.0)
    prior_amounts = positions * quotes
    open_value = cash + prior_amounts.sum()
    prior_weights = prior_amounts / open_value

    def spent(fraction):
        return fraction + fee_rate * np.abs(fraction * target - prior_weights).sum() - 1

    # The open fixes both the dollar budget and the size in adjusted-price units.
    invested_fraction = brentq(spent, 0.0, 1.0, xtol=1e-14) * (1 - 1e-12)
    desired_changes = invested_fraction * target - prior_weights
    desired_turnover = np.abs(desired_changes).sum()
    if turnover_limit is not None and desired_turnover > turnover_limit:
        desired_changes *= turnover_limit / desired_turnover
    new_amounts = (prior_weights + desired_changes) * open_value
    turnover = float(np.abs(desired_changes).sum())
    trades = int(np.count_nonzero(np.abs(desired_changes) > 1e-8))
    new_cash = cash - open_value * (desired_changes.sum() + fee_rate * turnover)
    if new_cash < -1e-12 * open_value or (new_amounts < 0).any():
        raise ArithmeticError("Opening rebalance exceeds available resources")
    return new_amounts / quotes, max(new_cash, 0.0), turnover, trades, True


def simulate(opens, closes, start, end, parameters, buy_and_hold=False):
    days = closes.index
    months = days.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    month_ends = month_starts - 1
    first = days.searchsorted(start)
    stop = days.searchsorted(end, side="right")
    if not buy_and_hold and first < parameters.signal_lag_sessions:
        raise ValueError("Price history must begin before the first possible signal")
    schedule = ({first} if buy_and_hold else set(month_starts))
    fill_prices = opens.to_numpy()
    raw_closes = closes.to_numpy()
    mark_prices = (closes.ffill(limit=parameters.max_stale_sessions).to_numpy()
                   if parameters.max_stale_sessions else raw_closes)
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    diagnostics = {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0,
                   "min_cash_weight": 1.0, "rebalance_count": 0}

    for day in range(first, stop):
        turnover = 0.0
        trades = 0
        if day in schedule:
            target = np.ones(1) if buy_and_hold else None
            invested = (positions > 0).any()
            if not buy_and_hold:
                signal_day = day - parameters.signal_lag_sessions
                earlier_ends = month_ends[month_ends < signal_day][-parameters.covariance_months:]
                sample_prices = raw_closes[np.r_[earlier_ends, signal_day]]
                observed_log_returns = np.diff(np.log(sample_prices), axis=0)
                signal_marks = mark_prices[signal_day]
                signal_values = positions * np.where(positions > 0, signal_marks, 0.0)
                reference = signal_values / signal_values.sum() if invested else signal_values
                target, issue = target_weights(observed_log_returns, reference, parameters)
                if issue is not None:
                    diagnostics[issue] += 1
            if target is not None:
                limit = parameters.gross_turnover_limit if invested and not buy_and_hold else None
                positions, cash, turnover, trades, filled = opening_rebalance(
                    positions, cash, fill_prices[day], target, parameters.fee_rate, limit,
                )
                diagnostics["rebalance_count" if filled else "missing_open"] += 1

        active = positions > 0
        marks = mark_prices[day, active]
        if not np.isfinite(marks).all():
            missing = closes.columns[active][~np.isfinite(marks)].tolist()
            raise ValueError(f"Unavailable closing marks on {days[day].date()}: {', '.join(missing)}")
        value = cash + positions[active] @ marks
        diagnostics["min_cash_weight"] = min(diagnostics["min_cash_weight"], float(cash / value))
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value

    return pd.DataFrame(
        daily_results, index=days[first:stop], columns=["return", "turnover", "n_trades"],
    ), diagnostics


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.loc[returns.index]
    if len(returns) < 2 or excess.isna().any():
        raise ValueError("Insufficient daily strategy or cash-proxy observations")
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    benchmark = config["benchmark"]
    cash_proxy = config["cash_proxy"]
    symbols = [*universe, benchmark, cash_proxy]
    if len(universe) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Set distinct equity, benchmark and cash-proxy tickers")
    data_start, start, split, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < split < end:
        raise ValueError("Check the warm-up, sample and split dates")
    official = Parameters(**config["parameters"])
    variants = []
    for variant in config["robustness"]:
        changes = {key: value for key, value in variant.items() if key != "name"}
        variants.append((variant["name"], replace(official, **changes)))
    for parameters in [official, *(variant for _, variant in variants)]:
        parameters.validate(len(universe))
    raw, fetched_at = raw_prices(symbols, data_start, end)
    opens, closes = price_panels(raw, universe, benchmark, cash_proxy, data_start, end)
    cash_returns = closes[cash_proxy].pct_change(fill_method=None)
    equity_opens = opens[universe]
    equity_closes = closes[universe]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return Open and Close")
    print("ROBUSTNESS (IS only)")
    # Seal the sensitivity input at the split before computing any variant.
    for name, parameters in variants:
        daily, diagnostics = simulate(
            equity_opens.loc[:split], equity_closes.loc[:split], start, split, parameters,
        )
        print(f"{name}: {json.dumps(metrics(daily, cash_returns.loc[:split]), allow_nan=False)}")
        print(f"{name}_execution: {json.dumps(diagnostics)}")

    daily, diagnostics = simulate(equity_opens, equity_closes, start, end, official)
    market, market_diagnostics = simulate(
        opens[[benchmark]], closes[[benchmark]], start, end, official, buy_and_hold=True,
    )
    sample_in = daily.loc[:split]
    sample_out = daily.loc[daily.index > split]
    if sample_in["n_trades"].sum() == 0 or sample_out["n_trades"].sum() == 0:
        raise RuntimeError("Both strategy periods must contain executed trades")
    if market["n_trades"].sum() != 1:
        raise RuntimeError("Benchmark opening trade failed")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(sample_in, cash_returns),
        "oos": metrics(sample_out, cash_returns),
        "full": metrics(daily, cash_returns),
        "benchmark": metrics(market, cash_returns),
    }
    for label, key in (("IS", "is"), ("OOS", "oos"), ("FULL", "full"), (benchmark, "benchmark")):
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print(f"EXECUTION: {json.dumps({'strategy': diagnostics, benchmark: market_diagnostics})}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


def deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded the 12-minute time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(720)
    try:
        main()
    finally:
        signal.alarm(0)

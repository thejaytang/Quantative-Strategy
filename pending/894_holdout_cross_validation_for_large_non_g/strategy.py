"""Chronological holdout spectral shrinkage and long-only ETF allocation.

Paper: Lamia Lamrani, Benoît Collins, Jean-Philippe Bouchaud (2025),
Holdout cross-validation for large non-Gaussian covariance matrix estimation using Weingarten calculus.
https://arxiv.org/abs/2509.13923 (arXiv perpetual non-exclusive distribution license).
https://arxiv.org/pdf/2509.13923
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Read-only implementation references, no copied code:
https://github.com/PhilBoileau/cvCovEst (MIT), held-out Frobenius loss and refit.
https://github.com/PhilBoileau/cvCovEst/blob/master/R/foldFunctions.R (MIT).
https://github.com/PhilBoileau/cvCovEst/blob/master/R/cvCovEst.R (MIT).
https://github.com/Jebel-Quant/shrinkage (MIT), trace-preserving spectral reconstruction.
https://github.com/Jebel-Quant/shrinkage/blob/main/src/shrinkage/nonlinear/qis.py (MIT).
Data source: https://finance.yahoo.com/ via https://github.com/ranaroussi/yfinance (Apache-2.0).
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    lookback_days: int
    holdout_days: int
    max_weight: float
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    allow_quadratic: bool


# --- DATA FETCH (network) ---
def read_yahoo_snapshot(path):
    with path.open("rb") as stream:
        header = stream.readline().decode("utf-8").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return fetched_at, raw


def load_market_data(symbols, start, end):
    """Return the snapshot timestamp and untouched yfinance daily table."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_key = json.dumps(["yahoo-daily-actions-v1", symbols, str(start), str(end)])
    cache_key = sha256(request_key.encode("utf-8")).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_daily_{cache_key}.csv"
    if snapshot.is_file():
        return read_yahoo_snapshot(snapshot)

    import yfinance as yf

    with TemporaryDirectory(dir=cache_dir) as work_dir:
        yf.set_tz_cache_location(work_dir)
        for _ in range(2):
            raw = yf.download(
                symbols, start=start, end=end + pd.Timedelta(days=1), interval="1d",
                auto_adjust=False, back_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, threads=False, progress=False, timeout=8,
            )
            if raw is not None and not raw.empty:
                required = pd.MultiIndex.from_product([["Open", "Close"], symbols])
                if raw.reindex(columns=required).notna().any().all():
                    break
        else:
            raise RuntimeError("Yahoo Finance did not return an OHLC history for every symbol")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Yahoo's chart response is parsed by yfinance. Preserve its unfiltered table as CSV.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        staged = Path(work_dir) / snapshot.name
        staged.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
        staged.replace(snapshot)

    return read_yahoo_snapshot(snapshot)
# --- END DATA FETCH ---


def forward_total_return_prices(raw, symbols, calendar_symbol):
    """Apply ex-date distributions using the previous close and Yahoo's split-adjusted units."""
    calendar = raw[("Open", calendar_symbol)].dropna().sort_index().index
    if calendar.empty or not calendar.is_unique:
        raise ValueError("The benchmark calendar is empty or contains duplicate dates")
    opens = raw["Open"].reindex(index=calendar, columns=symbols)
    closes = raw["Close"].reindex(index=calendar, columns=symbols)
    distributions = raw["Dividends"].reindex(index=calendar, columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(index=calendar, columns=symbols).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Dividend rows must be present, finite and nonnegative")
    for quotes in (opens, closes):
        if not np.isfinite(quotes.to_numpy()).all() or (quotes <= 0).any().any():
            raise ValueError("All symbols need positive open and close prices on the benchmark calendar")

    previous_close = closes.shift(1)
    ex_date_base = previous_close - distributions
    if (ex_date_base.iloc[1:] <= 0).any().any():
        raise ValueError("A distribution was at least as large as the preceding close")
    factors = previous_close.div(ex_date_base)
    factors.iloc[0] = 1.0
    adjustment = factors.cumprod()
    return opens * adjustment, closes * adjustment


def shrinkage_grid(settings, allow_quadratic):
    linear = settings["linear_percentages"]
    quadratic = settings["quadratic_percentages"] if allow_quadratic else [0]
    minimum_identity = settings["min_identity_percentage"]
    if (not 0 < minimum_identity < 100
            or not all(isinstance(x, int) and 0 <= x <= 100 for x in linear + quadratic)
            or len(set(linear)) != len(linear) or len(set(quadratic)) != len(quadratic)
            or 0 not in linear or 0 not in quadratic):
        raise ValueError("Use unique percentage grid values including zero and positive identity shrinkage")
    return np.array([
        (a, b) for a in linear for b in quadratic if a + b <= 100 - minimum_identity
    ], dtype=float) / 100.0


def sample_spectrum(returns):
    covariance = np.cov(returns, rowvar=False, ddof=1)
    values, vectors = np.linalg.eigh(covariance)
    values = np.maximum(values, 0.0)
    variance_scale = values.mean()
    if not np.isfinite(variance_scale) or variance_scale <= 0:
        raise ValueError("The average sample variance must be positive and finite")
    linear = values / variance_scale
    squared = linear**2
    quadratic = squared / squared.mean()
    return variance_scale, vectors, linear, quadratic


def clean_covariance(window, holdout_days, grid):
    """Select a trace-preserving polynomial on one chronological holdout, then refit."""
    train, validation = window[:-holdout_days], window[-holdout_days:]
    train_scale, train_vectors, train_linear, train_quadratic = sample_spectrum(train)
    valid_covariance = np.cov(validation, rowvar=False, ddof=1)
    valid_diagonal = np.diag(train_vectors.T @ valid_covariance @ train_vectors)
    # In the training eigenbasis, the off-diagonal Frobenius loss is constant across the grid.
    candidates = train_scale * (
        1 + grid[:, :1] * (train_linear - 1) + grid[:, 1:] * (train_quadratic - 1)
    )
    loss = np.sum((candidates - valid_diagonal)**2, axis=1)
    linear_weight, quadratic_weight = grid[np.argmin(loss)]
    scale, vectors, linear, quadratic = sample_spectrum(window)
    eigenvalues = scale * (1 + linear_weight * (linear - 1) + quadratic_weight * (quadratic - 1))
    return (vectors * eigenvalues) @ vectors.T, quadratic_weight > 0.0


def minimum_variance(covariance, max_weight):
    n_assets = len(covariance)
    scaled = covariance / np.mean(np.diag(covariance))
    initial = np.full(n_assets, 1.0 / n_assets)
    solution = minimize(
        lambda w: float(w @ scaled @ w),
        initial,
        jac=lambda w: 2 * scaled @ w,
        method="SLSQP",
        bounds=[(0.0, max_weight)] * n_assets,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0,
                      "jac": lambda w: np.ones_like(w)}],
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not solution.success or abs(solution.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Minimum variance optimization failed: {solution.message}")
    weights = np.clip(solution.x, 0.0, max_weight)
    return weights / weights.sum()


def monthly_targets(closes, start, params, grid):
    if (not 2 <= params.holdout_days <= params.lookback_days - 2
            or not 1.0 / closes.shape[1] <= params.max_weight <= 1.0
            or params.signal_lag_sessions < 1):
        raise ValueError("Invalid lookback, holdout, weight cap or signal lag")
    returns = closes.pct_change(fill_method=None).to_numpy()
    months = closes.index.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    for first_session in first_sessions:
        signal = first_session - 1
        fill = signal + params.signal_lag_sessions
        if fill >= len(closes) or closes.index[fill] < start:
            continue
        if signal < params.lookback_days:
            raise ValueError("Data start must allow the full lookback before the first signal")
        window = returns[signal - params.lookback_days + 1:signal + 1]
        covariance, uses_quadratic = clean_covariance(window, params.holdout_days, grid)
        targets[closes.index[fill]] = minimum_variance(covariance, params.max_weight), uses_quadratic
    if not targets:
        raise ValueError("No rebalances scheduled for the requested period")
    return targets


def rebalance_at_open(positions, cash, opens, weights, fee_rate, slippage_rate):
    """Trade fractional units using only prior positions, current opens and target weights."""
    before = positions * opens
    opening_value = before.sum() + cash
    rate = fee_rate + slippage_rate

    def funding_gap(value):
        return value + rate * np.abs(value * weights - before).sum() - opening_value

    post_cost_value = brentq(funding_gap, 0.0, opening_value)
    change = post_cost_value * weights - before
    buys = np.maximum(change, 0.0)
    sells = np.maximum(-change, 0.0)
    available = cash + (1 - rate) * sells.sum()
    payable = (1 + rate) * buys.sum()
    if payable > available:
        buys *= available / payable
        payable = (1 + rate) * buys.sum()
    cash = max(0.0, available - payable)  # Floating-point residue after the cash cap.
    traded = buys + sells
    gross_traded = traded.sum()
    return (
        (before - sells + buys) / opens, cash, gross_traded / opening_value,
        int(np.count_nonzero(traded > 1e-10 * opening_value)),
        fee_rate * gross_traded, slippage_rate * gross_traded,
    )


def run_backtest(opens, closes, targets, params):
    fee_rate = params.cost_bps / 10_000
    slippage_rate = params.slippage_bps / 10_000
    if not (fee_rate >= 0 and slippage_rate >= 0 and fee_rate + slippage_rate < 1):
        raise ValueError("Cost and slippage must be nonnegative and sum to less than 100%")
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for date, open_row, close_row in zip(closes.index, opens.to_numpy(), closes.to_numpy()):
        turnover = cost = slippage = 0.0
        trades = 0
        uses_quadratic = False
        if date in targets:
            weights, uses_quadratic = targets[date]
            positions, cash, turnover, trades, cost, slippage = rebalance_at_open(
                positions, cash, open_row, weights, fee_rate, slippage_rate
            )
        value = positions @ close_row + cash
        daily_results.append((value / previous_value - 1, turnover, trades, uses_quadratic,
                              cash, cost, slippage))
        previous_value = value
    return pd.DataFrame(
        daily_results, index=closes.index,
        columns=["return", "turnover", "n_trades", "uses_quadratic", "cash", "cost", "slippage"],
    )


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions with a complete cash proxy")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    years = len(returns) / SESSIONS_PER_YEAR
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1]**(1 / years) - 1),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe = config["universe"]
    benchmark, risk_free_symbol = config["benchmark"], config["risk_free"]
    symbols = list(dict.fromkeys([*universe, benchmark, risk_free_symbol]))
    if len(universe) != len(set(universe)) or len(universe) < 2:
        raise ValueError("The universe must have at least two distinct ETFs")
    data_start, start, is_end, end = map(pd.Timestamp, (
        config["data_start"], config["backtest_start"], config["is_end"], config["backtest_end"],
    ))
    if not data_start < start < is_end < end:
        raise ValueError("Data start, backtest start, IS end and backtest end must be in order")
    params = Parameters(**config["model"])
    fetched_at, raw = load_market_data(symbols, data_start, end)
    opens, closes = forward_total_return_prices(raw, symbols, benchmark)
    closes = closes.loc[:end]
    trade_dates = closes.loc[start:].index
    risk_free = closes[risk_free_symbol].pct_change(fill_method=None).loc[trade_dates].copy()
    first_date = trade_dates[0]
    risk_free.iloc[0] = closes.loc[first_date, risk_free_symbol] / opens.loc[first_date, risk_free_symbol] - 1

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, forward ex-date total-return adjustment")
    print("ROBUSTNESS (IS ONLY)")
    is_closes = closes.loc[:is_end, universe]
    is_dates = is_closes.loc[start:].index
    is_risk_free = risk_free.loc[is_dates]
    variants = {"official_is": {}, **config["robustness"]}
    combos = 0
    official_is_returns = None
    for name, overrides in variants.items():
        variant = replace(params, **overrides)
        variant_grid = shrinkage_grid(config["shrinkage"], variant.allow_quadratic)
        is_targets = monthly_targets(is_closes, start, variant, variant_grid)
        is_results = run_backtest(opens.loc[is_dates, universe], is_closes.loc[is_dates], is_targets, variant)
        if name == "official_is":
            official_is_returns = is_results["return"]
        combos += 1 + len(variant_grid)
        print(f"{name}: " + json.dumps(metrics(is_results, is_risk_free), allow_nan=False))

    grid = shrinkage_grid(config["shrinkage"], params.allow_quadratic)
    targets = monthly_targets(closes[universe], start, params, grid)
    strategy_results = run_backtest(
        opens.loc[trade_dates, universe], closes.loc[trade_dates, universe], targets, params,
    )
    if not strategy_results["n_trades"].any():
        raise RuntimeError("No trades were simulated for the official specification")
    if (strategy_results["cash"] < 0).any() or (strategy_results["cost"] < 0).any():
        raise RuntimeError("The execution simulation produced invalid cash or costs")
    np.testing.assert_allclose(
        official_is_returns, strategy_results.loc[is_dates, "return"], rtol=1e-12, atol=1e-14,
    )
    benchmark_targets = {next(iter(targets)): (np.ones(1), False)}
    benchmark_results = run_backtest(
        opens.loc[trade_dates, [benchmark]], closes.loc[trade_dates, [benchmark]],
        benchmark_targets, params,
    )
    periods = period_metrics(strategy_results, risk_free, is_end)
    benchmark_periods = period_metrics(benchmark_results, risk_free, is_end)
    print(f"QUADRATIC_SELECTED: {int(strategy_results['uses_quadratic'].sum())}/{len(targets)} rebalances")
    print(f"PARAM_COMBOS_TRIED: {combos}")
    for period, values in periods.items():
        print(f"{period.upper()}: " + json.dumps(values, allow_nan=False))
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": first_date.date().isoformat(), "end": trade_dates[-1].date().isoformat()},
        **periods,
        "benchmark": {"ticker": benchmark, **benchmark_periods},
    }
    print("BENCHMARK: " + json.dumps(result["benchmark"], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

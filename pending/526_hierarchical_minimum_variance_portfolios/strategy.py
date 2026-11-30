"""Monthly long-only minimum variance with recursive Schur elimination."""

import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.cluster.hierarchy import linkage
from scipy.optimize import brentq
from scipy.spatial.distance import squareform


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    ridge_fraction: float
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least 2")
        if type(self.signal_lag_sessions) is not int or self.signal_lag_sessions < 1:
            raise ValueError("signal_lag_sessions must be a positive integer")
        if not np.isfinite(self.ridge_fraction) or self.ridge_fraction <= 0:
            raise ValueError("ridge_fraction must be positive and finite")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.fee_rate < 1:
            raise ValueError("Costs and slippage must be nonnegative and sum to under 10,000 bps")

    @property
    def fee_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_closes(prices, history_start, end):
    dates = prices.index
    if not isinstance(dates, pd.DatetimeIndex) or prices.empty:
        raise ValueError("Yahoo Finance supplied no dated adjusted closes")
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique adjusted closes in chronological order")
    week = pd.Timedelta(days=7)
    if not history_start <= dates[0] <= history_start + week or not end - week <= dates[-1] <= end:
        raise ValueError(f"Incomplete date coverage from {dates[0].date()} through {dates[-1].date()}")
    if (dates[1:] - dates[:-1] > week).any():
        raise ValueError("Adjusted closes have a gap longer than seven calendar days")
    values = prices.to_numpy(dtype=float)
    invalid = ~np.isfinite(values) | (values <= 0)
    if invalid.any():
        row, col = np.argwhere(invalid)[0]
        raise ValueError(f"Missing or invalid close for {prices.columns[col]} on {dates[row].date()}")


def load_closes(tickers, history_start, end):
    CACHE.mkdir(exist_ok=True)
    symbols = "_".join(tickers)
    path = CACHE / f"yfinance_adjusted_{history_start.date()}_{end.date()}_{symbols}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            if datetime.fromisoformat(fetched_at).utcoffset() is None:
                raise ValueError("Cached fetch timestamp must include a time zone")
            prices = pd.read_csv(stream, index_col="date", parse_dates=["date"]).reindex(columns=tickers)
        check_closes(prices, history_start, end)
        return prices, fetched_at

    with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as session_cache:
        yf.set_tz_cache_location(session_cache)
        data = yf.download(
            tickers,
            start=history_start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=True,
            ignore_tz=True,
            threads=False,
            progress=False,
            timeout=8,
        )
    if data is None or "Close" not in data:
        raise ValueError("yfinance did not return adjusted closes")
    prices = data["Close"].reindex(columns=tickers)
    check_closes(prices, history_start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream, index_label="date")
            stream.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def hierarchy(covariance):
    """Group interior assets by tree depth, keeping one junction per merge."""
    variances = covariance.diagonal()
    deviations = np.sqrt(variances)
    if (deviations <= 0).any():
        raise ValueError("A rolling window contains an asset with zero return variance")
    correlation = covariance / np.outer(deviations, deviations)
    distance = np.sqrt(np.clip((1 - correlation) / 2, 0, 1))
    tree = linkage(squareform(distance, checks=False), method="average")

    size = len(variances)
    representatives = list(range(size))
    heights = [0] * size
    levels = np.empty(size, dtype=int)
    for left, right, _, _ in tree:
        left, right = int(left), int(right)
        height = 1 + max(heights[left], heights[right])
        keep, eliminate = sorted(
            (representatives[left], representatives[right]), key=lambda i: (variances[i], i)
        )
        levels[eliminate] = height
        representatives.append(keep)
        heights.append(height)
    levels[representatives[-1]] = heights[-1] + 1
    order = np.argsort(levels, kind="stable")
    return order, levels[order]


def schur_solve(matrix, rhs, levels):
    """Reduce the covariance and right-hand side, then recover interior weights."""
    interior_end = np.searchsorted(levels, levels[0], side="right")
    if interior_end == len(rhs):
        return np.linalg.solve(matrix, rhs)

    interior = matrix[:interior_end, :interior_end]
    cross = matrix[:interior_end, interior_end:]
    junction = matrix[interior_end:, interior_end:]
    solved = np.linalg.solve(interior, np.column_stack((rhs[:interior_end], cross)))
    interior_rhs, interior_cross = solved[:, 0], solved[:, 1:]
    reduced_matrix = junction - cross.T @ interior_cross
    reduced_rhs = rhs[interior_end:] - cross.T @ interior_rhs
    junction_solution = schur_solve(reduced_matrix, reduced_rhs, levels[interior_end:])
    interior_solution = interior_rhs - interior_cross @ junction_solution
    return np.concatenate((interior_solution, junction_solution))


def nonnegative_solution(covariance, levels):
    """Solve the nonnegative quadratic with unit linear term by an active set."""
    size = len(levels)
    ones = np.ones(size)
    unconstrained = schur_solve(covariance, ones, levels)
    if (unconstrained >= 0).all():
        return unconstrained

    solution = np.zeros(size)
    support = np.zeros(size, dtype=bool)
    # Add an asset with positive reduced gradient. Stop at the first boundary
    # if the unrestricted solution on that support has negative components.
    for _ in range(size ** 2):
        improvement = ones - covariance @ solution
        improvement[support] = -np.inf
        entering = improvement.argmax()
        if improvement[entering] <= 1e-10:
            return solution
        support[entering] = True
        while True:
            free = np.flatnonzero(support)
            trial = np.zeros(size)
            trial[free] = schur_solve(covariance[np.ix_(free, free)], ones[free], levels[free])
            blocked = free[trial[free] <= 0]
            if not len(blocked):
                solution = trial
                break
            current = solution[blocked]
            steps = np.divide(
                current, current - trial[blocked], out=np.zeros_like(current), where=current > 0
            )
            step = steps.min()
            leaving = blocked[steps == step]
            solution = np.maximum(solution + step * (trial - solution), 0)
            solution[leaving] = 0
            support[leaving] = False
    raise RuntimeError("Long-only minimum variance did not converge")


def target_weights(window, ridge_fraction):
    sample = np.cov(window, rowvar=False)
    order, levels = hierarchy(sample)
    covariance = sample[np.ix_(order, order)] / sample.diagonal().mean()
    covariance += ridge_fraction * np.eye(len(order))
    solution = nonnegative_solution(covariance, levels)
    # Normalizing the quadratic solution enforces a unit budget and preserves
    # the minimum-variance stationarity conditions on the positive weights.
    weights = np.empty_like(solution)
    weights[order] = solution / solution.sum()
    return weights


def monthly_targets(returns, start, params):
    dates = returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    daily = returns.to_numpy()
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + params.signal_lag_sessions
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        first_row = signal_row + 1 - params.lookback_sessions
        if first_row < 0:
            raise ValueError(f"Insufficient rolling history on {dates[signal_row].date()}")
        targets[dates[fill_row]] = target_weights(
            daily[first_row : signal_row + 1], params.ridge_fraction
        )
    return targets


def simulate(returns, targets, fee_rate):
    weights = np.zeros(returns.shape[1])
    rows = []
    for date, daily in zip(returns.index, returns.to_numpy()):
        market_factor = 1 + weights @ daily
        drifted = weights * (1 + daily) / market_factor
        after_fee, turnover, n_trades = 1.0, 0.0, 0
        if date in targets:
            weights = targets[date]
            # Pay fees on the actual buy and sell amounts. New weights describe
            # the fully invested allocation after fees at this session's close.
            after_fee = brentq(
                lambda fraction: fraction + fee_rate * np.abs(fraction * weights - drifted).sum() - 1,
                0.0,
                1.0,
            )
            traded = np.abs(after_fee * weights - drifted)
            turnover = traded.sum()
            n_trades = np.count_nonzero(traded > TRADE_TOLERANCE)
        else:
            weights = drifted
        rows.append((market_factor * after_fee - 1, turnover, n_trades))
    return pd.DataFrame(rows, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    values = np.r_[1.0, (1 + returns).cumprod()]
    years = len(returns) / SESSIONS_PER_YEAR
    annualize = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(values[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * annualize),
        "sharpe": float(returns.mean() / volatility * annualize) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualize) if excess_volatility else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    history_start, start, split, end = (
        pd.Timestamp(config[key]) for key in ("history_start", "start", "oos_start", "end")
    )
    if not history_start < start < split <= end:
        raise ValueError("Expected history_start < start < oos_start <= end")

    universe, benchmark, risk_free = (config[key] for key in ("universe", "benchmark", "risk_free"))
    if len(universe) < 2 or len(set(universe)) != len(universe) or risk_free in {*universe, benchmark}:
        raise ValueError("Use a distinct ETF universe and a separate risk-free proxy")
    tickers = sorted({*universe, benchmark, risk_free})
    if not all(re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in tickers):
        raise ValueError("This strategy expects US ETF symbols")

    official = Parameters(**{key: config[key] for key in Parameters.__dataclass_fields__})
    settings = config["robustness"]
    cases = [
        (f"lookback_sessions={value}", replace(official, lookback_sessions=value))
        for value in settings["lookback_sessions"]
    ]
    higher_cost = settings["higher_cost_bps"]
    if higher_cost <= official.cost_bps:
        raise ValueError("The higher-cost case must exceed the default explicit cost")
    cases.append((f"cost_bps={higher_cost:g}", replace(official, cost_bps=higher_cost)))
    combos = {official, *(params for _, params in cases)}
    if len(combos) != len(cases) + 1:
        raise ValueError("The default and robustness parameter combinations must be distinct")

    prices, fetched_at = load_closes(tickers, history_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes (dividends and splits)")
    returns = prices.pct_change(fill_method=None).iloc[1:]
    portfolio_returns = returns[universe]
    evaluation = returns.loc[start:]
    dates = evaluation.index
    is_dates, oos_dates = dates[dates < split], dates[dates >= split]

    targets = monthly_targets(portfolio_returns, start, official)
    if not targets or min(targets) >= split:
        raise ValueError("The first scheduled rebalance must occur in-sample")
    daily_results = simulate(evaluation[universe], targets, official.fee_rate)
    benchmark_results = simulate(
        evaluation[[benchmark]], {min(targets): np.ones(1)}, official.fee_rate
    )

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[0].date().isoformat(), "end": dates[-1].date().isoformat()},
    }
    benchmark_periods = {}
    for label, period in (("is", is_dates), ("oos", oos_dates), ("full", dates)):
        results[label] = metrics(daily_results.loc[period], returns[risk_free])
        benchmark_periods[label] = metrics(benchmark_results.loc[period], returns[risk_free])
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {label.upper()}: {json.dumps(benchmark_periods[label], allow_nan=False)}")
    results["benchmark"] = benchmark_periods["full"]

    print("ROBUSTNESS (IS ONLY)")
    print(f"default: {json.dumps(results['is'], allow_nan=False)}")
    is_history = portfolio_returns.loc[portfolio_returns.index < split]
    is_risk_free = returns.loc[is_dates, risk_free]
    for label, params in cases:
        targets = monthly_targets(is_history, start, params)
        alternative = simulate(evaluation.loc[is_dates, universe], targets, params.fee_rate)
        print(f"{label}: {json.dumps(metrics(alternative, is_risk_free), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(combos)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def time_limit(_signum, _frame):
    raise SystemExit("Backtest stopped at its 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(14 * 60)
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"Backtest could not finish: {exc}") from exc
    finally:
        signal.alarm(0)

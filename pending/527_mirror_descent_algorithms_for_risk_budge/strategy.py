"""Monthly volatility risk budgeting with deterministic entropy mirror descent."""

import hashlib
import json
import math
import signal
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
FETCH_LABEL = "# DATA_FETCHED_AT: "


@dataclass(frozen=True)
class Case:
    lookback_sessions: int
    trading_cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.trading_cost_bps + self.slippage_bps) / 10_000.0


def validate_prices(close, tickers, start, end):
    if set(close.columns) != set(tickers) or close.empty:
        raise ValueError(f"Expected adjusted closes for {', '.join(tickers)}.")
    dates = close.index
    if dates.has_duplicates or not dates.is_monotonic_increasing or dates.hasnans:
        raise ValueError("Adjusted closes must have unique and ordered session dates.")
    week = pd.Timedelta(days=7)
    if not (start <= dates[0] <= start + week and end - week <= dates[-1] <= end):
        raise ValueError(f"Incomplete price coverage for {start.date()} through {end.date()}.")
    if (dates[1:] - dates[:-1] > week).any():
        raise ValueError("Price history has a gap longer than a week.")
    values = close.to_numpy(dtype=float)
    if not np.all(np.isfinite(values) & (values > 0)):
        missing = close.columns[(~np.isfinite(values) | (values <= 0)).any(axis=0)]
        raise ValueError(f"Invalid or missing adjusted closes for {', '.join(missing)}.")


def load_prices(tickers, start, end):
    key = f"{start.date()}:{end.date()}:{','.join(sorted(tickers))}"
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE_DIR / f"yahoo_adjusted_close_{digest}.csv"
    if path.exists():
        try:
            with path.open() as source:
                header = source.readline().strip()
                if not header.startswith(FETCH_LABEL):
                    raise ValueError("Price cache lacks its download timestamp.")
                fetched_at = header.removeprefix(FETCH_LABEL)
                datetime.fromisoformat(fetched_at)
                close = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
            validate_prices(close, tickers, start, end)
        except (TypeError, ValueError) as error:
            print(f"PRICE_CACHE_REFRESH: {error}", flush=True)
        else:
            return close, fetched_at

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="yfinance_", dir=CACHE_DIR) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        bars = yf.download(
            tickers, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=True, progress=False, threads=False, timeout=15,
        )
    if "Close" not in bars:
        raise ValueError("Yahoo Finance returned no adjusted closes.")
    close = bars["Close"].sort_index()
    close.index = pd.DatetimeIndex(close.index).tz_localize(None).rename("Date")
    validate_prices(close, tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, delete=False) as destination:
        temporary = Path(destination.name)
        try:
            destination.write(FETCH_LABEL + fetched_at + "\n")
            close.to_csv(destination)
            destination.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return close, fetched_at


def risk_budget_weights(history, *, step_size, radius, tolerance, max_iterations):
    covariance = np.atleast_2d(np.cov(history, rowvar=False, ddof=1))
    volatility = np.sqrt(covariance.diagonal())
    if np.any(~np.isfinite(volatility) | (volatility <= 0)):
        raise ValueError("All assets need positive finite sample volatility.")

    # Changing variables by individual volatility makes the quadratic term a correlation form.
    correlation = covariance / np.outer(volatility, volatility)
    budgets = np.full(history.shape[1], 1.0 / history.shape[1])
    y = np.sqrt(budgets / 2.0)
    y *= min(1.0, radius / y.sum())
    log_radius = math.log(radius)

    for iteration in range(max_iterations + 1):
        quadratic_gradient = 2.0 * (correlation @ y)
        contributions = y * quadratic_gradient
        if np.max(np.abs(contributions - budgets)) <= tolerance:
            weights = y / volatility
            return weights / weights.sum()
        if iteration == max_iterations:
            break

        log_y = np.log(y)
        objective = 0.5 * contributions.sum() - budgets @ log_y
        tamed_gradient = min(y.min(), 1.0) * (quadratic_gradient - budgets / y)
        step = step_size
        for _ in range(30):
            log_proposal = log_y - step * tamed_gradient
            log_proposal -= max(0.0, float(np.logaddexp.reduce(log_proposal)) - log_radius)
            proposal = np.exp(log_proposal)
            next_objective = proposal @ (correlation @ proposal) - budgets @ log_proposal
            if (proposal > 0).all() and next_objective <= objective + 1.0e-14:
                y = proposal
                break
            step *= 0.5
        else:
            raise RuntimeError("Mirror descent could not find a descending step.")
    raise RuntimeError("Mirror descent did not reach the risk budget tolerance.")


def schedule_fills(dates, start, lag, lookback):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[1:] != months[:-1])
    return {
        signal_pos + lag: signal_pos
        for signal_pos in month_ends
        if signal_pos + 1 >= lookback
        and signal_pos + lag < len(dates)
        and dates[signal_pos + lag] >= start
    }


def make_targets(returns, fills, lookback, solver):
    targets = {}
    values = returns.to_numpy()
    for fill_pos, signal_pos in fills.items():
        history = values[signal_pos + 1 - lookback:signal_pos + 1]
        try:
            targets[fill_pos] = risk_budget_weights(history, **solver)
        except (ValueError, RuntimeError) as error:
            raise RuntimeError(f"Signal on {returns.index[signal_pos].date()}: {error}") from error
    return targets


def settle_fill(drifted, target, friction):
    # A post-cost fraction q solves q + friction * sum(abs(q * target - drifted)) = 1.
    if friction == 0:
        return 1.0, np.abs(target - drifted)
    lower, upper = 0.0, 1.0
    for _ in range(44):
        middle = (lower + upper) * 0.5
        traded = np.abs(middle * target - drifted).sum()
        if middle + friction * traded < 1.0:
            lower = middle
        else:
            upper = middle
    net_fraction = (lower + upper) * 0.5
    return net_fraction, np.abs(net_fraction * target - drifted)


def simulate(returns, targets, start, friction):
    if not targets:
        raise ValueError("The sample has no scheduled fills. Check dates, lag and warm-up.")
    first_row = returns.index.searchsorted(start)
    positions = np.zeros(returns.shape[1])
    values = returns.to_numpy()
    daily_results = []
    for row in range(first_row, len(values)):
        gross_factor = 1.0 + positions @ values[row]
        positions = positions * (1.0 + values[row]) / gross_factor
        turnover = 0.0
        n_trades = 0
        if row in targets:
            target = targets[row]
            net_fraction, traded = settle_fill(positions, target, friction)
            gross_factor *= net_fraction
            turnover = traded.sum()
            n_trades = np.count_nonzero(traded > 1.0e-10)
            positions = target
        daily_results.append((gross_factor - 1.0, turnover, n_trades))
    return pd.DataFrame(
        daily_results, index=returns.index[first_row:], columns=["return", "turnover", "n_trades"],
    )


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reporting period needs at least two sessions.")
    excess = returns - risk_free.loc[returns.index]
    factors = np.r_[1.0, (1.0 + returns.to_numpy()).cumprod()]
    periods = SESSIONS_PER_YEAR / len(returns)
    annualizer = math.sqrt(SESSIONS_PER_YEAR)
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    return {
        "cagr": float(factors[-1] ** periods - 1.0),
        "ann_vol": vol * annualizer,
        "sharpe": float(returns.mean() * annualizer / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(factors / np.maximum.accumulate(factors) - 1.0)),
        "total_return": float(factors[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * periods),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with (ROOT / "config.yaml").open() as source:
        config = yaml.safe_load(source)
    prices_start, start, is_end, end = (pd.Timestamp(config[key]) for key in (
        "prices_start", "start", "is_end", "end"
    ))
    if not prices_start < start <= is_end < end:
        raise ValueError("Expected prices_start < start <= is_end < end.")
    universe = config["universe"]
    risk_free_ticker = config["risk_free"]
    if not universe or len(universe) != len(set(universe)) or risk_free_ticker in universe:
        raise ValueError("Use a distinct ETF universe and a separate risk-free proxy.")
    lag = config["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("execution_lag_sessions must be a positive integer.")
    solver = config["mirror_descent"]
    for key in ("step_size", "radius", "tolerance"):
        if not math.isfinite(solver[key]) or solver[key] <= 0:
            raise ValueError(f"Mirror descent {key} must be finite and positive.")
    if type(solver["max_iterations"]) is not int or solver["max_iterations"] < 1:
        raise ValueError("Mirror descent max_iterations must be a positive integer.")

    official = Case(config["lookback_sessions"], config["trading_cost_bps"], config["slippage_bps"])
    robustness = config["robustness"]
    multiplier = robustness["friction_multiplier"]
    alternatives = [
        replace(official, lookback_sessions=days) for days in robustness["lookback_sessions"]
    ]
    alternatives.append(replace(
        official, trading_cost_bps=official.trading_cost_bps * multiplier,
        slippage_bps=official.slippage_bps * multiplier,
    ))
    cases = list(dict.fromkeys([official, *alternatives]))
    for case in cases:
        if (type(case.lookback_sessions) is not int or case.lookback_sessions < 2
                or case.trading_cost_bps < 0 or case.slippage_bps < 0
                or not 0 <= case.friction < 1):
            raise ValueError(f"Invalid lookback or friction in {case}.")

    close, fetched_at = load_prices([*universe, risk_free_ticker], prices_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, dividend- and split-adjusted daily close")
    returns = close.pct_change(fill_method=None).iloc[1:]
    risk_free = returns[risk_free_ticker]
    asset_returns = returns[universe]
    print("ROBUSTNESS (IS only)")
    is_returns = asset_returns.loc[:is_end]
    for case in cases:
        fills = schedule_fills(is_returns.index, start, lag, case.lookback_sessions)
        targets = make_targets(is_returns, fills, case.lookback_sessions, solver)
        daily_results = simulate(is_returns, targets, start, case.friction)
        summary = {"case": asdict(case), **metrics(daily_results, risk_free.loc[:is_end])}
        print(json.dumps(summary, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")

    fills = schedule_fills(asset_returns.index, start, lag, official.lookback_sessions)
    targets = make_targets(asset_returns, fills, official.lookback_sessions, solver)
    daily_results = simulate(asset_returns, targets, start, official.friction)
    strategy_metrics = period_metrics(daily_results, risk_free, is_end)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_results = simulate(
        asset_returns, dict.fromkeys(fills, equal_weights), start, official.friction,
    )
    benchmark_metrics = period_metrics(benchmark_results, risk_free, is_end)

    for period, summary in strategy_metrics.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    for period, summary in benchmark_metrics.items():
        print(f"BENCHMARK monthly_equal_weight {period.upper()}: {json.dumps(summary, allow_nan=False)}")

    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **strategy_metrics,
        "benchmark": {"name": "monthly_equal_weight", **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

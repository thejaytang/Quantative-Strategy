"""Rolling robust and sparse mean-variance research backtest."""

import gzip
import hashlib
import json
import os
import signal
import sys
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

# The solver spends most of its time on small matrices.
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import LinearConstraint, brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ("Adj Close", "Close", "Volume")
WEIGHT_TOL = 1e-8


@dataclass(frozen=True)
class Model:
    lookback: int
    liquidity_lookback: int
    eligible_count: int
    risk_aversion: float
    uncertainty_multiplier: float
    fixed_penalty: float
    penalty_cap_weight: float
    max_weight: float

    def check(self, universe_size):
        if (
            self.lookback < 2
            or self.liquidity_lookback < 1
            or not 1 <= self.eligible_count <= universe_size
            or not 0 < self.penalty_cap_weight <= self.max_weight <= 1
            or self.max_weight * self.eligible_count < 1
            or self.risk_aversion <= 0
            or self.uncertainty_multiplier < 0
            or self.fixed_penalty < 0
            or not np.isfinite([self.risk_aversion, self.uncertainty_multiplier, self.fixed_penalty]).all()
        ):
            raise ValueError("Invalid model settings")


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def fee_rate(self):
        if (
            self.lag_sessions < 1
            or self.cost_bps < 0
            or self.slippage_bps < 0
            or not np.isfinite(self.cost_bps + self.slippage_bps)
            or self.cost_bps + self.slippage_bps >= 5000
        ):
            raise ValueError("Invalid execution settings")
        return (self.cost_bps + self.slippage_bps) / 10_000


def download_prices(symbols, references, start, end):
    def request(batch):
        frame = yf.download(
            list(batch), start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=False, group_by="column", multi_level_index=True,
            threads=4, ignore_tz=True, progress=False, timeout=12,
        )
        return frame if frame is not None else pd.DataFrame()

    def missing_prices(frame, batch):
        return [ticker for ticker in batch
                if frame.get(("Adj Close", ticker), pd.Series(dtype=float)).dropna().empty]

    # Scope the provider's session cache to this download.
    with TemporaryDirectory(prefix=".provider-", dir=CACHE) as temp_dir:
        yf.set_tz_cache_location(temp_dir)
        parts = []
        for batch in (references, symbols):
            frame = request(batch)
            missing = missing_prices(frame, batch)
            if missing:
                sleep(5)
                retry = request(missing)
                frame = retry if frame.empty else frame.combine_first(retry)
            remaining = missing_prices(frame, batch)
            if remaining:
                raise RuntimeError(f"Yahoo Finance returned no adjusted close for {', '.join(remaining)}")
            parts.append(frame)
    return pd.concat(parts, axis=1)


def price_panel(symbols, references, start, end):
    tickers = sorted((*symbols, *references))
    fields = pd.MultiIndex.from_product([PRICE_FIELDS, tickers])
    request_id = (start.date().isoformat(), end.date().isoformat(), tickers, PRICE_FIELDS)
    suffix = hashlib.sha256(json.dumps(request_id).encode()).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"yahoo_daily_{suffix}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            panel = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        panel = download_prices(symbols, references, start, end)
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")

    panel.index = pd.DatetimeIndex(panel.index).normalize()
    panel = panel.reindex(columns=fields).sort_index().loc[start:end]
    prices = panel["Adj Close"]
    panel = panel.loc[(np.isfinite(prices) & prices.gt(0)).any(axis=1)]
    prices = panel["Adj Close"]
    control_prices = prices[list(references)]
    if (
        panel.empty or not panel.index.is_unique
        or panel.index[0] > start + pd.Timedelta(days=7)
        or panel.index[-1] < end - pd.Timedelta(days=7)
        or not (np.isfinite(control_prices) & control_prices.gt(0)).all().all()
        or not (np.isfinite(prices) & prices.gt(0)).any().all()
    ):
        raise RuntimeError("Yahoo Finance coverage is incomplete for the requested dates or symbols")

    if not path.exists():
        with NamedTemporaryFile(dir=CACHE, prefix=".prices-", delete=False) as tmp:
            temp_path = Path(tmp.name)
        try:
            with gzip.open(temp_path, "wt", encoding="utf-8", newline="") as stream:
                stream.write(fetched_at + "\n")
                panel.to_csv(stream)
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)
    return panel, fetched_at


def sparse_weights(sample, model):
    means = sample.mean(axis=0) * SESSIONS_PER_YEAR
    covariance = np.cov(sample, rowvar=False) * SESSIONS_PER_YEAR
    size = len(means)
    covariance = np.atleast_2d(covariance) + 1e-8 * np.eye(size)
    radius = model.uncertainty_multiplier * np.sqrt(SESSIONS_PER_YEAR / len(sample))
    budget = LinearConstraint(np.ones(size), 1.0, 1.0)

    def solve(initial, adjusted_means):
        def objective(weights):
            product = covariance @ weights
            variance = weights @ product
            volatility = np.sqrt(variance)
            value = model.risk_aversion * variance + radius * volatility - adjusted_means @ weights
            gradient = (2 * model.risk_aversion + radius / volatility) * product - adjusted_means
            return value, gradient

        result = minimize(objective, initial, jac=True, method="SLSQP",
                          bounds=[(0.0, model.max_weight)] * size, constraints=budget,
                          options={"ftol": 1e-12, "maxiter": 150})
        weights = result.x
        if (not result.success or not np.isfinite(weights).all()
                or abs(weights.sum() - 1) > 1e-7
                or weights.min() < -WEIGHT_TOL or weights.max() > model.max_weight + WEIGHT_TOL):
            raise RuntimeError(f"Portfolio solver failed ({result.message})")
        return weights

    # At each step linearize the concave part of phi * sum(min(w / cap, 1)).
    # The full-investment restriction makes a uniform plain L1 term constant.
    weights = solve(np.full(size, 1.0 / size), means)
    slope = model.fixed_penalty / model.penalty_cap_weight
    if slope:
        for _ in range(30):
            small = weights < model.penalty_cap_weight
            weights = solve(weights, means - slope * small)
            if np.array_equal(small, weights < model.penalty_cap_weight):
                break
        else:
            raise RuntimeError("Capped penalty support did not stabilize")

    weights[weights < WEIGHT_TOL] = 0.0
    return weights / weights.sum()


def monthly_targets(returns, dollar_volume, model, start, lag):
    sessions = returns.index
    months = sessions.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for row in signal_rows:
        execution_row = row + lag
        if execution_row >= len(sessions) or sessions[execution_row] < start:
            continue
        signal_date = sessions[row]
        if row < max(model.lookback, model.liquidity_lookback - 1):
            raise ValueError(f"Insufficient warm-up history at {signal_date.date()}")
        sample = returns.iloc[row - model.lookback + 1:row + 1]
        volumes = dollar_volume.iloc[row - model.liquidity_lookback + 1:row + 1]
        liquid = volumes.mean(skipna=False).dropna()
        available = liquid.index[np.isfinite(sample[liquid.index]).all()]
        selected = liquid[available].sort_values(ascending=False, kind="stable").head(model.eligible_count)
        if len(selected) < model.eligible_count:
            raise RuntimeError(f"Too few eligible symbols at {signal_date.date()}: {len(selected)}")
        indexer = returns.columns.get_indexer(selected.index)
        target = np.zeros(len(returns.columns))
        try:
            target[indexer] = sparse_weights(sample[selected.index].to_numpy(), model)
        except RuntimeError as exc:
            raise RuntimeError(f"Signal {signal_date.date()}: {exc}") from exc
        targets[sessions[execution_row]] = target
    return targets


def simulate(prices, targets, sessions, fee_rate):
    moves = prices.pct_change(fill_method=None).loc[sessions].to_numpy()
    close_prices = prices.loc[sessions].to_numpy()
    positions = np.zeros(len(prices.columns))
    daily_results = []
    for day, move, close in zip(sessions, moves, close_prices, strict=True):
        active = positions > 0
        if not np.isfinite(move[active]).all():
            missing = prices.columns[active & ~np.isfinite(move)]
            raise RuntimeError(f"Missing held price on {day.date()}: {', '.join(missing)}")
        marked = positions.copy()
        marked[active] *= 1.0 + move[active]
        gross = 1.0 + (marked - positions).sum()
        positions = marked / gross
        scale, turnover, trades = 1.0, 0.0, 0
        if day in targets:
            target = targets[day]
            if not (np.isfinite(close[target > 0]) & (close[target > 0] > 0)).all():
                raise RuntimeError(f"Missing execution price on {day.date()}")
            # Size each fill against the post-fee portfolio, using today's drifted weights.
            if fee_rate:
                def fee_residual(scale):
                    return scale + fee_rate * np.abs(scale * target - positions).sum() - 1.0

                scale = brentq(fee_residual, 0.0, 1.0, xtol=1e-14)
            changes = np.abs(scale * target - positions)
            turnover = changes.sum()
            trades = int(np.count_nonzero(changes > WEIGHT_TOL))
            positions = target
        daily_results.append((gross * scale - 1.0, turnover, trades))
    return pd.DataFrame(daily_results, index=sessions, columns=["return", "turnover", "n_trades"])


def metrics(daily, risk_free, initial_date):
    if len(daily) < 2 or not daily.index.equals(risk_free.index):
        raise ValueError("Metrics require an aligned period with at least two sessions")
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.to_numpy()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = np.std(returns, ddof=1)
    excess_volatility = np.std(excess, ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualize = SESSIONS_PER_YEAR / (len(daily) - int(daily.index[0] == initial_date))
    return {
        "cagr": float(growth[-1] ** annualize - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(np.mean(returns) / volatility * scale) if volatility > 0 else None,
        "sharpe_excess": float(np.mean(excess) / excess_volatility * scale) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum() * annualize),
        "n_trades": int(daily["n_trades"].sum()),
    }


def report(label, daily, risk_free):
    result = metrics(daily, risk_free.loc[daily.index], risk_free.index[0])
    first, last = daily.index[[0, -1]].strftime("%Y-%m-%d")
    print(f"{label} [{first} to {last}]: {json.dumps(result, allow_nan=False)}", flush=True)
    return result


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    history_start, start, is_end, end = (pd.Timestamp(config[key]) for key in
                                         ("history_start", "start", "is_end", "end"))
    symbols = sorted(config["universe"])
    benchmark, risk_free_ticker = config["benchmark"], config["risk_free"]
    references = (benchmark, risk_free_ticker)
    if not history_start < start <= is_end < end:
        raise ValueError("Invalid date settings")
    if len(set((*symbols, *references))) != len(symbols) + len(references):
        raise ValueError("Universe and reference symbols must be distinct")
    if risk_free_ticker != "BIL":
        raise ValueError("The excess-return reference must be BIL")

    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robustness = config["robustness"]
    multiplier = robustness["cost_and_slippage_multiplier"]
    higher_cost = replace(execution, cost_bps=execution.cost_bps * multiplier,
                          slippage_bps=execution.slippage_bps * multiplier)
    cases = {(model, execution): "DEFAULT_IS"}
    for value in robustness["uncertainty_multipliers"]:
        cases.setdefault((replace(model, uncertainty_multiplier=value), execution), f"uncertainty={value}")
    for value in robustness["fixed_penalties"]:
        cases.setdefault((replace(model, fixed_penalty=value), execution), f"fixed_penalty={value}")
    cases.setdefault((model, higher_cost), f"cost_and_slippage={multiplier}x")
    for case_model, _ in cases:
        case_model.check(len(symbols))
    fee_rates = {case_execution: case_execution.fee_rate for _, case_execution in cases}

    panel, fetched_at = price_panel(symbols, references, history_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance Adj Close total return (splits and distributions)", flush=True)
    prices = panel["Adj Close"].where(lambda frame: np.isfinite(frame) & frame.gt(0))
    stocks = prices[symbols]
    returns = stocks.pct_change(fill_method=None)
    volume = panel["Close"][symbols] * panel["Volume"][symbols]
    dollar_volume = volume.where(np.isfinite(volume) & volume.gt(0))
    risk_free = prices[risk_free_ticker].pct_change(fill_method=None)
    lag = execution.lag_sessions

    print(f"ROBUSTNESS (IS only, excess reference {risk_free_ticker})", flush=True)
    is_targets = {}
    for (case_model, case_execution), label in cases.items():
        if case_model not in is_targets:
            is_targets[case_model] = monthly_targets(returns.loc[:is_end], dollar_volume.loc[:is_end],
                                                     case_model, start, lag)
        targets = is_targets[case_model]
        if not targets:
            raise ValueError("The in-sample window has no scheduled execution")
        first_fill = min(targets)
        sessions = prices.loc[first_fill:is_end].index
        case_risk_free = risk_free.loc[sessions].copy()
        case_risk_free.iloc[0] = 0.0
        daily = simulate(stocks.loc[:is_end], targets, sessions, fee_rates[case_execution])
        report(label, daily, case_risk_free)

    oos_start = is_end + pd.Timedelta(days=1)
    targets = is_targets[model] | monthly_targets(returns, dollar_volume, model, oos_start, lag)
    first_fill = min(targets)
    sessions = prices.loc[first_fill:].index
    risk_free = risk_free.loc[sessions].copy()
    risk_free.iloc[0] = 0.0
    strategy_daily = simulate(stocks, targets, sessions, fee_rates[execution])
    benchmark_daily = simulate(prices[[benchmark]], {first_fill: np.ones(1)}, sessions, fee_rates[execution])
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": sessions[0].date().isoformat(), "end": sessions[-1].date().isoformat()},
    }
    benchmark_results = {"ticker": benchmark}
    periods = {"is": sessions <= is_end, "oos": sessions > is_end, "full": slice(None)}
    print(f"OFFICIAL (configured parameters, excess reference {risk_free_ticker})", flush=True)
    for period, mask in periods.items():
        results[period] = report(period.upper(), strategy_daily.loc[mask], risk_free)
        benchmark_results[period] = report(f"{benchmark} {period.upper()}", benchmark_daily.loc[mask], risk_free)
    results["benchmark"] = benchmark_results
    active_counts = [np.count_nonzero(target) for target in targets.values()]
    print(f"TARGET_POSITION_COUNT: min={min(active_counts)}, median={np.median(active_counts):g}, "
          f"max={max(active_counts)}", flush=True)
    print(f"PARAM_COMBOS_TRIED: {len(cases)}", flush=True)
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False), flush=True)


def time_limit(_signum, _frame):
    raise TimeoutError("Research run exceeded its 14-minute limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(14 * 60)
    try:
        main()
    except (RuntimeError, ValueError, TimeoutError) as exc:
        sys.exit(f"ERROR: {exc}")
    finally:
        signal.alarm(0)

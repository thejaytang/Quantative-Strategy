"""Monthly sector ETF allocation with a benchmark-relative mean-variance objective."""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and distribution-adjusted close (total return)"


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    risk_aversion: float
    peer_weight: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least 2")
        if not np.isfinite(self.risk_aversion) or self.risk_aversion <= 0:
            raise ValueError("risk_aversion must be positive and finite")
        if not 0 <= self.peer_weight <= 1:
            raise ValueError("peer_weight must be between 0 and 1")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Cost and slippage must be nonnegative and sum to less than 10000 bps")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, tickers, start, end):
    if not isinstance(prices.index, pd.DatetimeIndex) or prices.index.has_duplicates:
        raise ValueError("Expected unique daily Yahoo Finance dates")
    prices = prices.sort_index().loc[start:end].reindex(columns=tickers).astype(float)
    if prices.empty:
        raise ValueError("Yahoo Finance returned no adjusted closes in the requested range")
    if prices.index[0] - start > pd.Timedelta(days=7) or end - prices.index[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance data do not cover the requested date range")
    invalid = ~np.isfinite(prices) | (prices <= 0)
    if invalid.to_numpy().any():
        missing = invalid.sum()
        raise ValueError(f"Missing or invalid adjusted closes by ticker: {missing[missing > 0].to_dict()}")
    return prices.rename_axis("Date")


def download_prices(tickers, start, end):
    for attempt in range(3):
        try:
            bars = yf.download(
                tickers,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=True,
                ignore_tz=True,
                multi_level_index=True,
                progress=False,
                threads=4,
                timeout=15,
            )
            if bars is None or bars.empty or "Close" not in bars.columns:
                raise ValueError("Yahoo Finance returned no adjusted closes")
            return check_prices(bars["Close"], tickers, start, end)
        except Exception as exc:
            if attempt == 2:
                raise RuntimeError(f"Could not retrieve the complete Yahoo Finance sample: {exc}") from exc
            print(f"Retrying Yahoo Finance download: {exc}", file=sys.stderr)
            sleep(2 ** attempt)


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    signature = json.dumps([tickers, start.date().isoformat(), end.date().isoformat(), PRICE_ADJUSTMENT])
    cache_file = cache_dir / f"prices_{sha256(signature.encode()).hexdigest()[:16]}.csv"
    if cache_file.is_file():
        try:
            with cache_file.open(encoding="utf-8") as source:
                fetched_at = source.readline().strip()
                if datetime.fromisoformat(fetched_at).tzinfo is None:
                    raise ValueError("Cache timestamp has no time zone")
                prices = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
            return check_prices(prices, tickers, start, end), fetched_at
        except (OSError, ValueError) as exc:
            print(f"Refreshing price cache after read error: {exc}", file=sys.stderr)

    with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as session_cache:
        yf.set_tz_cache_location(session_cache)
        prices = download_prices(tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as target:
        temp_path = Path(target.name)
        try:
            target.write(f"{fetched_at}\n")
            prices.to_csv(target)
            target.close()
            os.replace(temp_path, cache_file)
        finally:
            temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def optimize_weights(asset_window, peer_window, params):
    # Since weights sum to one, the weighted relative returns equal w @ r - theta * r_peer.
    relative = asset_window - params.peer_weight * peer_window[:, None]
    mean = relative.mean(axis=0) * SESSIONS_PER_YEAR
    covariance = np.atleast_2d(np.cov(relative, rowvar=False, ddof=1)) * SESSIONS_PER_YEAR
    size = len(mean)
    risk = params.risk_aversion * covariance
    unit = np.ones(size)

    def objective(weights):
        return 0.5 * weights @ risk @ weights - mean @ weights

    result = minimize(
        objective,
        unit / size,
        jac=lambda weights: risk @ weights - mean,
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1, "jac": lambda _: unit},
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Relative mean-variance optimization failed: {result.message}")
    weights = np.clip(result.x, 0, 1)
    weights[weights < 1e-10] = 0
    return weights / weights.sum()


def target_schedule(asset_returns, peer_returns, first, lag, params):
    initial_signal = first - lag
    if initial_signal + 1 < params.lookback_sessions:
        raise ValueError(f"Need {params.lookback_sessions} warmup returns through the first signal close")

    months = asset_returns.index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    signal_rows = np.r_[initial_signal, month_ends[month_ends > initial_signal]]
    asset_values = asset_returns.to_numpy()
    peer_values = peer_returns.to_numpy()
    targets = {}
    for signal_row in signal_rows:
        execution_row = signal_row + lag
        if execution_row >= len(months):
            break
        window = slice(signal_row + 1 - params.lookback_sessions, signal_row + 1)
        targets[execution_row - first] = optimize_weights(asset_values[window], peer_values[window], params)
    return targets


def simulate(asset_returns, targets, friction):
    weights = np.zeros(asset_returns.shape[1])
    net_returns = np.empty(len(asset_returns))
    turnover = np.zeros(len(asset_returns))
    trades = np.zeros(len(asset_returns), dtype=int)

    for row, daily_returns in enumerate(asset_returns.to_numpy()):
        # The preceding close's weights earn this interval's returns before any fill.
        gross = 1 + weights @ daily_returns
        weights = weights * (1 + daily_returns) / gross
        remaining = 1.0
        if row in targets:
            target = targets[row]

            def cash_balance(fraction):
                # Size trades using the value remaining after paying both frictions.
                return fraction + friction * np.abs(fraction * target - weights).sum() - 1

            remaining = brentq(cash_balance, 0, 1, xtol=1e-14)
            changes = np.abs(remaining * target - weights)
            turnover[row] = changes.sum()
            trades[row] = np.count_nonzero(changes > 1e-8)
            weights = target
        net_returns[row] = gross * remaining - 1

    return pd.DataFrame({"return": net_returns, "turnover": turnover, "trades": trades}, index=asset_returns.index)


def strategy_results(returns, universe, benchmark, first, lag, params):
    asset_returns = returns[universe]
    targets = target_schedule(asset_returns, returns[benchmark], first, lag, params)
    return simulate(asset_returns.iloc[first:], targets, params.friction)


def sharpe(returns):
    vol = returns.std(ddof=1)
    return float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None


def metrics(daily_results, risk_free, anchor):
    returns = daily_results["return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    years = (daily_results.index[-1] - anchor).days / 365.2425
    if years <= 0 or len(returns) < 2:
        raise ValueError("A reporting period needs at least two observations and positive duration")
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[daily_results.index].to_numpy()),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, oos_start):
    in_sample = daily_results.loc[daily_results.index < oos_start]
    out_of_sample = daily_results.loc[daily_results.index >= oos_start]
    return {
        "is": metrics(in_sample, risk_free, daily_results.index[0]),
        "oos": metrics(out_of_sample, risk_free, in_sample.index[-1]),
        "full": metrics(daily_results, risk_free, daily_results.index[0]),
    }


def robustness_specs(params, variations):
    specs = {params: "default"}
    for key in ("lookback_sessions", "risk_aversion", "peer_weight"):
        for value in variations[key]:
            specs.setdefault(replace(params, **{key: value}), f"{key}={value}")
    specs.setdefault(replace(params, **variations["higher_friction"]), "higher_friction")
    return specs


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    params = Parameters(**config["parameters"])
    lag = config["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("execution_lag_sessions must be an integer of at least 1")
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    tickers = [*universe, benchmark, risk_free_proxy]
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Use distinct tickers and at least two sector ETFs")
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    start, first_date, oos_start, end = (dates[key] for key in ("download_start", "sample_start", "oos_start", "sample_end"))
    if not start < first_date < oos_start < end:
        raise ValueError("Expected download_start < sample_start < oos_start < sample_end")

    specs = robustness_specs(params, config["robustness"])
    prices, fetched_at = load_prices(tickers, start, end)
    returns = prices.pct_change(fill_method=None).iloc[1:]
    first = returns.index.searchsorted(first_date)
    split = returns.index.searchsorted(oos_start)
    if split - first < 2 or len(returns) - split < 2:
        raise ValueError("IS and OOS must each have at least two reporting sessions")
    risk_free = returns[risk_free_proxy].iloc[first:].copy()
    risk_free.iloc[0] = 0.0  # Both simulations enter at the first reporting close.
    in_sample_returns = returns.iloc[:split]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"IS: {returns.index[first].date()} to {returns.index[split - 1].date()}")
    print(f"OOS: {returns.index[split].date()} to {returns.index[-1].date()}")
    print("ROBUSTNESS (IS only)")
    for spec, label in specs.items():
        daily_results = strategy_results(in_sample_returns, universe, benchmark, first, lag, spec)
        report = {"case": label, "parameters": asdict(spec), "is": metrics(daily_results, risk_free, returns.index[first])}
        print(json.dumps(report, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(specs)}")

    daily_results = strategy_results(returns, universe, benchmark, first, lag, params)
    strategy_periods = period_metrics(daily_results, risk_free, oos_start)
    benchmark_results = simulate(returns[[benchmark]].iloc[first:], {0: np.ones(1)}, params.friction)
    benchmark_periods = period_metrics(benchmark_results, risk_free, oos_start)
    for tag, result in strategy_periods.items():
        print(f"STRATEGY {tag.upper()}: {json.dumps(result, allow_nan=False)}")
    for tag, result in benchmark_periods.items():
        print(f"BENCHMARK {benchmark} {tag.upper()}: {json.dumps(result, allow_nan=False)}")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **strategy_periods,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def runtime_limit(_signum, _frame):
    raise SystemExit("Backtest reached the 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, runtime_limit)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

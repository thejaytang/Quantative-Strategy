"""Walk-forward robust mean-variance allocation for a fixed U.S. bank universe."""

import json
import signal
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    subwindow_sessions: int
    risk_aversion: float
    execution_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        for days in (self.lookback_sessions, self.subwindow_sessions, self.execution_lag_sessions):
            if type(days) is not int:
                raise ValueError("Session counts must be integers.")
        if not 2 <= self.subwindow_sessions < self.lookback_sessions:
            raise ValueError("Require 2 <= subwindow_sessions < lookback_sessions.")
        if self.execution_lag_sessions < 1:
            raise ValueError("Execution requires a lag of at least one session.")
        values = [self.risk_aversion, self.cost_bps, self.slippage_bps]
        if not np.isfinite(values).all() or self.risk_aversion <= 0:
            raise ValueError("Risk aversion must be positive and all inputs finite.")
        if min(self.cost_bps, self.slippage_bps) < 0 or self.one_way_rate >= 1:
            raise ValueError("Require nonnegative costs and combined costs below 10,000 bps.")

    @property
    def one_way_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, symbols, start, end):
    if list(prices.columns) != symbols or prices.empty:
        raise ValueError("Adjusted prices must be present for all configured symbols.")
    dates = prices.index
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing.")
    if not start <= dates[0] <= start + pd.Timedelta(days=7):
        raise ValueError(f"Price data do not cover the requested start {start.date()}.")
    if not end - pd.Timedelta(days=7) <= dates[-1] <= end:
        raise ValueError(f"Price data do not cover the requested end {end.date()}.")
    invalid = ~np.isfinite(prices.to_numpy()) | (prices.to_numpy() <= 0)
    if invalid.any():
        row, column = np.argwhere(invalid)[0]
        raise ValueError(f"Missing or invalid close for {symbols[column]} on {dates[row].date()}.")


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = f"{'-'.join(symbols)}_{start.date()}_{end.date()}"
    cache_path = cache_dir / f"yfinance_adjusted_close_{key}.csv"
    if cache_path.exists():
        with cache_path.open(encoding="utf-8") as snapshot:
            fetched_at = snapshot.readline().strip().removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(snapshot, index_col="date", parse_dates=["date"])
        check_prices(prices, symbols, start, end)
        return prices, fetched_at

    with TemporaryDirectory(prefix="yfinance-", dir=cache_dir) as download_dir:
        yf.set_tz_cache_location(download_dir)
        bars = yf.download(
            symbols, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=True, group_by="column", multi_level_index=True,
            keepna=True, threads=False, progress=False, timeout=20,
        )
    if "Close" not in bars:
        raise RuntimeError("Yahoo Finance returned no adjusted closes.")
    prices = bars["Close"].reindex(columns=symbols).sort_index()
    prices.index = pd.DatetimeIndex(prices.index, name="date").tz_localize(None)
    check_prices(prices, symbols, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir,
                            suffix=".part", delete=False) as snapshot:
        temp_path = Path(snapshot.name)
    try:
        with temp_path.open("w", encoding="utf-8") as snapshot:
            snapshot.write(f"# fetched_at={fetched_at}\n")
            prices.to_csv(snapshot)
        temp_path.replace(cache_path)
    finally:
        temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def robust_weights(history, parameters):
    # The leading axis indexes overlapping subwindows, each with K daily returns.
    windows = np.lib.stride_tricks.sliding_window_view(
        history, parameters.subwindow_sessions, axis=0
    ).swapaxes(1, 2)
    means = windows.mean(axis=1)
    centered = windows - means[:, None, :]
    covariances = centered.transpose(0, 2, 1) @ centered / parameters.subwindow_sessions
    mean_floor = means.min(axis=0)
    covariance_ceiling = covariances.max(axis=0)
    # Diagonal loading preserves the upper bound when the box corner is indefinite.
    diagonal_shift = max(0.0, -np.linalg.eigvalsh(covariance_ceiling)[0])

    n_assets = history.shape[1]
    equal_weights = np.full(n_assets, 1.0 / n_assets)
    penalty = parameters.risk_aversion * SESSIONS_PER_YEAR * (
        covariance_ceiling + diagonal_shift * np.eye(n_assets)
    )
    mean_floor *= SESSIONS_PER_YEAR

    def objective(weights):
        return 0.5 * weights @ penalty @ weights - mean_floor @ weights

    def gradient(weights):
        return penalty @ weights - mean_floor

    result = minimize(
        objective, equal_weights, jac=gradient, method="SLSQP", bounds=[(0.0, 1.0)] * n_assets,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Weight optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights /= weights.sum()
    marginal = gradient(weights)
    if weights @ marginal - marginal.min() > 2e-6:
        raise RuntimeError("Weight optimization exceeded the simplex optimality tolerance.")
    return weights, diagonal_shift


def fill_schedule(dates, evaluation_start, lag):
    months = dates.to_period("M")
    signals = 1 + np.flatnonzero(months[1:] != months[:-1])
    return {
        int(i + lag): int(i) for i in signals
        if i + lag < len(dates) and dates[i + lag] >= evaluation_start
    }


def simulate(stock_returns, evaluation_start, parameters, equal_weight=False):
    dates = stock_returns.index
    fills = fill_schedule(dates, evaluation_start, parameters.execution_lag_sessions)
    if not fills:
        raise ValueError("No monthly executions fit the evaluation dates and execution lag.")
    first_fill = min(fills)
    if fills[first_fill] + 1 < parameters.lookback_sessions:
        raise ValueError("Insufficient warm-up data for the first monthly signal.")

    returns = stock_returns.to_numpy()
    n_assets = returns.shape[1]
    weights = np.zeros(n_assets)
    daily_rows = []
    loaded_bound_count = 0
    rate = parameters.one_way_rate
    for i in range(first_fill, len(dates)):
        marked_positions = weights * (1 + returns[i])
        gross_growth = 1 + weights @ returns[i]
        drifted = marked_positions / gross_growth
        remaining, turnover, trades = 1.0, 0.0, 0
        weights = drifted

        if i in fills:
            if equal_weight:
                target = np.full(n_assets, 1.0 / n_assets)
            else:
                signal_close = fills[i]
                window_start = signal_close + 1 - parameters.lookback_sessions
                history = returns[window_start:signal_close + 1]
                try:
                    target, diagonal_shift = robust_weights(history, parameters)
                except RuntimeError as error:
                    raise RuntimeError(f"Signal on {dates[signal_close].date()}: {error}") from error
                loaded_bound_count += int(diagonal_shift > 0)

            # Both buys and sells use pre-cost capital as their common denominator.
            def cost_equation(fraction):
                return fraction + rate * np.abs(fraction * target - drifted).sum() - 1.0

            remaining = brentq(cost_equation, 0.0, 1.0, xtol=1e-14)
            changes = np.abs(remaining * target - drifted)
            turnover = changes.sum()
            trades = np.count_nonzero(changes > 1e-8)
            weights = target

        daily_rows.append((gross_growth * remaining - 1.0, turnover, trades))

    daily_results = pd.DataFrame(daily_rows, index=dates[first_fill:],
                                 columns=["return", "turnover", "trades"])
    return daily_results, loaded_bound_count


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2:
        raise ValueError("At least two daily observations are required per reporting period.")

    def sharpe(values):
        volatility = values.std(ddof=1)
        return float(np.sqrt(SESSIONS_PER_YEAR) * values.mean() / volatility) if volatility else None

    wealth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free_returns),
        "oos": metrics(daily_results.loc[~in_sample], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def json_text(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    parameters = Parameters(**config["parameters"])
    universe = config["universe"]
    proxy = config["risk_free_proxy"]
    symbols = [*universe, proxy]
    if len(universe) < 2 or len(set(symbols)) != len(symbols) or proxy != "BIL" or not all(
        ticker.isascii() and ticker.isupper() and ticker.isalpha() for ticker in symbols
    ):
        raise ValueError("Use distinct U.S. equity symbols and BIL as the cash proxy.")
    price_start, evaluation_start, is_end, end = (
        pd.Timestamp(config["dates"][key])
        for key in ("price_start", "evaluation_start", "is_end", "end")
    )
    if not price_start < evaluation_start < is_end < end:
        raise ValueError("Price start, evaluation start, IS end and sample end must be ordered.")

    cases = dict.fromkeys(replace(parameters, **case) for case in config["robustness"])
    cases.pop(parameters, None)
    prices, fetched_at = load_prices(symbols, price_start, end)
    daily_returns = prices.pct_change(fill_method=None).iloc[1:]
    stock_returns = daily_returns[universe]
    risk_free_returns = daily_returns[proxy]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes")
    print(f"SHARPE_EXCESS_PROXY: {proxy} realized daily total return")
    print(f"OFFICIAL_PARAMETERS: {json_text(asdict(parameters))}")

    is_returns = stock_returns.loc[:is_end]
    is_risk_free = risk_free_returns.loc[:is_end]
    print("ROBUSTNESS (IS only)")
    for alternative in cases:
        sample, loaded_bounds = simulate(is_returns, evaluation_start, alternative)
        print(json_text({"parameters": asdict(alternative),
                         "covariance_bounds_loaded": loaded_bounds,
                         "is": metrics(sample, is_risk_free)}))

    daily_results, loaded_bounds = simulate(stock_returns, evaluation_start, parameters)
    equal_weight_results, _ = simulate(stock_returns, evaluation_start, parameters, equal_weight=True)
    official = period_metrics(daily_results, risk_free_returns, is_end)
    benchmark = period_metrics(equal_weight_results, risk_free_returns, is_end)
    data_range = {"start": daily_results.index[0].date().isoformat(),
                  "end": daily_results.index[-1].date().isoformat()}
    print(f"DATA_RANGE: {data_range['start']} to {data_range['end']}")
    print(f"IS_END: {daily_results.index[daily_results.index <= is_end][-1].date()}")
    print(f"OOS_START: {daily_results.index[daily_results.index > is_end][0].date()}")
    print(f"COVARIANCE_BOUNDS_LOADED: {loaded_bounds}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json_text(official[period])}")
        print(f"BENCHMARK {period.upper()} (monthly equal weight): {json_text(benchmark[period])}")
    report = {"strategy": config["strategy"], "data_range": data_range,
              **official, "benchmark": benchmark["full"]}
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    print(f"RESULTS_JSON: {json_text(report)}")


def timeout(_signum, _frame):
    raise SystemExit("Backtest stopped at the 14-minute limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

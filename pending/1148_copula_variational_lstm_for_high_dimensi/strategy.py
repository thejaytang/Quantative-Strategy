"""Monthly long-only allocation via Gaussian copula risk and ridge forecasts.

Paper: Jia Xu and Longbing Cao (2023), Copula Variational LSTM for
High-dimensional Cross-market Multivariate Dependence Modeling.
https://arxiv.org/abs/2305.08778 (arXiv non-exclusive distribution license)
https://arxiv.org/pdf/2305.08778
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Research references (ideas only):
https://github.com/vinecopulib/pyvinecopulib (MIT)
https://pypi.org/project/pyvinecopulib/ (MIT)
https://pyvinecopulib.readthedocs.io/en/main/examples/02_vine_copulas.html (MIT)
https://github.com/sdv-dev/Copulas/blob/main/copulas/multivariate/gaussian.py
(Business Source License 1.1, with MIT as the change license)
https://github.com/sdv-dev/Copulas/blob/main/LICENSE
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
"""

import io
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.special import ndtri
from scipy.stats import rankdata
from sklearn.linear_model import Ridge


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    feature_windows: list[int]
    forecast_horizon: int
    training_window: int
    risk_window: int
    ridge_penalty: float
    correlation_shrinkage: float
    risk_aversion: float
    weight_cap: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def charge(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Prices:
    dates: pd.DatetimeIndex
    opening: np.ndarray
    closing: np.ndarray
    distributions: np.ndarray

    def prefix(self, stop):
        return Prices(
            self.dates[:stop], self.opening[:stop], self.closing[:stop], self.distributions[:stop]
        )


# --- DATA FETCH (network) ---
def download_tables(paths, start, end_exclusive, cache):
    from tempfile import TemporaryDirectory

    import yfinance as yf

    # Keep yfinance's temporary connection state separate from the CSV snapshots.
    with TemporaryDirectory(dir=cache) as scratch:
        yf.set_tz_cache_location(scratch)
        yf.config.debug.hide_exceptions = False
        for symbol, path in paths.items():
            table = yf.Ticker(symbol).history(
                start=start,
                end=end_exclusive,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                timeout=10,
            )
            if table.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            payload = table.to_csv(lineterminator="\n").encode("utf-8")
            snapshot = Path(scratch) / path.name
            snapshot.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + payload)
            snapshot.replace(path)


def fetch_tables(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {symbol: cache / f"{symbol}_{start}_{end}.csv" for symbol in symbols}
    missing = {symbol: path for symbol, path in paths.items() if not path.exists()}
    if missing:
        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        download_tables(missing, start, end_exclusive, cache)

    tables, timestamps = {}, []
    for symbol, path in paths.items():
        header, payload = path.read_bytes().split(b"\n", maxsplit=1)
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        timestamps.append(datetime.fromisoformat(header[len(prefix):].decode("utf-8")))
        tables[symbol] = pd.read_csv(io.BytesIO(payload))
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


def prepare_prices(tables, symbols, start, end):
    opened, closed, paid = {}, {}, {}
    dates = None
    for symbol in symbols:
        raw = tables[symbol].copy()
        # Yahoo dates include either New York UTC offset. Preserve the session date.
        index = pd.DatetimeIndex(pd.to_datetime(raw.pop("Date").str.slice(0, 10)))
        if index.hasnans or not index.is_unique or not index.is_monotonic_increasing:
            raise ValueError(f"Invalid dates for {symbol}")
        if index[0] < pd.Timestamp(start) or index[-1] > pd.Timestamp(end):
            raise ValueError(f"Bars outside the requested history for {symbol}")
        if dates is not None and not dates.equals(index):
            raise ValueError(f"Daily session coverage differs for {symbol}")
        dates = index
        ohlc = raw[["Open", "Close"]].to_numpy(dtype=float)
        distributions = raw["Dividends"] + raw.get("Capital Gains", 0.0)
        if not np.isfinite(ohlc).all() or (ohlc <= 0).any():
            raise ValueError(f"Invalid price bar for {symbol}")
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Invalid distribution for {symbol}")
        opened[symbol], closed[symbol] = ohlc.T
        paid[symbol] = distributions.to_numpy(dtype=float)
    return Prices(
        dates, np.column_stack(list(opened.values())),
        np.column_stack(list(closed.values())), np.column_stack(list(paid.values())),
    )


def fit_forecast(features, labels, signal, fit_cutoff, model, lag):
    # A training row indexed by i completes at open i + lag + forecast_horizon.
    last_label = min(signal, fit_cutoff) - lag - model.forecast_horizon
    first_label = last_label - model.training_window + 1
    if first_label < max(model.feature_windows):
        raise ValueError("Extend history_start to cover the first forecast's training window")
    train = slice(first_label, last_label + 1)
    x_train = features[train]
    y_train = labels[train]
    n = len(x_train)
    sorted_train = np.sort(x_train, axis=0)
    current_percentiles = [
        (np.searchsorted(column, value, side="left") + np.searchsorted(column, value, side="right"))
        / (2 * n)
        for column, value in zip(sorted_train.T, features[signal], strict=True)
    ]
    train_score = ndtri((rankdata(x_train, axis=0) - 0.5) / n)
    current_score = ndtri(np.clip(current_percentiles, 0.5 / n, 1 - 0.5 / n))
    ridge = Ridge(alpha=model.ridge_penalty * n, solver="cholesky")
    ridge.fit(train_score, y_train)
    return np.expm1(ridge.predict(current_score[None, :])[0])


def copula_covariance(daily_returns, signal, model):
    start = signal - model.risk_window + 1
    if start < 1:
        raise ValueError("Extend history_start to cover the first copula window")
    sample = daily_returns[start:signal + 1]
    scores = ndtri((rankdata(sample, axis=0) - 0.5) / len(sample))
    if np.any(np.std(scores, axis=0) == 0):
        raise ValueError("Constant return series in copula window")
    correlation = np.corrcoef(scores, rowvar=False)
    shrinkage = model.correlation_shrinkage
    correlation = (1 - shrinkage) * correlation + shrinkage * np.eye(scores.shape[1])
    volatility = np.std(sample, axis=0, ddof=1)
    return model.forecast_horizon * correlation * np.outer(volatility, volatility)


def target_weights(expected, covariance, model):
    # Scale both terms to annual units for the optimizer.
    scale = SESSIONS_PER_YEAR / model.forecast_horizon
    mean = scale * expected
    risk = scale * model.risk_aversion * covariance
    equal = np.full(len(mean), 1 / len(mean))
    solution = minimize(
        lambda weights: 0.5 * weights @ risk @ weights - mean @ weights,
        equal,
        jac=lambda weights: risk @ weights - mean,
        bounds=[(0, model.weight_cap)] * len(mean),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP",
        options={"ftol": 1e-10},
    )
    if not solution.success:
        raise RuntimeError(f"Weight optimization failed: {solution.message}")
    weights = np.clip(solution.x, 0, model.weight_cap)
    return weights / weights.sum()


def calculate_targets(prices, rebalance_days, fit_cutoff, model, execution):
    # The final price column (BIL) is used exclusively for excess-return reporting.
    closing, opening, paid = (panel[:, :-1] for panel in (
        prices.closing, prices.opening, prices.distributions
    ))
    close_returns = np.zeros_like(closing)
    close_returns[1:] = (closing[1:] + paid[1:]) / closing[:-1] - 1
    close_log = np.cumsum(np.log1p(close_returns), axis=0)
    features = np.full((len(closing), closing.shape[1] * len(model.feature_windows)), np.nan)
    for block, window in enumerate(model.feature_windows):
        columns = slice(block * closing.shape[1], (block + 1) * closing.shape[1])
        features[window:, columns] = close_log[window:] - close_log[:-window]

    open_log = np.zeros_like(opening)
    open_log[1:] = np.cumsum(np.log((opening[1:] + paid[1:]) / opening[:-1]), axis=0)
    lag = execution.signal_lag_sessions
    completion = lag + model.forecast_horizon
    labels = open_log[completion:] - open_log[lag:-model.forecast_horizon]

    targets = {}
    for fill in rebalance_days:
        signal = fill - lag
        expected = fit_forecast(features, labels, signal, fit_cutoff, model, lag)
        covariance = copula_covariance(close_returns, signal, model)
        targets[fill] = target_weights(expected, covariance, model)
    return targets


def simulate(prices, start, targets, execution):
    opening = prices.opening[:, :-1]
    closing = prices.closing[:, :-1]
    paid = prices.distributions[:, :-1]
    positions = np.zeros(opening.shape[1])  # Market value in dollars, initially normalized to $1.
    cash = 1.0
    prior_value = cash
    charge = execution.charge
    results = []
    for day in range(start, len(prices.dates)):
        prior_units = positions / closing[day - 1]
        positions = prior_units * opening[day]
        turnover, fills = 0.0, 0
        if day in targets:
            open_value = cash + positions.sum()
            delta = open_value * targets[day] - positions
            tolerance = 1e-10 * open_value
            sells = np.where(delta < -tolerance, -delta, 0.0)
            desired_buys = np.where(delta > tolerance, delta, 0.0)
            positions -= sells
            cash += sells.sum() * (1 - charge)
            buys = np.zeros_like(desired_buys)
            if desired_buys.sum() > tolerance:
                spent = min(cash, desired_buys.sum() * (1 + charge))
                buys = desired_buys * (spent / (desired_buys.sum() * (1 + charge)))
                cash -= spent
            positions += buys
            turnover = (sells.sum() + buys.sum()) / open_value
            fills = int(np.count_nonzero(sells) + np.count_nonzero(buys))

        # The old position earns ex-date distributions. Credit them after the open.
        cash += prior_units @ paid[day]
        positions *= closing[day] / opening[day]
        value = cash + positions.sum()
        if cash < 0 or not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid portfolio state on {prices.dates[day].date()}")
        results.append((value / prior_value - 1, turnover, fills))
        prior_value = value

    return pd.DataFrame(
        results, index=prices.dates[start:], columns=["return", "turnover", "fills"]
    )


def cash_reference(prices, start):
    bil_close = prices.closing[:, -1]
    bil_paid = prices.distributions[:, -1]
    returns = (bil_close[start:] + bil_paid[start:]) / bil_close[start - 1:-1] - 1
    returns[0] = bil_close[start] / prices.opening[start, -1] - 1
    return pd.Series(returns, index=prices.dates[start:])


def metrics(daily, reference):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    years = len(returns) / SESSIONS_PER_YEAR
    vol = np.std(returns, ddof=1)
    excess_vol = np.std(excess, ddof=1)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR))
            if excess_vol > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["fills"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    date_config = config["dates"]
    history, start_date, is_end, end = (date_config[key] for key in (
        "history_start", "start", "is_end", "end"
    ))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    symbols = [*config["universe"], config["cash_reference"]]
    if (
        len(symbols) < 3
        or len(set(symbols)) != len(symbols)
        or not all(s.isascii() and s.isalpha() and s.isupper() for s in symbols)
    ):
        raise ValueError("Specify distinct uppercase ETF symbols and a separate cash reference")
    if not history < start_date <= is_end < end:
        raise ValueError("Dates must follow history_start < start <= is_end < end")
    if execution.signal_lag_sessions < 1 or min(execution.cost_bps, execution.slippage_bps) < 0:
        raise ValueError("Use a positive lag and nonnegative execution costs")
    if not 1 / len(config["universe"]) <= model.weight_cap <= 1:
        raise ValueError("Weight cap must allow a fully invested portfolio")
    if not (
        model.feature_windows and min(model.feature_windows) >= 1
        and model.forecast_horizon >= 1 and model.training_window >= 2
        and model.risk_window >= 2 and model.ridge_penalty > 0
        and 0 < model.correlation_shrinkage <= 1 and model.risk_aversion > 0
    ):
        raise ValueError("Invalid model settings")
    multiplier = config["robustness"]["execution_cost_multiplier"]
    if multiplier <= 1 or multiplier * execution.charge >= 1:
        raise ValueError("The cost sensitivity must increase costs to less than the fill value")

    tables, fetched_at = fetch_tables(symbols, history, end)
    prices = prepare_prices(tables, symbols, history, end)
    start = prices.dates.searchsorted(pd.Timestamp(start_date), side="left")
    split = prices.dates.searchsorted(pd.Timestamp(is_end), side="right")
    if start < 1 or min(split - start, len(prices.dates) - split) < 2:
        raise ValueError("Both evaluation windows require data and a preceding session")
    months = prices.dates.to_period("M")
    rebalance_days = np.flatnonzero(months[1:] != months[:-1]) + 1
    rebalance_days = rebalance_days[rebalance_days >= start]
    if not len(rebalance_days) or rebalance_days[0] - execution.signal_lag_sessions < 1:
        raise ValueError("The first rebalance needs an earlier signal session")
    is_days = rebalance_days[rebalance_days < split]
    if not len(is_days):
        raise ValueError("No rebalance occurs in the IS window")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date cash distributions")

    is_prices = prices.prefix(split)
    is_reference = cash_reference(is_prices, start)
    robustness = config["robustness"]
    trials = [("default", model, execution)]
    trials += [(f"risk_window={window}", replace(model, risk_window=window), execution)
               for window in robustness["risk_windows"]]
    trials += [(f"ridge_penalty={penalty:g}", replace(model, ridge_penalty=penalty), execution)
               for penalty in robustness["ridge_penalties"]]
    trials.append((f"execution_cost_x{multiplier:g}", model, replace(
        execution, cost_bps=execution.cost_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )))
    print("ROBUSTNESS (IS only)")
    for name, settings, variant_execution in trials:
        targets = calculate_targets(is_prices, is_days, split - 1, settings, variant_execution)
        daily = simulate(is_prices, start, targets, variant_execution)
        if name == "default":
            is_default = daily
        print(f"  {name}: {json.dumps(metrics(daily, is_reference), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")

    targets = calculate_targets(prices, rebalance_days, split - 1, model, execution)
    daily = simulate(prices, start, targets, execution)
    pd.testing.assert_frame_equal(daily.iloc[:split - start], is_default, check_exact=True)
    reference = cash_reference(prices, start)
    equal = np.full(len(config["universe"]), 1 / len(config["universe"]))
    benchmark = simulate(prices, start, dict.fromkeys(rebalance_days, equal), execution)
    result = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(daily.iloc[:split - start], reference),
        "oos": metrics(daily.iloc[split - start:], reference),
        "full": metrics(daily, reference),
        "benchmark": metrics(benchmark, reference),
    }
    if any(result[key]["n_trades"] == 0 for key in ("is", "oos", "full")):
        raise RuntimeError("The default run generated no fills in an evaluation window")
    print("LOOK_AHEAD_CHECK: signal lag; close-time data; split-normalized return ratios; "
          "matured IS training labels; exact IS prefix replay.")
    print("IS: " + json.dumps(result["is"], allow_nan=False))
    print("OOS: " + json.dumps(result["oos"], allow_nan=False))
    print("FULL: " + json.dumps(result["full"], allow_nan=False))
    print("BENCHMARK (monthly equal-weight): " + json.dumps(result["benchmark"], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

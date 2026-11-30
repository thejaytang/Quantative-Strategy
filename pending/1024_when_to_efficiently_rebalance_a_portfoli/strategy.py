"""Daily ETF adaptation of When to efficiently rebalance a portfolio.

Masayuki Ando and Masaaki Fukasawa, 2023, https://arxiv.org/abs/2308.08745
(arXiv non-exclusive distribution license). The 2024 accepted manuscript adds
simulations (CC BY-NC 4.0):
https://ir.library.osaka-u.ac.jp/repo/ouka/all/101964/QuantFinanc_24_9_1235.pdf
Data source: Yahoo Finance (finance.yahoo.com via yfinance).
Related implementations read for design ideas only, with original code here:
- bt, MIT: https://github.com/pmorissette/bt/blob/master/bt/algos.py
  Package listing, MIT: https://pypi.org/project/bt/
- PySharpe, MIT:
  https://github.com/janusson/PySharpe/blob/main/src/pysharpe/analysis/backtest_engine.py
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized Open/Close (yfinance auto_adjust=False); "
    "distributions reinvested at the ex-date open for prior positions"
)


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return unmodified Yahoo tables and the latest UTC snapshot timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {symbol: cache_dir / f"yahoo_{symbol}_{start}_{end}.csv" for symbol in symbols}
    missing = {symbol: path for symbol, path in paths.items() if not path.is_file()}
    if missing:
        download_yahoo_tables(missing, start, end, cache_dir)
    tables, timestamps = {}, []
    for symbol, path in paths.items():
        stamp, separator, csv_bytes = path.read_bytes().partition(b"\n")
        if not separator or not stamp.startswith(b"# fetched_at="):
            raise ValueError(f"Invalid cache header in {path}")
        timestamps.append(datetime.fromisoformat(stamp.removeprefix(b"# fetched_at=").decode()))
        tables[symbol] = pd.read_csv(BytesIO(csv_bytes), index_col="Date")
    return tables, max(timestamps)


def download_yahoo_tables(paths, start, end, cache_dir):
    import yfinance as yf

    with TemporaryDirectory(dir=cache_dir) as session_cache:
        yf.set_tz_cache_location(session_cache)
        for symbol, path in paths.items():
            table = yf.Ticker(symbol).history(
                start=str(start), end=str(end), interval="1d", actions=True,
                auto_adjust=False, repair=False, keepna=True, timeout=12,
            )
            if table.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily history for {symbol}")

            # yfinance returns a DataFrame, so preserve its complete CSV serialization.
            stamp = datetime.now(UTC).isoformat()
            csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
                temporary.write(f"# fetched_at={stamp}\n".encode("ascii"))
                temporary.write(csv_bytes)
            Path(temporary.name).replace(path)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    covariance_shrinkage: float
    ellipsoid_radius: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float


@dataclass(frozen=True)
class Market:
    overnight: pd.DataFrame
    intraday: pd.DataFrame
    bill_returns: pd.Series


def prepare_market(tables, symbols, bill_etf):
    overnight, intraday = {}, {}
    sessions = None
    for symbol in [*symbols, bill_etf]:
        table = tables[symbol]
        # Preserve the exchange's date label, including around DST changes.
        dates = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid trading dates for {symbol}")
        if sessions is not None and not dates.equals(sessions):
            raise ValueError(f"{symbol} dates differ from the other ETF sessions")
        sessions = dates

        opening = table["Open"].to_numpy(dtype=float)
        closing = table["Close"].to_numpy(dtype=float)
        dividends = table["Dividends"].to_numpy(dtype=float)
        if "Capital Gains" in table:
            dividends = dividends + table["Capital Gains"].to_numpy(dtype=float)
        splits = table["Stock Splits"].to_numpy(dtype=float)
        if (not np.isfinite([opening, closing, dividends, splits]).all()
                or np.any(opening <= 0) or np.any(closing <= 0)
                or np.any(dividends < 0) or np.any(splits < 0)):
            raise ValueError(f"Missing or invalid OHLC or corporate action for {symbol}")

        # Yahoo already applies split normalization to Open and Close.
        # Only the previous positions earn today's distribution at the open.
        overnight[symbol] = np.r_[np.nan, (opening[1:] + dividends[1:]) / closing[:-1]]
        intraday[symbol] = closing / opening

    bill_returns = pd.Series(overnight.pop(bill_etf) * intraday.pop(bill_etf) - 1, index=sessions)
    return Market(pd.DataFrame(overnight, index=sessions),
                  pd.DataFrame(intraday, index=sessions), bill_returns)


def fit_ellipsoid(log_returns, signal_index, weights, model):
    """Solve the paper's quadratic equation in local weight coordinates."""
    start = signal_index - model.lookback_sessions + 1
    if start < 1:
        raise ValueError("Insufficient price warm-up for the configured lookback")
    sample = log_returns[start:signal_index + 1]
    covariance = np.cov(sample, rowvar=False)
    shrinkage = model.covariance_shrinkage
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))

    # J is the covariance of first-order weight drift at the target mix.
    sensitivity = np.diag(weights) - np.outer(weights, weights)
    drift_covariance = sensitivity @ covariance @ sensitivity.T
    lower = np.linalg.cholesky(drift_covariance)
    eigenvalues, eigenvectors = np.linalg.eigh(lower.T @ covariance @ lower)

    # With M = lower.T @ L @ lower, 2 tr(M) M + 4 M^2 is diagonal here.
    # Bound tr(M) by the sum of the positive roots at tr(M) = 0.
    lo, hi = 0.0, float(np.sqrt(eigenvalues).sum() / 2)
    for _ in range(44):
        trace = (lo + hi) / 2
        roots = eigenvalues / (np.sqrt(trace**2 + 4 * eigenvalues) + trace)
        if roots.sum() > trace:
            lo = trace
        else:
            hi = trace
    matrix = (eigenvectors * roots) @ eigenvectors.T
    inverse_lower = np.linalg.solve(lower, np.eye(len(weights)))
    return inverse_lower.T @ matrix @ inverse_lower


def rebalance_at_open(positions, cash, weights, fee_rate):
    """Size fractional positions at the open and charge costs on executed value."""
    before = float(positions.sum() + cash)
    open_weights = positions / before

    # Solve for the fraction of value left after charging costs on the resulting
    # buys and sells. The equation is monotone for the allowed fee rates.
    lo, hi = 1 - fee_rate * (open_weights.sum() + weights.sum()), 1.0
    lo = max(0.0, lo)
    for _ in range(44):
        mid = (lo + hi) / 2
        traded_fraction = np.abs(mid * weights - open_weights).sum()
        if mid + fee_rate * traded_fraction > 1:
            hi = mid
        else:
            lo = mid

    targets = lo * before * weights
    traded = np.abs(targets - positions)
    cash = before - targets.sum() - fee_rate * traded.sum()
    if cash < 0:
        raise RuntimeError("The rebalance would require negative cash")
    return targets, cash, traded.sum() / before, int(np.count_nonzero(traded > 1e-12 * before))


def simulate(market, first, stop, weights, execution, model=None):
    dates = market.overnight.index[:stop]
    overnight = market.overnight.iloc[:stop].to_numpy()
    intraday = market.intraday.iloc[:stop].to_numpy()
    close_growth = overnight * intraday
    log_returns = np.log(close_growth) if model is not None else None
    fee_rate = (execution.cost_bps + execution.slippage_bps) / 10_000
    lag = execution.lag_sessions

    positions = np.zeros(len(weights))
    cash = previous_value = 1.0
    fill_index = first - 1 + lag  # Initial allocation scheduled at the prior close.
    shape = None
    records = []
    for i in range(first, stop):
        positions = positions * overnight[i]
        turnover = 0.0
        trades = 0
        filled_today = i == fill_index
        if filled_today:
            positions, cash, turnover, trades = rebalance_at_open(positions, cash, weights, fee_rate)
            if model is not None:
                shape = fit_ellipsoid(log_returns, i - lag, weights, model)
            fill_index = None

        positions = positions * intraday[i]
        value = float(positions.sum() + cash)
        if fill_index is None:
            if model is None:
                signal = not filled_today and dates[i].month != dates[i - 1].month
            else:
                drift = positions / value - weights
                signal = float(drift @ shape @ drift) >= model.ellipsoid_radius**2
            if signal:
                fill_index = i + lag

        actual_return = value / previous_value - 1
        ideal_return = (close_growth[i] - 1) @ weights
        records.append((actual_return, turnover, trades, actual_return - ideal_return))
        previous_value = value

    return pd.DataFrame(records, index=dates[first:stop],
                        columns=["return", "turnover", "n_trades", "tracking_diff"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer)
        if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report(label, daily_results, bill_returns):
    result = metrics(daily_results, bill_returns)
    tracking_error = daily_results["tracking_diff"].std() * np.sqrt(SESSIONS_PER_YEAR)
    rebalance_days = int((daily_results["n_trades"] > 0).sum())
    print(f"{label}: {json.dumps(result, allow_nan=False)} "
          f"tracking_error={tracking_error:.6f} rebalance_days={rebalance_days}")
    return result


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)

    symbols = list(config["universe"])
    weights = np.array(list(config["universe"].values()), dtype=float)
    cash_weight = config["cash_weight"]
    bill_etf = config["bill_etf"]
    if (len(symbols) < 2 or bill_etf != "BIL" or bill_etf in symbols
            or not all(re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols)
            or np.any(weights <= 0) or cash_weight <= 0
            or not np.isclose(weights.sum() + cash_weight, 1, rtol=0, atol=1e-12)):
        raise ValueError("Use positive ETF and cash weights summing to one, with BIL as the reference")

    dates = config["dates"]
    first_date, split_date, last_date = (pd.Timestamp(dates[key]) for key in
                                        ("first_session", "oos_start", "last_session"))
    download_start = pd.Timestamp(dates["download_start"])
    download_end = last_date + pd.Timedelta(days=1)
    if not download_start < first_date < split_date < last_date:
        raise ValueError("Invalid download or research dates")

    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robustness = config["robustness"]
    variants = [
        (f"ellipsoid_radius={radius}", replace(model, ellipsoid_radius=radius), execution)
        for radius in robustness["ellipsoid_radii"]
    ] + [
        (f"lookback_sessions={lookback}", replace(model, lookback_sessions=lookback), execution)
        for lookback in robustness["lookback_sessions"]
    ]
    multiplier = robustness["higher_cost_multiplier"]
    costly_execution = replace(execution, cost_bps=execution.cost_bps * multiplier,
                               slippage_bps=execution.slippage_bps * multiplier)
    variants.append((f"cost_and_slippage_multiplier={multiplier}", model, costly_execution))
    all_models = [model, *(variant for _, variant, _ in variants)]
    if (not isinstance(execution.lag_sessions, int) or execution.lag_sessions < 1
            or not np.isfinite([multiplier, execution.cost_bps, execution.slippage_bps]).all()
            or multiplier <= 1 or min(execution.cost_bps, execution.slippage_bps) < 0
            or costly_execution.cost_bps + costly_execution.slippage_bps >= 10_000
            or not 0 < model.covariance_shrinkage <= 1
            or any(not isinstance(case.lookback_sessions, int) or case.lookback_sessions < 2
                   or not np.isfinite(case.ellipsoid_radius) or case.ellipsoid_radius <= 0
                   for case in all_models)):
        raise ValueError("Invalid execution or ellipsoid parameters")
    distinct = {(model, execution), *((case, fill) for _, case, fill in variants)}
    if len(distinct) != 1 + len(variants):
        raise ValueError("Robustness cases must differ from each other and the official settings")

    raw, fetched_at = fetch_data([*symbols, bill_etf], download_start.date(), download_end.date())
    market = prepare_market(raw, symbols, bill_etf)
    sessions = market.overnight.index
    first, split, last = sessions.get_indexer([first_date, split_date, last_date])
    stop = last + 1
    if (min(first, split, last) < 0 or min(split - first, stop - split) < 2
            or first <= max(case.lookback_sessions for case in all_models)
            or first - 1 + execution.lag_sessions >= split):
        raise ValueError("Required sample dates, trading sessions or warm-up are missing")

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS ONLY)")
    for label, case, fill in variants:
        variant_daily = simulate(market, first, split, weights, fill, case)
        report(label, variant_daily, market.bill_returns)

    official = simulate(market, first, stop, weights, execution, model)
    if int((official["n_trades"] > 0).sum()) < 2:
        raise RuntimeError("The official strategy produced no event-driven rebalances")
    baseline = simulate(market, first, stop, weights, execution)
    print("BENCHMARK: same target weights with monthly rebalancing")
    periods = {"is": slice(None, split - first), "oos": slice(split - first, None),
               "full": slice(None)}
    comparison = {}
    results = {}
    for period, rows in periods.items():
        results[period] = report(f"STRATEGY {period.upper()}", official.iloc[rows], market.bill_returns)
        comparison[period] = report(f"BENCHMARK {period.upper()}", baseline.iloc[rows], market.bill_returns)

    print(f"PARAM_COMBOS_TRIED: {len(distinct) + 1}")  # Includes the monthly comparator.
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": str(sessions[first].date()), "end": str(sessions[last].date())},
        **results,
        "benchmark": comparison["full"],
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

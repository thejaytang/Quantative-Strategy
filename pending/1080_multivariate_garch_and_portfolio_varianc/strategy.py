"""Monthly cross-asset allocation with reconciled GARCH covariance forecasts.

Paper: Caporin, Girolimetto and Lopetuso (2026), CC BY 4.0.
https://arxiv.org/abs/2603.17463
https://arxiv.org/html/2603.17463v2
https://arxiv.org/pdf/2603.17463 (including Online Appendix A2)

Research references, used for method comparison and independently implemented:
FoRecoPy (MIT): https://github.com/danigiro/FoRecoPy
Source: https://github.com/danigiro/FoRecoPy/blob/main/forecopy/lsrec.py
Error covariance: https://github.com/danigiro/FoRecoPy/blob/main/forecopy/cov.py
PyPI: https://pypi.org/project/forecopy/
BEKKs (MIT): https://cran.r-project.org/web/packages/BEKKs/index.html
Source: https://github.com/cran/BEKKs/blob/master/src/ScalarBEKK.cpp
rmgarch (GPL-3.0-or-later): https://github.com/alexiosg/rmgarch/blob/master/R/rdcc-main.R

Data source: Yahoo Finance, https://finance.yahoo.com/, via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
https://finance.yahoo.com/quote/SPY/history/ (price and distribution definitions)
"""

import hashlib
import io
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.signal import lfilter


SESSIONS_PER_YEAR = 252
MAX_PERSISTENCE = 0.999
TRADE_TOLERANCE = 1e-10


# --- DATA FETCH (network) ---
def fetch_data(config):
    """Return the untouched daily table and UTC retrieval time from its CSV snapshot."""
    symbols = [*config["universe"], config["risk_free_proxy"]]
    start = config["dates"]["data_start"]
    end = (pd.Timestamp(config["dates"]["end_inclusive"]) + pd.Timedelta(days=1)).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(",".join([*symbols, start, end]).encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_yf_daily_{key}.csv"
    if not snapshot.exists():
        import yfinance as yf

        with tempfile.TemporaryDirectory(dir=cache_dir) as download_cache:
            yf.set_tz_cache_location(download_cache)
            table = yf.download(
                symbols, start=start, end=end, interval="1d", group_by="ticker",
                actions=True, auto_adjust=False, repair=False, keepna=True,
                threads=False, progress=False, timeout=10, multi_level_index=True,
            )
        if table is None or table.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")
        # Reject partial responses before writing the unmodified table.
        for symbol in symbols:
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                if (symbol, field) not in table or table[symbol, field].isna().any():
                    raise RuntimeError(f"Incomplete Yahoo Finance data for {symbol} {field}")
        if table.index[-1] != pd.Timestamp(config["dates"]["end_inclusive"]):
            raise RuntimeError("Yahoo Finance response does not reach the configured final session")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        header = f"# fetched_at={fetched_at}\n".encode("ascii")
        csv_bytes = table.to_csv().encode("utf-8")
        with tempfile.NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            pending = Path(temporary.name)
            try:
                temporary.write(header + csv_bytes)
                temporary.close()
                pending.replace(snapshot)
            finally:
                pending.unlink(missing_ok=True)

    header, csv_bytes = snapshot.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing retrieval timestamp in {snapshot}")
    fetched_at = header[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    table = pd.read_csv(io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, symbols, end_date):
    dates = raw.index
    if not isinstance(dates, pd.DatetimeIndex) or dates.hasnans or not dates.is_unique:
        raise ValueError("Yahoo Finance must supply unique session dates")
    if not dates.is_monotonic_increasing or dates[-1] != end_date:
        raise ValueError("Daily bars must be sorted and reach the configured final session")

    def field(name):
        return raw.loc[:, [(symbol, name) for symbol in symbols]].to_numpy(dtype=float)

    opens, closes = field("Open"), field("Close")
    if not (np.isfinite(opens).all() and np.isfinite(closes).all()) or min(opens.min(), closes.min()) <= 0:
        raise ValueError("Open and Close must be positive for every symbol and session")
    distributions = field("Dividends")
    for column, symbol in enumerate(symbols):
        if (symbol, "Capital Gains") in raw:
            distributions[:, column] += raw[symbol, "Capital Gains"].fillna(0).to_numpy()
    if not np.isfinite(distributions).all() or np.any(distributions < 0):
        raise ValueError("Cash distributions must be finite and nonnegative")

    # Yahoo's Open and Close already use split-normalized units. Do not apply splits twice.
    returns = np.full(closes.shape, np.nan)
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1.0
    return dates, opens, closes, distributions, returns


def conditional_covariances(deviations, target, coefficients):
    """Conditional covariance at each row, starting at the rolling long-run target."""
    alpha, beta_fraction = coefficients
    beta = (MAX_PERSISTENCE - alpha) * beta_fraction
    changes = lfilter([0.0, alpha], [1.0, -beta], deviations, axis=0)
    return target + changes


def fit_covariances(residuals, deadline):
    """Variance-targeted Gaussian QML, scalar BEKK or GARCH in one dimension."""
    observations = residuals[:, :, None] * residuals[:, None, :]
    target = observations.mean(axis=0)
    deviations = np.concatenate([observations - target, np.zeros_like(observations[:1])])

    def loss(coefficients):
        if monotonic() > deadline:
            raise TimeoutError("Backtest runtime budget reached during covariance fitting")
        fitted = conditional_covariances(deviations, target, coefficients)[:-1]
        if target.shape == (1, 1):
            variance = fitted[:, 0, 0]
            return np.mean(np.log(variance) + observations[:, 0, 0] / variance)
        _, log_det = np.linalg.slogdet(fitted)
        solved = np.linalg.solve(fitted, residuals[:, :, None])[:, :, 0]
        return np.mean(log_det + np.sum(residuals * solved, axis=1))

    fit = minimize(
        loss, x0=[0.06, 0.96], method="L-BFGS-B",
        bounds=[(0.0, MAX_PERSISTENCE), (0.0, 1.0)],
        options={"maxiter": 100, "ftol": 1e-11},
    )
    if not fit.success or not np.isfinite(fit.fun):
        raise RuntimeError(f"Covariance fit failed: {fit.message}")
    forecasts = conditional_covariances(deviations, target, fit.x)
    return forecasts[-1], observations - forecasts[:-1]


def reconcile_covariances(covariance, bottom_errors, top_variance, top_errors, anchor, shrinkage):
    """Project base forecasts onto coherence, then enforce a covariance eigenvalue floor."""
    rows, cols = np.tril_indices(anchor.size)
    aggregation = anchor[rows] * anchor[cols] * np.where(rows == cols, 1.0, 2.0)
    constraint = np.r_[1.0, -aggregation]
    errors = np.column_stack([top_errors, bottom_errors[:, rows, cols]])
    error_cov = np.cov(errors, rowvar=False)
    error_cov = (1.0 - shrinkage) * error_cov + shrinkage * np.diag(np.diag(error_cov))
    direction = error_cov @ constraint
    scale = constraint @ direction
    if not np.isfinite(scale) or scale <= 0:
        raise RuntimeError("Singular error covariance in forecast reconciliation")
    base = np.r_[top_variance, covariance[rows, cols]]
    coherent = base - direction * ((constraint @ base) / scale)
    if not np.isclose(constraint @ coherent, 0.0, atol=1e-10, rtol=0.0):
        raise RuntimeError("Reconciled forecast violates the portfolio variance identity")

    reconciled = np.empty_like(covariance)
    reconciled[rows, cols] = coherent[1:]
    reconciled[cols, rows] = coherent[1:]
    eigenvalues, eigenvectors = np.linalg.eigh(reconciled)
    floor = 1e-6 * np.trace(covariance) / anchor.size
    repaired = bool(eigenvalues[0] < floor)
    if repaired:
        # The final portfolio variance is anchor.T @ reconciled @ anchor after this repair.
        reconciled = (eigenvectors * np.maximum(eigenvalues, floor)) @ eigenvectors.T
    return reconciled, repaired


def minimum_variance(covariance, max_weight):
    equal = np.full(len(covariance), 1.0 / len(covariance))
    scaled = covariance / np.trace(covariance)
    fit = minimize(
        lambda weights: weights @ scaled @ weights,
        equal, jac=lambda weights: 2.0 * scaled @ weights, method="SLSQP",
        bounds=[(0.0, max_weight)] * len(equal),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not fit.success or not np.isfinite(fit.x).all() or not np.isclose(fit.x.sum(), 1.0, atol=1e-10, rtol=0):
        raise RuntimeError(f"Minimum-variance optimization failed: {fit.message}")
    return fit.x


def monthly_targets(returns, fill_indices, lag, lookback, model, deadline, *, compare_bottom=False):
    anchor = np.full(returns.shape[1], 1.0 / returns.shape[1])
    reconciled_targets, bottom_targets = {}, {}
    repairs = 0
    for fill_index in fill_indices:
        last_signal_row = fill_index - lag
        first_signal_row = last_signal_row - lookback + 1
        if first_signal_row < 1:
            raise ValueError("Insufficient warm-up history before a scheduled fill")
        window = returns[first_signal_row:last_signal_row + 1] * 100.0
        residuals = window - window.mean(axis=0)
        base_covariance, bottom_errors = fit_covariances(residuals, deadline)
        top_covariance, top_errors = fit_covariances((residuals @ anchor)[:, None], deadline)
        covariance, repaired = reconcile_covariances(
            base_covariance, bottom_errors, top_covariance[0, 0], top_errors[:, 0, 0],
            anchor, model["error_covariance_shrinkage"],
        )
        max_weight = model["max_asset_weight"]
        reconciled_targets[fill_index] = minimum_variance(covariance, max_weight)
        if compare_bottom:
            bottom_targets[fill_index] = minimum_variance(base_covariance, max_weight)
        repairs += repaired
    return reconciled_targets, bottom_targets, repairs


def rebalance_at_open(positions, cash, opening_prices, weights, rate):
    marked = positions * opening_prices
    available = float(marked.sum()) + cash
    lower, upper = 0.0, available
    # Find investable value after both cost components, using a feasible lower bracket.
    for _ in range(48):
        middle = (lower + upper) / 2.0
        change = weights * middle - marked
        remaining = cash - float(change.sum()) - rate * float(np.abs(change).sum())
        if remaining >= 0:
            lower = middle
        else:
            upper = middle
    target_values = weights * lower
    changes = target_values - marked
    gross = float(np.abs(changes).sum())
    remainder = cash - float(changes.sum()) - rate * gross
    if remainder < 0:
        raise RuntimeError("Rebalance would leave negative cash")
    if gross <= TRADE_TOLERANCE * available:
        return positions, cash, 0.0, 0
    n_trades = int(np.count_nonzero(np.abs(changes) > TRADE_TOLERANCE * available))
    return target_values / opening_prices, remainder, gross / available, n_trades


def simulate(opens, closes, distributions, targets, start, stop, rate):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = np.empty((stop - start, 3))
    for session in range(start, stop):
        opening_positions = positions
        turnover, n_trades = 0.0, 0
        if session in targets:
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, opens[session], targets[session], rate,
            )
        # Ex-date cash belongs to positions carried from the prior close.
        cash += float(opening_positions @ distributions[session])
        value = float(positions @ closes[session]) + cash
        daily_results[session - start] = value / previous_value - 1.0, turnover, n_trades
        previous_value = value
    return daily_results


def period_metrics(daily_results, risk_free):
    daily, turnover, n_trades = daily_results.T
    equity = np.r_[1.0, np.cumprod(1.0 + daily)]
    excess = daily - risk_free
    volatility = daily.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(equity[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(daily.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(equity / np.maximum.accumulate(equity) - 1.0)),
        "total_return": float(equity[-1] - 1.0),
        "turnover": float(turnover.mean() * SESSIONS_PER_YEAR),
        "n_trades": int(n_trades.sum()),
    }


def show_metrics(label, metrics):
    fields = [f"{key}={value:.6f}" if isinstance(value, float) else f"{key}={value}"
              for key, value in metrics.items()]
    print(f"{label}: {' '.join(fields)}")


def validate_config(config):
    universe = config["universe"]
    symbols = {*universe, config["risk_free_proxy"]}
    if len(universe) < 2 or len(symbols) != len(universe) + 1:
        raise ValueError("Use distinct symbols for the universe and risk-free proxy")
    execution, model = config["execution"], config["model"]
    lag = execution["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Signal lag must be at least one whole session")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative")
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    if not 0 <= rate < 1 or not 0 <= config["robustness"]["cost_multiplier"] * rate < 1:
        raise ValueError("Combined fee rates must be below 100%")
    if not 1.0 / len(universe) < model["max_asset_weight"] <= 1.0:
        raise ValueError("Maximum asset weight must allow a fully invested allocation")
    if not 0 < model["error_covariance_shrinkage"] <= 1:
        raise ValueError("Error covariance shrinkage must be in (0, 1]")
    lookbacks = [model["lookback_sessions"], *config["robustness"]["lookback_sessions"]]
    if len(set(lookbacks)) != len(lookbacks) or any(type(n) is not int or n <= len(universe) for n in lookbacks):
        raise ValueError("Use distinct lookbacks longer than the number of assets")
    dates = config["dates"]
    if not dates["data_start"] < dates["backtest_start"] < dates["oos_start"] < dates["end_inclusive"]:
        raise ValueError("Expected increasing ISO dates for warm-up, IS, OOS, and end")
    return lag, rate


def main():
    started = monotonic()
    deadline = started + 13 * 60
    with Path("config.yaml").open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    lag, rate = validate_config(config)
    symbols = [*config["universe"], config["risk_free_proxy"]]
    raw, fetched_at = fetch_data(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close; ex-date cash distributions; daily total returns", flush=True)
    dates_config = config["dates"]
    dates, opens, closes, distributions, returns = prepare_prices(
        raw, symbols, pd.Timestamp(dates_config["end_inclusive"]),
    )
    start, split = dates.searchsorted(pd.to_datetime([dates_config["backtest_start"], dates_config["oos_start"]]))
    stop = len(dates)
    if split - start < 2 or stop - split < 2:
        raise ValueError("IS and OOS must each contain at least two sessions")
    months = dates.to_period("M")
    fill_indices = [index for index in range(start, stop) if months[index] != months[index - 1]]
    is_fills = [index for index in fill_indices if index < split]
    if not is_fills or len(is_fills) == len(fill_indices):
        raise ValueError("Both periods must contain scheduled rebalances")

    # Slice the input at the split for robustness cases. Official OOS targets are fitted afterward.
    asset_returns, cash_proxy = returns[:, :-1], returns[:, -1]
    opens, closes, distributions = opens[:, :-1], closes[:, :-1], distributions[:, :-1]
    model, robustness = config["model"], config["robustness"]
    lookback = model["lookback_sessions"]
    official_is, bottom_is, is_repairs = monthly_targets(
        asset_returns[:split], is_fills, lag, lookback, model, deadline,
        compare_bottom=robustness["compare_without_reconciliation"],
    )
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 1
    cash_is = cash_proxy[start:split]

    def run_is(label, targets, fee):
        daily = simulate(opens[:split], closes[:split], distributions[:split], targets, start, split, fee)
        show_metrics(label, period_metrics(daily, cash_is))

    run_is(f"Official IS lookback={lookback}", official_is, rate)
    for alternative in robustness["lookback_sessions"]:
        targets, _, _ = monthly_targets(asset_returns[:split], is_fills, lag, alternative, model, deadline)
        trials += 1
        run_is(f"Lookback={alternative}", targets, rate)
    if robustness["compare_without_reconciliation"]:
        trials += 1
        run_is("Scalar BEKK without reconciliation", bottom_is, rate)
    if robustness["cost_multiplier"] != 1:
        trials += 1
        multiplier = robustness["cost_multiplier"]
        run_is(f"Combined fees x{multiplier:g}", official_is, rate * multiplier)

    official_oos, _, oos_repairs = monthly_targets(
        asset_returns, fill_indices[len(is_fills):], lag, lookback, model, deadline,
    )
    official = simulate(opens, closes, distributions, official_is | official_oos, start, stop, rate)
    equal = np.full(len(symbols) - 1, 1.0 / (len(symbols) - 1))
    benchmark = simulate(opens, closes, distributions, dict.fromkeys(fill_indices, equal), start, stop, rate)
    periods = {"is": slice(0, split - start), "oos": slice(split - start, None), "full": slice(None)}
    cash_proxy = cash_proxy[start:stop]
    results = {name: period_metrics(official[mask], cash_proxy[mask]) for name, mask in periods.items()}
    benchmark_results = {name: period_metrics(benchmark[mask], cash_proxy[mask]) for name, mask in periods.items()}
    if any(results[name]["n_trades"] == 0 for name in ("is", "oos")):
        raise RuntimeError("Official run must contain trades in both periods")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"COVARIANCE_FLOOR_REPAIRS: {is_repairs + oos_repairs}/{len(fill_indices)}")
    for name in periods:
        show_metrics(f"STRATEGY {name.upper()}", results[name])
        show_metrics(f"BENCHMARK {name.upper()} (monthly equal weight)", benchmark_results[name])
    print(f"RUNTIME_SECONDS: {monotonic() - started:.2f}")
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[start].date().isoformat(), "end": dates[-1].date().isoformat()},
        **results,
        "benchmark": {**benchmark_results["full"], "name": "monthly equal weight", **benchmark_results},
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

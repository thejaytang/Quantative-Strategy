"""Rolling long-only minimum variance from an off-diagonal ridge precision estimate.

Paper: Lim Hao Shen Keith (2024), https://arxiv.org/abs/2407.08748
rags2ridges (GPL-2.0-or-later, mathematical reference):
https://github.com/CFWP/rags2ridges/blob/master/R/rags2ridges.R
https://cfwp.github.io/rags2ridges/reference/ridgeP.html
https://github.com/CFWP/rags2ridges/blob/master/DESCRIPTION
PyPortfolioOpt (MIT, design reference):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Other references:
https://pypi.org/project/skfolio/
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-optimizers
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from sklearn.covariance import ledoit_wolf
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


def price_cache_path(symbols, start, end):
    identity = json.dumps(["yfinance-split-bars-and-actions-v1", symbols, str(start), str(end)])
    digest = hashlib.sha256(identity.encode()).hexdigest()[:16]
    return CACHE_DIR / f"yfinance_{digest}.npz"


def save_prices(path, symbols, dates, bars, fetched_at):
    CACHE_DIR.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=CACHE_DIR, suffix=".npz", delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            np.savez_compressed(
                stream, symbols=symbols, dates=dates.to_numpy(dtype="datetime64[ns]"),
                fetched_at=fetched_at, **bars,
            )
            stream.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def validate_prices(dates, bars, symbols, start, end):
    if (dates.empty or dates.has_duplicates or not dates.is_monotonic_increasing
            or dates.min() < start or dates.max() > end
            or dates.min() - start > pd.Timedelta(days=4)
            or end - dates.max() > pd.Timedelta(days=4)):
        raise ValueError("Yahoo dates do not cover the configured interval")
    for field, values in bars.items():
        if values.shape != (len(dates), len(symbols)):
            raise ValueError(f"Unexpected panel shape for {field}")
        invalid = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            invalid |= values == 0
        if invalid.any():
            row, col = np.argwhere(invalid)[0]
            raise ValueError(f"Incomplete Yahoo {field} for {symbols[col]} on {dates[row].date()}")


def load_prices(symbols, start, end, calendar_symbol):
    path = price_cache_path(symbols, start, end)
    if path.is_file():
        with np.load(path, allow_pickle=False) as snapshot:
            if snapshot["symbols"].tolist() != symbols:
                raise ValueError("The cache symbol order does not match the configuration")
            dates = pd.DatetimeIndex(snapshot["dates"])
            bars = {field: snapshot[field] for field in FIELDS}
            fetched_at = snapshot["fetched_at"].item()
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError("The cache must record a timezone-aware fetch time")
        validate_prices(dates, bars, symbols, start, end)
        return dates, bars, fetched_at

    CACHE_DIR.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE_DIR, prefix=".yfinance-") as transport_path:
        yf.set_tz_cache_location(transport_path)
        quotes = yf.download(
            symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
            interval="1d", auto_adjust=False, actions=True, repair=False, ignore_tz=True,
            keepna=True, progress=False, threads=4, timeout=12,
        )
    if quotes is None or quotes.empty or ("Close", calendar_symbol) not in quotes:
        raise RuntimeError("yfinance returned no usable daily bars")
    sessions = quotes["Close"][calendar_symbol].dropna().index
    if quotes.loc[quotes.index.difference(sessions), "Close"].notna().any().any():
        raise ValueError(f"Some asset sessions are absent from {calendar_symbol}")
    quotes = quotes.loc[sessions]
    bars = {}
    for field in FIELDS:
        if field == "Capital Gains":
            panel = quotes.get(field, pd.DataFrame(index=sessions))
            bars[field] = panel.reindex(columns=symbols).fillna(0.0).to_numpy(dtype=float)
        else:
            bars[field] = quotes[field].reindex(columns=symbols).to_numpy(dtype=float)
    validate_prices(sessions, bars, symbols, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_prices(path, symbols, sessions, bars, fetched_at)
    return sessions, bars, fetched_at


def total_return_prices(bars):
    opens = bars["Open"]
    closes = bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    # Yahoo already normalizes splits. Ex-date reinvestment grows the units
    # forward and the opening conversion only uses opening prices and actions.
    opening_units = np.cumprod(1.0 + distributions / opens, axis=0) / opens[0]
    return opens * opening_units, closes * opening_units


def ridge_covariance(window, rho):
    centered = window - window.mean(axis=0)
    vol = np.sqrt(np.mean(centered ** 2, axis=0))
    if np.any(vol <= 0):
        raise ValueError("Cannot standardize an asset with zero rolling variance")
    standardized = centered / vol
    correlation = standardized.T @ standardized / len(window)

    # Equation (17) divided by -T/2 gives the minimization objective.
    # Split the log-det term (precision) from the off-diagonal ridge term.
    penalty = 4.0 * rho / len(window)
    step = 0.05
    diagonal = np.diag_indices_from(correlation)
    auxiliary = np.eye(len(vol))
    dual = np.zeros_like(correlation)
    for _ in range(3_000):
        values, vectors = np.linalg.eigh(step * (auxiliary - dual) - correlation)
        # Positive root of step*x^2 - value*x - 1 = 0, with stable evaluation.
        discriminant = np.sqrt(values ** 2 + 4.0 * step)
        precision_eigenvalues = np.where(
            values >= 0, (discriminant + values) / (2.0 * step),
            2.0 / (discriminant - values),
        )
        precision = (vectors * precision_eigenvalues) @ vectors.T
        previous_auxiliary = auxiliary
        shifted = precision + dual
        auxiliary = shifted / (1.0 + penalty / step)
        auxiliary[diagonal] = shifted[diagonal]
        primal_error = precision - auxiliary
        dual += primal_error
        dual_error = step * (auxiliary - previous_auxiliary)
        if max(np.max(np.abs(primal_error)), np.max(np.abs(dual_error))) < 1e-8:
            estimated_correlation = (vectors / precision_eigenvalues) @ vectors.T
            return estimated_correlation * np.outer(vol, vol)
    raise RuntimeError("Off-diagonal ridge estimation did not converge")


def minimum_variance_weights(covariance):
    # Rescale the objective to keep the solver tolerance independent of price risk.
    standardized = covariance / np.mean(np.diag(covariance))
    num_assets = len(standardized)
    initial = np.full(num_assets, 1.0 / num_assets)
    result = minimize(
        lambda w: 0.5 * w @ standardized @ w, initial,
        jac=lambda w: standardized @ w, method="SLSQP",
        bounds=[(0.0, 1.0)] * num_assets,
        constraints={
            "type": "eq", "fun": lambda w: w.sum() - 1.0,
            "jac": lambda w: np.ones_like(w),
        },
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8 or result.x.min() < -1e-8:
        raise RuntimeError(f"Minimum variance allocation failed: {result.message}")
    weights = np.where(result.x > 1e-10, result.x, 0.0)
    return weights / weights.sum()


def target_weights(window, model):
    estimator = model["estimator"]
    if estimator == "equal_weight":
        return np.full(window.shape[1], 1.0 / window.shape[1])
    if not np.isfinite(window).all():
        raise ValueError("The signal window contains incomplete returns")
    if estimator == "off_diagonal_ridge":
        covariance = ridge_covariance(window, float(model["rho"]))
    elif estimator == "ledoit_wolf":
        covariance, _ = ledoit_wolf(window)
    else:
        raise ValueError(f"Unknown estimator: {estimator}")
    return minimum_variance_weights(covariance)


def execute_at_open(open_prices, positions, cash, weights, friction):
    pretrade_values = positions * open_prices
    opening_value = pretrade_values.sum() + cash
    prior_fractions = pretrade_values / opening_value

    def budget_gap(fraction):
        return fraction + friction * np.abs(fraction * weights - prior_fractions).sum() - 1.0

    # Solve for one funded amount after both buying and selling costs.
    fraction = brentq(budget_gap, 0.0, 1.0, xtol=1e-15)
    targets = fraction * opening_value * weights
    changes = targets - pretrade_values
    traded_value = np.abs(changes).sum()
    remaining_cash = opening_value - targets.sum() - friction * traded_value
    if remaining_cash < -1e-12 * opening_value:
        raise RuntimeError("Open execution spent more cash than was available")
    n_trades = np.count_nonzero(np.abs(changes) > 1e-12 * opening_value)
    return targets / open_prices, max(0.0, remaining_cash), traded_value / opening_value, n_trades


def simulate(dates, opens, closes, asset_returns, first, model, lag, friction):
    lookback = int(model["lookback_sessions"])
    first_of_month = np.r_[False, np.diff(dates.to_period("M").asi8) != 0]
    positions = np.zeros(opens.shape[1])
    previous_value = cash = 1.0
    daily = []
    for row in range(first, len(dates)):
        signal_row = row - lag
        turnover = trades = 0
        if first_of_month[signal_row]:
            window = asset_returns[signal_row + 1 - lookback:signal_row + 1]
            weights = target_weights(window, model)
            positions, cash, turnover, trades = execute_at_open(
                opens[row], positions, cash, weights, friction,
            )
        close_value = float(positions @ closes[row] + cash)
        daily.append((close_value / previous_value - 1.0, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(daily, index=dates[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free, annual_sessions):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    root_year = np.sqrt(annual_sessions)
    return {
        "cagr": float(growth[-1] ** (annual_sessions / len(returns)) - 1.0),
        "ann_vol": float(volatility * root_year),
        "sharpe": float(returns.mean() / volatility * root_year) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * root_year) if excess_volatility > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * annual_sessions),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_reports(daily_results, risk_free, is_length, annual_sessions):
    return {
        "is": metrics(daily_results.iloc[:is_length], risk_free[:is_length], annual_sessions),
        "oos": metrics(daily_results.iloc[is_length:], risk_free[is_length:], annual_sessions),
        "full": metrics(daily_results, risk_free, annual_sessions),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    symbols = [*universe, config["calendar_symbol"], config["risk_free_symbol"]]
    if len(symbols) != len(set(symbols)) or len(universe) < 2:
        raise ValueError("Use distinct universe, calendar and cash-proxy symbols")
    warmup, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    lag = int(config["signal_lag_sessions"])
    cost_bps, slippage_bps = float(config["cost_bps"]), float(config["slippage_bps"])
    friction = (cost_bps + slippage_bps) / 10_000.0
    annual_sessions = int(config["annual_sessions"])
    if (not warmup < start <= is_end < end or lag < 1 or annual_sessions < 1
            or min(cost_bps, slippage_bps) < 0 or not 0 <= friction < 1):
        raise ValueError("Invalid dates, signal lag, fees or annualization")

    official_model = config["model"]
    variants = [
        (variant["name"], official_model | {k: v for k, v in variant.items() if k != "name"})
        for variant in config["robustness"]
    ]
    models = [official_model, *(model for _, model in variants)]
    for model in models:
        if int(model["lookback_sessions"]) < 2 or not np.isfinite(model["rho"]) or model["rho"] <= 0:
            raise ValueError("Lookbacks must be at least two trading sessions and rho must be positive")

    dates, bars, fetched_at = load_prices(symbols, warmup, end, config["calendar_symbol"])
    first = dates.searchsorted(start)
    split = dates.searchsorted(is_end, side="right")
    if first - lag < max(int(model["lookback_sessions"]) for model in models):
        raise ValueError("Warm-up does not cover all configured windows and the signal lag")
    if min(split - first, len(dates) - split) < 2:
        raise ValueError("Both evaluation periods require at least two observations")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted opens/closes, "
          "forward total return with ex-date opening reinvestment")
    print(f"IS_RANGE: {dates[first].date()} through {dates[split - 1].date()}")
    print(f"OOS_RANGE: {dates[split].date()} through {dates[-1].date()}")

    all_opens, all_closes = total_return_prices(bars)
    opens = all_opens[:, :len(universe)]
    closes = all_closes[:, :len(universe)]
    asset_returns = np.vstack((np.full(len(universe), np.nan), closes[1:] / closes[:-1] - 1.0))
    bill_open = all_opens[:, symbols.index(config["risk_free_symbol"])]
    bill_close = all_closes[:, symbols.index(config["risk_free_symbol"])]
    risk_free = bill_close[first:] / bill_close[first - 1:-1] - 1.0
    risk_free[0] = bill_close[first] / bill_open[first] - 1.0

    trials = 0
    print("ROBUSTNESS (IS only)")
    for name, model in variants:
        daily_results = simulate(
            dates[:split], opens[:split], closes[:split], asset_returns[:split],
            first, model, lag, friction,
        )
        trials += 1
        report = metrics(daily_results, risk_free[:split - first], annual_sessions)
        print(f"{name}: {json.dumps(report, allow_nan=False)}")

    official_daily = simulate(dates, opens, closes, asset_returns, first, official_model, lag, friction)
    trials += 1
    benchmark_daily = simulate(
        dates, opens, closes, asset_returns, first,
        official_model | {"estimator": "equal_weight"}, lag, friction,
    )
    trials += 1
    official_periods = period_reports(official_daily, risk_free, split - first, annual_sessions)
    benchmark_periods = period_reports(benchmark_daily, risk_free, split - first, annual_sessions)
    if any(official_periods[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official specification produced no transactions in an evaluation period")

    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official_periods[period], allow_nan=False)}")
        print(f"BENCHMARK_EQUAL_WEIGHT {period.upper()}: "
              f"{json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOKAHEAD_CHECK: rolling close windows precede fills, only known opening actions "
          "affect fill sizing, split bases match, and sensitivity uses IS data only")
    print("BACKTEST_STATUS: 已回测，确有交易，待审")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[first].date()), "end": str(dates[-1].date())},
        **official_periods,
        "benchmark": benchmark_periods["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    with threadpool_limits(limits=1, user_api="blas"):
        main()

"""Compare sparse precision and shrinkage in monthly sector allocation.

Paper (CC BY 4.0): Sumanjay Dutta, Shashi Jain (2023), Precision versus
Shrinkage: A Comparative Analysis of Covariance Estimation Methods for
Portfolio Allocation. https://arxiv.org/abs/2305.11298
Data source: https://finance.yahoo.com/ via yfinance, US ETF daily bars and events.

Research references (no example code copied):
- Author R scripts (no license declared):
  https://github.com/sumanjaydutta/Gaussian-Graphical-Models_Codes
  https://raw.githubusercontent.com/sumanjaydutta/Gaussian-Graphical-Models_Codes/main/newcrossval_daily.r
- scikit-learn estimators and tutorial (BSD 3-Clause):
  https://scikit-learn.org/stable/auto_examples/covariance/plot_sparse_cov.html
- skfolio chronological validation example (BSD 3-Clause):
  https://github.com/skfolio/skfolio
  https://skfolio.org/user_guide/model_selection.html
- Boyd et al., ADMM section 6.5 (publisher copyright) and covsel MATLAB
  example (no license declared): https://stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf
  https://web.stanford.edu/~boyd/papers/admm/covsel/covsel.html
"""

import io
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return the untouched yfinance table and the snapshot timestamp."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    if any(not symbol.isascii() or not symbol.isalnum() for symbol in symbols):
        raise ValueError("Use alphanumeric Yahoo US fund symbols")
    stem = "_".join(sorted(symbols))
    path = cache / f"yf_daily_actions_{start}_{end}_{stem}.csv"
    if not path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache) as staging:
            yf.set_tz_cache_location(staging)
            raw = yf.download(
                symbols,
                start=str(start), end=str(end), interval="1d",
                auto_adjust=False, actions=True, keepna=True, repair=False,
                group_by="ticker", ignore_tz=True, threads=False,
                progress=False, timeout=10,
            )
            fetched_at = datetime.now(UTC).isoformat()
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned an empty table")
            for symbol in symbols:
                for field in ("Open", "Close", "Dividends", "Stock Splits"):
                    if (symbol, field) not in raw.columns or raw[symbol, field].isna().any():
                        raise RuntimeError(f"Incomplete download for {symbol} {field}")
            if (raw.index[0] - pd.Timestamp(start)).days > 7 or (
                pd.Timestamp(end) - raw.index[-1]
            ).days > 7:
                raise RuntimeError("Yahoo Finance returned an incomplete date range")
            snapshot = Path(staging) / "snapshot.csv"
            snapshot.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode())
            snapshot.replace(path)

    with path.open("rb") as source:
        metadata = source.readline().decode().strip()
        if not metadata.startswith("# fetched_at="):
            raise ValueError(f"Missing download timestamp in {path.name}")
        fetched_at = metadata.split("=", 1)[1]
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(io.BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def price_relatives(raw, symbols):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Daily price dates must be unique and increasing")
    opens = raw.xs("Open", level=1, axis=1)[symbols]
    closes = raw.xs("Close", level=1, axis=1)[symbols]
    dividends = raw.xs("Dividends", level=1, axis=1)[symbols]
    gains = pd.DataFrame(0.0, index=raw.index, columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(1):
        gains = raw.xs("Capital Gains", level=1, axis=1).reindex(columns=symbols, fill_value=0.0)
    if any(not np.isfinite(values).all(axis=None) for values in (opens, closes, dividends, gains)):
        raise ValueError("Missing or invalid bar or distribution")
    if (opens <= 0).any(axis=None) or (closes <= 0).any(axis=None):
        raise ValueError("Opening and closing prices must be positive")

    # Yahoo's OHLC and per-share distributions use the same split-adjusted units.
    # Credit the economic distribution to the prior positions at the ex-date open.
    overnight = ((opens + dividends + gains) / closes.shift(1)).iloc[1:]
    intraday = (closes / opens).iloc[1:]
    if (overnight <= 0).any(axis=None):
        raise ValueError("Nonpositive overnight relative")
    return overnight, intraday


def sparse_precision(correlation, alpha):
    """Solve the graphical lasso by ADMM with an unpenalized diagonal."""
    size = len(correlation)
    diagonal = np.diag_indices(size)
    rho = 0.2
    sparse = np.eye(size)
    dual = np.zeros_like(correlation)
    threshold = alpha / rho
    for _ in range(8000):
        eigenvalues, basis = np.linalg.eigh(rho * (sparse - dual) - correlation)
        roots = (eigenvalues + np.hypot(eigenvalues, 2 * np.sqrt(rho))) / (2 * rho)
        positive = (basis * roots) @ basis.T

        shifted = positive + dual
        next_sparse = np.sign(shifted) * np.maximum(np.abs(shifted) - threshold, 0.0)
        next_sparse[diagonal] = shifted[diagonal]
        residual = positive - next_sparse
        dual_change = rho * np.linalg.norm(next_sparse - sparse)
        sparse = next_sparse
        dual += residual
        if np.linalg.norm(residual) <= 1e-7 and dual_change <= 1e-7:
            np.linalg.cholesky(sparse)
            return sparse
    raise RuntimeError("Sparse precision solver did not converge")


def minimum_variance(sample, alpha):
    if alpha is None:
        covariance = LedoitWolf(store_precision=False).fit(sample).covariance_
    else:
        scale = sample.std(axis=0)
        if (scale <= 0).any():
            raise ValueError("Cannot standardize a constant training series")
        standardized = (sample - sample.mean(axis=0)) / scale
        correlation = standardized.T @ standardized / len(sample)
        precision = sparse_precision(correlation, alpha) / np.outer(scale, scale)
        covariance = np.linalg.solve(precision, np.eye(len(scale)))
    # Positive rescaling improves the conditioning of the solver's tolerance.
    covariance = (covariance + covariance.T) / (2 * np.trace(covariance))
    size = sample.shape[1]
    equal = np.full(size, 1 / size)
    solution = minimize(
        lambda weights: 0.5 * weights @ covariance @ weights,
        equal,
        jac=lambda weights: covariance @ weights,
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or not np.isfinite(solution.x).all():
        raise RuntimeError(f"Minimum-variance optimization failed: {solution.message}")
    weights = solution.x.clip(min=0)
    return weights / weights.sum()


def calibrate(early_returns, lookback, grid, folds, validation_sessions):
    values = early_returns.to_numpy()
    first_validation = len(values) - folds * validation_sessions
    if first_validation < lookback:
        raise ValueError("Insufficient history before the evaluation sample for calibration")
    scores = {}
    for alpha in grid:
        variances = []
        for start in range(first_validation, len(values), validation_sessions):
            weights = minimum_variance(values[start - lookback:start], alpha)
            test = values[start:start + validation_sessions]
            variances.append(float(np.var(test @ weights, ddof=1)))
        scores[alpha] = float(np.mean(variances))
    return min(scores, key=scores.get), scores


def target_schedule(log_returns, first_day, lookback, lag, alpha):
    """Use the first close of each month and execute after the configured lag."""
    dates = log_returns.index
    values = log_returns.to_numpy()
    schedule = {}
    for i in range(1, len(dates) - lag):
        if dates[i] < first_day or dates[i].month == dates[i - 1].month:
            continue
        if i + 1 < lookback:
            raise ValueError("Insufficient returns for a scheduled fit")
        schedule[dates[i + lag]] = minimum_variance(values[i + 1 - lookback:i + 1], alpha)
    return schedule


def fill_open(open_values, cash, weights, friction):
    value = open_values.sum() + cash
    target_values = value * weights
    changes = target_values - open_values
    changes[np.abs(changes) < value * 1e-10] = 0.0
    sales = (-changes).clip(min=0)
    cash += sales.sum() * (1 - friction)
    buys = changes.clip(min=0)
    required = buys.sum() * (1 + friction)
    if required > cash:
        buys *= cash / required
    cash -= buys.sum() * (1 + friction)
    if cash < -value * 1e-12:
        raise RuntimeError("Opening rebalance exceeded available cash")
    gross_value = (sales + buys).sum()
    executions = np.count_nonzero(sales + buys)
    return open_values - sales + buys, max(cash, 0.0), gross_value / value, executions


def backtest(overnight, intraday, schedule, friction):
    positions = np.zeros(overnight.shape[1])
    cash, last_value = 1.0, 1.0
    rows = []
    for day, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True):
        open_values = positions * gap
        turnover, trades = 0.0, 0
        if day in schedule:
            open_values, cash, turnover, trades = fill_open(open_values, cash, schedule[day], friction)
        positions = open_values * session
        close_value = positions.sum() + cash
        rows.append((close_value / last_value - 1, turnover, trades))
        last_value = close_value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = (1 + returns).cumprod()
    years = len(returns) / SESSIONS_PER_YEAR
    vol = returns.std() * np.sqrt(SESSIONS_PER_YEAR)
    excess_vol = excess.std() * np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (1 / years) - 1),
        "ann_vol": float(vol),
        "sharpe": float(returns.mean() * SESSIONS_PER_YEAR / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * SESSIONS_PER_YEAR / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / growth.cummax().clip(lower=1) - 1).min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    risk_free_symbol = config["risk_free_ticker"]
    symbols = universe + [risk_free_symbol]
    dates = config["dates"]
    first_day, split = pd.Timestamp(dates["is_start"]), pd.Timestamp(dates["oos_start"])
    params, calibration = config["portfolio"], config["calibration"]
    lookback, lag = params["lookback_sessions"], params["signal_lag_sessions"]
    friction = (params["cost_bps"] + params["slippage_bps"]) / 10_000
    stress_friction = friction * config["robustness"]["friction_multiplier"]
    grid = [float(alpha) for alpha in calibration["alpha_grid"]]
    if (lag < 1 or lookback < 2 or len(universe) < 2 or len(set(symbols)) != len(symbols)
            or min(params["cost_bps"], params["slippage_bps"]) < 0
            or not 0 <= friction < stress_friction < 1 or not grid or min(grid) <= 0
            or calibration["folds"] < 2 or calibration["validation_sessions"] < 2
            or not pd.Timestamp(dates["download_start"]) < first_day < split < pd.Timestamp(dates["end_exclusive"])):
        raise ValueError("Invalid research configuration")

    raw, fetched_at = fetch_data(symbols, dates["download_start"], dates["end_exclusive"])
    overnight, intraday = price_relatives(raw, symbols)
    close_relatives = overnight * intraday
    risk_free = close_relatives[risk_free_symbol] - 1
    log_returns = np.log(close_relatives[universe])
    early = log_returns.loc[log_returns.index < first_day]
    alpha, scores = calibrate(early, lookback, grid, calibration["folds"], calibration["validation_sessions"])

    full_gap = overnight.loc[first_day:, universe]
    full_session = intraday.loc[first_day:, universe]
    is_history = log_returns.loc[log_returns.index < split]
    is_gap = full_gap.loc[full_gap.index < split]
    is_session = full_session.loc[full_session.index < split]
    is_risk_free = risk_free.loc[risk_free.index < split]
    if len(is_gap) < 2 or len(full_gap) - len(is_gap) < 2:
        raise ValueError("Both evaluation periods require market prices")

    trials = {("glasso", candidate, friction) for candidate in scores}
    alternatives = {}
    for multiplier in config["robustness"]["alpha_multipliers"]:
        other_alpha = alpha * multiplier
        if not np.isfinite(other_alpha) or other_alpha <= 0 or other_alpha == alpha:
            raise ValueError("Sensitivity should use a different positive alpha")
        target = target_schedule(is_history, first_day, lookback, lag, other_alpha)
        label = f"alpha_x{multiplier:g}"
        alternatives[label] = metrics(backtest(is_gap, is_session, target, friction), is_risk_free)
        trials.add(("glasso", other_alpha, friction))

    is_targets = target_schedule(is_history, first_day, lookback, lag, alpha)
    alternatives["friction_stress"] = metrics(backtest(is_gap, is_session, is_targets, stress_friction), is_risk_free)
    trials.add(("glasso", alpha, stress_friction))

    targets = target_schedule(log_returns, first_day, lookback, lag, alpha)
    benchmark_targets = target_schedule(log_returns, first_day, lookback, lag, None)
    official = backtest(full_gap, full_session, targets, friction)
    benchmark = backtest(full_gap, full_session, benchmark_targets, friction)
    trials.add(("ledoit_wolf", None, friction))

    official_is = official.loc[official.index < split]
    official_oos = official.loc[official.index >= split]
    pd.testing.assert_frame_equal(backtest(is_gap, is_session, is_targets, friction), official_is)
    if (official_oos["n_trades"].sum() <= 0 or official_is["n_trades"].sum() <= 0
            or benchmark["n_trades"].sum() <= 0):
        raise RuntimeError("Missing simulated executions in a reported period")
    result = {
        "strategy": config["strategy"],
        "data_range": [full_gap.index[0].date().isoformat(), full_gap.index[-1].date().isoformat()],
        "is": metrics(official_is, risk_free),
        "oos": metrics(official_oos, risk_free),
        "full": metrics(official, risk_free),
        "benchmark": metrics(benchmark, risk_free),
    }
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distribution reinvestment at open")
    print(f"CALIBRATION: alpha={alpha:g}, validation dates end {early.index[-1].date()}, losses={json.dumps(scores)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print("BENCHMARK: Ledoit-Wolf long-only minimum variance (same universe and execution)")
    for key in ("is", "oos", "full", "benchmark"):
        print(f"{key.upper()}: {json.dumps(result[key], allow_nan=False)}")
    print("ROBUSTNESS (IS ONLY): " + json.dumps(alternatives, allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""C220: Bayesian ETF allocation with vintage macro observations.

Paper: https://arxiv.org/abs/2610.14821
Research references, ideas only:
https://github.com/schumeenzo/Kalman-Filter-ETF/blob/main/kalman_filterm.py (no license found)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py (MIT)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb
https://pypi.org/project/filterpy/
https://aiquantforge.com/articles/ex-ante-and-scenario-conditional-value-of-information-in-dynamic-portfolio-choic
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"
VINTAGE_CSV = "https://alfred.stlouisfed.org/graph/alfredgraph.csv"
SESSIONS_PER_YEAR = 252
MACRO_COLUMNS = ["inflation_yoy", "policy_rate"]


def cached_frame(name, fetch):
    path = CACHE / name
    if not path.exists():
        frame = fetch()
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as handle:
            temporary = Path(handle.name)
            try:
                frame.to_csv(handle, index_label="date")
                handle.flush()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
    stamp = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    frame = pd.read_csv(path, index_col=0, parse_dates=True)
    if frame.empty or not frame.index.is_monotonic_increasing or not frame.index.is_unique:
        raise ValueError(f"Invalid dates in {path}")
    return frame, stamp


def fetch_prices(symbol, start, end):
    for _ in range(3):
        history = yf.Ticker(symbol).history(
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            auto_adjust=True,
            actions=False,
            timeout=12,
        )
        if not history.empty:
            prices = history.loc[:, ["Open", "Close"]].copy()
            prices.index = prices.index.tz_localize(None).normalize()
            if prices.index[0] != start or prices.index[-1] != end:
                raise ValueError(f"Incomplete requested history for {symbol}")
            return prices
    raise RuntimeError(f"Yahoo Finance did not return history for {symbol}")


def fetch_fred(endpoint, params):
    url = f"{endpoint}?{urlencode(params)}"
    for attempt in range(3):
        try:
            with urlopen(url, timeout=12) as response:
                data = response.read()
            return pd.read_csv(BytesIO(data), index_col=0, parse_dates=True, na_values=".")
        except (URLError, TimeoutError):
            if attempt == 2:
                raise


def fetch_monthly_macro(months, config):
    series = (config["inflation_series"], config["policy_rate_series"])
    lag = pd.Timedelta(days=config["vintage_lag_days"])
    latest = fetch_fred(FRED_CSV, {"id": ",".join(series)})

    def fetch_batch(batch):
        cutoffs = batch - lag
        window_starts = cutoffs - pd.DateOffset(months=16)
        archived = fetch_fred(VINTAGE_CSV, {
            "id": ",".join(series * len(batch)),
            "vintage_date": ",".join(f"{cutoff:%Y-%m-%d}" for cutoff in cutoffs for _ in series),
            "cosd": ",".join(f"{start:%Y-%m-%d}" for start in window_starts for _ in series),
            "coed": ",".join(f"{cutoff:%Y-%m-%d}" for cutoff in cutoffs for _ in series),
        })
        records = []
        for month, cutoff in zip(batch, cutoffs, strict=True):
            inflation_col, rate_col = (f"{name}_{cutoff:%Y%m%d}" for name in series)
            completed_months = archived.loc[archived.index + pd.offsets.MonthEnd(0) <= cutoff]
            inflation = completed_months[inflation_col].dropna()
            rates = completed_months[rate_col].dropna()
            if inflation.empty or rates.empty:
                raise ValueError(f"FRED vintage {cutoff.date()} is missing a macro series")
            inflation_month = inflation.index[-1]
            rate_month = rates.index[-1]
            base_month = inflation_month - pd.DateOffset(years=1)
            base = inflation.get(base_month, np.nan)
            if not np.isfinite(base) or base <= 0:
                raise ValueError(f"FRED vintage {cutoff.date()} lacks its CPI comparison base")
            current_values = np.array([
                latest.at[inflation_month, series[0]],
                latest.at[base_month, series[0]],
                latest.at[rate_month, series[1]],
            ])
            past_values = np.array([inflation.iloc[-1], base, rates.iloc[-1]])
            records.append({
                "date": month,
                "inflation_yoy": past_values[0] / past_values[1] - 1,
                "policy_rate": past_values[2] / 100,
                "vintage_date": cutoff,
                "inflation_month": inflation_month,
                "rate_month": rate_month,
                "current_differences": int((~np.isclose(current_values, past_values, rtol=0, atol=1e-12)).sum()),
            })
        return records

    # The graph endpoint accepts up to 12 series-vintage pairs per call.
    batches = [months[i:i + 6] for i in range(0, len(months), 6)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [row for batch in pool.map(fetch_batch, batches) for row in batch]
    return pd.DataFrame(rows).set_index("date")


def load_inputs(cfg, dates):
    CACHE.mkdir(exist_ok=True)
    start, end = dates["data_start"], dates["end"]
    interval = f"{start:%Y%m%d}_{end:%Y%m%d}"
    prices = {}
    stamps = []
    with TemporaryDirectory(prefix="yahoo_session_", dir=CACHE) as session_cache:
        yf.set_tz_cache_location(session_cache)
        for symbol in cfg["universe"]:
            frame, stamp = cached_frame(
                f"yahoo_adjusted_{symbol}_{interval}.csv", lambda: fetch_prices(symbol, start, end)
            )
            prices[symbol] = frame
            stamps.append(stamp)
    opens = pd.DataFrame({symbol: frame["Open"] for symbol, frame in prices.items()})
    closes = pd.DataFrame({symbol: frame["Close"] for symbol, frame in prices.items()})
    price_values = np.column_stack([opens, closes])
    if opens.index[0] != start or opens.index[-1] != end:
        raise ValueError("Price cache does not cover the requested endpoints")
    if not np.isfinite(price_values).all() or (price_values <= 0).any():
        raise ValueError("All ETFs need a positive open and close on each session")

    macro_cfg = cfg["macro"]
    months = pd.period_range(start, end, freq="M").start_time
    macro, stamp = cached_frame(
        f"fred_vintages_{macro_cfg['inflation_series']}_{macro_cfg['policy_rate_series']}_"
        f"{interval}_lag{macro_cfg['vintage_lag_days']}.csv",
        lambda: fetch_monthly_macro(months, macro_cfg),
    )
    stamps.append(stamp)
    vintages = pd.DatetimeIndex(macro["vintage_date"])
    if not macro.index.equals(months) or (vintages != months - pd.Timedelta(
        days=macro_cfg["vintage_lag_days"]
    )).any():
        raise ValueError("Macro cache has incorrect vintage dates")
    for column in ["inflation_month", "rate_month"]:
        observation_months = pd.DatetimeIndex(macro[column])
        staleness = vintages - observation_months
        if observation_months.hasnans or (observation_months + pd.offsets.MonthEnd(0) > vintages).any() or (
            staleness > pd.Timedelta(days=macro_cfg["max_staleness_days"])
        ).any():
            raise ValueError(f"Premature or stale observation in {column}")
    if not np.isfinite(macro[MACRO_COLUMNS].to_numpy()).all():
        raise ValueError("Missing macro feature values")
    print(f"DATA_FETCHED_AT: {max(stamps).isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close")
    print(f"FRED_VINTAGE_DIFFERENCES: {int(macro['current_differences'].sum())}")
    return opens, closes, macro


def monthly_signal_rows(index):
    periods = index.to_period("M")
    return np.flatnonzero(periods[1:] != periods[:-1]) + 1


def macro_features(macro, dates):
    months = dates.to_period("M").start_time
    rows = macro.loc[months]
    if (pd.DatetimeIndex(rows["vintage_date"]) >= dates).any():
        raise ValueError("Macro vintage is too recent for its signal")
    return rows[MACRO_COLUMNS].to_numpy()


def regularized_covariance(samples, shrinkage):
    covariance = np.atleast_2d(np.cov(samples, rowvar=False, ddof=1))
    diagonal = np.diag(np.diag(covariance))
    return (1 - shrinkage) * covariance + shrinkage * diagonal + 1e-10 * np.eye(len(covariance))


def fit_macro(opens, macro, risky, cfg, calibration_end):
    calibration = opens.loc[:calibration_end]
    lag = cfg["execution"]["signal_lag_sessions"]
    signals = monthly_signal_rows(calibration.index)
    signals = signals[signals + lag < len(calibration)]
    if len(signals) < 25:
        raise ValueError("Macro regression needs at least 24 complete calibration intervals")
    fills = signals + lag
    fill_prices = calibration.iloc[fills]
    interval_returns = np.log(fill_prices / fill_prices.shift()).iloc[1:]
    excess = interval_returns[risky].sub(interval_returns[cfg["cash_proxy"]], axis=0)
    labels = excess.to_numpy() * (SESSIONS_PER_YEAR / np.diff(fills))[:, None]
    features = macro_features(macro, calibration.index[signals[:-1]])
    center = features.mean(axis=0)
    scale = features.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("Macro calibration has a constant feature")
    standardized = (features - center) / scale
    intercept = labels.mean(axis=0)
    model_cfg = cfg["model"]
    ridge = model_cfg["ridge_penalty"] * np.eye(standardized.shape[1])
    slope = np.linalg.solve(standardized.T @ standardized + ridge, standardized.T @ (labels - intercept))
    residuals = labels - intercept - standardized @ slope
    noise = regularized_covariance(residuals, model_cfg["covariance_shrinkage"])
    print(f"MACRO_CALIBRATION: {len(labels)} intervals ending {calibration.index[fills[-1]].date()}")
    return center, scale, intercept, slope, noise


def risky_weights(mean, covariance, cfg):
    penalty = cfg["risk_aversion"] * covariance

    def objective(weights):
        return 0.5 * (weights @ penalty @ weights) - mean @ weights

    def gradient(weights):
        return penalty @ weights - mean

    solution = minimize(
        objective,
        np.zeros(len(mean)),
        jac=gradient,
        method="SLSQP",
        bounds=[(0, cfg["max_risky_weight"])] * len(mean),
        constraints=[{
            "type": "ineq",
            "fun": lambda weights: 1 - weights.sum(),
            "jac": lambda weights: -np.ones_like(weights),
        }],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or solution.x.sum() > 1 + 1e-9:
        raise RuntimeError(f"Allocation optimization failed: {solution.message}")
    weights = np.clip(solution.x, 0, cfg["max_risky_weight"])
    return weights / max(1.0, weights.sum())


def build_targets(closes, macro, fit, risky, cfg, start, lookback, information):
    model_cfg = cfg["model"]
    lag = cfg["execution"]["signal_lag_sessions"]
    cash_proxy = cfg["cash_proxy"]
    daily_logs = np.log(closes / closes.shift())
    excess = daily_logs[risky].sub(daily_logs[cash_proxy], axis=0).to_numpy()
    signals = monthly_signal_rows(closes.index)
    signals = signals[(signals >= lookback) & (signals + lag < len(closes))]
    signals = signals[closes.index[signals + lag] >= start]
    if information == "macro":
        center, scale, intercept, slope, macro_noise = fit
        views = intercept + ((macro_features(macro, closes.index[signals]) - center) / scale) @ slope
    prior_mean = np.full(len(risky), model_cfg["annual_prior_premium"])
    identity = np.eye(len(risky))
    prior_cov = identity * model_cfg["annual_prior_drift_sd"] ** 2
    prior_precision = identity / model_cfg["annual_prior_drift_sd"] ** 2
    horizon = model_cfg["horizon_sessions"] / SESSIONS_PER_YEAR
    precision_budget = np.expm1(2 * model_cfg["annual_attention_capacity"] * horizon)

    weights = pd.DataFrame(0.0, index=closes.index[signals + lag], columns=closes.columns)
    for row, signal_row in enumerate(signals):
        history = excess[signal_row - lookback + 1:signal_row + 1]
        annual_cov = SESSIONS_PER_YEAR * regularized_covariance(
            history, model_cfg["covariance_shrinkage"]
        )
        mean, drift_cov = prior_mean, prior_cov
        if information != "fixed":
            # Sufficient statistics for the static-state Kalman updates over this window.
            price_precision = (lookback / SESSIONS_PER_YEAR) * np.linalg.solve(annual_cov, identity)
            drift_cov = np.linalg.solve(prior_precision + price_precision, identity)
            mean = drift_cov @ (prior_precision @ prior_mean + price_precision @ (
                SESSIONS_PER_YEAR * history.mean(axis=0)
            ))
        if information == "macro":
            # Limit the extra precision in every direction of the price posterior.
            observation_noise = macro_noise + drift_cov / precision_budget
            gain = np.linalg.solve(drift_cov + observation_noise, drift_cov).T
            mean = mean + gain @ (views[row] - mean)
            drift_cov = drift_cov - gain @ drift_cov

        target = risky_weights(mean, annual_cov + horizon * drift_cov, model_cfg)
        fill_date = weights.index[row]
        weights.loc[fill_date, risky] = target
        weights.at[fill_date, cash_proxy] = max(0.0, 1 - target.sum())
    return weights


def rebalance_at_open(open_positions, cash, weights, friction):
    before = open_positions.sum() + cash
    low, high = 0.0, before
    # Solve for the value left after funding the target and its trading friction.
    for _ in range(48):
        candidate = (low + high) / 2
        traded = np.abs(weights * candidate - open_positions).sum()
        if candidate + friction * traded <= before:
            low = candidate
        else:
            high = candidate
    positions = weights * low
    changes = np.abs(positions - open_positions)
    remaining = before - positions.sum() - friction * changes.sum()
    if remaining < -1e-12 * before:
        raise RuntimeError("The rebalance exceeded available cash")
    return positions, max(0.0, remaining), changes.sum() / before, int((changes > 1e-10 * before).sum())


def simulate(opens, closes, targets, start, friction):
    overnight = (opens / closes.shift()).loc[start:]
    intraday = (closes / opens).loc[start:].to_numpy()
    targets = targets.reindex(overnight.index).to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for gap, session, target in zip(overnight.to_numpy(), intraday, targets, strict=True):
        turnover, trades = 0.0, 0
        positions = positions * gap
        if np.isfinite(target).all():
            positions, cash, turnover, trades = rebalance_at_open(positions, cash, target, friction)
        positions = positions * session
        value = positions.sum() + cash
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily, cash_returns):
    returns = daily["return"].to_numpy()
    excess = returns - cash_returns.loc[daily.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    cash_relative_vol = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(scale * volatility),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / cash_relative_vol) if cash_relative_vol > 0 else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily["turnover"].sum()),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, cash_returns, split):
    return {
        "is": metrics(daily.loc[:split], cash_returns),
        "oos": metrics(daily.loc[daily.index > split], cash_returns),
        "full": metrics(daily, cash_returns),
    }


def validate_config(cfg, dates):
    if not dates["data_start"] < dates["calibration_end"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Require chronological presample, IS and OOS dates")
    if len(set(cfg["universe"])) != len(cfg["universe"]) or not {
        cfg["cash_proxy"], cfg["benchmark"]
    }.issubset(cfg["universe"]) or len(cfg["universe"]) < 2:
        raise ValueError("The unique ETF universe must include the benchmark and cash proxy")
    execution = cfg["execution"]
    if execution["signal_lag_sessions"] < 1 or cfg["macro"]["vintage_lag_days"] < 1:
        raise ValueError("Execution and macro data both require a positive lag")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Execution frictions must be nonnegative")
    model_cfg = cfg["model"]
    lookbacks = [model_cfg["lookback_sessions"], *cfg["robustness"]["nearby_lookbacks"]]
    if min(lookbacks) < 2 or len(set(lookbacks)) != len(lookbacks):
        raise ValueError("Lookbacks must contain at least two sessions and be distinct")
    if min(model_cfg[key] for key in (
        "horizon_sessions", "annual_prior_drift_sd", "annual_attention_capacity", "ridge_penalty", "risk_aversion"
    )) <= 0 or not 0 < model_cfg["max_risky_weight"] <= 1 or not 0 <= model_cfg["covariance_shrinkage"] <= 1:
        raise ValueError("Invalid posterior or allocation parameters")


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as config_file:
        cfg = yaml.safe_load(config_file)
    dates = {key: pd.Timestamp(value) for key, value in cfg["dates"].items()}
    validate_config(cfg, dates)
    opens, closes, macro = load_inputs(cfg, dates)
    start, split = dates["start"], dates["is_end"]
    if start not in closes.index or len(closes.loc[start:split]) < 2 or len(closes.loc[closes.index > split]) < 2:
        raise ValueError("Both scoring intervals require at least two sessions")
    cash_proxy = cfg["cash_proxy"]
    risky = [symbol for symbol in cfg["universe"] if symbol != cash_proxy]
    cash_returns = closes[cash_proxy].pct_change().loc[start:].copy()
    cash_returns.loc[start] = closes.at[start, cash_proxy] / opens.at[start, cash_proxy] - 1
    fit = fit_macro(opens, macro, risky, cfg, dates["calibration_end"])
    friction = (cfg["execution"]["cost_bps"] + cfg["execution"]["slippage_bps"]) / 10000
    lookback = cfg["model"]["lookback_sessions"]
    stress_multiplier = cfg["robustness"]["cost_multiplier"]
    if stress_multiplier <= 1 or friction * stress_multiplier >= 1:
        raise ValueError("Friction stress must raise costs and stay below full trade value")

    print("ROBUSTNESS (IS only)")
    variants = [(f"lookback_{days}", days, "macro", friction) for days in cfg["robustness"]["nearby_lookbacks"]]
    variants.extend([
        ("price_only", lookback, "price", friction),
        ("fixed_belief", lookback, "fixed", friction),
        ("higher_friction", lookback, "macro", stress_multiplier * friction),
    ])
    is_closes, is_opens, is_macro = closes.loc[:split], opens.loc[:split], macro.loc[:split]
    trials = 0
    for label, days, information, fees in variants:
        targets = build_targets(is_closes, is_macro, fit, risky, cfg, start, days, information)
        sample = simulate(is_opens, is_closes, targets, start, fees)
        trials += 1
        print(f"  {label}: {json.dumps(metrics(sample, cash_returns.loc[:split]), allow_nan=False)}")

    targets = build_targets(closes, macro, fit, risky, cfg, start, lookback, "macro")
    daily = simulate(opens, closes, targets, start, friction)
    trials += 1
    benchmark_targets = pd.DataFrame(0.0, index=[start], columns=closes.columns)
    benchmark_targets.at[start, cfg["benchmark"]] = 1.0
    benchmark = simulate(opens, closes, benchmark_targets, start, friction)
    periods = period_metrics(daily, cash_returns, split)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected fills in both IS and OOS")
    results = {
        "strategy": cfg["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        **periods,
        "benchmark": {
            "name": f"{cfg['benchmark']} buy and hold",
            **period_metrics(benchmark, cash_returns, split),
        },
    }
    print("LOOK_AHEAD_CHECK: lagged open sizing; archived FRED cutoffs; adjusted price ratios; frozen presample fit and IS-only variants")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(results['benchmark'], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

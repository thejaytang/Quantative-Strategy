"""C221-inspired industry allocation on public data.

Paper: Alejandro Rodriguez Dominguez (2026), https://arxiv.org/abs/2610.00147
https://arxiv.org/html/2610.00147v2
https://arxiv.org/src/2610.00147v2
Related implementations consulted for this independent implementation:
PyPortfolioOpt (MIT), https://github.com/PyPortfolio/PyPortfolioOpt
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
Cvxportfolio (GPL-3.0-or-later), https://github.com/cvxgrp/cvxportfolio
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py
https://pypi.org/project/cvxportfolio/
Other examples reviewed:
https://notebook.community/quantopian/research_public/notebooks/lectures/Factor_Based_Risk_Management/notebook
https://github.com/QuantConnect/HandsOnAITradingBook/blob/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py
"""

from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv"
SESSIONS_PER_YEAR = 252


def cached_frame(label, inputs, fetch):
    key = sha256(json.dumps(inputs).encode()).hexdigest()[:16]
    path = CACHE / f"{label}_{key}.csv"
    if not path.exists():
        data = fetch()
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(f"# {fetched_at}\n")
                data.to_csv(temporary, index_label="date")
                temporary.flush()
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)
    with path.open() as cached:
        fetched_at = cached.readline().removeprefix("# ").strip()
        datetime.fromisoformat(fetched_at)
        data = pd.read_csv(cached, index_col="date", parse_dates=True)
    return data, fetched_at


def market_data(symbols, start, end):
    def fetch():
        with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as session_dir:
            yf.set_tz_cache_location(session_dir)
            raw = yf.download(
                symbols, start=start, end=end + pd.Timedelta(days=1), auto_adjust=True,
                actions=False, repair=False, progress=False, threads=4, timeout=15, multi_level_index=True,
            )
        result = pd.concat(
            {field: raw[field].reindex(columns=symbols) for field in ("Open", "Close")}, axis=1
        )
        result.columns = [f"{field}:{symbol}" for field, symbol in result.columns]
        result.index = result.index.tz_localize(None).normalize()
        validate_prices(result, end)
        return result

    data, fetched_at = cached_frame("yahoo_adjusted", [1, symbols, str(start), str(end)], fetch)
    validate_prices(data, end)
    return data, fetched_at


def validate_prices(data, end):
    if (data.empty or not data.index.is_unique or not data.index.is_monotonic_increasing
            or not 0 <= (end - data.index[-1]).days <= 4):
        raise ValueError("Yahoo returned an incomplete or unordered daily calendar")
    invalid = ~np.isfinite(data) | (data <= 0)
    if invalid.any().any():
        columns = data.columns[invalid.any()].tolist()
        raise ValueError(f"Incomplete Yahoo Open/Close history for {columns}")


def fred_data(series, start, end, max_age):
    start = start.to_period("M").start_time - pd.Timedelta(days=max_age)

    def fetch():
        params = urlencode({"id": series, "cosd": str(start.date()), "coed": str(end.date())})
        with urlopen(f"{FRED}?{params}", timeout=30) as response:
            frame = pd.read_csv(BytesIO(response.read()), index_col=0, parse_dates=True)
        frame[series] = pd.to_numeric(frame[series], errors="raise")
        if not frame[series].notna().any() or not frame.index.is_unique:
            raise ValueError(f"Incomplete FRED history for {series}")
        return frame[[series]].sort_index()

    return cached_frame("fred_daily", [series, str(start), str(end)], fetch)


def released_spread(index, observations, embargo, max_age, audit):
    month_starts = index.to_period("M").to_timestamp()
    audit_months = pd.date_range(audit["first_month"], audit["last_month"], freq="MS")
    if not month_starts.isin(audit_months).all():
        raise ValueError("Requested history extends outside the audited FRED months")
    cutoffs = audit_months - pd.Timedelta(days=embargo)
    published = observations.dropna()
    locations = published.index.searchsorted(cutoffs, side="right") - 1
    if (locations < 0).any():
        raise ValueError("FRED history does not cover the monthly anchors")
    observed_on = published.index[locations]
    ages = (audit_months - observed_on).days
    if not ((ages >= embargo) & (ages <= max_age)).all():
        raise ValueError("FRED anchor is outside the configured release and staleness limits")
    anchors = pd.DataFrame({"observed_on": observed_on, "spread": published.to_numpy()[locations]},
                           index=audit_months)
    canonical = anchors.to_csv(index_label="month", float_format="%.12g",
                               date_format="%Y-%m-%d", lineterminator="\n")
    if sha256(canonical.encode()).hexdigest() != audit["anchors_sha256"]:
        raise ValueError("FRED monthly anchors differ from the snapshot matched to prior-day ALFRED vintages")
    return anchors["spread"].reindex(month_starts).set_axis(index)


def regression(drivers, returns):
    design = np.column_stack((np.ones(len(returns)), drivers))
    coefficients, _, rank, _ = np.linalg.lstsq(design, returns, rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Regressors are rank deficient")
    return coefficients[0], coefficients[1:], returns - design @ coefficients


def screening_defect(drivers, returns):
    _, _, residuals = regression(drivers, returns)
    correlations = np.corrcoef(residuals, rowvar=False)
    upper = np.triu_indices_from(correlations, k=1)
    return float(np.max(np.abs(correlations[upper])))


def select_drivers(drivers, returns, model):
    remaining = list(range(drivers.shape[1]))
    selected = []
    initial = defect = screening_defect(drivers[:, selected], returns)
    tolerance = model["residual_correlation_tolerance"]
    while defect > tolerance and len(selected) < model["max_drivers"]:
        next_defect, candidate = min(
            (screening_defect(drivers[:, [*selected, column]], returns), column)
            for column in remaining
        )
        if next_defect >= defect:
            break
        defect = next_defect
        selected.append(candidate)
        remaining.remove(candidate)
    return selected, initial, defect


def conditional_factor_moments(drivers, prior_states, current_state, model):
    centers = prior_states.mean(axis=0)
    scales = prior_states.std(axis=0)
    scales = np.where(scales > 1e-10, scales, 1.0)
    features = (prior_states - centers) / scales
    norm = len(features)
    mean = drivers.mean(axis=0)
    slopes = np.linalg.solve(
        features.T @ features + norm * model["forecast_ridge"] * np.eye(features.shape[1]),
        features.T @ (drivers - mean),
    )
    forecast = mean + np.clip((current_state - centers) / scales, -3.0, 3.0) @ slopes
    errors = drivers - mean - features @ slopes
    decay = np.exp2(-np.arange(norm - 1, -1, -1) / model["factor_half_life_sessions"])
    decay /= decay.sum()
    errors -= decay @ errors
    covariance = (errors.T * decay) @ errors / (1.0 - decay @ decay)
    return forecast, covariance


def efficient_weights(expected, covariance, model):
    count = len(expected)
    target = np.full(count, 1.0 / count)
    penalty = model["risk_aversion"] * covariance * SESSIONS_PER_YEAR
    expected = (expected - expected.mean()) * model["mean_forecast_weight"] * SESSIONS_PER_YEAR
    cap = model["max_weight"]
    result = minimize(
        lambda weights: (0.5 * weights @ penalty @ weights - expected @ weights,
                         penalty @ weights - expected),
        target, jac=True, method="SLSQP", bounds=[(0.0, cap)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda _: np.ones(count)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if (not result.success or not np.isfinite(result.x).all()
            or abs(result.x.sum() - 1.0) > 1e-8
            or result.x.min() < -1e-8 or result.x.max() > cap + 1e-8):
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, cap)
    return weights / weights.sum()


def make_targets(returns, driver_returns, states, fills, model, lag, diagonal=False):
    targets = {}
    diagnostics = []
    for fill in fills:
        signal_day = fill - lag
        estimation_end = signal_day + 1
        estimation_start = estimation_end - model["estimation_sessions"]
        screening_end = estimation_start - model["block_gap_sessions"]
        screening_start = screening_end - model["screening_sessions"]
        if not 1 <= screening_start < screening_end < estimation_start < estimation_end <= fill:
            raise ValueError("Insufficient warm-up or invalid separation of signal and fit blocks")
        screening = slice(screening_start, screening_end)
        estimation = slice(estimation_start, estimation_end)
        selected, initial, defect = select_drivers(
            driver_returns[screening], returns[screening], model
        )
        exposures_data = driver_returns[estimation][:, selected]
        baseline_mean, exposures, residuals = regression(exposures_data, returns[estimation])
        residual_cov = residuals.T @ residuals / (len(residuals) - 1 - len(selected))
        factor_mean, factor_cov = conditional_factor_moments(
            exposures_data, states[estimation_start - 1:estimation_end - 1], states[signal_day], model
        )
        explained_cov = exposures.T @ factor_cov @ exposures
        full_cov = explained_cov + residual_cov
        diagonal_cov = explained_cov + np.diag(np.diag(residual_cov))
        expected = baseline_mean + factor_mean @ exposures
        weights = efficient_weights(expected, diagonal_cov if diagonal else full_cov, model)
        targets[fill] = weights
        variance_ratio = (weights @ full_cov @ weights) / (weights @ diagonal_cov @ weights)
        diagnostics.append((initial, defect, variance_ratio, len(selected)))
    return targets, np.array(diagnostics)


def rebalance(positions, cash, opening, weights, fee):
    current = positions * opening
    open_value = cash + current.sum()
    current_fraction = current / open_value

    def spending(invested):
        return invested + fee * np.abs(invested * weights - current_fraction).sum()

    invested = brentq(lambda fraction: spending(fraction) - 1.0, 0.0, 1.0, xtol=1e-14)
    # The tiny buffer covers numerical error in the root and cash subtraction.
    invested -= 2e-14
    target = invested * weights * open_value
    traded = np.abs(target - current)
    cash_after = open_value - target.sum() - fee * traded.sum()
    if not np.isfinite(cash_after) or cash_after < 0.0:
        raise RuntimeError("Rebalance exceeded available cash")
    return target / opening, cash_after, traded / open_value


def simulate(opening, closing, dates, lo, hi, targets, fee):
    positions = np.zeros(closing.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for day in range(lo, hi):
        turnover = 0.0
        trades = 0
        if day in targets:
            positions, cash, traded = rebalance(positions, cash, opening[day], targets[day], fee)
            turnover = traded.sum()
            trades = np.count_nonzero(traded > 1e-8)
        value = cash + positions @ closing[day]
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=dates[lo:hi], columns=["return", "turnover", "trades"])


def metrics(daily_results, bil_returns):
    returns = daily_results["return"]
    excess = returns - bil_returns.loc[returns.index]
    growth = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer),
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def print_json(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    with (ROOT / "config.yaml").open() as source:
        config = yaml.safe_load(source)
    history_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("history_start", "start", "is_end", "end")
    )
    model, execution, robustness = (config[key] for key in ("model", "execution", "robustness"))
    universe = config["universe"]
    driver_config = config["drivers"]
    drivers = driver_config["market"]
    bil = config["risk_free"]
    lag = execution["signal_lag_sessions"]
    fee = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    symbols = [*universe, *drivers, bil]
    series = driver_config["fred_series"]
    embargo = driver_config["fred_embargo_calendar_days"]
    max_age = driver_config["fred_max_age_calendar_days"]
    audit = driver_config["fred_audit"]
    if (not history_start < start <= is_end < end or lag < 1
            or embargo < 14 or max_age < embargo or len(set(symbols)) != len(symbols)
            or not 1 <= model["max_drivers"] <= len(drivers) or bil != "BIL"
            or len(universe) < 2 or not 1 / len(universe) <= model["max_weight"] <= 1
            or model["forecast_ridge"] <= 0 or model["factor_half_life_sessions"] <= 0
            or model["volatility_sessions"] < 2 or model["risk_aversion"] <= 0
            or model["block_gap_sessions"] < 1 or not 0 <= model["mean_forecast_weight"] <= 1
            or min(model["screening_sessions"], model["estimation_sessions"],
                   *robustness["estimation_sessions"]) <= model["max_drivers"] + 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0
            or not 1 < robustness["cost_multiplier"] or fee * robustness["cost_multiplier"] >= 1):
        raise ValueError("Invalid strategy configuration")

    CACHE.mkdir(exist_ok=True)
    data, prices_fetched = market_data(symbols, history_start, end)
    fred, fred_fetched = fred_data(
        series, pd.Timestamp(audit["first_month"]),
        pd.Timestamp(audit["last_month"]) + pd.offsets.MonthEnd(), max_age,
    )
    print(f"DATA_FETCHED_AT: {max(prices_fetched, fred_fetched)}")
    print_json("DATA_SNAPSHOTS", {"yfinance": prices_fetched, "FRED": fred_fetched})
    print("PRICE_ADJUSTMENT: yfinance auto_adjust split/distribution-adjusted total-return Open and Close")

    dates = data.index
    opening = data[[f"Open:{symbol}" for symbol in universe]].to_numpy()
    closing = data[[f"Close:{symbol}" for symbol in universe]].to_numpy()
    close = data[[f"Close:{symbol}" for symbol in symbols]].copy()
    close.columns = symbols
    returns = close.pct_change(fill_method=None)
    spread = released_spread(dates, fred[series], embargo, max_age, audit)
    market_vol = returns[driver_config["market_volatility"]].rolling(model["volatility_sessions"]).std()
    states = np.column_stack((spread, np.log(market_vol)))
    month_open = np.flatnonzero(~dates.to_period("M").duplicated())
    eligible = month_open[dates[month_open] >= start]
    if not eligible.size:
        raise ValueError("No monthly entries in the evaluation period")
    lo = eligible[0]
    split = dates.searchsorted(is_end, side="right")
    if not lo + 1 < split < len(dates) - 1:
        raise ValueError("Both evaluation periods require at least two sessions")
    is_fills = eligible[eligible < split]
    asset_returns = returns[universe].to_numpy()
    driver_returns = returns[drivers].to_numpy()
    bil_returns = returns[bil].copy()
    bil_returns.iloc[lo] = close[bil].iloc[lo] / data[f"Open:{bil}"].iloc[lo] - 1.0

    # Freeze the official settings. The alternatives run only with the IS prefix.
    trials = 0
    print("ROBUSTNESS: IS only")
    default_is_targets, _ = make_targets(
        asset_returns[:split], driver_returns[:split], states[:split], is_fills, model, lag
    )
    trials += 1
    cases = [("default", default_is_targets, fee)]
    for window in robustness["estimation_sessions"]:
        variant = dict(model, estimation_sessions=window)
        targets, _ = make_targets(
            asset_returns[:split], driver_returns[:split], states[:split], is_fills, variant, lag
        )
        trials += 1
        cases.append((f"estimation_sessions_{window}", targets, fee))
    diagonal_targets, _ = make_targets(
        asset_returns[:split], driver_returns[:split], states[:split], is_fills, model, lag, diagonal=True
    )
    trials += 2
    cases.extend([
        ("diagonal_residual", diagonal_targets, fee),
        ("higher_cost_and_slippage", default_is_targets, fee * robustness["cost_multiplier"]),
    ])
    default_is = None
    for label, targets, variant_fee in cases:
        daily_results = simulate(opening[:split], closing[:split], dates[:split], lo, split, targets, variant_fee)
        summary = metrics(daily_results, bil_returns.iloc[:split])
        print_json(f"ROBUSTNESS {label}", summary)
        if label == "default":
            default_is = summary

    official_targets, diagnostics = make_targets(asset_returns, driver_returns, states, eligible, model, lag)
    official = simulate(opening, closing, dates, lo, len(dates), official_targets, fee)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    reference = simulate(
        opening, closing, dates, lo, len(dates), dict.fromkeys(eligible, equal_weights), fee
    )
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[lo].date()), "end": str(dates[-1].date())},
    }
    for label, rows in (("is", slice(0, split - lo)), ("oos", slice(split - lo, None)), ("full", slice(None))):
        result[label] = metrics(official.iloc[rows], bil_returns)
        benchmark = metrics(reference.iloc[rows], bil_returns)
        print_json(f"{label.upper()} STRATEGY", result[label])
        print_json(f"{label.upper()} BENCHMARK ({config['benchmark']})", benchmark)
    result["benchmark"] = benchmark
    if result["is"] != default_is or min(result["is"]["n_trades"], result["oos"]["n_trades"]) < 1:
        raise RuntimeError("IS prefix changed or an official period contained no trades")

    before, after, variance_ratio, driver_count = diagnostics.T
    print_json("SCREENING_DIAGNOSTICS", {
        "median_max_correlation_before": float(np.median(before)),
        "median_max_correlation_after": float(np.median(after)),
        "fraction_below_declared_tolerance": float((after <= model["residual_correlation_tolerance"]).mean()),
        "median_selected_drivers": float(np.median(driver_count)),
        "median_full_to_diagonal_variance": float(np.median(variance_ratio)),
    })
    print_json("LOOK_AHEAD_CHECK", {
        "signal_lag": f"{lag} session(s) from signal close to fill open, with sizing at the open",
        "publication_lag": "embargoed monthly FRED anchors matched to prior-day vintages by checksum",
        "splits_and_distributions": "adjusted price ratios and fractional positions in adjusted units",
        "is_oos": "disjoint trailing screening and estimation blocks, identical IS prefix, IS-only variants",
    })
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测 · 待审")
    print_json("RESULTS_JSON", result)


def time_limit(_signal, _frame):
    raise TimeoutError("Backtest exceeded its 12-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(720)
    main()

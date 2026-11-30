"""C583 volatility-state allocation with ETF prices and historical refits.

Paper: Dynamic Investment Strategies Through Market Classification and Volatility:
A Machine Learning Approach, Jinhui Li, Wenjia Xie, Luis Seco (2025).
https://arxiv.org/abs/2504.02841
https://arxiv.org/html/2504.02841v1 (arXiv perpetual non-exclusive license)

Related research, read for comparison. No source code copied.
Macro-Regime Tactical Asset Allocation (MIT):
https://github.com/tejaspandya9598/macro-regime-allocation
https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/src/macro_regime/backtest/engine.py
https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/src/macro_regime/regimes/transitions.py
Riskfolio-Lib and its risk parity tutorial (BSD-3-Clause):
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%209%20-%20Risk%20Parity%20Portfolio%20Optimization.ipynb

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252
REQUIRED_FIELDS = ("Open", "Close", "Dividends", "Stock Splits")


# --- DATA FETCH (network) ---
def fetch_prices(symbols, first_date, last_date):
    cache_dir = Path("data_cache")
    request = json.dumps(["yahoo_daily_v1", first_date, last_date, symbols])
    cache_key = hashlib.sha256(request.encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_{cache_key}.csv"
    header_prefix = b"# fetched_at="

    if cache_path.is_file():
        with cache_path.open("rb") as snapshot:
            header = snapshot.readline()
            if not header.startswith(header_prefix):
                raise ValueError(f"Missing timestamp in {cache_path}")
            fetched_at = header[len(header_prefix):].decode("ascii").strip()
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(snapshot, header=[0, 1], index_col=0,
                              parse_dates=True, float_precision="round_trip")
        return raw, fetched_at

    import yfinance as yf

    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(last_date) + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=cache_dir) as library_cache:
        yf.set_tz_cache_location(library_cache)
        try:
            raw = yf.download(
                symbols, start=first_date, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, multi_level_index=True, progress=False,
                threads=False, timeout=10,
            )
        finally:
            yf.set_tz_cache_location(str(cache_dir))

    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, symbols])
    if raw is None or raw.empty or not required.isin(raw.columns).all():
        raise RuntimeError("Yahoo Finance returned an incomplete price/action table")
    if raw.loc[:, required].isna().any().any():
        raise RuntimeError("Yahoo Finance returned missing prices or actions")
    if raw.index[0] != pd.Timestamp(first_date) or raw.index[-1] != pd.Timestamp(last_date):
        raise RuntimeError("Yahoo Finance returned incomplete date coverage")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # yfinance exposes a DataFrame. Preserve its complete CSV serialization.
    csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, delete=False) as snapshot:
        temporary_path = Path(snapshot.name)
        try:
            snapshot.write(header_prefix + fetched_at.encode("ascii") + b"\n")
            snapshot.write(csv_bytes)
            snapshot.close()
            temporary_path.replace(cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, symbols, first_date, last_date):
    if (not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique
            or not raw.index.is_monotonic_increasing or raw.empty):
        raise ValueError("Expected unique, ascending daily session dates")
    if raw.index[0] != pd.Timestamp(first_date) or raw.index[-1] != pd.Timestamp(last_date):
        raise ValueError("Expected complete endpoint session coverage")

    opening = raw["Open"].loc[:, symbols]
    closing = raw["Close"].loc[:, symbols]
    splits = raw["Stock Splits"].loc[:, symbols]
    distributions = raw["Dividends"].loc[:, symbols].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)

    for frame in (opening, closing, splits, distributions):
        if not np.isfinite(frame.to_numpy()).all() or (frame < 0).any().any():
            raise ValueError("Expected finite nonnegative Yahoo prices and actions")
    if (opening == 0).any().any() or (closing == 0).any().any():
        raise ValueError("Expected positive opening and closing prices")
    # A per-symbol constant merely changes the units of fractional positions.
    anchor = opening.iloc[0]
    return opening / anchor, closing / anchor, distributions / anchor


def minimum_variance(covariance):
    n = len(covariance)
    scale = np.trace(covariance) / n
    matrix = covariance / scale
    initial = np.full(n, 1.0 / n)
    solved = minimize(
        lambda w: float(w @ matrix @ w), initial, jac=lambda w: 2 * (matrix @ w),
        method="SLSQP", bounds=[(0.0, 1.0)] * n,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not solved.success:
        raise RuntimeError(f"Minimum variance optimization failed: {solved.message}")
    weights = np.maximum(solved.x, 0.0)
    return weights / weights.sum()


def allocation_methods(returns, shrinkage):
    n = returns.shape[1]
    equal = np.full(n, 1.0 / n)
    sample_cov = np.cov(returns, rowvar=False)
    diagonal = np.diag(sample_cov)
    if (diagonal <= 0).any():
        raise ValueError("Every asset needs positive estimated variance")
    covariance = (1.0 - shrinkage) * sample_cov + shrinkage * np.diag(diagonal)
    sigma = np.sqrt(diagonal)
    min_var = minimum_variance(covariance)

    # In volatility-scaled coordinates, maximum diversification minimizes
    # variance under a unit-sum constraint, with the correlation as the matrix.
    correlation = covariance / np.outer(sigma, sigma)
    max_div = minimum_variance(correlation) / sigma
    max_div /= max_div.sum()

    # The positive risk-budget solution has x_i * (Rx)_i = 1 in correlation
    # coordinates. Convert to asset weights and normalize only after solving.
    def risk_budget(x):
        product = correlation @ x
        return 0.5 * float(x @ product) - np.log(x).sum(), product - 1.0 / x

    solved = minimize(risk_budget, np.ones(n), jac=True, method="L-BFGS-B",
                      bounds=[(1e-8, None)] * n, options={"gtol": 1e-9, "ftol": 1e-14})
    if not solved.success or np.max(np.abs(solved.x * (correlation @ solved.x) - 1.0)) > 1e-5:
        raise RuntimeError(f"Equal risk contribution optimization failed: {solved.message}")
    erc = solved.x / sigma
    erc /= erc.sum()
    return np.stack([equal, min_var, max_div, erc])


def fit_regimes(volatility, returns, opening, distributions, model, lag):
    state_count = model["states"]
    clusters = KMeans(n_clusters=state_count, random_state=model["seed"],
                      n_init=model["kmeans_initializations"])
    clusters.fit(volatility[:, None])
    centers = np.sort(clusters.cluster_centers_[:, 0])
    historical_states = np.abs(volatility[:, None] - centers).argmin(axis=1)

    counts = np.full((state_count, state_count), model["prior_per_transition"], dtype=float)
    np.add.at(counts, (historical_states[:-1], historical_states[1:]), 1.0)
    posterior = counts / counts.sum(axis=1, keepdims=True)

    methods = allocation_methods(returns, model["diagonal_shrinkage"])
    # Outcome k uses open(k) through open(k+1), indexed by close-state(k).
    # The supplied window ends today, so its final state has no outcome yet.
    realized = (opening[1:] + distributions[1:]) / opening[:-1] - 1.0
    log_returns = np.log1p(realized @ methods.T)
    score_states = historical_states[:-1]
    state_sizes = np.bincount(score_states, minlength=state_count)
    scores = np.zeros((state_count, len(methods)))
    np.add.at(scores, score_states, log_returns)
    winners = scores.argmax(axis=1)
    winners[state_sizes < model["min_state_scores"]] = 0

    state_weights = np.linalg.matrix_power(posterior, lag) @ methods[winners]
    return centers, state_weights


def market_targets(opening, closing, distributions, settings):
    model = settings["model"]
    lag = settings["lag_sessions"]
    dates = closing.index
    first_signal = dates.get_loc(pd.Timestamp(settings["evaluation_start"])) - lag
    training_window = model["training_sessions"]
    vol_window = model["volatility_sessions"]
    if first_signal < training_window + vol_window - 1:
        raise ValueError("Insufficient history to fit the first signal")

    daily_returns = (closing + distributions) / closing.shift(1) - 1.0
    volatility = daily_returns.mean(axis=1).rolling(vol_window).std().to_numpy()
    returns = daily_returns.to_numpy()
    opening_values, payouts = opening.to_numpy(), distributions.to_numpy()
    targets = np.full(closing.shape, np.nan)
    previous_target = None
    for signal_day in range(first_signal, len(dates) - lag):
        if signal_day == first_signal or dates[signal_day].month != dates[signal_day - 1].month:
            history = slice(signal_day - training_window + 1, signal_day + 1)
            centers, weights = fit_regimes(
                volatility[history], returns[history], opening_values[history],
                payouts[history], model, lag,
            )
        state = np.abs(centers - volatility[signal_day]).argmin()
        target = weights[state]
        if not np.array_equal(target, previous_target):
            targets[signal_day + lag] = target
            previous_target = target
    return pd.DataFrame(targets, index=dates, columns=closing.columns)


def fill_open(positions, cash, prices, target, commission, slippage):
    open_value = positions * prices
    total_value = open_value.sum() + cash
    difference = target * total_value - open_value
    tolerance = total_value * 1e-12
    difference[np.abs(difference) <= tolerance] = 0.0
    sells = np.minimum(np.maximum(-difference, 0.0), open_value)
    cash += sells.sum() * (1.0 - slippage) * (1.0 - commission)
    buys = np.maximum(difference, 0.0)
    buy_multiplier = (1.0 + slippage) * (1.0 + commission)
    requested = buys.sum() * buy_multiplier
    spent = min(requested, cash)
    if requested > 0.0:
        buys *= spent / requested
    cash -= spent
    positions = (open_value - sells + buys) / prices
    turnover = (sells.sum() + buys.sum()) / total_value
    n_trades = np.count_nonzero(sells > 0.0) + np.count_nonzero(buys > 0.0)
    return positions, cash, turnover, n_trades


def simulate(opening, closing, distributions, targets, settings):
    commission = settings["commission_bps"] / 10_000.0
    slippage = settings["slippage_bps"] / 10_000.0
    if not 0 <= commission < 1 or not 0 <= slippage < 1:
        raise ValueError("Expected both frictions between zero and 10,000 bps")

    dates = targets.index
    prices_open = opening.loc[dates].to_numpy()
    prices_close = closing.loc[dates].to_numpy()
    payouts = distributions.loc[dates].to_numpy()
    positions = np.zeros(opening.shape[1])
    cash = previous_value = 1.0
    records = []
    for day, target in enumerate(targets.to_numpy()):
        distribution = float(positions @ payouts[day])  # Ex-date entitlement at prior close.
        turnover, n_trades = 0.0, 0
        if np.isfinite(target).all():
            if (target < 0).any() or not np.isclose(target.sum(), 1.0):
                raise ValueError("Expected fully invested, long-only targets")
            positions, cash, turnover, n_trades = fill_open(
                positions, cash, prices_open[day], target, commission, slippage,
            )
        cash += distribution
        close_value = float(positions @ prices_close[day] + cash)
        records.append((close_value / previous_value - 1.0, turnover, n_trades, cash))
        previous_value = close_value
    return pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades", "cash"])


def summarize(daily_results, reference):
    returns = daily_results["return"].to_numpy()
    excess = returns - reference.loc[daily_results.index].to_numpy()
    growth = np.cumprod(1 + returns)
    previous_peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    year_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * year_scale),
        "sharpe": float(returns.mean() / volatility * year_scale) if volatility > 0 else None,
        "sharpe_excess": (float(excess.mean() / excess_volatility * year_scale)
                          if excess_volatility > 0 else None),
        "max_drawdown": float((growth / previous_peaks - 1.0).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def robustness_cases(settings):
    for parameter in ("volatility_sessions", "states"):
        for value in settings["robustness"][parameter]:
            model = {**settings["model"], parameter: value}
            yield f"{parameter}={value}", {**settings, "model": model}
    multiplier = settings["robustness"]["friction_multiplier"]
    yield f"frictions_x{multiplier:g}", {
        **settings, "commission_bps": settings["commission_bps"] * multiplier,
        "slippage_bps": settings["slippage_bps"] * multiplier,
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    tickers = settings["universe"]
    risk_free = settings["risk_free"]
    symbols = [*tickers, risk_free]
    first = settings["evaluation_start"]
    split = pd.Timestamp(settings["oos_start"])
    model = settings["model"]
    if (len(tickers) < 2 or len(set(symbols)) != len(symbols) or settings["lag_sessions"] < 1
            or not 0 < model["diagonal_shrinkage"] <= 1 or model["prior_per_transition"] <= 0):
        raise ValueError("Expected distinct symbols, positive lag and valid model settings")
    raw, fetched_at = fetch_prices(symbols, settings["data_start"], settings["end"])
    opening_all, closing_all, payouts_all = prepare_market(
        raw, symbols, settings["data_start"], settings["end"],
    )
    if split not in closing_all.index or not pd.Timestamp(first) < split < closing_all.index[-1]:
        raise ValueError("Expected the OOS split to be an interior evaluation session")

    reference = ((closing_all[risk_free] + payouts_all[risk_free])
                 / closing_all[risk_free].shift(1) - 1.0).loc[first:].copy()
    reference.iloc[0] = closing_all.at[reference.index[0], risk_free] / opening_all.at[
        reference.index[0], risk_free] - 1.0
    opening, closing, payouts = (frame.loc[:, tickers] for frame in (
        opening_all, closing_all, payouts_all,
    ))
    market = (opening, closing, payouts)
    market_is = tuple(frame.loc[frame.index < split] for frame in market)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted Open/Close, "
          "explicit ex-date cash distributions", flush=True)
    print("ROBUSTNESS (IS only):", flush=True)

    with threadpool_limits(limits=1):
        targets_is = market_targets(*market_is, settings).loc[first:]
        daily_is = simulate(*market_is, targets_is, settings)
        print(f"  default: {json.dumps(summarize(daily_is, reference), allow_nan=False)}", flush=True)
        combos = 1
        for label, case in robustness_cases(settings):
            trial_targets = market_targets(*market_is, case).loc[first:]
            trial = simulate(*market_is, trial_targets, case)
            print(f"  {label}: {json.dumps(summarize(trial, reference), allow_nan=False)}", flush=True)
            combos += 1
        targets = market_targets(*market, settings).loc[first:]

    daily_results = simulate(*market, targets, settings)
    is_mask = targets.index < split
    pd.testing.assert_frame_equal(targets_is, targets.loc[is_mask], check_exact=True)
    pd.testing.assert_frame_equal(daily_is, daily_results.loc[is_mask], check_exact=True)
    if (daily_results["cash"] < 0).any() or not daily_results.loc[~is_mask, "n_trades"].any():
        raise RuntimeError("Expected nonnegative cash and OOS fills")

    benchmark_targets = pd.DataFrame(np.nan, index=targets.index, columns=tickers)
    month_starts = ~targets.index.to_period("M").duplicated()
    benchmark_targets.loc[month_starts] = 1.0 / len(tickers)
    benchmark = simulate(*market, benchmark_targets, settings)

    results = {
        "strategy": settings["strategy"],
        "data_range": [targets.index[0].date().isoformat(), targets.index[-1].date().isoformat()],
        "is": summarize(daily_is, reference),
        "oos": summarize(daily_results.loc[~is_mask], reference),
        "full": summarize(daily_results, reference),
        "benchmark": summarize(benchmark, reference),
    }
    print(f"PARAM_COMBOS_TRIED: {combos}")
    print("LOOK_AHEAD_CHECK: IS targets and results match the full-run IS prefix; "
          "close signals are lagged, dividends are recognized at ex-date close, "
          "and split-adjusted opening prices determine fills")
    print("BENCHMARK_METHOD: same-universe monthly equal weight")
    for key in ("is", "oos", "full", "benchmark"):
        print(f"{key.upper()}: {json.dumps(results[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

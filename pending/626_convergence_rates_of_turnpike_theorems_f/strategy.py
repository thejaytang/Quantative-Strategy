"""C214 research backtest for monthly cross-asset allocation.

Paper: Hiroki Yamamichi (2025), https://arxiv.org/abs/2512.00346
VAR and portfolio-control references (ideas only, no copied source):
https://github.com/adilfaisal01/portfolio-optimization (AGPL-3.0)
https://www.statsmodels.org/stable/vector_ar.html (BSD-3-Clause)
https://pypi.org/project/statsmodels/ (BSD-3-Clause)
https://ideas.repec.org/c/red/ccodes/12-77.html (replication package, license unclear)
https://www.nber.org/papers/w9547 (Campbell et al., continuous-time VAR)
"""

from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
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
PRICE_ADJUSTMENT = "yfinance auto_adjust total-return, adjusted Open and Close"


def read_cache(path):
    with gzip.open(path, "rt", encoding="utf-8") as source:
        fetched_at = datetime.fromisoformat(source.readline().strip())
        frame = pd.read_csv(source, index_col=0, parse_dates=True)
    return frame, fetched_at


def write_cache(path, frame):
    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(dir=CACHE, prefix=".download-", delete=False) as temporary:
        pending = Path(temporary.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8") as target:
            target.write(fetched_at.isoformat() + "\n")
            frame.to_csv(target)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def load_prices(config, symbols):
    start, end = pd.Timestamp(config["data_start"]), pd.Timestamp(config["end"])
    key = "-".join([*symbols, start.date().isoformat(), end.date().isoformat()])
    path = CACHE / f"yahoo_adjusted_v1_{key}.csv.gz"
    columns = [f"{field}_{symbol}" for field in ("Open", "Close") for symbol in symbols]
    cached = path.exists()
    if cached:
        prices, fetched_at = read_cache(path)
    else:
        with TemporaryDirectory(dir=CACHE, prefix=".yahoo-") as yahoo_cache:
            yf.set_tz_cache_location(yahoo_cache)
            downloaded = yf.download(
                symbols,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=True,
                progress=False,
                threads=False,
                timeout=15,
            )
        prices = pd.DataFrame({f"{field}_{symbol}": downloaded[field, symbol]
                               for field in ("Open", "Close") for symbol in symbols})
        prices.index = prices.index.tz_localize(None).normalize()
    values = prices.reindex(columns=columns).to_numpy()
    if (
        prices.empty or not prices.index.is_monotonic_increasing or not prices.index.is_unique
        or prices.index[0] < start or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] < end - pd.Timedelta(days=7) or prices.index[-1] > end
        or not np.isfinite(values).all() or np.any(values <= 0)
    ):
        raise ValueError("Incomplete or invalid Yahoo Finance adjusted open/close panel")
    if not cached:
        write_cache(path, prices)
        prices, fetched_at = read_cache(path)
    opening = prices[[f"Open_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)
    closing = prices[[f"Close_{symbol}" for symbol in symbols]].set_axis(symbols, axis=1)
    return opening, closing, fetched_at


def load_curve(config):
    series = config["curve_series"]
    start, end = config["data_start"], config["end"]
    key = "-".join([*series, str(start), str(end)])
    path = CACHE / f"fred_{key}.csv.gz"
    cached = path.exists()
    if cached:
        yields, fetched_at = read_cache(path)
    else:
        query = urlencode({"id": ",".join(series), "cosd": start, "coed": end})
        with urlopen(f"{FRED_CSV}?{query}", timeout=30) as response:
            yields = pd.read_csv(response, index_col=0, parse_dates=True, na_values=".")
        yields = yields.loc[pd.Timestamp(start):pd.Timestamp(end), series].apply(pd.to_numeric)
    complete = yields.dropna()
    if (
        complete.empty or not yields.index.is_unique or not yields.index.is_monotonic_increasing
        or complete.index[0] > pd.Timestamp(start) + pd.Timedelta(days=10)
        or complete.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=10)
        or not np.isfinite(complete.to_numpy()).all()
    ):
        raise ValueError("Incomplete or invalid FRED yield history")
    if not cached:
        write_cache(path, yields)
        yields, fetched_at = read_cache(path)
    short, middle, long = (yields[name] / 100.0 for name in series)
    factors = pd.DataFrame({"short_rate": short, "slope": long - short,
                            "curvature": 2 * middle - short - long})
    return factors, fetched_at


def target_weights(factors, excess_returns, signal_row, cutoff_row, model, sessions_per_year):
    # State and asset innovations share the observation date. Apply the publication
    # cutoff before fitting, and omit pairs across missing yield observations.
    window_start = cutoff_row - model["lookback_sessions"] + 1
    if window_start < 1:
        raise ValueError("The first signal needs more warm-up history")
    previous = factors[window_start - 1:cutoff_row]
    current = factors[window_start:cutoff_row + 1]
    valid_state = np.isfinite(current).all(axis=1)
    pairs = valid_state & np.isfinite(previous).all(axis=1)
    if pairs.sum() < max(40, 3 * model["lookback_sessions"] // 4):
        raise ValueError("Too few complete yield-curve pairs in the rolling window")

    centers = current[valid_state].mean(axis=0)
    scales = current[valid_state].std(axis=0, ddof=1)
    if np.any(scales <= 0):
        raise ValueError("A rolling yield factor is constant")
    x = (previous[pairs] - centers) / scales
    y = (current[pairs] - centers) / scales
    returns = excess_returns[window_start:cutoff_row + 1][pairs]
    x_mean, y_mean, return_mean = x.mean(axis=0), y.mean(axis=0), returns.mean(axis=0)
    x_centered = x - x_mean
    centered_returns = returns - return_mean

    transition = np.linalg.lstsq(x_centered, y - y_mean, rcond=None)[0].T
    spectral_radius = np.max(np.abs(np.linalg.eigvals(transition)))
    if spectral_radius > model["max_var_root"]:
        transition *= model["max_var_root"] / spectral_radius
    state_intercept = y_mean - transition @ x_mean
    state_innovations = y - y_mean - x_centered @ transition.T

    ridge = len(x) * model["return_ridge"] * np.eye(x.shape[1])
    return_beta = np.linalg.solve(x_centered.T @ x_centered + ridge,
                                  x_centered.T @ centered_returns).T
    return_intercept = return_mean - return_beta @ x_mean
    return_innovations = centered_returns - x_centered @ return_beta.T
    covariance = return_innovations.T @ return_innovations / (len(x) - 1)
    cross_covariance = return_innovations.T @ state_innovations / (len(x) - 1)
    shrinkage = model["covariance_shrinkage"]
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))

    last_observation = np.flatnonzero(valid_state)[-1]
    state = (current[last_observation] - centers) / scales
    for _ in range(signal_row - (window_start + last_observation)):
        state = state_intercept + transition @ state

    risk_aversion = model["risk_aversion"]
    myopic_score = return_intercept + return_beta @ state
    # Differentiate the finite sum of future myopic certainty equivalents with
    # respect to the next state. IID additive state noise has state-independent
    # variance, so the gradient of the quadratic sum uses the forecast means.
    rate_gradient = np.zeros(x.shape[1])
    rate_gradient[0] = scales[0] / sessions_per_year
    premium_gradient = np.linalg.solve(covariance, return_beta).T / risk_aversion
    forecast = state_intercept + transition @ state
    sensitivity = np.eye(x.shape[1])
    continuation_gradient = np.zeros_like(state)
    for _ in range(model["hedge_horizon_sessions"]):
        forecast_premium = return_intercept + return_beta @ forecast
        continuation_gradient += sensitivity.T @ (rate_gradient + premium_gradient @ forecast_premium)
        sensitivity = transition @ sensitivity
        forecast = state_intercept + transition @ forecast
    hedge_score = (1 - risk_aversion) * (cross_covariance @ continuation_gradient)

    score = sessions_per_year * (myopic_score + hedge_score)
    risk = sessions_per_year * risk_aversion * covariance
    size = len(score)
    solution = minimize(
        lambda weights: 0.5 * weights @ risk @ weights - score @ weights,
        np.zeros(size),
        method="SLSQP",
        jac=lambda weights: risk @ weights - score,
        bounds=[(0.0, model["max_risky_weight"])] * size,
        constraints=[{"type": "ineq", "fun": lambda weights: 1.0 - weights.sum(),
                      "jac": lambda weights: -np.ones(size)}],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or solution.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Weight optimization failed: {solution.message}")
    risky = np.clip(solution.x, 0.0, model["max_risky_weight"])
    risky /= max(1.0, risky.sum())
    return np.append(risky, max(0.0, 1.0 - risky.sum()))


def monthly_targets(opening, closing, curve, config, model, benchmark=None):
    dates = opening.index
    months = dates.to_period("M")
    signal_rows = np.flatnonzero(months[1:] != months[:-1])
    close_values = closing.to_numpy()
    returns = close_values[1:] / close_values[:-1] - 1
    excess_returns = np.vstack([np.full(close_values.shape[1] - 1, np.nan),
                                returns[:, :-1] - returns[:, [-1]]])
    factors = curve.reindex(dates).to_numpy()
    start = pd.Timestamp(config["backtest_start"])
    lag = config["execution_lag_sessions"]
    publication_lag = pd.Timedelta(days=config["publication_lag_calendar_days"])
    targets = {}
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        cutoff = dates[signal_row] - publication_lag
        cutoff_row = dates.searchsorted(cutoff, side="right") - 1
        if not dates[cutoff_row] <= cutoff < dates[signal_row] < dates[fill_row]:
            raise RuntimeError("Signal, publication cutoff and fill are out of order")
        targets[fill_row] = (
            target_weights(factors, excess_returns, signal_row, cutoff_row, model,
                           config["sessions_per_year"])
            if benchmark is None else benchmark
        )
    return targets


def rebalance_at_open(positions, cash, opening_prices, target, friction):
    current_values = positions * opening_prices
    opening_value = cash + current_values.sum()
    # Solve for a fully funded target after charging friction on buys and sells.
    # The lower endpoint is feasible and leaves any floating-point residue in cash.
    lower, upper = 0.0, opening_value
    for _ in range(48):
        trial = (lower + upper) / 2.0
        trial_values = trial * target
        traded = np.abs(trial_values - current_values).sum()
        if trial_values.sum() + friction * traded <= opening_value:
            lower = trial
        else:
            upper = trial
    target_values = lower * target
    changes = np.abs(target_values - current_values)
    new_cash = opening_value - (target_values.sum() + friction * changes.sum())
    if new_cash < 0:
        raise RuntimeError("Negative cash after simulated fill")
    trades = int(np.count_nonzero(changes > 1e-10 * opening_value))
    return target_values / opening_prices, new_cash, changes.sum() / opening_value, trades


def simulate(opening, closing, targets, config):
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    start_row = opening.index.searchsorted(pd.Timestamp(config["backtest_start"]))
    cash = previous_value = 1.0
    positions = np.zeros(opening.shape[1])
    daily_results = []
    open_values, close_values = opening.to_numpy(), closing.to_numpy()
    for row in range(start_row, len(opening)):
        turnover, trades = 0.0, 0
        if row in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, open_values[row], targets[row], friction
            )
        close_value = cash + positions @ close_values[row]
        daily_results.append((close_value / previous_value - 1, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(daily_results, index=opening.index[start_row:],
                        columns=["return", "turnover", "trades"])


def metrics(daily, reserve_returns, sessions_per_year):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("The metrics period requires at least two sessions")
    excess = returns - reserve_returns.loc[returns.index]
    cumulative = (1 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, cumulative])[1:]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(np.sqrt(sessions_per_year) * series.mean() / volatility) if volatility > 0 else None

    return {
        "cagr": float(cumulative[-1] ** (sessions_per_year / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(sessions_per_year)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(cumulative / peaks - 1)),
        "total_return": float(cumulative[-1] - 1),
        "turnover": float(daily["turnover"].mean() * sessions_per_year),
        "n_trades": int(daily["trades"].sum()),
    }


def period_metrics(daily, reserve_returns, config):
    split = pd.Timestamp(config["oos_start"])
    samples = {"is": daily[daily.index < split], "oos": daily[daily.index >= split], "full": daily}
    return {name: metrics(period, reserve_returns, config["sessions_per_year"])
            for name, period in samples.items()}


def robustness_cases(config):
    model = config["model"]
    for field in ("lookback_sessions", "hedge_horizon_sessions"):
        for value in config["robustness"][field]:
            yield f"{field}={value}", config, {**model, field: value}
    multiplier = config["robustness"]["friction_multiplier"]
    high_cost = {**config, "cost_bps": config["cost_bps"] * multiplier,
                 "slippage_bps": config["slippage_bps"] * multiplier}
    yield f"cost_and_slippage_multiple={multiplier:g}", high_cost, model


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    model = config["model"]
    split = pd.Timestamp(config["oos_start"])
    symbols = [*config["universe"], config["reserve"]]
    benchmark = pd.Series(config["benchmark_weights"]).reindex(symbols, fill_value=0.0).to_numpy()
    if not (
        len(symbols) == len(set(symbols)) and set(config["benchmark_weights"]) <= set(symbols)
        and np.isclose(benchmark.sum(), 1) and np.min(benchmark) >= 0
        and config["data_start"] < config["backtest_start"] < config["oos_start"] <= config["end"]
        and config["execution_lag_sessions"] >= 1 and config["publication_lag_calendar_days"] >= 7
        and 0 <= config["cost_bps"] and 0 <= config["slippage_bps"]
        and (config["cost_bps"] + config["slippage_bps"]) * config["robustness"]["friction_multiplier"] < 10_000
        and model["risk_aversion"] >= 1 and model["return_ridge"] > 0
        and 0 < model["max_var_root"] < 1 and 0 < model["covariance_shrinkage"] <= 1
        and 0 < model["max_risky_weight"] <= 1
    ):
        raise ValueError("Invalid strategy configuration")

    CACHE.mkdir(exist_ok=True)
    opening, closing, price_fetched_at = load_prices(config, symbols)
    curve, curve_fetched_at = load_curve(config)
    reserve_returns = closing[config["reserve"]].pct_change(fill_method=None)
    first_session = closing.index.searchsorted(pd.Timestamp(config["backtest_start"]))
    reserve_returns.iloc[first_session] = (
        closing[config["reserve"]].iloc[first_session] / opening[config["reserve"]].iloc[first_session] - 1
    )
    print(f"DATA_FETCHED_AT: {max(price_fetched_at, curve_fetched_at).isoformat()}")
    print(f"SOURCE_FETCHED_AT: yfinance={price_fetched_at.isoformat()} FRED={curve_fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    # Re-run the official prefix and every variant on data physically cut at IS end.
    is_opening = opening[opening.index < split]
    is_closing = closing[closing.index < split]
    is_curve = curve[curve.index < split]
    is_reserve = reserve_returns[reserve_returns.index < split]
    trials = set()
    print("ROBUSTNESS: IS only. Official specification fixed in config.yaml")
    for name, settings, trial_model in [("official", config, model), *robustness_cases(config)]:
        trial = (tuple(sorted(trial_model.items())), settings["cost_bps"], settings["slippage_bps"])
        if trial in trials:
            continue
        targets = monthly_targets(is_opening, is_closing, is_curve, settings, trial_model)
        daily = simulate(is_opening, is_closing, targets, settings)
        if name == "official":
            official_is = daily
        trials.add(trial)
        summary = metrics(daily, is_reserve, settings["sessions_per_year"])
        print(f"ROBUSTNESS_IS {name}: {json.dumps(summary, allow_nan=False)}")

    targets = monthly_targets(opening, closing, curve, config, model)
    daily = simulate(opening, closing, targets, config)
    pd.testing.assert_frame_equal(daily[daily.index < split], official_is, check_exact=True)
    benchmark_targets = monthly_targets(opening, closing, curve, config, model, benchmark=benchmark)
    benchmark_daily = simulate(opening, closing, benchmark_targets, config)
    result = period_metrics(daily, reserve_returns, config)
    reference = period_metrics(benchmark_daily, reserve_returns, config)
    if min(result[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("The official strategy needs simulated fills in both periods")

    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print(f"LOOKAHEAD_SELF_CHECK: month-end signals, fills +{config['execution_lag_sessions']} session(s) at open with open-only sizing")
    print(f"LOOKAHEAD_SELF_CHECK: FRED observations lagged {config['publication_lag_calendar_days']} calendar days (current-vintage CSV)")
    print("LOOKAHEAD_SELF_CHECK: same-symbol adjusted ratios and opening notionals. Exact truncated-IS match.")
    print("STATUS: 已回测，待审查")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(result[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()}: {json.dumps(reference[period], allow_nan=False)}")
    benchmark_name = "Monthly " + "/".join(f"{weight:.0%} {ticker}" for ticker, weight in config["benchmark_weights"].items())
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": daily.index[0].date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **result,
        "benchmark": {"name": benchmark_name, **reference["full"]},
    }
    print(f"RESULTS_JSON: {json.dumps(output, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(840)
    main()

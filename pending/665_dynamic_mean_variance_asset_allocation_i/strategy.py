"""Rolling ETF allocation with a short-rate continuation hedge.

Paper (especially Remark 2): https://arxiv.org/abs/2412.18498
Full preprint: https://arxiv.org/html/2412.18498v1
Publication and author references: https://epubs.siam.org/doi/10.1137/25M1808210
https://personal.ntu.edu.sg/cspun/research.html

Research references only. All strategy code was written independently.
pymle (MIT): https://github.com/jkirkby3/pymle
https://github.com/jkirkby3/pymle/blob/master/pymle/models/CKLS.py
https://github.com/jkirkby3/pymle/blob/master/pymle/core/TransitionDensity.py
https://github.com/jkirkby3/pymle/blob/master/examples/RealDataExample_CKLS_Fit_Interest.py
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
QuantConnect Research (Apache-2.0):
https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
STATE_FLOOR = 1e-6
NORMAL_NODES, NORMAL_WEIGHTS = np.polynomial.hermite.hermgauss(5)
NORMAL_NODES *= np.sqrt(2)
NORMAL_WEIGHTS /= np.sqrt(np.pi)


def load_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    symbols = [*config["risky_symbols"], config["reserve_symbol"]]
    if len(set(symbols)) != len(symbols) or len(symbols) < 3:
        raise ValueError("Use at least two distinct risky ETFs and one reserve ETF.")
    if any(not re.fullmatch(r"[A-Z][A-Z0-9.]{0,9}", symbol) for symbol in symbols):
        raise ValueError("Use US ETF symbols.")
    if config["rate_symbol"] != "^IRX":
        raise ValueError("This model uses the ^IRX Treasury bill rate.")
    benchmark = config["benchmark_weights"]
    if set(benchmark) - set(symbols) or min(benchmark.values()) < 0 or not np.isclose(
        sum(benchmark.values()), 1.0, atol=1e-12, rtol=0
    ):
        raise ValueError("Benchmark weights must be nonnegative and sum to one.")
    for key in ("history_start", "backtest_start", "is_end", "oos_start", "backtest_end"):
        config[key] = pd.Timestamp(config[key])
    if not (
        config["history_start"] < config["backtest_start"] < config["is_end"]
        and config["is_end"] + pd.Timedelta(days=1) == config["oos_start"]
        and config["oos_start"] < config["backtest_end"]
    ):
        raise ValueError("Set ordered history, in-sample and out-of-sample dates.")
    if min(config["signal_lag_sessions"], config["rate_lag_sessions"]) < 1:
        raise ValueError("Signal and rate lags must each be at least one session.")
    return config


def read_market_data(config):
    start = config["history_start"].date().isoformat()
    end = (config["backtest_end"] + pd.Timedelta(days=1)).date().isoformat()
    symbols = [*config["risky_symbols"], config["reserve_symbol"], config["rate_symbol"]]
    CACHE.mkdir(exist_ok=True)
    quotes, timestamps = {}, {}
    # Keep only the public price snapshots after the download.
    with TemporaryDirectory(prefix=".yfinance-", dir=CACHE) as temp_cache:
        yf.set_tz_cache_location(temp_cache)
        for symbol in symbols:
            columns = ["Close"] if symbol == config["rate_symbol"] else [
                "Open", "Close", "Dividends", "Capital Gains"
            ]
            path = CACHE / f"{symbol}_{start}_{end}_daily.csv"
            if path.exists():
                with path.open(encoding="utf-8") as source:
                    timestamps[symbol] = source.readline().strip().removeprefix("# ")
                    frame = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
                datetime.fromisoformat(timestamps[symbol])
            else:
                frame = yf.Ticker(symbol).history(
                    start=start, end=end, interval="1d", timeout=15,
                    auto_adjust=False, actions=True, repair=False, keepna=True,
                )
                if frame.empty or "Close" not in frame:
                    raise RuntimeError(f"No public daily data returned for {symbol}.")
                frame.index = frame.index.tz_localize(None).normalize()
                frame.index.name = "Date"
                if "Capital Gains" in columns and "Capital Gains" not in frame:
                    frame["Capital Gains"] = 0.0
                frame = frame[columns].sort_index()
                timestamps[symbol] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # A concurrent run can only see a completed snapshot.
                with NamedTemporaryFile(mode="w", dir=CACHE, encoding="utf-8", delete=False) as dest:
                    try:
                        dest.write(f"# {timestamps[symbol]}\n")
                        frame.to_csv(dest)
                        dest.close()
                        Path(dest.name).replace(path)
                    finally:
                        Path(dest.name).unlink(missing_ok=True)
            if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
                raise ValueError(f"Unordered or duplicate dates for {symbol}.")
            quotes[symbol] = frame[columns]

    print(f"DATA_FETCHED_AT: {max(timestamps.values())}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, ex-date distributions reinvested at open")
    sessions = quotes[symbols[0]].index
    if (
        sessions[0] > config["history_start"] + pd.Timedelta(days=7)
        or sessions[-1] < config["backtest_end"] - pd.Timedelta(days=7)
        or sessions[-1] > config["backtest_end"]
    ):
        raise ValueError("ETF calendar does not cover the configured dates.")

    etfs = [quotes[symbol].reindex(sessions) for symbol in symbols[:-1]]
    opens = np.column_stack([quote["Open"] for quote in etfs])
    closes = np.column_stack([quote["Close"] for quote in etfs])
    distributions = np.column_stack([quote["Dividends"] + quote["Capital Gains"] for quote in etfs])
    if (
        not np.isfinite([opens, closes, distributions]).all()
        or np.any(opens <= 0) or np.any(closes <= 0) or np.any(distributions < 0)
    ):
        raise ValueError("Missing or invalid ETF observations on the reference calendar.")
    rate = quotes[config["rate_symbol"]]["Close"].reindex(sessions).to_numpy() / 100
    rate += config["rate_offset_bps"] / 10_000
    if np.any(rate[np.isfinite(rate)] < STATE_FLOOR):
        raise ValueError("Rate state is below its positive floor.")
    return sessions, opens, closes, distributions, rate


def ckls_fit(rate_before, rate_change, power, config):
    scale = rate_before**power
    precision = scale**-2
    rate_mean = np.average(rate_before, weights=precision)
    change_mean = np.average(rate_change, weights=precision)
    centered = rate_before - rate_mean
    spread = precision @ centered**2
    speed = 0.0
    if spread > 1e-15:
        speed = -(precision * centered) @ (rate_change - change_mean) / spread
    speed = np.clip(speed, 0.0, config["max_annual_mean_reversion"] / config["sessions_per_year"])
    intercept = change_mean + speed * rate_mean
    innovation = (rate_change - (intercept - speed * rate_before)) / scale
    sigma = np.sqrt(np.mean(innovation**2))
    return intercept, speed, sigma, innovation


def fit_target(rate_window, excess_window, config):
    # Returns and rate shocks refer to the same completed close-to-close intervals.
    valid = np.isfinite(rate_window[:-1]) & np.isfinite(rate_window[1:])
    if valid.sum() < 0.90 * len(excess_window):
        raise ValueError("Too few jointly observed short-rate and ETF intervals.")
    before = rate_window[:-1][valid]
    after = rate_window[1:][valid]
    excess = excess_window[valid]
    state = after[-1]
    power = config["ckls_power"]
    intercept, speed, sigma, innovation = ckls_fit(before, after - before, power, config)

    center = before.mean()
    scale = max(before.std(), 1e-5)
    standardized = (before - center) / scale
    mean = excess.mean(axis=0)
    slope = standardized @ (excess - mean)
    slope /= standardized @ standardized + len(before) * config["slope_penalty"]
    residual = excess - mean - np.outer(standardized, slope)
    raw_cov = np.cov(residual, rowvar=False)
    shrink = config["covariance_shrinkage"]
    covariance = (1 - shrink) * raw_cov + shrink * np.diag(raw_cov.diagonal())
    covariance += np.eye(len(mean)) * 1e-10
    cross_per_power = (1 - shrink) * (innovation - innovation.mean()) @ residual / (len(before) - 1)

    def conditional_mean(level):
        standardized_level = np.clip((level - center) / scale, -3.0, 3.0)
        return (1 - config["mean_shrinkage"]) * mean + np.multiply.outer(standardized_level, slope)

    gamma = config["risk_aversion"]
    horizon = config["hedge_horizon_sessions"]
    adjusted_mean = conditional_mean(state)
    if horizon:
        # Remark 2 with a vector of ETF excess returns and one rate factor.
        # The unconstrained continuation approximation uses one-day Euler transitions.
        upper = max(before.max(), state)
        padding = 5 * max(sigma * upper**power * np.sqrt(horizon), 1e-5)
        grid = np.linspace(max(STATE_FLOOR, min(before.min(), state) - padding),
                           upper + padding, config["rate_grid_points"])
        means = conditional_mean(grid)
        precision_means = np.linalg.solve(covariance, means.T).T
        cross = np.outer(grid**power, cross_per_power)
        drift = intercept - speed * grid - np.sum(cross * precision_means, axis=1)
        rate_next = grid[:, None] + drift[:, None]
        rate_next = rate_next + sigma * np.outer(grid**power, NORMAL_NODES)
        daily_gain = np.sum(means * precision_means, axis=1) / gamma
        continuation = np.zeros_like(grid)
        for _ in range(horizon):
            continuation = daily_gain + np.interp(rate_next, grid, continuation) @ NORMAL_WEIGHTS
        sensitivity = np.interp(state, grid, np.gradient(continuation, grid))
        adjusted_mean = adjusted_mean - gamma * state**power * cross_per_power * sensitivity

    # Annual scaling improves conditioning of the constrained daily utility.
    linear = config["sessions_per_year"] * adjusted_mean
    quadratic = config["sessions_per_year"] * gamma * covariance
    cap = config["max_risky_weight"]
    result = minimize(
        lambda weights: 0.5 * weights @ quadratic @ weights - linear @ weights,
        np.zeros(len(mean)),
        jac=lambda weights: quadratic @ weights - linear,
        bounds=[(0.0, cap)] * len(mean),
        constraints=[{
            "type": "ineq", "fun": lambda weights: 1.0 - weights.sum(),
            "jac": lambda weights: -np.ones_like(weights),
        }],
        method="SLSQP", options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, cap)
    weights /= max(weights.sum(), 1.0)
    return np.append(weights, max(1 - weights.sum(), 0.0))


def monthly_schedule(sessions, config, end):
    fills = {}
    for session in range(1, len(sessions)):
        if sessions[session].month == sessions[session - 1].month:
            continue
        signal = session - 1
        fill = signal + config["signal_lag_sessions"]
        if fill < len(sessions) and config["backtest_start"] <= sessions[fill] <= end:
            fills[fill] = signal
    return fills


def execute_rebalance(positions, cash, prices, weights, charge):
    current = positions * prices
    before = current.sum() + cash

    def funding_error(after):
        return after + charge * np.abs(weights * after - current).sum() - before

    after = brentq(funding_error, 0.0, before, xtol=1e-14) if charge else before
    changes = weights * after - current
    changes[np.abs(changes) < before * 1e-10] = 0
    sells = np.maximum(-changes, 0)
    buys = np.maximum(changes, 0)
    cash += sells.sum() * (1 - charge)
    buy_cost = buys.sum() * (1 + charge)
    if buy_cost:
        buys *= min(cash / buy_cost, 1.0)
    cash -= buys.sum() * (1 + charge)
    if cash < -before * 1e-12:
        raise RuntimeError("Opening rebalance exceeded available cash.")
    positions = (current - sells + buys) / prices
    traded = sells + buys
    return positions, max(cash, 0.0), traded.sum() / before, np.count_nonzero(traded)


def backtest(sessions, opens, closes, distributions, rate, total_returns, config, end, benchmark=None):
    schedule = monthly_schedule(sessions, config, end)
    excess = total_returns[:, :-1] - total_returns[:, [-1]]
    charge = (config["commission_bps"] + config["slippage_bps"]) / 10_000
    if min(config["commission_bps"], config["slippage_bps"]) < 0 or not 0 <= charge < 1:
        raise ValueError("Each transaction charge must be nonnegative and their sum below 10000 bps.")
    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    first = sessions.searchsorted(config["backtest_start"])
    stop = sessions.searchsorted(end, side="right")
    daily = []
    for day in range(first, stop):
        opening = opens[day]
        # Prior units earn distributions. New units participate from the open.
        positions *= 1 + distributions[day] / opening
        turnover, trades = 0.0, 0
        if day in schedule:
            last = schedule[day] - config["rate_lag_sessions"]
            first_return = last - config["lookback_sessions"] + 1
            if benchmark is None:
                if first_return < 1:
                    raise ValueError(f"Insufficient warmup before {sessions[day].date()}.")
                weights = fit_target(rate[first_return - 1:last + 1],
                                     excess[first_return:last + 1], config)
            else:
                weights = benchmark
            positions, cash, turnover, trades = execute_rebalance(
                positions, cash, opening, weights, charge,
            )
        value = positions @ closes[day] + cash
        daily.append((value / previous_value - 1, total_returns[day, -1], turnover, trades))
        previous_value = value
    return pd.DataFrame(daily, index=sessions[first:stop],
                        columns=["return", "bil_return", "turnover", "n_trades"])


def metrics(daily_results, sessions_per_year):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["bil_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite([returns, excess]).all():
        raise ValueError("A scored period requires at least two finite daily observations.")
    path = np.concatenate(([1.0], np.cumprod(1 + returns)))
    years = len(returns) / sessions_per_year
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": path[-1]**(1 / years) - 1,
        "ann_vol": vol * np.sqrt(sessions_per_year),
        "sharpe": returns.mean() / vol * np.sqrt(sessions_per_year) if vol > 1e-12 else None,
        "sharpe_excess": excess.mean() / excess_vol * np.sqrt(sessions_per_year)
        if excess_vol > 1e-12 else None,
        "max_drawdown": np.min(path / np.maximum.accumulate(path) - 1),
        "total_return": path[-1] - 1,
        "turnover": daily_results["turnover"].sum() / years,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def robustness_cases(config):
    options = config["robustness"]
    for power in options["ckls_powers"]:
        yield f"ckls_power={power:g}", config | {"ckls_power": power}
    for horizon in options["hedge_horizons"]:
        yield f"hedge_horizon_sessions={horizon}", config | {"hedge_horizon_sessions": horizon}
    if options["include_myopic_only"]:
        yield "myopic_only", config | {"hedge_horizon_sessions": 0}
    multiplier = options["higher_cost_multiplier"]
    if multiplier != 1:
        yield f"commission_and_slippage_x{multiplier:g}", config | {
            key: config[key] * multiplier for key in ("commission_bps", "slippage_bps")
        }


def main():
    config = load_config()
    sessions, opens, closes, distributions, rate = read_market_data(config)
    returns = np.full_like(closes, np.nan)
    returns[1:] = (opens[1:] + distributions[1:]) / closes[:-1] * closes[1:] / opens[1:] - 1
    market = (sessions, opens, closes, distributions, rate, returns)
    end = config["backtest_end"]
    annualization = config["sessions_per_year"]
    is_end = config["is_end"]
    is_market = tuple(series[:sessions.searchsorted(is_end, side="right")] for series in market)

    print("ROBUSTNESS (IS only; fixed official specification)", flush=True)
    trials = 1
    for name, variant in robustness_cases(config):
        scored = metrics(backtest(*is_market, variant, is_end), annualization)
        print(f"  {name} {json.dumps(scored, allow_nan=False)}")
        trials += 1

    daily_results = backtest(*market, config, end)
    symbols = [*config["risky_symbols"], config["reserve_symbol"]]
    benchmark_weights = np.array([config["benchmark_weights"].get(symbol, 0) for symbol in symbols])
    baseline = backtest(*market, config, end, benchmark=benchmark_weights)
    periods = {
        "is": metrics(daily_results.loc[:is_end], annualization),
        "oos": metrics(daily_results.loc[config["oos_start"]:], annualization),
        "full": metrics(daily_results, annualization),
        "benchmark": metrics(baseline, annualization),
    }
    if not periods["is"]["n_trades"] or not periods["oos"]["n_trades"]:
        raise RuntimeError("Official backtest must contain fills in both periods.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(
        "LOOK_AHEAD_CHECK: open sizing after "
        f"{config['signal_lag_sessions']} session(s); ^IRX delayed "
        f"{config['rate_lag_sessions']} session(s); split-adjusted prices with ex-date distributions; "
        "trailing windows and IS-only sensitivity"
    )
    for name, summary in periods.items():
        print(f"{name.upper()}: {json.dumps(summary, allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **periods,
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

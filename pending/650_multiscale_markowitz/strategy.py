"""Multiscale Markowitz — Revant Nayar, Raphael Douady (2024).

Paper at https://arxiv.org/abs/2411.13792
Open-source references informed this independent implementation.
PyPortfolioOpt (MIT) illustrates covariance and minimum-volatility optimization.
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
QuantConnect LEAN (Apache-2.0) illustrates rolling returns and scheduled rebalancing.
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def read_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    for key in ("data_start", "start_date", "is_end", "end_date"):
        config[key] = pd.Timestamp(config[key])
    if not config["data_start"] < config["start_date"] < config["is_end"] < config["end_date"]:
        raise ValueError("Expected data_start < start_date < is_end < end_date")

    symbols = [*config["universe"], config["risk_free_ticker"]]
    if len(symbols) < 3 or len(set(symbols)) != len(symbols):
        raise ValueError("Use distinct symbols for the sector ETFs and the cash proxy")
    if any(not (symbol.isascii() and symbol.isalpha() and symbol.isupper()) for symbol in symbols):
        raise ValueError("Expected US-listed ETF symbols")

    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("signal_lag_sessions must be a positive integer")
    for key in ("costs_bps", "slippage_bps"):
        if not np.isfinite(config[key]) or config[key] < 0:
            raise ValueError(f"{key} must be finite and nonnegative")
    if config["costs_bps"] + config["slippage_bps"] >= 10_000:
        raise ValueError("Combined trading friction must be below 100% per side")
    return config, symbols


def validate_quotes(quotes, symbols, start, end):
    dates = quotes.index
    if dates.empty or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Yahoo prices must have nonempty, unique, ordered sessions")
    if dates[0] < start or dates[-1] > end or (
        dates[0] - start > pd.Timedelta(days=7) or end - dates[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo data do not span the requested dates")
    for field in ("Open", "Close", "Distribution"):
        values = quotes[field].reindex(columns=symbols)
        if not np.isfinite(values.to_numpy()).all():
            missing = values.columns[~np.isfinite(values).all(axis=0)].tolist()
            raise ValueError(f"Incomplete {field} for {missing}")
        if (values < 0).any().any() or (field != "Distribution" and (values == 0).any().any()):
            raise ValueError(f"Invalid {field} in Yahoo data")


def download_quotes(symbols, start, end):
    with TemporaryDirectory(prefix=".yfinance-", dir=CACHE_DIR) as transient_cache:
        yf.set_tz_cache_location(transient_cache)
        raw = yf.download(
            symbols,
            start=str(start.date()),
            end=str((end + pd.Timedelta(days=1)).date()),
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            progress=False,
            threads=False,
            timeout=10,
        )
    if raw is None or raw.empty:
        raise RuntimeError("Yahoo Finance returned no market data")
    dividends = raw["Dividends"].reindex(columns=symbols)
    capital_gains = raw.get("Capital Gains", pd.DataFrame(index=raw.index))
    capital_gains = capital_gains.reindex(columns=symbols, fill_value=0.0).fillna(0.0)
    quotes = pd.concat(
        {"Open": raw["Open"], "Close": raw["Close"], "Distribution": dividends + capital_gains},
        axis=1,
    )
    quotes.index = pd.DatetimeIndex(quotes.index).tz_localize(None)
    return quotes


def load_quotes(symbols, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    request = "|".join([str(start.date()), str(end.date()), *symbols])
    fingerprint = sha256(request.encode()).hexdigest()[:16]
    cache_file = CACHE_DIR / f"yfinance_ohlc_distributions_v1_{fingerprint}.csv"
    if cache_file.is_file():
        with cache_file.open(encoding="utf-8") as stored:
            fetched_at = stored.readline().strip()
            datetime.fromisoformat(fetched_at)
            quotes = pd.read_csv(stored, header=[0, 1], index_col=0, parse_dates=True)
        validate_quotes(quotes, symbols, start, end)
        return quotes, fetched_at

    quotes = download_quotes(symbols, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    validate_quotes(quotes, symbols, start, end)
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, encoding="utf-8", delete=False) as staged:
        staged_path = Path(staged.name)
        try:
            staged.write(f"{fetched_at}\n")
            quotes.to_csv(staged)
            staged.close()
            staged_path.replace(cache_file)
        finally:
            staged_path.unlink(missing_ok=True)
    return quotes, fetched_at


def session_relatives(quotes, symbols):
    opens = quotes["Open"][symbols].to_numpy()
    closes = quotes["Close"][symbols].to_numpy()
    distributions = quotes["Distribution"][symbols].to_numpy()
    overnight = np.ones_like(opens)
    # The previous position receives the distribution on its ex-date and reinvests at the open.
    overnight[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    return overnight, closes / opens


def rebalance_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    return {
        month_end + lag: month_end
        for month_end in month_ends
        if month_end + lag < len(dates) and dates[month_end + lag] >= start
    }


def multiscale_covariance(window, horizons):
    cumulative = np.vstack((np.zeros(window.shape[1]), window.cumsum(axis=0)))
    covariances = []
    for horizon in horizons:
        blocks = cumulative[horizon:] - cumulative[:-horizon]
        # Each phase uses disjoint blocks. Covariance is centered within its own phase.
        phase_covariances = [
            np.cov(blocks[phase::horizon], rowvar=False, ddof=1) for phase in range(horizon)
        ]
        covariances.append(np.mean(phase_covariances, axis=0) / horizon)
    return np.mean(covariances, axis=0)


def minimum_variance_weights(covariance):
    count = len(covariance)
    equal = np.full(count, 1 / count)
    # Rescaling conditions the solver without changing the minimum.
    normalized = covariance / (np.trace(covariance) / count)
    result = minimize(
        lambda weights: 0.5 * weights @ normalized @ weights,
        equal,
        jac=lambda weights: normalized @ weights,
        bounds=[(0, 1)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not result.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.clip(result.x, 0, 1)
    return weights / weights.sum()


def fit_targets(log_returns, schedule, lookback, horizons):
    if type(lookback) is not int or not horizons or any(type(h) is not int or h < 1 for h in horizons):
        raise ValueError("Expected a positive integer window and positive integer horizons")
    if len(set(horizons)) != len(horizons) or lookback < 3 * max(horizons) - 1:
        raise ValueError("Horizons must be distinct and leave two blocks even in the shortest phase")
    targets = {}
    for fill_day, signal_day in schedule.items():
        if signal_day < lookback or signal_day >= fill_day:
            raise ValueError("Signal window must follow warm-up and precede the fill")
        window = log_returns[signal_day - lookback + 1 : signal_day + 1]
        targets[fill_day] = minimum_variance_weights(multiscale_covariance(window, horizons))
    return targets


def execute_rebalance(open_positions, cash, weights, fee_rate):
    opening_value = open_positions.sum() + cash

    def cost_equation(invested_value):
        traded = np.abs(weights * invested_value - open_positions).sum()
        return invested_value + fee_rate * traded - opening_value

    # Positive cash is retained to numerical precision by taking the lower side of the root.
    invested_value = brentq(cost_equation, 0.0, opening_value, xtol=1e-14)
    invested_value = max(0.0, invested_value - 1e-12 * opening_value)
    updated = weights * invested_value
    traded = np.abs(updated - open_positions)
    cash = opening_value - updated.sum() - fee_rate * traded.sum()
    if cash < 0:
        raise RuntimeError("Opening trades would exceed available cash")
    return updated, cash, traded


def simulate(dates, overnight, intraday, start, targets, fee_rate):
    first_day = dates.searchsorted(start)
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    daily_rows = []
    for day in range(first_day, len(dates)):
        prior_value = positions.sum() + cash
        open_positions = positions * overnight[day]
        turnover, trades = 0.0, 0
        if day in targets:
            opening_value = open_positions.sum() + cash
            open_positions, cash, traded = execute_rebalance(
                open_positions, cash, targets[day], fee_rate
            )
            turnover = traded.sum() / opening_value
            trades = int(np.count_nonzero(traded > 1e-9 * opening_value))
        positions = open_positions * intraday[day]
        daily_rows.append(((positions.sum() + cash) / prior_value - 1, turnover, trades))
    return pd.DataFrame(daily_rows, index=dates[first_day:], columns=["return", "turnover", "trades"])


def metrics(daily_results, cash_proxy_returns):
    if len(daily_results) < 2:
        raise ValueError("Each reported period needs at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_proxy_returns.loc[daily_results.index].to_numpy()
    value = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(value[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float((value / np.maximum.accumulate(value) - 1).min()),
        "total_return": float(value[-1] - 1),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def periods(daily_results, cash_proxy_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], cash_proxy_returns),
        "oos": metrics(daily_results.loc[~in_sample], cash_proxy_returns),
        "full": metrics(daily_results, cash_proxy_returns),
    }


def main():
    config, symbols = read_config()
    start, is_end = config["start_date"], config["is_end"]
    lookback, horizons = config["lookback_sessions"], tuple(config["horizons_sessions"])
    lag = config["signal_lag_sessions"]
    fee_rate = (config["costs_bps"] + config["slippage_bps"]) / 10_000
    alternatives = [(window, horizons) for window in config["robustness_lookbacks"]]
    alternatives.append((lookback, tuple(config["robustness_alternative_horizons"])))
    if len(set([(lookback, horizons), *alternatives])) != 1 + len(alternatives):
        raise ValueError("Sensitivity configurations must be unique")

    quotes, fetched_at = load_quotes(symbols, config["data_start"], config["end_date"])
    dates = quotes.index
    overnight, intraday = session_relatives(quotes, symbols)
    cash_proxy = pd.Series(overnight[:, -1] * intraday[:, -1] - 1, index=dates)
    overnight, intraday = overnight[:, :-1], intraday[:, :-1]
    log_returns = np.log(overnight) + np.log(intraday)
    is_stop = dates.searchsorted(is_end, side="right")
    schedule = rebalance_schedule(dates, start, lag)
    is_schedule = rebalance_schedule(dates[:is_stop], start, lag)
    if not is_schedule or len(schedule) == len(is_schedule):
        raise ValueError("Both evaluation periods must have a scheduled rebalance")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, explicit ex-date distributions reinvested at open")
    print("LOOK_AHEAD_CHECK: month-end close signals, lagged open sizing, ex-date actions, IS-only sensitivity")
    print("ROBUSTNESS (IS only; official configuration fixed)")
    for window, scales in alternatives:
        targets = fit_targets(log_returns[:is_stop], is_schedule, window, scales)
        trial = simulate(dates[:is_stop], overnight[:is_stop], intraday[:is_stop], start, targets, fee_rate)
        report = metrics(trial, cash_proxy.iloc[:is_stop])
        print(f"lookback={window} horizons={list(scales)} {json.dumps(report, allow_nan=False)}")

    official_targets = fit_targets(log_returns, schedule, lookback, horizons)
    daily_results = simulate(dates, overnight, intraday, start, official_targets, fee_rate)
    official = periods(daily_results, cash_proxy, is_end)
    if any(official[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise RuntimeError("Expected simulated executions in both evaluation periods")
    equal = np.full(len(config["universe"]), 1 / len(config["universe"]))
    benchmark_daily = simulate(dates, overnight, intraday, start, dict.fromkeys(schedule, equal), fee_rate)
    benchmark = periods(benchmark_daily, cash_proxy, is_end)

    print("已回测 | 待审查 | 确有交易")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(dates[-1].date())},
        **official,
        "benchmark": {"name": "Monthly equal-weight, same sector ETFs", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def deadline_elapsed(_signum, _frame):
    raise TimeoutError("Backtest exceeded its 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, deadline_elapsed)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

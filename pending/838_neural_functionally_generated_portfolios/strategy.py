"""Research adaptation of Neural Functionally Generated Portfolios.

Michael Monoyios and Olivia Pricilia (2025), https://arxiv.org/abs/2506.19715
(withdrawn in 2026; the notice says the 2025 version is incorrect).
Archived methods (CC BY 4.0): https://arxiv.org/html/2506.19715v1
License: https://creativecommons.org/licenses/by/4.0/
Code references, consulted for ideas with independent implementation:
- locuslab/icnn (Apache-2.0): https://github.com/locuslab/icnn
- Olivesz/dw-backtester (MIT): https://github.com/Olivesz/dw-backtester
- RelValAnalysis (GPL-2 or GPL-3): https://rdrr.io/cran/RelValAnalysis/
- quantspt (MIT; planned features): https://pypi.org/project/quantspt/
Data source: Yahoo Finance daily prices and distributions via yfinance.
"""

import json
import math
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.special import expit, logsumexp


# --- DATA FETCH (network) ---
class YahooChart:
    """Transport for yfinance's public chart parser, restricted to price hosts."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params, timeout):
        prefix = "https://query2.finance.yahoo.com/v8/finance/chart/"
        if not url.startswith(prefix):
            raise ValueError(f"Unexpected yfinance chart URL: {url}")
        symbol = url.removeprefix(prefix)
        if re.fullmatch(r"[A-Z][A-Z.]{0,7}", symbol) is None:
            raise ValueError(f"Unexpected chart symbol: {symbol}")
        for host in ("query2.finance.yahoo.com", "query1.finance.yahoo.com"):
            response = self.session.get(
                f"https://{host}/v8/finance/chart/{symbol}",
                params=params,
                timeout=timeout,
                allow_redirects=False,
            )
            if response.status_code == 200:
                return response
        raise RuntimeError(f"Yahoo Finance chart unavailable for {symbol}: HTTP {response.status_code}")

    cache_get = get


def fetch_data(symbols, start, end):
    from tempfile import NamedTemporaryFile

    from curl_cffi import Session
    from yfinance.scrapers.history import PriceHistory

    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    tables = {}
    fetched_times = []
    with Session(impersonate="chrome") as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = directory / f"{symbol}_{start}_{end}.csv"
            if not path.exists():
                raw = PriceHistory(chart, symbol, "America/New_York").history(
                    start=start,
                    end=end,
                    interval="1d",
                    auto_adjust=False,
                    repair=False,
                    keepna=True,
                    actions=True,
                    timeout=12,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no rows for {symbol}")
                fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # Preserve the complete yfinance table, including dates and action columns.
                payload = raw.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=directory, delete=False) as temporary:
                    temporary.write(f"# fetched_at={fetched}\n".encode("utf-8"))
                    temporary.write(payload)
                Path(temporary.name).replace(path)

            with path.open("rb") as snapshot:
                header = snapshot.readline().decode("utf-8").strip()
                if not header.startswith("# fetched_at="):
                    raise ValueError(f"Missing fetch timestamp in {path}")
                fetched_times.append(datetime.fromisoformat(header.split("=", 1)[1]))
                tables[symbol] = pd.read_csv(snapshot)
    return tables, max(fetched_times).isoformat()


# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    proxy_weights: np.ndarray
    bill_returns: np.ndarray


def load_config():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    start, report, split, end = (
        pd.Timestamp(config[key]).date()
        for key in ("data_start", "backtest_start", "oos_start", "data_end_exclusive")
    )
    if not start < report < split < end:
        raise ValueError("Require data_start < backtest_start < oos_start < data_end_exclusive")
    symbols = [*config["universe"], config["risk_free_ticker"]]
    if len(symbols) < 3 or len(symbols) != len(set(symbols)) or any(
        re.fullmatch(r"[A-Z][A-Z.]{0,7}", symbol) is None for symbol in symbols
    ):
        raise ValueError("Require unique U.S. equity symbols and a distinct bill proxy")
    lag = config["signal_lag_sessions"]
    if config["rebalance"] != "monthly" or not isinstance(lag, int) or lag < 1:
        raise ValueError("Require monthly rebalancing and positive integer session lag")
    if not 0 < config["benchmark_exponent"] <= 1:
        raise ValueError("Benchmark exponent must be in (0, 1]")
    model = config["model"]
    robustness = config["robustness"]
    if model["max_iterations"] < 1 or not 0 <= model["concentration_penalty"] < math.inf:
        raise ValueError("Invalid optimizer settings")
    windows = [model["lookback_sessions"], *robustness["lookback_sessions"]]
    if len(set(windows)) != len(windows) or any(window < 2 for window in windows):
        raise ValueError("Require distinct training windows of at least two sessions")
    if any(not 0 <= config[key] < 10000 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Invalid fee or slippage")
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10000
    stress = robustness["friction_multiplier"]
    if not 1 < stress < math.inf or not 0 < friction * stress < 1:
        raise ValueError("Stress friction must exceed base friction and remain below 100%")
    return config, symbols, start, report, split, end, friction


def prepare_market(tables, universe, bill, start, end):
    frames = {}
    for symbol in [*universe, bill]:
        frame = tables[symbol].copy()
        # Keep the session date in the exchange timezone stored by yfinance.
        frame.index = pd.DatetimeIndex(pd.to_datetime(frame.pop("Date").str[:10]))
        if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
            raise ValueError(f"Invalid date order for {symbol}")
        prices = frame[["Open", "Close", "Adj Close"]].to_numpy()
        if len(frame) < 2 or not (np.isfinite(prices) & (prices > 0)).all():
            raise ValueError(f"Missing or invalid OHLC data for {symbol}")
        frames[symbol] = frame

    dates = frames[bill].index
    if any(not dates.equals(frame.index) for frame in frames.values()):
        raise ValueError("Yahoo Finance calendars differ across the configured symbols")
    if (
        not pd.Timestamp(start) <= dates[0] < pd.Timestamp(start) + pd.Timedelta(days=7)
        or not pd.Timestamp(end) - pd.Timedelta(days=7) <= dates[-1] < pd.Timestamp(end)
    ):
        raise ValueError("The snapshot does not cover the requested dates")

    opens = np.column_stack([frames[symbol]["Open"] for symbol in universe])
    closes = np.column_stack([frames[symbol]["Close"] for symbol in universe])
    adjusted = np.column_stack([frames[symbol]["Adj Close"] for symbol in universe])
    distributions = np.column_stack([frames[symbol]["Dividends"] for symbol in universe])
    if not (np.isfinite(distributions) & (distributions >= 0)).all():
        raise ValueError("Missing or invalid dividend data")

    # Rebasing each series cancels any common backward factor on its history.
    relative_prices = adjusted / adjusted[0]
    proxy_weights = relative_prices / relative_prices.sum(axis=1, keepdims=True)
    bill_returns = frames[bill]["Adj Close"].pct_change(fill_method=None).to_numpy()
    return Market(dates, opens, closes, distributions, proxy_weights, bill_returns)


def generated_weights(x, params):
    """Apply the multiplicative FGP rule to a positive concave generator."""
    n_assets = x.shape[1]
    directions = params[: n_assets**2].reshape(n_assets, n_assets)
    bias, strength = params[n_assets**2 :].reshape(2, n_assets)
    logits = x @ directions.T + bias

    # On the simplex logsumexp of a row bounds all its vertex logits.
    # With nonnegative output strengths this gives G(x) >= 1 and concavity.
    ceiling = np.logaddexp(0, logsumexp(directions, axis=1) + bias)
    generating_value = 1 + (ceiling - np.logaddexp(0, logits)) @ strength
    gradient = -(expit(logits) * strength) @ directions
    centered_gradient = gradient - (x * gradient).sum(axis=1, keepdims=True)
    return x * (1 + centered_gradient / generating_value[:, None])


def fit_generator(x, asset_growth, model, deadline):
    n_assets = x.shape[1]
    proxy_growth = (x * asset_growth).sum(axis=1)
    directions = 4 * (np.eye(n_assets) - 1 / n_assets)
    initial = np.concatenate((directions.ravel(), np.full(n_assets, -0.8), np.full(n_assets, 0.25)))
    bounds = [(-6, 6)] * (n_assets**2) + [(-3, 3)] * n_assets + [(0, 3)] * n_assets

    def loss(params):
        if time.monotonic() >= deadline:
            raise TimeoutError("Backtest runtime limit reached during fitting")
        weights = generated_weights(x, params)
        relative_growth = (weights * asset_growth).sum(axis=1) / proxy_growth
        penalty = model["concentration_penalty"] * np.square(weights).sum(axis=1)
        return 10000 * np.mean(penalty - np.log(relative_growth))

    result = minimize(
        loss,
        initial,
        method="L-BFGS-B",
        jac="2-point",
        bounds=bounds,
        options={"maxiter": model["max_iterations"], "ftol": 1e-8},
    )
    if not np.isfinite(result.fun) or (not result.success and result.status != 1):
        raise RuntimeError(f"Could not fit the generating function: {result.message}")
    return result.x, not result.success


def signal_pairs(dates, start, stop, lag):
    """At the first open of a month, use the close at least one session earlier."""
    return {
        fill: fill - lag
        for fill in range(start, stop)
        if dates[fill].month != dates[fill - 1].month
    }


def neural_targets(market, pairs, model, lag, fit_limit, deadline):
    # Label j enters at open j and exits at open j+1, with the intervening dividend.
    targets = {}
    last_fit = None
    capped_fits = 0
    for fill, signal in pairs.items():
        fit_at = min(signal, fit_limit)
        if fit_at != last_fit:
            first = fit_at - model["lookback_sessions"]
            if first < lag:
                raise ValueError("Insufficient history for training and the configured signal lag")
            x = market.proxy_weights[first - lag : fit_at - lag]
            price_in = market.opens[first:fit_at]
            price_out = market.opens[first + 1 : fit_at + 1]
            distribution = market.distributions[first + 1 : fit_at + 1]
            params, capped = fit_generator(x, (price_out + distribution) / price_in, model, deadline)
            capped_fits += int(capped)
            last_fit = fit_at
        targets[fill] = generated_weights(market.proxy_weights[signal : signal + 1], params)[0]
    return targets, capped_fits


def fill_at_open(current_values, cash, target, friction):
    if (target < 0).any() or not math.isclose(float(target.sum()), 1.0, abs_tol=1e-12):
        raise ValueError("Target weights must be long-only and sum to one")
    start_value = float(current_values.sum()) + cash
    lower, upper = 0.0, start_value
    # Find the largest target budget whose executed notional and fees are covered.
    for _ in range(48):
        budget = (lower + upper) / 2
        fees = friction * np.abs(budget * target - current_values).sum()
        if budget + fees <= start_value:
            lower = budget
        else:
            upper = budget

    new_values = lower * target
    changes = new_values - current_values
    gross_notional = float(np.abs(changes).sum())
    cash_left = start_value - float(new_values.sum()) - friction * gross_notional
    if cash_left < -1e-12 * start_value:
        raise ArithmeticError("Opening fills exceeded available cash")
    trades = int(np.count_nonzero(np.abs(changes) > 1e-10 * start_value))
    return new_values, max(cash_left, 0.0), gross_notional, trades


def backtest(market, targets, start, stop, friction):
    cash = 1.0
    last_value = cash
    dividend_value = 0.0
    positions = np.zeros(market.opens.shape[1])
    daily_results = []
    for day in range(start, stop):
        # Value the dividend rights from prior positions at close. Keep those proceeds
        # out of all opening budgets because the snapshot has no payment dates.
        distribution = float(positions @ market.distributions[day])
        turnover = 0.0
        trades = 0
        if day in targets:
            prices = market.opens[day]
            current_values = positions * prices
            opening_value = float(current_values.sum()) + cash + dividend_value
            values, cash, notional, trades = fill_at_open(current_values, cash, targets[day], friction)
            positions = values / prices
            turnover = notional / opening_value
        dividend_value += distribution
        value = float(positions @ market.closes[day]) + cash + dividend_value
        daily_results.append((value / last_value - 1, turnover, trades))
        last_value = value

    return pd.DataFrame(
        daily_results, index=market.dates[start:stop], columns=["return", "turnover", "n_trades"]
    )


def metrics(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    excess = returns - bill_returns
    annualization = 252
    scale = math.sqrt(annualization)
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (annualization / len(returns)) - 1),
        "ann_vol": float(daily_vol * scale),
        "sharpe": float(returns.mean() * scale / daily_vol) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() * scale / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    deadline = time.monotonic() + 13 * 60
    config, symbols, data_start, report, split, end, friction = load_config()
    raw_tables, fetched = fetch_data(symbols, data_start.isoformat(), end.isoformat())
    market = prepare_market(raw_tables, config["universe"], config["risk_free_ticker"], data_start, end)
    start = market.dates.searchsorted(pd.Timestamp(report))
    oos_start = market.dates.searchsorted(pd.Timestamp(split))
    stop = len(market.dates)
    if start < config["signal_lag_sessions"] or min(oos_start - start, stop - oos_start) < 2:
        raise ValueError("Insufficient history for the reporting periods")
    lag = config["signal_lag_sessions"]
    is_pairs = signal_pairs(market.dates, start, oos_start, lag)
    oos_pairs = signal_pairs(market.dates, oos_start, stop, lag)
    if not is_pairs or not oos_pairs:
        raise ValueError("Require rebalances within both reporting periods")
    fit_limit = oos_start - 1
    model = config["model"]

    print(f"DATA_FETCHED_AT: {fetched}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close and ex-date cash dividends for valuation; "
          "rebased Adj Close total-return proxy for signals and BIL", flush=True)
    print("ROBUSTNESS (IS only)", flush=True)
    is_targets, capped_is = neural_targets(market, is_pairs, model, lag, fit_limit, deadline)
    trials = 1
    for window in config["robustness"]["lookback_sessions"]:
        alternate_model = {**model, "lookback_sessions": window}
        alternate_targets, capped = neural_targets(market, is_pairs, alternate_model, lag, fit_limit, deadline)
        alternate = backtest(market, alternate_targets, start, oos_start, friction)
        summary = metrics(alternate, market.bill_returns[start:oos_start])
        print(f"lookback={window} capped_fits={capped} {json.dumps(summary, allow_nan=False)}", flush=True)
        trials += 1

    stress = config["robustness"]["friction_multiplier"]
    stressed = backtest(market, is_targets, start, oos_start, friction * stress)
    summary = metrics(stressed, market.bill_returns[start:oos_start])
    print(f"friction_multiplier={stress:g} {json.dumps(summary, allow_nan=False)}", flush=True)
    trials += 1

    frozen_at = min(fit_limit, min(oos_pairs.values()))
    oos_targets, capped_oos = neural_targets(market, oos_pairs, model, lag, frozen_at, deadline)
    targets = is_targets | oos_targets
    daily_results = backtest(market, targets, start, stop, friction)
    exponent = config["benchmark_exponent"]
    benchmark_targets = {}
    for fill, signal in (is_pairs | oos_pairs).items():
        tilted = market.proxy_weights[signal] ** exponent
        benchmark_targets[fill] = tilted / tilted.sum()
    benchmark = backtest(market, benchmark_targets, start, stop, friction)

    periods = {
        "is": (start, oos_start),
        "oos": (oos_start, stop),
        "full": (start, stop),
    }
    results = {
        "strategy": config["strategy"],
        "data_range": [market.dates[start].date().isoformat(), market.dates[stop - 1].date().isoformat()],
    }
    for period, (first, last) in periods.items():
        results[period] = metrics(daily_results.iloc[first - start : last - start], market.bill_returns[first:last])
        if results[period]["n_trades"] <= 0:
            raise RuntimeError(f"No fills in the {period} period")

    print(f"OPTIMIZER_CAPPED_FITS: IS_SIGNALS={capped_is} FROZEN_MODEL={capped_oos}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for period in periods:
        print(f"{period.upper()} {json.dumps(results[period], allow_nan=False)}")
    results["benchmark"] = metrics(benchmark, market.bill_returns[start:stop])
    print(f"BENCHMARK DWP p={exponent:g} {json.dumps(results['benchmark'], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

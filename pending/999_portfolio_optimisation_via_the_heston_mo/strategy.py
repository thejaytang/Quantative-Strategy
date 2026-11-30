"""Monthly Heston variance timing for SPY and BIL (C415).

Paper: Portfolio Optimisation via the Heston Model Calibrated to Real Asset Data,
Jarosław Gruszka and Janusz Szwabiński (2023), https://arxiv.org/abs/2302.01816
(arXiv non-exclusive distribution license, https://arxiv.org/licenses/nonexclusive-distrib/1.0/).
Estimation reference: https://arxiv.org/abs/2211.14814 (same arXiv license).
Related implementations reviewed, without copying code:
https://github.com/MichaelCarloH/heston-particle-filter-calibration (no license found)
https://github.com/theov07/Volatility_Timing_Short_Volatility_Carry/ (no license found)
https://pypi.org/project/svolfit/ (MIT)
https://pypi.org/project/hestonpy/ (MIT)
https://www.quantconnect.com/learning/articles/introduction-to-options/local-volatility-and-stochastic-volatility
(tutorial, no reuse license found).
Data source: Yahoo Finance daily ETF prices and distributions, via yfinance
(Apache-2.0, https://github.com/ranaroussi/yfinance).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


TRADING_DAYS = 252
DT = 1 / TRADING_DAYS
VARIANCE_FLOOR = 1e-6


@dataclass(frozen=True)
class HestonParameters:
    drift: float
    speed: float
    long_variance: float
    variance_volatility: float
    correlation: float


# --- DATA FETCH (network) ---
def download_history(symbol, start, end):
    from yfinance import config as yf_config
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    # Route yfinance's price reader directly to its public chart endpoint.
    chart_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
    yf_config.debug.hide_exceptions = False

    with new_session() as session:
        class PublicChart:
            def get(self, url, params=None, timeout=12):
                if url != chart_url:
                    raise ValueError(f"Unexpected price history URL {url}")
                response = session.get(url, params=params, timeout=timeout, allow_redirects=False)
                if response.status_code != 200:
                    raise RuntimeError(f"Yahoo Finance {symbol} returned HTTP {response.status_code}")
                return response

            cache_get = get

        return PriceHistory(PublicChart(), symbol, "America/New_York", session=session).history(
            start=start, end=end, interval="1d", auto_adjust=False, back_adjust=False,
            actions=True, repair=False, keepna=True, timeout=12,
        )


def fetch_raw_tables(symbols, start, end):
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    tables = {}
    timestamps = {}
    for symbol in symbols:
        path = directory / f"{symbol}_{start}_{end}.csv"
        if not path.exists():
            raw = download_history(symbol, start, end)
            if raw.empty:
                raise ValueError(f"No Yahoo Finance data returned for {symbol}")
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=directory, delete=False) as temporary:
                temporary.write(f"# fetched_at={stamp}\n".encode("utf-8"))
                temporary.write(csv_bytes)
            Path(temporary.name).replace(path)

        with path.open("rb") as cached:
            marker = b"# fetched_at="
            first_line = cached.readline()
            if not first_line.startswith(marker):
                raise ValueError(f"Missing fetch timestamp in {path}")
            stamp = datetime.fromisoformat(first_line[len(marker):].decode().strip())
            if stamp.utcoffset() is None:
                raise ValueError(f"Missing timezone in fetch timestamp in {path}")
            timestamps[symbol] = stamp
            tables[symbol] = pd.read_csv(cached, index_col="Date")
    return tables, timestamps
# --- END DATA FETCH ---


def prepare_market(raw_tables, symbols, data_start, end):
    prices = {}
    required = ["Open", "High", "Low", "Close", "Dividends", "Stock Splits", "Capital Gains"]
    for symbol in symbols:
        raw = raw_tables[symbol]
        rows = raw.loc[:, required].apply(pd.to_numeric).copy()
        rows.index = pd.DatetimeIndex(pd.to_datetime(rows.index.astype(str).str[:10], format="%Y-%m-%d"))
        if rows.empty or not rows.index.is_unique or not rows.index.is_monotonic_increasing:
            raise ValueError(f"Missing, duplicate or unsorted Yahoo Finance sessions for {symbol}")
        if not (data_start <= rows.index[0] <= data_start + pd.Timedelta(days=5)
                and end - pd.Timedelta(days=5) <= rows.index[-1] < end):
            raise ValueError(f"Yahoo Finance history has incomplete coverage for {symbol}")
        if not np.isfinite(rows.to_numpy()).all() or (rows.iloc[:, :4] <= 0).any().any():
            raise ValueError(f"Missing or nonpositive prices or incomplete actions for {symbol}")
        if (rows["High"] < rows["Low"]).any() or (rows.iloc[:, 4:] < 0).any().any():
            raise ValueError(f"Invalid price range or corporate actions for {symbol}")
        # Yahoo already normalizes OHLC and distributions to a fixed split basis.
        rows["Distribution"] = rows["Dividends"] + rows["Capital Gains"]
        prices[symbol] = rows

    first, second = (prices[symbol] for symbol in symbols)
    if not first.index.equals(second.index):
        raise ValueError("Inconsistent ETF trading sessions")
    return pd.concat(prices, axis=1)


def close_returns(prices):
    return (prices["Close"] + prices["Distribution"]) / prices["Close"].shift() - 1


def equity_observations(prices):
    previous_close = prices["Close"].shift()
    overnight = np.log((prices["Open"] + prices["Distribution"]) / previous_close)
    intraday_range = np.log(prices["High"] / prices["Low"])
    annual_variance = TRADING_DAYS * (overnight**2 + intraday_range**2 / (4 * np.log(2)))
    return np.log1p(close_returns(prices)).to_numpy(), annual_variance.to_numpy()


def calibrate(log_returns, variance_proxy, smoothing):
    # Conditional Euler variance is proportional to the previous variance.
    kernel = np.full(smoothing, 1.0 / smoothing)
    proxy = np.maximum(np.convolve(variance_proxy, kernel, mode="valid"), VARIANCE_FLOOR)
    prior, change = proxy[:-1], np.diff(proxy)
    weights = 1 / prior
    centered_prior = prior - np.average(prior, weights=weights)
    centered_change = change - np.average(change, weights=weights)
    denominator = np.sum(weights * centered_prior**2)
    slope = np.sum(weights * centered_prior * centered_change) / denominator if denominator else 0.0
    speed = float(np.clip(-slope / DT, 0.25, 63))
    long_variance = max(float(np.average(prior + change / (speed * DT), weights=weights)), VARIANCE_FLOOR)
    scale = np.sqrt(prior * DT)
    variance_shocks = (change - speed * (long_variance - prior) * DT) / scale
    variance_volatility = max(float(np.sqrt(np.mean(variance_shocks**2))), VARIANCE_FLOOR)

    aligned_returns = log_returns[smoothing:]
    drift = float(np.average(aligned_returns / DT + 0.5 * prior, weights=weights))
    price_shocks = (aligned_returns - (drift - 0.5 * prior) * DT) / scale
    centered_price = price_shocks - price_shocks.mean()
    centered_variance = variance_shocks - variance_shocks.mean()
    norm = np.linalg.norm(centered_price) * np.linalg.norm(centered_variance)
    correlation = np.dot(centered_price, centered_variance) / norm if norm else 0.0
    return HestonParameters(drift, speed, long_variance, variance_volatility,
                            float(np.clip(correlation, -0.95, 0.95)))


def filtered_variance(log_returns, model, count, seed):
    """Filter V_t from r_t using Euler's conditional joint-normal shocks."""
    rng = np.random.default_rng(seed)
    particles = np.full(count, model.long_variance)
    ranks = np.arange(count)
    independent_scale = np.sqrt(1 - model.correlation**2)
    for observed in log_returns:
        step_variance = particles * DT
        price_shocks = (observed - (model.drift - 0.5 * particles) * DT) / np.sqrt(step_variance)
        log_weights = -0.5 * (price_shocks**2 + np.log(step_variance))
        likelihood = np.exp(log_weights - log_weights.max())
        cumulative = np.cumsum(likelihood)
        draws = (ranks + rng.random()) * (cumulative[-1] / count)
        ancestors = np.minimum(np.searchsorted(cumulative, draws, side="right"), count - 1)

        prior = particles[ancestors]
        shocks = model.correlation * price_shocks[ancestors] + independent_scale * rng.standard_normal(count)
        particles = np.maximum(
            prior + model.speed * (model.long_variance - prior) * DT
            + model.variance_volatility * np.sqrt(prior * DT) * shocks,
            VARIANCE_FLOOR,
        )
    return float(particles.mean())


def monthly_schedule(sessions, start, lag):
    months = sessions.to_period("M")
    month_openings = np.flatnonzero(months[1:] != months[:-1]) + 1
    pairs = {}
    for opening in month_openings:
        fill = opening - 1 + lag
        if fill < len(sessions) and sessions[fill] >= start:
            pairs[sessions[fill]] = sessions[opening - 1]
    return pd.Series(pairs, dtype="datetime64[ns]", name="signal_date")


def monthly_forecasts(prices, schedule, model, lookback, method="heston"):
    log_returns, variance_proxy = equity_observations(prices)
    horizon = model["forecast_sessions"]
    forecasts = {}
    for execution_date, signal_date in schedule.items():
        stop = prices.index.get_loc(signal_date) + 1
        if method == "realized":
            first = stop - horizon
            if first < 1:
                raise ValueError(f"Insufficient realized volatility history at {signal_date.date()}")
            forecasts[execution_date] = np.std(log_returns[first:stop], ddof=1) * np.sqrt(TRADING_DAYS)
            continue
        first = stop - lookback
        if first < 1:
            raise ValueError(f"Insufficient rolling history at {signal_date.date()}")
        trailing_returns = log_returns[first:stop]
        fitted = calibrate(trailing_returns, variance_proxy[first:stop], model["proxy_smoothing_sessions"])
        variance = filtered_variance(trailing_returns, fitted, model["particles"], model["random_seed"])
        # Conditional expectation of average variance over the holding horizon.
        decay = fitted.speed * horizon * DT
        weight = -np.expm1(-decay) / decay
        forecasts[execution_date] = np.sqrt((1 - weight) * fitted.long_variance + weight * variance)
    result = pd.Series(forecasts, dtype=float)
    if not np.isfinite(result.to_numpy()).all():
        raise ValueError("Nonfinite monthly variance forecast")
    return result


def simulate(market, symbols, start, targets, commission_bps, slippage_bps):
    market = market.loc[start:]
    opens, closes, distributions = (
        market.loc[:, [(symbol, field) for symbol in symbols]].to_numpy()
        for field in ("Open", "Close", "Distribution")
    )
    targets = targets.reindex(market.index).fillna(-1).to_numpy(dtype=int)
    drag = (commission_bps + slippage_bps) / 10_000
    cash, previous_value = 1.0, 1.0
    positions = np.zeros(len(symbols))
    daily_results = []
    for opening, closing, distribution, target in zip(opens, closes, distributions, targets):
        # Only the units held before the ex-date open receive this distribution.
        income = positions @ distribution
        turnover = 0.0
        trades = 0
        switched = False
        if target != -1:
            open_value = cash + positions @ opening
            other = 1 - target
            sell = positions[other] * opening[other]
            if sell > 0:
                positions[other] = 0.0
                cash += sell * (1 - drag)
                trades += 1
                switched = True
            if cash > 0:
                buy = cash / (1 + drag)
                positions[target] += buy / opening[target]
                trades += 1
                cash = 0.0  # The opening budget includes the buy-side charges.
            else:
                buy = 0.0
            turnover = (sell + buy) / open_value
        cash += income
        value = cash + positions @ closing
        daily_results.append((value / previous_value - 1, turnover, trades, switched))
        previous_value = value
    return pd.DataFrame(daily_results, index=market.index, columns=["return", "turnover", "trades", "switch"])


def performance(daily_results, risk_free):
    daily = daily_results["return"]
    if len(daily) < 2:
        raise ValueError("At least two trading sessions are needed for period metrics")
    excess = daily - risk_free.reindex(daily.index)
    if excess.isna().any():
        raise ValueError("Missing daily BIL reference return")
    growth = np.r_[1.0, (1 + daily).cumprod().to_numpy()]
    vol = float(daily.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    return {
        "cagr": float(growth[-1] ** (TRADING_DAYS / len(daily)) - 1),
        "ann_vol": vol * np.sqrt(TRADING_DAYS),
        "sharpe": float(daily.mean() * np.sqrt(TRADING_DAYS) / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(TRADING_DAYS) / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def run_allocation(market, symbols, start, forecasts, limit, execution, cost_multiplier=1.0):
    targets = (forecasts > limit).astype(int)  # 0 = equity, 1 = defensive ETF.
    return simulate(market, symbols, start, targets,
                    execution["commission_bps"] * cost_multiplier,
                    execution["slippage_bps"] * cost_multiplier)


def print_metrics(label, metrics):
    values = " ".join(f"{k}={v:.6f}" if isinstance(v, float) else f"{k}={v}" for k, v in metrics.items())
    print(f"{label} {values}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)

    symbols = (config["universe"]["equity"], config["universe"]["defensive"])
    if symbols != ("SPY", "BIL"):
        raise ValueError("This strategy covers the configured US ETF pair SPY and BIL")
    dates = config["dates"]
    data_start, start, split, end = (
        pd.Timestamp(dates[key]) for key in ("data_start", "backtest_start", "oos_start", "end_exclusive")
    )
    if not data_start < start < split < end:
        raise ValueError("Inconsistent data, backtest and OOS dates")

    execution, model, robustness = (config[key] for key in ("execution", "heston", "robustness"))
    lag = execution["lag_sessions"]
    lookback, limit = model["lookback_sessions"], model["volatility_limit"]
    alternative_windows = set(robustness["lookback_sessions"]) - {lookback}
    alternative_limits = set(robustness["volatility_limits"]) - {limit}
    higher_cost = robustness["cost_multiplier"]
    smoothing = model["proxy_smoothing_sessions"]
    if (not isinstance(lag, int) or lag < 1 or not 2 <= model["forecast_sessions"]
            or not 1 <= smoothing <= min({lookback} | alternative_windows) - 3
            or model["particles"] < 2 or not all(0 < cap for cap in {limit} | alternative_limits)
            or min(execution["commission_bps"], execution["slippage_bps"]) < 0
            or higher_cost <= 1
            or higher_cost * (execution["commission_bps"] + execution["slippage_bps"]) >= 10_000):
        raise ValueError("Invalid forecast, lag, robustness, or execution settings")

    raw, timestamps = fetch_raw_tables(symbols, data_start.date().isoformat(), end.date().isoformat())
    market = prepare_market(raw, symbols, data_start, end)
    if start not in market.index or split not in market.index:
        raise ValueError("Backtest start and OOS start must be observed ETF sessions")
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-normalized OHLC, auto_adjust=False; "
          "explicit ex-date distributions; opening prices without an Adj Close factor")

    # Compute all robustness paths using a dataset that ends before the OOS opening.
    is_market = market.loc[market.index < split]
    is_schedule = monthly_schedule(is_market.index, start, lag)
    is_equity = is_market[symbols[0]]
    is_bil = close_returns(is_market[symbols[1]])
    is_forecasts = monthly_forecasts(is_equity, is_schedule, model, lookback)
    trials = 0

    def report_is(label, forecasts, cap, cost=1.0):
        nonlocal trials
        daily = run_allocation(is_market, symbols, start, forecasts, cap, execution, cost)
        trials += 1
        print_metrics(label, performance(daily, is_bil))
        return daily

    print("ROBUSTNESS (IS only)")
    is_default = report_is("Default", is_forecasts, limit)
    for window in sorted(alternative_windows):
        variant = monthly_forecasts(is_equity, is_schedule, model, window)
        report_is(f"Lookback {window} sessions", variant, limit)
    for cap in sorted(alternative_limits):
        report_is(f"Volatility limit {cap:.0%}", is_forecasts, cap)
    report_is(f"Commission and slippage x{higher_cost:g}", is_forecasts, limit, higher_cost)
    realized = monthly_forecasts(is_equity, is_schedule, model, lookback, method="realized")
    report_is(f"Trailing realized volatility {model['forecast_sessions']} sessions", realized, limit)
    print(f"PARAM_COMBOS_TRIED: {trials}")

    schedule = monthly_schedule(market.index, start, lag)
    oos_schedule = schedule.loc[schedule.index >= split]
    oos_forecasts = monthly_forecasts(market[symbols[0]], oos_schedule, model, lookback)
    forecasts = pd.concat([is_forecasts, oos_forecasts])
    daily = run_allocation(market, symbols, start, forecasts, limit, execution)
    if not daily.loc[daily.index < split].equals(is_default):
        raise RuntimeError("Default IS results changed when OOS bars were appended")
    if not daily["switch"].any():
        raise RuntimeError("The default strategy never switched ETFs")

    benchmark_targets = pd.Series(0, index=schedule.index, dtype=int)
    benchmark_targets.loc[start] = 0
    benchmark = simulate(market, symbols, start, benchmark_targets,
                         execution["commission_bps"], execution["slippage_bps"])
    bil = close_returns(market[symbols[1]])
    periods = {"is": daily.loc[daily.index < split], "oos": daily.loc[split:], "full": daily}
    results = {"strategy": config["strategy"],
               "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()]}
    print(f"Official dates {results['data_range'][0]} to {results['data_range'][1]}; OOS from {split.date()}")
    for label, segment in periods.items():
        results[label] = performance(segment, bil)
        print_metrics(label.upper(), results[label])
        print(f"{label.upper()} ETF_SWITCHES: {int(segment['switch'].sum())}")
        comparison = performance(benchmark.loc[segment.index], bil)
        print_metrics(f"SPY benchmark {label.upper()}", comparison)
        if label == "full":
            results["benchmark"] = comparison
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

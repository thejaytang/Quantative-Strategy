"""C311, monthly portfolio construction with maximum entropy in the mean.

Paper: Portfolio optimization in incomplete markets and price constraints
determined by maximum entropy in the mean, Argimiro Arratia and Henryk Gzyl
(2025 arXiv posting, 2020 journal issue). https://arxiv.org/abs/2507.07053
Journal: https://doi.org/10.1007/s10614-019-09954-3
Empirical method: https://arxiv.org/html/2507.07053#S4.SS2
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (finance.yahoo.com, via yfinance chart transport
and quote parser). Daily ETF OHLC and adjusted close.
Reference: skfolio EntropyPooling, BSD-3-Clause.
https://github.com/skfolio/skfolio/blob/main/src/skfolio/prior/_entropy_pooling.py
https://github.com/skfolio/skfolio/blob/main/LICENSE
Reference: PythonCharmers maxentropy, BSD-3-Clause.
https://github.com/CharmersTraining/maxentropy/blob/master/src/maxentropy/base.py
https://github.com/CharmersTraining/maxentropy/blob/master/LICENSE.md
https://pypi.org/project/maxentropy/
The reference implementations informed the use of analytic dual gradients
and moment checks. Their code and data were not copied.
"""

import csv
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize
from scipy.special import logsumexp


# --- DATA FETCH (network) ---
def read_cached_chart(path):
    # Yahoo returns JSON. A CSV field preserves its response bytes losslessly.
    csv.field_size_limit(8 * 1024 * 1024)
    with path.open(encoding="utf-8", newline="") as stream:
        header = stream.readline().rstrip("\r\n")
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        row, = csv.DictReader(stream)
    return row["response_body"].encode("utf-8"), fetched_at


def download_chart(symbol, start, end, session):
    params = {
        "period1": int(pd.Timestamp(start, tz="America/New_York").timestamp()),
        "period2": int(pd.Timestamp(end, tz="America/New_York").timestamp()),
        "interval": "1d",
        "includeAdjustedClose": "true",
    }
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        try:
            response = session.get(
                f"https://{host}/v8/finance/chart/{symbol}",
                params=params,
                timeout=12,
                allow_redirects=False,
            )
        except OSError as error:
            failure = type(error).__name__
            continue
        if response.status_code == 200:
            return response.content, datetime.now(timezone.utc)
        failure = f"HTTP {response.status_code}"
    raise RuntimeError(f"Public Yahoo Finance chart unavailable for {symbol}: {failure}")


def fetch_data(symbols, start, end):
    from yfinance._http import new_session
    from yfinance.utils import parse_quotes

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    tables, timestamps = {}, []
    with new_session() as session:
        for symbol in symbols:
            if not re.fullmatch(r"[A-Z]{1,5}", symbol):
                raise ValueError(f"Expected a US-listed ETF ticker, got {symbol!r}")
            path = cache_dir / f"{symbol}_{start}_{end}.csv"
            cached = path.exists()
            if cached:
                body, fetched_at = read_cached_chart(path)
            else:
                body, fetched_at = download_chart(symbol, start, end, session)
            chart = json.loads(body)["chart"]
            if chart["error"] or not chart["result"]:
                raise RuntimeError(f"Yahoo Finance returned no chart for {symbol}")
            result, = chart["result"]
            if "adjclose" not in result["indicators"]:
                raise ValueError(f"Yahoo Finance omitted adjusted closes for {symbol}")
            tables[symbol] = parse_quotes(result)
            timestamps.append(fetched_at)
            if not cached:
                buffer = io.StringIO(newline="")
                writer = csv.writer(buffer, lineterminator="\r\n")
                writer.writerow(["response_body"])
                writer.writerow([body.decode("utf-8")])
                temp_path = path.with_suffix(f".{fetched_at:%Y%m%d%H%M%S%f}.part")
                temp_path.write_bytes(
                    f"# fetched_at={fetched_at.isoformat()}\n".encode("utf-8")
                    + buffer.getvalue().encode("utf-8")
                )
                temp_path.replace(path)
    return tables, max(timestamps)
# --- END DATA FETCH ---


def prepare_prices(tables, benchmark):
    adjusted = {}
    columns = ["Open", "High", "Low", "Close"]
    for symbol, raw in tables.items():
        raw = raw.copy()
        # The raw chart uses UTC timestamps for the opening of each daily bar.
        raw.index = raw.index.tz_localize("UTC").tz_convert("America/New_York")
        raw.index = raw.index.tz_localize(None).normalize()
        if raw.index.has_duplicates:
            raise ValueError(f"Duplicate market dates for {symbol}")
        scale = raw["Adj Close"] / raw["Close"]
        adjusted[symbol] = raw[columns].mul(scale, axis=0)
    calendar = adjusted[benchmark].index
    prices = {}
    for column in columns:
        prices[column] = pd.DataFrame({
            symbol: frame[column].reindex(calendar) for symbol, frame in adjusted.items()
        })
        values = prices[column].to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError(f"Missing or nonpositive {column} on the benchmark calendar")
    return prices


def mem_prices(gross_scenarios, lower, upper, discount, penalty):
    """Return model prices relative to the signal close and the worst band gap."""
    # Equation (7): A = B T, with T the square cumulative sum matrix.
    # Center rows at one using the explicit constraint mass @ increments = 1.
    count, assets = gross_scenarios.shape
    mass = np.arange(count, 0, -1) / count
    log_mass = np.log(mass)
    quantiles = np.sort(gross_scenarios, axis=0) * discount - 1
    price_map = np.cumsum(quantiles[::-1], axis=0)[::-1].T / count
    lower, upper = lower - 1, upper - 1

    def dual(multipliers):
        upper_dual, lower_dual = multipliers[:assets], multipliers[assets:]
        tilt = (upper_dual - lower_dual) @ price_map

        def log_probability_mass(normalizer):
            return logsumexp(log_mass - tilt - normalizer * mass)

        # At these endpoints every summand is respectively above or below 1/N.
        roots = (np.log(count * mass) - tilt) / mass
        normalizer = brentq(log_probability_mass, roots.min() - 1, roots.max() + 1)
        increments = np.exp(-tilt - normalizer * mass)
        moment = price_map @ increments
        value = increments.sum() + upper_dual @ upper - lower_dual @ lower + normalizer
        gradient = np.concatenate((upper - moment, moment - lower))
        return value, gradient, moment

    # The box on the inequality multipliers is equivalent to an L1 penalty
    # on band breaches. Realized OHLC intervals can have no feasible common fit.
    result = minimize(
        lambda multipliers: dual(multipliers)[:2],
        np.zeros(2 * assets),
        jac=True,
        method="L-BFGS-B",
        bounds=[(0, penalty)] * (2 * assets),
        options={"ftol": 1e-16, "gtol": 1e-9, "maxiter": 500, "maxcor": 20},
    )
    _, gradient, moment = dual(result.x)
    projected = result.x - np.clip(result.x - gradient, 0, penalty)
    residual = np.max(np.abs(projected))
    if residual > 2e-6:
        raise RuntimeError(f"MEM dual optimality gap {residual:.3g}: {result.message}")
    return 1 + moment, max(0.0, float(np.max(-gradient)))


def target_weights(gross_scenarios, model_prices, risk_aversion):
    modeled_returns = gross_scenarios / model_prices - 1
    means = modeled_returns.mean(axis=0)
    covariance = np.atleast_2d(np.cov(modeled_returns, rowvar=False))
    assets = len(means)

    def mean_variance(weights):
        risk_gradient = risk_aversion * (covariance @ weights)
        value = 0.5 * weights @ risk_gradient - means @ weights
        return 100 * value, 100 * (risk_gradient - means)

    result = minimize(
        mean_variance,
        np.full(assets, 1 / assets),
        jac=True,
        method="SLSQP",
        bounds=[(0, 1)] * assets,
        constraints=[{
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1,
            "jac": lambda weights: np.ones_like(weights),
        }],
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Mean-variance optimization failed: {result.message}")
    # Translate model-cost weights into market-value weights at the signal close.
    market_weights = np.maximum(result.x, 0) / model_prices
    return market_weights / market_weights.sum()


def make_signals(prices, config, lookback, *, use_mem=True):
    close = prices["Close"]
    dates = close.index
    assets = config["universe"]
    month = dates.to_period("M").asi8
    first_sessions = np.flatnonzero(month[1:] != month[:-1]) + 1
    signal_rows = first_sessions - 1
    asset_close = close[assets].to_numpy()
    low = prices["Low"][assets].to_numpy()
    high = prices["High"][assets].to_numpy()
    bil_close = close[config["risk_free_proxy"]].to_numpy()
    start = pd.Timestamp(config["backtest_start"])
    lag = config["signal_lag_sessions"]
    signals, band_gaps = {}, []
    for i, signal_row in enumerate(signal_rows):
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        if i < lookback or month[signal_row] - month[signal_rows[i - lookback]] != lookback:
            raise ValueError(f"Insufficient consecutive monthly history for {dates[signal_row]}")
        monthly_close = asset_close[signal_rows[i - lookback:i + 1]]
        gross = monthly_close[1:] / monthly_close[:-1]
        model_prices = np.ones(len(assets))
        if use_mem:
            window = slice(first_sessions[i - 1], signal_row + 1)
            lower = low[window].mean(axis=0) / asset_close[signal_row]
            upper = high[window].mean(axis=0) / asset_close[signal_row]
            discount = bil_close[signal_rows[i - 1]] / bil_close[signal_row]
            try:
                model_prices, gap = mem_prices(
                    gross, lower, upper, discount, config["interval_penalty"]
                )
            except RuntimeError as error:
                raise RuntimeError(f"{dates[signal_row].date()} {error}") from error
            band_gaps.append(gap)
        signals[dates[fill_row]] = target_weights(gross, model_prices, config["risk_aversion"])
    return signals, np.array(band_gaps)


def fill_targets(positions, cash, open_prices, weights, cost_rate):
    values = positions * open_prices
    opening_value = cash + values.sum()
    difference = weights * opening_value - values
    threshold = opening_value * 1e-9
    sells = np.where(difference < -threshold, -difference, 0.0)
    cash_after_sells = cash + sells.sum() * (1 - cost_rate)

    buys = np.where(difference > threshold, difference, 0.0)
    required = buys.sum() * (1 + cost_rate)
    if required > cash_after_sells:
        buys *= cash_after_sells / required
    cash_after_buys = cash_after_sells - buys.sum() * (1 + cost_rate)
    if cash_after_buys < -opening_value * 1e-12:
        raise RuntimeError("Negative cash after simulated fills")
    traded = sells + buys
    positions = np.maximum(0, values - sells + buys) / open_prices
    return (
        positions,
        max(0.0, cash_after_buys),
        traded.sum() / opening_value,
        np.count_nonzero(traded),
    )


def simulate(prices, symbols, signals, config):
    start = pd.Timestamp(config["backtest_start"])
    opens = prices["Open"].loc[start:, symbols]
    closes = prices["Close"].loc[start:, symbols]
    cost_rate = (config["commission_bps"] + config["slippage_bps"]) / 10_000
    cash = config["initial_capital"]
    positions = np.zeros(len(symbols))
    previous_value = cash
    rows = []
    for date, open_prices, close_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover, fills = 0.0, 0
        if date in signals:
            positions, cash, turnover, fills = fill_targets(
                positions, cash, open_prices, signals[date], cost_rate
            )
        value = cash + positions @ close_prices
        rows.append((value / previous_value - 1, turnover, fills))
        previous_value = value
    return pd.DataFrame(rows, index=closes.index, columns=["return", "turnover", "fills"])


def metrics(daily_results, bil_returns):
    returns = daily_results["return"]
    days = len(returns)
    if days < 2:
        raise ValueError("A metrics period needs at least two sessions")
    annualization = 252
    growth = (1 + returns).cumprod().to_numpy()
    peak = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    excess = returns - bil_returns.loc[returns.index]

    def sharpe(series):
        volatility = series.std()
        return float(np.sqrt(annualization) * series.mean() / volatility) if volatility > 0 else None

    return {
        "cagr": float(growth[-1] ** (annualization / days) - 1),
        "ann_vol": float(returns.std() * np.sqrt(annualization)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / peak - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualization / days),
        "n_trades": int(daily_results["fills"].sum()),
    }


def period_metrics(daily_results, bil_returns, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], bil_returns),
        "oos": metrics(daily_results.loc[daily_results.index >= split], bil_returns),
        "full": metrics(daily_results, bil_returns),
    }


def subset_prices(prices, end):
    return {column: frame.loc[frame.index < end] for column, frame in prices.items()}


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if config["signal_lag_sessions"] < 1:
        raise ValueError("The signal lag must be at least one session")
    costs = [config["commission_bps"], config["slippage_bps"]]
    if min(costs) < 0 or sum(costs) >= 10_000:
        raise ValueError("Invalid commission or slippage")
    benchmark, proxy = config["benchmark"], config["risk_free_proxy"]
    symbols = tuple(dict.fromkeys([*config["universe"], benchmark, proxy]))
    tables, fetched_at = fetch_data(symbols, config["data_start"], config["end_exclusive"])
    prices = prepare_prices(tables, benchmark)
    dates = prices["Close"].index
    split = pd.Timestamp(config["oos_start"])
    bil_returns = prices["Close"][proxy].pct_change()
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance Adj Close / Close applied to OHLC, total-return", flush=True)

    lookback = config["lookback_months"]
    is_prices = subset_prices(prices, split)
    is_bil_returns = bil_returns.loc[bil_returns.index < split]
    print("ROBUSTNESS (IS only)", flush=True)
    variants = [
        (f"MEM_{months}m", months, True) for months in config["robustness_lookbacks"]
    ]
    variants.append((f"market_close_{lookback}m", lookback, False))
    param_combos_tried = 0
    for label, months, use_mem in variants:
        variant_signals, _ = make_signals(is_prices, config, months, use_mem=use_mem)
        variant = simulate(is_prices, config["universe"], variant_signals, config)
        param_combos_tried += 1
        print(f"  {label} {json.dumps(metrics(variant, is_bil_returns), allow_nan=False)}", flush=True)

    signals, gaps = make_signals(prices, config, lookback)
    daily_results = simulate(prices, config["universe"], signals, config)
    official = period_metrics(daily_results, bil_returns, split)
    param_combos_tried += 1
    if min(official[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("Expected simulated fills in both IS and OOS")
    benchmark_signal = {daily_results.index[0]: np.ones(1)}
    baseline = simulate(prices, [benchmark], benchmark_signal, config)
    benchmark_results = period_metrics(baseline, bil_returns, split)
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": dates[0].date().isoformat(),
            "end": dates[-1].date().isoformat(),
            "backtest_start": daily_results.index[0].date().isoformat(),
            "oos_start": split.date().isoformat(),
        },
        **official,
        "benchmark": {"ticker": benchmark, **benchmark_results},
    }
    print(f"PARAM_COMBOS_TRIED: {param_combos_tried}")
    print(f"MEM_BAND_SLACK: {int(np.count_nonzero(gaps > 2e-6))}/{len(gaps)} signals; "
          f"median largest gap {np.median(gaps):.2%}; max {gaps.max():.2%} of signal close")
    for period, stats in official.items():
        print(f"{period.upper()}: {json.dumps(stats, allow_nan=False)}")
    print(f"BENCHMARK {benchmark}: {json.dumps(benchmark_results, allow_nan=False)}")
    print("已回测")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

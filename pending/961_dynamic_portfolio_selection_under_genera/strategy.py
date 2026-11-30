"""Rolling log-utility GDA allocation between US equity and Treasury bill ETFs.

Paper: Dynamic portfolio selection under generalized disappointment aversion
(Zongxia Liang, Sheng Wang, Jianming Xia, Fengyi Yuan, 2024).
https://arxiv.org/abs/2401.08323
https://arxiv.org/pdf/2401.08323v2 (equations 4.1–4.2 and Section 4.1)
https://arxiv.org/html/2401.08323v3 (switching-drift comparison)
Paper license: arXiv non-exclusive distribution, https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Author publication listing (license unspecified): https://fy-yuan.github.io/publications/
SciPy numerical library (BSD 3-Clause):
https://github.com/scipy/scipy/blob/main/scipy/optimize/_zeros_py.py
https://github.com/scipy/scipy/blob/main/scipy/integrate/_ivp/ivp.py
https://github.com/scipy/scipy/blob/main/LICENSE.txt
Statsmodels method comparison (BSD 3-Clause):
https://github.com/statsmodels/statsmodels/blob/main/examples/python/markov_regression.py
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
yfinance library (Apache-2.0):
https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
Data source: Yahoo Finance public daily prices and distributions via yfinance.
https://finance.yahoo.com/quote/BIL/history/ (Yahoo's published price-field definitions)
"""

import json
from datetime import datetime, timezone
from math import exp, log, pi, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import ndtr


NORMAL_DENSITY_AT_ZERO = 1.0 / sqrt(2.0 * pi)


# --- DATA FETCH (network) ---
def load_raw_prices(symbols, data_start, backtest_end):
    """Read a cached snapshot or fetch and cache the unmodified yfinance table."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    for symbol in symbols:
        if not symbol.isascii() or not symbol.isalpha() or not symbol.isupper():
            raise ValueError(f"Expected a US ETF symbol, got {symbol!r}")
    cache_path = cache_dir / f"{'-'.join(symbols)}_{data_start}_{backtest_end}_daily.csv"
    if not cache_path.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as scratch_dir:
            yf.set_tz_cache_location(scratch_dir)
            raw = yf.download(
                list(symbols), start=data_start,
                end=(pd.Timestamp(backtest_end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, repair=False,
                keepna=True, ignore_tz=True, progress=False, threads=False, timeout=10,
            )
            required = [(field, symbol) for field in ("Open", "Close") for symbol in symbols]
            if raw.empty or any(column not in raw for column in required):
                raise RuntimeError("Missing public Yahoo Finance price data")
            if raw.loc[:, required].isna().any().any():
                raise RuntimeError("Incomplete Yahoo Finance price data")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            temp_path = Path(scratch_dir) / "snapshot.csv"
            temp_path.write_bytes(f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode())
            temp_path.replace(cache_path)

    with cache_path.open("rb") as snapshot:
        prefix = b"# fetched_at="
        header = snapshot.readline().strip()
        if not header.startswith(prefix):
            raise ValueError("Price snapshot is missing its fetch timestamp")
        fetched_at = header[len(prefix):].decode("ascii")
        if datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError("Price snapshot timestamp requires a timezone")
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def market_inputs(raw, symbols):
    """Build close-to-open and open-to-close factors with ex-date distributions."""
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Expected strictly increasing daily dates")
    opens = raw["Open"].loc[:, list(symbols)]
    closes = raw["Close"].loc[:, list(symbols)]
    distributions = raw["Dividends"].loc[:, list(symbols)]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].loc[:, list(symbols)]
    splits = raw["Stock Splits"].loc[:, list(symbols)]
    if not np.isfinite(splits.to_numpy()).all() or splits.lt(0).any().any():
        raise ValueError("Invalid ETF split data")
    for prices in (opens, closes):
        if not np.isfinite(prices.to_numpy()).all() or prices.le(0).any().any():
            raise ValueError("Each ETF requires a positive open and close on every session")
    if not np.isfinite(distributions.to_numpy()).all() or distributions.lt(0).any().any():
        raise ValueError("Invalid ETF distribution data")

    # Yahoo OHLC and per-share distributions already share the split-adjusted basis.
    # Existing exposure receives the distribution at the ex-date open. New exposure
    # starts after that credit and participates only in the subsequent move.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    gross = overnight * intraday
    risky, defensive = symbols
    return pd.DataFrame({
        "risky_overnight": overnight[risky],
        "defensive_overnight": overnight[defensive],
        "risky_intraday": intraday[risky],
        "defensive_intraday": intraday[defensive],
        "defensive_return": gross[defensive] - 1.0,
        "log_relative": np.log(gross[risky] / gross[defensive]),
    })


def risk_tolerance(volatility, beta, log_delta):
    """Evaluate m(x) in the log-utility case of the paper's equation (4.1)."""
    if volatility <= 0.0 or beta == 0.0:
        return 1.0

    def threshold_residual(log_threshold):
        z = log_threshold / volatility
        density = NORMAL_DENSITY_AT_ZERO * exp(-0.5 * z * z)
        return (log_threshold - log_delta
                + beta * (log_threshold * ndtr(z) + volatility * density))

    # For delta < 1 the log-threshold is negative and the normal density is bounded.
    lower = log_delta - beta * volatility * NORMAL_DENSITY_AT_ZERO
    log_threshold = brentq(threshold_residual, lower, log_delta)
    z = log_threshold / volatility
    density = NORMAL_DENSITY_AT_ZERO * exp(-0.5 * z * z)
    return volatility / (volatility + beta * density / (1.0 + beta * ndtr(z)))


def equilibrium_weight(drift, variance, horizon_years, beta, log_delta):
    """Solve the frozen-coefficient equation, then apply long-only bounds."""
    if variance <= 0 or not np.isfinite(variance) or not np.isfinite(drift):
        raise ValueError("The rolling window must produce finite drift and positive variance")
    if drift <= 0:
        return 0.0
    merton_weight = drift / variance
    if beta == 0.0:
        return min(merton_weight, 1.0)
    # Reverse time and scale it by lambda squared. The terminal variance is zero.
    risk_time = horizon_years * drift**2 / variance

    def variance_rate(_, state):
        volatility = sqrt(max(0.0, state[0]))
        return [risk_tolerance(volatility, beta, log_delta)**2]

    solution = solve_ivp(variance_rate, (0.0, risk_time), [0.0], rtol=1e-8, atol=1e-11)
    if not solution.success:
        raise RuntimeError(f"GDA variance integration failed: {solution.message}")
    tolerance = risk_tolerance(sqrt(solution.y[0, -1]), beta, log_delta)
    return min(merton_weight * tolerance, 1.0)


def make_targets(market, start, params):
    """Schedule monthly fills and source each target from a strictly earlier close."""
    lookback = params["lookback_sessions"]
    lag = params["lag_sessions"]
    annualization = params["sessions_per_year"]
    horizon = params["horizon_years"]
    beta, delta = params["beta"], params["delta"]
    if (not isinstance(lag, int) or lag < 1 or lookback < 2 or annualization <= 0
            or horizon <= 0 or beta < 0 or not 0 < delta < 1):
        raise ValueError("Invalid GDA or strictly lagged signal parameters")
    log_delta = log(delta)

    dates = market.index
    start_row = dates.get_loc(pd.Timestamp(start))
    if start_row - lag < lookback:
        raise ValueError("Insufficient history for the initial lagged signal")
    months = dates.to_period("M")
    fill_rows = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    fill_rows = np.r_[start_row, fill_rows[fill_rows > start_row]]
    signal_rows = fill_rows - lag

    history = market["log_relative"].rolling(lookback, min_periods=lookback)
    variance = history.var().iloc[signal_rows].to_numpy() * annualization
    drift = history.mean().iloc[signal_rows].to_numpy() * annualization + 0.5 * variance
    targets = pd.Series(np.nan, index=dates[start_row:], dtype=float)
    targets.loc[dates[fill_rows]] = [
        equilibrium_weight(mu, var, horizon, beta, log_delta)
        for mu, var in zip(drift, variance, strict=True)
    ]
    return targets


def exchange_at_open(positions, target, friction):
    """Fund the buy from net sale proceeds and hit the post-cost target weight."""
    value = positions.sum()
    gap = target * value - positions[0]
    traded = np.zeros(2)
    if abs(gap) <= 1e-12 * value:
        return positions, traded

    buy = 0 if gap > 0 else 1
    sell = 1 - buy
    buy_weight = target if buy == 0 else 1.0 - target
    proceeds_ratio = (1.0 - friction) / (1.0 + friction)
    sell_value = min(positions[sell], abs(gap) / (
        proceeds_ratio + buy_weight * (1.0 - proceeds_ratio)
    ))
    traded[sell] = -sell_value
    traded[buy] = proceeds_ratio * sell_value
    return positions + traded, traded


def simulate(market, targets, friction):
    market = market.loc[targets.index]
    overnight = market[["risky_overnight", "defensive_overnight"]].to_numpy()
    intraday = market[["risky_intraday", "defensive_intraday"]].to_numpy()
    positions = np.zeros(2)
    previous_value = 1.0
    rows = []
    if not np.isfinite(targets.iloc[0]) or not 0 <= friction < 1:
        raise ValueError("Expected an initial allocation at the first open and valid costs")

    for day, target in enumerate(targets):
        if day == 0:
            open_value = 1.0
            traded = np.array([target, 1.0 - target]) / (1.0 + friction)
            positions = traded.copy()
        else:
            positions *= overnight[day]
            open_value = positions.sum()
            traded = np.zeros(2)
            if np.isfinite(target):
                positions, traded = exchange_at_open(positions, target, friction)

        gross_traded = np.abs(traded).sum()
        if (positions.min() < 0 or not np.isclose(
                positions.sum() + friction * gross_traded, open_value,
                rtol=1e-12, atol=0.0)):
            raise RuntimeError("Open fills violate the no-borrowing funding constraint")

        positions *= intraday[day]
        close_value = positions.sum()
        rows.append((close_value / previous_value - 1.0, gross_traded / open_value,
                     int(np.count_nonzero(traded)), traded[0]))
        previous_value = close_value

    daily_results = pd.DataFrame(rows, index=targets.index,
                                 columns=["return", "turnover", "n_trades", "risky_fill"])
    daily_results["reference_return"] = market["defensive_return"]
    daily_results.loc[targets.index[0], "reference_return"] = intraday[0, 1] - 1.0
    return daily_results


def metrics(daily_results, annualization):
    returns = daily_results["return"]
    curve = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    excess = returns - daily_results["reference_return"]

    def sharpe(series):
        std = series.std(ddof=1)
        return float(series.mean() / std * sqrt(annualization)) if std > 0 else None

    return {
        "cagr": float(curve[-1]**(annualization / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * sqrt(annualization)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((curve / np.maximum.accumulate(curve) - 1.0).min()),
        "total_return": float(curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, is_end, annualization):
    return {
        "is": metrics(daily_results.loc[:is_end], annualization),
        "oos": metrics(daily_results.loc[daily_results.index > pd.Timestamp(is_end)], annualization),
        "full": metrics(daily_results, annualization),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    universe, dates = config["universe"], config["dates"]
    symbols = (universe["risky"], universe["defensive"])
    if symbols[0] == symbols[1] or symbols[1] != "BIL":
        raise ValueError("Use two distinct ETFs with BIL as the defensive reference")
    data_start, start, is_end, end = (
        dates[key] for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    params = config["signal"]
    annualization = params["sessions_per_year"]
    cost = config["execution"]["cost_bps"]
    slippage = config["execution"]["slippage_bps"]
    if not (data_start < start < is_end < end and cost >= 0 and slippage >= 0):
        raise ValueError("Invalid sample dates or cost settings")
    friction = (cost + slippage) / 10_000.0

    raw, fetched_at = load_raw_prices(symbols, data_start, end)
    market = market_inputs(raw.loc[data_start:end], symbols)
    if any(pd.Timestamp(day) not in market.index for day in (start, is_end, end)):
        raise ValueError("Yahoo Finance snapshot does not cover the configured sample dates")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; Yahoo split-adjusted OHLC plus ex-date distributions")

    # Use only IS rows for sensitivity runs and leave the official parameters fixed.
    is_market = market.loc[:is_end]
    variants = config["robustness"]
    print("ROBUSTNESS (IS only)")
    for variant in variants:
        variant_params = params | {key: value for key, value in variant.items() if key != "name"}
        variant_targets = make_targets(is_market, start, variant_params)
        variant_daily = simulate(is_market, variant_targets, friction)
        print(f"{variant['name']}: {json.dumps(metrics(variant_daily, annualization), allow_nan=False)}")
    targets = make_targets(market, start, params)
    daily_results = simulate(market, targets, friction)
    risky_fills = int(daily_results["risky_fill"].ne(0).sum())
    if not risky_fills:
        raise RuntimeError("The official specification produced no risky ETF trades")
    benchmark_targets = pd.Series(np.nan, index=targets.index, dtype=float)
    benchmark_targets.iloc[0] = 1.0
    benchmark_daily = simulate(market, benchmark_targets, friction)
    official = period_metrics(daily_results, is_end, annualization)
    benchmark = period_metrics(benchmark_daily, is_end, annualization)

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print(f"已回测 · 确有交易 · {symbols[0]} fills: {risky_fills}")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(official[label], allow_nan=False)}")
        print(f"BENCHMARK {symbols[0]} {label.upper()}: {json.dumps(benchmark[label], allow_nan=False)}")
    result = {
        "strategy": config["strategy"],
        "data_range": [targets.index[0].date().isoformat(), targets.index[-1].date().isoformat()],
        **official,
        "benchmark": {"symbol": symbols[0], **benchmark},
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

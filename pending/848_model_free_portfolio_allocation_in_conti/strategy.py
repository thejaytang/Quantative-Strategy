"""C487: discrete universal allocation over path-dependent portfolios.

Paper: Model-free portfolio allocation in continuous-time, Henry Chiu, 2024
(CC BY 4.0), https://arxiv.org/abs/2411.05470
2024 full text: https://arxiv.org/html/2411.05470v1
Revised full text (CC BY 4.0): https://arxiv.org/html/2411.05470v4
Open-source references, consulted for ideas:
- Marigold/universal-portfolios, Feedback MIT License (FMIT):
  https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/up.py
  https://pypi.org/project/universal-portfolios/
  https://raw.githubusercontent.com/Marigold/universal-portfolios/master/LICENSE
- OLPS toolbox, Apache-2.0: https://github.com/OLPS/OLPS
  https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_run.m
  https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_expert.m
- Quant-trading ETF comparison notebook, Feedback MIT License (FMIT):
  https://github.com/gsamarakoon/Quant-trading/blob/master/OLPS_Comparison.ipynb
  https://raw.githubusercontent.com/gsamarakoon/Quant-trading/master/LICENSE
- Andrew Charles Jones's Cover tutorial, no repository license found:
  https://github.com/andrewcharlesjones/universal_portfolios
- Universal Portfolio Framework, MIT per indexed project README:
  https://github.com/AdrianRasoOnGit/universal-portfolio-framework
Data source: free Yahoo Finance daily ETF prices and distributions via yfinance.
"""

from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


ANNUAL_SESSIONS = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), "
    "forward total-return units with ex-date open reinvestment"
)


# --- DATA FETCH (network) ---
def fetch_raw_table(tickers, start, end):
    """Cache unfiltered yfinance output as CSV and return the raw table."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbols = "_".join(sorted(tickers))
    cache_path = cache_dir / f"yahoo_daily_{symbols}_{start:%Y%m%d}_{end:%Y%m%d}.csv"
    if cache_path.exists():
        snapshot = cache_path.read_bytes()
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as client_cache:
            yf.set_tz_cache_location(client_cache)
            raw = yf.download(
                tickers,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                actions=True,
                auto_adjust=False,
                repair=False,
                keepna=True,
                ignore_tz=True,
                timeout=10,
                progress=False,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars.")
        check_market_fields(raw, tickers, start, end)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        raw_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        snapshot = f"# fetched_at={fetched_at}\n".encode("ascii") + raw_bytes
        with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
            pending_path = Path(pending.name)
            try:
                pending.write(snapshot)
                pending.close()
                pending_path.replace(cache_path)
            finally:
                pending_path.unlink(missing_ok=True)

    header, raw_bytes = snapshot.split(b"\n", maxsplit=1)
    if not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {cache_path}.")
    fetched_at = header.removeprefix(b"# fetched_at=").decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(raw_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def check_market_fields(raw, tickers, start, end):
    if (
        not isinstance(raw.index, pd.DatetimeIndex)
        or not raw.index.is_unique
        or not raw.index.is_monotonic_increasing
        or len(raw) < 2
        or raw.index[0] != start
        or raw.index[-1] != end
    ):
        raise ValueError("Daily bars must cover both configured endpoints in order.")
    for field in ("Open", "Close", "Dividends", "Stock Splits"):
        columns = [(field, ticker) for ticker in tickers]
        values = raw.reindex(columns=columns).to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise ValueError(f"Missing or non-finite Yahoo {field} across requested ETFs.")
        if field in ("Open", "Close") and np.any(values <= 0):
            raise ValueError(f"Yahoo {field} must be positive.")
        if field in ("Dividends", "Stock Splits") and np.any(values < 0):
            raise ValueError(f"Yahoo {field} must be nonnegative.")


def total_return_prices(raw, tickers):
    opens = raw["Open"][tickers]
    closes = raw["Close"][tickers]
    distributions = raw["Dividends"][tickers].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        columns = raw["Capital Gains"].columns.intersection(tickers)
        gains = raw["Capital Gains"][columns]
        if not np.isfinite(gains.to_numpy()).all() or (gains < 0).any().any():
            raise ValueError("Invalid Yahoo capital gains.")
        distributions[columns] += gains

    # Both quote fields already reflect splits. Reinvest distributions forward
    # from the ex-date open. The initial units have no prior entitlement.
    reinvestment = 1.0 + distributions / opens
    reinvestment.iloc[0] = 1.0
    scale = reinvestment.cumprod() / opens.iloc[0]
    return opens * scale, closes * scale


def simplex_quadrature(order):
    """Uniform prior on (equal rebalance, buy and hold, remaining cash)."""
    nodes, weights = np.polynomial.legendre.leggauss(order)
    unit = (nodes + 1.0) / 2.0
    equal, v = np.meshgrid(unit, unit, indexing="ij")
    buy_and_hold = (1.0 - equal) * v
    prior = np.outer(weights / 2.0, weights / 2.0) * (2.0 * (1.0 - equal))
    mixtures = np.column_stack((equal.ravel(), buy_and_hold.ravel()))
    prior = prior.ravel()
    return mixtures, prior / prior.sum()


def model_inputs(opens, closes, order):
    # Both price paths are normalized to 1 at the initial open.
    hold_open = opens / opens.sum(axis=1, keepdims=True)
    hold_close = closes / closes.sum(axis=1, keepdims=True)
    open_returns = opens[1:] / opens[:-1] - 1.0
    intraday_returns = closes / opens - 1.0
    completed = np.column_stack((
        open_returns.mean(axis=1), (hold_open[:-1] * open_returns).sum(axis=1),
    ))
    partial = np.column_stack((
        intraday_returns.mean(axis=1), (hold_open * intraday_returns).sum(axis=1),
    ))

    mixtures, prior = simplex_quadrature(order)
    completed_log = np.log1p(completed @ mixtures.T)
    through_open = np.vstack((np.zeros(len(prior)), completed_log.cumsum(axis=0)))
    open_to_close_log = np.log1p(partial @ mixtures.T)
    return hold_close, mixtures, prior, through_open, open_to_close_log


def close_targets(inputs, lookback):
    hold_close, mixtures, prior, through_open, open_to_close_log = inputs
    window_start = np.zeros(len(through_open), dtype=int)
    if lookback is not None:
        window_start = np.maximum(np.arange(len(through_open)) - lookback, 0)
    # Complete open-to-open intervals plus the signal day's partial interval.
    scores = through_open - through_open[window_start] + open_to_close_log
    scores += np.log(prior)
    masses = np.exp(scores - scores.max(axis=1, keepdims=True))
    mixtures_at_close = (masses @ mixtures) / masses.sum(axis=1, keepdims=True)
    return mixtures_at_close[:, :1] / hold_close.shape[1] + mixtures_at_close[:, 1:] * hold_close


def rebalance(open_prices, positions, cash, target, friction):
    before = positions * open_prices
    open_value = cash + before.sum()
    # Solve V + friction * sum(abs(V * target - before)) = open_value.
    # Keep the feasible side of the bracket so buys are funded by cash and sales.
    lower, upper = 0.0, open_value
    for _ in range(52):
        mid = (lower + upper) / 2.0
        spend = mid + friction * np.abs(mid * target - before).sum()
        if spend <= open_value:
            lower = mid
        else:
            upper = mid
    after = lower * target
    changes = np.abs(after - before)
    gross_traded = changes.sum()
    residual = open_value - (lower + friction * gross_traded)
    cash = lower * (1.0 - target.sum()) + residual
    if cash < 0 or np.any(after < 0):
        raise RuntimeError("Opening rebalance violated the cash or long-only constraint.")
    return after / open_prices, cash, gross_traded / open_value, np.count_nonzero(changes > open_value * 1e-10)


def simulate(open_prices, close_prices, targets, first, cadence, lag, friction):
    cash, previous_value = 1.0, 1.0
    positions = np.zeros(open_prices.shape[1])
    daily_results = []
    for session in range(first, len(open_prices)):
        turnover, trades = 0.0, 0
        if (session - first) % cadence == 0:
            positions, cash, turnover, trades = rebalance(
                open_prices[session], positions, cash, targets[session - lag], friction,
            )
        value = cash + positions @ close_prices[session]
        daily_results.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(daily_results, columns=["return", "turnover", "n_trades", "cash"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1.0 + returns)))
    excess = returns - risk_free
    ann_factor = np.sqrt(ANNUAL_SESSIONS)
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1.0),
        "ann_vol": float(daily_vol * ann_factor),
        "sharpe": float(returns.mean() / daily_vol * ann_factor) if daily_vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * ann_factor) if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * ANNUAL_SESSIONS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, n_is):
    periods = {"is": slice(0, n_is), "oos": slice(n_is, None), "full": slice(None)}
    return {
        name: metrics(daily_results.iloc[period], risk_free[period])
        for name, period in periods.items()
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    tickers = [*universe, risk_free_ticker]
    public_etfs = {"SPY", "EFA", "IWM", "TLT", "IEF", "GLD", "SLV", "VNQ"}
    if risk_free_ticker != "BIL" or not set(universe) <= public_etfs or len(universe) != len(set(universe)) or len(universe) < 2:
        raise ValueError("Use distinct US-listed equity, Treasury, or metals ETFs from the supported set, with BIL for reporting.")

    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start_date", "is_end", "end_date")
    )
    lag = config["signal_lag_sessions"]
    cadence = config["rebalance_every_sessions"]
    fee_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    friction = (fee_bps + slippage_bps) / 10_000.0
    lookback = config["model"]["lookback_sessions"]
    order = config["model"]["quadrature_order"]
    variants = config["robustness"]
    lookbacks = [lookback, *variants["lookback_sessions"]]
    stressed_friction = friction * variants["friction_multiplier"]
    if (
        not data_start < start <= is_end < end
        or min(lag, cadence, *lookbacks) < 1
        or not 2 <= order <= 32
        or min(fee_bps, slippage_bps) < 0
        or not 0 <= friction <= stressed_friction < 1
    ):
        raise ValueError("Invalid date order, lag, cadence, model settings, or friction.")

    raw, fetched_at = fetch_raw_table(tickers, data_start, end)
    check_market_fields(raw, tickers, data_start, end)
    opens, closes = total_return_prices(raw, tickers)
    first = int(closes.index.get_loc(start))
    is_stop = int(closes.index.get_loc(is_end)) + 1
    n_is = is_stop - first
    if first - lag < max(lookbacks) or min(n_is, len(closes) - is_stop) < 2:
        raise ValueError("Insufficient warm-up or IS/OOS data for configured dates.")

    open_prices = opens[universe].to_numpy()
    close_prices = closes[universe].to_numpy()
    risk_free = closes[risk_free_ticker].pct_change().iloc[first:].to_numpy(copy=True)
    # The strategy begins at the first open, so the proxy starts at that open too.
    risk_free[0] = closes[risk_free_ticker].iat[first] / opens[risk_free_ticker].iat[first] - 1.0

    # Robustness sees only the IS slice, including its earlier warm-up rows.
    is_open, is_close = open_prices[:is_stop], close_prices[:is_stop]
    is_inputs = model_inputs(is_open, is_close, order)
    trials = 1
    sensitivity = {}
    for window in variants["lookback_sessions"]:
        targets = close_targets(is_inputs, window)
        results = simulate(is_open, is_close, targets, first, cadence, lag, friction)
        sensitivity[f"lookback_{window}"] = metrics(results, risk_free[:n_is])
        trials += 1
    if variants["expanding_window"]:
        targets = close_targets(is_inputs, None)
        results = simulate(is_open, is_close, targets, first, cadence, lag, friction)
        sensitivity["expanding_window"] = metrics(results, risk_free[:n_is])
        trials += 1
    if stressed_friction > friction:
        targets = close_targets(is_inputs, lookback)
        results = simulate(is_open, is_close, targets, first, cadence, lag, stressed_friction)
        sensitivity[f"friction_{stressed_friction * 10_000:g}_bps"] = metrics(results, risk_free[:n_is])
        trials += 1

    inputs = model_inputs(open_prices, close_prices, order)
    targets = close_targets(inputs, lookback)
    official = simulate(open_prices, close_prices, targets, first, cadence, lag, friction)
    # Benchmark fixes the mix to the mean of the uniform prior, including cash.
    hold_close = inputs[0]
    fixed_targets = (hold_close + 1.0 / len(universe)) / 3.0
    benchmark = simulate(open_prices, close_prices, fixed_targets, first, cadence, lag, friction)
    official_metrics = period_metrics(official, risk_free, n_is)
    benchmark_metrics = period_metrics(benchmark, risk_free, n_is)
    if official_metrics["is"]["n_trades"] <= 0 or official_metrics["oos"]["n_trades"] <= 0:
        raise RuntimeError("The official run requires fills in both periods.")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("ROBUSTNESS (IS only): " + json.dumps(sensitivity, allow_nan=False))
    for name, values in official_metrics.items():
        print(f"{name.upper()}: " + json.dumps(values, allow_nan=False))
    print("BENCHMARK (fixed uniform-prior blend): " + json.dumps(benchmark_metrics, allow_nan=False))
    result = {
        "strategy": config["strategy"],
        "data_range": f"{start.date()} to {end.date()}",
        **official_metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

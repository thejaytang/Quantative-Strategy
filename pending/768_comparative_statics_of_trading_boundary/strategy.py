"""C310 finite-horizon portfolio selection with proportional transaction costs.

Paper (2024): https://arxiv.org/abs/2412.13669
Discrete Bellman and integration reference: https://arxiv.org/html/2003.01809
Related implementations consulted for ideas, with independently written code:
https://stanford.edu/~boyd/papers/ce_merton.html
https://gist.github.com/moehle/562ce94ebef52f70bacee093ef7b5cba (license unstated)
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Python/PortfolioRebalanceOnCustomFuncRegressionAlgorithm.py (Apache-2.0)
https://pypi.org/project/portfolio-forecast/0.1.0/#files (MIT)
"""

import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from numpy.polynomial.hermite import hermgauss


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False; split-adjusted Open/Close, "
    "distributions separately credited at the ex-date close; "
    "^IRX close is an unadjusted yield quote"
)


def fetch_history(ticker, start, end, fields):
    """Cache each Yahoo snapshot atomically with its acquisition timestamp."""
    key = ticker.replace("^", "index-")
    path = CACHE / f"{key}_{start.date()}_{end.date()}_daily_v1.csv"
    if path.is_file():
        with path.open() as handle:
            fetched = datetime.fromisoformat(handle.readline().removeprefix("# ").strip())
            data = pd.read_csv(handle, index_col="Date", parse_dates=["Date"])
    else:
        for attempt in range(3):
            data = yf.Ticker(ticker).history(
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                timeout=15,
            )
            if not data.empty:
                break
        else:
            raise RuntimeError(f"No Yahoo daily history for {ticker}")

        data.index = pd.DatetimeIndex(data.index).tz_localize(None).normalize()
        data.index.name = "Date"
        if "Capital Gains" in fields and "Capital Gains" not in data:
            data["Capital Gains"] = 0.0
        data = data.loc[:, list(fields)]
        fetched = datetime.now(timezone.utc)
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(f"# {fetched.isoformat()}\n")
            data.to_csv(handle)
        temporary.replace(path)

    data.index = data.index.astype("datetime64[ns]")
    if not data.index.is_monotonic_increasing or not data.index.is_unique:
        raise ValueError(f"Yahoo daily dates are out of order or duplicated for {ticker}")
    return data.loc[start:end, list(fields)], fetched


def prepare_market(prices, quotes, rate_config):
    """Align a quote only after its configured publication buffer."""
    market = prices.rename(columns={"Open": "open", "Close": "close"}).loc[:, ["open", "close"]]
    if not np.isfinite(market).all().all() or (market <= 0).any().any():
        raise ValueError("Missing or nonpositive SPY price")
    market["distribution"] = prices["Dividends"] + prices["Capital Gains"]
    if not np.isfinite(market["distribution"]).all() or (market["distribution"] < 0).any():
        raise ValueError("Invalid Yahoo distribution")

    rate = quotes["Close"].dropna().rename("discount_pct").to_frame()
    rate["quote_date"] = rate.index
    lag_days = rate_config["min_lag_calendar_days"]
    age_days = rate_config["max_age_calendar_days"]
    if not 1 <= lag_days <= age_days:
        raise ValueError("Cash-rate availability lag must be positive and within the age limit")
    rate.index += pd.Timedelta(days=lag_days)
    available = pd.merge_asof(
        market, rate, left_index=True, right_index=True,
        tolerance=pd.Timedelta(days=age_days - lag_days),
        direction="backward",
    )
    quote_age = (available.index - available["quote_date"]).dt.days.dropna()
    if not quote_age.between(lag_days, age_days).all():
        raise RuntimeError("Cash quote violates the availability rule")

    # Convert a 91-day bank-discount quote into a log gross return per session.
    bill_price_per_dollar = 1.0 - available["discount_pct"] / 100.0 * 91.0 / 360.0
    if (bill_price_per_dollar <= 0).any():
        raise ValueError("Nonpositive implied T-bill price")
    available["cash_log_at_close"] = -np.log(bill_price_per_dollar) * 365.0 / 91.0 / SESSIONS_PER_YEAR
    available["cash_return"] = np.expm1(available["cash_log_at_close"].shift(1))
    available["stock_log_return"] = np.log(
        (available["close"] + available["distribution"]) / available["close"].shift(1)
    )
    return available


def friction(execution):
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    if min(cost, slippage) < 0 or not 0 <= cost + slippage < 10_000:
        raise ValueError("Costs and slippage must be nonnegative, with total below 100%")
    return (cost + slippage) / 10_000.0


def solve_boundaries(mean_log, vol_log, cash_log, model, cost):
    """Return the buy and sell target weights for each remaining session count."""
    grid = np.linspace(0.0, 1.0, model["weight_grid_points"])
    steps = model["horizon_sessions"]
    power = 1.0 - model["risk_aversion"]
    nodes, probabilities = hermgauss(model["quadrature_nodes"])
    probabilities /= np.sqrt(np.pi)
    risky_gross = np.exp(mean_log + np.sqrt(2.0) * vol_log * nodes)[:, None]
    cash_gross = np.exp(cash_log)
    gross = (1.0 - grid) * cash_gross + grid * risky_gross
    log_gross = np.log(gross)
    next_weight = np.clip(grid * risky_gross / gross, 0.0, 1.0)

    # Precompute linear interpolation for continuation values at drifted weights.
    grid_coordinate = next_weight * (len(grid) - 1)
    left = np.minimum(grid_coordinate.astype(int), len(grid) - 2)
    fraction = grid_coordinate - left
    left_scale = 1.0 - fraction
    right = left + 1
    node_weights = probabilities[:, None]

    buy_adjustment = np.log1p(cost * grid)
    sell_adjustment = np.log1p(-cost * grid)
    value = sell_adjustment.copy()  # Terminal utility is based on liquidation.
    bounds = np.full((steps + 1, 2), np.nan)
    for remaining in range(1, steps + 1):
        with_growth = log_gross + left_scale * value[left] + fraction * value[right]
        if power == 0.0:
            continuation = np.sum(node_weights * with_growth, axis=0)
        else:
            exponent = power * with_growth
            offset = exponent.max(axis=0)
            expectation = np.sum(node_weights * np.exp(exponent - offset), axis=0)
            continuation = (np.log(expectation) + offset) / power

        # The trade wealth ratio factors into a function of the current weight
        # divided by a function of the destination weight, separately by side.
        buy_value = continuation - buy_adjustment
        sell_value = continuation - sell_adjustment
        lower = grid[np.argmax(buy_value)]
        upper = grid[len(grid) - 1 - np.argmax(sell_value[::-1])]
        if lower > upper:
            raise RuntimeError("Crossed buy and sell boundaries")
        bounds[remaining] = lower, upper

        best_buy = np.maximum.accumulate(buy_value[::-1])[::-1] + buy_adjustment
        best_sell = np.maximum.accumulate(sell_value) + sell_adjustment
        value = np.maximum(best_buy, best_sell)
        value -= value[0]  # Adding a constant to log certainty equivalents preserves the policy.
    return bounds


def make_signals(market, model, execution):
    """Calibrate on each month's first close and time-index the resulting policy."""
    returns = market["stock_log_return"].rolling(model["lookback_sessions"])
    mean, vol = returns.mean().to_numpy(), returns.std(ddof=1).to_numpy()
    cash_log = market["cash_log_at_close"].to_numpy()
    lag = execution["lag_sessions"]
    horizon = model["horizon_sessions"]
    cost = friction(execution)
    if not 1 <= lag <= horizon or model["weight_grid_points"] < 2:
        raise ValueError("Invalid execution lag, planning horizon or weight grid")
    if model["risk_aversion"] <= 0 or model["lookback_sessions"] < 2:
        raise ValueError("Risk aversion and the rolling lookback must be positive")

    bands = np.full((len(market), 2), np.nan)
    previous_month = None
    curve = None
    for i, date in enumerate(market.index):
        month = (date.year, date.month)
        if month != previous_month:
            curve = None
            previous_month = month
        if not np.isfinite(cash_log[i]):
            continue
        if curve is None:
            if not np.isfinite(mean[i]) or not np.isfinite(vol[i]):
                continue
            curve = solve_boundaries(mean[i], vol[i], cash_log[i], model, cost)
            calibration = i

        remaining = max(1, horizon - (i - calibration) - (lag - 1))
        bands[i] = curve[remaining]
    return bands


def fill_at_open(cash, units, opening, side, target, cost):
    """Solve for the post-cost target using the open and available quantities."""
    risky_value = units * opening
    before = cash + risky_value
    nominal = 0.0
    if side == 1:
        buy_amount = (target * before - risky_value) / (1.0 + target * cost)
        nominal = min(cash / (1.0 + cost), max(0.0, buy_amount))
    elif side == -1:
        sell_amount = (risky_value - target * before) / (1.0 - target * cost)
        nominal = -min(risky_value, max(0.0, sell_amount))
    fee = abs(nominal) * cost
    cash -= nominal + fee
    units += nominal / opening
    if cash < -1e-12 * before or units * opening < -1e-12 * before:
        raise RuntimeError("A simulated fill created negative cash or shares")
    return max(cash, 0.0), max(units, 0.0), nominal, fee, before


def simulate(market, bands, start, execution):
    lag = execution["lag_sessions"]
    cost = friction(execution)
    first = market.index.searchsorted(start)
    if first < lag or first >= len(market):
        raise ValueError("Insufficient history for the requested simulation dates")

    opening, closing = market["open"].to_numpy(), market["close"].to_numpy()
    distributions = market["distribution"].to_numpy()
    cash_returns = market["cash_return"].to_numpy()
    if not np.isfinite(cash_returns[first:]).all():
        raise ValueError("Missing cash proxy in the simulation interval")
    if not np.isfinite(bands[first - lag]).all():
        raise ValueError("No opening signal or insufficient warm-up history")

    cash, units, last_value = 1.0, 0.0, 1.0
    queue = {}
    rows = []
    for i in range(first - lag, len(market)):
        if i >= first:
            start_units = units
            cash *= 1.0 + cash_returns[i]
            signal_index, side, target = queue.pop(i, (-1, 0, 0.0))
            if side and i - signal_index != lag:
                raise RuntimeError("Wrong signal-to-fill lag")
            cash, units, nominal, fee, before = fill_at_open(
                cash, units, opening[i], side, target, cost,
            )
            cash += start_units * distributions[i]
            value = cash + units * closing[i]
            rows.append((value / last_value - 1.0, cash_returns[i], abs(nominal) / before,
                         int(nominal != 0.0), nominal / opening[i], fee, cash))
            last_value = value

        low, high = bands[i]
        if not np.isfinite(low) or i + lag >= len(market):
            continue
        value_at_close = units * closing[i]
        weight = value_at_close / (cash + value_at_close)
        if weight < low - 1e-12:
            queue[i + lag] = (i, 1, low)
        elif weight > high + 1e-12:
            queue[i + lag] = (i, -1, high)

    return pd.DataFrame(
        rows, index=market.index[first:],
        columns=["return", "cash_return", "turnover", "trades", "fill_units", "friction", "cash"],
    )


def metrics(daily):
    returns = daily["return"].to_numpy()
    excess = returns - daily["cash_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all() or np.any(returns <= -1.0):
        raise ValueError("Invalid or empty return sample")
    path = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() * annualizer / vol) if vol > 1e-12 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_vol) if excess_vol > 1e-12 else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def summarize(daily, split):
    return {
        "is": metrics(daily.loc[:split]),
        "oos": metrics(daily.loc[daily.index > split]),
        "full": metrics(daily),
    }


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    warmup, start, split, end = (
        pd.Timestamp(cfg["dates"][key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    if not warmup < start <= split < end:
        raise ValueError("Warm-up, start, IS split and end are out of order")
    model, execution = cfg["model"], cfg["execution"]
    risky, cash_rate = (cfg["universe"][key] for key in ("risky", "cash_rate"))
    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="yf-", dir=CACHE) as temporary:
        yf.set_tz_cache_location(temporary)
        prices, prices_fetched = fetch_history(risky, warmup, end, PRICE_FIELDS)
        quotes, quotes_fetched = fetch_history(cash_rate, warmup, end, ("Close",))

    if prices.empty or prices.index[-1] != end or start not in prices.index or split not in prices.index:
        raise ValueError("Configured sample endpoints are missing from the Yahoo snapshot")

    print(f"DATA_FETCHED_AT: {max(prices_fetched, quotes_fetched).isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    # Alternative configurations see only the warm-up and IS portion of both inputs.
    is_market = prepare_market(prices.loc[:split], quotes.loc[:split], cfg["cash_rate"])
    is_bands = make_signals(is_market, model, execution)
    is_daily = simulate(is_market, is_bands, start, execution)
    print("ROBUSTNESS (IS only):", flush=True)
    print(f"  default: {json.dumps(metrics(is_daily), allow_nan=False)}", flush=True)
    trials = 1
    for variant in cfg["robustness"]:
        varied_model = model | variant.get("model", {})
        varied_execution = execution | variant.get("execution", {})
        bands = make_signals(is_market, varied_model, varied_execution)
        alternative = simulate(is_market, bands, start, varied_execution)
        print(f"  {variant['label']}: {json.dumps(metrics(alternative), allow_nan=False)}", flush=True)
        trials += 1

    market = prepare_market(prices, quotes, cfg["cash_rate"])
    bands = make_signals(market, model, execution)
    daily_results = simulate(market, bands, start, execution)
    if not np.array_equal(is_bands, bands[:len(is_market)], equal_nan=True):
        raise RuntimeError("Full sample changed the IS signal history")
    pd.testing.assert_frame_equal(is_daily, daily_results.loc[:split], check_exact=True)

    benchmark_bands = np.full_like(bands, np.nan)
    first_signal = market.index.searchsorted(start) - execution["lag_sessions"]
    benchmark_bands[first_signal] = 1.0, 1.0
    benchmark_daily = simulate(market, benchmark_bands, start, execution)
    periods = summarize(daily_results, split)
    benchmark = {"name": f"{risky} buy and hold", **summarize(benchmark_daily, split)}
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("The default strategy must have fills in both samples")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOKAHEAD_CHECK: lagged close signals, prior-date cash quotes, "
          "split-adjusted open and explicit ex-date cash, and exact IS prefix agreement")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    result = {
        "strategy": cfg["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **periods,
        "benchmark": benchmark,
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


def stop_on_deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded its 14-minute execution budget")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

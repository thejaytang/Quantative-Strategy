"""C473. Sign-separated multiscale dependence for commodity ETF pairs.

Paper: Dissecting Multifractal detrended cross-correlation analysis,
Borko Stosic, Tatijana Stosic (2024), https://arxiv.org/abs/2406.19406
(CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
Research references, with no source code copied:
- MFDCCALIB (MIT), https://github.com/borkostosic/MFDCCALIB
- fathon (GPL-3.0), https://github.com/stfbnc/fathon and
  https://pypi.org/project/fathon/
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted OHLC with forward total-return reinvestment "
    "of Yahoo distributions at the ex-date open (yfinance auto_adjust=False)"
)


@dataclass(frozen=True)
class Model:
    lookback: int
    box_sizes: list[int]
    moment_orders: list[float]
    min_sign_balance: float
    min_scaling_r2: float
    entry_z: float
    exit_z: float
    max_weeks: int


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    commission_bps: float
    slippage_bps: float


# --- DATA FETCH (network) ---
def load_raw_prices(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_path = cache_dir / f"yahoo_{start.date()}_{end.date()}_{'-'.join(symbols)}.csv"
    if cache_path.exists():
        with cache_path.open(encoding="utf-8", newline="") as source:
            stamp = source.readline().rstrip("\r\n")
            if not stamp.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {cache_path}")
            raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return raw, stamp.removeprefix("# fetched_at=")

    # Isolate yfinance's transient timezone and anonymous session cache.
    with TemporaryDirectory(dir=cache_dir) as staging:
        yf.set_tz_cache_location(staging)
        raw = yf.download(
            symbols, start=str(start.date()),
            end=str((end + pd.Timedelta(days=1)).date()),
            interval="1d", auto_adjust=False, actions=True, repair=False,
            keepna=True, ignore_tz=True, progress=False, threads=False, timeout=8,
            multi_level_index=True,
        )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily prices")
        missing = [
            symbol for symbol in symbols
            if ("Close", symbol) not in raw or raw["Close", symbol].isna().all()
        ]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no daily prices for {missing}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Write the raw yfinance table as-is, before any data processing.
        snapshot = Path(staging) / "prices.csv"
        with snapshot.open("w", encoding="utf-8", newline="") as destination:
            destination.write(f"# fetched_at={fetched_at}\n")
            raw.to_csv(destination)
        snapshot.replace(cache_path)
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, symbols):
    opening = raw["Open"].loc[:, symbols]
    closing = raw["Close"].loc[:, symbols]
    if not opening.index.is_monotonic_increasing or not opening.index.is_unique:
        raise ValueError("Expected unique daily bars in chronological order")
    for field in (opening, closing):
        bad = (~np.isfinite(field)) | (field <= 0)
        if bad.any().any():
            date, symbol = bad.stack().loc[lambda x: x].index[0]
            raise ValueError(f"Missing or invalid quote for {symbol} on {date.date()}")

    dividends = raw["Dividends"].reindex(columns=symbols, fill_value=0).fillna(0)
    gains = pd.DataFrame(0.0, index=opening.index, columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0).fillna(0)
    distributions = dividends + gains
    reinvestment = 1 + distributions / opening
    reinvestment.iloc[0] = 1.0
    if not np.isfinite(reinvestment).all().all() or (reinvestment <= 0).any().any():
        raise ValueError("Invalid ex-date distribution")
    # Opens on an ex-date credit the distribution only to units already held.
    # Each price uses its own open and past events, with no fill-day close factor.
    multiplier = reinvestment.cumprod().div(closing.iloc[0])
    return opening * multiplier, closing * multiplier


def sign_separated_gate(returns, model):
    """Calculate the paper's PB and MB moments on a trailing return window."""
    profile = np.cumsum(returns - returns.mean(axis=0), axis=0)
    powers = np.asarray(model.moment_orders) / 2
    positive = []
    negative = []
    for size in model.box_sizes:
        start_indices = np.arange(0, len(profile) - size + 1, size)
        end_indices = start_indices + len(profile) % size
        starts = np.union1d(start_indices, end_indices)
        boxes = profile[starts[:, None] + np.arange(size)]
        time = np.linspace(-1, 1, size)
        slopes = np.einsum("i,bik->bk", time, boxes) / np.dot(time, time)
        residual = boxes - boxes.mean(axis=1, keepdims=True)
        residual -= time[None, :, None] * slopes[:, None, :]
        products = residual[:, :, 0] * residual[:, :, 1]
        plus_box = np.maximum(products, 0).mean(axis=1)
        minus_box = np.maximum(-products, 0).mean(axis=1)
        positive.append(np.mean(plus_box[:, None] ** powers, axis=0))
        negative.append(np.mean(minus_box[:, None] ** powers, axis=0))

    plus = np.asarray(positive)
    minus = np.asarray(negative)
    if np.any(plus <= 0):
        return False
    balance = (plus - minus) / (plus + minus)
    if np.any(np.median(balance, axis=0) < model.min_sign_balance):
        return False

    # Fit log(F_q) against log(scale) inside this window only.
    log_scale = np.log(model.box_sizes)
    log_scale -= log_scale.mean()
    log_fluctuations = np.log(plus) / np.asarray(model.moment_orders)
    centered = log_fluctuations - log_fluctuations.mean(axis=0)
    total_squared = np.sum(centered**2, axis=0)
    if np.any(total_squared <= 0):
        return False
    cross = log_scale @ centered
    fit_r2 = cross**2 / (np.dot(log_scale, log_scale) * total_squared)
    return bool(np.all(fit_r2 >= model.min_scaling_r2))


def spread_z(previous_levels, latest_levels):
    """Regress the first log price on the second using prior closes only."""
    means = previous_levels.mean(axis=0)
    first, second = (previous_levels - means).T
    second_squared = np.dot(second, second)
    if second_squared <= 0:
        return np.nan
    beta = np.dot(first, second) / second_squared
    residual_std = np.std(first - beta * second, ddof=1)
    if beta <= 0 or residual_std <= 1e-10:
        return np.nan
    latest_first, latest_second = latest_levels - means
    return float((latest_first - beta * latest_second) / residual_std)


def weekly_targets(closing, pairs, start, model):
    symbols = list(closing.columns)
    log_prices = np.log(closing.to_numpy())
    dates = closing.index
    eligible_rows = np.flatnonzero(dates >= start)
    weeks = dates[eligible_rows].to_period("W-SUN")
    first_sessions = eligible_rows[~weeks.duplicated()]
    targets = np.full(log_prices.shape, np.nan)

    for first, second in pairs:
        columns = [symbols.index(first), symbols.index(second)]
        levels = log_prices[:, columns]
        returns = np.diff(levels, axis=0)
        side = 0
        active_weeks = 0
        for row in first_sessions:
            if row < model.lookback:
                continue
            left = row - model.lookback
            z = spread_z(levels[left:row], levels[row])
            allowed = np.isfinite(z) and sign_separated_gate(returns[left:row], model)
            if side:
                if allowed and side * z < -model.exit_z and active_weeks < model.max_weeks:
                    active_weeks += 1
                else:
                    side = 0
                    active_weeks = 0
            elif allowed and abs(z) >= model.entry_z:
                side = 1 if z < 0 else -1
                active_weeks = 1

            targets[row, columns] = 0.0
            if side:
                favored = columns[0] if side == 1 else columns[1]
                targets[row, favored] = 1.0 / len(pairs)

    return pd.DataFrame(targets, index=dates, columns=symbols)


def rebalance_open(positions, cash, opening, target, friction):
    open_values = positions * opening
    opening_value = cash + open_values.sum()
    change = target * opening_value - open_values
    change[np.abs(change) <= 1e-12 * opening_value] = 0.0

    sells = np.maximum(-change, 0)
    cash += sells.sum() * (1 - friction)
    buys = np.maximum(change, 0)
    required_cash = buys.sum() * (1 + friction)
    if required_cash > cash:
        buys *= cash / required_cash
    cash -= buys.sum() * (1 + friction)
    if cash < -1e-12 * opening_value:
        raise ArithmeticError("Open rebalance spent more than available cash")
    cash = max(0.0, cash)
    positions = (open_values - sells + buys) / opening
    turnover = (sells.sum() + buys.sum()) / opening_value
    trades = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, cash, turnover, trades


def simulate(opening, closing, targets, execution):
    fills = targets.shift(execution.signal_lag_sessions).to_numpy()
    friction = (execution.commission_bps + execution.slippage_bps) / 10_000
    positions = np.zeros(len(opening.columns))
    cash = previous_value = 1.0
    daily_returns = []
    daily_turnover = []
    daily_trades = []
    for open_row, close_row, target in zip(opening.to_numpy(), closing.to_numpy(), fills):
        turnover, trades = 0.0, 0
        if np.isfinite(target).all():
            positions, cash, turnover, trades = rebalance_open(
                positions, cash, open_row, target, friction,
            )
        closing_value = cash + np.dot(positions, close_row)
        daily_returns.append(closing_value / previous_value - 1)
        daily_turnover.append(turnover)
        daily_trades.append(trades)
        previous_value = closing_value
    return pd.DataFrame(
        {"return": daily_returns, "turnover": daily_turnover, "trades": daily_trades},
        index=closing.index,
    )


def metrics(daily_results, bill_returns):
    daily = daily_results["return"]
    excess = daily - bill_returns.loc[daily.index]
    growth = (1 + daily).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    total_growth = growth[-1]
    volatility = daily.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(total_growth ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(daily.mean() * np.sqrt(SESSIONS_PER_YEAR) / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(SESSIONS_PER_YEAR) / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / peaks - 1)),
        "total_return": float(total_growth - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def run_sample(opening, closing, pairs, start, model, execution):
    targets = weekly_targets(closing, pairs, start, model).loc[start:]
    daily_results = simulate(opening.loc[start:], closing.loc[start:], targets, execution)
    eligible_fills = targets.shift(execution.signal_lag_sessions).notna().all(axis=1)
    if (daily_results.loc[~eligible_fills, "trades"] != 0).any():
        raise AssertionError("Trade outside the lagged execution schedule")
    return targets, daily_results


def validate_config(symbols, model, execution, lookbacks, start, cut, end, download_start):
    if len(symbols) < 3 or len(set(symbols)) != len(symbols) or not all(
        symbol.isascii() and symbol.isalpha() and symbol.isupper() for symbol in symbols
    ):
        raise ValueError("Use distinct uppercase ETF symbols for each pair and BIL")
    if not download_start < start < cut < end:
        raise ValueError("Expected ordered download, IS, and OOS dates")
    if execution.signal_lag_sessions < 1 or min(execution.commission_bps, execution.slippage_bps) < 0:
        raise ValueError("Use a positive session lag and nonnegative execution costs")
    if execution.commission_bps + execution.slippage_bps >= 10_000:
        raise ValueError("Combined execution costs must be below 10000 bps")
    if len(set(model.box_sizes)) < 3 or min(model.box_sizes) < 3:
        raise ValueError("Use at least three distinct box sizes of at least three sessions")
    if min(lookbacks) < 2 * max(model.box_sizes):
        raise ValueError("Every lookback must fit at least two of the largest boxes")
    if len(set(model.moment_orders)) < 2 or min(model.moment_orders) <= 0:
        raise ValueError("Use at least two distinct positive moment orders")
    if not 0 <= model.exit_z < model.entry_z or model.max_weeks < 1:
        raise ValueError("Invalid spread entry, exit or lifetime")
    if not -1 <= model.min_sign_balance <= 1 or not 0 <= model.min_scaling_r2 <= 1:
        raise ValueError("Invalid dependence or scaling threshold")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    pairs = config["universe"]
    assets = [symbol for first, second in pairs for symbol in (first, second)]
    symbols = [*assets, config["risk_free"]]
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    download_start, start, cut, end = (dates[key] for key in ("download_start", "start", "is_end", "end"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robustness = config["robustness"]
    lookbacks = [model.lookback, *robustness["lookbacks"]]
    high_cost = replace(execution, **robustness["high_cost"])
    for settings in (execution, high_cost):
        validate_config(symbols, model, settings, lookbacks, start, cut, end, download_start)
    if len(set(lookbacks)) != len(lookbacks) or high_cost == execution:
        raise ValueError("Robustness configurations must be distinct")

    raw, fetched_at = load_raw_prices(symbols, download_start, end)
    raw = raw.loc[download_start:end]
    if raw.empty or end - raw.index[-1] > pd.Timedelta(days=7):
        raise ValueError("The price snapshot does not reach the requested end date")
    if raw.index.searchsorted(start) < max(lookbacks):
        raise ValueError("The price snapshot does not provide the requested warm-up")

    is_open, is_close = total_return_prices(raw.loc[:cut], symbols)
    is_bill_returns = is_close[config["risk_free"]].pct_change()
    is_open, is_close = is_open[assets], is_close[assets]
    is_targets, is_daily = run_sample(is_open, is_close, pairs, start, model, execution)
    if len(is_daily) < 2:
        raise ValueError("The backtest needs at least two IS sessions")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    print(f"  default lookback={model.lookback} {json.dumps(metrics(is_daily, is_bill_returns), allow_nan=False)}")
    combos_tried = 1
    for lookback in robustness["lookbacks"]:
        _, daily = run_sample(is_open, is_close, pairs, start, replace(model, lookback=lookback), execution)
        combos_tried += 1
        print(f"  lookback={lookback} {json.dumps(metrics(daily, is_bill_returns), allow_nan=False)}")
    high_cost_daily = simulate(is_open.loc[start:], is_close.loc[start:], is_targets, high_cost)
    combos_tried += 1
    print(
        f"  commission_bps={high_cost.commission_bps} slippage_bps={high_cost.slippage_bps} "
        f"{json.dumps(metrics(high_cost_daily, is_bill_returns), allow_nan=False)}"
    )
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")

    opening, closing = total_return_prices(raw, symbols)
    bill_returns = closing[config["risk_free"]].pct_change()
    opening, closing = opening[assets], closing[assets]
    pd.testing.assert_frame_equal(opening.loc[:cut], is_open)
    pd.testing.assert_frame_equal(closing.loc[:cut], is_close)
    pd.testing.assert_series_equal(bill_returns.loc[:cut], is_bill_returns)
    targets, daily = run_sample(opening, closing, pairs, start, model, execution)
    pd.testing.assert_frame_equal(targets.loc[:cut], is_targets)
    pd.testing.assert_frame_equal(daily.loc[:cut], is_daily)
    oos_daily = daily.loc[daily.index > cut]
    if len(oos_daily) < 2:
        raise ValueError("The backtest needs at least two OOS sessions")
    if daily["trades"].sum() == 0:
        raise RuntimeError("The official configuration produced no trades")

    benchmark_targets = pd.DataFrame(np.nan, index=daily.index, columns=assets)
    benchmark_targets.iloc[0] = 1.0 / len(assets)
    benchmark = simulate(opening.loc[start:], closing.loc[start:], benchmark_targets, execution)
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        "is": metrics(is_daily, bill_returns),
        "oos": metrics(oos_daily, bill_returns),
        "full": metrics(daily, bill_returns),
        "benchmark": metrics(benchmark, bill_returns),
    }
    print("LOOK_AHEAD_CHECK: shifted close signals; open sizing; forward ex-date reinvestment; IS prefix matched")
    for key, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL"), ("benchmark", "BENCHMARK")):
        print(f"{label}: {json.dumps(result[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

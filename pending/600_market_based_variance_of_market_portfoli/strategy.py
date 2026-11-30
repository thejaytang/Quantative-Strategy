#!/usr/bin/env python3
"""Daily ETF adaptation of Olkhov's market-based variance, C197.

Paper: Victor Olkhov (2025), https://arxiv.org/abs/2510.13790
Research references, ideas only:
  HighFreq (MPL-2.0), https://github.com/algoquant/HighFreq
  Alan Moreira's volatility timing notebook (license unspecified),
  https://amoreira2.github.io/quantitativeinvesting/chapters/Finance/Volatilitytiming.html
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Volume", "Dividends", "Capital Gains", "Stock Splits")
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted OHLC, auto_adjust=False; distributions credited "
    "via ex-date open reinvestment for prior positions; volume normalized per ETF per window"
)


@dataclass(frozen=True)
class Rules:
    lookback_sessions: int
    target_vol: float
    fees_bps: float
    slippage_bps: float
    use_volume: bool

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("The risk window must contain at least two sessions.")
        if not np.isfinite(self.target_vol) or self.target_vol <= 0:
            raise ValueError("The volatility target must be finite and positive.")
        if min(self.fees_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Both friction components must be nonnegative and total less than 10000 bps.")
        if type(self.use_volume) is not bool:
            raise ValueError("use_volume must be a boolean.")

    @property
    def friction(self):
        return (self.fees_bps + self.slippage_bps) / 10_000


def select_bars(data, symbols, start, end):
    columns = pd.MultiIndex.from_product([FIELDS, symbols])
    data = data.reindex(columns=columns).sort_index()
    if data.empty or data.index.has_duplicates or not np.isfinite(data.to_numpy()).all():
        raise ValueError("Incomplete Yahoo daily bars or duplicate dates for the configured ETFs.")
    if not (start <= data.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= data.index[-1] <= end):
        raise ValueError("Yahoo daily bars do not cover the requested range.")
    if (data[["Open", "Close", "Volume"]] <= 0).any().any():
        raise ValueError("Yahoo daily bars must have positive open, close and volume.")
    if (data[["Dividends", "Capital Gains", "Stock Splits"]] < 0).any().any():
        raise ValueError("Unexpected negative corporate action in Yahoo daily bars.")
    return data


def load_bars(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    key = sha256(str((symbols, start.date(), end.date(), FIELDS)).encode()).hexdigest()[:16]
    cache_path = CACHE / f"yahoo_daily_{key}.csv.gz"
    if cache_path.is_file():
        with gzip.open(cache_path, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            data = pd.read_csv(source, header=[0, 1], index_col=0)
        data.index = pd.DatetimeIndex(data.index, name="Date")
        return select_bars(data, symbols, start, end), fetched_at

    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as downloader_cache:
        yf.set_tz_cache_location(downloader_cache)
        for attempt in range(2):
            data = yf.download(
                symbols, start=start.date().isoformat(), end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False, ignore_tz=True,
                threads=6, timeout=20, progress=False,
            )
            try:
                data = select_bars(data, symbols, start, end)
                break
            except ValueError:
                if attempt == 1:
                    raise

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with gzip.open(temporary_path, "wt", encoding="utf-8") as output:
            output.write(f"{fetched_at.isoformat()}\n")
            data.to_csv(output, index_label="Date")
        temporary_path.replace(cache_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return data, fetched_at


def close_returns(bars):
    opening, closing = bars["Open"], bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    return (opening + distributions).div(closing.shift(1)) * closing.div(opening) - 1.0


def market_variance(daily_returns, volume):
    """Appendix A form applied to daily returns with linear centering and squared weights."""
    mean_return = np.dot(daily_returns, volume) / volume.sum()
    weighted_deviations = (daily_returns - mean_return) * volume
    return np.dot(weighted_deviations, weighted_deviations) / np.dot(volume, volume)


def equity_targets(bars, equity, sectors, start, lag, rules):
    risk_symbols = [equity, *sectors]
    returns = close_returns(bars).loc[:, risk_symbols].to_numpy()
    volumes = bars["Volume"].loc[:, risk_symbols].to_numpy(dtype=float)
    dates = bars.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        # Row zero has no prior close for its return.
        window_start = signal_row + 1 - rules.lookback_sessions
        if window_start < 1:
            raise ValueError("Extend data_start to warm up all configured risk windows.")
        window = slice(window_start, signal_row + 1)
        daily = returns[window]
        daily_volume = volumes[window] if rules.use_volume else np.ones_like(daily)

        market_risk = market_variance(daily[:, 0], daily_volume[:, 0])
        sector_volume = daily_volume[:, 1:]
        # Each ETF contributes the same total synthetic volume within the window.
        sector_flow = sector_volume / sector_volume.sum(axis=0)
        basket_volume = sector_flow.sum(axis=1)
        basket_return = (daily[:, 1:] * sector_flow).sum(axis=1) / basket_volume
        basket_risk = market_variance(basket_return, basket_volume)
        risk = np.sqrt(SESSIONS_PER_YEAR * (market_risk + basket_risk) / 2)
        weight = rules.target_vol / max(rules.target_vol, risk)
        targets[dates[fill_row]] = (dates[signal_row], weight)
    return targets


def rebalance(positions, cash, opening, equity_weight, friction):
    opening_values = positions * opening
    opening_value = cash + opening_values.sum()
    target = opening_value * np.array([equity_weight, 1 - equity_weight])
    difference = target - opening_values
    # Ignore floating-point dust. Sale proceeds fund purchases after both costs.
    difference[np.abs(difference) < opening_value * 1e-12] = 0.0
    sales = np.maximum(-difference, 0.0)
    desired_buys = np.maximum(difference, 0.0)
    funds = cash + sales.sum() * (1 - friction)
    buy_budget = funds / (1 + friction)
    desired_total = desired_buys.sum()
    buys = desired_buys
    if desired_total > buy_budget:
        buys = desired_buys * (buy_budget / desired_total)
    remaining_cash = funds - buys.sum() * (1 + friction)
    if remaining_cash < -opening_value * 1e-12:
        raise ArithmeticError("Opening purchases exceeded available cash.")
    positions[:] = (opening_values - sales + buys) / opening
    traded = sales + buys
    return max(0.0, remaining_cash), traded.sum() / opening_value, int(np.count_nonzero(traded))


def simulate(bars, equity, defensive, start, targets, friction):
    symbols = [equity, defensive]
    opening = bars.loc[start:, "Open"][symbols].to_numpy()
    closing = bars.loc[start:, "Close"][symbols].to_numpy()
    distributions = (bars["Dividends"] + bars["Capital Gains"]).loc[start:, symbols].to_numpy()
    dates = bars.loc[start:].index
    positions = np.zeros(2)
    cash = previous_value = 1.0
    records = []
    for row, day in enumerate(dates):
        # Model total returns by reinvesting distributions for prior positions at the ex-date open.
        positions *= 1 + distributions[row] / opening[row]
        turnover, trades = 0.0, 0
        if day in targets:
            signal_day, equity_weight = targets[day]
            if signal_day >= day:
                raise ValueError("A fill must follow its signal date.")
            cash, turnover, trades = rebalance(positions, cash, opening[row], equity_weight, friction)
        closing_value = cash + np.dot(positions, closing[row])
        records.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value

    daily_results = pd.DataFrame(records, index=dates, columns=["return", "turnover", "n_trades"])
    daily_results["bill_return"] = close_returns(bars)[defensive].loc[dates]
    # The first measurement starts at the open with no prior entitlement to distributions.
    daily_results.iloc[0, daily_results.columns.get_loc("bill_return")] = closing[0, 1] / opening[0, 1] - 1
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period must contain at least two return observations.")
    excess = returns - daily_results["bill_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(returns.mean() / vol * scale) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * scale) if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_json(label, payload):
    print(f"{label}: {json.dumps(payload, allow_nan=False)}", flush=True)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Check the data start, backtest start, IS end, and backtest end dates.")
    lag = config["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution lag must be at least one session.")
    universe = config["universe"]
    equity, defensive, sectors = universe["equity"], universe["defensive"], universe["sectors"]
    symbols = [equity, defensive, *sectors]
    if not sectors or len(symbols) != len(set(symbols)):
        raise ValueError("Configure distinct ETFs and at least one sector ETF.")
    if any(not (symbol.isascii() and symbol.isalpha() and symbol.isupper()) for symbol in symbols):
        raise ValueError("Use US ETF ticker symbols.")
    rules = Rules(**config["model"])
    seen = {rules}
    variants = {}
    for label, overrides in config["robustness"].items():
        variant = replace(rules, **overrides)
        if variant not in seen:
            variants[label] = variant
            seen.add(variant)

    bars, fetched_at = load_bars(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    print("ROBUSTNESS (IS only, fixed alternatives)", flush=True)
    is_bars = bars.loc[:is_end]
    for label, variant in variants.items():
        targets = equity_targets(is_bars, equity, sectors, start, lag, variant)
        daily_results = simulate(is_bars, equity, defensive, start, targets, variant.friction)
        print_json(f"ROBUSTNESS {label}", metrics(daily_results))

    targets = equity_targets(bars, equity, sectors, start, lag, rules)
    if any(bars.index.get_loc(fill) - bars.index.get_loc(close) != lag for fill, (close, _) in targets.items()):
        raise AssertionError("An opening fill violated the configured signal lag.")
    daily_results = simulate(bars, equity, defensive, start, targets, rules.friction)
    if not daily_results["n_trades"].any():
        raise RuntimeError("The default configuration generated zero trades.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}", flush=True)

    first_session = daily_results.index[0]
    previous_close = bars.index[bars.index.get_loc(first_session) - 1]
    benchmark = simulate(bars, equity, defensive, start, {first_session: (previous_close, 1.0)}, rules.friction)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_session.date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
    }
    for period, selected in (("is", daily_results.index <= is_end),
                             ("oos", daily_results.index > is_end), ("full", slice(None))):
        results[period] = metrics(daily_results.loc[selected])
        benchmark_metrics = metrics(benchmark.loc[selected])
        print_json(period.upper(), results[period])
        print_json(f"BENCHMARK_{period.upper()}", benchmark_metrics)
    results["benchmark"] = {"name": equity, **benchmark_metrics}
    print_json("RESULTS_JSON", results)


if __name__ == "__main__":
    signal.alarm(840)
    main()

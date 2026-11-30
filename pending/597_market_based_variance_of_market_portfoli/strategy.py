"""Daily ETF proxies for Olkhov's market-based variance, research only.

Paper (Sections 3, 5, 8 and Appendix A): https://arxiv.org/abs/2510.13790
Weighted-moment reference (NumPy, BSD-3-Clause):
https://numpy.org/doc/stable/reference/generated/numpy.cov.html
https://github.com/numpy/numpy/blob/v2.5.0/numpy/lib/_function_base_impl.py
https://github.com/numpy/numpy/blob/main/LICENSE.txt
Causal risk scaling reference (Melih Cin, MIT):
https://github.com/melihgiray/quant-research-system/blob/main/quant_system/replications/volatility_managed.py
https://github.com/melihgiray/quant-research-system/blob/main/LICENSE
Data client (yfinance, Apache-2.0): https://pypi.org/project/yfinance/
The strategy and simulator are original implementations.
"""

import gzip
import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TIME_LIMIT_SECONDS = 720
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False split-adjusted OHLC; forward total-return units "
    "with ex-date open reinvestment of cash distributions"
)


class ExchangeHolidays(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year's Day", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr,
        USPresidentsDay,
        GoodFriday,
        USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    target_ann_vol: float
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    volume_weighted: bool

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least 2")
        if type(self.lag_sessions) is not int or self.lag_sessions < 1:
            raise ValueError("lag_sessions must be a positive integer")
        if not (0 < self.target_ann_vol < np.inf and type(self.volume_weighted) is bool):
            raise ValueError("Invalid volatility target or volume_weighted flag")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Costs and slippage must be nonnegative and total under 10000 bps")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def exchange_sessions(start, end):
    if start < pd.Timestamp("2018-01-01") or end > pd.Timestamp("2025-12-31"):
        raise ValueError("The exchange calendar covers 2018 through 2025")
    mourning_days = pd.to_datetime(["2018-12-05", "2025-01-09"])
    holidays = ExchangeHolidays().holidays(start, end).union(mourning_days)
    return pd.bdate_range(start, end).difference(holidays).astype("datetime64[ns]")


def validate_bars(bars, symbols, sessions):
    if not bars.index.equals(sessions):
        missing = sessions.difference(bars.index)
        extra = bars.index.difference(sessions)
        raise ValueError(f"Session mismatch: missing {list(missing[:5])}, extra {list(extra[:5])}")

    required = ["Open", "Close", "Volume", "Dividends", "Stock Splits"]
    if "Capital Gains" in bars:
        required.append("Capital Gains")
    for field in required:
        values = bars[field].reindex(columns=symbols)
        minimum = 1 if field == "Volume" else 0
        invalid = ~np.isfinite(values) | (values < minimum)
        if field in {"Open", "Close"}:
            invalid |= values == 0
        if invalid.to_numpy().any():
            row, col = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Missing or invalid {field} for {symbols[col]} on {sessions[row].date()}")

    splits = bars["Stock Splits"].loc[:, symbols]
    if (splits != 0).to_numpy().any():
        row, col = np.argwhere(splits.to_numpy() != 0)[0]
        raise ValueError(f"Selected period includes a split for {symbols[col]} on {sessions[row].date()}")


def load_bars(symbols, sessions):
    start = sessions[0].date().isoformat()
    end = (sessions[-1] + pd.Timedelta(days=1)).date().isoformat()
    key = json.dumps(["yfinance daily OHLCV and distributions v1", start, end, symbols])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE / f"daily_bars_{digest}.csv.gz"
    if path.is_file():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        bars.index = bars.index.astype("datetime64[ns]")
        validate_bars(bars, symbols, sessions)
        return bars, fetched_at

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix=".yf-") as local_cache:
        yf.set_tz_cache_location(local_cache)
        bars = yf.download(
            symbols, start=start, end=end, interval="1d", auto_adjust=False,
            actions=True, repair=False, ignore_tz=True, threads=False, progress=False, timeout=12,
        )
    bars.index = bars.index.astype("datetime64[ns]")
    validate_bars(bars, symbols, sessions)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temp:
        pending = Path(temp.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8") as stream:
            stream.write(f"{fetched_at}\n")
            bars.to_csv(stream)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)
    return bars, fetched_at


def total_return_prices(bars):
    raw_open = bars["Open"]
    raw_close = bars["Close"]
    distributions = bars["Dividends"]
    if "Capital Gains" in bars:
        distributions = distributions + bars["Capital Gains"]

    # At the open, old units earn the gap and the ex-date distribution, which is
    # reinvested at that open. Close-to-open factors use the prior raw close only.
    overnight = (raw_open + distributions) / raw_close.shift(1)
    intraday = raw_close / raw_open
    close_factors = overnight * intraday
    close_factors.iloc[0] = 1.0
    closes = close_factors.cumprod()
    opens = closes.shift(1) * overnight
    opens.iloc[0] = 1.0 / intraday.iloc[0]
    return opens, closes, close_factors - 1.0


def market_based_vol(returns, activity):
    # Appendix A.1 uses first powers to center and second powers to disperse.
    center = np.average(returns, weights=activity)
    variance = np.average(np.square(returns - center), weights=np.square(activity))
    return float(np.sqrt(SESSIONS_PER_YEAR * variance))


def monthly_targets(returns, volume, sectors, market, model):
    symbols = [*sectors, market]
    daily_returns = returns[symbols].to_numpy()
    daily_volume = volume[symbols].to_numpy(dtype=float)
    month = returns.index.to_period("M")
    month_end_rows = np.flatnonzero(month[:-1] != month[1:])
    targets = {}
    for close_row in month_end_rows:
        fill_row = close_row + model.lag_sessions
        first_row = close_row + 1 - model.lookback_sessions
        if first_row < 1 or fill_row >= len(returns):
            continue

        window = slice(first_row, close_row + 1)
        changes = daily_returns[window]
        activity = daily_volume[window] if model.volume_weighted else np.ones_like(changes)
        sector_activity = activity[:, :-1]
        # Equal policy weights rescale each sector's window volume before aggregation.
        normalized = sector_activity / sector_activity.sum(axis=0) / len(sectors)
        portfolio_activity = normalized.sum(axis=1)
        portfolio_changes = (normalized * changes[:, :-1]).sum(axis=1) / portfolio_activity
        portfolio_risk = market_based_vol(portfolio_changes, portfolio_activity)
        market_risk = market_based_vol(changes[:, -1], activity[:, -1])

        equity_weight = model.target_ann_vol / max(model.target_ann_vol, portfolio_risk, market_risk)
        targets[fill_row] = np.r_[np.full(len(sectors), equity_weight / len(sectors)), 1.0 - equity_weight]
    return targets


def fill_at_open(units, cash, open_prices, weights, friction):
    marked = units * open_prices
    equity = cash + marked.sum()
    required = weights * equity - marked
    required[np.abs(required) < equity * 1e-12] = 0.0
    sales = np.maximum(-required, 0.0)
    purchases = np.maximum(required, 0.0)

    available = cash + sales.sum() * (1.0 - friction)
    requested_cash = purchases.sum() * (1.0 + friction)
    spent = min(requested_cash, available)
    if requested_cash > 0:
        purchases *= spent / requested_cash
    cash = available - spent
    units = (marked - sales + purchases) / open_prices

    traded = sales + purchases
    proceeds = cash + units @ open_prices
    if cash < 0 or (units < 0).any() or not np.isclose(proceeds, equity - traded.sum() * friction):
        raise ArithmeticError("Open fills violated cash, position, or value conservation")
    return units, cash, traded.sum() / equity, int(np.count_nonzero(traded))


def simulate(opens, closes, targets, start_row, friction):
    trade_prices = opens.to_numpy()
    marks = closes.to_numpy()
    units = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for row in range(start_row, len(opens)):
        turnover = n_trades = 0
        if row in targets:
            units, cash, turnover, n_trades = fill_at_open(units, cash, trade_prices[row], targets[row], friction)
        value = cash + units @ marks[row]
        rows.append((value / previous_value - 1.0, turnover, n_trades, cash))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index[start_row:], columns=["return", "turnover", "n_trades", "cash"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two trading sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    daily_std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annual_scale * daily_std),
        "sharpe": float(annual_scale * returns.mean() / daily_std) if daily_std else None,
        "sharpe_excess": float(annual_scale * excess.mean() / excess_std) if excess_std else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    model = Model(**config["model"])
    cases = []
    for case in config["robustness"]:
        changes = {key: value for key, value in case.items() if key != "label"}
        cases.append((case["label"], replace(model, **changes)))
    specifications = [model, *(variant for _, variant in cases)]
    if len(set(specifications)) != len(specifications):
        raise ValueError("Robustness configurations must be distinct from each other and the default")

    sectors = config["universe"]
    market = config["market_proxy"]
    defensive = config["defensive_etf"]
    assets = [*sectors, defensive]
    symbols = [*assets, market]
    if not sectors or len(set(symbols)) != len(symbols):
        raise ValueError("Sector, market, and defensive tickers must be distinct")
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    warmup, start, oos_start, end = (dates[key] for key in ("warmup_start", "start", "oos_start", "end"))
    if not warmup < start < oos_start < end:
        raise ValueError("Require warmup_start < start < oos_start < end")
    sessions = exchange_sessions(warmup, end)
    start_row, split_row = sessions.searchsorted([start, oos_start])
    needed_history = max(spec.lookback_sessions + spec.lag_sessions for spec in specifications)
    if start_row < needed_history:
        raise ValueError("Warmup history is too short")
    bars, fetched_at = load_bars(symbols, sessions)
    opens, closes, returns = total_return_prices(bars)
    volume = bars["Volume"]
    risk_free = returns[defensive].copy()
    risk_free.iloc[start_row] = closes[defensive].iloc[start_row] / opens[defensive].iloc[start_row] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"IS: {sessions[start_row].date()} .. {sessions[split_row - 1].date()}")
    print(f"OOS: {sessions[split_row].date()} .. {sessions[-1].date()}")

    # Freeze variants from config and expose only IS observations to these runs.
    is_slice = slice(None, split_row)
    print("ROBUSTNESS: IS only")
    combos_tried = 0
    for label, variant in cases:
        combos_tried += 1
        targets = monthly_targets(returns.iloc[is_slice], volume.iloc[is_slice], sectors, market, variant)
        result = simulate(opens[assets].iloc[is_slice], closes[assets].iloc[is_slice], targets, start_row, variant.friction)
        print(label + " " + json.dumps(metrics(result, risk_free.iloc[is_slice]), allow_nan=False))

    combos_tried += 1
    targets = monthly_targets(returns, volume, sectors, market, model)
    daily_results = simulate(opens[assets], closes[assets], targets, start_row, model.friction)
    reference = simulate(opens[[market]], closes[[market]], {start_row: np.ones(1)}, start_row, model.friction)
    if daily_results["n_trades"].sum() == 0:
        raise RuntimeError("The default run produced zero fills")

    periods = {
        "is": slice(None, split_row - start_row),
        "oos": slice(split_row - start_row, None),
        "full": slice(None),
    }
    official = {key: metrics(daily_results.iloc[rows], risk_free) for key, rows in periods.items()}
    benchmark = {key: metrics(reference.iloc[rows], risk_free) for key, rows in periods.items()}
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    for key in periods:
        print(f"STRATEGY {key.upper()} " + json.dumps(official[key], allow_nan=False))
        print(f"BENCHMARK {market} {key.upper()} " + json.dumps(benchmark[key], allow_nan=False))

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(sessions[start_row].date()), "end": str(sessions[-1].date())},
        **official,
        "benchmark": {"name": market, **benchmark["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_on_deadline(_signum, _frame):
    raise SystemExit(f"Backtest reached its {TIME_LIMIT_SECONDS}-second time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(TIME_LIMIT_SECONDS)
    try:
        main()
    finally:
        signal.alarm(0)

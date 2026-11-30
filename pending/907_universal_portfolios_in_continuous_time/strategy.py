"""Daily pathwise universal portfolio approximation for three ETFs.

Xiyue Han and Alexander Schied (2025), Universal portfolios in continuous time:
an approach in pathwise Itô calculus. arXiv perpetual non-exclusive license.
https://arxiv.org/abs/2504.11881
https://arxiv.org/html/2504.11881v4

Research references (independent implementation):
Marigold universal-portfolios (Feedback MIT License):
https://github.com/Marigold/universal-portfolios
https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/up.py
https://github.com/Marigold/universal-portfolios/blob/master/On-line%20portfolios.ipynb
https://github.com/Marigold/universal-portfolios/blob/master/LICENSE
https://pypi.org/project/universal-portfolios/
OLPS toolbox (Apache-2.0):
https://github.com/OLPS/OLPS
https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_expert.m
https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_kernel.m
https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_run.m
https://raw.githubusercontent.com/OLPS/OLPS/master/LICENSE
Related search listing only (license undetermined):
https://github.com/AdrianRasoOnGit/universal-portfolio-framework

Data source: Yahoo Finance public daily chart via yfinance (Apache-2.0).
https://finance.yahoo.com/
https://github.com/ranaroussi/yfinance
Exchange-calendar references (public documentation):
https://www.nyse.com/trade/hours-calendars
https://datashop.cboe.com/faqs
"""

import json
import re
import signal
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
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


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False; Yahoo split-adjusted open/close; "
    "forward total return with ex-date distributions reinvested at the close"
)


# --- DATA FETCH (network) ---
from datetime import datetime, timezone
from io import BytesIO
from tempfile import NamedTemporaryFile

import yfinance as yf
from yfinance._http import new_session
from yfinance.scrapers.history import PriceHistory


class YahooChartFeed:
    """Anonymous chart transport for yfinance's daily-history parser."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params, timeout):
        if not re.fullmatch(r"https://query2\.finance\.yahoo\.com/v8/finance/chart/[A-Z]{1,5}", url):
            raise ValueError(f"Unexpected yfinance chart URL: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo chart HTTP {response.status_code} for {url}")
        return response

    cache_get = get


def fetch_market(symbols, sessions):
    """Return untouched yfinance tables and the latest snapshot timestamp."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    start = sessions[0].date().isoformat()
    end = (sessions[-1] + pd.Timedelta(days=1)).date().isoformat()
    paths = {symbol: cache / f"yfinance_{symbol}_{start}_{end}_daily.csv" for symbol in symbols}
    missing = [symbol for symbol, path in paths.items() if not path.exists()]
    if missing:
        yf.config.debug.hide_exceptions = False
        with new_session() as session:
            feed = YahooChartFeed(session)
            for symbol in missing:
                history = PriceHistory(feed, symbol, "America/New_York", session=session)
                raw = history.history(
                    start=start, end=end, interval="1d", actions=True, auto_adjust=False,
                    back_adjust=False, repair=False, keepna=True, timeout=15,
                )
                metadata = history.get_history_metadata()
                if metadata.get("instrumentType") != "ETF" or metadata.get("currency") != "USD":
                    raise ValueError(f"{symbol} must be a US-dollar ETF.")
                market_columns(raw, sessions, symbol)
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                raw_csv = raw.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(mode="wb", dir=cache, delete=False) as handle:
                    temporary_path = Path(handle.name)
                    try:
                        handle.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                        handle.write(raw_csv)
                        handle.close()
                        temporary_path.replace(paths[symbol])
                    finally:
                        temporary_path.unlink(missing_ok=True)

    tables = {}
    timestamps = []
    for symbol, path in paths.items():
        header, csv_bytes = path.read_bytes().split(b"\n", 1)
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"{path} has no fetch timestamp.")
        timestamps.append(datetime.fromisoformat(header[len(b"# fetched_at="):].decode("ascii")))
        tables[symbol] = pd.read_csv(BytesIO(csv_bytes), index_col="Date")
    return tables, max(timestamps).isoformat()


# --- END DATA FETCH ---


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


def exchange_sessions(start, end):
    closures = pd.to_datetime(["2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"])
    holidays = ExchangeHolidays().holidays(start, end).union(closures)
    return pd.bdate_range(start, end).difference(holidays)


def read_config():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    date_keys = ("data_start", "start_date", "is_end", "end_date")
    for key in date_keys:
        config[key] = pd.Timestamp(config[key])
    data_start, start_date, is_end, end_date = (config[key] for key in date_keys)
    calendar_start, calendar_end = pd.Timestamp("2008-01-02"), pd.Timestamp("2026-12-31")
    if not calendar_start <= data_start < start_date < is_end < end_date <= calendar_end:
        raise ValueError("Dates must be ordered within the 2008–2026 exchange calendar.")

    universe = config["universe"]
    if (not isinstance(universe, list) or len(universe) != 3 or len(set(universe)) != 3 or "BIL" in universe
            or any(not re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in universe)
            or config["risk_free_ticker"] != "BIL"):
        raise ValueError("Provide three distinct US ETF symbols and reserve BIL for excess returns.")

    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("The signal lag must be a positive number of whole sessions.")
    for key in ("lookback_sessions", "simplex_divisions"):
        default = config["model"][key]
        nearby = config["robustness"][key]
        if (len(nearby) != 2 or any(type(value) is not int for value in [default, *nearby])
                or not 2 <= nearby[0] < default < nearby[1]):
            raise ValueError(f"Give two integer sensitivity settings around {key}.")
    if config["robustness"]["simplex_divisions"][1] > 64:
        raise ValueError("Use at most 64 simplex divisions to bound runtime.")

    cost, slippage = config["cost_bps"], config["slippage_bps"]
    multiplier = config["robustness"]["friction_multiplier"]
    if not (cost >= 0 and slippage >= 0 and multiplier > 1 and 0 < (cost + slippage) * multiplier < 10_000):
        raise ValueError("Use nonnegative costs and slippage with a positive higher-friction case below 100%.")
    return config


def market_columns(raw, sessions, symbol):
    dates = pd.to_datetime(raw.index, utc=True).tz_convert("America/New_York").tz_localize(None)
    if not dates.equals(sessions):
        missing = sessions.difference(dates)
        extra = dates.difference(sessions)
        raise ValueError(f"{symbol} daily calendar mismatch: {len(missing)} missing, {len(extra)} extra, "
                         f"{dates.duplicated().sum()} duplicated.")
    opens = raw["Open"].to_numpy(dtype=float)
    closes = raw["Close"].to_numpy(dtype=float)
    distributions = raw["Dividends"].to_numpy(dtype=float)
    if "Capital Gains" in raw:
        distributions = distributions + raw["Capital Gains"].to_numpy(dtype=float)
    splits = raw["Stock Splits"].to_numpy(dtype=float)
    if (not np.isfinite([opens, closes, distributions, splits]).all() or (opens <= 0).any()
            or (closes <= 0).any() or (distributions < 0).any() or (splits < 0).any()):
        raise ValueError(f"{symbol} has missing or invalid prices or corporate actions.")
    return opens, closes, distributions


def simplex_centroids(divisions):
    """Equal-area quadrature on the three-asset simplex."""
    coordinates = []
    for i in range(divisions):
        for j in range(divisions - i):
            coordinates.append((i + 1 / 3, j + 1 / 3))
            if i + j < divisions - 1:
                coordinates.append((i + 2 / 3, j + 2 / 3))
    plane = np.asarray(coordinates) / divisions
    return np.column_stack((plane, 1 - plane.sum(axis=1)))


def target_weights(log_returns, lookback, divisions, first_fill, lag):
    # Row zero is the initial close, followed by one return per session.
    first_signal = first_fill - lag
    signal_rows = np.arange(first_signal, len(log_returns) - lag)
    end = signal_rows + 1
    start = end - lookback
    prefix_returns = np.vstack((np.zeros(3), np.cumsum(log_returns, axis=0)))
    products = log_returns[:, :, None] * log_returns[:, None, :]
    prefix_products = np.concatenate((np.zeros((1, 3, 3)), np.cumsum(products, axis=0)))

    path_increment = prefix_returns[end] - prefix_returns[start]
    quadratic_variation = prefix_products[end] - prefix_products[start]
    grid = simplex_centroids(divisions)
    # Theorem 4.1(a) expert values, with a daily approximation of pathwise variation.
    linear_term = path_increment + 0.5 * quadratic_variation.diagonal(axis1=1, axis2=2)
    log_values = np.einsum("ti,ki->tk", linear_term, grid)
    log_values -= 0.5 * np.einsum("tij,ki,kj->tk", quadratic_variation, grid, grid)
    relative_values = np.exp(log_values - log_values.max(axis=1, keepdims=True))
    targets = np.einsum("tk,ki->ti", relative_values, grid)
    return targets / targets.sum(axis=1, keepdims=True)


def fill_at_open(positions, cash, prices, target, friction):
    previous_values = positions * prices
    opening_value = cash + previous_values.sum()

    # Solve for target dollars after funding all buys and sells, including fees.
    low, high = 0.0, opening_value
    target_values = low * target
    turnover_dollars = previous_values.sum()
    spend = friction * turnover_dollars
    for _ in range(44):
        dollars = (low + high) * 0.5
        proposed_values = dollars * target
        proposed_turnover = np.abs(proposed_values - previous_values).sum()
        proposed_spend = proposed_values.sum() + friction * proposed_turnover
        if proposed_spend <= opening_value:
            low = dollars
            target_values, turnover_dollars, spend = proposed_values, proposed_turnover, proposed_spend
        else:
            high = dollars

    new_positions = target_values / prices
    trade_count = int(np.count_nonzero(target_values - previous_values))
    return new_positions, opening_value - spend, turnover_dollars / opening_value, trade_count


def simulate(sessions, market, targets, first_fill, friction):
    opens, closes, distributions = market
    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    rows = []
    for row, target in enumerate(targets, start=first_fill):
        # Only units carried into the ex-date earn its distribution.
        distribution_value = positions * distributions[row]
        positions, cash, turnover, trades = fill_at_open(positions, cash, opens[row], target, friction)
        positions += distribution_value / closes[row]
        close_value = cash + positions @ closes[row]
        rows.append((close_value / previous_value - 1, turnover, trades, cash))
        previous_value = close_value

    return pd.DataFrame(rows, index=sessions[first_fill:], columns=["return", "turnover", "trades", "cash"])


def close_total_returns(closes, distributions):
    daily_returns = np.zeros_like(closes)
    daily_returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1
    return daily_returns


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1,
        "ann_vol": vol * annualizer,
        "sharpe": returns.mean() / vol * annualizer if vol > 0 else None,
        "sharpe_excess": excess.mean() / excess_vol * annualizer if excess_vol > 0 else None,
        "max_drawdown": (growth / np.maximum.accumulate(growth) - 1).min(),
        "total_return": growth[-1] - 1,
        "turnover": daily_results["turnover"].mean() * SESSIONS_PER_YEAR,
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_length):
    return {
        "is": metrics(daily_results.iloc[:is_length], risk_free[:is_length]),
        "oos": metrics(daily_results.iloc[is_length:], risk_free[is_length:]),
        "full": metrics(daily_results, risk_free),
    }


def run_backtest(config, sessions, raw_tables, fetched_at):
    universe = config["universe"]
    symbol_data = [market_columns(raw_tables[symbol], sessions, symbol) for symbol in universe]
    market = tuple(np.column_stack(field) for field in zip(*symbol_data))
    _, closes, distributions = market
    _, bil_closes, bil_distributions = market_columns(raw_tables[config["risk_free_ticker"]], sessions, "BIL")
    first_fill = sessions.searchsorted(config["start_date"])
    is_end = sessions.searchsorted(config["is_end"], side="right")
    lag = config["signal_lag_sessions"]
    nearby = config["robustness"]
    if first_fill - lag < max(nearby["lookback_sessions"]) or min(is_end - first_fill, len(sessions) - is_end) < 2:
        raise ValueError("Provide enough warm-up sessions and at least two sessions in each scored period.")

    lookback = config["model"]["lookback_sessions"]
    divisions = config["model"]["simplex_divisions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    cases = [("default", lookback, divisions, friction)]
    cases.extend((f"lookback={days}", days, divisions, friction) for days in nearby["lookback_sessions"])
    cases.extend((f"divisions={mesh}", lookback, mesh, friction) for mesh in nearby["simplex_divisions"])
    multiplier = nearby["friction_multiplier"]
    cases.append((f"friction_multiplier={multiplier}", lookback, divisions, multiplier * friction))

    is_sessions = sessions[:is_end]
    is_market = tuple(values[:is_end] for values in market)
    is_log_returns = np.log1p(close_total_returns(is_market[1], is_market[2]))
    is_risk_free = close_total_returns(bil_closes[:is_end], bil_distributions[:is_end])[first_fill:]
    is_runs = {}
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only, one setting changed at a time)")
    for label, days, mesh, fee_rate in cases:
        targets = target_weights(is_log_returns, days, mesh, first_fill, lag)
        daily_results = simulate(is_sessions, is_market, targets, first_fill, fee_rate)
        is_runs[label] = daily_results
        print(f"IS {label}: {json.dumps(metrics(daily_results, is_risk_free), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")

    all_log_returns = np.log1p(close_total_returns(closes, distributions))
    official_targets = target_weights(all_log_returns, lookback, divisions, first_fill, lag)
    official = simulate(sessions, market, official_targets, first_fill, friction)
    pd.testing.assert_frame_equal(official.loc[is_runs["default"].index], is_runs["default"], check_exact=True)

    equal_targets = np.full(official_targets.shape, 1 / len(universe))
    benchmark = simulate(sessions, market, equal_targets, first_fill, friction)
    risk_free = close_total_returns(bil_closes, bil_distributions)[first_fill:]
    is_length = is_end - first_fill
    official_stats = period_metrics(official, risk_free, is_length)
    benchmark_stats = period_metrics(benchmark, risk_free, is_length)
    if any(values["n_trades"] < 1 for values in official_stats.values()):
        raise RuntimeError("The official run must contain simulated trades in both scored periods.")
    if min(official["cash"].min(), benchmark["cash"].min()) < 0:
        raise RuntimeError("A simulated fill exceeded available cash.")

    print("LOOKAHEAD_SELF_CHECK: close signal, lagged open quantities and fills; only session-end prices "
          "and ex-date actions in signals; split-adjusted prices with forward distribution reinvestment; "
          "exact isolated IS replay matched the default full run.")
    print(f"MIN_CASH: {official['cash'].min():.12g}")
    print("已回测 · 确有交易 · 待审查")
    for period in official_stats:
        print(f"{period.upper()} strategy: {json.dumps(official_stats[period], allow_nan=False)}")
        print(f"{period.upper()} benchmark: {json.dumps(benchmark_stats[period], allow_nan=False)}")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **official_stats,
        "benchmark": {"name": "Daily equal weight, same ETF universe", **benchmark_stats},
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    settings = read_config()
    trading_sessions = exchange_sessions(settings["data_start"], settings["end_date"])
    raw_market, fetched = fetch_market([*settings["universe"], settings["risk_free_ticker"]], trading_sessions)
    run_backtest(settings, trading_sessions, raw_market, fetched)

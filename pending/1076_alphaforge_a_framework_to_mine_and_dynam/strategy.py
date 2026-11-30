"""Research adaptation of AlphaForge for a fixed cohort of U.S. sector ETFs.

Paper (arXiv perpetual non-exclusive license):
https://arxiv.org/abs/2406.18394
Reference only, no source code copied:
https://github.com/DulyHao/AlphaForge (no repository-wide license found)
https://github.com/DulyHao/AlphaForge/blob/master/train_AFF.py (same)
https://github.com/DulyHao/AlphaForge/blob/master/combine_AFF.py (same)
https://github.com/BerkinChen/AlphaSAGE (MIT stated by repository)
https://github.com/BerkinChen/AlphaSAGE/blob/main/combine_AFF.py (same)
Universe background (public prospectus supplement):
https://www.sec.gov/Archives/edgar/data/1064641/000119312518196887/d578872d497.htm
Data source: Yahoo Finance (https://query2.finance.yahoo.com) via yfinance
(https://github.com/ranaroussi/yfinance, Apache-2.0).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def download_yahoo_table(session, symbol, start, end):
    from yfinance.utils import parse_actions, parse_quotes

    local_start = start.tz_localize("America/New_York")
    local_end = (end + pd.Timedelta(days=1)).tz_localize("America/New_York")
    response = session.get(
        f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}",
        params={
            "period1": int(local_start.timestamp()),
            "period2": int(local_end.timestamp()),
            "interval": "1d",
            "events": "div,splits,capitalGains",
            "includeAdjustedClose": "true",
        },
        allow_redirects=False,
        timeout=12,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Yahoo Finance {symbol}: HTTP {response.status_code}")
    chart = response.json()["chart"]
    if not chart["result"]:
        raise RuntimeError(f"Yahoo Finance {symbol}: missing chart: {chart['error']}")
    result = chart["result"][0]
    quotes = parse_quotes(result)
    if quotes.empty:
        raise RuntimeError(f"Yahoo Finance {symbol}: empty quotes")
    dividends, splits, capital_gains = parse_actions(result)
    tables = (quotes, dividends, splits, capital_gains)
    for table in tables:
        table.index = (
            table.index.tz_localize("UTC").tz_convert("America/New_York")
            .normalize().tz_localize(None)
        )
        if not table.index.is_unique:
            raise RuntimeError(f"Yahoo Finance {symbol}: duplicate session rows")
    return pd.concat(tables, axis=1).sort_index()


def read_cached_table(path):
    with path.open("rb") as source:
        prefix = b"# fetched_at="
        line = source.readline()
        if not line.startswith(prefix):
            raise ValueError(f"Invalid data cache metadata in {path}")
        fetched_at = datetime.fromisoformat(line[len(prefix):].decode().strip())
        table = pd.read_csv(source, index_col="Date", parse_dates=["Date"])
    return table, fetched_at


def fetch_data(symbols, start, end):
    from yfinance.data import new_session

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    raw_tables = {}
    timestamps = []
    # Use yfinance's chart transport and parsers without cookie
    # bootstrap, so the network path stays on the Finance chart host.
    with new_session() as session:
        for symbol in symbols:
            path = cache_dir / f"{symbol}_{start.date()}_{end.date()}.csv"
            if not path.is_file():
                table = download_yahoo_table(session, symbol, start, end)
                timestamp = datetime.now(timezone.utc).isoformat()
                csv_bytes = table.to_csv(index_label="Date").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
                    temporary = Path(temp.name)
                    try:
                        temp.write(f"# fetched_at={timestamp}\n".encode("ascii"))
                        temp.write(csv_bytes)
                        temp.close()
                        temporary.replace(path)
                    finally:
                        temporary.unlink(missing_ok=True)
            table, fetched_at = read_cached_table(path)
            raw_tables[symbol] = table
            timestamps.append(fetched_at)
    return raw_tables, max(timestamps)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    highs: pd.DataFrame
    lows: pd.DataFrame
    closes: pd.DataFrame
    volume: pd.DataFrame
    distributions: pd.DataFrame
    splits: pd.DataFrame


def prepare_market(raw_tables, config, end):
    start = config["dates"]["data_start"]
    calendar = raw_tables[config["benchmark"]].loc[start:end].index
    if calendar.empty or not calendar.is_monotonic_increasing or not calendar.is_unique:
        raise ValueError("Missing or invalid benchmark session calendar")

    def aligned(field):
        return pd.DataFrame({
            symbol: table[field].reindex(calendar)
            for symbol, table in raw_tables.items()
        })

    opens, highs, lows, closes = (aligned(field) for field in ("Open", "High", "Low", "Close"))
    volume = aligned("Volume")
    for field, values in (
        ("Open", opens), ("High", highs), ("Low", lows), ("Close", closes),
        ("Volume", volume[config["universe"]]),
    ):
        invalid = ~np.isfinite(values) | (values <= 0)
        if invalid.to_numpy().any():
            errors = invalid.stack()
            raise ValueError(f"Missing or nonpositive {field}: {errors[errors].index[0]}")
    distributions = aligned("Dividends").fillna(0) + aligned("Capital Gains").fillna(0)
    splits = aligned("Stock Splits").fillna(1)
    if not np.isfinite(distributions).to_numpy().all() or (distributions < 0).to_numpy().any():
        raise ValueError("Invalid cash distribution")
    if not np.isfinite(splits).to_numpy().all() or (splits <= 0).to_numpy().any():
        raise ValueError("Invalid split ratio")
    return Market(opens, highs, lows, closes, volume, distributions, splits)


def total_return_prices(market):
    # In the research series only, each ex-date payout is reinvested at its
    # opening price. Future payouts never change this cumulative factor.
    reinvested_units = (1 + market.distributions / market.opens).cumprod()
    return market.opens * reinvested_units, market.closes * reinvested_units


def factor_library(market, adjusted_close, universe, settings):
    volume_days = settings["volume_sessions"]
    trend_days = settings["trend_sessions"]
    # Split adjustment conventions for volume can differ from those for prices.
    # Suppress windows crossing a reported split for both volume-based factors.
    split_free = market.splits[universe].ne(1).rolling(volume_days).sum().eq(0)
    volume = market.volume[universe]
    log_close = np.log(adjusted_close[universe])
    daily_move = log_close.diff()
    daily_range = (market.highs[universe] - market.lows[universe]).clip(lower=0)
    close_location = (market.closes[universe] - market.lows[universe]).div(
        daily_range.where(daily_range > 0)
    ).fillna(0.5)
    distance = daily_move.abs().rolling(trend_days).sum()
    correlation = log_close.rolling(volume_days).corr(np.log(volume))
    return {
        "price_volume_corr": correlation.where(split_free & np.isfinite(correlation)),
        "trend_strength": log_close.diff(trend_days).div(distance.where(distance > 0)),
        "volume_weighted_momentum": (
            (daily_move * volume).rolling(volume_days).sum() / volume.rolling(volume_days).sum()
        ).where(split_free),
        "medium_term_momentum": log_close.diff(settings["momentum_sessions"]),
        "close_location": close_location.rolling(volume_days).mean(),
    }


def daily_rank_ic(factor, forward_returns, min_assets):
    common = factor.notna() & forward_returns.notna()
    x = factor.where(common).rank(axis=1)
    y = forward_returns.where(common).rank(axis=1)
    x = x.sub(x.mean(axis=1), axis=0)
    y = y.sub(y.mean(axis=1), axis=0)
    norm = np.sqrt(x.pow(2).sum(axis=1) * y.pow(2).sum(axis=1))
    return (x * y).sum(axis=1).div(norm.where(norm > 0)).where(common.sum(axis=1) >= min_assets)


def select_factors(ic, current, settings, required_days):
    mean_ic = ic.mean().abs()
    variability = ic.std()
    icir = mean_ic.div(variability.where(variability > 0))
    eligible = (
        (ic.count() >= required_days)
        & (np.isfinite(current).sum(axis=0) >= settings["min_assets"])
        & icir.notna()
    )
    qualified = eligible & (mean_ic >= settings["min_abs_rank_ic"])
    qualified &= icir >= settings["min_abs_rank_icir"]
    order = icir[qualified].sort_values(ascending=False, kind="stable")
    if order.empty:
        return icir[eligible].nlargest(1).index.to_list()
    return order.head(settings["max_factors"]).index.to_list()


def monthly_targets(market, config, ic_window):
    settings = config["signal"]
    lag = config["execution"]["signal_lag_sessions"]
    universe = config["universe"]
    total_open, total_close = total_return_prices(market)
    dates = total_open.index
    factors = factor_library(market, total_close, universe, settings)
    horizon = settings["label_horizon_sessions"]
    maturity = lag + horizon
    opens = total_open[universe]
    forward_returns = opens.shift(-maturity).div(opens.shift(-lag)) - 1
    ic = pd.DataFrame({
        name: daily_rank_ic(factor, forward_returns, settings["min_assets"])
        for name, factor in factors.items()
    })
    feature_scores = {}
    for name, factor in factors.items():
        ranks = factor.rank(axis=1, pct=True)
        feature_scores[name] = ranks.sub(ranks.mean(axis=1), axis=0)
    demeaned_returns = forward_returns.sub(forward_returns.mean(axis=1), axis=0).to_numpy()
    required_days = math.ceil(ic_window * settings["min_ic_coverage"])

    targets = {}
    months = dates.to_period("M")
    for first_session in np.flatnonzero(months[1:] != months[:-1]) + 1:
        signal = first_session - 1
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < pd.Timestamp(config["dates"]["backtest_start"]):
            continue
        # The exit-open label is usable from its exit session close. Both
        # screening and fitting see the identical matured-label window.
        stop = signal - maturity + 1
        begin = stop - ic_window
        if begin < 0:
            continue
        current = pd.DataFrame({
            name: scores.iloc[signal] for name, scores in feature_scores.items()
        })
        selected = select_factors(ic.iloc[begin:stop], current, settings, required_days)
        if not selected:
            continue
        design = np.column_stack([
            feature_scores[name].iloc[begin:stop].to_numpy().ravel() for name in selected
        ])
        response = demeaned_returns[begin:stop].ravel()
        clean = np.isfinite(design).all(axis=1) & np.isfinite(response)
        today = current[selected].dropna()
        if clean.sum() < required_days * settings["min_assets"] or len(today) < settings["min_assets"]:
            continue
        x, y = design[clean], response[clean]
        x = x - x.mean(axis=0)
        y = y - y.mean()
        penalty = settings["ridge_penalty"] * np.eye(len(selected))
        coefficients = np.linalg.solve(x.T @ x / len(x) + penalty, x.T @ y / len(x))
        scores = today @ coefficients
        winners = scores.nlargest(math.ceil(len(scores) * settings["top_fraction"])).index
        target = pd.Series(0.0, index=universe)
        target.loc[winners] = 1 / len(winners)
        targets[dates[fill]] = target
    return targets


def open_rebalance(units, cash, opening, weights, buy_factor, sell_factor):
    open_values = units * opening
    available = cash + open_values.sum()
    # Find the largest opening allocation affordable after sales and friction.
    low, high = 0.0, available
    for _ in range(45):
        principal = (low + high) / 2
        delta = principal * weights - open_values
        sale_proceeds = -np.minimum(delta, 0).sum() * sell_factor
        purchase_cost = np.maximum(delta, 0).sum() * buy_factor
        if purchase_cost <= cash + sale_proceeds:
            low = principal
        else:
            high = principal
    delta = low * weights - open_values
    cash += -np.minimum(delta, 0).sum() * sell_factor
    cash -= np.maximum(delta, 0).sum() * buy_factor
    next_units = low * weights / opening
    return next_units, cash, delta


def simulate(market, symbols, targets, config, friction_multiplier=1):
    calendar = market.opens.loc[config["dates"]["backtest_start"]:].index
    opening_prices = market.opens.loc[calendar, symbols].to_numpy()
    closing_prices = market.closes.loc[calendar, symbols].to_numpy()
    distributions = market.distributions.loc[calendar, symbols].to_numpy()
    execution = config["execution"]
    cost = friction_multiplier * execution["cost_bps"] / 10_000
    slippage = friction_multiplier * execution["slippage_bps"] / 10_000
    buy_factor = (1 + cost) * (1 + slippage)
    sell_factor = (1 - cost) * (1 - slippage)
    delay = execution["distribution_delay_sessions"]

    cash = 1.0
    units = np.zeros(len(symbols))
    pending = 0.0
    payable = np.zeros(len(calendar) + delay)
    close_values = np.empty(len(calendar))
    turnover = np.zeros(len(calendar))
    trades = np.zeros(len(calendar), dtype=int)
    for i, date in enumerate(calendar):
        cash += payable[i]
        pending -= payable[i]
        prior_units = units
        if date in targets:
            opening = opening_prices[i]
            opening_value = cash + units @ opening + pending
            weights = targets[date].reindex(symbols).to_numpy()
            units, cash, delta = open_rebalance(
                units, cash, opening, weights, buy_factor, sell_factor
            )
            turnover[i] = np.abs(delta).sum() / opening_value
            trades[i] = np.count_nonzero(np.abs(delta) > 1e-10 * opening_value)
            if cash < 0 or (units < 0).any():
                raise ArithmeticError(f"Invalid opening state on {date.date()}")
        # Only owners from the prior close earn the ex-date payout. The
        # receivable is marked at close and settled independently of fills.
        earned = prior_units @ distributions[i]
        payable[i + delay] += earned
        pending += earned
        close_values[i] = cash + pending + units @ closing_prices[i]
    daily_returns = close_values / np.r_[1.0, close_values[:-1]] - 1
    return pd.DataFrame(
        {"return": daily_returns, "turnover": turnover, "trades": trades}, index=calendar
    )


def cash_proxy_returns(market, config):
    total_open, total_close = total_return_prices(market)
    proxy = config["cash_proxy"]
    returns = total_close[proxy].pct_change().loc[config["dates"]["backtest_start"]:].copy()
    first = returns.index[0]
    returns.iloc[0] = total_close.at[first, proxy] / total_open.at[first, proxy] - 1
    return returns


def summarize(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    curve = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    ann_factor = math.sqrt(252)
    vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(curve[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(vol * ann_factor),
        "sharpe": float(returns.mean() / vol * ann_factor) if vol > 0 else 0.0,
        "sharpe_excess": float(excess.mean() / excess_vol * ann_factor) if excess_vol > 0 else 0.0,
        "max_drawdown": float((curve / np.maximum.accumulate(curve) - 1).min()),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    earlier = daily_results.index <= is_end
    if earlier.sum() < 2 or (~earlier).sum() < 2:
        raise ValueError("Insufficient observations in IS or OOS")
    return {
        "is": summarize(daily_results.loc[earlier], risk_free),
        "oos": summarize(daily_results.loc[~earlier], risk_free),
        "full": summarize(daily_results, risk_free),
    }


def validate_config(config, symbols):
    signal = config["signal"]
    execution = config["execution"]
    robustness = config["robustness_is"]
    windows = [signal["ic_window_sessions"], *robustness["ic_window_sessions"]]
    if len(set(symbols)) != len(symbols) or any(not re.fullmatch(r"[A-Z]{1,5}", s) for s in symbols):
        raise ValueError("Expected distinct U.S. ETF ticker symbols")
    if not 3 <= signal["min_assets"] <= len(config["universe"]):
        raise ValueError("Invalid minimum cross-section size")
    if not 0 < signal["top_fraction"] <= 1 or not 0 < signal["min_ic_coverage"] <= 1:
        raise ValueError("Invalid portfolio fraction or IC coverage")
    if signal["ridge_penalty"] <= 0 or not 1 <= signal["max_factors"] <= 5:
        raise ValueError("Invalid ridge penalty or number of selected factors")
    sessions = (
        execution["signal_lag_sessions"], execution["distribution_delay_sessions"],
        signal["volume_sessions"], signal["trend_sessions"], signal["momentum_sessions"],
        signal["label_horizon_sessions"], *windows,
    )
    if any(type(n) is not int or n <= 0 for n in sessions) or len(set(windows)) != len(windows):
        raise ValueError("Expected positive integer windows and distinct IC trials")
    multiplier = robustness["friction_multiplier"]
    if not np.isfinite(multiplier) or multiplier <= 1 or any(
        not 0 <= execution[key] * multiplier < 10_000 for key in ("cost_bps", "slippage_bps")
    ):
        raise ValueError("Invalid costs or stress multiplier")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    start, first, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("data_start", "backtest_start", "is_end", "end")
    )
    if not start < first < is_end < end:
        raise ValueError("Expected chronological warmup, backtest start, IS end and OOS end")
    universe = config["universe"]
    symbol = config["benchmark"]
    symbols = [*universe, symbol, config["cash_proxy"]]
    validate_config(config, symbols)
    raw, fetched_at = fetch_data(symbols, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print(
        "PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, causal ex-date reinvestment "
        "for model prices, distributions separately credited in simulation",
        flush=True,
    )

    official_window = config["signal"]["ic_window_sessions"]
    variants = [(n, 1) for n in config["robustness_is"]["ic_window_sessions"]]
    variants.append((official_window, config["robustness_is"]["friction_multiplier"]))
    is_market = prepare_market(raw, config, is_end)
    is_proxy = cash_proxy_returns(is_market, config)
    for window, multiplier in variants:
        targets = monthly_targets(is_market, config, window)
        results = simulate(is_market, universe, targets, config, multiplier)
        stats = summarize(results, is_proxy)
        print(
            f"ROBUSTNESS IS (ic_window={window}, friction_x={multiplier}): "
            + json.dumps(stats, allow_nan=False), flush=True,
        )

    market = prepare_market(raw, config, end)
    risk_free = cash_proxy_returns(market, config)
    targets = monthly_targets(market, config, official_window)
    daily_results = simulate(market, universe, targets, config)
    official = period_metrics(daily_results, risk_free, is_end)
    if any(official[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official run needs executed trades in IS and OOS")
    first_date = daily_results.index[0]
    benchmark_targets = {first_date: pd.Series({symbol: 1.0})}
    benchmark_daily = simulate(market, [symbol], benchmark_targets, config)
    benchmark = period_metrics(benchmark_daily, risk_free, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK {symbol} {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(variants) + 1}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": first_date.date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
        },
        **official,
        "benchmark": {"name": f"{symbol} buy and hold", **benchmark["full"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()

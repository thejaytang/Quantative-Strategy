"""Monthly state-dependent CRRA allocation between SPY and synthetic cash.

Yaacov Kopeliovich and Michael Pokojovy (2024), Portfolio Optimization with
Feedback Strategies Based on Artificial Neural Networks (CC BY-NC-SA 4.0).
https://arxiv.org/abs/2411.09899
https://arxiv.org/html/2411.09899v1
Published article page: https://www.sciencedirect.com/science/article/pii/S1544612324012145

Related implementations consulted for ideas (CC BY-NC-SA 4.0):
https://github.com/mpokojovy/StochVolPortfolioML
https://github.com/mpokojovy/StochVolPortfolioML/blob/main/main.R
https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/GBM.run.R
https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/Heston01.run.R
https://github.com/mpokojovy/StochVolPortfolioML/blob/main/runs/Heston02.run.R
https://github.com/mpokojovy/StochVolPortfolioML/blob/main/lib/portfolio_lib.R
https://github.com/tidy-finance/website/blob/main/chapters/parametric-portfolio-policies.qmd
https://github.com/tidy-finance/website/blob/main/LICENSE.md

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0,
https://github.com/ranaroussi/yfinance) and FRED (https://fred.stlouisfed.org/series/DTB3).
TreasuryDirect documents the discount convention only:
https://www.treasurydirect.gov/marketable-securities/understanding-pricing/
Federal Reserve H.15 release documentation: https://www.federalreserve.gov/releases/h15/
"""

import sys

sys.dont_write_bytecode = True

import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from pandas.tseries.holiday import USFederalHolidayCalendar
from scipy.optimize import brentq


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def cached_csv(path, download):
    """Keep the complete source CSV and its acquisition time in one file."""
    marker = b"# fetched_at="
    if not path.is_file():
        payload = download()
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").encode("ascii")
        with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            temp_path = Path(temporary.name)
            try:
                temporary.write(marker + stamp + b"\n" + payload)
                temporary.close()
                temp_path.replace(path)
            finally:
                temp_path.unlink(missing_ok=True)

    header, separator, body = path.read_bytes().partition(b"\n")
    if not separator or not header.startswith(marker) or not body:
        raise ValueError(f"Invalid source snapshot in {path}")
    return BytesIO(body), datetime.fromisoformat(header[len(marker):].decode("ascii"))


def yahoo_csv(symbol, start, end):
    from yfinance import config as yahoo_config
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    # Daily chart history is public. Supply only the chart transport to yfinance.
    yahoo_config.debug.hide_exceptions = False
    chart_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"

    class ChartSource:
        def get(self, url, params=None, timeout=12):
            if url != chart_url:
                raise ValueError(f"Unexpected Yahoo chart URL for {symbol}")
            response = session.get(url, params=params, timeout=timeout, allow_redirects=False)
            if response.status_code != 200:
                raise RuntimeError(f"Yahoo Finance HTTP {response.status_code} for {symbol}")
            return response

        cache_get = get

    with new_session() as session:
        table = PriceHistory(ChartSource(), symbol, "America/New_York", session).history(
            start=start, end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=False, actions=True, repair=False,
            keepna=True, timeout=12,
        )
    if table.empty:
        raise RuntimeError(f"Yahoo Finance returned no data for {symbol}")
    # Yahoo sends JSON. yfinance's complete returned table is serialized unchanged.
    return table.to_csv().encode("utf-8")


def fred_csv(series, start, end):
    from yfinance._http import new_session

    with new_session() as session:
        response = session.get(
            "https://fred.stlouisfed.org/graph/fredgraph.csv",
            params={"id": series, "cosd": start, "coed": end},
            timeout=20, allow_redirects=False,
        )
    if response.status_code != 200:
        raise RuntimeError(f"FRED HTTP {response.status_code} for {series}")
    if series.encode("ascii") not in response.content.partition(b"\n")[0].split(b",")[-1]:
        raise RuntimeError(f"FRED response has no {series} column")
    return response.content


def fetch_raw_tables(config):
    cache = Path(__file__).parent / "data_cache"
    cache.mkdir(exist_ok=True)
    start, end = config["data_start"], config["backtest_end"]
    prices, stamps = {}, []
    for symbol in [*config["universe"], config["excess_reference"]]:
        body, stamp = cached_csv(
            cache / f"yahoo_{symbol}_{start}_{end}.csv", lambda: yahoo_csv(symbol, start, end),
        )
        prices[symbol] = pd.read_csv(body, index_col=0)
        stamps.append(stamp)

    series = config["cash_series"]
    body, stamp = cached_csv(
        cache / f"fred_{series}_{start}_{end}.csv", lambda: fred_csv(series, start, end),
    )
    rates = pd.read_csv(body, index_col=0, na_values=".")
    return prices, rates, max(*stamps, stamp).isoformat()
# --- END DATA FETCH ---


def validate_config(config):
    if config["universe"] != ["SPY"] or config["excess_reference"] != "BIL" or config["cash_series"] != "DTB3":
        raise ValueError("This strategy requires SPY, BIL and DTB3")
    dates = [config[key] for key in ("data_start", "backtest_start", "is_end", "backtest_end")]
    if any(pd.Timestamp(date).date().isoformat() != date for date in dates):
        raise ValueError("Use quoted ISO dates in config.yaml")
    if not dates[0] < dates[1] <= dates[2] < dates[3]:
        raise ValueError("Expected ordered warm-up, IS and OOS dates")
    if config["signal_lag_sessions"] < 1 or config["cash_release_lag_federal_days"] < 3:
        raise ValueError("Require a later-session fill and a minimum three-federal-business-day rate lag")
    validate_parameters(config)


def validate_parameters(config):
    if min(config["state_window"], config["scenario_window"]) < 2 or config["holding_sessions"] < 1:
        raise ValueError("Invalid state, estimation or holding window")
    if config["risk_aversion"] <= 0 or config["state_bandwidth"] <= 0 or not 0 <= config["state_mix"] <= 1:
        raise ValueError("Invalid utility or state weighting parameters")
    commission, slippage = config["commission_bps"], config["slippage_bps"]
    if min(commission, slippage) < 0 or commission + slippage >= 10_000:
        raise ValueError("Invalid commission or slippage")


def price_moves(table, start, end):
    dates = pd.to_datetime(table.index, utc=True, format="ISO8601").tz_convert("America/New_York")
    prices = table.set_axis(dates.tz_localize(None).normalize()).loc[start:end]
    if len(prices) < 2 or not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Expected a chronological, unique daily price history")
    if (pd.Timestamp(end) - prices.index[-1]).days > 4:
        raise ValueError("Price history does not cover the requested end")
    columns = ["Open", "Close", "Dividends"]
    if "Capital Gains" in prices:
        columns.append("Capital Gains")
    values = prices[columns].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values[:, :2] <= 0).any() or (values[:, 2:] < 0).any():
        raise ValueError("Missing or invalid open, close or distribution")
    moves = pd.DataFrame({"open": values[:, 0], "close": values[:, 1],
                          "distribution": values[:, 2:].sum(axis=1)}, index=prices.index)
    moves["intraday"] = moves["close"] / moves["open"]
    moves["overnight"] = (moves["open"] + moves["distribution"]) / moves["close"].shift()
    return moves


def cash_log_steps(rates, dates, release_lag):
    rates = rates.dropna().sort_index() / 100.0
    if not rates.index.is_unique or not np.isfinite(rates).all():
        raise ValueError("Invalid DTB3 observations")
    holidays = USFederalHolidayCalendar().holidays(rates.index.min(), dates[-1] + pd.Timedelta(days=30))
    available = np.busday_offset(rates.index.to_numpy(dtype="datetime64[D]"), release_lag,
                                 roll="forward", holidays=holidays.to_numpy(dtype="datetime64[D]"))
    # Convert a 91-day bill's discount price to its daily compound yield.
    daily_log_yield = -np.log1p(-rates.to_numpy() * (91 / 360)) / 91
    by_open = pd.Series(daily_log_yield, index=pd.DatetimeIndex(available)).groupby(level=0).last()
    known_at_open = by_open.reindex(dates, method="ffill")
    elapsed_days = dates.to_series().diff().dt.days
    return known_at_open.shift() * elapsed_days


def prepare_market(prices, rates, config, end):
    start = config["data_start"]
    market = price_moves(prices[config["universe"][0]], start, end)
    reference = price_moves(prices[config["excess_reference"]], start, end)
    if not market.index.equals(reference.index):
        raise ValueError("SPY and BIL trading dates differ")
    raw_rates = rates[config["cash_series"]].set_axis(pd.to_datetime(rates.index)).sort_index().loc[:end]
    if raw_rates.dropna().empty or (market.index[-1] - raw_rates.dropna().index[-1]).days > 7:
        raise ValueError("DTB3 history does not cover the requested period")
    market["cash_log_step"] = cash_log_steps(raw_rates, market.index, config["cash_release_lag_federal_days"])
    market["cash_open_log"] = market["cash_log_step"].cumsum()
    market["risky_open_log"] = np.log(market["overnight"] * market["intraday"].shift()).cumsum()
    market["risky_close_return"] = market["overnight"] * market["intraday"] - 1.0
    market["reference_intraday"] = reference["intraday"]
    market["reference_return"] = reference["overnight"] * reference["intraday"] - 1.0
    return market


def optimal_weight(state, risky_open_log, cash_open_log, decision, config):
    lag, horizon = config["signal_lag_sessions"], config["holding_sessions"]
    # The last admissible scenario ends at the signal day's already observed open.
    last = decision - lag - horizon
    first = last - config["scenario_window"] + 1
    if first < config["state_window"]:
        raise ValueError("Insufficient warm-up for the complete scenario window")
    history = state[first:last + 1]
    opens = slice(first + lag, last + lag + 1)
    ends = slice(first + lag + horizon, last + lag + horizon + 1)
    cash_gross = np.exp(cash_open_log[ends] - cash_open_log[opens])
    risky_gross = np.exp(risky_open_log[ends] - risky_open_log[opens])
    if not np.isfinite(history).all() or not np.isfinite(cash_gross).all() or not np.isfinite(risky_gross).all():
        raise ValueError("Missing data in a completed optimization scenario")

    # Centering at the current state only needs the scales of completed scenarios.
    scales = np.maximum(history.std(axis=0, ddof=1), 1e-12) * config["state_bandwidth"]
    log_kernel = -0.5 * np.square((history - state[decision]) / scales).sum(axis=1)
    kernel = np.exp(log_kernel - log_kernel.max())
    mix = config["state_mix"]
    probabilities = (1.0 - mix) / len(history) + mix * kernel / kernel.sum()
    spread = risky_gross - cash_gross
    risk_aversion = config["risk_aversion"]

    def marginal_utility(weight):
        gross = cash_gross + weight * spread
        return float(probabilities @ (spread * gross ** (-risk_aversion)))

    if marginal_utility(0.0) <= 0.0:
        return 0.0
    if marginal_utility(1.0) >= 0.0:
        return 1.0
    return brentq(marginal_utility, 0.0, 1.0, xtol=1e-10)


def signal_targets(market, config):
    returns = market["risky_close_return"]
    window = config["state_window"]
    cumulative = np.log1p(returns).rolling(window).sum()
    volatility = returns.rolling(window).std() * np.sqrt(SESSIONS_PER_YEAR)
    state = np.column_stack((cumulative, volatility))
    risky_open_log = market["risky_open_log"].to_numpy()
    cash_open_log = market["cash_open_log"].to_numpy()
    months = market.index.to_period("M")
    first_sessions = np.flatnonzero(~months.duplicated())
    start = market.index.searchsorted(pd.Timestamp(config["backtest_start"]))
    targets = np.full(len(market), np.nan)
    for fill in first_sessions[first_sessions >= start]:
        decision = fill - config["signal_lag_sessions"]
        targets[fill] = optimal_weight(state, risky_open_log, cash_open_log, decision, config)
    return targets


def trade_at_open(shares, cash, open_price, target, friction):
    risky_value = shares * open_price
    before = risky_value + cash
    desired = target * before - risky_value
    if abs(desired) <= before * 1e-12:
        return shares, cash, 0.0

    # Solve for the target fraction of post-cost value. Apply a cash bound on buys.
    if desired > 0.0:
        amount = min(desired / (1.0 + target * friction), cash / (1.0 + friction))
        cash -= amount * (1.0 + friction)
    else:
        amount = max(desired / (1.0 - target * friction), -risky_value)
        cash -= amount * (1.0 - friction)
    if cash < -before * 1e-12:
        raise ArithmeticError("Insufficient cash at the simulated open")
    return max(0.0, (risky_value + amount) / open_price), max(0.0, cash), abs(amount) / before


def backtest(market, config, targets):
    start = market.index.searchsorted(pd.Timestamp(config["backtest_start"]))
    friction = (config["commission_bps"] + config["slippage_bps"]) / 10_000
    cash, shares, previous_value = 1.0, 0.0, 1.0
    rows = []
    market_columns = ["open", "close", "distribution", "cash_log_step",
                      "reference_intraday", "reference_return"]
    for day, bar in enumerate(market[market_columns].itertuples(index=False, name=None)):
        if day < start:
            continue
        price_open, price_close, distribution, cash_log, ref_intraday, ref_return = bar
        if day == start:
            ref_return = ref_intraday - 1.0
        else:
            if not np.isfinite(cash_log):
                raise ValueError("No available cash rate before the simulated opening")
            cash *= np.exp(cash_log)
            shares += shares * distribution / price_open

        traded = 0.0
        if np.isfinite(targets[day]):
            shares, cash, traded = trade_at_open(shares, cash, price_open, targets[day], friction)
        value = shares * price_close + cash
        rows.append((value / previous_value - 1.0, ref_return, traded, int(traded > 0.0)))
        previous_value = value
    return pd.DataFrame(rows, index=market.index[start:],
                        columns=["return", "reference_return", "turnover", "n_trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["reference_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all() or not np.isfinite(excess).all():
        raise ValueError("Need at least two complete return observations per period")
    scale = np.sqrt(SESSIONS_PER_YEAR)
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(scale * vol),
        "sharpe": float(scale * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def periods(daily_results, cutoff):
    is_mask = daily_results.index <= pd.Timestamp(cutoff)
    return {"is": metrics(daily_results.loc[is_mask]), "oos": metrics(daily_results.loc[~is_mask]),
            "full": metrics(daily_results)}


def main():
    config_path = Path(__file__).parent / "config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    validate_config(config)
    prices, rates, fetched_at = fetch_raw_tables(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; Yahoo split-normalized prices; "
          "distributions reinvested at the ex-date open", flush=True)

    in_sample = prepare_market(prices, rates, config, config["is_end"])
    print("ROBUSTNESS (IS only)")
    trials = 0
    for name, overrides in config["robustness"].items():
        variant = {**config, **overrides}
        validate_parameters(variant)
        variant_results = backtest(in_sample, variant, signal_targets(in_sample, variant))
        print(f"{name}: {json.dumps(metrics(variant_results), allow_nan=False)}")
        trials += 1

    market = prepare_market(prices, rates, config, config["backtest_end"])
    official = backtest(market, config, signal_targets(market, config))
    trials += 1
    buy_once = np.full(len(market), np.nan)
    buy_once[market.index.get_loc(official.index[0])] = 1.0
    benchmark = periods(backtest(market, config, buy_once), config["is_end"])
    results = periods(official, config["is_end"])
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("Official strategy must execute trades in both periods")

    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        print(f"BENCHMARK {label.upper()} (SPY buy and hold): "
              f"{json.dumps(benchmark[label], allow_nan=False)}")

    print("LOOK_AHEAD_CHECK: prior-session close signal; completed scenarios only; "
          "open-only fill sizing; lagged DTB3; split-consistent prices and ex-date distributions; "
          "IS-only variants and fixed walk-forward OOS specification")
    print("RUN_STATUS: 已回测 | REVIEW_STATUS: pending review / new")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {"strategy": config["strategy"],
              "data_range": {"start": official.index[0].date().isoformat(),
                             "end": official.index[-1].date().isoformat()},
              **results, "benchmark": benchmark["full"]}
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

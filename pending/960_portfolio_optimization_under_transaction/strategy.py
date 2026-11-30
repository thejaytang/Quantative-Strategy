"""C376: Portfolio Optimization under Transaction Costs with Recursive Preferences.

Martin Herdegen, David Hobson, Alex S.L. Tse (2024), CC BY 4.0
https://arxiv.org/abs/2402.08387
https://arxiv.org/html/2402.08387v1
Data source: Yahoo Finance (SPY and BIL via yfinance) and FRED (DTB3 CSV).
References for design ideas, with an independent implementation:
- Ballast, Apache-2.0: https://github.com/caganco/ballast-bist
  https://raw.githubusercontent.com/caganco/ballast-bist/main/ballast/portfolio/rebalance_check.py
- Cvxportfolio, GPL-3.0-or-later: https://pypi.org/project/cvxportfolio/
  https://github.com/cvxgrp/cvxportfolio
  https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/simulator.py
- yfinance, Apache-2.0: https://github.com/ranaroussi/yfinance
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import signal

import numpy as np
import pandas as pd
import yaml


TRADING_DAYS = 252
INTRADAY_FRACTION = 6.5 / 24


# --- DATA FETCH (network) ---
def load_raw_data(config):
    from io import BytesIO
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    from curl_cffi.const import CurlHttpVersion
    from curl_cffi.requests import Session
    import yfinance as yf

    class YahooChartSession(Session):
        """Restrict the yfinance transport to public Yahoo Finance charts."""

        def request(self, method, url, **kwargs):
            chart_prefixes = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method.upper() != "GET" or not url.startswith(chart_prefixes):
                raise PermissionError("Only the public Yahoo Finance charts are enabled")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = pd.Timestamp(config["dates"]["price_start"])
    end = pd.Timestamp(config["dates"]["end"])
    rate_start = (start - pd.Timedelta(days=31)).date()
    symbols = config["universe"]
    if symbols != {"risky": "SPY", "excess_reference": "BIL", "cash_rate": "DTB3"}:
        raise ValueError("C376 uses the fixed SPY/BIL/DTB3 universe")

    def fetch_yahoo(symbol, session):
        end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
        raw = yf.Ticker(symbol, session=session).history(
            start=start.date().isoformat(), end=end_exclusive, interval="1d",
            auto_adjust=False, actions=True, repair=False, keepna=True, timeout=12,
        )
        if raw.empty or raw.index[-1].date() != end.date():
            raise ValueError(f"{symbol} did not return data through {end.date()}")
        # yfinance exposes a DataFrame. Cache its CSV serialization without transforms.
        return raw.to_csv().encode("utf-8")

    def fetch_fred():
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"
        params = {"cosd": rate_start.isoformat(), "coed": end.date().isoformat()}
        with Session(impersonate="chrome", http_version=CurlHttpVersion.V1_1, retry=1) as session:
            response = session.get(url, params=params, timeout=15, allow_redirects=False)
            if response.status_code != 200 or not response.content.startswith(
                (b"observation_date,DTB3", b"DATE,DTB3")
            ):
                raise ValueError(f"FRED did not return a DTB3 CSV (HTTP {response.status_code})")
            return response.content

    def read_or_fetch(filename, download, *args):
        path = cache_dir / filename
        if not path.exists():
            raw_bytes = download(*args)
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
                pending = Path(temp.name)
                try:
                    temp.write(f"# fetched_at={stamp}\n".encode("ascii"))
                    temp.write(raw_bytes)
                    temp.close()
                    pending.replace(path)
                finally:
                    pending.unlink(missing_ok=True)
        header, _, raw_bytes = path.read_bytes().partition(b"\n")
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        stamp = datetime.fromisoformat(header.decode("ascii").split("=", 1)[1])
        return pd.read_csv(BytesIO(raw_bytes)), stamp

    tables = {}
    timestamps = []
    with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        yf.config.debug.hide_exceptions = False
        with YahooChartSession(impersonate="chrome") as session:
            for role in ("risky", "excess_reference"):
                ticker = symbols[role]
                filename = f"yfinance_{ticker}_{start.date()}_{end.date()}.csv"
                tables[role], stamp = read_or_fetch(filename, fetch_yahoo, ticker, session)
                timestamps.append(stamp)
    rate_filename = f"fred_DTB3_{rate_start}_{end.date()}.csv"
    tables["cash_rate"], stamp = read_or_fetch(rate_filename, fetch_fred)
    timestamps.append(stamp)
    return tables, min(timestamps)
# --- END DATA FETCH ---


def price_relatives(raw):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str[:10], format="%Y-%m-%d"), name="date")
    if not dates.is_monotonic_increasing or dates.has_duplicates:
        raise ValueError("Price dates must be unique and ordered")
    prices = raw.set_index(dates)
    distributions = prices["Dividends"]
    if "Capital Gains" in prices:
        distributions = distributions + prices["Capital Gains"]
    if (not np.isfinite(prices[["Open", "Close", "Stock Splits"]]).all().all()
            or prices[["Open", "Close"]].le(0).any().any()
            or not np.isfinite(distributions).all() or distributions.lt(0).any()):
        raise ValueError("Missing or invalid prices or corporate actions")
    # Open/Close and distributions are on Yahoo's common split basis. The local
    # return on old exposure includes distributions reinvested at the ex-date open.
    overnight = (prices["Open"] + distributions) / prices["Close"].shift(1)
    intraday = prices["Close"] / prices["Open"]
    return pd.DataFrame({
        "overnight": overnight, "intraday": intraday,
        "risky_return": overnight * intraday - 1.0,
    })


def prepare_market(raw, rate_lag):
    if type(rate_lag) is not int or rate_lag < 7:
        raise ValueError("DTB3 requires a publication buffer of at least seven calendar days")
    market = price_relatives(raw["risky"])
    bills = price_relatives(raw["excess_reference"])["risky_return"]
    market["bill_return"] = bills.reindex(market.index)

    rates = raw["cash_rate"]
    observed = pd.to_datetime(rates.iloc[:, 0], format="%Y-%m-%d")
    discount = pd.to_numeric(rates["DTB3"], errors="coerce").to_numpy() / 100
    quoted_rates = pd.DataFrame({"rate_date": observed, "discount": discount}).dropna()
    if quoted_rates["rate_date"].duplicated().any() or quoted_rates.empty:
        raise ValueError("DTB3 must supply unique observations")
    quoted_rates["available_date"] = quoted_rates["rate_date"] + pd.Timedelta(days=rate_lag)
    # Convert a 91-day bill quoted on a 360-day discount basis to an annual log rate.
    quoted_rates["cash_rate"] = -np.log1p(-quoted_rates["discount"] * 91 / 360) * 365 / 91
    known = pd.merge_asof(
        market.index.to_frame(index=False), quoted_rates.sort_values("available_date"),
        left_on="date", right_on="available_date", direction="backward",
    ).set_index("date")
    market["rate_date"] = known["rate_date"]
    market["cash_rate"] = known["cash_rate"]
    # Use the rate already known at the previous close for both accrual legs.
    daily_log_rate = market["cash_rate"].shift(1) / 365
    days = market.index.to_series().diff().dt.days
    market["cash_overnight"] = np.exp(daily_log_rate * (days - INTRADAY_FRACTION))
    market["cash_intraday"] = np.exp(daily_log_rate * INTRADAY_FRACTION)
    market["calendar_days"] = days
    return market


def close_bands(market, model, friction):
    risk_aversion = float(model["risk_aversion"])
    substitution = float(model["elasticity_of_intertemporal_substitution"])
    impatience = float(model["time_preference_rate"])
    lookback = model["lookback_sessions"]
    if (not np.isfinite([risk_aversion, substitution, impatience]).all()
            or not (risk_aversion > 1 and 0 < substitution < 1 and impatience > 0)
            or type(lookback) is not int or lookback < 2):
        raise ValueError("Use R > 1, 0 < EIS < 1, positive impatience and a valid lookback")
    inverse_eis = 1 / substitution
    rolling = market["risky_return"].rolling(lookback)
    risk_free = market["cash_rate"]
    variance = (TRADING_DAYS * rolling.var()).where(lambda value: value > 0)
    excess_drift = TRADING_DAYS * rolling.mean() - risk_free
    merton = excess_drift / (risk_aversion * variance)
    center = merton.clip(0, 1)
    bands = pd.DataFrame({"lower": center, "upper": center, "second_order": False})
    if not model["use_band"] or friction == 0:
        return bands

    interior = merton.between(0, 1, inclusive="neither")
    q = merton[interior]
    delta = 3 * q.pow(2) * (1 - q).pow(2) / (4 * risk_aversion)
    half_width = np.cbrt(delta * 2 * friction)
    # Corollary 7.3 through order cost^(2/3), before buy/sell-specific linear terms.
    growth = risk_free[interior] + 0.5 * excess_drift[interior] * q
    merton_consumption = (impatience + (inverse_eis - 1) * growth) / inverse_eis
    sigma_term = 4 * merton_consumption / (3 * variance[interior] * q * (1 - q).pow(2))
    shift = sigma_term * half_width.pow(2)
    use_second_order = (merton_consumption > 0) & (shift < half_width)
    shift = shift.where(use_second_order, 0.0)
    bands.loc[interior, "lower"] = (q - shift - half_width).clip(0, 1)
    bands.loc[interior, "upper"] = (q - shift + half_width).clip(0, 1)
    bands.loc[interior, "second_order"] = use_second_order
    return bands


def move_to_weight(risky_value, cash, target, friction):
    value = risky_value + cash
    difference = target * value - risky_value
    if abs(difference) <= 1e-12 * value:
        return risky_value, cash, 0.0
    # Solve the target weight against wealth after the proportional cost.
    if difference > 0:
        buy = min(difference / (1 + target * friction), cash / (1 + friction))
        debit = min(cash, buy * (1 + friction))
        return risky_value + buy, cash - debit, buy / value
    sell = min(-difference / (1 - target * friction), risky_value)
    return risky_value - sell, cash + sell * (1 - friction), sell / value


def simulate(market, bands, friction):
    rows = market.join(bands[["lower", "upper"]])
    columns = ["overnight", "intraday", "cash_overnight", "cash_intraday", "lower", "upper"]
    if not np.isfinite(rows[columns]).all().all() or (rows["lower"] > rows["upper"]).any():
        raise ValueError("Simulation requires complete returns and a valid lagged band")
    risky_value = 0.0
    cash = 1.0
    previous_close_value = 1.0
    records = []
    for overnight, intraday, cash_overnight, cash_intraday, lower, upper in (
        rows[columns].itertuples(index=False, name=None)
    ):
        risky_value *= overnight
        cash *= cash_overnight
        open_weight = risky_value / (risky_value + cash)
        target = min(upper, max(lower, open_weight))
        risky_value, cash, turnover = move_to_weight(risky_value, cash, target, friction)
        if cash < 0 or risky_value < 0:
            raise RuntimeError("Negative cash or risky position after a fill")
        risky_value *= intraday
        cash *= cash_intraday
        close_value = risky_value + cash
        records.append((close_value / previous_close_value - 1, turnover, int(turnover > 0)))
        previous_close_value = close_value
    return pd.DataFrame(records, index=rows.index, columns=["daily_return", "turnover", "n_trades"])


def friction_rate(execution):
    cost = float(execution["cost_bps"])
    slippage = float(execution["slippage_bps"])
    if min(cost, slippage) < 0 or not 0 <= cost + slippage < 10_000:
        raise ValueError("Cost and slippage must be nonnegative with their sum below 10,000 bps")
    return (cost + slippage) / 10_000


def run_strategy(market, start, model, execution):
    lag = execution["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Signals must be delayed by at least one exchange session")
    friction = friction_rate(execution)
    close_signals = close_bands(market, model, friction)
    open_bands = close_signals.shift(lag).loc[start:]
    return simulate(market.loc[start:], open_bands, friction), open_bands


def metrics(daily_results, market):
    market = market.loc[daily_results.index]
    returns = daily_results["daily_return"].to_numpy()
    bills = market["bill_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(bills).all():
        raise ValueError("Metrics need a complete BIL reference and at least two returns")
    wealth = np.concatenate(([1.0], np.cumprod(1.0 + returns)))
    years = market["calendar_days"].sum() / 365.25
    daily_volatility = returns.std(ddof=1)
    excess = returns - bills
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (1 / years) - 1),
        "ann_vol": float(daily_volatility * np.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() * np.sqrt(TRADING_DAYS) / daily_volatility)
        if daily_volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(TRADING_DAYS) / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, market, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], market),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], market),
        "full": metrics(daily_results, market),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    start, is_end, end = (pd.Timestamp(dates[key]) for key in ("start", "is_end", "end"))
    if not pd.Timestamp(dates["price_start"]) < start < is_end < end:
        raise ValueError("Expected price_start < start < is_end < end")
    execution, model = config["execution"], config["model"]
    raw, fetched_at = load_raw_data(config)
    market = prepare_market(raw, execution["rate_publication_lag_days"]).loc[:end]
    if not all(date in market.index for date in (start, is_end, end)):
        raise ValueError("SPY history does not cover the configured sample or split")

    is_market = market.loc[:is_end]
    trials = 1  # The default specification is counted once.
    for variant in config["robustness"]:
        alternative_execution = {**execution, **variant.get("execution", {})}
        variant_results, _ = run_strategy(
            is_market, start, {**model, **variant.get("model", {})}, alternative_execution,
        )
        trials += 1
        print(f"ROBUSTNESS IS {variant['name']}: "
              + json.dumps(metrics(variant_results, is_market), allow_nan=False))

    daily_results, open_bands = run_strategy(market, start, model, execution)
    official = period_metrics(daily_results, market, is_end)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) < 1:
        raise RuntimeError("The official specification must generate fills in each period")
    benchmark_bands = pd.DataFrame({"lower": 1.0, "upper": 1.0}, index=daily_results.index)
    benchmark_results = simulate(market.loc[start:], benchmark_bands, friction_rate(execution))
    benchmark = period_metrics(benchmark_results, market, is_end)

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close (auto_adjust=False), "
          "ex-date distributions reinvested at the open")
    print(f"SECOND_ORDER_BAND_SESSIONS: {int(open_bands['second_order'].sum())}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK SPY BUY_AND_HOLD {period.upper()}: "
              + json.dumps(benchmark[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {
            "start": start.date().isoformat(), "is_end": is_end.date().isoformat(),
            "oos_start": market.index[market.index > is_end][0].date().isoformat(),
            "end": end.date().isoformat(),
        },
        **official,
        "benchmark": {"name": "SPY buy and hold", **benchmark},
    }, allow_nan=False))


def stop_at_deadline(_signum, _frame):
    raise SystemExit("The backtest reached its 180-second time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(180)
    try:
        main()
    finally:
        signal.alarm(0)

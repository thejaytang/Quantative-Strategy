"""Monthly SPY/IEF rotation based on macro-proxy cluster contraction.

Paper: An Exploration to the Correlation Structure and Clustering of
Macroeconomic Variables, Garvit Arora, Shubhangi Tiwari, Ying Wu and Xuan Mei
(2024), CC BY 4.0, https://arxiv.org/abs/2401.10162
https://arxiv.org/html/2401.10162v3
https://creativecommons.org/licenses/by/4.0/

References for comparison, with no code or data copied:
VarClusHi (GPL-3.0), https://github.com/jingtt/varclushi
https://raw.githubusercontent.com/jingtt/varclushi/master/varclushi/varclushi.py
https://pypi.org/project/varclushi/
Macro Regime Allocation (MIT), https://github.com/tejaspandya9598/macro-regime-allocation
https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/scripts/walkforward_regimes.py
QuantConnect PCA tutorial (code license unspecified), read-only:
https://www.quantconnect.com/forum/discussion/6868/from-research-to-production-principle-component-analysis/p1

Data source: Yahoo Finance via yfinance and FRED public CSV exports.
https://finance.yahoo.com/
https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10
"""

from datetime import UTC, datetime
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def cached_csv(path, download, required_columns):
    is_cached = path.is_file()
    if is_cached:
        header, _, payload = path.read_bytes().partition(b"\n")
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path.name}")
        fetched_at = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode())
    else:
        payload = download()
        fetched_at = datetime.now(UTC)
        header = f"# fetched_at={fetched_at.isoformat()}".encode()

    table = pd.read_csv(BytesIO(payload))
    if table.empty or not set(required_columns).issubset(table.columns):
        raise ValueError(f"Malformed data from the source for {path.name}")

    if not is_cached:
        with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(header + b"\n" + payload)
        temporary_path.replace(path)
    return table, fetched_at


def download_yahoo(ticker, start, end):
    import yfinance as yf

    history = yf.Ticker(ticker).history(
        start=start, end=end, interval="1d", auto_adjust=False, actions=True,
        repair=False, timeout=12,
    )
    if history.empty:
        raise RuntimeError(f"Yahoo Finance returned no data for {ticker}")
    return history.to_csv().encode("utf-8")


def download_fred(series, start, end):
    from curl_cffi import Curl, CurlError, CurlHttpVersion, CurlInfo, CurlOpt

    endpoint = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    ranged_url = f"{endpoint}&cosd={start}&coed={end}"
    for url, version in ((ranged_url, CurlHttpVersion.V1_1), (endpoint, CurlHttpVersion.V2_0)):
        body = BytesIO()
        client = Curl()
        try:
            client.setopt(CurlOpt.URL, url.encode())
            client.setopt(CurlOpt.HTTP_VERSION, version)
            client.setopt(CurlOpt.USERAGENT, b"curl-cffi (public research CSV)")
            client.setopt(CurlOpt.CONNECTTIMEOUT, 8)
            client.setopt(CurlOpt.TIMEOUT, 15)
            client.setopt(CurlOpt.WRITEDATA, body)
            client.perform()
            status = client.getinfo(CurlInfo.RESPONSE_CODE)
            if status == 200:
                return body.getvalue()
            error = f"HTTP {status}"
        except CurlError as exc:
            error = str(exc)
        finally:
            client.close()
    raise RuntimeError(f"FRED download failed for {series}: {error}")


def fetch_raw_data(tickers, fred_ids, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    start_date = start.date().isoformat()
    end_date = end.date().isoformat()
    market, fred, timestamps = {}, {}, []
    yahoo_paths = {}
    for ticker in tickers:
        if re.fullmatch(r"[A-Z]{1,5}", ticker) is None:
            raise ValueError(f"Invalid ETF symbol: {ticker}")
        yahoo_paths[ticker] = cache_dir / f"yahoo_{ticker}_{start_date}_{end_exclusive}.csv"
    with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as metadata_dir:
        if any(not path.is_file() for path in yahoo_paths.values()):
            import yfinance as yf

            yf.set_tz_cache_location(metadata_dir)
        for ticker, path in yahoo_paths.items():
            market[ticker], stamp = cached_csv(
                path, lambda: download_yahoo(ticker, start_date, end_exclusive),
                ("Date", "Open", "Close", "Dividends", "Stock Splits"),
            )
            timestamps.append(stamp)

    for series in fred_ids:
        if re.fullmatch(r"[A-Z0-9]+", series) is None:
            raise ValueError(f"Invalid FRED series ID: {series}")
        fred[series], stamp = cached_csv(
            cache_dir / f"fred_{series}_{start_date}_{end_date}.csv",
            lambda: download_fred(series, start_date, end_date), ("observation_date", series),
        )
        timestamps.append(stamp)
    return market, fred, max(timestamps)
# --- END DATA FETCH ---


def prepare_market(raw_market, calendar_ticker):
    market = {}
    for ticker, raw in raw_market.items():
        dates = pd.to_datetime(raw["Date"].str[:10], format="%Y-%m-%d")
        daily = raw.set_index(pd.DatetimeIndex(dates, name="date"))
        distributions = daily["Dividends"] + daily.get("Capital Gains", 0)
        prices = daily[["Open", "Close"]].rename(columns=str.lower).assign(distributions=distributions)
        if (not prices.index.is_monotonic_increasing or not prices.index.is_unique
                or not np.isfinite(prices).all().all() or (prices[["open", "close"]] <= 0).any().any()
                or (distributions < 0).any()):
            raise ValueError(f"Missing or invalid market observations for {ticker}")
        market[ticker] = prices

    calendar = market[calendar_ticker].index
    for ticker, prices in market.items():
        if not prices.index.equals(calendar):
            raise ValueError(f"Different trading calendars for {ticker} and {calendar_ticker}")
    return market


def gross_total_returns(prices):
    return (prices["close"] + prices["distributions"]) / prices["close"].shift(1)


def monthly_inputs(market, raw_fred, universe, fred_config, dates):
    calendar = market[universe["equity"]].index
    months = calendar.to_period("M")
    month_index = pd.period_range(months[0], months[-1], freq="M")
    rates = fred_config["rate_differences"]
    inputs = pd.DataFrame(index=month_index)
    for series, table in raw_fred.items():
        observation_dates = pd.to_datetime(table["observation_date"], format="%Y-%m-%d")
        quotes = pd.Series(pd.to_numeric(table[series], errors="raise").to_numpy(),
                           index=pd.DatetimeIndex(observation_dates))
        if not quotes.index.is_unique:
            raise ValueError(f"Duplicate observations in {series}")
        quotes = quotes.sort_index().loc[dates["data_start"]:dates["end"]].dropna()
        if not np.isfinite(quotes).all() or (series not in rates and (quotes <= 0).any()):
            raise ValueError(f"Invalid observations in {series}")
        monthly = quotes.groupby(quotes.index.to_period("M")).last()
        inputs[series] = monthly if series in rates else np.log(monthly)

    def monthly_log_index(ticker):
        log_index = np.log(gross_total_returns(market[ticker]).fillna(1.0)).cumsum()
        return log_index.groupby(months).last()

    for ticker in universe["sector_proxies"]:
        inputs[ticker] = monthly_log_index(ticker)
    high_yield, investment_grade = universe["credit_proxy"]
    inputs["credit"] = monthly_log_index(high_yield) - monthly_log_index(investment_grade)
    return inputs


def principal_components(correlation, members):
    return np.linalg.eigh(correlation[np.ix_(members, members)])


def reassign_variables(vectors, correlation, clusters):
    """Reassign once in column order, updating both affected directions on a move."""
    def direction(members):
        eigenvalues, eigenvectors = principal_components(correlation, members)
        return (vectors[:, members] @ eigenvectors[:, -1]) / np.sqrt(eigenvalues[-1])

    directions = np.stack([direction(members) for members in clusters])
    cluster_for = {variable: index for index, members in enumerate(clusters) for variable in members}
    for variable in range(vectors.shape[1]):
        origin = cluster_for[variable]
        scores = (directions @ vectors[:, variable]) ** 2
        destination = int(np.argmax(scores))
        if len(clusters[origin]) > 1 and scores[destination] > scores[origin] + 1e-12:
            clusters[origin].remove(variable)
            clusters[destination].append(variable)
            directions[origin] = direction(clusters[origin])
            directions[destination] = direction(clusters[destination])


def cluster_count(window, cutoff):
    centered = window - window.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    if (norms < 1e-12).any():
        return np.nan
    vectors = centered / norms
    correlation = vectors.T @ vectors
    clusters = [list(range(vectors.shape[1]))]

    while len(clusters) < vectors.shape[1]:
        candidates = []
        for index, members in enumerate(clusters):
            if len(members) < 2:
                continue
            eigenvalues, eigenvectors = principal_components(correlation, members)
            if eigenvalues[-2] >= cutoff:
                candidates.append((eigenvalues[-2], index, eigenvalues, eigenvectors))

        candidates.sort(key=lambda candidate: candidate[0], reverse=True)
        for _, index, eigenvalues, eigenvectors in candidates:
            # Eigenvector coefficient times sqrt(eigenvalue) is the cosine
            # of the unit feature vector with the corresponding component.
            squared_cosines = eigenvectors[:, -2:] ** 2 * eigenvalues[-2:]
            first = squared_cosines[:, 1] > squared_cosines[:, 0]
            members = np.asarray(clusters[index])
            if first.any() and not first.all():
                clusters[index] = members[first].tolist()
                clusters.append(members[~first].tolist())
                reassign_variables(vectors, correlation, clusters)
                break
        else:
            break

    return len(clusters)


def monthly_signals(inputs, model, lag_months, universe):
    changes = pd.concat([inputs.diff(horizon) for horizon in model["difference_months"]], axis=1)
    values = changes.to_numpy()
    lookback = model["lookback_months"]
    counts = np.full(len(changes), np.nan)
    for end in range(lookback, len(changes) + 1):
        window = values[end - lookback:end]
        if np.isfinite(window).all():
            counts[end - 1] = cluster_count(window, model["second_eigenvalue_cutoff"])

    count = pd.Series(counts, index=changes.index + lag_months, name="cluster_count")
    baseline = count.shift(1).rolling(model["baseline_months"]).median()
    defensive = count <= baseline - model["cluster_drop"]
    targets = pd.Series(np.where(defensive, universe["defensive"], universe["equity"]), index=count.index)
    return targets[count.notna() & baseline.notna()]


def execution_schedule(calendar, evaluation_start, signals, lag_sessions):
    first_date = calendar[calendar >= evaluation_start][0]
    months = calendar.to_period("M")
    targets = {}
    last_ready = None
    for signal_index in np.flatnonzero(months[1:] != months[:-1]):
        fill_index = signal_index + lag_sessions
        if fill_index >= len(calendar):
            break
        fill_date = calendar[fill_index]
        target = signals.get(months[signal_index])
        if fill_date <= first_date and target is not None:
            last_ready = target
        if fill_date >= first_date:
            if target is None:
                raise ValueError(f"No complete signal window for {calendar[signal_index].date()}")
            targets[fill_date] = target
    if last_ready is None:
        raise ValueError("The evaluation starts before the first usable signal")
    targets.setdefault(first_date, last_ready)
    return targets


def backtest(market, calendar, targets, execution):
    commission = execution["commission_bps"] / 10_000
    slippage = execution["slippage_bps"] / 10_000
    current = None
    units, cash, previous_value = 0.0, 1.0, 1.0
    records = []

    for day in calendar:
        target = targets.get(day)
        traded_value, trades, switches = 0.0, 0, 0
        opening_value = cash
        distribution_due = 0.0
        if current is not None:
            opening_value += units * market[current].at[day, "open"]
            distribution_due = units * market[current].at[day, "distributions"]

        if target is not None:
            if current is not None and target != current:
                sale = units * market[current].at[day, "open"]
                cash += sale * (1 - slippage) * (1 - commission)
                traded_value += sale
                trades += 1
                switches += 1
                units = 0.0

            if cash > 0.0:
                buy = cash / ((1 + slippage) * (1 + commission))
                units += buy / market[target].at[day, "open"]
                traded_value += buy
                trades += 1
                cash = 0.0  # The buy spends exactly the available budget including both costs.
            current = target

        cash += distribution_due  # Credit the previous close's position after sizing today's trades.
        value = cash + units * market[current].at[day, "close"] if current is not None else cash
        records.append((value / previous_value - 1, traded_value / opening_value, trades, switches, cash))
        previous_value = value

    return pd.DataFrame(records, index=calendar, columns=["return", "turnover", "trades", "switches", "cash"])


def metrics(daily, risk_free, period_start):
    returns = daily["return"]
    excess = returns - risk_free.loc[daily.index]
    equity = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    elapsed_years = max((daily.index[-1] - period_start).days, 1) / 365.2425
    annual_scale = np.sqrt(252)
    vol, excess_vol = returns.std(), excess.std()
    return {
        "cagr": float(equity[-1] ** (1 / elapsed_years) - 1),
        "ann_vol": float(vol * annual_scale) if len(returns) > 1 else None,
        "sharpe": float(returns.mean() / vol * annual_scale) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_scale) if excess_vol > 0 else None,
        "max_drawdown": float((equity / np.maximum.accumulate(equity) - 1).min()),
        "total_return": float(equity[-1] - 1),
        "turnover": float(daily["turnover"].mean() * 252),
        "n_trades": int(daily["trades"].sum()),
    }


def run_spec(inputs, market, calendar, config, model, execution, dates):
    lag_months = config["fred"]["publication_lag_months"]
    if (lag_months < 1 or execution["lag_sessions"] < 1 or model["lookback_months"] < 3
            or model["baseline_months"] < 1 or model["cluster_drop"] <= 0
            or model["second_eigenvalue_cutoff"] <= 0 or min(model["difference_months"]) < 1
            or not 0 <= execution["commission_bps"] < 10_000
            or not 0 <= execution["slippage_bps"] < 10_000):
        raise ValueError("Invalid model, timing or execution settings")

    last_reference_month = calendar[-1].to_period("M") - lag_months
    signals = monthly_signals(inputs.loc[:last_reference_month], model, lag_months, config["universe"])
    targets = execution_schedule(calendar, dates["evaluation_start"], signals, execution["lag_sessions"])
    days = calendar[calendar >= dates["evaluation_start"]]
    return backtest(market, days, targets, execution), targets


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    if not dates["data_start"] < dates["evaluation_start"] < dates["oos_start"] <= dates["end"]:
        raise ValueError("Invalid date ordering")
    universe = config["universe"]
    fred_config = config["fred"]
    tickers = list(dict.fromkeys([universe["equity"], universe["defensive"], universe["benchmark"],
                                  universe["risk_free"], *universe["sector_proxies"], *universe["credit_proxy"]]))
    fred_ids = [*fred_config["rate_differences"], *fred_config["log_differences"]]
    raw_market, raw_fred, fetched_at = fetch_raw_data(tickers, fred_ids, dates["data_start"], dates["end"])
    market = prepare_market(raw_market, universe["equity"])
    inputs = monthly_inputs(market, raw_fred, universe, fred_config, dates)
    calendar = market[universe["equity"]].index
    first_date = calendar[calendar >= dates["evaluation_start"]][0]
    bills = market[universe["risk_free"]]
    risk_free = gross_total_returns(bills) - 1
    risk_free.at[first_date] = bills.at[first_date, "close"] / bills.at[first_date, "open"] - 1

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC (auto_adjust=False) with separate cash distributions")
    print("ROBUSTNESS (IS only)")
    trials = 0
    is_calendar = calendar[calendar < dates["oos_start"]]
    for variant in config["robustness"]:
        model = config["model"] | variant.get("model", {})
        execution = config["execution"] | variant.get("execution", {})
        daily, _ = run_spec(inputs, market, is_calendar, config, model, execution, dates)
        trials += 1
        print(f"{variant['label']}: {json.dumps(metrics(daily, risk_free, first_date), allow_nan=False)}")

    daily, targets = run_spec(inputs, market, calendar, config, config["model"], config["execution"], dates)
    trials += 1
    is_daily = daily.loc[daily.index < dates["oos_start"]]
    oos_daily = daily.loc[daily.index >= dates["oos_start"]]
    switches = int(daily["switches"].sum())
    if switches == 0 or (daily["cash"] < 0).any():
        raise RuntimeError("The backtest must contain allocation switches and nonnegative cash")

    benchmark_ticker = universe["benchmark"]
    benchmark_daily = backtest(market, daily.index, dict.fromkeys(targets, benchmark_ticker), config["execution"])
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_date.date().isoformat(), "end": daily.index[-1].date().isoformat()},
        "is": metrics(is_daily, risk_free, first_date),
        "oos": metrics(oos_daily, risk_free, is_daily.index[-1]),
        "full": metrics(daily, risk_free, first_date),
        "benchmark": {"ticker": benchmark_ticker, **metrics(benchmark_daily, risk_free, first_date)},
    }
    print(f"ALLOCATION_SWITCHES: {switches}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

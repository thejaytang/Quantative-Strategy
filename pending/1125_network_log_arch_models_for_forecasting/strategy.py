"""C585. Research backtest of a lagged network volatility allocation.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF bars and actions.
Paper: Raffaele Mattera and Philipp Otto (2023), Network log-ARCH models for
forecasting stock market volatility, https://arxiv.org/abs/2303.11064 (CC BY 4.0).
Journal version: https://eprints.gla.ac.uk/316957/1/316957.pdf (CC BY-NC-ND 4.0).
References read for methodology only. No reference code or sample data copied.
- https://github.com/philot789/Network_ARCH and https://philot789.github.io/Network_ARCH/
  (authors' replication notebook, no code license stated).
- https://cran.r-project.org/package=spGARCH and https://github.com/cran/spGARCH
  (GPL-2 or GPL-3), with https://journal.r-project.org/articles/RJ-2019-053/ (CC BY 4.0).
- https://pypi.org/project/arch/ and https://arch.readthedocs.io/en/latest/univariate/forecasting.html
  (arch software, NCSA).
"""

import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def fetch_raw_tables(symbols, start, end):
    """Return the unmodified yfinance tables and most recent fetch timestamp."""
    from curl_cffi.requests import Session
    from yfinance import config as yf_config
    from yfinance.scrapers.history import PriceHistory

    class YahooChart:
        def __init__(self, session):
            self.session = session

        def get(self, url, params, timeout):
            # PriceHistory parses anonymous chart data. Keep requests on the chart host.
            if not url.startswith("https://query2.finance.yahoo.com/v8/finance/chart/"):
                raise ValueError(f"Unexpected yfinance endpoint: {url}")
            response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
            if response.status_code != 200:
                raise RuntimeError(f"Yahoo Finance returned HTTP {response.status_code} for {url}")
            return response

        cache_get = get

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    tables, timestamps = {}, []
    yf_config.debug.hide_exceptions = False
    with Session(impersonate="chrome") as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = cache_dir / f"yahoo_{symbol}_{start.date()}_{end.date()}.csv"
            if not path.exists():
                raw = PriceHistory(chart, symbol, "America/New_York").history(
                    start=start.date().isoformat(), end=end_exclusive.date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=12,
                )
                if raw.empty:
                    raise ValueError(f"No Yahoo Finance observations for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                payload = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
                    temp.write(payload)
                Path(temp.name).replace(path)
            header, separator, payload = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.decode().split("=", 1)[1]))
            tables[symbol] = pd.read_csv(io.BytesIO(payload), index_col="Date")
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


def prepare_prices(tables, calendar_symbol, start, end, variance_floor):
    indexed = {}
    for symbol, table in tables.items():
        table = table.copy()
        table.index = pd.to_datetime(table.index, utc=True).tz_convert("America/New_York").tz_localize(None)
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Duplicate or unordered sessions for {symbol}")
        indexed[symbol] = table.loc[start:end]

    sessions = indexed[calendar_symbol].index
    if (sessions.empty or sessions[0] > start + pd.Timedelta(days=7)
            or sessions[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Incomplete benchmark calendar for the requested range")

    columns = {}
    for symbol, table in indexed.items():
        if not table.index.equals(sessions):
            raise ValueError(f"Mismatched sessions for {symbol}")
        raw_open, high, low, raw_close = table[["Open", "High", "Low", "Close"]].to_numpy().T
        distributions = (table["Dividends"] + table.get("Capital Gains", 0.0)).to_numpy()
        ohlc = np.stack((raw_open, high, low, raw_close))
        if (not np.isfinite(ohlc).all() or np.any(ohlc <= 0) or np.any(high < low)
                or not np.isfinite(distributions).all() or np.any(distributions < 0)):
            raise ValueError(f"Invalid prices or distributions for {symbol}")

        # Yahoo bars already reflect splits. Reinvest ex-date distributions at
        # the open. The index level at today's open uses no part of today's close.
        overnight = np.r_[1.0, (raw_open[1:] + distributions[1:]) / raw_close[:-1]]
        intraday = raw_close / raw_open
        total_close = np.cumprod(overnight * intraday)
        total_open = np.r_[1.0, total_close[:-1]] * overnight
        variance = np.square(np.log(high / low)) / (4 * np.log(2))
        columns[symbol] = (total_open, total_close, np.log(np.maximum(variance, variance_floor)))

    return sessions, columns


def lag_features(log_variance, total_close, lookback, neighbors):
    """Build own log variance and one- and two-step graph aggregates at each close."""
    days, assets = log_variance.shape
    own = log_variance[:, :, None] * np.eye(assets)
    if neighbors == 0:
        return own

    close_returns = np.diff(np.log(total_close), axis=0)
    network = np.full((days, assets, 2), np.nan)
    for day in range(lookback, days):
        corr = np.corrcoef(close_returns[day - lookback:day], rowvar=False)
        if not np.isfinite(corr).all():
            raise ValueError("Undefined correlation in a trailing network window")
        np.fill_diagonal(corr, -np.inf)
        nearest = np.argsort(-corr, axis=1, kind="stable")[:, :neighbors]
        # Row i takes equal weights from its own nearest neighbors.
        one_step = log_variance[day, nearest].mean(axis=1)
        network[day, :, 0] = one_step
        network[day, :, 1] = one_step[nearest].mean(axis=1)
    return np.concatenate((own, network), axis=2)


def fit_forecast(training_x, training_y, current_x, penalty):
    """Ridge with ETF fixed effects and trailing residual smearing by ETF."""
    feature_mean = training_x.mean(axis=0)
    response_mean = training_y.mean(axis=0)
    centered = training_x - feature_mean
    feature_count = current_x.shape[-1]
    design = centered.reshape(-1, feature_count)
    scale = np.sqrt(np.mean(design**2, axis=0))
    scale[scale == 0] = 1
    design /= scale
    response = (training_y - response_mean).ravel()
    coefficients = np.linalg.solve(
        design.T @ design / len(response) + penalty * np.eye(feature_count),
        design.T @ response / len(response),
    )
    residuals = (response - design @ coefficients).reshape(training_y.shape)
    point = response_mean + ((current_x - feature_mean) / scale) @ coefficients
    expected_variance = np.exp(point) * np.exp(residuals).mean(axis=0)
    return point, expected_variance


def predict_weights(log_variance, close, rebalance_days, lag, model):
    lookback, neighbors = model["correlation_sessions"], model["neighbors"]
    training_days = model["training_sessions"]
    if lookback < 2 or not 0 <= neighbors < close.shape[1] or training_days < 2:
        raise ValueError("Invalid network or training window")
    if lag < 1 or model["ridge_penalty"] <= 0 or model["variance_floor"] <= 0:
        raise ValueError("Lag, ridge penalty and variance floor must be positive")
    features = lag_features(log_variance, close, lookback, neighbors)
    targets, log_predictions = {}, {}
    for fill_day in rebalance_days:
        origin = fill_day - lag
        first_label = origin - training_days + 1
        first_feature = first_label - lag
        if first_feature < lookback:
            raise ValueError("Insufficient history for the first rebalance")
        point, variance = fit_forecast(
            features[first_feature:origin + 1 - lag], log_variance[first_label:origin + 1],
            features[origin], model["ridge_penalty"],
        )
        inverse_vol = 1 / np.sqrt(np.maximum(variance, model["variance_floor"]))
        if not np.isfinite(inverse_vol).all() or inverse_vol.sum() <= 0:
            raise ValueError("Unusable forecast at rebalance")
        targets[fill_day] = inverse_vol / inverse_vol.sum()
        log_predictions[fill_day] = point
    return targets, log_predictions


def fill_at_open(positions, cash, prices, weights, friction):
    invested = positions * prices
    opening_value = cash + invested.sum()
    # Solve for target invested value after the fees on both sides of the rebalance.
    lower, upper = 0.0, opening_value
    for _ in range(45):
        mid = (lower + upper) / 2
        fees = friction * np.abs(mid * weights - invested).sum()
        if mid + fees <= opening_value:
            lower = mid
        else:
            upper = mid

    change = lower * weights - invested
    change[np.abs(change) < opening_value * 1e-12] = 0
    sells, buys = np.maximum(-change, 0), np.maximum(change, 0)
    cash += sells.sum() * (1 - friction)
    buy_cost = buys.sum() * (1 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
        buy_cost = cash
    cash -= buy_cost
    turnover = (buys.sum() + sells.sum()) / opening_value
    trades = int(np.count_nonzero(buys) + np.count_nonzero(sells))
    return (invested - sells + buys) / prices, cash, turnover, trades


def backtest(open_prices, close_prices, start, stop, targets, friction):
    positions = np.zeros(open_prices.shape[1])
    cash, previous_value = 1.0, 1.0
    daily_results = np.zeros((stop - start, 3))
    for day in range(start, stop):
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, open_prices[day], targets[day], friction,
            )
        closing_value = cash + positions @ close_prices[day]
        daily_results[day - start] = (closing_value / previous_value - 1, turnover, trades)
        previous_value = closing_value
    return daily_results


def metrics(daily_results, risk_free):
    returns, turnover, trades = daily_results.T
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    ann_vol = returns.std(ddof=1) * np.sqrt(252)
    excess = returns - risk_free
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(ann_vol),
        "sharpe": float(returns.mean() * 252 / ann_vol) if ann_vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(252)) if excess_vol else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(turnover.mean() * 252),
        "n_trades": int(trades.sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    data_start, initial, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < initial <= is_end < end:
        raise ValueError("Expected warm-up, IS and OOS dates in chronological order")

    universe, model, execution = (config[key] for key in ("universe", "model", "execution"))
    sectors, benchmark, risk_free = (universe[key] for key in ("sectors", "benchmark", "risk_free_proxy"))
    symbols = [*sectors, benchmark, risk_free]
    if len(sectors) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Expected distinct sector, benchmark and risk-free symbols")
    if any(not re.fullmatch(r"[A-Z][A-Z0-9]{0,9}", symbol) for symbol in symbols):
        raise ValueError("Expected plain US ETF ticker symbols")
    lag = execution["lag_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    robustness = config["robustness"]
    high_friction = friction * robustness["friction_multiplier"]
    if not 0 <= friction <= high_friction < 1 or min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Invalid execution frictions")

    tables, fetched_at = fetch_raw_tables(symbols, data_start, end)
    sessions, prices = prepare_prices(tables, benchmark, data_start, end, model["variance_floor"])
    start = sessions.searchsorted(initial, side="left")
    is_stop = sessions.searchsorted(is_end, side="right")
    stop = len(sessions)
    if is_stop - start < 2 or stop - is_stop < 2:
        raise ValueError("Insufficient sessions in IS or OOS period")

    sector_open, sector_close, log_variance = np.stack([prices[symbol] for symbol in sectors], axis=-1)
    month = sessions.to_period("M")
    month_starts = np.flatnonzero(month[1:] != month[:-1]) + 1
    rebalance_days = np.r_[start, month_starts[month_starts > start]]
    is_rebalances = rebalance_days[rebalance_days < is_stop]
    rf_open, rf_close, _ = prices[risk_free]
    rf_returns = rf_close[start:] / np.r_[rf_open[start], rf_close[start:-1]] - 1

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, forward ex-date distribution reinvestment at open")

    variants = [("default", model, friction)]
    for key in ("correlation_sessions", "neighbors"):
        variants.extend((f"{key}={value}", {**model, key: value}, friction) for value in robustness[key])
    variants.extend([
        ("own_only", {**model, "neighbors": 0}, friction),
        (f"friction_x{robustness['friction_multiplier']}", model, high_friction),
    ])
    print("ROBUSTNESS: IS only, fixed default and alternatives")
    for name, settings, cost in variants:
        weights, predictions = predict_weights(
            log_variance[:is_stop], sector_close[:is_stop], is_rebalances, lag, settings,
        )
        result = backtest(sector_open[:is_stop], sector_close[:is_stop], start, is_stop, weights, cost)
        errors = np.stack([predictions[day] - log_variance[day] for day in is_rebalances])
        report = metrics(result, rf_returns[:is_stop - start])
        report["log_variance_mae"] = float(np.mean(np.abs(errors)))
        report["log_variance_rmse"] = float(np.sqrt(np.mean(errors**2)))
        print(f"IS {name}: {json.dumps(report, allow_nan=False)}")

    weights, _ = predict_weights(log_variance, sector_close, rebalance_days, lag, model)
    official = backtest(sector_open, sector_close, start, stop, weights, friction)
    benchmark_open, benchmark_close, _ = prices[benchmark]
    passive = backtest(benchmark_open[:, None], benchmark_close[:, None], start, stop,
                       {start: np.ones(1)}, friction)
    ranges = {"is": slice(0, is_stop - start), "oos": slice(is_stop - start, None), "full": slice(None)}
    reports = {period: metrics(official[days], rf_returns[days]) for period, days in ranges.items()}
    benchmark_reports = {period: metrics(passive[days], rf_returns[days]) for period, days in ranges.items()}
    for period in ranges:
        print(f"OFFICIAL {period.upper()}: {json.dumps(reports[period], allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {period.upper()}: {json.dumps(benchmark_reports[period], allow_nan=False)}")
    if reports["is"]["n_trades"] == 0 or reports["oos"]["n_trades"] == 0:
        raise ValueError("Expected executed transactions in both periods")

    data_range = {name: sessions[index].date().isoformat() for name, index in (
        ("data_start", 0), ("start", start), ("is_end", is_stop - 1),
        ("oos_start", is_stop), ("end", stop - 1),
    )}
    print(f"PARAM_COMBOS_TRIED: {len(variants)}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"], "data_range": data_range, **reports,
        "benchmark": benchmark_reports["full"],
    }, allow_nan=False))


if __name__ == "__main__":
    main()

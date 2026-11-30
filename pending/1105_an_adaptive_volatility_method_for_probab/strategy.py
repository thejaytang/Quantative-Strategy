"""Online AdaVol and monthly sector ETF risk budgeting (C565).

An adaptive volatility method for probabilistic forecasting and its application
to the M6 financial forecasting competition. Joseph de Vilmarest, Nicklas
Werge, 2023. arXiv perpetual non-exclusive distribution license
https://arxiv.org/abs/2303.01855
https://arxiv.org/html/2303.01855
Journal article (CC BY) https://doi.org/10.1016/j.ijforecast.2024.06.001

References consulted for ideas only. The model and simulator are original code.
Author M6 replication (license not specified) https://gitlab.com/JdeVilmarest/m6-ijf
Author AdaVol notebook (GPL-3.0) https://github.com/nicklaswerge/AdaVol
arch notebook and package (NCSA)
https://github.com/bashtage/arch/blob/main/examples/univariate_volatility_forecasting.ipynb
https://github.com/bashtage/arch/blob/main/LICENSE.md
https://pypi.org/project/arch/
M6 organizers' resources (license not specified) https://github.com/Mcompetitions/M6-methods
QuantConnect GARCH discussion (license not specified)
https://www.quantconnect.com/forum/discussion/9277/garch-forecast-volatility-on-stocks/

Data source: Yahoo Finance public daily ETF chart responses via yfinance (Apache-2.0).
https://finance.yahoo.com/ https://github.com/ranaroussi/yfinance
"""

import csv
import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_charts(symbols, start, end, cache_dir):
    import yfinance as yf
    from curl_cffi.requests import Response, Session

    class DailyChartSession(Session):
        def request(self, method, url, **kwargs):
            # The public chart needs no crumb or consent request. Keep those
            # optional yfinance calls local and disallow redirects off the chart.
            chart_roots = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method != "GET" or not url.startswith(chart_roots):
                denied = Response()
                denied.status_code = 403
                return denied
            kwargs["allow_redirects"] = False
            kwargs["timeout"] = 10
            response = super().request(method, url, **kwargs)
            params = kwargs.get("params") or {}
            if response.status_code == 200 and {"period1", "period2"} <= params.keys():
                self.payload = response.content
            return response

    payloads = {}
    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as internal_cache:
        yf.set_tz_cache_location(internal_cache)
        with DailyChartSession(impersonate="chrome") as session:
            for symbol in symbols:
                session.payload = None
                try:
                    yf.Ticker(symbol, session=session).history(
                        start=start.date().isoformat(),
                        end=(end + pd.Timedelta(days=1)).date().isoformat(),
                        interval="1d", auto_adjust=False, actions=True,
                        repair=False, keepna=True, timeout=10,
                    )
                except Exception as error:
                    raise RuntimeError(f"Yahoo Finance daily download failed for {symbol}") from error
                if session.payload is None:
                    raise RuntimeError(f"No dated Yahoo Finance chart received for {symbol}")
                payloads[symbol] = session.payload
    return payloads


def decode_charts(payloads):
    from yfinance.utils import parse_actions, parse_quotes

    tables = {}
    for symbol, payload in payloads.items():
        chart = json.loads(payload)["chart"]
        if chart["error"] is not None or not chart["result"]:
            raise ValueError(f"Missing chart for {symbol}")
        result, = chart["result"]
        metadata = result["meta"]
        if metadata["symbol"] != symbol or metadata["instrumentType"] != "ETF":
            raise ValueError(f"Unexpected instrument in chart for {symbol}")
        zone = metadata["exchangeTimezoneName"]
        prices = parse_quotes(result)
        prices.index = prices.index.tz_localize("UTC").tz_convert(zone).tz_localize(None).normalize()
        if prices.index.has_duplicates:
            raise ValueError(f"Duplicate session for {symbol}")
        for events in parse_actions(result):
            field = events.columns[0]
            if events.empty:
                prices[field] = 0.0
                continue
            dates = events.index.tz_localize("UTC").tz_convert(zone).tz_localize(None).normalize()
            if not dates.isin(prices.index).all() or dates.has_duplicates:
                raise ValueError(f"Unexpected {field} dates for {symbol}")
            prices[field] = events[field].set_axis(dates).reindex(prices.index, fill_value=0.0)
        tables[symbol] = prices
    return tables


def fetch_data(symbols, start, end):
    if any(re.fullmatch(r"[A-Z]{1,8}", symbol) is None for symbol in symbols):
        raise ValueError("Expected U.S. ETF symbols")
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    path = cache_dir / f"yahoo_{start.date()}_{end.date()}_{'-'.join(symbols)}.csv"
    csv.field_size_limit(4 * 1024 * 1024)
    if path.is_file():
        with path.open(encoding="utf-8", newline="") as snapshot:
            prefix = "# fetched_at="
            metadata = snapshot.readline().strip()
            if not metadata.startswith(prefix):
                raise ValueError("Missing Yahoo Finance download timestamp")
            fetched_at = metadata[len(prefix):]
            if datetime.fromisoformat(fetched_at).tzinfo is None:
                raise ValueError("Yahoo Finance download timestamp has no time zone")
            rows = [(row["symbol"], row["chart_json"].encode("utf-8")) for row in csv.DictReader(snapshot)]
        if tuple(symbol for symbol, _ in rows) != symbols:
            raise ValueError("Cached symbols differ from the configured universe")
        return decode_charts(dict(rows)), fetched_at

    payloads = download_charts(symbols, start, end, cache_dir)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tables = decode_charts(payloads)
    with NamedTemporaryFile(dir=cache_dir, mode="w", encoding="utf-8", newline="", delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(f"# fetched_at={fetched_at}\n")
            writer = csv.writer(temporary)
            writer.writerow(("symbol", "chart_json"))
            writer.writerows((symbol, payload.decode("utf-8")) for symbol, payload in payloads.items())
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return tables, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    seed_sessions: int
    alpha_initial: float
    beta_initial: float
    persistence_cap: float
    adagrad_epsilon: float
    variance_floor: float
    learning_rate: float
    forecast_sessions: int
    correlation_sessions: int
    correlation_shrinkage: float

    def __post_init__(self):
        if self.seed_sessions < 2 or self.correlation_sessions < 3 or self.forecast_sessions < 1:
            raise ValueError("Insufficient seed, correlation, or forecast length")
        if not 0 < self.alpha_initial + self.beta_initial <= self.persistence_cap < 1:
            raise ValueError("Initial variance persistence exceeds the stationary bound")
        if min(self.alpha_initial, self.beta_initial, self.learning_rate) < 0:
            raise ValueError("Negative GARCH coefficient or learning rate")
        if min(self.variance_floor, self.adagrad_epsilon) <= 0 or not 0 < self.correlation_shrinkage <= 1:
            raise ValueError("Positive floor, AdaGrad epsilon, and shrinkage are required")


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    initial_cash: float
    commission_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.signal_lag_sessions) is not int or self.signal_lag_sessions < 1:
            raise ValueError("Signal lag must be at least one whole session")
        if self.initial_cash <= 0 or min(self.commission_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Invalid capital or execution friction")

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Prices:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame


def prepare_prices(tables, symbols, sessions):
    aligned = {symbol: tables[symbol].reindex(sessions) for symbol in symbols}
    opens = pd.DataFrame({symbol: frame["Open"] for symbol, frame in aligned.items()})
    closes = pd.DataFrame({symbol: frame["Close"] for symbol, frame in aligned.items()})
    distributions = pd.DataFrame({symbol: frame["Dividends"] + frame["Capital Gains"]
                                  for symbol, frame in aligned.items()})
    if any(not np.isfinite(prices).all().all() or (prices <= 0).any().any() for prices in (opens, closes)):
        raise ValueError("Missing or invalid opening/closing price on the SPY session calendar")
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Missing or invalid ETF distribution")
    for symbol, frame in aligned.items():
        splits = frame["Stock Splits"]
        has_split = (splits > 0) & closes[symbol].shift().notna()
        log_gap = np.log((opens[symbol] / closes[symbol].shift()).loc[has_split])
        if (log_gap.abs() > (log_gap + np.log(splits.loc[has_split])).abs()).any():
            raise ValueError(f"Yahoo quotes appear inconsistent with split-adjusted prices for {symbol}")
    return Prices(opens, closes, distributions)


def adaptive_variance(log_returns, model):
    """At each close, retain the innovation and the forward average daily variance."""
    count = model.seed_sessions
    seed = log_returns[:count]
    mean = seed.mean(axis=0)
    deviations = np.square(seed - mean).sum(axis=0)
    variance = np.maximum(deviations / count, model.variance_floor)
    coefficients = np.broadcast_to([[model.alpha_initial], [model.beta_initial]], (2, len(mean))).copy()
    derivative = np.zeros_like(coefficients)
    squared_gradients = np.full_like(coefficients, model.adagrad_epsilon)
    innovations = np.full_like(log_returns, np.nan)
    forecasts = np.full_like(log_returns, np.nan)

    for row in range(count, len(log_returns)):
        observed = log_returns[row]
        centered = observed - mean
        surprise = np.square(centered)
        innovations[row] = centered / np.sqrt(variance)
        gradient = 0.5 * (1 - surprise / variance) * derivative / variance
        squared_gradients += np.square(gradient)
        candidate = coefficients - model.learning_rate * gradient / np.sqrt(squared_gradients)

        # Euclidean projection onto alpha >= 0, beta >= 0, alpha + beta <= cap.
        nonnegative = candidate.clip(min=0)
        alpha_on_boundary = ((candidate[0] - candidate[1] + model.persistence_cap) / 2).clip(
            0, model.persistence_cap
        )
        boundary = np.stack((alpha_on_boundary, model.persistence_cap - alpha_on_boundary))
        coefficients = np.where(nonnegative.sum(axis=0) > model.persistence_cap, boundary, nonnegative)
        alpha, beta = coefficients

        mean = mean + centered / (row + 1)
        deviations += centered * (observed - mean)
        target = np.maximum(deviations / (row + 1), model.variance_floor)
        persistence = alpha + beta
        next_variance = (1 - persistence) * target + alpha * surprise + beta * variance
        derivative = np.stack((surprise - target, variance - target)) + beta * derivative
        derivative[:, next_variance < model.variance_floor] = 0.0
        variance = np.maximum(next_variance, model.variance_floor)
        decay = (1 - persistence**model.forecast_sessions) / ((1 - persistence) * model.forecast_sessions)
        forecasts[row] = target + (variance - target) * decay

    return innovations, forecasts


def equal_risk_weights(correlation, volatility):
    """Solve for positive exposures with equal variance contributions."""
    size = len(volatility)
    budget = 1 / size
    exposure = np.full(size, np.sqrt(budget))
    for _ in range(500):
        for asset in range(size):
            cross_risk = correlation[asset] @ exposure - exposure[asset]
            exposure[asset] = (np.sqrt(cross_risk**2 + 4 * budget) - cross_risk) / 2
        if np.max(np.abs(exposure * (correlation @ exposure) - budget)) < 1e-10:
            weights = exposure / volatility
            return weights / weights.sum()
    raise RuntimeError("Sector risk budget solver did not converge")


def make_targets(prices, openings, model, lag):
    returns = np.log((prices.closes + prices.distributions) / prices.closes.shift()).iloc[1:]
    innovations, variances = adaptive_variance(returns.to_numpy(), model)
    targets = {}
    eye = np.eye(returns.shape[1])
    for opening in openings:
        # Returns row zero belongs to prices row one.
        signal = opening - lag - 1
        window_start = signal + 1 - model.correlation_sessions
        if window_start < model.seed_sessions:
            raise ValueError("Insufficient price history before an opening rebalance")
        residuals = innovations[window_start:signal + 1]
        correlation = np.corrcoef(residuals, rowvar=False)
        if not np.isfinite(correlation).all():
            raise ValueError("Invalid sector correlation in the signal window")
        correlation = (1 - model.correlation_shrinkage) * correlation + model.correlation_shrinkage * eye
        targets[opening] = equal_risk_weights(correlation, np.sqrt(variances[signal]))
    return targets


def rebalance(open_prices, positions, cash, weights, friction):
    open_values = positions * open_prices
    capital = open_values.sum() + cash
    trades = weights * capital - open_values
    sale_values = np.maximum(-trades, 0)
    buy_values = np.maximum(trades, 0)
    available = cash + sale_values.sum() * (1 - friction)
    requested = buy_values.sum() * (1 + friction)
    if requested > available:
        buy_values *= available / requested
    cash = max(0.0, available - buy_values.sum() * (1 + friction))
    positions = (open_values - sale_values + buy_values) / open_prices
    traded = sale_values + buy_values
    return positions, cash, traded.sum() / capital, int(np.count_nonzero(traded > 1e-8))


def simulate(prices, first_row, targets, execution):
    opens = prices.opens.to_numpy()
    closes = prices.closes.to_numpy()
    distributions = prices.distributions.to_numpy()
    positions = np.zeros(prices.opens.shape[1])
    cash = previous_value = execution.initial_cash
    records = []
    for row in range(first_row, len(prices.opens)):
        entitled_positions = positions
        turnover = fills = 0
        if row in targets:
            positions, cash, turnover, fills = rebalance(opens[row], positions, cash, targets[row], execution.friction)
        cash += entitled_positions @ distributions[row]
        value = cash + positions @ closes[row]
        records.append((value / previous_value - 1, turnover, fills))
        previous_value = value
    return pd.DataFrame(records, index=prices.opens.index[first_row:], columns=["return", "turnover", "fills"])


def metrics(daily_results, cash_proxy_returns):
    returns = daily_results["return"]
    excess = returns - cash_proxy_returns.loc[returns.index]
    wealth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility, excess_volatility = returns.std(), excess.std()
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["fills"].sum()),
    }


def report_periods(label, daily_results, cash_proxy_returns, is_end):
    in_sample = daily_results.index <= is_end
    periods = {"is": daily_results.loc[in_sample], "oos": daily_results.loc[~in_sample], "full": daily_results}
    results = {period: metrics(rows, cash_proxy_returns) for period, rows in periods.items()}
    for period, summary in results.items():
        print(f"{label} {period.upper()}: {json.dumps(summary, allow_nan=False)}")
    return results


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    if not dates["download_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Configured dates must contain history and ordered IS/OOS periods")
    sectors = tuple(config["universe"]["sectors"])
    calendar, cash_proxy = (config["universe"][name] for name in ("calendar", "cash_proxy"))
    symbols = (*sectors, calendar, cash_proxy)
    if len(sectors) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Require distinct sector, calendar, and cash proxy symbols")
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    variants = [(variant["name"], replace(model, **variant.get("model", {})),
                 replace(execution, **variant.get("execution", {}))) for variant in config["robustness"]]
    tables, fetched_at = fetch_data(symbols, dates["download_start"], dates["end"])

    first_common = max(tables[symbol].index[0] for symbol in (*sectors, calendar))
    sessions = tables[calendar].loc[max(first_common, dates["download_start"]):dates["end"]].index
    if len(sessions) == 0 or sessions[-1] < dates["end"] - pd.Timedelta(days=7):
        raise ValueError("Yahoo session calendar does not cover the configured end date")
    first_row = sessions.searchsorted(dates["start"])
    is_stop = sessions.searchsorted(dates["is_end"], side="right")
    if not 0 < first_row < is_stop - 1 < len(sessions) - 2:
        raise ValueError("Need prior sessions and at least two backtest sessions in each period")
    if sessions[first_row] > dates["start"] + pd.Timedelta(days=7):
        raise ValueError("Missing coverage at the configured backtest start")
    prices = prepare_prices(tables, sectors, sessions)
    prepare_prices(tables, (calendar,), sessions)
    proxy = prepare_prices(tables, (cash_proxy,), sessions[first_row - 1:])
    cash_proxy_returns = ((proxy.closes + proxy.distributions) / proxy.closes.shift() - 1)[cash_proxy].iloc[1:]
    cash_proxy_returns.iloc[0] = proxy.closes[cash_proxy].iloc[1] / proxy.opens[cash_proxy].iloc[1] - 1
    months = sessions.to_period("M")
    openings = np.flatnonzero(months[1:] != months[:-1]) + 1
    openings = openings[openings >= first_row]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted open/close, ex-date cash distributions (auto_adjust=False)")
    print("ROBUSTNESS (IS only)")
    is_prices = Prices(prices.opens.iloc[:is_stop], prices.closes.iloc[:is_stop], prices.distributions.iloc[:is_stop])
    is_openings = openings[openings < is_stop]
    trials = 0
    for name, case_model, case_execution in [("default", model, execution), *variants]:
        targets = make_targets(is_prices, is_openings, case_model, case_execution.signal_lag_sessions)
        daily_results = simulate(is_prices, first_row, targets, case_execution)
        print(f"{name}: {json.dumps(metrics(daily_results, cash_proxy_returns), allow_nan=False)}")
        trials += 1

    targets = make_targets(prices, openings, model, execution.signal_lag_sessions)
    daily_results = simulate(prices, first_row, targets, execution)
    if not daily_results["fills"].any():
        raise RuntimeError("The official strategy produced no fills")
    equal_weights = np.full(len(sectors), 1 / len(sectors))
    benchmark = simulate(prices, first_row, dict.fromkeys(openings, equal_weights), execution)
    summaries = report_periods("STRATEGY", daily_results, cash_proxy_returns, dates["is_end"])
    benchmark_summaries = report_periods("BENCHMARK (equal weight)", benchmark, cash_proxy_returns, dates["is_end"])
    data_range = {
        "history_start": sessions[0].date().isoformat(),
        "start": sessions[first_row].date().isoformat(),
        "is_end": sessions[is_stop - 1].date().isoformat(),
        "oos_start": sessions[is_stop].date().isoformat(),
        "end": sessions[-1].date().isoformat(),
    }
    result = {"strategy": config["strategy"], "data_range": data_range, **summaries,
              "benchmark": benchmark_summaries["full"]}
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

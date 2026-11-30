"""Rolling exponential-utility allocation and half-Kelly exposure.

Paper: Vladimir Markov (2025), Optimal Diversification and Leverage in a
Utility-Based Portfolio Allocation Approach, arXiv non-exclusive distribution.
https://arxiv.org/abs/2503.07498 | https://arxiv.org/html/2503.07498v4
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Method references (BSD-3-Clause, ideas only):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2021%20-%20Logarithmic%20Mean%20Risk%20Optimization%20%28Kelly%20Criterion%29.ipynb
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_mean_risk.py
https://github.com/skfolio/skfolio/blob/main/LICENSE
https://pypi.org/project/skfolio/

Data source: Yahoo Finance via yfinance, FRED DGS3MO (public domain).
https://finance.yahoo.com/quote/SPY/history/
https://fred.stlouisfed.org/series/DGS3MO
https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
TRADE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    asset_returns: pd.DataFrame
    published_yield: pd.Series
    cash_returns: pd.Series
    excess_reference_returns: pd.Series

    def before(self, cutoff):
        return MarketData(**{
            name: values.loc[values.index < cutoff]
            for name, values in vars(self).items()
        })


# --- DATA FETCH (network) ---
def download_yahoo(tickers, start, end, directory):
    import yfinance as yf

    with TemporaryDirectory(dir=directory) as library_cache:
        yf.set_tz_cache_location(library_cache)
        return yf.download(
            tickers, start=start, end=end, interval="1d", auto_adjust=False,
            actions=True, repair=False, keepna=True, ignore_tz=True,
            threads=True, progress=False, timeout=12, multi_level_index=True,
        )


def download_fred(series, start, last_day):
    import requests

    response = requests.get(
        "https://fred.stlouisfed.org/graph/fredgraph.csv",
        params={"id": series, "cosd": start, "coed": last_day},
        timeout=(8, 25), allow_redirects=False,
    )
    if response.status_code != 200:
        raise RuntimeError(f"FRED {series} download returned HTTP {response.status_code}")
    return response.content


def read_raw_csv(path):
    with path.open("rb") as cache_file:
        prefix, separator, timestamp = cache_file.readline().decode("ascii").strip().partition("=")
        if prefix != "# fetched_at" or not separator:
            raise ValueError(f"Missing fetch timestamp in {path}")
        return datetime.fromisoformat(timestamp), cache_file.read()


def write_raw_csv(path, payload):
    fetched_at = datetime.now(timezone.utc)
    with TemporaryDirectory(dir=path.parent) as staging:
        incoming = Path(staging) / path.name
        incoming.write_bytes(f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii") + payload)
        incoming.replace(path)
    return fetched_at


def fetch_raw_tables(config):
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    tickers = sorted(set(config["universe"]) | {config["excess_reference"], config["benchmark"]})
    start, end = config["download_start"], config["end_exclusive"]
    last_day = (pd.Timestamp(end) - pd.Timedelta(days=1)).date().isoformat()
    yahoo_path = directory / f"yahoo_{'-'.join(tickers)}_{start}_{end}.csv"
    yahoo_cached = yahoo_path.exists()
    if yahoo_cached:
        yahoo_time, yahoo_bytes = read_raw_csv(yahoo_path)
        yahoo = pd.read_csv(BytesIO(yahoo_bytes), header=[0, 1], index_col=0, parse_dates=True)
    else:
        yahoo = download_yahoo(tickers, start, end, directory)

    for ticker in tickers:
        if yahoo is None or yahoo.empty or ("Open", ticker) not in yahoo:
            raise RuntimeError(f"Yahoo Finance returned no daily history for {ticker}")
        if not yahoo[("Open", ticker)].notna().any():
            raise RuntimeError(f"Yahoo Finance returned no opening prices for {ticker}")
    if not yahoo_cached:
        yahoo_time = write_raw_csv(yahoo_path, yahoo.to_csv().encode("utf-8"))

    series = config["fred_series"]
    fred_path = directory / f"fred_{series}_{start}_{last_day}.csv"
    fred_cached = fred_path.exists()
    if fred_cached:
        fred_time, fred_bytes = read_raw_csv(fred_path)
    else:
        fred_bytes = download_fred(series, start, last_day)
    fred = pd.read_csv(BytesIO(fred_bytes), parse_dates=[0], index_col=0, na_values=["."])
    if series not in fred or not fred[series].notna().any():
        raise RuntimeError(f"FRED returned no observations for {series}")
    if not fred_cached:
        fred_time = write_raw_csv(fred_path, fred_bytes)

    return yahoo, fred, max(yahoo_time, fred_time).isoformat()
# --- END DATA FETCH ---


def prepare_market_data(yahoo, fred, config):
    position_tickers = list(dict.fromkeys([*config["universe"], config["benchmark"]]))
    tickers = list(dict.fromkeys([*position_tickers, config["excess_reference"]]))
    calendar = yahoo.index[yahoo["Open"].reindex(columns=tickers).notna().any(axis=1)]
    calendar = calendar[(calendar >= config["download_start"]) & (calendar < config["end_exclusive"])]
    if calendar.empty or not calendar.is_unique or not calendar.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be nonempty, unique and chronological")
    if calendar[0] > pd.Timestamp(config["download_start"]) + pd.Timedelta(days=7):
        raise ValueError("Yahoo data are missing the start of the download window")
    if calendar[-1] < pd.Timestamp(config["end_exclusive"]) - pd.Timedelta(days=7):
        raise ValueError("Yahoo data are missing the end of the download window")

    quotes = {}
    for field in TRADE_FIELDS:
        quotes[field] = yahoo[field].reindex(index=calendar, columns=tickers).astype(float)
    opens, closes = quotes["Open"], quotes["Close"]
    for field, prices in [("Open", opens), ("Close", closes)]:
        invalid = (~np.isfinite(prices)) | (prices <= 0)
        if invalid.to_numpy().any():
            day, ticker = invalid.stack().loc[lambda flag: flag].index[0]
            raise ValueError(f"Missing or nonpositive Yahoo {field} for {ticker} on {day.date()}")

    if quotes["Dividends"].isna().to_numpy().any():
        raise ValueError("Yahoo dividend fields are incomplete")
    distributions = quotes["Dividends"] + quotes["Capital Gains"].fillna(0.0)
    if not np.isfinite(distributions).to_numpy().all() or (distributions < 0).to_numpy().any():
        raise ValueError("Yahoo distributions must be finite and nonnegative")
    total_returns = (closes + distributions).div(closes.shift(1)) - 1.0

    observed_yield = pd.to_numeric(fred[config["fred_series"]]).dropna().sort_index() / 100.0
    observed_yield.index += pd.Timedelta(days=config["fred_lag_calendar_days"])
    published_yield = observed_yield.reindex(calendar, method="ffill")
    day_gap = calendar.to_series().diff().dt.days
    cash_returns = published_yield.shift(1) * day_gap / 365.0
    return MarketData(
        opens[position_tickers], closes[position_tickers], distributions[position_tickers],
        total_returns[config["universe"]], published_yield, cash_returns,
        total_returns[config["excess_reference"]],
    )


def utility_weights(window, annual_yield, model):
    horizon = model["horizon_sessions"]
    expected = horizon * window.mean(axis=0) - np.expm1(
        np.log1p(annual_yield) * horizon / SESSIONS_PER_YEAR
    )
    daily_covariance = np.cov(window, rowvar=False, ddof=1)
    mean_uncertainty = np.diag(daily_covariance.diagonal()) * horizon**2 / len(window)
    predictive_covariance = horizon * daily_covariance + mean_uncertainty
    risk_matrix = model["cara_risk_aversion"] * predictive_covariance

    def negative_certainty_equivalent(weights):
        return 100 * (0.5 * weights @ risk_matrix @ weights - weights @ expected)

    def gradient(weights):
        return 100 * (risk_matrix @ weights - expected)

    count = window.shape[1]
    cap = model["max_risky_sleeve_weight"]
    result = minimize(
        negative_certainty_equivalent, np.full(count, 1.0 / count), jac=gradient,
        method="SLSQP", bounds=[(0, cap)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Exponential utility optimizer failed: {result.message}")
    sleeve = result.x
    portfolio_variance = float(sleeve @ predictive_covariance @ sleeve)
    if portfolio_variance <= 0:
        raise ValueError("Risky sleeve has no positive variance")
    penalty = 1.0 + model["log_utility_variance_penalty"]
    exposure = np.clip(float(sleeve @ expected) / (penalty * portfolio_variance),
                       0.0, model["max_risky_exposure"])
    return sleeve * exposure


def monthly_targets(market, config):
    dates = market.opens.index
    months = dates.to_period("M")
    start = pd.Timestamp(config["backtest_start"])
    model = config["model"]
    lag = config["signal_lag_sessions"]
    lookback = model["lookback_sessions"]
    targets = {}
    returns = market.asset_returns.to_numpy()
    rates = market.published_yield.to_numpy()
    for fill_index in np.flatnonzero(np.r_[True, months[1:] != months[:-1]] & (dates >= start)):
        signal_index = fill_index - lag
        first_index = signal_index + 1 - lookback
        if first_index < 1:
            raise ValueError(f"Insufficient warm-up before {dates[fill_index].date()}")
        window = returns[first_index: signal_index + 1]
        annual_yield = rates[signal_index]
        if not np.isfinite(window).all() or not np.isfinite(annual_yield):
            raise ValueError(f"Incomplete signal inputs on {dates[signal_index].date()}")
        weights = utility_weights(window, annual_yield, model)
        targets[dates[fill_index]] = pd.Series(weights, index=market.asset_returns.columns).reindex(
            market.opens.columns, fill_value=0.0,
        ).to_numpy()
    return targets


def rebalance(positions, cash, target, friction):
    opening_value = positions.sum() + cash
    desired_change = opening_value * target - positions
    desired_change[np.abs(desired_change) < opening_value * 1e-10] = 0.0
    sells = np.maximum(-desired_change, 0.0)
    buys = np.maximum(desired_change, 0.0)
    cash += sells.sum() * (1.0 - friction)
    purchase_cost = buys.sum() * (1.0 + friction)
    if purchase_cost > cash:
        buys *= cash / purchase_cost
    cash -= buys.sum() * (1.0 + friction)
    if cash < -opening_value * 1e-12:
        raise RuntimeError("Cash became negative at the open")
    traded = sells + buys
    return positions - sells + buys, max(0.0, cash), traded.sum() / opening_value, int(np.count_nonzero(traded))


def simulate(market, targets, config):
    opens = market.opens.to_numpy()
    closes = market.closes.to_numpy()
    distributions = market.distributions.to_numpy()
    cash_returns = market.cash_returns.to_numpy()
    dates = market.opens.index
    start_index = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    if not 0 < start_index < len(dates) or not np.isfinite(cash_returns[start_index:]).all():
        raise ValueError("Backtest window or available cash rates are incomplete")
    friction = (config["commission_bps"] + config["slippage_bps"]) / 10000.0
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for day in range(start_index, len(dates)):
        units = positions / closes[day - 1]
        cash = cash * (1.0 + cash_returns[day]) + units @ distributions[day]
        positions = units * opens[day]
        turnover = trades = 0
        target = targets.get(dates[day])
        if target is not None:
            positions, cash, turnover, trades = rebalance(positions, cash, target, friction)
        positions *= closes[day] / opens[day]
        closing_value = positions.sum() + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    results = pd.DataFrame(
        daily_results, index=dates[start_index:], columns=["return", "turnover", "n_trades"],
    )
    results["excess_return"] = results["return"] - market.excess_reference_returns.reindex(results.index)
    return results


def metrics(results):
    returns = results["return"].to_numpy()
    excess = results["excess_return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all() or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two complete daily observations")
    path = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    volatility = np.std(returns, ddof=1)
    excess_volatility = np.std(excess, ddof=1)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() / volatility * annualization) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualization) if excess_volatility else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(results["turnover"].sum()),
        "n_trades": int(results["n_trades"].sum()),
    }


def period_metrics(results, cutoff):
    return {"is": metrics(results.loc[results.index < cutoff]),
            "oos": metrics(results.loc[results.index >= cutoff]), "full": metrics(results)}


def run_robustness(in_sample, config):
    variants = config["robustness"]
    trials = 0
    for parameter in ("lookback_sessions", "cara_risk_aversion", "log_utility_variance_penalty"):
        for value in variants[parameter]:
            alternative = {**config, "model": {**config["model"], parameter: value}}
            targets = monthly_targets(in_sample, alternative)
            comparison = metrics(simulate(in_sample, targets, alternative))
            print(f"ROBUSTNESS IS {parameter}={value}: {json.dumps(comparison, allow_nan=False)}")
            trials += 1
    multiplier = variants["cost_multiplier"]
    alternative = {**config, "commission_bps": config["commission_bps"] * multiplier,
                   "slippage_bps": config["slippage_bps"] * multiplier}
    targets = monthly_targets(in_sample, alternative)
    comparison = metrics(simulate(in_sample, targets, alternative))
    print(f"ROBUSTNESS IS cost_multiplier={multiplier}: {json.dumps(comparison, allow_nan=False)}")
    return trials + 1


def validate_config(config):
    dates = [pd.Timestamp(config[key]) for key in ("download_start", "backtest_start", "oos_start", "end_exclusive")]
    if sorted(set(dates)) != dates:
        raise ValueError("Download, IS, OOS and exclusive end dates must be strictly increasing")
    if config["signal_lag_sessions"] < 1 or config["fred_lag_calendar_days"] < 7:
        raise ValueError("Use at least one session of signal lag and seven calendar days of rate lag")
    count = len(config["universe"])
    model = config["model"]
    if count < 2 or count != len(set(config["universe"])):
        raise ValueError("Provide at least two distinct risk assets")
    if not 1.0 / count <= model["max_risky_sleeve_weight"] <= 1.0:
        raise ValueError("Single-asset cap is infeasible for the size of the risk sleeve")
    if not 0 < model["max_risky_exposure"] <= 1 or model["cara_risk_aversion"] <= 0:
        raise ValueError("Risk aversion must be positive and exposure must be funded with cash")
    if model["lookback_sessions"] < 2 or model["horizon_sessions"] < 1 or model["log_utility_variance_penalty"] < 0:
        raise ValueError("Invalid estimation window, forecast horizon or variance penalty")
    if min(config["commission_bps"], config["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    yahoo, fred, fetched_at = fetch_raw_tables(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, with explicit ex-date distributions")
    market = prepare_market_data(yahoo, fred, config)
    cutoff = pd.Timestamp(config["oos_start"])
    trials = 1 + run_robustness(market.before(cutoff), config)

    daily_results = simulate(market, monthly_targets(market, config), config)
    official = period_metrics(daily_results, cutoff)
    if any(official[period]["n_trades"] < 1 for period in ("is", "oos")):
        raise RuntimeError("Official strategy needs actual simulated fills in both periods")
    first_day = daily_results.index[0]
    benchmark_weights = (market.opens.columns == config["benchmark"]).astype(float)
    benchmark = simulate(market, {first_day: benchmark_weights}, config)
    benchmark_periods = period_metrics(benchmark, cutoff)
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {period.upper()}: "
              f"{json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测 | 研究用途 | 待审查")
    results = {
        "strategy": config["strategy"],
        "data_range": [first_day.date().isoformat(), daily_results.index[-1].date().isoformat()],
        **official,
        "benchmark": {"name": config["benchmark"], **benchmark_periods},
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

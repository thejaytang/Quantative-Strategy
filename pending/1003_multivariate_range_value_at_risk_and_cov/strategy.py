"""Monthly allocation from empirical multivariate range moments.

Paper: Baishuai Zuo, Chuancun Yin, Jing Yao (2023), Multivariate range
Value-at-Risk and covariance risk measures for elliptical and log-elliptical
distributions. arXiv perpetual non-exclusive distribution license.
https://arxiv.org/abs/2305.09097
https://arxiv.org/html/2305.09097

Research references (ideas only):
Riskfolio-Lib (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md
https://pypi.org/project/riskfolio-lib/
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
quarks (GPL-3): https://github.com/cran/quarks
Quantopian VaR / CVaR lecture (no clear reuse license found):
https://notebook.community/quantopian/research_public/notebooks/lectures/VaR_and_CVaR/notebook
QuantConnect documentation (Apache-2.0, read only):
https://www.quantconnect.com/docs/v2/writing-algorithms/indicators/supported-indicators/value-at-risk

Data source: Yahoo Finance (query2.finance.yahoo.com) via yfinance
(Apache-2.0): https://github.com/ranaroussi/yfinance
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def yahoo_quote_table(payload, symbol):
    from yfinance.utils import parse_actions, parse_quotes

    chart = json.loads(payload)["chart"]
    if chart["error"] or not chart["result"]:
        raise RuntimeError(f"Yahoo Finance did not return a chart for {symbol}")
    result = chart["result"][0]
    metadata = result["meta"]
    if (metadata["symbol"] != symbol or metadata["instrumentType"] != "ETF"
            or metadata["currency"] != "USD"):
        raise ValueError(f"Expected a USD ETF for {symbol}")
    exchange_timezone = metadata["exchangeTimezoneName"]
    quotes = parse_quotes(result)
    quotes.index = quotes.index.tz_localize("UTC").tz_convert(exchange_timezone).normalize().tz_localize(None)
    if not quotes.index.is_unique:
        raise ValueError(f"Duplicate daily bars for {symbol}")
    quotes.index.name = "Date"
    for actions in parse_actions(result):
        column = actions.columns[0]
        if actions.empty:
            quotes[column] = 0.0
            continue
        actions.index = actions.index.tz_localize("UTC").tz_convert(exchange_timezone).normalize().tz_localize(None)
        same_day = actions[column].groupby(level=0)
        amounts = same_day.prod() if column == "Stock Splits" else same_day.sum()
        if not amounts.index.isin(quotes.index).all():
            raise ValueError(f"Action date without a price bar for {symbol}")
        quotes[column] = amounts.reindex(quotes.index, fill_value=0.0)
    quotes["Ticker"] = symbol
    return quotes.reset_index()


def write_snapshot(path, fetched_at, content):
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
        try:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary.write(content)
            temporary.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def read_quote_snapshot(path):
    with path.open(encoding="utf-8", newline="") as stream:
        prefix = "# fetched_at="
        header = stream.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        fetched_at = header.removeprefix(prefix)
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, parse_dates=["Date"])
    return fetched_at, raw


def fetch_market(symbols, start, end):
    """Return the fetch time and raw OHLCV and action table for the requested ETFs."""
    import csv
    from io import StringIO

    cache_dir = Path("data_cache")
    key = f"{'-'.join(symbols)}_{start.date()}_{end.date()}"
    table_path = cache_dir / f"{key}.csv"
    if table_path.is_file():
        return read_quote_snapshot(table_path)

    from yfinance._http import new_session

    params = {
        "period1": int(start.tz_localize("America/New_York").timestamp()),
        "period2": int((end + pd.Timedelta(days=1)).tz_localize("America/New_York").timestamp()),
        "interval": "1d",
        "events": "div,splits,capitalGains",
    }
    raw_responses = StringIO(newline="")
    writer = csv.writer(raw_responses, lineterminator="\r\n")
    writer.writerow(["ticker", "response_utf8"])
    tables = []
    with new_session() as session:
        for symbol in symbols:
            response = session.get(
                f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}",
                params=params, timeout=15, allow_redirects=False,
            )
            if response.status_code != 200:
                raise RuntimeError(f"Yahoo Finance {symbol} returned HTTP {response.status_code}")
            payload = response.content
            tables.append(yahoo_quote_table(payload, symbol))
            writer.writerow([symbol, payload.decode("utf-8")])

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    table = pd.concat(tables, ignore_index=True)
    cache_dir.mkdir(exist_ok=True)
    # Yahoo serves JSON. Each quoted CSV field preserves the original UTF-8 response.
    write_snapshot(cache_dir / f"{key}_response.csv", fetched_at, raw_responses.getvalue().encode("utf-8"))
    write_snapshot(table_path, fetched_at, table.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    return read_quote_snapshot(table_path)
# --- END DATA FETCH ---


def prepare_market(raw, symbols, benchmark, risk_free_proxy, start, end):
    daily = raw.pivot(index="Date", columns="Ticker").sort_index().loc[start:end]
    sessions = daily["Close"][benchmark].dropna().index
    if (sessions.empty or (sessions[0] - start).days > 7 or (end - sessions[-1]).days > 7
            or not daily.index.equals(sessions)):
        raise ValueError("Unexpected coverage in the benchmark's session calendar")
    for field in ("Open", "Close", "Adj Close"):
        prices = daily[field][symbols].to_numpy()
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError(f"Missing or invalid {field} on a benchmark session")

    distributions = daily["Dividends"][symbols] + daily["Capital Gains"][symbols]
    amounts = distributions.to_numpy()
    if not np.isfinite(amounts).all() or (amounts < 0).any():
        raise ValueError("Missing or invalid cash distributions")
    closes = daily["Close"][symbols]
    return {
        "open": daily["Open"][symbols],
        "close": closes,
        "distributions": distributions,
        "log_returns": np.log((closes + distributions) / closes.shift(1)),
        "risk_free_returns": daily["Adj Close"][risk_free_proxy].pct_change(fill_method=None),
    }


def frontier_weights(sample, parameters):
    """Estimate both moments from the same joint rectangular event."""
    lower, upper = np.quantile(sample, [parameters["lower_quantile"], parameters["upper_quantile"]], axis=0)
    retained = sample[np.all((sample >= lower) & (sample <= upper), axis=1)]
    count = len(retained)
    if count < parameters["min_range_observations"]:
        return None, count

    means = retained.mean(axis=0)
    covariance = np.cov(retained, rowvar=False)
    shrinkage = parameters["covariance_diagonal_shrinkage"]
    covariance = (1.0 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    # Rescale the solver inputs for numerical precision. The optimum is unchanged.
    variance_scale = np.diag(covariance).mean()
    if variance_scale <= 0.0:
        return None, count
    covariance /= variance_scale
    means = (means - means.mean()) / np.sqrt(variance_scale)
    size = sample.shape[1]
    cap = parameters["max_weight"]
    equal_weights = np.full(size, 1.0 / size)
    if np.isclose(cap * size, 1.0, rtol=0.0, atol=1e-12):
        return equal_weights, count
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: np.ones_like(w)}

    def minimize_variance(initial, constraints):
        result = minimize(
            lambda w: w @ covariance @ w,
            initial,
            jac=lambda w: 2.0 * covariance @ w,
            method="SLSQP",
            bounds=[(0.0, cap)] * size,
            constraints=constraints,
            options={"ftol": 1e-11, "maxiter": 100},
        )
        if not result.success or any(abs(c["fun"](result.x)) > 1e-8 for c in constraints):
            raise RuntimeError(f"Range frontier optimization failed: {result.message}")
        weights = np.clip(result.x, 0.0, cap)
        return weights / weights.sum()

    minimum = minimize_variance(equal_weights, [budget])
    # Filling the highest-mean assets first gives the capped maximum-mean endpoint.
    maximum = np.zeros(size)
    maximum[np.argsort(-means, kind="stable")] = np.clip(1.0 - cap * np.arange(size), 0.0, cap)
    initial = minimum + parameters["frontier_fraction"] * (maximum - minimum)
    if (maximum - minimum) @ means <= 1e-10:
        return minimum, count
    target = initial @ means
    target_return = {"type": "eq", "fun": lambda w: w @ means - target, "jac": lambda w: means}
    return minimize_variance(initial, [budget, target_return]), count


def rebalance_at_open(positions, cash, prices, weights, fee_rate, slip_rate):
    opening_value = cash + positions @ prices
    desired = weights * opening_value / prices - positions
    desired[np.abs(desired * prices) <= opening_value * 1e-10] = 0.0
    sold = np.maximum(-desired, 0.0)
    cash_after_sells = cash + (sold @ prices) * (1.0 - slip_rate) * (1.0 - fee_rate)

    bought = np.maximum(desired, 0.0)
    buy_cost = (bought @ prices) * (1.0 + slip_rate) * (1.0 + fee_rate)
    if buy_cost > cash_after_sells:
        bought *= cash_after_sells / buy_cost
        buy_cost = cash_after_sells
    cash = cash_after_sells - buy_cost
    positions = positions - sold + bought
    turnover = ((sold + bought) @ prices) / opening_value
    trades = np.count_nonzero(sold + bought)
    return positions, cash, turnover, trades


def simulate(market, symbols, dates, parameters, buy_and_hold=False):
    opens = market["open"].loc[:dates[-1], symbols]
    closes = market["close"].loc[:dates[-1], symbols].to_numpy()
    distributions = market["distributions"].loc[:dates[-1], symbols].to_numpy()
    returns = market["log_returns"].loc[:dates[-1], symbols].to_numpy()
    sessions = opens.index
    open_prices = opens.to_numpy()
    first = sessions.get_loc(dates[0])
    window = parameters["lookback_sessions"]
    lag = parameters["execution_lag_sessions"]
    if first < window + lag:
        raise ValueError("Need a full price warm-up before evaluation_start")

    month_numbers = sessions.to_period("M")
    month_starts = np.flatnonzero(month_numbers[1:] != month_numbers[:-1]) + 1
    signal_for_fill = {
        start + lag - 1: start - 1 for start in month_starts if first <= start + lag - 1 < len(sessions)
    }
    if not signal_for_fill:
        raise ValueError("No scheduled monthly fills fall within the evaluation period")
    if buy_and_hold:
        first_fill = min(signal_for_fill)
        signal_for_fill = {first_fill: signal_for_fill[first_fill]}

    cash = previous_value = 1.0
    positions = np.zeros(len(symbols))
    daily_results = []
    counts = []
    fee_rate = parameters["cost_bps"] / 10_000.0
    slip_rate = parameters["slippage_bps"] / 10_000.0
    for day in range(first, len(sessions)):
        turnover = trades = 0
        # Only units carried across the prior close earn today's distribution.
        cash_distribution = positions @ distributions[day]
        signal_day = signal_for_fill.get(day)
        if signal_day is not None:
            if buy_and_hold:
                weights = np.ones(1)
            else:
                sample = returns[signal_day - window + 1:signal_day + 1]
                weights, count = frontier_weights(sample, parameters)
                counts.append(count)
            if weights is not None:
                positions, cash, turnover, trades = rebalance_at_open(
                    positions, cash, open_prices[day], weights, fee_rate, slip_rate,
                )
        cash += cash_distribution
        value = cash + positions @ closes[day]
        if cash < 0.0 or (positions < 0.0).any() or not np.isfinite(value) or value <= 0.0:
            raise RuntimeError(f"Invalid portfolio state on {sessions[day].date()}")
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "trades"]), counts


def performance(daily_results, risk_free_returns):
    daily_returns = daily_results["return"]
    excess_returns = daily_returns - risk_free_returns.loc[daily_returns.index]
    if len(daily_returns) < 2 or not np.isfinite(excess_returns).all():
        raise ValueError("A reporting period requires at least two complete sessions")
    growth = np.r_[1.0, (1.0 + daily_returns).cumprod()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    daily_volatility = daily_returns.std()
    excess_volatility = excess_returns.std()
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily_returns)) - 1.0),
        "ann_vol": float(daily_volatility * annualizer),
        "sharpe": float(daily_returns.mean() / daily_volatility * annualizer) if daily_volatility else None,
        "sharpe_excess": float(excess_returns.mean() / excess_volatility * annualizer) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def validate_parameters(parameters, size):
    for name in ("lookback_sessions", "min_range_observations", "execution_lag_sessions"):
        if type(parameters[name]) is not int or parameters[name] < 1:
            raise ValueError(f"{name} must be a positive integer")
    if not 2 <= parameters["min_range_observations"] <= parameters["lookback_sessions"]:
        raise ValueError("Invalid minimum sample size or lookback")
    if not 0 <= parameters["lower_quantile"] < parameters["upper_quantile"] <= 1:
        raise ValueError("Invalid quantile bounds")
    if not 1.0 / size <= parameters["max_weight"] <= 1.0:
        raise ValueError("Invalid weight cap")
    for name in ("covariance_diagonal_shrinkage", "frontier_fraction"):
        if not 0 <= parameters[name] <= 1:
            raise ValueError(f"Invalid {name}")
    if any(not 0 <= parameters[name] < 10_000 for name in ("cost_bps", "slippage_bps")):
        raise ValueError("Costs and slippage must be in [0, 10000) bps")


def print_joint_counts(label, counts, minimum):
    print(f"{label} JOINT_SAMPLE: min={min(counts)} median={np.median(counts):g} "
          f"skipped={sum(count < minimum for count in counts)} scheduled={len(counts)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    symbols = list(dict.fromkeys([*universe, benchmark, risk_free_proxy]))
    if (len(universe) < 2 or len(set(universe)) != len(universe)
            or not all(re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in symbols)):
        raise ValueError("Expected distinct ETF tickers in the universe and plain ETF symbols")
    start, end, evaluation_start, is_end = (
        pd.Timestamp(config[key]) for key in ("data_start", "data_end", "evaluation_start", "is_end")
    )
    if not start < evaluation_start < is_end < end:
        raise ValueError("Invalid evaluation dates")
    variants = {entry["name"]: {**config, **{k: v for k, v in entry.items() if k != "name"}}
                for entry in config["robustness"]}
    for parameters in (config, *variants.values()):
        validate_parameters(parameters, len(universe))

    fetched_at, raw = fetch_market(symbols, start, end)
    market = prepare_market(raw, symbols, benchmark, risk_free_proxy, start, end)
    dates = market["close"].loc[evaluation_start:end].index
    is_dates = dates[dates <= is_end]
    oos_dates = dates[dates > is_end]
    risk_free_returns = market["risk_free_returns"]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close plus explicit ex-date cash distributions; "
          "BIL proxy uses total-return Adj Close")
    print(f"PERIODS: IS={is_dates[0].date()}..{is_dates[-1].date()} "
          f"OOS={oos_dates[0].date()}..{oos_dates[-1].date()} excess_proxy={risk_free_proxy}")

    print("ROBUSTNESS (IS ONLY)")
    is_market = {field: values.loc[:is_end] for field, values in market.items()}
    for name, parameters in variants.items():
        daily_results, counts = simulate(is_market, universe, is_dates, parameters)
        print(f"ROBUSTNESS {name}: {json.dumps(performance(daily_results, is_market['risk_free_returns']))}")
        print_joint_counts(name, counts, parameters["min_range_observations"])

    daily_results, counts = simulate(market, universe, dates, config)
    benchmark_daily, _ = simulate(market, [benchmark], dates, config, buy_and_hold=True)
    print_joint_counts("OFFICIAL", counts, config["min_range_observations"])
    periods = {"is": is_dates, "oos": oos_dates, "full": dates}
    results = {label: performance(daily_results.loc[period], risk_free_returns) for label, period in periods.items()}
    benchmark_results = {label: performance(benchmark_daily.loc[period], risk_free_returns)
                         for label, period in periods.items()}
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected executed trades in both IS and OOS")

    for label in periods:
        print(f"{label.upper()}: {json.dumps(results[label])}")
        print(f"BENCHMARK {benchmark} {label.upper()}: {json.dumps(benchmark_results[label])}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[0].date()), "end": str(dates[-1].date())},
        **results,
        "benchmark": {"ticker": benchmark, **benchmark_results["full"]},
    }
    print(f"RESULTS_JSON: {json.dumps(report, allow_nan=False)}")


if __name__ == "__main__":
    main()

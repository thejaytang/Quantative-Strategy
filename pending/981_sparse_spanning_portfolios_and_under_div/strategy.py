"""Rolling sparse downside-risk allocation for C393.

Paper (CC BY-NC-ND 4.0) — Stelios Arvanitis, Olivier Scaillet, Nikolas Topaloglou,
Sparse spanning portfolios and under-diversification with second-order
stochastic dominance (2024), https://arxiv.org/abs/2402.01951
Data source — Yahoo Finance public daily chart, parsed with yfinance.
yfinance (Apache-2.0) — https://github.com/ranaroussi/yfinance

Research references (read only, no code copied).
StochasticDominance.jl (CC BY 4.0) —
https://github.com/rajmadan96/StochasticDominance.jl/blob/main/src/OptimizationMeanReturn.jl
https://rajmadan96.github.io/StochasticDominance.jl/dev/tutorial/tutorial3/
Riskfolio-Lib (BSD-3-Clause) —
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/
QuantConnect sparse index-tracking tutorial (documentation repository Apache-2.0) —
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
https://github.com/QuantConnect/Documentation
"""

import csv
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, hstack
import yaml


# --- DATA FETCH (network) ---
def download_chart(symbol, start, end):
    from curl_cffi import Curl, CurlError, CurlInfo, CurlOpt

    period1 = int(start.tz_localize("America/New_York").timestamp())
    period2 = int((end + pd.Timedelta(days=1)).tz_localize("America/New_York").timestamp())
    query = (f"interval=1d&period1={period1}&period2={period2}"
             "&events=div%2Csplits%2CcapitalGains")
    errors = []
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        body = BytesIO()
        curl = Curl()
        try:
            curl.setopt(CurlOpt.URL, f"https://{host}/v8/finance/chart/{symbol}?{query}".encode())
            curl.setopt(CurlOpt.USERAGENT, b"Mozilla/5.0")
            curl.setopt(CurlOpt.WRITEDATA, body)
            curl.setopt(CurlOpt.TIMEOUT, 15)
            curl.perform()
            status = curl.getinfo(CurlInfo.RESPONSE_CODE)
            if status == 200:
                return body.getvalue()
            errors.append(f"{host} HTTP {status}")
        except CurlError as error:
            errors.append(f"{host} {error}")
        finally:
            curl.close()
    raise RuntimeError(f"Yahoo Finance chart failed for {symbol} ({', '.join(errors)}).")


def parse_chart(raw_bytes, symbol):
    from yfinance.utils import parse_actions, parse_quotes

    chart = json.loads(raw_bytes)["chart"]
    if chart["error"] is not None or not chart["result"]:
        raise ValueError(f"Yahoo Finance returned no daily chart for {symbol}.")
    result, = chart["result"]
    market = result["meta"]
    if market["symbol"] != symbol or market["instrumentType"] != "ETF":
        raise ValueError(f"Unexpected security in the Yahoo Finance chart for {symbol}.")
    dates = market["exchangeTimezoneName"]
    quotes = parse_quotes(result)
    quotes.index = quotes.index.tz_localize("UTC").tz_convert(dates).normalize().tz_localize(None)
    for events in parse_actions(result):
        field = events.columns[0]
        if events.empty:
            quotes[field] = 0.0
            continue
        events.index = events.index.tz_localize("UTC").tz_convert(dates).normalize().tz_localize(None)
        if not events.index.isin(quotes.index).all():
            raise ValueError(f"{symbol} has a {field} event without a daily quote.")
        quotes[field] = events[field].groupby(level=0).sum().reindex(quotes.index, fill_value=0.0)
    return quotes


def fetch_data(symbols, start, end):
    if any(re.fullmatch(r"[A-Z]{1,8}", symbol) is None for symbol in symbols):
        raise ValueError("Expected uppercase Yahoo Finance symbols for U.S. ETFs.")
    folder = Path("data_cache")
    folder.mkdir(exist_ok=True)
    snapshot = folder / f"yahoo_{start.date()}_{end.date()}_{'-'.join(symbols)}.csv"
    csv.field_size_limit(16 * 1024 * 1024)
    if snapshot.exists():
        with snapshot.open(encoding="utf-8", newline="") as source:
            header, separator, fetched_at = source.readline().strip().partition("=")
            if header != "# fetched_at" or not separator:
                raise ValueError(f"Missing download timestamp in {snapshot}.")
            datetime.fromisoformat(fetched_at)
            payloads = {row["symbol"]: row["chart_json"].encode("utf-8")
                        for row in csv.DictReader(source)}
        if tuple(payloads) != tuple(symbols):
            raise ValueError(f"Unexpected symbols in {snapshot}.")
        return {symbol: parse_chart(body, symbol) for symbol, body in payloads.items()}, fetched_at

    payloads = {symbol: download_chart(symbol, start, end) for symbol in symbols}
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    quotes = {symbol: parse_chart(body, symbol) for symbol, body in payloads.items()}
    # Yahoo serves JSON. CSV field quoting preserves each unmodified UTF-8 response.
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=folder,
                            suffix=".tmp", delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(f"# fetched_at={fetched_at}\n")
            writer = csv.writer(output)
            writer.writerow(("symbol", "chart_json"))
            writer.writerows((symbol, body.decode("utf-8")) for symbol, body in payloads.items())
            output.close()
            temporary.replace(snapshot)
        finally:
            temporary.unlink(missing_ok=True)
    return quotes, fetched_at
# --- END DATA FETCH ---


def market_tables(quotes, universe, benchmark, risk_free, start, first, end):
    fields = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
    tables = {field: pd.DataFrame({symbol: table[field] for symbol, table in quotes.items()})
              .loc[start:end] for field in fields}
    opening, closing, dividends, capital_gains, splits = (tables[field] for field in fields)
    marked_symbols = [*universe, benchmark]
    first_quotes = [closing[symbol].first_valid_index() for symbol in marked_symbols]
    if any(day is None for day in first_quotes):
        raise ValueError("A required ETF has no closing prices.")
    panel_start = max(first_quotes)
    has_quote = closing[marked_symbols].notna().any(axis=1)
    dates = closing.index[(closing.index >= panel_start) & has_quote]
    if (panel_start > start + pd.Timedelta(days=35)
            or dates[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance did not return the configured historical span.")
    report_days = dates[dates >= first]
    for label, table in (("open", opening), ("close", closing)):
        if not (np.isfinite(table.loc[dates, marked_symbols])
                & (table.loc[dates, marked_symbols] > 0)).all().all():
            raise ValueError(f"Missing or invalid {label} in the ETF price panel.")
    dist = (dividends + capital_gains).loc[dates]
    if not np.isfinite(dist.loc[dates, marked_symbols]).all().all():
        raise ValueError("Missing distribution data in the ETF price panel.")

    opening, closing = opening.loc[dates], closing.loc[dates]
    previous = closing.shift(1)
    # Yahoo OHLC and cash events use the same split-adjusted units.
    gap = opening / previous
    if ((splits.loc[dates] > 0) & ((gap < 0.75) | (gap > 1.25))).any().any():
        raise ValueError("An unusually large split-day gap requires a price-basis check.")
    distribution_return = dist / previous
    total_return = (closing + dist) / previous - 1
    reference = total_return.loc[report_days, risk_free]
    reference_opens = opening.loc[report_days, risk_free]
    if (len(report_days) == 0 or not np.isfinite(reference).all()
            or not np.isfinite(reference_opens).all() or (reference_opens <= 0).any()):
        raise ValueError(f"Incomplete {risk_free} returns during the backtest.")
    return opening, closing, gap, distribution_return, total_return


def solve_lp(objective, constraints, limits, n_weights):
    budget = np.zeros((1, len(objective)))
    budget[0, :n_weights] = 1.0
    fit = linprog(objective, A_ub=constraints, b_ub=limits, A_eq=budget, b_eq=[1.0],
                  method="highs-ds", options={"time_limit": 5})
    if not fit.success:
        raise RuntimeError(f"Downside-risk linear program failed ({fit.message}).")
    return fit


def frontier_minima(scenarios, levels):
    """Independently minimize each partial moment over the full simplex."""
    n_obs, n_assets = scenarios.shape
    constraints = csr_matrix(np.column_stack((-scenarios, -np.eye(n_obs))))
    objective = np.r_[np.zeros(n_assets), np.full(n_obs, 1.0 / n_obs)]
    return np.array([solve_lp(objective, constraints, np.full(n_obs, -level), n_assets).fun
                     for level in levels])


def sparse_weights(scenarios, model):
    """Find one sparse weight vector whose worst gap to the full frontier is small."""
    scenarios = 100.0 * scenarios
    n_obs, n_assets = scenarios.shape
    levels = np.quantile(scenarios.mean(axis=1), model["threshold_quantiles"])
    minima = frontier_minima(scenarios, levels)
    mean_returns = scenarios.mean(axis=0)
    best_mean = mean_returns.max()
    n_levels = len(levels)
    n_shortfalls = n_levels * n_obs
    tolerance = model["gap_tolerance_bps"] / 100.0

    # Each observed shortfall gets a slack variable. Each threshold has an
    # average shortfall constraint with the same worst-gap variable.
    slacks = np.arange(n_shortfalls)
    level_rows = np.repeat(np.arange(n_levels), n_obs) + n_shortfalls
    last_row = n_shortfalls + n_levels
    right = np.r_[-np.repeat(levels, n_obs), minima, -best_mean]
    tail = coo_matrix(
        (np.r_[-np.ones(n_shortfalls), np.full(n_shortfalls, 1.0 / n_obs),
               -np.ones(n_levels + 1)],
         (np.r_[slacks, level_rows, np.arange(n_shortfalls, last_row + 1)],
          np.r_[slacks, slacks, np.full(n_levels + 1, n_shortfalls)])),
        shape=(last_row + 1, n_shortfalls + 1),
    ).tocsr()
    weight_columns = csr_matrix(np.vstack(
        (-np.tile(scenarios, (n_levels, 1)), np.zeros((n_levels, n_assets)), -mean_returns)
    ))
    # A threshold at the maximum possible return adds the mean-return gap.
    singleton = np.maximum(levels[:, None, None] - scenarios[None, :, :], 0.0).mean(axis=1)
    gaps = np.vstack((singleton - minima[:, None], best_mean - mean_returns)).max(axis=0)
    first = int(gaps.argmin())
    support, current_gap, weights = [first], float(gaps[first]), np.ones(1)
    for size in range(2, model["max_assets"] + 1):
        if current_gap <= tolerance:
            break
        objective = np.r_[np.zeros(size + n_shortfalls), 1.0]
        best_fit, best_member = None, None
        for member in range(n_assets):
            if member in support:
                continue
            constraints = hstack((weight_columns[:, [*support, member]], tail), format="csr")
            fit = solve_lp(objective, constraints, right, size)
            if best_fit is None or fit.fun < best_fit.fun:
                best_fit, best_member = fit, member
        if current_gap - best_fit.fun <= tolerance:
            break
        support.append(best_member)
        current_gap, weights = best_fit.fun, best_fit.x[:size]
    result = np.zeros(n_assets)
    result[support] = np.maximum(weights, 0.0)
    return result / result.sum()


def make_targets(daily_returns, first, end, lag, model):
    daily_returns = daily_returns.loc[:end]
    dates = daily_returns.index
    groups = dates.to_period("M")
    last_dates = dates[~groups.duplicated(keep="last")]
    monthly = (1.0 + daily_returns).groupby(groups).prod(min_count=1) - 1.0
    # The first download month can be partial, even when every ETF has a bar.
    monthly.iloc[0] = np.nan
    targets = {}
    lookback = model["lookback_months"]
    for month_index, close_date in enumerate(last_dates):
        fill_index = dates.get_loc(close_date) + lag
        if fill_index >= len(dates) or dates[fill_index] < first:
            continue
        sample = monthly.iloc[month_index + 1 - lookback:month_index + 1]
        if len(sample) != lookback or not np.isfinite(sample.to_numpy()).all():
            raise ValueError(f"Insufficient completed monthly returns at {close_date.date()}.")
        targets[dates[fill_index]] = sparse_weights(sample.to_numpy(), model)
    if not targets:
        raise ValueError("No eligible fills for the configured backtest interval.")
    return targets


def rebalance(opening_values, cash, target, friction):
    """Set opening exposures, paying for buys and all friction with available cash."""
    available = opening_values.sum() + cash

    def cash_after(scale):
        desired = scale * target
        traded = np.abs(desired - opening_values).sum()
        return available - desired.sum() - friction * traded

    low, high = 0.0, available
    for _ in range(52):
        mid = (low + high) / 2.0
        if cash_after(mid) >= 0.0:
            low = mid
        else:
            high = mid
    desired = low * target
    absolute_trades = np.abs(desired - opening_values)
    trades = int(np.count_nonzero(absolute_trades > 1e-10 * available))
    return desired, cash_after(low), absolute_trades.sum() / available, trades


def simulate(opening, closing, gap, distribution_return, targets, friction):
    cash, previous_total = 1.0, 1.0
    closing_values = np.zeros(opening.shape[1])
    records = []
    for day, gap_row, opening_row, closing_row, distribution_row in zip(
        opening.index, gap.to_numpy(), opening.to_numpy(), closing.to_numpy(),
        distribution_return.to_numpy(), strict=True,
    ):
        distribution = closing_values @ distribution_row
        opening_values = closing_values * gap_row
        turnover, trades = 0.0, 0
        if day in targets:
            opening_values, cash, turnover, trades = rebalance(
                opening_values, cash, targets[day], friction
            )
        closing_values = opening_values * (closing_row / opening_row)
        # Prior owners receive the distribution. Cash becomes available after this close.
        cash += distribution
        current_total = closing_values.sum() + cash
        if not np.isfinite(current_total) or current_total <= 0 or cash < 0:
            raise ValueError(f"Invalid simulated value or cash on {day.date()}.")
        records.append((current_total / previous_total - 1.0, turnover, trades))
        previous_total = current_total
    return pd.DataFrame(records, index=opening.index, columns=["return", "turnover", "trades"])


def passive_benchmark(opening, closing, total_return, friction):
    series = total_return.copy()
    # Entry at the same first open, with the same per-dollar costs as the strategy.
    series.iloc[0] = closing.iloc[0] / opening.iloc[0] / (1.0 + friction) - 1.0
    result = pd.DataFrame({"return": series, "turnover": 0.0, "trades": 0})
    result.iloc[0, 1:] = [1.0 / (1.0 + friction), 1]
    return result


def metrics(daily_results, risk_free, annualization):
    daily = daily_results["return"]
    excess = daily - risk_free.loc[daily.index]
    if len(daily) < 2 or not np.isfinite(excess).all():
        raise ValueError("A reporting period lacks sufficient paired daily returns.")
    growth = np.r_[1.0, (1.0 + daily).cumprod().to_numpy()]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(series.mean() * np.sqrt(annualization) / volatility) if volatility else None

    return {
        "cagr": float(growth[-1] ** (annualization / len(daily)) - 1.0),
        "ann_vol": float(daily.std(ddof=1) * np.sqrt(annualization)),
        "sharpe": sharpe(daily),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualization / len(daily)),
        "n_trades": int(daily_results["trades"].sum()),
    }


def summarize(daily_results, risk_free, split, annualization):
    in_sample = daily_results.index <= split
    periods = {"is": daily_results.loc[in_sample], "oos": daily_results.loc[~in_sample],
               "full": daily_results}
    return {name: metrics(period, risk_free, annualization) for name, period in periods.items()}


def main():
    cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe, benchmark, risk_free = cfg["universe"], cfg["benchmark"], cfg["risk_free"]
    symbols = [*universe, benchmark, risk_free]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Universe and reference tickers must be distinct.")
    start, first, split, end = (pd.Timestamp(cfg[key]) for key in
                               ("data_start", "backtest_start", "is_end", "backtest_end"))
    lag, annualization = cfg["signal_lag_sessions"], cfg["annualization_sessions"]
    if not start < first < split < end or lag < 1 or annualization <= 0:
        raise ValueError("Invalid date ordering, trading lag or annualization.")
    quotes, fetched_at = fetch_data(symbols, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC plus ex-date cash distributions",
          flush=True)
    opening, closing, gap, distribution, total_return = market_tables(
        quotes, universe, benchmark, risk_free, start, first, end
    )
    reference = total_return.loc[first:end, risk_free].copy()
    first_session = reference.index[0]
    reference.iloc[0] = (closing.at[first_session, risk_free] /
                         opening.at[first_session, risk_free] - 1.0)
    signal_returns = total_return[universe]
    model_keys = cfg["model"].keys()

    def run_model(variation, through):
        model = {**cfg["model"], **{key: variation[key] for key in model_keys if key in variation}}
        if (not 1 <= model["max_assets"] <= len(universe) or model["lookback_months"] < 2
                or not 0 < model["gap_tolerance_bps"]
                or not model["threshold_quantiles"]
                or not all(0 < quantile < 1 for quantile in model["threshold_quantiles"])):
            raise ValueError("Invalid sparse model parameters.")
        fee, slippage = (variation.get(key, cfg[key]) for key in
                         ("transaction_cost_bps", "slippage_bps"))
        if fee < 0 or slippage < 0 or fee + slippage >= 10000:
            raise ValueError("The cost and slippage rates must be nonnegative and total under 100%.")
        friction = (fee + slippage) / 10000.0
        targets = make_targets(signal_returns, first, through, lag, model)
        result = simulate(*(table.loc[first:through, universe]
                            for table in (opening, closing, gap, distribution)),
                          targets, friction)
        return result, friction

    print("ROBUSTNESS (IS only; default parameters fixed in config)", flush=True)
    trials = 0
    for variant in cfg["robustness"]:
        result, _ = run_model(variant, split)
        trials += 1
        print(f"  {variant['name']} {json.dumps(metrics(result, reference, annualization))}",
              flush=True)

    official, friction = run_model({}, end)
    trials += 1
    results = summarize(official, reference, split, annualization)
    if results["full"]["n_trades"] <= 0:
        raise RuntimeError("The default backtest generated no trades.")
    passive = passive_benchmark(opening.loc[first:end, benchmark], closing.loc[first:end, benchmark],
                                total_return.loc[first:end, benchmark], friction)
    benchmark_results = summarize(passive, reference, split, annualization)
    for name in ("is", "oos", "full"):
        print(f"{name.upper()} {json.dumps(results[name])}")
        print(f"{benchmark} {name.upper()} {json.dumps(benchmark_results[name])}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": cfg["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **results,
        "benchmark": {"ticker": benchmark, **benchmark_results},
    }, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(870)
    main()

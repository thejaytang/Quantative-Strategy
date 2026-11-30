"""Rolling cardinality-constrained mean–variance simulated annealing.

Paper: Time-limited Metaheuristics for Cardinality-constrained Portfolio Optimisation,
Alexander Nikiporenko, 2023, CC BY 4.0, https://arxiv.org/abs/2307.04045
Data source: Yahoo Finance daily ETF prices and actions via yfinance, https://finance.yahoo.com/
Related implementations, consulted for ideas only:
https://github.com/AchilleasKn/PortfolioOptimization (no license found).
https://github.com/skfolio/skfolio and https://pypi.org/project/skfolio/ (BSD-3-Clause).
Universe documentation:
https://www.sec.gov/Archives/edgar/data/1064641/000095013505003174/b54760spnvcsrs.txt
https://investrends.ch/site/assets/files/34433/blackrock_all_systems_go_anleihen-etfs_18_05_22.pdf
"""

import json
import math
import re
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized Open and Close, "
    "explicit ex-date distributions and delayed cash availability"
)


# --- DATA FETCH (network) ---
def download_missing(paths, start, end, cache):
    from tempfile import TemporaryDirectory

    import yfinance as yf
    from curl_cffi import Session

    class YahooChartSession(Session):
        """Restrict yfinance to anonymous Yahoo Finance chart GETs."""
        def request(self, method, url, *args, **kwargs):
            endpoints = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method != "GET" or not url.startswith(endpoints):
                raise ConnectionError("Only Yahoo Finance chart GETs are allowed")
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    with TemporaryDirectory(dir=cache) as staging, YahooChartSession() as session:
        yf.set_tz_cache_location(staging)
        yf.config.debug.hide_exceptions = False
        for symbol, path in paths.items():
            try:
                table = yf.Ticker(symbol, session=session).history(
                    start=start, end=end, interval="1d", actions=True,
                    auto_adjust=False, repair=False, keepna=True, timeout=8,
                )
                if table.empty:
                    raise ValueError("Empty Yahoo Finance response")
            except Exception as error:
                raise RuntimeError(f"Yahoo Finance download failed for {symbol}") from error

            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance returns a table. Serialize it to CSV before any transformations.
            raw_csv = table.to_csv(lineterminator="\n").encode("utf-8")
            temporary = Path(staging) / path.name
            temporary.write_bytes(f"# fetched_at={timestamp}\n".encode("ascii") + raw_csv)
            temporary.replace(path)


def fetch_raw_tables(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    first = start.date().isoformat()
    stop = (end + pd.Timedelta(days=1)).date().isoformat()
    paths = {symbol: cache / f"{symbol}_{first}_{stop}.csv" for symbol in symbols}
    missing = {symbol: path for symbol, path in paths.items() if not path.is_file()}
    if missing:
        download_missing(missing, first, stop, cache)

    tables, timestamps = {}, []
    for symbol, path in paths.items():
        with path.open("rb") as source:
            header = source.readline().decode("ascii").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing download timestamp for {symbol}")
            timestamp = datetime.fromisoformat(header.removeprefix("# fetched_at="))
            if timestamp.tzinfo is None:
                raise ValueError(f"Download timestamp needs a timezone for {symbol}")
            timestamps.append(timestamp)
            tables[symbol] = pd.read_csv(source, index_col="Date")
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    total_returns: pd.DataFrame

    def through(self, date):
        return Market(
            self.opens.loc[:date], self.closes.loc[:date],
            self.distributions.loc[:date], self.total_returns.loc[:date],
        )


def prepare_market(raw_tables, data_start, end):
    opens, closes, distributions = {}, {}, {}
    calendar = None
    for symbol, raw in raw_tables.items():
        raw = raw.copy()
        # Yahoo labels daily US ETF bars by exchange date, with a local offset.
        raw.index = pd.to_datetime(raw.index.astype(str).str[:10], format="%Y-%m-%d")
        if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
            raise ValueError(f"Invalid daily dates for {symbol}")
        raw = raw.loc[data_start:end]
        if raw.empty or raw.index[-1] != end:
            raise ValueError(f"Incomplete sample for {symbol}")
        if calendar is None:
            calendar = raw.index
        if not raw.index.equals(calendar):
            raise ValueError(f"Daily calendar differs for {symbol}")

        quotes = raw[["Open", "Close"]].to_numpy(dtype=float)
        distribution = raw["Dividends"] + raw.get("Capital Gains", 0.0)
        if not np.isfinite(quotes).all() or (quotes <= 0).any():
            raise ValueError(f"Missing or invalid prices for {symbol}")
        if not np.isfinite(distribution).all() or (distribution < 0).any():
            raise ValueError(f"Missing or invalid distributions for {symbol}")

        opens[symbol] = raw["Open"]
        closes[symbol] = raw["Close"]
        distributions[symbol] = distribution

    close = pd.DataFrame(closes)
    distributions = pd.DataFrame(distributions)
    total_returns = (close + distributions) / close.shift(1) - 1.0
    return Market(pd.DataFrame(opens), close, distributions, total_returns)


def anneal(window, model, signal_day):
    """Minimize a rolling mean–variance objective on the bounded sparse simplex."""
    count = window.shape[1]
    k = model["cardinality"]
    lower = model["min_weight"]
    upper = model["max_weight"]
    if not 2 <= k <= count or not 0 < lower <= 1 / k <= upper <= 1:
        raise ValueError("Infeasible cardinality or weight bounds")

    mean = window.mean(axis=0) * SESSIONS_PER_YEAR
    mean += model["mean_shrinkage"] * (mean.mean() - mean)
    covariance = np.cov(window, rowvar=False) * SESSIONS_PER_YEAR
    diagonal = np.diag(np.diag(covariance))
    covariance += model["covariance_shrinkage"] * (diagonal - covariance)
    risk_aversion = model["risk_aversion"]

    def score(weights):
        return risk_aversion * (weights @ covariance @ weights) - weights @ mean

    rng = np.random.default_rng([model["seed"], signal_day.toordinal()])
    individual = mean - risk_aversion * covariance.diagonal() / k
    chosen = np.argsort(-individual, kind="stable")[:k]
    best = np.zeros(count)
    best[chosen] = 1 / k
    best_score = score(best)

    for _ in range(model["random_starts"]):
        chosen = rng.choice(count, k, replace=False)
        proposal = np.zeros(count)
        proposal[chosen] = 1 / k
        proposal_score = score(proposal)
        if proposal_score < best_score:
            best, best_score = proposal, proposal_score

    current, current_score = best, best_score
    selected = np.flatnonzero(current)
    unselected = np.flatnonzero(current == 0)
    temperatures = np.geomspace(
        model["initial_temperature"], model["final_temperature"], model["search_steps"],
    )
    for step, temperature in enumerate(temperatures):
        from_slot = rng.integers(k)
        sold = selected[from_slot]
        proposal = current.copy()
        swap = step % 2 == 0 and len(unselected) > 0
        if swap:
            to_slot = rng.integers(len(unselected))
            bought = unselected[to_slot]
            proposal[bought], proposal[sold] = proposal[sold], 0.0
        else:
            to_slot = rng.integers(k - 1)
            bought = selected[to_slot + (to_slot >= from_slot)]
            available = min(current[sold] - lower, upper - current[bought],
                            model["max_weight_transfer"])
            transfer = rng.random() * max(0.0, available)
            proposal[sold] -= transfer
            proposal[bought] += transfer

        proposal_score = score(proposal)
        difference = proposal_score - current_score
        if difference <= 0 or rng.random() < math.exp(-difference / temperature):
            current, current_score = proposal, proposal_score
            if swap:
                selected[from_slot], unselected[to_slot] = bought, sold
            if current_score < best_score:
                best, best_score = current, current_score

    active = best[best > 0]
    if len(active) != k or abs(best.sum() - 1) > 1e-12:
        raise RuntimeError("Search produced invalid cardinality or total weight")
    if active.min() < lower - 1e-12 or active.max() > upper + 1e-12:
        raise RuntimeError("Search exceeded weight bounds")
    return best


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    for next_month in month_starts:
        signal = next_month - 1
        fill = signal + lag
        if fill < len(dates) and dates[fill] >= start:
            yield signal, fill


def target_weights(market, universe, start, model, lag):
    dates = market.closes.index
    returns = market.total_returns.loc[:, universe]
    targets = {}
    for signal, fill in monthly_schedule(dates, start, lag):
        first = signal + 1 - model["lookback_sessions"]
        if first < 1:
            raise ValueError("Insufficient pre-signal warm-up for the configured lookback")
        window = returns.iloc[first:signal + 1].to_numpy()
        weights = pd.Series(anneal(window, model, dates[signal]), index=universe)
        targets[dates[fill]] = weights.reindex(market.closes.columns, fill_value=0).to_numpy()
    return targets


def open_rebalance(units, cash, open_prices, target, friction):
    """Solve for a proportional target whose net trades and fees fit available funds."""
    before = units * open_prices
    opening_value = cash + before.sum()

    def residual(invested):
        changes = target * invested - before
        return cash - changes.sum() - friction * np.abs(changes).sum()

    low, high = 0.0, opening_value
    for _ in range(52):
        middle = (low + high) / 2
        if residual(middle) >= 0:
            low = middle
        else:
            high = middle

    dollars = target * low
    traded = np.abs(dollars - before)
    cash = residual(low)
    if cash < 0 or opening_value <= 0:
        raise RuntimeError("Rebalance exceeded available cash")
    fills = int(np.count_nonzero(traded > 1e-12 * opening_value))
    return dollars / open_prices, float(cash), traded.sum() / opening_value, fills


def backtest(market, targets, start, execution):
    opens = market.opens.loc[start:]
    closes = market.closes.loc[start:].to_numpy()
    distributions = market.distributions.loc[start:].to_numpy()
    delay = pd.Timedelta(days=execution["distribution_cash_delay_days"])
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    units = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    pending = deque()
    rows = []

    for i, (day, prices) in enumerate(zip(opens.index, opens.to_numpy())):
        while pending and pending[0][0] <= day:
            cash += pending.popleft()[1]
        # Ex-date entitlement is based on units carried from the preceding close.
        due = float(units @ distributions[i])
        turnover, fills = 0.0, 0
        if day in targets:
            units, cash, turnover, fills = open_rebalance(
                units, cash, prices, targets[day], friction,
            )

        if due:
            pending.append((day + delay, due))
        value = float(units @ closes[i]) + cash + sum(amount for _, amount in pending)
        rows.append((value / previous_value - 1.0, turnover, fills))
        previous_value = value

    return pd.DataFrame(rows, index=opens.index, columns=["returns", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["returns"]
    years = len(returns) / SESSIONS_PER_YEAR
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    excess = returns - reference.loc[returns.index]
    scale = math.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": wealth[-1] ** (1 / years) - 1,
        "ann_vol": vol * scale,
        "sharpe": scale * returns.mean() / vol if vol > 0 else 0.0,
        "sharpe_excess": scale * excess.mean() / excess_vol if excess_vol > 0 else 0.0,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": wealth[-1] - 1,
        "turnover": daily_results["turnover"].sum() / years,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run_strategy(market, universe, start, model, execution):
    targets = target_weights(market, universe, start, model, execution["signal_lag_sessions"])
    return backtest(market, targets, start, execution)


def validate_execution(execution):
    if execution["signal_lag_sessions"] < 1 or execution["distribution_cash_delay_days"] < 1:
        raise ValueError("Execution and cash availability require positive lags")
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    if not (cost >= 0 and slippage >= 0 and cost + slippage < 10_000):
        raise ValueError("Invalid cost or slippage")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    baseline = pd.Series(config["benchmark"], dtype=float)
    if (baseline < 0).any() or not math.isclose(baseline.sum(), 1.0, abs_tol=1e-12):
        raise ValueError("Benchmark weights must be nonnegative and sum to one")
    symbols = list(dict.fromkeys([*universe, *baseline.index, config["excess_reference"]]))
    if len(set(universe)) != len(universe) or any(
        re.fullmatch(r"[A-Z][A-Z0-9]{0,9}", symbol) is None for symbol in symbols
    ):
        raise ValueError("Expected distinct US ETF symbols")
    data_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key])
        for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start <= is_end < end:
        raise ValueError("Invalid data, backtest, or split dates")

    model, execution = config["model"], config["execution"]
    validate_execution(execution)
    raw_tables, fetched_at = fetch_raw_tables(symbols, data_start, end)
    market = prepare_market(raw_tables, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    reference = market.total_returns[config["excess_reference"]]
    is_market = market.through(is_end)
    trials = 0
    print("ROBUSTNESS (IS only)")
    for variant in config["robustness"]:
        variant_model = model | variant.get("model", {})
        variant_execution = execution | variant.get("execution", {})
        validate_execution(variant_execution)
        daily = run_strategy(is_market, universe, start, variant_model, variant_execution)
        trials += 1
        result = metrics(daily, reference.loc[:is_end])
        print(f"{variant['name']}: {json.dumps(result, allow_nan=False)}")

    official = run_strategy(market, universe, start, model, execution)
    trials += 1
    dates = market.closes.index
    baseline = baseline.reindex(market.closes.columns, fill_value=0).to_numpy()
    baseline_targets = {
        dates[fill]: baseline
        for _, fill in monthly_schedule(dates, start, execution["signal_lag_sessions"])
    }
    benchmark = backtest(market, baseline_targets, start, execution)

    dates = official.index
    periods = {"is": dates[dates <= is_end], "oos": dates[dates > is_end], "full": dates}
    report = {
        "strategy": config["strategy"],
        "data_range": {
            "start": dates[0].date().isoformat(),
            "end": dates[-1].date().isoformat(),
            "is_end": periods["is"][-1].date().isoformat(),
            "oos_start": periods["oos"][0].date().isoformat(),
        },
    }
    benchmark_metrics = {}
    for name, period in periods.items():
        report[name] = metrics(official.loc[period], reference)
        benchmark_metrics[name] = metrics(benchmark.loc[period], reference)
        print(f"STRATEGY {name.upper()}: {json.dumps(report[name], allow_nan=False)}")
        print(f"BENCHMARK {name.upper()}: {json.dumps(benchmark_metrics[name], allow_nan=False)}")
    report["benchmark"] = benchmark_metrics["full"]
    if min(report["is"]["n_trades"], report["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Official strategy needs fills in both sample periods")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

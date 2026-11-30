"""Monthly ETF allocation by empirical rank-dependent utility.

Paper: Wei, Xia and Zhao (2024), Time-Consistent Portfolio Selection for
Rank-Dependent Utilities in an Incomplete Market, https://arxiv.org/abs/2409.19259
(CC BY-NC-ND 4.0, read as a research reference).
Probability weighting: Prelec (1998), https://www.jstor.org/stable/2998573
(Econometrica copyright, read as a research reference).
Open-source references, ideas only:
- https://github.com/cvxgrp/cptopt (Apache-2.0 per package metadata).
- https://github.com/cvxgrp/cvxportfolio (GPL-3.0-or-later in simulator.py).
Data source: Yahoo Finance daily ETF history via yfinance (Apache-2.0),
https://github.com/ranaroussi/yfinance
"""

import json
import re
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


# --- DATA FETCH (network) ---
def fetch_raw_tables(tickers, start, end):
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {ticker: cache_dir / f"{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.exists()]
    if missing:
        import yfinance as yf
        from curl_cffi import Session

        class FinanceSession(Session):
            def request(self, method, url, *args, **kwargs):
                chart_urls = (
                    "https://query1.finance.yahoo.com/v8/finance/chart/",
                    "https://query2.finance.yahoo.com/v8/finance/chart/",
                )
                if method != "GET" or not url.startswith(chart_urls):
                    raise ConnectionError("Only anonymous Yahoo Finance chart requests are allowed")
                kwargs["allow_redirects"] = False
                return super().request(method, url, *args, **kwargs)

        with TemporaryDirectory(dir=cache_dir) as library_cache, FinanceSession(
            impersonate="chrome"
        ) as session:
            yf.set_tz_cache_location(library_cache)
            yf.config.debug.hide_exceptions = False
            for ticker in missing:
                raw = yf.Ticker(ticker, session=session).history(
                    start=start, end=end, interval="1d", auto_adjust=False,
                    actions=True, repair=False, keepna=True, timeout=8,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no data for {ticker}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # The chart endpoint returns JSON. Serialize the untouched yfinance table once.
                with NamedTemporaryFile(dir=cache_dir, delete=False) as snapshot:
                    snapshot.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    snapshot.write(raw.to_csv(lineterminator="\n").encode("utf-8"))
                Path(snapshot.name).replace(paths[ticker])

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open("rb") as snapshot:
            header = snapshot.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch time in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[ticker] = pd.read_csv(snapshot, index_col=0)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class ModelSpec:
    lookback_sessions: int
    prelec_alpha: float
    crra_gamma: float

    def __post_init__(self):
        if not isinstance(self.lookback_sessions, int) or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two")
        if not 0 < self.prelec_alpha <= 1 or not np.isfinite(self.crra_gamma):
            raise ValueError("Require 0 < prelec_alpha <= 1 and finite crra_gamma")


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    daily_returns: pd.DataFrame


def prepare_market(tables, calendar_ticker):
    normalized = {}
    for ticker, table in tables.items():
        table = table.copy()
        table.index = (
            pd.to_datetime(table.index, utc=True)
            .tz_convert("America/New_York").tz_localize(None).normalize()
        )
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Invalid session labels for {ticker}")
        normalized[ticker] = table

    sessions = normalized[calendar_ticker].index
    opens, closes, distributions = {}, {}, {}
    for ticker, table in normalized.items():
        if not sessions.equals(table.index):
            raise ValueError(f"Session coverage for {ticker} differs from {calendar_ticker}")
        for column in ("Open", "Close", "Dividends", "Stock Splits"):
            if column not in table or not np.isfinite(table[column]).all():
                raise ValueError(f"Missing or invalid {column} for {ticker}")
        if (table[["Open", "Close"]] <= 0).any().any():
            raise ValueError(f"Nonpositive market price for {ticker}")
        opens[ticker] = table["Open"]
        closes[ticker] = table["Close"]
        distributions[ticker] = table["Dividends"] + table.get("Capital Gains", 0.0)

    open_prices = pd.DataFrame(opens)
    close_prices = pd.DataFrame(closes)
    payouts = pd.DataFrame(distributions)
    if not np.isfinite(payouts.to_numpy()).all() or (payouts < 0).any().any():
        raise ValueError("Invalid cash distribution")
    daily_returns = (close_prices + payouts).div(close_prices.shift(1)) - 1.0
    return Market(open_prices, close_prices, payouts, daily_returns)


def rank_probabilities(sample_size, alpha):
    # Apply the distortion to survival probabilities, for outcomes sorted worst to best.
    survival = np.linspace(1.0, 0.0, sample_size + 1)
    distorted = np.zeros_like(survival)
    distorted[:-1] = np.exp(-(-np.log(survival[:-1])) ** alpha)
    return -np.diff(distorted)


def optimize_weights(scenarios, rank_weights, gamma, previous_target):
    size = scenarios.shape[1]

    def objective(weights):
        returns = scenarios @ weights
        ranking = np.argsort(returns, kind="stable")
        log_gross = np.log1p(returns[ranking])
        utility = log_gross if gamma == 0 else np.expm1(gamma * log_gross) / gamma
        marginal = np.exp((gamma - 1.0) * log_gross)
        gradient = (rank_weights * marginal) @ scenarios[ranking]
        return -100.0 * (rank_weights @ utility), -100.0 * gradient

    def budget(weights):
        return weights.sum() - 1.0

    def budget_gradient(weights):
        return np.ones_like(weights)

    corners = np.eye(size)
    best_corner = min(corners, key=lambda weights: objective(weights)[0])
    equal_weights = np.full(size, 1.0 / size)
    starts = [equal_weights, best_corner]
    if not any(np.allclose(previous_target, start, rtol=0, atol=1e-9) for start in starts):
        starts.append(previous_target)

    best = min(starts, key=lambda weights: objective(weights)[0])
    best_score = objective(best)[0]
    for start in starts:
        solution = minimize(
            objective, start, jac=True, method="SLSQP", bounds=[(0.0, 1.0)] * size,
            constraints={"type": "eq", "fun": budget, "jac": budget_gradient},
            options={"maxiter": 100, "ftol": 1e-10},
        )
        candidate = solution.x
        if not np.isfinite(candidate).all() or abs(budget(candidate)) > 1e-7:
            continue
        candidate = np.clip(candidate, 0.0, 1.0)
        candidate[candidate < 1e-10] = 0.0
        candidate /= candidate.sum()
        score, _ = objective(candidate)
        if score < best_score:
            best_score, best = score, candidate
    return best


def monthly_targets(asset_returns, fill_dates, lag, spec):
    sessions = asset_returns.index
    scenarios = asset_returns.to_numpy()
    rank_weights = rank_probabilities(spec.lookback_sessions, spec.prelec_alpha)
    target = np.full(scenarios.shape[1], 1.0 / scenarios.shape[1])
    targets = {}
    previous_month = None
    for fill_idx in sessions.get_indexer(fill_dates):
        fill_date = sessions[fill_idx]
        month = (fill_date.year, fill_date.month)
        if month == previous_month:
            continue
        signal_idx = fill_idx - lag
        first_idx = signal_idx - spec.lookback_sessions + 1
        if first_idx < 1:
            raise ValueError(f"Insufficient warm-up history for {fill_date.date()}")
        sample = scenarios[first_idx:signal_idx + 1]
        target = optimize_weights(sample, rank_weights, spec.crra_gamma, target)
        targets[fill_date] = target
        previous_month = month
    return targets


def fill_at_open(positions, cash, prices, target, friction):
    marked_positions = positions * prices
    opening_value = marked_positions.sum() + cash
    desired_changes = target * opening_value - marked_positions
    desired_changes[np.abs(desired_changes) < 1e-8 * opening_value] = 0.0

    sales = np.maximum(-desired_changes, 0.0)
    available = cash + sales.sum() * (1.0 - friction)
    buys = np.maximum(desired_changes, 0.0)
    purchase_cost = buys.sum() * (1.0 + friction)
    if purchase_cost > available:
        buys *= available / purchase_cost

    cash = available - buys.sum() * (1.0 + friction)
    if cash < -1e-12 * opening_value:
        raise ArithmeticError("Modeled fills exceeded available cash")
    positions = (marked_positions - sales + buys) / prices
    if (positions < 0).any():
        raise ArithmeticError("Modeled fills created a short position")
    turnover = (buys.sum() + sales.sum()) / opening_value
    trade_count = np.count_nonzero(buys) + np.count_nonzero(sales)
    return positions, max(0.0, cash), turnover, trade_count


def simulate(market, tickers, targets, dates, friction, excess_reference):
    opens = market.opens.loc[dates, tickers].to_numpy()
    closes = market.closes.loc[dates, tickers].to_numpy()
    distributions = market.distributions.loc[dates, tickers].to_numpy()
    positions = np.zeros(len(tickers))
    cash = previous_value = 1.0
    daily_results = []
    for index, day in enumerate(dates):
        # Only positions carried into the session earn its ex-date distribution.
        distribution = positions @ distributions[index]
        turnover, trade_count = 0.0, 0
        if day in targets:
            positions, cash, turnover, trade_count = fill_at_open(
                positions, cash, opens[index], targets[day], friction
            )
        cash += distribution
        closing_value = positions @ closes[index] + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trade_count))
        previous_value = closing_value

    results = pd.DataFrame(
        daily_results, index=dates, columns=["daily_return", "turnover", "n_trades"]
    )
    results["excess_return"] = (
        results["daily_return"] - market.daily_returns.loc[dates, excess_reference]
    )
    return results


def period_metrics(daily_results):
    sessions_per_year = 252
    annualizer = np.sqrt(sessions_per_year)
    returns = daily_results["daily_return"].to_numpy()
    excess = daily_results["excess_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (sessions_per_year / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * annualizer) if excess_volatility else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * sessions_per_year),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(results, is_end):
    return {
        "is": period_metrics(results.loc[:is_end]),
        "oos": period_metrics(results.loc[results.index > is_end]),
        "full": period_metrics(results),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    excess_reference = config["excess_reference"]
    tickers = list(dict.fromkeys([*universe, benchmark, excess_reference]))
    if len(set(universe)) != len(universe) or not universe:
        raise ValueError("The universe must contain distinct ETFs")
    if any(re.fullmatch(r"[A-Z][A-Z0-9]{0,9}", ticker) is None for ticker in tickers):
        raise ValueError("Expected US ETF symbols")

    dates = config["dates"]
    data_start, start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start <= is_end < end:
        raise ValueError("Invalid data, backtest, or split dates")
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    cost_bps, slippage_bps = execution["cost_bps"], execution["slippage_bps"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("At least one session of signal lag is required")
    if not (0 <= cost_bps and 0 <= slippage_bps and cost_bps + slippage_bps < 10_000):
        raise ValueError("Invalid cost or slippage")
    friction = (cost_bps + slippage_bps) / 10_000

    official_spec = ModelSpec(**config["model"])
    variants = [replace(official_spec, **changes) for changes in config["robustness"]]
    if len(set([official_spec, *variants])) != 1 + len(variants):
        raise ValueError("Robustness parameters must define distinct trials")

    tables, fetched_at = fetch_raw_tables(tickers, data_start.date(), (end + pd.Timedelta(days=1)).date())
    market = prepare_market(tables, benchmark)
    full_dates = market.closes.loc[start:end].index
    is_dates = full_dates[full_dates <= is_end]
    oos_dates = full_dates[full_dates > is_end]
    if min(len(is_dates), len(oos_dates)) < 2:
        raise ValueError("IS and OOS each require at least two sessions")
    if (end - full_dates[-1]).days > 4:
        raise ValueError("Market history ends before the requested backtest")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-normalized Open and Close, "
          "cash distributions from ex-date actions", flush=True)

    print("ROBUSTNESS (IS ONLY)", flush=True)
    is_returns = market.daily_returns.loc[:is_end, universe]
    combos_tried = 0
    for spec in variants:
        targets = monthly_targets(is_returns, is_dates, lag, spec)
        results = simulate(market, universe, targets, is_dates, friction, excess_reference)
        combos_tried += 1
        print(json.dumps({"params": asdict(spec), "is": period_metrics(results)}, allow_nan=False),
              flush=True)

    targets = monthly_targets(market.daily_returns[universe], full_dates, lag, official_spec)
    official = simulate(market, universe, targets, full_dates, friction, excess_reference)
    combos_tried += 1
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    benchmark_results = simulate(
        market, [benchmark], {full_dates[0]: np.ones(1)}, full_dates, friction, excess_reference
    )
    report = {
        "strategy": config["strategy"],
        "data_range": {
            "start": full_dates[0].date().isoformat(),
            "end": full_dates[-1].date().isoformat(),
            "is_end": is_dates[-1].date().isoformat(),
            "oos_start": oos_dates[0].date().isoformat(),
        },
        **split_metrics(official, is_end),
        "benchmark": {"ticker": benchmark, **split_metrics(benchmark_results, is_end)},
    }
    if report["full"]["n_trades"] == 0:
        raise RuntimeError("Official strategy had no simulated fills")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()} {json.dumps(report[period], allow_nan=False)}")
        print(f"{benchmark} {period.upper()} {json.dumps(report['benchmark'][period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

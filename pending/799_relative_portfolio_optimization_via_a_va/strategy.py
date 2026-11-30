"""C330, a historical scenario adaptation of benchmark-relative terminal utility.

Paper (Bäuerle and Göll, 2025): https://arxiv.org/abs/2503.20340
https://arxiv.org/html/2503.20340v2
https://doi.org/10.1007/s10203-025-00541-w
MOSEK benchmark-relative and CVaR notebooks (CC BY 4.0, ideas only):
https://docs.mosek.com/portfolio-cookbook/benchmarkrel.html
https://raw.githubusercontent.com/MOSEK/PortfolioOptimization/main/python/notebooks/ch7_benchmark_relative_mvo/ch7_benchmark_relative_mvo.py
https://raw.githubusercontent.com/MOSEK/PortfolioOptimization/main/python/notebooks/ch8_cvar_risk_measure/ch8_cvar_risk_measure.py
Riskfolio-Lib (BSD 3-Clause, ideas only): https://pypi.org/project/riskfolio-lib/
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
QuantConnect research tutorial (ideas only):
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
"""

import gzip
import json
import math
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
QUOTE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized OHLC, forward total return "
    "with ex-date open reinvestment of cash distributions"
)


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    horizon_sessions: int
    confidence: float
    benchmark_ratio: float
    weight_grid_divisions: int
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        sessions = (self.lookback_sessions, self.horizon_sessions,
                    self.weight_grid_divisions, self.signal_lag_sessions)
        if any(type(value) is not int or value < 1 for value in sessions):
            raise ValueError("Session counts and grid divisions must be positive integers")
        if self.lookback_sessions < self.horizon_sessions:
            raise ValueError("The lookback must cover at least one scenario")
        if not (0 < self.confidence <= 1 and 0 < self.benchmark_ratio <= 1):
            raise ValueError("Confidence and benchmark ratio must be in (0, 1]")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Invalid per-side trading friction")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def validate_quotes(quotes, tickers, start, end):
    if (
        quotes.empty
        or not quotes.columns.equals(pd.MultiIndex.from_product([tickers, QUOTE_FIELDS]))
        or not isinstance(quotes.index, pd.DatetimeIndex)
        or not quotes.index.is_unique
        or not quotes.index.is_monotonic_increasing
        or not start <= quotes.index[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= quotes.index[-1] <= end
        or not np.isfinite(quotes.to_numpy()).all()
    ):
        raise ValueError("Daily quote history is incomplete or invalid")
    fields = quotes.columns.get_level_values(1)
    is_price = fields.isin(["Open", "Close"])
    if (quotes.loc[:, is_price] <= 0).any().any() or (quotes.loc[:, ~is_price] < 0).any().any():
        raise ValueError("Yahoo returned a nonpositive price or negative corporate action")


def load_quotes(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    symbol_key = "_".join(tickers)
    snapshot = CACHE / f"yfinance_{symbol_key}_{start.date()}_{end.date()}_actions.csv.gz"
    if snapshot.exists():
        with gzip.open(snapshot, "rt", encoding="utf-8") as source:
            label, stamp = source.readline().strip().split("=", 1)
            fetched_at = datetime.fromisoformat(stamp)
            if label != "# fetched_at" or fetched_at.utcoffset() != timezone.utc.utcoffset(None):
                raise ValueError("Cache must record the original UTC fetch time")
            quotes = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        validate_quotes(quotes, tickers, start, end)
        return quotes, fetched_at

    import yfinance as yf

    with TemporaryDirectory(dir=CACHE, prefix=".fetch_") as staging:
        yf.set_tz_cache_location(staging)
        histories = {}
        for ticker in tickers:
            bars = yf.Ticker(ticker).history(
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True, timeout=12,
            )
            if bars.empty:
                raise RuntimeError(f"yfinance returned no daily bars for {ticker}")
            if "Capital Gains" not in bars:
                bars["Capital Gains"] = 0.0
            bars.index = bars.index.tz_localize(None).rename("date")
            histories[ticker] = bars[QUOTE_FIELDS]
        reference = histories[tickers[0]].index
        if any(not bars.index.equals(reference) for bars in histories.values()):
            raise ValueError("Yahoo ETF session calendars do not match")
        quotes = pd.concat(histories, axis=1)
        validate_quotes(quotes, tickers, start, end)
        fetched_at = datetime.now(timezone.utc)
        pending = Path(staging) / snapshot.name
        with gzip.open(pending, "wt", encoding="utf-8") as target:
            target.write(f"# fetched_at={fetched_at.isoformat()}\n")
            quotes.to_csv(target)
        pending.replace(snapshot)
    return quotes, fetched_at


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    overnight: np.ndarray
    intraday: np.ndarray
    close_index: np.ndarray


def make_market(quotes):
    opens = quotes.xs("Open", axis=1, level=1).to_numpy()
    closes = quotes.xs("Close", axis=1, level=1).to_numpy()
    distributions = (quotes.xs("Dividends", axis=1, level=1)
                     + quotes.xs("Capital Gains", axis=1, level=1)).to_numpy()
    # Yahoo's share units already reflect splits. Reinvest only distributions
    # earned by the overnight units. The opening factor uses no same-day close.
    overnight = np.ones_like(opens)
    overnight[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday = closes / opens
    gross_returns = overnight * intraday
    gross_returns[0] = 1.0
    return Market(quotes.index, overnight, intraday, np.cumprod(gross_returns, axis=0))


def portfolio_grid(divisions, benchmark_weights):
    fractions = np.array([(a, b, divisions - a - b)
                          for a in range(divisions + 1)
                          for b in range(divisions - a + 1)], dtype=float) / divisions
    # Include the benchmark even if its weights do not sit on a grid point.
    return np.vstack([benchmark_weights, fractions])


def historical_scenarios(close_index, signal_day, parameters):
    first = signal_day - parameters.lookback_sessions
    horizon = parameters.horizon_sessions
    if first < 0:
        raise ValueError("Insufficient warmup before the lagged rebalance signal")
    return (close_index[first + horizon:signal_day + 1]
            / close_index[first:signal_day + 1 - horizon])


def choose_weights(scenarios, grid, benchmark_weights, parameters):
    # Rows are candidate allocations, columns are completed holding periods.
    outcomes = np.einsum("wa,sa->ws", grid, scenarios)
    floor = parameters.benchmark_ratio * (scenarios @ benchmark_weights)
    breaches = np.count_nonzero(outcomes < floor - 1e-12, axis=1)
    maximum_breaches = len(scenarios) - math.ceil(parameters.confidence * len(scenarios))
    feasible = np.flatnonzero(breaches <= maximum_breaches)
    # Equal objective values resolve by fixed grid order, with the benchmark first.
    utilities = np.log(outcomes[feasible]).mean(axis=1)
    winner = feasible[np.argmax(utilities)]
    return grid[winner], breaches[winner] / len(scenarios)


def fill_at_open(positions, cash, weights, friction):
    """Find the largest funded post-cost allocation using opening dollar values."""
    opening_value = cash + positions.sum()
    low, high = 0.0, opening_value
    if friction:
        # Cash falls monotonically with target size because per-side friction < 1.
        for _ in range(48):
            trial = (low + high) / 2
            target = trial * weights
            fees = abs(target - positions).sum() * friction
            if opening_value - fees - target.sum() >= 0:
                low = trial
            else:
                high = trial
    else:
        low = opening_value
    target = low * weights
    traded = abs(target - positions)
    fees = traded.sum() * friction
    remaining = opening_value - fees - target.sum()
    if remaining < -1e-12 * opening_value:
        raise ArithmeticError("Opening fills require negative cash")
    turnover = traded.sum() / opening_value
    trades = np.count_nonzero(traded > 1e-10 * opening_value)
    return target, max(0.0, remaining), turnover, trades


def simulate(market, start, parameters, benchmark_weights, *, use_benchmark=False):
    first = market.dates.searchsorted(start)
    if not 0 < first < len(market.dates):
        raise ValueError("Simulation requires warmup and evaluation dates")
    months = market.dates.to_period("M")
    grid = portfolio_grid(parameters.weight_grid_divisions, benchmark_weights)
    positions = np.zeros_like(benchmark_weights)
    cash = previous_value = 1.0
    past_closes = market.close_index[:, :-1]
    rows = []
    for day in range(first, len(market.dates)):
        at_open = positions * market.overnight[day, :-1]
        opening_value = cash + at_open.sum()
        turnover, trades, breach = 0.0, 0, None
        rebalanced = day == first or months[day] != months[day - 1]
        if rebalanced:
            if use_benchmark:
                weights = benchmark_weights
            else:
                signal_day = day - parameters.signal_lag_sessions
                scenarios = historical_scenarios(past_closes, signal_day, parameters)
                weights, breach = choose_weights(scenarios, grid, benchmark_weights, parameters)
            at_open, cash, turnover, trades = fill_at_open(at_open, cash, weights, parameters.friction)

        positions = at_open * market.intraday[day, :-1]
        closing_value = cash + positions.sum()
        bil_gross = market.intraday[day, -1]
        if day > first:
            bil_gross *= market.overnight[day, -1]
        rows.append((closing_value / previous_value - 1, bil_gross - 1,
                     turnover, trades, opening_value, rebalanced, breach))
        previous_value = closing_value
    return pd.DataFrame(rows, index=market.dates[first:],
                        columns=["return", "bil_return", "turnover", "trades",
                                 "opening_value", "rebalanced", "sample_breach"])


def metrics(daily_results, annualization):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all():
        raise ValueError("Evaluation requires at least two finite daily returns")
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    excess = returns - daily_results["bil_return"].to_numpy()
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    scale = math.sqrt(annualization)
    return {
        "cagr": float(growth[-1] ** (annualization / len(returns)) - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(returns.mean() / vol * scale) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * scale) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["trades"].sum()),
    }


def relative_shortfalls(daily_results, benchmark, ratio):
    dates = daily_results.index[daily_results["rebalanced"]]
    relative_values = (daily_results.loc[dates, "opening_value"]
                       / benchmark.loc[dates, "opening_value"]).to_numpy()
    relative_gross = relative_values[1:] / relative_values[:-1]
    return {"completed_intervals": int(relative_gross.size),
            "shortfalls": int(np.count_nonzero(relative_gross < ratio))}


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    data_start, start, is_end, end = (pd.Timestamp(config[key])
                                      for key in ("data_start", "backtest_start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("Expected ordered warmup, backtest start, IS cutoff, and end dates")
    universe = config["universe"]
    tickers = universe + [config["risk_free_proxy"]]
    if len(tickers) != 4 or len(set(tickers)) != 4 or not all(t.isalnum() for t in tickers):
        raise ValueError("Expected three distinct ETF symbols and one reserve ETF")
    benchmark_weights = np.array([config["benchmark_weights"][ticker] for ticker in universe], dtype=float)
    if (benchmark_weights < 0).any() or not math.isclose(benchmark_weights.sum(), 1.0, abs_tol=1e-12):
        raise ValueError("Benchmark weights must be nonnegative and sum to one")
    benchmark_weights /= benchmark_weights.sum()
    annualization = config["sessions_per_year"]
    parameters = Parameters(**config["model"])

    quotes, fetched_at = load_quotes(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    split_counts = quotes.xs("Stock Splits", axis=1, level=1).ne(0).sum()
    print("SPLIT_EVENTS: " + json.dumps({ticker: int(split_counts[ticker]) for ticker in tickers}))

    is_market = make_market(quotes.loc[:is_end])
    default_is = simulate(is_market, start, parameters, benchmark_weights)
    print("ROBUSTNESS (IS ONLY):")
    print("  official: " + json.dumps(metrics(default_is, annualization), allow_nan=False))
    tried = {parameters}
    for name, overrides in config["robustness"].items():
        variant = replace(parameters, **overrides)
        if variant in tried:
            continue
        tried.add(variant)
        daily_variant = simulate(is_market, start, variant, benchmark_weights)
        print(f"  {name}: " + json.dumps(metrics(daily_variant, annualization), allow_nan=False))

    market = make_market(quotes)
    daily_results = simulate(market, start, parameters, benchmark_weights)
    pd.testing.assert_frame_equal(default_is, daily_results.loc[:is_end], check_exact=True)
    benchmark = simulate(market, start, parameters, benchmark_weights, use_benchmark=True)
    periods = {"is": daily_results.index <= is_end,
               "oos": daily_results.index > is_end,
               "full": np.ones(len(daily_results), dtype=bool)}
    scorecards = {name: metrics(daily_results.loc[rows], annualization) for name, rows in periods.items()}
    benchmark_scores = {name: metrics(benchmark.loc[rows], annualization) for name, rows in periods.items()}
    if any(scorecards[name]["n_trades"] == 0 for name in ("is", "oos")):
        raise RuntimeError("The official simulation must contain fills in both periods")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    print("LOOK_AHEAD_CHECK: trailing close scenarios; lagged signal; opening size uses opening prices; "
          "daily ETF inputs only; split-normalized quotes and ex-date actions; IS-only trials and identical IS prefix")
    shortfalls = {name: relative_shortfalls(daily_results.loc[rows], benchmark, parameters.benchmark_ratio)
                  for name, rows in periods.items()}
    print("REALIZED_MONTHLY_SHORTFALLS: " + json.dumps(shortfalls))
    print(f"MAX_SCENARIO_BREACH_FRACTION: {daily_results['sample_breach'].max():.8f}")
    benchmark_name = " / ".join(f"{weight:.0%} {ticker}" for ticker, weight in zip(universe, benchmark_weights)
                                if weight > 0)
    for name, scores in scorecards.items():
        print(f"{name.upper()}: " + json.dumps(scores, allow_nan=False))
    print(f"BENCHMARK ({benchmark_name}): " + json.dumps(benchmark_scores, allow_nan=False))

    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **scorecards,
        "benchmark": {"name": benchmark_name, **benchmark_scores["full"],
                      "is": benchmark_scores["is"], "oos": benchmark_scores["oos"],
                      "full": benchmark_scores["full"]},
    }
    print("STATUS: 已回测，待审核")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

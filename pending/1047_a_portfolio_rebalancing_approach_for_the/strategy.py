"""Annual rebalancing of equal-weight sector ETFs, C481 public-data proxy.

Paper: A Portfolio Rebalancing Approach for the Indian Stock Market (2023),
Jaydip Sen, Arup Dasgupta, Subhasis Dasgupta, Sayantani Roychoudhury.
https://arxiv.org/abs/2310.09770 (arXiv non-exclusive distribution license).

Research references (ideas only):
https://github.com/pmorissette/bt (MIT)
https://pmorissette.github.io/bt/docs/source/examples.html#monthly-fixed-weight-rebalancing (bt, MIT)
https://pypi.org/project/bt/ (MIT)
https://github.com/ArturSepp/QuantInvestStrats (MIT)
https://github.com/ArturSepp/QuantInvestStrats/blob/main/docs/portfolio_backtesting.md (qis, MIT)
https://pypi.org/project/qis/ (MIT)

Fund identifier reference: Invesco SEC Form 497K (public filing).
https://www.sec.gov/Archives/edgar/data/1209466/000119312523147119/d428859d497k.htm
Data source: Yahoo Finance daily ETF prices and distributions via yfinance.
https://finance.yahoo.com/ | https://github.com/ranaroussi/yfinance (Apache-2.0, client only).
"""

import json
import math
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def read_snapshot(path):
    with path.open(encoding="utf-8", newline="") as source:
        header = source.readline().rstrip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at


def fetch_data(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    # The identifier includes the request and format, so other date ranges never reuse it.
    request = json.dumps(["yahoo-daily-ohlc-actions-v1", sorted(symbols), start, end])
    cache_key = sha256(request.encode("utf-8")).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{cache_key}.csv"
    if snapshot.is_file():
        return read_snapshot(snapshot)

    import yfinance as yf

    exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as client_cache:
        yf.set_tz_cache_location(client_cache)
        raw = yf.download(
            symbols,
            start=start,
            end=exclusive_end,
            interval="1d",
            actions=True,
            auto_adjust=False,
            repair=False,
            group_by="ticker",
            threads=4,
            progress=False,
            timeout=15,
        )
    if raw is None or raw.empty:
        raise RuntimeError("Yahoo Finance returned no daily observations")
    for symbol in symbols:
        if (symbol, "Close") not in raw or raw[symbol]["Close"].dropna().empty:
            raise RuntimeError(f"Yahoo Finance returned no daily closes for {symbol}")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # yfinance exposes a table, so preserve its unmodified CSV serialization in full.
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
        pending_snapshot = Path(temporary.name)
        temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
        temporary.write(raw.to_csv().encode("utf-8"))
    pending_snapshot.replace(snapshot)
    return read_snapshot(snapshot)


# --- END DATA FETCH ---


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    initial_capital: float
    cost_bps: float
    slippage_bps: float
    dividend_cash_delay_sessions: int

    def __post_init__(self):
        for sessions in (self.lag_sessions, self.dividend_cash_delay_sessions):
            if type(sessions) is not int or sessions < 1:
                raise ValueError("Execution and distribution delays must be positive session counts")
        if not math.isfinite(self.initial_capital) or self.initial_capital <= 0:
            raise ValueError("Initial capital must be finite and positive")
        for bps in (self.cost_bps, self.slippage_bps):
            if not 0 <= bps < 10_000:
                raise ValueError("Cost and slippage must be between 0 and 10,000 bps")


def prepare_prices(raw, symbols, risk_free_ticker, start, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.has_duplicates:
        raise ValueError("Expected one daily observation per session")
    if raw.columns.has_duplicates:
        raise ValueError("Duplicate Yahoo Finance columns")
    raw = raw.sort_index()
    sample = raw.loc[start:end]
    if len(sample) < 2 or (sample.index[0] - start).days > 7 or (end - sample.index[-1]).days > 7:
        raise ValueError("Yahoo Finance data do not span the requested sample")

    opens = sample.xs("Open", axis=1, level=1).loc[:, symbols]
    closes = sample.xs("Close", axis=1, level=1).loc[:, symbols]
    distributions = sample.xs("Dividends", axis=1, level=1).loc[:, symbols]
    if "Capital Gains" in sample.columns.get_level_values(1):
        gains = sample.xs("Capital Gains", axis=1, level=1)
        distributions = distributions + gains.reindex(columns=symbols).fillna(0.0)
    for field, table in (("open", opens), ("close", closes), ("distribution", distributions)):
        values = table.to_numpy(dtype=float)
        invalid = ~np.isfinite(values) | ((values < 0) if field == "distribution" else (values <= 0))
        if invalid.any():
            row, column = np.argwhere(invalid)[0]
            raise ValueError(f"Invalid {field} for {table.columns[column]} on {table.index[row].date()}")

    bill_close = raw[(risk_free_ticker, "Adj Close")]
    bill_returns = bill_close.pct_change(fill_method=None).reindex(sample.index)
    if not np.isfinite(bill_returns).all() or (bill_returns <= -1).any():
        raise ValueError(f"Missing or invalid {risk_free_ticker} total-return observations")
    return opens, closes, distributions, bill_returns


def scheduled_fills(sessions, rebalance_months, lag_sessions):
    """At the first observed close in each interval, queue a later open."""
    if rebalance_months is None:
        signal_rows = np.array([0])  # Initial allocation only.
    else:
        if type(rebalance_months) is not int or rebalance_months < 1:
            raise ValueError("Rebalance interval must be a positive number of months")
        months = sessions.year * 12 + sessions.month
        intervals = (months - months[0]) // rebalance_months
        signal_rows = np.flatnonzero(np.r_[True, intervals[1:] != intervals[:-1]])
    fills = signal_rows + lag_sessions
    return set(fills[fills < len(sessions)])


def fill_at_open(positions, cash, prices, buy_multiplier, sell_multiplier):
    """Solve equal open-value targets subject to the cash cost of both sides."""
    old_values = positions * prices
    investable = float(old_values.sum() + cash)

    def remaining_cash(target_per_symbol):
        changes = target_per_symbol - old_values
        buys = np.maximum(changes, 0.0).sum()
        sales = np.maximum(-changes, 0.0).sum()
        return float(cash + sales * sell_multiplier - buys * buy_multiplier)

    lower, upper = 0.0, investable / len(positions)
    for _ in range(52):
        target = (lower + upper) / 2.0
        if remaining_cash(target) >= 0:
            lower = target
        else:
            upper = target

    changes = lower - old_values
    buys = np.maximum(changes, 0.0)
    sales = np.maximum(-changes, 0.0)
    cash_after = remaining_cash(lower)
    if cash_after < 0:
        raise RuntimeError("Opening fills exceeded cash")
    traded_notional = float((buys + sales).sum())
    trades = int(np.count_nonzero(np.abs(changes) > investable * 1e-12))
    return lower / prices, cash_after, investable, traded_notional, trades


def simulate(opens, closes, distributions, rebalance_months, execution):
    fills = scheduled_fills(opens.index, rebalance_months, execution.lag_sessions)
    open_rows = opens.to_numpy(dtype=float)
    close_rows = closes.to_numpy(dtype=float)
    distribution_rows = distributions.to_numpy(dtype=float)
    cash = float(execution.initial_capital)
    previous_value = cash
    positions = np.zeros(opens.shape[1])
    delay = execution.dividend_cash_delay_sessions
    receipts = np.zeros(len(opens) + delay)
    cost, slippage = execution.cost_bps / 10_000, execution.slippage_bps / 10_000
    buy_multiplier = (1 + slippage) * (1 + cost)
    sell_multiplier = (1 - slippage) * (1 - cost)
    records = []

    for row in range(len(opens)):
        cash += receipts[row]
        carried_positions = positions
        pending_before_open = float(receipts[row + 1 : row + delay].sum())
        turnover, trades = 0.0, 0
        if row in fills:
            positions, cash, investable, traded, trades = fill_at_open(
                positions, cash, open_rows[row], buy_multiplier, sell_multiplier
            )
            turnover = traded / (investable + pending_before_open)

        # Ex-date entitlement accrues on the units carried into the session.
        distribution = carried_positions @ distribution_rows[row]
        receipts[row + delay] = distribution
        value = float(positions @ close_rows[row] + cash + pending_before_open + distribution)
        if value <= 0 or not math.isfinite(value) or cash < 0:
            raise RuntimeError("Invalid daily portfolio value or cash")
        records.append((value / previous_value - 1, turnover, trades))
        previous_value = value

    return pd.DataFrame(records, index=opens.index, columns=["return", "turnover", "n_trades"])


def summarize(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each performance period needs at least two sessions")
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    daily_vol = np.std(returns, ddof=1)
    excess_vol = np.std(excess, ddof=1)
    annual_scale = math.sqrt(252)
    return {
        "cagr": float(wealth[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(daily_vol * annual_scale),
        "sharpe": float(returns.mean() / daily_vol * annual_scale) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_scale) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bill_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": summarize(daily_results.loc[in_sample], bill_returns),
        "oos": summarize(daily_results.loc[~in_sample], bill_returns),
        "full": summarize(daily_results, bill_returns),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)

    dates = config["dates"]
    fetch_start, start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("fetch_start", "start", "is_end", "end")
    )
    if not fetch_start < start < is_end < end:
        raise ValueError("Dates must satisfy fetch_start < start < is_end < end")
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_ticker = config["risk_free_ticker"]
    symbols = [*universe, benchmark, risk_free_ticker]
    if len(universe) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Need distinct sector, benchmark and risk-free tickers")
    execution = Execution(**config["execution"])

    raw, fetched_at = fetch_data(symbols, fetch_start.date().isoformat(), end.date().isoformat())
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(
        "PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close, cash distributions modeled "
        "separately; BIL dividend-and-split adjusted close"
    )
    opens, closes, distributions, bill_returns = prepare_prices(
        raw, [*universe, benchmark], risk_free_ticker, start, end
    )
    sector_tables = (opens[universe], closes[universe], distributions[universe])
    baseline_months = config["rebalance_months"]
    robustness = config["robustness"]
    cost_multiplier = float(robustness["cost_multiplier"])
    if cost_multiplier <= 1 or not math.isfinite(cost_multiplier):
        raise ValueError("The stress cost multiplier must be finite and greater than one")
    higher_cost = replace(
        execution,
        cost_bps=execution.cost_bps * cost_multiplier,
        slippage_bps=execution.slippage_bps * cost_multiplier,
    )

    # Run diagnostics on physically truncated inputs. Their results never select the baseline.
    in_sample_tables = tuple(table.loc[:is_end] for table in sector_tables)
    in_sample_bills = bill_returns.loc[:is_end]
    variants = [
        *((f"{months}_months", months, execution) for months in robustness["rebalance_months"]),
        ("higher_cost", baseline_months, higher_cost),
        ("same_basket_buy_and_hold", None, execution),
    ]
    print("ROBUSTNESS: IS only")
    for label, months, variant_execution in variants:
        daily_variant = simulate(*in_sample_tables, months, variant_execution)
        print(f"  {label}: {json.dumps(summarize(daily_variant, in_sample_bills), allow_nan=False)}")

    official = simulate(*sector_tables, baseline_months, execution)
    baseline_is_only = simulate(*in_sample_tables, baseline_months, execution)
    pd.testing.assert_frame_equal(official.loc[:is_end], baseline_is_only)
    metrics = period_metrics(official, bill_returns, is_end)
    if metrics["full"]["n_trades"] <= len(universe) or metrics["oos"]["n_trades"] == 0:
        raise RuntimeError("The official path produced no periodic fills or no OOS fills")
    benchmark_daily = simulate(
        opens[[benchmark]], closes[[benchmark]], distributions[[benchmark]], None, execution
    )
    benchmark_metrics = {"ticker": benchmark, **period_metrics(benchmark_daily, bill_returns, is_end)}

    for name, period in metrics.items():
        print(f"{name.upper()}: {json.dumps(period, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark_metrics, allow_nan=False)}")
    print(
        "LOOKAHEAD_CHECK: close signal to later open; size at fill open; distribution cash delayed; "
        "split-normalized units; official IS matches the IS-only run; robustness is IS-only"
    )
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("STATUS: 已回测 · 待审查")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
            "is_end": official.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": official.loc[official.index > is_end].index[0].date().isoformat(),
        },
        **metrics,
        "benchmark": benchmark_metrics,
    }
    print(f"RESULTS_JSON: {json.dumps(results, ensure_ascii=False, allow_nan=False)}")


if __name__ == "__main__":
    main()

"""C458 empirical sector allocation with a common shock and conditional tail losses.

Paper: Risk Aggregation and Allocation in the Presence of Systematic Risk via Stable Laws
Andrew Fleck, Edward Furman, Yang Shen (2024), CC BY-NC-SA 4.0.
https://arxiv.org/abs/2410.14984
https://arxiv.org/html/2410.14984v1
https://creativecommons.org/licenses/by-nc-sa/4.0/

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.

Read-only implementation references. The implementation is independent.
Riskfolio-Lib historical CVaR risk budgeting (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://portfoliooptimization.org/riskfoliolib/portfolio.html
https://pypi.org/project/riskfolio-lib/
Quantopian Empyrical empirical CVaR (Apache-2.0):
https://github.com/quantopian/empyrical/blob/master/empyrical/stats.py
https://github.com/quantopian/empyrical/blob/master/LICENSE
"""

import hashlib
import json
import math
import signal
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


def validate_raw_table(raw, tickers, start, end):
    if raw.empty or not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo snapshot must contain unique, increasing session dates")
    if raw.index[0] != start or raw.index[-1] != end:
        raise ValueError(f"Yahoo snapshot must cover {start.date()} through {end.date()}")
    fields = pd.MultiIndex.from_product([["Open", "Close", "Dividends", "Stock Splits"], tickers])
    invalid = ~np.isfinite(raw.reindex(columns=fields))
    if invalid.to_numpy().any():
        missing = ", ".join(f"{ticker} {field}" for field, ticker in fields[invalid.any()])
        raise ValueError(f"Incomplete Yahoo history for {missing}")


# --- DATA FETCH (network) ---
def read_snapshot(snapshot, marker):
    with snapshot.open(encoding="utf-8", newline="") as source:
        metadata = source.readline().strip()
        if not metadata.startswith(marker):
            raise ValueError("Missing snapshot timestamp")
        fetched_at = metadata.removeprefix(marker)
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


def fetch_market_table(tickers, start, end):
    """Return the raw yfinance table and its source download time."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    request = json.dumps(["yahoo-daily-with-actions-v1", tickers, str(start), str(end)])
    snapshot = cache / f"yahoo_{hashlib.sha256(request.encode()).hexdigest()[:16]}.csv"
    marker = "# fetched_at="

    if snapshot.is_file():
        try:
            raw, fetched_at = read_snapshot(snapshot, marker)
            validate_raw_table(raw, tickers, start, end)
            return raw, fetched_at
        except (OSError, ValueError) as failure:
            print(f"Refreshing unusable Yahoo snapshot ({failure})", file=sys.stderr)

    import yfinance as yf

    with TemporaryDirectory(dir=cache) as temporary:
        yf.set_tz_cache_location(str(Path(temporary) / "yfinance"))
        for attempt in range(2):
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, group_by="column", multi_level_index=True, threads=4,
                progress=False, timeout=12,
            )
            try:
                validate_raw_table(raw, tickers, start, end)
                break
            except ValueError as failure:
                if attempt == 1:
                    raise
                print(f"Retrying incomplete Yahoo download ({failure})", file=sys.stderr)

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        pending = Path(temporary) / snapshot.name
        pending.write_bytes((marker + fetched_at + "\n").encode() +
                            raw.to_csv(lineterminator="\n").encode())
        raw, fetched_at = read_snapshot(pending, marker)
        validate_raw_table(raw, tickers, start, end)
        pending.replace(snapshot)
    return raw, fetched_at
# --- END DATA FETCH ---


def price_inputs(raw, tickers):
    opening = raw["Open"][tickers]
    closing = raw["Close"][tickers]
    distributions = raw["Dividends"][tickers]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    if (opening <= 0).to_numpy().any() or (closing <= 0).to_numpy().any():
        raise ValueError("Expected strictly positive Yahoo open and close prices")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).to_numpy().any():
        raise ValueError("Expected finite, nonnegative Yahoo distributions")
    # Yahoo quotes and distributions use split-adjusted share units.
    returns = (closing + distributions) / closing.shift(1) - 1.0
    return opening, closing, distributions, returns


def tail_weights(losses, fraction):
    """Assign equal scenario probability with fractional weight at the cutoff."""
    count = losses.size
    mass = fraction * count
    cutoff_index = count - math.ceil(mass)
    cutoff = np.partition(losses.ravel(), cutoff_index)[cutoff_index]
    above = losses > cutoff
    boundary = losses == cutoff
    boundary_weight = (mass - np.count_nonzero(above)) / np.count_nonzero(boundary)
    return (above + boundary * boundary_weight) / mass


def target_weights(sector_losses, market_losses, model):
    """Allocate the equal-weight reference tail across market and sector shocks."""
    market_centered = market_losses - market_losses.mean()
    market_spread = market_centered @ market_centered
    if market_spread <= 0.0:
        raise ValueError("The rolling market factor has no variation")
    betas = (market_centered @ sector_losses) / market_spread
    residuals = sector_losses - market_losses[:, None] * betas
    market_projection = market_losses * betas.mean()
    sector_projection = residuals.mean(axis=1)

    if model["scenario_pairing"] == "recombined":
        reference_losses = market_projection[:, None] + sector_projection[None, :]
        tail = tail_weights(reference_losses, model["tail_fraction"])
        market_mass = tail.sum(axis=1)
        residual_mass = tail.sum(axis=0)
        aggregate_tail = float(np.sum(tail * reference_losses))
    else:
        reference_losses = market_projection + sector_projection
        market_mass = residual_mass = tail_weights(reference_losses, model["tail_fraction"])
        aggregate_tail = float(market_mass @ reference_losses)

    systematic_tail = (market_mass @ market_losses) * betas
    sector_tail = residual_mass @ residuals
    marginal_tail = systematic_tail + sector_tail
    if not np.isclose(marginal_tail.mean(), aggregate_tail, atol=1e-12, rtol=1e-10):
        raise ArithmeticError("Sector tail contributions do not sum to the reference loss")
    if aggregate_tail <= 0.0:
        return np.full(marginal_tail.size, 1.0 / marginal_tail.size)
    floor = model["tail_risk_floor_fraction"] * aggregate_tail
    inverse_tail = 1.0 / np.maximum(marginal_tail, floor)
    return inverse_tail / inverse_tail.sum()


def make_schedule(dates, start, lag):
    quarters = dates.to_period("Q")
    signal_rows = np.flatnonzero(quarters[1:] != quarters[:-1])
    return {row + lag: row for row in signal_rows
            if row + lag < len(dates) and dates[row + lag] >= start}


def build_targets(losses, universe, market_factor, schedule, model):
    count = model["lookback_sessions"]
    sectors = losses[universe].to_numpy()
    market = losses[market_factor].to_numpy()
    targets = {}
    for fill_row, signal_row in schedule.items():
        left = signal_row + 1 - count
        if left < 1:
            raise ValueError(f"Insufficient warmup for {count} sessions at {losses.index[signal_row].date()}")
        trailing = slice(left, signal_row + 1)
        targets[fill_row] = target_weights(sectors[trailing], market[trailing], model)
    return targets


def rebalance(positions, cash, opening, weights, fee_rate, slip_rate):
    open_value = cash + positions @ opening
    desired = open_value * weights / opening
    sell = np.maximum(positions - desired, 0.0)
    buy = np.maximum(desired - positions, 0.0)
    sell_value = sell @ opening
    cash += sell_value * (1.0 - slip_rate) * (1.0 - fee_rate)
    buy_value = buy @ opening
    purchase_cost = buy_value * (1.0 + slip_rate) * (1.0 + fee_rate)
    if purchase_cost > cash:
        scale = cash / purchase_cost
        buy *= scale
        buy_value *= scale
        purchase_cost = cash
    cash -= purchase_cost
    positions = positions - sell + buy
    if cash < 0.0 or (positions < 0.0).any():
        raise ArithmeticError("Rebalance breached the long-only cash constraint")
    turnover = (sell_value + buy_value) / open_value
    trades = int(np.count_nonzero(sell) + np.count_nonzero(buy))
    return positions, cash, turnover, trades


def simulate(opening, closing, distributions, targets, start, execution):
    index = opening.index
    first = index.get_loc(start)
    opens, closes, payouts = opening.to_numpy(), closing.to_numpy(), distributions.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    fee_rate = execution["cost_bps"] / 10_000
    slip_rate = execution["slippage_bps"] / 10_000
    rows = []
    for row in range(first, len(index)):
        # Ex-date entitlements belong to the positions held before today's open.
        prior_positions = positions
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance(
                positions, cash, opens[row], targets[row], fee_rate, slip_rate
            )
        cash += prior_positions @ payouts[row]
        value = cash + positions @ closes[row]
        rows.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(rows, index=index[first:], columns=["return", "turnover", "trades", "cash"])


def sharpe(returns):
    deviation = np.std(returns, ddof=1)
    return float(np.mean(returns) * np.sqrt(SESSIONS_PER_YEAR) / deviation) if deviation > 0 else None


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reported period needs at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    is_mask = daily_results.index <= is_end
    return {
        "is": metrics(daily_results[is_mask], risk_free),
        "oos": metrics(daily_results[~is_mask], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def model_variants(model, robustness):
    for sessions in robustness["lookback_sessions"]:
        yield f"lookback_sessions={sessions}", {**model, "lookback_sessions": sessions}
    for fraction in robustness["tail_fractions"]:
        yield f"tail_fraction={fraction}", {**model, "tail_fraction": fraction}
    alternative = robustness["alternative_scenario_pairing"]
    yield f"scenario_pairing={alternative}", {**model, "scenario_pairing": alternative}


def validate_model(model):
    if (type(model["lookback_sessions"]) is not int or model["lookback_sessions"] < 2
            or not 0.0 < model["tail_fraction"] < 1.0
            or not 0.0 < model["tail_risk_floor_fraction"] <= 1.0
            or model["scenario_pairing"] not in {"recombined", "matched"}):
        raise ValueError("Invalid rolling window, tail settings or scenario pairing")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    data_start, start, is_end, end = (pd.Timestamp(config["dates"][name])
                                      for name in ("data_start", "start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("Expected data_start < start < is_end < end")
    universe, market_factor, risk_free_ticker = (config[key] for key in ("universe", "market_factor", "risk_free"))
    tickers = [*universe, market_factor, risk_free_ticker]
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Expected distinct sector, market and risk-free tickers")
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Signal lag must be at least one session")
    if not all(0 <= execution[key] < 10_000 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Costs and slippage must be within [0, 10000) basis points")
    model = config["model"]
    validate_model(model)
    variants = list(model_variants(model, config["robustness"]))
    for _, variant in variants:
        validate_model(variant)

    raw, fetched_at = fetch_market_table(tickers, data_start, end)
    validate_raw_table(raw, tickers, data_start, end)
    opening, closing, distributions, returns = price_inputs(raw, tickers)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-adjusted quotes; ex-date distributions")

    opening, closing, distributions = (table[universe] for table in (opening, closing, distributions))
    risk_free = returns[risk_free_ticker]
    losses = -returns[[*universe, market_factor]]
    is_losses = losses.loc[:is_end]
    is_schedule = make_schedule(is_losses.index, start, lag)
    if not is_schedule:
        raise ValueError("The in-sample period has no eligible rebalances")
    combos = [model]
    print("ROBUSTNESS (IS only)")
    for name, variant in variants:
        if variant in combos:
            continue
        combos.append(variant)
        targets = build_targets(is_losses, universe, market_factor, is_schedule, variant)
        daily = simulate(opening.loc[:is_end], closing.loc[:is_end], distributions.loc[:is_end],
                         targets, start, execution)
        print(f"{name}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}")

    schedule = make_schedule(losses.index, start, lag)
    targets = build_targets(losses, universe, market_factor, schedule, model)
    daily_results = simulate(opening, closing, distributions, targets, start, execution)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_daily = simulate(opening, closing, distributions, dict.fromkeys(schedule, equal_weights),
                               start, execution)
    summary = period_metrics(daily_results, risk_free, is_end)
    benchmark = {"name": "Quarterly equal weight, same sector ETFs",
                 **period_metrics(benchmark_daily, risk_free, is_end)}
    if min(summary["is"]["n_trades"], summary["oos"]["n_trades"]) == 0:
        raise RuntimeError("Expected actual simulated fills in both periods")

    first_fill, first_signal = next(iter(schedule.items()))
    print(f"FIRST_SIGNAL_CLOSE: {losses.index[first_signal].date()}")
    print(f"FIRST_FILL_OPEN: {losses.index[first_fill].date()}")
    print(f"OPEN_REBALANCES: {len(schedule)}")
    print(f"MIN_CASH: {daily_results['cash'].min():.12g}")
    print(f"PARAM_COMBOS_TRIED: {len(combos)}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(summary[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()),
                       "end": str(daily_results.index[-1].date())},
        **summary,
        "benchmark": benchmark,
    }, allow_nan=False))


def stop_at_deadline(_signum, _frame):
    raise TimeoutError("The backtest exceeded its 840-second limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

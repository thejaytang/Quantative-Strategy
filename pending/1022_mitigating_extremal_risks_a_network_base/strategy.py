"""C446 quarterly downside EDM graph and expected shortfall allocation.

Paper: Mitigating Extremal Risks: A Network-Based Portfolio Strategy,
Qian Hui, Tiandong Wang, 2024. https://arxiv.org/abs/2409.12208
Full text: https://arxiv.org/html/2409.12208v1
arXiv non-exclusive distribution license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.

Method references; implementation written independently:
skfolio empirical tail concentration (BSD-3-Clause):
https://skfolio.org/_modules/skfolio/distribution/copula/_utils.html
https://pypi.org/project/skfolio/
NetworkX maximum clique (BSD-3-Clause):
https://networkx.org/documentation/stable/_modules/networkx/algorithms/clique.html
https://github.com/networkx/networkx/blob/main/LICENSE.txt
"""

import hashlib
import json
import signal
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack


SESSIONS_PER_YEAR = 252


def validate_market_table(raw, tickers, start, end):
    if raw is None or raw.empty:
        raise ValueError("Yahoo Finance returned an empty table")
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing")
    if raw.index[0] != start or raw.index[-1] != end:
        raise ValueError(f"Price table must span {start.date()} through {end.date()} inclusive")
    fields = pd.MultiIndex.from_product([("Open", "Close", "Dividends"), tickers])
    prices = raw.reindex(columns=fields)
    invalid = ~np.isfinite(prices)
    invalid.loc[:, ["Open", "Close"]] |= prices.loc[:, ["Open", "Close"]] <= 0
    if invalid.to_numpy().any():
        names = sorted(set(prices.columns[invalid.any()].get_level_values(1)))
        raise ValueError(f"Incomplete daily price or dividend series: {', '.join(names)}")


# --- DATA FETCH (network) ---
def fetch_market_table(tickers, start, end):
    """Return the unmodified yfinance table and the time of its original download."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    key = json.dumps(["yahoo-unadjusted-daily-actions-v1", tickers, str(start), str(end)])
    snapshot = cache / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"

    if snapshot.is_file():
        try:
            with snapshot.open(encoding="utf-8", newline="") as source:
                marker = "# fetched_at="
                metadata = source.readline().strip()
                if not metadata.startswith(marker):
                    raise ValueError("Missing fetch timestamp")
                fetched_at = metadata.removeprefix(marker)
                datetime.fromisoformat(fetched_at)
                raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
            validate_market_table(raw, tickers, start, end)
            return raw, fetched_at
        except (OSError, ValueError) as failure:
            print(f"Refreshing incomplete price cache ({failure})", file=sys.stderr)

    import yfinance as yf

    with TemporaryDirectory(dir=cache) as temporary:
        yf.set_tz_cache_location(str(Path(temporary) / "yfinance"))
        for attempt in range(2):
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(), interval="1d",
                actions=True, auto_adjust=False, repair=False, ignore_tz=True,
                group_by="column", multi_level_index=True, threads=4,
                timeout=10, progress=False,
            )
            try:
                validate_market_table(raw, tickers, start, end)
                break
            except ValueError as failure:
                if attempt == 1:
                    raise
                print(f"Retrying incomplete Yahoo Finance download ({failure})", file=sys.stderr)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temporary_snapshot = Path(temporary) / snapshot.name
        with temporary_snapshot.open("wb") as destination:
            destination.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            destination.write(raw.to_csv(lineterminator="\n").encode("utf-8"))
        temporary_snapshot.replace(snapshot)
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, tickers):
    opening, closing = raw["Open"][tickers], raw["Close"][tickers]
    distributions = raw["Dividends"][tickers]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).to_numpy().any():
        raise ValueError("Cash distributions must be finite and nonnegative")

    # Yahoo already adjusts the quotes for splits. Reinvest cash on the ex-date at its open.
    adjustment = (1.0 + distributions / opening).cumprod()
    return opening * adjustment, closing * adjustment


def extremal_dependence(log_returns, tail_fraction):
    """Apply the paper's radial angular product to scaled downside losses."""
    losses = np.maximum(-log_returns, 0.0)
    scale = np.sqrt(np.mean(losses**2, axis=0))
    scaled = np.divide(losses, scale, out=np.zeros_like(losses), where=scale > 0)
    first, second = np.triu_indices(scaled.shape[1], k=1)
    left, right = scaled[:, first], scaled[:, second]
    radius_squared = left**2 + right**2
    tail_size = int(np.ceil(scaled.shape[0] * tail_fraction))
    extreme_days = np.argsort(-radius_squared, axis=0, kind="stable")[:tail_size]
    radius_tail = np.take_along_axis(radius_squared, extreme_days, axis=0)
    product_tail = np.take_along_axis(left * right, extreme_days, axis=0)
    angular_product = np.divide(
        product_tail, radius_tail, out=np.zeros_like(radius_tail), where=radius_tail > 0
    )
    count = (radius_tail > 0).sum(axis=0)
    means = np.divide(
        angular_product.sum(axis=0), count, out=np.zeros_like(count, dtype=float), where=count > 0
    )
    dependence = np.zeros((scaled.shape[1], scaled.shape[1]))
    dependence[first, second] = dependence[second, first] = means
    return dependence


def maximum_independent_set(dependence, threshold):
    """Search the full graph, breaking cardinality ties by lower total EDM."""
    edges = dependence >= threshold
    best = ()
    best_score = np.inf

    def search(selected, candidates, score):
        nonlocal best, best_score
        if len(selected) > len(best) or (len(selected) == len(best) and score < best_score):
            best, best_score = selected, score
        for offset, node in enumerate(candidates):
            if len(selected) + len(candidates) - offset < len(best):
                break
            compatible = tuple(other for other in candidates[offset + 1:] if not edges[node, other])
            extra_score = sum(dependence[node, other] for other in selected)
            search((*selected, node), compatible, score + extra_score)

    search((), tuple(range(len(dependence))), 0.0)
    return list(best)


def minimum_es_weights(returns, confidence, weight_limit):
    """Minimize empirical ES of the portfolio under long-only weight bounds."""
    days, assets = returns.shape
    cap = max(weight_limit, 1.0 / assets)
    if cap == 1.0 / assets:
        return np.full(assets, 1.0 / assets)

    # Variables are asset weights, the loss threshold, and nonnegative scenario excesses.
    objective = np.r_[np.zeros(assets), 1.0, np.full(days, 1.0 / (days * (1.0 - confidence)))]
    loss_constraints = hstack(
        [csr_matrix(-returns), csr_matrix(-np.ones((days, 1))), -eye(days, format="csr")],
        format="csr",
    )
    budget_constraint = np.r_[np.ones(assets), np.zeros(days + 1)][None, :]
    bounds = [(0.0, cap)] * assets + [(None, None)] + [(0.0, None)] * days
    solution = linprog(
        objective, A_ub=loss_constraints, b_ub=np.zeros(days),
        A_eq=budget_constraint, b_eq=[1.0], bounds=bounds,
        method="highs", options={"time_limit": 2.0},
    )
    if not solution.success:
        raise RuntimeError(f"Expected shortfall optimization failed: {solution.message}")
    weights = np.clip(solution.x[:assets], 0.0, cap)
    return weights / weights.sum()


def quarterly_targets(closing, start, model, lag):
    days = closing.index
    quarters = days.to_period("Q")
    quarter_ends = np.flatnonzero(quarters[:-1] != quarters[1:])
    log_returns = np.log(closing).diff().to_numpy()
    span = model["lookback_sessions"]
    targets = {}
    for signal_day in quarter_ends:
        fill_day = signal_day + lag
        if fill_day >= len(days) or days[fill_day] < start:
            continue
        if signal_day < span:
            raise ValueError("Insufficient warm-up for the first quarterly signal")
        window = log_returns[signal_day + 1 - span:signal_day + 1]
        dependence = extremal_dependence(window, model["radial_tail_fraction"])
        selected = maximum_independent_set(dependence, model["edge_threshold"])
        weights = np.zeros(closing.shape[1])
        weights[selected] = minimum_es_weights(
            np.expm1(window[:, selected]), model["es_confidence"], model["max_weight"]
        )
        targets[days[fill_day]] = weights
    return targets


def fill_at_open(positions, cash, opening, weights, friction):
    before = positions * opening
    value_at_open = cash + before.sum()
    change = value_at_open * weights - before
    change[np.abs(change) <= value_at_open * 1e-12] = 0.0
    sales = np.clip(-change, 0.0, before)
    cash += sales.sum() * (1.0 - friction)
    buys = np.maximum(change, 0.0)
    required = buys.sum() * (1.0 + friction)
    spend = min(required, cash)
    if required > 0.0:
        buys *= spend / required
    cash -= spend
    positions = (before - sales + buys) / opening
    traded = sales + buys
    return positions, cash, traded.sum() / value_at_open, int(np.count_nonzero(traded))


def simulate(opening, closing, targets, friction):
    positions = np.zeros(closing.shape[1])
    cash = prior_value = 1.0
    rows = []
    for day, open_row, close_row in zip(closing.index, opening.to_numpy(), closing.to_numpy()):
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, open_row, targets[day], friction
            )
        close_value = cash + positions @ close_row
        if not np.isfinite(close_value) or close_value <= 0 or cash < 0 or (positions < 0).any():
            raise RuntimeError(f"Invalid simulated positions, cash or close valuation on {day.date()}")
        rows.append((close_value / prior_value - 1.0, turnover, trades))
        prior_value = close_value
    return pd.DataFrame(rows, index=closing.index, columns=["return", "turnover", "n_trades"])


def summarize(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    annualization = SESSIONS_PER_YEAR / len(returns)
    equity_curve = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility, excess_volatility = np.std(returns, ddof=1), np.std(excess, ddof=1)
    return {
        "cagr": float(equity_curve[-1] ** annualization - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR)) if excess_volatility else None
        ),
        "max_drawdown": float(np.min(equity_curve / np.maximum.accumulate(equity_curve) - 1.0)),
        "total_return": float(equity_curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def loss_diagnostics(daily_results, confidence):
    losses = -daily_results["return"].to_numpy()
    threshold = np.quantile(losses, confidence, method="inverted_cdf")
    expected_shortfall = threshold + np.maximum(losses - threshold, 0.0).mean() / (1.0 - confidence)
    return {"daily_var": float(threshold), "daily_es": float(expected_shortfall)}


def periods(daily_results, is_end):
    return {"is": daily_results.loc[:is_end], "oos": daily_results[daily_results.index > is_end],
            "full": daily_results}


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    start, is_end, end = (dates[name] for name in ("start", "is_end", "end"))
    universe = sorted(config["universe"])
    benchmark, risk_free_ticker = config["benchmark"], config["risk_free"]
    tickers = [*universe, benchmark, risk_free_ticker]
    model, execution, robustness = (config[name] for name in ("model", "execution", "robustness"))
    lag = execution["signal_lag_sessions"]
    fees, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (fees + slippage) / 10_000.0
    higher_friction = friction * robustness["cost_multiplier"]

    if len(set(tickers)) != len(tickers) or not 2 <= len(universe) <= 20:
        raise ValueError("Use 2–20 unique ETFs, plus distinct benchmark and risk-free tickers")
    if not dates["data_start"] < start < is_end < end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Require ordered dates and at least one trading session of signal lag")
    if min(fees, slippage) < 0.0 or not friction < higher_friction < 1.0:
        raise ValueError("Costs must be nonnegative and the stress case must increase valid costs")
    if not 0 < model["radial_tail_fraction"] < 1 or not 0 < model["es_confidence"] < 1:
        raise ValueError("Tail fraction and ES confidence must lie strictly between zero and one")
    if not 0 < model["max_weight"] <= 1:
        raise ValueError("Weight cap must be positive and at most one")
    for threshold in [model["edge_threshold"], *robustness["edge_thresholds"]]:
        if not 0 < threshold <= 0.5:
            raise ValueError("EDM threshold must lie in (0, 0.5]")
    for lookback in [model["lookback_sessions"], *robustness["lookback_sessions"]]:
        if not isinstance(lookback, int) or lookback < 2:
            raise ValueError("Lookbacks must be integers of at least two sessions")

    raw, fetched_at = fetch_market_table(tickers, dates["data_start"], end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; forward total return with ex-date open reinvestment")
    opening, closing = total_return_prices(raw, tickers)
    eval_open, eval_close = opening.loc[start:end], closing.loc[start:end]
    first_day, last_day = eval_close.index[[0, -1]]
    risk_free = eval_close[risk_free_ticker].pct_change()
    risk_free.iloc[0] = eval_close[risk_free_ticker].iloc[0] / eval_open[risk_free_ticker].iloc[0] - 1.0

    variants = [
        *((f"edge_threshold_{value}", {**model, "edge_threshold": value}, friction)
          for value in robustness["edge_thresholds"]),
        *((f"lookback_{value}", {**model, "lookback_sessions": value}, friction)
          for value in robustness["lookback_sessions"]),
        (f"cost_and_slippage_x{robustness['cost_multiplier']}", model, higher_friction),
    ]
    print("ROBUSTNESS: in-sample only", flush=True)
    trials = 0
    for label, variant, variant_friction in variants:
        targets = quarterly_targets(closing.loc[:is_end, universe], start, variant, lag)
        results = simulate(eval_open.loc[:is_end, universe], eval_close.loc[:is_end, universe],
                           targets, variant_friction)
        print(f"  {label} " + json.dumps(summarize(results, risk_free.loc[:is_end]), allow_nan=False), flush=True)
        trials += 1

    targets = quarterly_targets(closing[universe], start, model, lag)
    daily_results = simulate(eval_open[universe], eval_close[universe], targets, friction)
    trials += 1
    benchmark_results = simulate(
        eval_open[[benchmark]], eval_close[[benchmark]], {first_day: np.ones(1)}, friction
    )
    strategy_periods = periods(daily_results, is_end)
    benchmark_periods = periods(benchmark_results, is_end)
    summary = {period: summarize(rows, risk_free) for period, rows in strategy_periods.items()}
    benchmark_summary = {period: summarize(rows, risk_free) for period, rows in benchmark_periods.items()}
    if min(summary["is"]["n_trades"], summary["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected simulated trades in both strategy periods")

    for period in summary:
        print(f"{period.upper()}: " + json.dumps(summary[period], allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: " + json.dumps(benchmark_summary[period], allow_nan=False))
        for name, rows in (("STRATEGY", strategy_periods[period]), (benchmark, benchmark_periods[period])):
            print(f"TAIL_RISK {name} {period.upper()}: " + json.dumps(
                loss_diagnostics(rows, model["es_confidence"]), allow_nan=False
            ))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": first_day.date().isoformat(), "end": last_day.date().isoformat()},
        **summary,
        "benchmark": {"ticker": benchmark, **benchmark_summary},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

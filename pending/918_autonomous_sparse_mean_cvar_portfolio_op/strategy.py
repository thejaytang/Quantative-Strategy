"""918 research backtest for sparse mean-CVaR allocation.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), public ETF daily bars.
Paper: Autonomous Sparse Mean-CVaR Portfolio Optimization, Yizun Lin,
Yangyu Zhang, Zhao-Rong Lai, Cheng Li (2024), CC BY 4.0 arXiv version.
https://arxiv.org/abs/2405.08047
https://arxiv.org/html/2405.08047v1

Research code references (ideas only, independent implementation):
Author ASMCVaR replication package and MATLAB experiment (no license stated).
https://github.com/linyizun2024/ASMCVaR
https://github.com/linyizun2024/ASMCVaR/tree/main/Codes_for_Experiments_in_Paper
PyPortfolioOpt EfficientCVaR (MIT).
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_cvar.html
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Read-only comparisons: QuantConnect forum example (no license stated) and
Thomas Wiecki's Quantopian linear programming notebook (CC BY 4.0).
https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/
https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/drafts/Vanderbei
"""

from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
import yaml


# --- DATA FETCH (network) ---
def download_yahoo_table(symbols, start, end, cache_dir):
    import yfinance as yf
    from curl_cffi import Session, exceptions

    class FinanceChartSession(Session):
        def request(self, method, url, **kwargs):
            chart_endpoints = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            # yfinance can continue with anonymous charts when cookie setup fails.
            if url == "https://fc.yahoo.com":
                raise exceptions.DNSError("Yahoo cookie hosts are outside the data scope.")
            if url == "https://guce.yahoo.com/consent":
                raise exceptions.ChunkedEncodingError("Yahoo consent hosts are outside the data scope.")
            if method != "GET" or not url.startswith(chart_endpoints):
                raise ValueError("Only read-only Yahoo Finance chart endpoints are permitted.")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    with TemporaryDirectory(dir=cache_dir) as runtime_cache, FinanceChartSession(impersonate="chrome") as session:
        yf.set_tz_cache_location(runtime_cache)
        return yf.download(
            symbols, start=start, end=end, interval="1d", auto_adjust=False,
            actions=True, repair=False, ignore_tz=True, progress=False,
            threads=4, timeout=12, multi_level_index=True, session=session,
        )


def fetch_raw_table(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_id = sha256(
        json.dumps(["yahoo-1d-unadjusted-with-actions-v2", symbols, start, end]).encode()
    ).hexdigest()[:20]
    cache_path = cache_dir / f"yahoo_{request_id}.csv"
    if cache_path.exists():
        cached = cache_path.read_bytes()
    else:
        raw = download_yahoo_table(symbols, start, end, cache_dir)
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily ETF data.")
        for field in ("Open", "Close", "Adj Close", "Dividends"):
            quotes = raw[field].reindex(columns=symbols)
            if quotes.isna().any(axis=None):
                raise RuntimeError(f"Yahoo Finance returned incomplete {field} history.")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # The download API returns a table. Store its unmodified CSV representation.
        cached = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as staging_file:
            staging_file.write(cached)
        Path(staging_file.name).replace(cache_path)

    header, body = cached.split(b"\n", 1)
    if not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch time in {cache_path}.")
    fetched_at = header[len(b"# fetched_at="):].decode()
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(body), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def market_tables(raw, symbols, start, end):
    if not isinstance(raw.index, pd.DatetimeIndex):
        raise ValueError("Daily data must have a date index.")
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Daily dates must be unique and ordered.")
    if not (
        start <= raw.index[0] <= start + pd.Timedelta(days=7)
        and end - pd.Timedelta(days=7) <= raw.index[-1] < end
    ):
        raise ValueError("The daily data do not cover the configured range.")

    prices = []
    for field in ("Open", "Close", "Adj Close"):
        frame = raw[field].loc[:, symbols].astype(float)
        values = frame.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError(f"Missing, non-finite, or non-positive {field}.")
        prices.append(frame)

    distributions = raw["Dividends"].loc[:, symbols].astype(float)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(
            columns=symbols, fill_value=0.0,
        ).fillna(0.0)
    values = distributions.to_numpy()
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Invalid ETF distribution history.")
    opens, closes, adjusted_closes = prices
    returns = adjusted_closes.pct_change(fill_method=None)
    return opens, closes, distributions, returns


def monthly_windows(dates, start, lag):
    if lag < 1:
        raise ValueError("The fill lag must be at least one session.")
    for first_open in range(1, len(dates)):
        if dates[first_open].month != dates[first_open - 1].month:
            signal = first_open - 1
            fill = signal + lag
            if fill < len(dates) and dates[fill] >= start:
                yield dates[fill], signal


def sparse_weights(daily_returns, model, deadline):
    # Use percentage points to keep the linear coefficients well scaled.
    scenarios = daily_returns * 100.0
    count, size = scenarios.shape
    cap = model["max_weight"]
    cardinality = model["cardinality"]
    if not 0 < cap <= 1 or not 1 <= cardinality <= size or cardinality * cap < 1:
        raise ValueError("The configured cardinality and weight cap are infeasible.")
    tail_size = (1.0 - model["confidence"]) * count
    if not 0 < tail_size < count or not np.isfinite(scenarios).all():
        raise ValueError("Invalid set of return scenarios or CVaR confidence.")

    goal = 100 * ((1 + model["monthly_return_target"]) ** (1 / model["sessions_per_month"]) - 1)
    mean_gap = scenarios.mean(axis=0) - goal
    equal_weight_losses = np.sort(-scenarios.mean(axis=1))[::-1]
    whole_tail = int(tail_size)
    equal_weight_cvar = (
        equal_weight_losses[:whole_tail].sum()
        + (tail_size - whole_tail) * equal_weight_losses[whole_tail]
    ) / tail_size
    floor = model["return_gap_floor_bps"] / 100.0
    penalty_scale = max(equal_weight_cvar, floor) / max(abs(mean_gap.mean()), floor) ** 2

    threshold = size
    slack = slice(size + 1, size + 1 + count)
    penalty = slack.stop
    selected = slice(penalty + 1, penalty + 1 + size)
    dimension = selected.stop

    objective = np.zeros(dimension)
    objective[threshold] = 1
    objective[slack] = 1 / tail_size
    objective[penalty] = penalty_scale
    lower = np.zeros(dimension)
    lower[threshold] = -scenarios.max()
    upper = np.full(dimension, np.inf)
    upper[:size] = cap
    upper[threshold] = -scenarios.min()
    upper[selected] = 1
    integer = np.zeros(dimension)
    integer[selected] = 1

    # Each row bounds the loss exceeding the shared VaR threshold.
    tail = np.zeros((count, dimension))
    tail[:, :size] = -scenarios
    tail[:, threshold] = -1
    tail[:, slack] = -np.eye(count)

    # A convex piecewise-linear upper approximation of the squared mean gap.
    knots = np.linspace(mean_gap.min(), mean_gap.max(), model["penalty_segments"] + 1)
    left, right = knots[:-1], knots[1:]
    chords = np.zeros((len(left), dimension))
    chords[:, :size] = np.outer(left + right, mean_gap)
    chords[:, penalty] = -1

    links = np.zeros((size, dimension))
    links[:, :size] = np.eye(size)
    links[:, selected] = -cap * np.eye(size)
    count_assets = np.zeros(dimension)
    count_assets[selected] = 1
    budget = np.zeros(dimension)
    budget[:size] = 1
    matrix = csc_matrix(np.vstack((tail, chords, links, count_assets, budget)))
    upper_limits = np.r_[np.zeros(count), left * right, np.zeros(size), cardinality, 1]
    lower_limits = np.full(matrix.shape[0], -np.inf)
    lower_limits[-1] = 1

    remaining = deadline - monotonic()
    if remaining <= 0:
        raise RuntimeError("The backtest time budget expired.")
    solution = milp(
        objective, integrality=integer, bounds=Bounds(lower, upper),
        constraints=LinearConstraint(matrix, lower_limits, upper_limits),
        options={
            "time_limit": min(remaining, model["solver_time_limit_seconds"]),
            "mip_rel_gap": model["solver_relative_gap"],
        },
    )
    if solution.status not in (0, 1) or solution.x is None:
        raise RuntimeError(f"Sparse mean-CVaR solve failed: {solution.message}")
    weights = solution.x[:size].copy()
    weights[np.abs(weights) < 1e-8] = 0
    if (
        (weights < 0).any() or np.count_nonzero(weights) > cardinality
        or (weights > cap + 1e-7).any() or abs(weights.sum() - 1) > 1e-7
    ):
        raise RuntimeError("Sparse mean-CVaR solve returned infeasible weights.")
    return weights / weights.sum(), solution.status == 1


def make_targets(returns, windows, model, deadline):
    lookback = model["lookback_sessions"]
    targets = {}
    time_limits = 0
    for fill, signal in windows:
        if signal < lookback:
            raise ValueError(f"Insufficient completed history before the fill on {fill.date()}.")
        sample = returns.iloc[signal - lookback + 1:signal + 1]
        targets[fill], hit_limit = sparse_weights(sample.to_numpy(), model, deadline)
        time_limits += hit_limit
    return targets, time_limits


def opening_fill(positions, cash, opens, target, cost, slippage):
    existing = positions * opens
    budget = cash + existing.sum()
    buy_multiplier = (1 + slippage) * (1 + cost)
    sell_multiplier = (1 - slippage) * (1 - cost)

    def fill_for_value(value):
        amounts = value * target - existing
        buys = np.maximum(amounts, 0).sum()
        sales = -np.minimum(amounts, 0).sum()
        return cash + sales * sell_multiplier - buys * buy_multiplier, amounts

    # Solve the post-cost invested value so sale proceeds and existing cash fund buys.
    low, high = 0.0, budget
    for _ in range(55):
        middle = (low + high) / 2
        if fill_for_value(middle)[0] < 0:
            high = middle
        else:
            low = middle
    cash, amounts = fill_for_value(low)
    if cash < 0:
        raise RuntimeError("Opening fill would produce negative cash.")
    traded = np.abs(amounts)
    return low * target / opens, cash, traded.sum() / budget, np.count_nonzero(traded > budget * 1e-9)


def simulate(opens, closes, distributions, targets, execution):
    cost = execution["cost_bps"] / 10_000
    slippage = execution["slippage_bps"] / 10_000
    if not (0 <= cost < 1 and 0 <= slippage < 1):
        raise ValueError("Execution frictions must be nonnegative and below 100% per side.")
    delay = pd.Timedelta(days=execution["distribution_cash_delay_days"])
    if delay < pd.Timedelta(days=1):
        raise ValueError("Distribution proceeds must be delayed after ex-date.")
    unpaid = deque()
    receivable = 0.0
    cash = previous_value = 1.0
    positions = np.zeros(len(opens.columns))
    rows = []
    for date, open_row, close_row, distribution_row in zip(
        opens.index, opens.to_numpy(), closes.to_numpy(), distributions.to_numpy(), strict=True,
    ):
        while unpaid and unpaid[0][0] <= date:
            _, paid = unpaid.popleft()
            cash += paid
            receivable -= paid
        ex_date_positions = positions
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = opening_fill(
                positions, cash, open_row, targets[date], cost, slippage,
            )
        distribution = ex_date_positions @ distribution_row
        if distribution > 0:
            unpaid.append((date + delay, distribution))
            receivable += distribution
        value = positions @ close_row + cash + receivable
        rows.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "n_trades"])


def period_metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    final = growth[-1]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(final ** (252 / len(returns)) - 1),
        "ann_vol": float(np.sqrt(252) * vol),
        "sharpe": float(np.sqrt(252) * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(np.sqrt(252) * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(final - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def average_overlap(base_targets, variant_targets):
    overlaps = []
    for fill, base in base_targets.items():
        first = base > 0
        second = variant_targets[fill] > 0
        overlaps.append(np.count_nonzero(first & second) / min(first.sum(), second.sum()))
    return float(np.mean(overlaps))


def main():
    deadline = monotonic() + 780
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_symbol = config["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free_symbol]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Allocation, benchmark and risk-free symbols must be distinct.")
    fetch_start = pd.Timestamp(config["dates"]["fetch_start"])
    start = pd.Timestamp(config["dates"]["evaluation_start"])
    split = pd.Timestamp(config["dates"]["oos_start"])
    end = pd.Timestamp(config["dates"]["end_exclusive"])
    if not fetch_start < start < split < end:
        raise ValueError("The data and evaluation intervals must be ordered.")

    raw, fetched_at = fetch_raw_table(symbols, fetch_start.date().isoformat(), end.date().isoformat())
    opens, closes, distributions, returns = market_tables(raw, symbols, fetch_start, end)
    risk_free = returns[risk_free_symbol]
    evaluation = opens.index[opens.index >= start]
    in_sample = evaluation[evaluation < split]
    out_of_sample = evaluation[evaluation >= split]
    if min(len(in_sample), len(out_of_sample)) < 2:
        raise ValueError("Both sample partitions need daily observations.")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, delayed cash distributions; "
          "dividend- and split-adjusted Adj Close returns for signals and BIL", flush=True)

    model = config["model"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    strategy_returns = returns.loc[:, universe]
    training_returns = strategy_returns.loc[strategy_returns.index < split]
    training_windows = list(monthly_windows(training_returns.index, start, lag))
    base_targets, base_limits = make_targets(training_returns, training_windows, model, deadline)

    def run_for(dates, symbols_to_use, targets, friction):
        return simulate(
            opens.loc[dates, symbols_to_use], closes.loc[dates, symbols_to_use],
            distributions.loc[dates, symbols_to_use], targets, friction,
        )

    robustness = config["robustness"]
    variants = [
        (f"cardinality_{value}", {**model, "cardinality": value})
        for value in robustness["cardinalities"]
    ] + [
        (f"confidence_{value}", {**model, "confidence": value})
        for value in robustness["confidences"]
    ]
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 1
    for label, variant in variants:
        targets, limits = make_targets(training_returns, training_windows, variant, deadline)
        result = period_metrics(run_for(in_sample, universe, targets, execution), risk_free)
        if variant["cardinality"] != model["cardinality"]:
            result["mean_support_overlap"] = average_overlap(base_targets, targets)
        result["solver_time_limits"] = limits
        print(f"  {label}: {json.dumps(result, allow_nan=False)}", flush=True)
        trials += 1
    high_friction = {**execution, **robustness["high_friction"]}
    result = period_metrics(run_for(in_sample, universe, base_targets, high_friction), risk_free)
    print(f"  high_friction: {json.dumps(result, allow_nan=False)}", flush=True)
    trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}", flush=True)

    test_windows = list(monthly_windows(strategy_returns.index, split, lag))
    test_targets, test_limits = make_targets(strategy_returns, test_windows, model, deadline)
    daily_results = run_for(evaluation, universe, base_targets | test_targets, execution)
    benchmark_results = run_for(evaluation, [benchmark], {evaluation[0]: np.ones(1)}, execution)

    print(f"OFFICIAL_SOLVER_TIME_LIMITS: IS={base_limits} OOS={test_limits}")
    metrics = {}
    benchmark_metrics = {}
    for key, dates in (("is", in_sample), ("oos", out_of_sample), ("full", evaluation)):
        metrics[key] = period_metrics(daily_results.loc[dates], risk_free)
        benchmark_metrics[key] = period_metrics(benchmark_results.loc[dates], risk_free)
        print(f"{key.upper()}: {json.dumps(metrics[key], allow_nan=False)}")
        print(f"BENCHMARK_{benchmark}_{key.upper()}: {json.dumps(benchmark_metrics[key], allow_nan=False)}")
    if metrics["is"]["n_trades"] <= 0 or metrics["oos"]["n_trades"] <= 0:
        raise RuntimeError("The official strategy must realize trades in both partitions.")

    output = {
        "strategy": config["strategy"],
        "data_range": {"start": evaluation[0].date().isoformat(), "end": evaluation[-1].date().isoformat()},
        **metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(output, allow_nan=False)}")


if __name__ == "__main__":
    main()

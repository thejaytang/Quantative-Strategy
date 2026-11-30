#!/usr/bin/env python3
"""Bayesian graphical dynamic linear model for US sector ETF rotation.

Data source: Yahoo Finance via yfinance (Apache-2.0).
  https://finance.yahoo.com/
  https://github.com/ranaroussi/yfinance
Paper (CC BY 4.0): Nelson Kyakutwika and Bruce Bartlett (2023),
  Bayesian Forecasting of Stock Returns on the JSE using Simultaneous
  Graphical Dynamic Linear Models.
  https://arxiv.org/abs/2307.08665
  https://arxiv.org/pdf/2307.08665
Research references, read for method only:
  Author SGDLM notebooks (no license posted):
  https://github.com/nelsonkyakutwika/SGDLM
  https://github.com/nelsonkyakutwika/SGDLM/blob/main/The%20SGDLM.ipynb
  https://github.com/nelsonkyakutwika/SGDLM/blob/main/Selection%20of%20discount%20factors%20.ipynb
  gpuSGDLM (MIT):
  https://github.com/lutzgruber/gpuSGDLM
  https://github.com/lutzgruber/gpuSGDLM/blob/master/rSGDLM/src/SGDLM/SGDLM.cu
  https://github.com/lutzgruber/gpuSGDLM/blob/master/LICENSE
  PyBATS (Apache-2.0):
  https://github.com/lavinei/pybats
  https://pypi.org/project/pybats/
  https://lavinei.github.io/pybats/forecast.html
"""

import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_market_snapshot(symbols, start, end_exclusive):
    """Return the unfiltered daily table and the timestamp saved with its CSV."""
    cache_dir = ROOT / "data_cache"
    request = json.dumps([symbols, start, end_exclusive, "1d", "adjusted", "keepna"])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{key}.csv"
    if not snapshot.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir, prefix="yf_session_") as session_dir:
            yf.set_tz_cache_location(session_dir)
            for _ in range(2):
                table = yf.download(
                    symbols,
                    start=start,
                    end=end_exclusive,
                    interval="1d",
                    auto_adjust=True,
                    keepna=True,
                    ignore_tz=True,
                    multi_level_index=True,
                    threads=False,
                    progress=False,
                    timeout=10,
                )
                needed = pd.MultiIndex.from_product([["Open", "Close"], symbols])
                if table is not None and table.reindex(columns=needed).notna().any().all():
                    break
            else:
                raise RuntimeError("Yahoo Finance did not return open and close data for each symbol")

        fetched_at = datetime.now(timezone.utc).isoformat()
        csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                temporary.write(csv_bytes)
                temporary.close()
                temporary_path.replace(snapshot)
            finally:
                temporary_path.unlink(missing_ok=True)

    with snapshot.open("rb") as source:
        first_line = source.readline().decode("utf-8").strip()
        if not first_line.startswith("# fetched_at="):
            raise ValueError(f"Missing retrieval timestamp in {snapshot.name}")
        fetched_at = datetime.fromisoformat(first_line.split("=", 1)[1]).isoformat()
        table = pd.read_csv(io.BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


def prepare_prices(table, symbols, start, end):
    if not isinstance(table.index, pd.DatetimeIndex):
        raise ValueError("The price snapshot must have a trading date index")
    if not table.index.is_monotonic_increasing or table.index.has_duplicates:
        raise ValueError("The price snapshot contains unsorted or duplicate dates")
    opens = table["Open"].loc[start:end, symbols]
    closes = table["Close"].loc[start:end, symbols]
    if (
        opens.empty
        or opens.index[0] - start > pd.Timedelta(days=7)
        or end - opens.index[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("The price snapshot lacks the requested date coverage")
    for prices in (opens, closes):
        invalid = ~np.isfinite(prices) | (prices <= 0)
        if invalid.to_numpy().any():
            date, symbol = invalid.stack().loc[lambda missing: missing].index[0]
            raise ValueError(f"Missing or invalid daily price for {symbol} on {date.date()}")
    return opens, closes


def select_parents(warmup_returns, parent_count):
    """A node can depend on one predecessor, so the graph has no directed cycles."""
    parents = np.full(warmup_returns.shape[1], -1, dtype=int)
    if parent_count == 1:
        correlation = warmup_returns.corr().abs().to_numpy()
        for node in range(1, len(parents)):
            parents[node] = int(np.argmax(correlation[node, :node]))
    return parents


def graphical_scores(closes, evaluation_start, lag, model):
    """Filter daily observations and forecast the next close-to-close return."""
    returns = np.log(closes).diff().iloc[1:]
    warmup = returns.loc[returns.index < evaluation_start]
    available_warmup_rows = len(warmup) - lag + 1
    if available_warmup_rows < SESSIONS_PER_YEAR:
        raise ValueError("At least one year of observations is needed before evaluation")
    warmup = warmup.iloc[:available_warmup_rows]
    parents = select_parents(warmup, model["parent_count"])
    has_parent = parents >= 0
    parent_columns = np.maximum(parents, 0)

    size = len(parents)
    level = np.zeros(size)
    slope = np.zeros(size)
    level_variance = np.full(size, model["prior_level_variance"])
    slope_variance = model["prior_parent_variance"] * has_parent
    noise_scale = np.full(size, model["prior_noise_scale"])
    degrees = model["prior_degrees_of_freedom"]
    first_signal_row = len(warmup) - 1
    scores = np.empty((len(returns) - first_signal_row, size))

    for row, observed in enumerate(returns.to_numpy()):
        parent_return = observed[parent_columns] * has_parent
        parent_term = slope_variance * parent_return**2
        forecast_scale = noise_scale + level_variance + parent_term
        error = observed - level - slope * parent_return
        level += level_variance * error / forecast_scale
        slope += slope_variance * parent_return * error / forecast_scale
        scale_update = (degrees + error**2 / forecast_scale) / (degrees + 1.0)

        # Evolve the two posterior diagonal blocks as in the paper's Eq. (11).
        slope_variance *= (
            scale_update * (noise_scale + level_variance)
            / (forecast_scale * model["parent_discount"])
        )
        level_variance *= (
            scale_update * (noise_scale + parent_term)
            / (forecast_scale * model["level_discount"])
        )
        noise_scale *= scale_update
        degrees = (degrees + 1.0) * model["variance_discount"]

        if row >= first_signal_row:
            variance_multiplier = degrees / (degrees - 2.0)
            predictive_mean = level.copy()
            predictive_variance = variance_multiplier * (noise_scale + level_variance)
            for node in np.flatnonzero(has_parent):
                parent = parents[node]
                parent_mean = predictive_mean[parent]
                parent_variance = predictive_variance[parent]
                predictive_mean[node] += slope[node] * parent_mean
                predictive_variance[node] += (
                    slope[node] ** 2 * parent_variance
                    + variance_multiplier * slope_variance[node]
                    * (parent_variance + parent_mean**2)
                )
            scores[row - first_signal_row] = predictive_mean / np.sqrt(predictive_variance)

    if not np.isfinite(scores).all():
        raise ValueError("Non-finite forecast scores")
    return pd.DataFrame(scores, index=returns.index[first_signal_row:], columns=closes.columns), parents


def monthly_targets(scores, sessions, first, universe, execution):
    dates = sessions.to_series()
    months = dates.dt.to_period("M")
    evaluation_dates = dates.loc[first:]
    month_start = months.ne(months.shift()).loc[first:]
    month_start.iloc[0] = True
    rebalance_dates = evaluation_dates.index[month_start]
    signal_dates = dates.shift(execution["signal_lag_sessions"]).loc[rebalance_dates]
    available_scores = scores.reindex(signal_dates).loc[:, universe]
    if not np.isfinite(available_scores.to_numpy()).all():
        raise ValueError("A rebalance is missing lagged forecast scores")
    top_n = execution["top_n"]
    ranks = np.argsort(-available_scores.to_numpy(), axis=1, kind="stable")[:, :top_n]
    weights = np.zeros(available_scores.shape)
    np.put_along_axis(weights, ranks, 1.0 / top_n, axis=1)
    return pd.DataFrame(weights, index=rebalance_dates, columns=universe)


def rebalance_at_open(positions, cash, opening_prices, weights, commission, slippage):
    opening_value = float(cash + positions @ opening_prices)
    target_positions = opening_value * weights / opening_prices
    desired_value = (target_positions - positions) * opening_prices
    desired_value[np.abs(desired_value) < 1e-12 * opening_value] = 0.0

    sold = np.maximum(-desired_value, 0.0)
    available_cash = cash + sold.sum() * (1.0 - slippage) * (1.0 - commission)
    buy_factor = (1.0 + slippage) * (1.0 + commission)
    requested = np.maximum(desired_value, 0.0)
    requested_payment = float(requested.sum() * buy_factor)
    paid = min(requested_payment, available_cash)
    bought = requested * (paid / requested_payment) if requested_payment else requested

    positions = np.where(sold > 0, target_positions, positions)
    positions += bought / opening_prices
    cash = available_cash - paid
    turnover = float((sold.sum() + bought.sum()) / opening_value)
    n_trades = np.count_nonzero(sold) + np.count_nonzero(bought)
    return positions, cash, turnover, n_trades


def simulate(opens, closes, targets, execution):
    positions = np.zeros(opens.shape[1])
    cash = execution["initial_cash"]
    previous_value = cash
    commission = execution["cost_bps"] / 1e4
    slippage = execution["slippage_bps"] / 1e4
    rows = []
    for day, opening_prices, closing_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover = 0.0
        n_trades = 0
        if day in targets.index:
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, opening_prices, targets.loc[day].to_numpy(), commission, slippage,
            )
        value = float(cash + positions @ closing_prices)
        if cash < 0 or (positions < 0).any() or not np.isfinite(value) or value <= 0:
            raise ValueError(f"Invalid simulation state on {day.date()}")
        rows.append((value / previous_value - 1.0, value, cash, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(
        rows, index=opens.index, columns=["return", "value", "cash", "turnover", "n_trades"],
    )


def run_variant(opens, closes, first, universe, model, execution):
    scores, parents = graphical_scores(closes, first, execution["signal_lag_sessions"], model)
    targets = monthly_targets(scores, opens.index, first, universe, execution)
    daily_results = simulate(opens.loc[first:, universe], closes.loc[first:, universe], targets, execution)
    return scores, parents, targets, daily_results


def annualized_sharpe(returns):
    deviation = returns.std(ddof=1)
    if not np.isfinite(deviation) or deviation == 0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / deviation)


def period_metrics(daily_results, reference_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A metrics period needs at least two trading sessions")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(returns - reference_returns.loc[returns.index]),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def summarize_periods(daily_results, reference_returns, is_end):
    is_mask = daily_results.index <= is_end
    return {
        "is": period_metrics(daily_results.loc[is_mask], reference_returns),
        "oos": period_metrics(daily_results.loc[~is_mask], reference_returns),
        "full": period_metrics(daily_results, reference_returns),
    }


def audit_lookahead(opens, closes, first, is_end, universe, model, execution, official):
    scores, parents, targets, daily_results = official
    prefix = run_variant(opens.loc[:is_end], closes.loc[:is_end], first, universe, model, execution)
    pd.testing.assert_frame_equal(scores.loc[:is_end], prefix[0])
    np.testing.assert_array_equal(parents, prefix[1])
    pd.testing.assert_frame_equal(targets.loc[:is_end], prefix[2])
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], prefix[3])

    fill_day = targets.index[0]
    altered_closes = closes.loc[:fill_day].copy()
    altered_closes.loc[fill_day, universe] *= np.linspace(1.1, 1.8, len(universe))
    _, _, altered_targets, altered_results = run_variant(
        opens.loc[:fill_day], altered_closes, first, universe, model, execution,
    )
    pd.testing.assert_frame_equal(targets.iloc[:1], altered_targets)
    fill_fields = ["cash", "turnover", "n_trades"]
    pd.testing.assert_series_equal(
        daily_results.loc[fill_day, fill_fields], altered_results.loc[fill_day, fill_fields],
    )
    if altered_results.loc[fill_day, "value"] <= daily_results.loc[fill_day, "value"]:
        raise AssertionError("Fill-day close test did not change the valuation")

    multipliers = np.linspace(0.5, 2.0, closes.shape[1])
    scaled = run_variant(
        opens.loc[:is_end] * multipliers, closes.loc[:is_end] * multipliers,
        first, universe, model, execution,
    )
    pd.testing.assert_frame_equal(prefix[0], scaled[0], rtol=1e-9, atol=1e-10)
    pd.testing.assert_frame_equal(prefix[2], scaled[2])
    pd.testing.assert_frame_equal(prefix[3], scaled[3], rtol=1e-9, atol=1e-8)
    print("LOOK_AHEAD_CHECK: daily bar availability, lagged close signals, open fills, "
          "adjustment scale invariance and matching IS prefix replay")


def validate_parameters(model, execution, universe):
    if model["parent_count"] not in (0, 1):
        raise ValueError("The graph supports zero or one parent per sector")
    if not all(0 < model[key] <= 1 for key in ("level_discount", "parent_discount")):
        raise ValueError("State discount factors must be in (0, 1]")
    beta = model["variance_discount"]
    if not 2 / 3 < beta <= 1 or beta * (model["prior_degrees_of_freedom"] + 1) <= 2:
        raise ValueError("The volatility prior must have a finite predictive variance")
    if not all(model[key] > 0 for key in ("prior_level_variance", "prior_parent_variance", "prior_noise_scale")):
        raise ValueError("Positive prior variances and a positive noise scale are required")
    if execution["signal_lag_sessions"] < 1 or not 1 <= execution["top_n"] <= len(universe):
        raise ValueError("Execution needs a positive session lag and a valid selection count")
    if execution["initial_cash"] <= 0 or not all(0 <= execution[key] < 1e4 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Execution needs positive starting cash and nonnegative friction below 100%")


def print_json(label, value):
    print(label, json.dumps(value, ensure_ascii=False, allow_nan=False))


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    start, first, is_end, end = [
        pd.Timestamp(dates[key]) for key in ("warmup_start", "evaluation_start", "is_end", "end")
    ]
    if not start < first < is_end < end:
        raise ValueError("Expected warmup start < evaluation start < IS end < end")
    universe = config["universe"]
    benchmark = config["benchmark"]
    reference = config["excess_reference"]
    graph_symbols = [benchmark, *universe]
    symbols = [*graph_symbols, reference]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Graph nodes and the excess reference must be distinct")
    model = config["model"]
    execution = config["execution"]
    validate_parameters(model, execution, universe)

    table, fetched_at = fetch_market_snapshot(
        symbols, str(start.date()), str((end + pd.Timedelta(days=1)).date()),
    )
    all_opens, all_closes = prepare_prices(table, symbols, start, end)
    opens, closes = all_opens.loc[:, graph_symbols], all_closes.loc[:, graph_symbols]
    reference_returns = all_closes[reference].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC, adjusted open fills")

    print("ROBUSTNESS (IS ONLY)")
    trials = 0
    for variant in config["robustness"]:
        variant_model = model | variant.get("model", {})
        variant_execution = execution | variant.get("execution", {})
        validate_parameters(variant_model, variant_execution, universe)
        _, _, _, variant_results = run_variant(
            opens.loc[:is_end], closes.loc[:is_end], first, universe, variant_model, variant_execution,
        )
        trials += 1
        print_json(variant["name"], period_metrics(variant_results, reference_returns.loc[:is_end]))

    official = run_variant(opens, closes, first, universe, model, execution)
    trials += 1
    _, parents, _, daily_results = official
    audit_lookahead(opens, closes, first, is_end, universe, model, execution, official)
    summaries = summarize_periods(daily_results, reference_returns, is_end)
    if any(summaries[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise ValueError("The official specification must execute trades in both evaluation periods")

    sessions = daily_results.index
    benchmark_target = pd.DataFrame(1.0, index=sessions[:1], columns=[benchmark])
    benchmark_results = simulate(
        opens.loc[sessions, [benchmark]], closes.loc[sessions, [benchmark]], benchmark_target, execution,
    )
    benchmark_summaries = summarize_periods(benchmark_results, reference_returns, is_end)
    print_json("GRAPH_PARENTS:", {
        graph_symbols[node]: graph_symbols[parent] for node, parent in enumerate(parents) if parent >= 0
    })
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测｜确有交易｜待审")
    for period in ("is", "oos", "full"):
        print_json(f"{period.upper()}:", summaries[period])
        print_json(f"BENCHMARK_{period.upper()} ({benchmark}):", benchmark_summaries[period])
    print_json("RESULTS_JSON:", {
        "strategy": config["strategy"],
        "data_range": f"{sessions[0].date()} to {sessions[-1].date()}",
        **summaries,
        "benchmark": benchmark_summaries["full"],
    })


if __name__ == "__main__":
    main()

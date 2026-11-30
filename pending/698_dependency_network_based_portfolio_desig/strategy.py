"""Monthly dependency-network portfolio with inverse historical VaR sizing.

Paper: Zihan Lin, Haojie Liu, and Randall R. Rojas (2025).
https://arxiv.org/abs/2507.20039
Reference implementations consulted for methods, with independent code here:
https://github.com/zstoi/PyConnectedness/blob/main/src/pyconnectedness/connectedness/decomposition.py (GPL-3.0-or-later)
https://github.com/zstoi/PyConnectedness/blob/main/examples/replicate_dy2012.ipynb (GPL-3.0-or-later)
https://pypi.org/project/pyconnectedness/ (GPL-3.0-or-later)
https://github.com/bball2591/graph_portfolio_optimizer/blob/main/src/backtester.py (no license identified)
https://github.com/bball2591/graph_portfolio_optimizer/blob/main/notebook/build_notebook.py (no license identified)
Generalized FEVD convention: https://www.econstor.eu/bitstream/10419/45422/1/638343968.pdf
Corporate-action price convention: https://help.yahoo.com/kb/SLN28256.html
"""

import gzip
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
import yfinance as yf
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import minimum_spanning_tree


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_FIELDS = ("Open", "Close", "Dividends")
SESSIONS_PER_YEAR = 252


def validate_prices(raw, symbols, start, end):
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, symbols])
    raw = raw.reindex(columns=columns)
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance sessions must be unique and increasing")
    if raw.empty or raw.index[0] > start + pd.Timedelta(days=7) or raw.index[-1] != end:
        raise ValueError(f"Yahoo Finance history does not cover {start.date()} to {end.date()}")
    quotes = raw.loc[:, ["Open", "Close"]]
    nonpositive_quotes = (quotes <= 0.0).reindex(columns=columns, fill_value=False)
    bad = ~np.isfinite(raw) | nonpositive_quotes
    if bad.to_numpy().any():
        missing = sorted(set(raw.columns[bad.any()].get_level_values(1)))
        raise ValueError(f"Missing or unusable Yahoo Finance observations for {', '.join(missing)}")
    return raw


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    cache_key = json.dumps(["yahoo-daily-ohlc-cash-actions-v1", symbols, str(start), str(end)])
    cache_file = CACHE / f"yahoo_{hashlib.sha256(cache_key.encode()).hexdigest()[:16]}.csv.gz"
    if cache_file.is_file():
        try:
            with gzip.open(cache_file, "rt", encoding="utf-8") as source:
                fetched_at = source.readline().strip()
                datetime.fromisoformat(fetched_at)
                raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
            return validate_prices(raw, symbols, start, end), fetched_at
        except (OSError, ValueError) as exc:
            print(f"Refreshing unusable price cache ({exc})", file=sys.stderr)

    with TemporaryDirectory(dir=CACHE) as temp_dir:
        yf.set_tz_cache_location(str(Path(temp_dir) / "yf"))
        for attempt in range(3):
            raw = yf.download(
                symbols, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, repair=False, actions=True,
                progress=False, threads=4, timeout=10,
            )
            if "Capital Gains" in raw.columns.get_level_values(0) and "Dividends" in raw.columns.get_level_values(0):
                distributions = raw["Dividends"].add(raw["Capital Gains"], fill_value=0.0)
                raw.loc[:, "Dividends"] = distributions[raw["Dividends"].columns].to_numpy()
            try:
                raw = validate_prices(raw, symbols, start, end)
                break
            except ValueError as exc:
                if attempt == 2:
                    raise
                print(f"Retrying incomplete Yahoo Finance download ({exc})", file=sys.stderr)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temp_file = Path(temp_dir) / cache_file.name
        with gzip.open(temp_file, "wt", encoding="utf-8") as destination:
            destination.write(fetched_at + "\n")
            raw.to_csv(destination)
        temp_file.replace(cache_file)
    return raw, fetched_at


def total_return_prices(raw):
    """Forward-adjust both prices using information available at the open."""
    opening, closing = raw["Open"], raw["Close"]
    # Yahoo already expresses both the OHLC and the distribution on a split-adjusted basis.
    ex_day_base = 1.0 - raw["Dividends"].iloc[1:] / closing.iloc[:-1].to_numpy()
    if (ex_day_base <= 0.0).to_numpy().any():
        raise ValueError("Cash distribution is at least as large as its prior close")
    adjustment = (1.0 / ex_day_base).cumprod()
    adjustment = adjustment.reindex(closing.index, fill_value=1.0)
    return opening * adjustment, closing * adjustment


def gfevd_costs(window, horizon):
    """Fit bivariate VAR(1) models with intercepts and build symmetric edge costs."""
    n_symbols = window.shape[1]
    left, right = np.triu_indices(n_symbols, k=1)
    pairs = window[:, np.column_stack((left, right))].transpose(1, 0, 2)
    lagged, observed = pairs[:, :-1], pairs[:, 1:]
    lagged = lagged - lagged.mean(axis=1, keepdims=True)
    observed = observed - observed.mean(axis=1, keepdims=True)
    lagged_t = lagged.swapaxes(-1, -2)
    coefficients = np.linalg.solve(lagged_t @ lagged, lagged_t @ observed)
    residuals = observed - lagged @ coefficients
    covariance = residuals.swapaxes(-1, -2) @ residuals / (window.shape[0] - 4)
    shock_scale = np.sqrt(np.diagonal(covariance, axis1=1, axis2=2))
    if (shock_scale <= 0.0).any():
        raise ValueError("A bivariate VAR has zero residual variance")

    # The forecast-variance denominator cancels when generalized FEVD rows are normalized.
    transitions = coefficients.swapaxes(-1, -2)
    impulses = covariance / shock_scale[:, None, :]
    impact = np.zeros_like(impulses)
    for _ in range(horizon):
        impact += np.square(impulses)
        impulses = transitions @ impulses
    shares = impact / impact.sum(axis=2, keepdims=True)

    costs = np.zeros((n_symbols, n_symbols))
    pair_cost = 1.0 - np.maximum(shares[:, 0, 1], shares[:, 1, 0])
    costs[left, right] = costs[right, left] = pair_cost
    return costs


def network_weights(window, model):
    if model["network"] == "gfevd":
        costs = gfevd_costs(window, model["fevd_horizon"])
    elif model["network"] == "correlation":
        costs = 1.0 - np.abs(np.corrcoef(window, rowvar=False))
    else:
        raise ValueError(f"Unrecognized network {model['network']!r}")

    # A zero sparse-matrix entry represents an absent edge.
    costs = np.maximum(costs, np.finfo(float).eps)
    np.fill_diagonal(costs, 0.0)
    tree = minimum_spanning_tree(csr_matrix(costs)).tocoo()
    n_symbols = window.shape[1]
    if tree.nnz != n_symbols - 1:
        raise ValueError("The dependency network did not produce a spanning tree")
    endpoints = np.r_[tree.row, tree.col]
    degree = np.bincount(endpoints, minlength=n_symbols)
    strength = np.bincount(endpoints, weights=np.tile(1.0 - tree.data, 2), minlength=n_symbols)
    # Columns are alphabetical, which provides a deterministic final tiebreak.
    selected = np.lexsort((np.arange(n_symbols), -strength, -degree))[:model["selected_count"]]
    losses = -np.quantile(window[:, selected], model["var_tail_probability"], axis=0)
    inverse_var = 1.0 / np.maximum(losses, model["var_floor"])
    weights = np.zeros(n_symbols)
    weights[selected] = inverse_var / inverse_var.sum()
    return weights


def monthly_targets(returns, dates, model, lag):
    months = returns.index.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    lookback = model["lookback"]
    for first_session in first_sessions:
        fill_idx = first_session + lag - 1
        if fill_idx >= len(returns):
            break
        fill_date = returns.index[fill_idx]
        if not dates["start"] <= fill_date <= dates["end"]:
            continue
        signal_idx = fill_idx - lag
        signal_date = returns.index[signal_idx]
        if signal_idx < lookback or not dates["universe_available"] < signal_date < fill_date:
            raise ValueError(f"Insufficient as-of history for {fill_date.date()}")
        window = returns.iloc[signal_idx - lookback + 1:signal_idx + 1].to_numpy()
        targets[fill_date] = network_weights(window, model)
    return targets


def rebalance(cash, positions, weights, prices_open, friction):
    current = positions * prices_open
    opening_value = cash + current.sum()
    difference = weights * opening_value - current
    sells = np.maximum(-difference, 0.0)
    cash += sells.sum() * (1.0 - friction)

    buys = np.maximum(difference, 0.0)
    requested_cash = buys.sum() * (1.0 + friction)
    if requested_cash > cash:
        buys *= cash / requested_cash
    cash -= buys.sum() * (1.0 + friction)
    if cash < -1e-12 * opening_value:
        raise ValueError("Rebalance would spend more than the available cash")

    executed = sells + buys
    positions = (current - sells + buys) / prices_open
    return max(cash, 0.0), positions, executed.sum() / opening_value, np.count_nonzero(executed > opening_value * 1e-12)


def simulate(opening, closing, targets, friction):
    positions = np.zeros(opening.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for session, prices_open, prices_close in zip(opening.index, opening.to_numpy(), closing.to_numpy(), strict=True):
        turnover = trades = 0
        if session in targets:
            cash, positions, turnover, trades = rebalance(cash, positions, targets[session], prices_open, friction)
        closing_value = cash + positions @ prices_close
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(daily_results, index=opening.index, columns=["daily_return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    daily = daily_results["daily_return"].to_numpy()
    excess = daily - risk_free.loc[daily_results.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1.0 + daily)]
    vol, excess_vol = daily.std(ddof=1), excess.std(ddof=1)
    annual_root = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(vol * annual_root),
        "sharpe": float(daily.mean() / vol * annual_root) if vol > 0.0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_root) if excess_vol > 0.0 else None,
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1.0)),
        "total_return": float(values[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    inside = daily_results.loc[:is_end]
    outside = daily_results.loc[daily_results.index > is_end]
    if min(len(inside), len(outside)) < 2:
        raise ValueError("Both evaluation periods require at least two sessions")
    return {"is": metrics(inside, risk_free), "oos": metrics(outside, risk_free), "full": metrics(daily_results, risk_free)}


def validate_config(config, symbols, dates):
    model, execution = config["model"], config["execution"]
    if len(set(symbols)) != len(symbols) or not 1 <= model["selected_count"] < len(config["universe"]):
        raise ValueError("Use distinct tickers and select fewer stocks than the universe contains")
    if not dates["data_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("The warm-up, IS and OOS dates must be successive")
    if execution["rebalance"] != "monthly" or execution["signal_lag_sessions"] < 1:
        raise ValueError("The strategy requires monthly rebalancing and at least one session of lag")
    if not 0.0 < model["var_tail_probability"] < 0.5 or model["var_floor"] <= 0.0:
        raise ValueError("Historical VaR requires a lower-tail probability and positive floor")
    if min(model["lookback"], *config["robustness"]["lookbacks"]) < 10:
        raise ValueError("The VAR lookback must be at least ten sessions")
    if min(model["fevd_horizon"], *config["robustness"]["fevd_horizons"]) < 1:
        raise ValueError("The FEVD horizon must be positive")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0.0 or config["robustness"]["cost_multiplier"] < 1.0:
        raise ValueError("Costs and slippage must be nonnegative and the stress multiplier at least one")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(day) for name, day in config["dates"].items()}
    model, execution, robustness = (config[name] for name in ("model", "execution", "robustness"))
    universe = sorted(config["universe"])
    benchmark, risk_free_ticker = config["benchmark"], config["risk_free"]
    validate_config(config, [*universe, benchmark, risk_free_ticker], dates)
    lag = execution["signal_lag_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    higher_friction = friction * robustness["cost_multiplier"]
    if higher_friction >= 1.0:
        raise ValueError("Combined cost and slippage must be less than 100% per side")

    raw, fetched_at = load_prices([*universe, benchmark, risk_free_ticker], dates["data_start"], dates["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; forward total-return adjustment using prior close and cash distributions on the ex-date")
    opening, closing = total_return_prices(raw)
    stock_returns = closing[universe].pct_change(fill_method=None)
    eval_open = opening.loc[dates["start"]:dates["end"]]
    eval_close = closing.loc[eval_open.index]
    first_day, last_day = eval_open.index[[0, -1]]
    risk_free = closing[risk_free_ticker].pct_change(fill_method=None).loc[eval_open.index].copy()
    risk_free.iloc[0] = eval_close[risk_free_ticker].iloc[0] / eval_open[risk_free_ticker].iloc[0] - 1.0

    is_end = dates["is_end"]
    is_dates = {**dates, "end": is_end}
    is_returns = stock_returns.loc[:is_end]
    is_open, is_close = eval_open[universe].loc[:is_end], eval_close[universe].loc[:is_end]
    variants = [
        *((f"lookback_{value}", {**model, "lookback": value}, friction) for value in robustness["lookbacks"]),
        *((f"fevd_horizon_{value}", {**model, "fevd_horizon": value}, friction) for value in robustness["fevd_horizons"]),
        (robustness["alternative_network"], {**model, "network": robustness["alternative_network"]}, friction),
        (f"cost_and_slippage_x{robustness['cost_multiplier']}", model, higher_friction),
    ]
    print("ROBUSTNESS: fixed alternatives, IS only")
    trials = 0
    for label, variant, variant_friction in variants:
        targets = monthly_targets(is_returns, is_dates, variant, lag)
        daily_results = simulate(is_open, is_close, targets, variant_friction)
        print(f"  {label} {json.dumps(metrics(daily_results, risk_free), allow_nan=False)}")
        trials += 1

    targets = monthly_targets(stock_returns, dates, model, lag)
    daily_results = simulate(eval_open[universe], eval_close[universe], targets, friction)
    benchmark_results = simulate(eval_open[[benchmark]], eval_close[[benchmark]], {first_day: np.ones(1)}, friction)
    trials += 1
    summary = period_metrics(daily_results, risk_free, is_end)
    benchmark_summary = period_metrics(benchmark_results, risk_free, is_end)
    if min(summary["is"]["n_trades"], summary["oos"]["n_trades"]) <= 0:
        raise ValueError("The default strategy must execute trades in both periods")

    for period, values in summary.items():
        print(f"{period.upper()} {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {period.upper()} {json.dumps(benchmark_summary[period], allow_nan=False)}")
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

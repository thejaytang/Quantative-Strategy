"""Doubly Robust Mean-CVaR Portfolio, Nakagawa, Abe and Kuroki (2023).

Paper: https://arxiv.org/abs/2309.11693
PyPortfolioOpt EfficientCVaR (MIT), single-tail return-constrained CVaR:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Riskfolio-Lib Portfolio (BSD-3-Clause), ellipsoidal worst-case mean:
https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html#Portfolio.wc_optimization
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
Independent implementation of the paper's combined objective with SciPy.
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csc_matrix, eye, hstack, vstack
from scipy.stats import chi2
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust total-return Open and Close"
LP_OPTIONS = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}
CUT_TOLERANCE = 1e-7


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    query = f"yfinance-auto-adjust-v1|{','.join(symbols)}|{start.date()}|{end.date()}"
    key = hashlib.sha256(query.encode()).hexdigest()[:16]
    cache = cache_dir / f"prices_{key}.csv"
    columns = pd.MultiIndex.from_product([symbols, ["Open", "Close"]], names=["Ticker", "Price"])

    if cache.exists():
        with cache.open(encoding="utf-8") as handle:
            fetched_at = handle.readline().strip().removeprefix("# ")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(handle, header=[0, 1], index_col=0)
    else:
        with TemporaryDirectory(dir=cache_dir, prefix="yf_") as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            prices = yf.download(
                symbols, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                auto_adjust=True, group_by="ticker", ignore_tz=True, progress=False,
                keepna=True, timeout=15,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    prices = prices.reindex(columns=columns)
    dates = prices.index = pd.DatetimeIndex(prices.index)
    if prices.empty or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Daily history is empty, duplicated or unordered")
    if not (start <= dates[0] <= start + pd.Timedelta(days=4)
            and end - pd.Timedelta(days=4) <= dates[-1] <= end):
        raise ValueError(f"Incomplete requested history: {dates[0].date()} through {dates[-1].date()}")
    values = prices.to_numpy(dtype=float)
    invalid = ~np.isfinite(values) | (values <= 0)
    if invalid.any():
        row, col = np.argwhere(invalid)[0]
        raise ValueError(f"Missing or nonpositive {columns[col]} on {dates[row].date()}")

    if not cache.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as handle:
            temporary = Path(handle.name)
            try:
                handle.write(f"# {fetched_at}\n")
                prices.to_csv(handle, float_format="%.17g", date_format="%Y-%m-%d")
                handle.close()
                temporary.replace(cache)
            finally:
                temporary.unlink(missing_ok=True)
    return prices, fetched_at


def minimum_tail_losses(losses, tail_sizes, mean_pct):
    """Solve each reference CVaR with the same nominal mean floor as the joint problem."""
    observations, assets = losses.shape
    scenario_rows = hstack([
        csc_matrix(losses), csc_matrix(-np.ones((observations, 1))), -eye(observations, format="csc"),
    ], format="csc")
    mean_row = csc_matrix(np.r_[-mean_pct, np.zeros(observations + 1)][None, :])
    constraints = vstack([mean_row, scenario_rows], format="csc")
    budget = np.r_[np.ones(assets), np.zeros(observations + 1)][None, :]
    limits = [(0, 1)] * assets + [(None, None)] + [(0, None)] * observations
    right_side = np.r_[-mean_pct.mean(), np.zeros(observations)]

    minima = []
    for size in tail_sizes:
        objective = np.r_[np.zeros(assets), 1, np.full(observations, 1 / size)]
        result = linprog(objective, A_ub=constraints, b_ub=right_side, A_eq=budget, b_eq=[1],
                         bounds=limits, method="highs", options=LP_OPTIONS)
        if not result.success:
            raise RuntimeError(f"Reference CVaR solve failed: {result.message}")
        minima.append(result.fun)
    return np.array(minima)


def robust_weights(losses, tail_sizes, minima, mean_pct, mean_covariance, radius):
    """Support the empirical tails and the mean ellipsoid with linear cuts."""
    assets = losses.shape[1]
    # Absolute CVaR near zero uses a one-basis-point floor in daily loss units.
    scales = np.maximum(np.abs(minima), 0.01)
    mean_decimal = mean_pct / 100
    objective = np.r_[-mean_decimal, 1, 1]
    budget = np.r_[np.ones(assets), 0, 0][None, :]
    constraints = [np.r_[-mean_pct, 0, 0]]
    right_side = [-mean_pct.mean()]
    bounds = [(0, 1)] * assets + [(0, None), (0, None)]
    weights = np.full(assets, 1 / assets)
    deviation, uncertainty = -1.0, -1.0

    for _ in range(150):
        worst_scenarios = losses[np.argsort(-(losses @ weights), kind="stable")]
        added_cut = False
        for size, minimum, scale in zip(tail_sizes, minima, scales, strict=True):
            whole = min(int(size), len(worst_scenarios) - 1)
            # The boundary scenario carries only its fractional tail probability.
            direction = (worst_scenarios[:whole].sum(axis=0)
                         + (size - whole) * worst_scenarios[whole]) / size
            if (direction @ weights - minimum) / scale > deviation + CUT_TOLERANCE:
                constraints.append(np.r_[direction / scale, -1, 0])
                right_side.append(minimum / scale)
                added_cut = True

        cov_times_weights = mean_covariance @ weights
        standard_error = np.sqrt(max(0.0, weights @ cov_times_weights))
        if radius * standard_error > uncertainty + CUT_TOLERANCE and standard_error > 0:
            direction = radius * cov_times_weights / standard_error
            constraints.append(np.r_[direction, 0, -1])
            right_side.append(0.0)
            added_cut = True

        if not added_cut:
            # The LP is a lower bound. Actual tail and norm violations bound its objective gap.
            return weights

        result = linprog(objective, A_ub=constraints, b_ub=right_side, A_eq=budget, b_eq=[1],
                         bounds=bounds, method="highs", options=LP_OPTIONS)
        if not result.success:
            raise RuntimeError(f"Doubly robust solve failed: {result.message}")
        weights = np.maximum(result.x[:assets], 0)
        weights /= weights.sum()
        deviation, uncertainty = result.x[-2:]

    raise RuntimeError("Doubly robust optimization exceeded its cut limit")


def build_targets(closes, begin, end, lookback, lag, tail_confidences, mean_confidences, initial):
    """Schedule opens using the calendar and compute each target from trailing closes."""
    close_values = closes.iloc[:end].to_numpy()
    returns = close_values[1:] / close_values[:-1] - 1
    months = closes.index[:end].to_period("M")
    fills = np.flatnonzero(np.r_[False, months[1:] != months[:-1]])
    fills = fills[fills >= begin]
    if initial and (not len(fills) or fills[0] != begin):
        fills = np.r_[begin, fills]
    # An empirical tail smaller than one scenario has the same CVaR as the maximum loss.
    tail_sizes = np.maximum(lookback * (1 - tail_confidences), 1)
    radii = np.sqrt(chi2.ppf(mean_confidences, df=closes.shape[1]))
    targets = {confidence: {} for confidence in mean_confidences}

    for fill in fills:
        signal_idx = fill - lag
        if signal_idx < lookback or closes.index[signal_idx] >= closes.index[fill]:
            raise ValueError(f"Insufficient lagged history for {closes.index[fill].date()}")
        # returns[j] ends at closes.index[j + 1]. The slice ends on signal_idx.
        window = returns[signal_idx - lookback:signal_idx]
        losses = -100 * window
        mean_pct = -losses.mean(axis=0)
        covariance = np.cov(window, rowvar=False, ddof=1) / lookback
        minima = minimum_tail_losses(losses, tail_sizes, mean_pct)
        for confidence, radius in zip(mean_confidences, radii, strict=True):
            targets[confidence][fill] = robust_weights(losses, tail_sizes, minima, mean_pct, covariance, radius)
    return targets


def fill_open(open_values, cash, weights, friction):
    """Size from opening marks and fund gross buy and sell costs from the same capital."""
    available = open_values.sum() + cash
    lower, upper = 0.0, available
    for _ in range(54):
        midpoint = (lower + upper) / 2
        proposed = weights * midpoint
        required = proposed.sum() + friction * np.abs(proposed - open_values).sum()
        if required <= available:
            lower = midpoint
        else:
            upper = midpoint

    positions = weights * lower
    changes = np.abs(positions - open_values)
    gross = changes.sum()
    remaining = available - (positions.sum() + friction * gross)
    if remaining < 0 or (positions < 0).any():
        raise RuntimeError("Opening fill would exceed available capital")
    turnover = gross / (2 * available)
    trades = np.count_nonzero(changes > available * 1e-10)
    return positions, remaining, turnover, trades


def simulate(opens, closes, targets, start, stop, friction):
    """Carry old positions to the open, trade, then mark the new positions at the close."""
    open_prices, close_prices = opens.to_numpy(), closes.to_numpy()
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for i in range(start, stop):
        open_values = positions * (open_prices[i] / close_prices[i - 1])
        turnover, trades = 0.0, 0
        if i in targets:
            open_values, cash, turnover, trades = fill_open(open_values, cash, targets[i], friction)
        # An opening position value divided by its open is the implied fractional quantity.
        positions = open_values * (close_prices[i] / open_prices[i])
        value = positions.sum() + cash
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=closes.index[start:stop], columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualization = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(growth[-1] ** annualization - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualization),
        "n_trades": int(daily_results["trades"].sum()),
    }


def validate_config(config):
    universe, dates = config["universe"], config["dates"]
    model, execution, checks = (config[key] for key in ("model", "execution", "robustness"))
    start_dates = [pd.Timestamp(dates[key]) for key in ("data_start", "start", "is_end", "end")]
    history_start, start, split, end = start_dates
    if not history_start < start < split < end:
        raise ValueError("Expected data_start < start < is_end < end")
    if len(universe) < 2 or len(set(universe)) != len(universe) or config["risk_free_reference"] in universe:
        raise ValueError("Use at least two distinct allocation symbols and a separate risk-free reference")
    if config["benchmark"] != "equal_weight_monthly":
        raise ValueError("The supported benchmark is equal_weight_monthly")
    if type(execution["lag_sessions"]) is not int or execution["lag_sessions"] < 1:
        raise ValueError("Signal lag must be at least one session")
    if type(model["lookback_sessions"]) is not int or model["lookback_sessions"] < 2:
        raise ValueError("Lookback must be at least two sessions")
    tails = model["tail_confidences"]
    if len(set(tails)) < 2 or len(set(tails)) != len(tails) or not all(0 < level < 1 for level in tails):
        raise ValueError("Set at least two distinct CVaR confidence levels in (0, 1)")
    means = [model["mean_confidence"], *checks["mean_confidences"]]
    if len(set(means)) != len(means) or not all(0 < level < 1 for level in means):
        raise ValueError("Use distinct mean confidence levels in (0, 1)")
    rates = [execution["cost_bps"], execution["slippage_bps"]]
    friction = sum(rates) / 10_000
    if (not all(np.isfinite(rate) and rate >= 0 for rate in rates)
            or not 1 < checks["friction_multiplier"]
            or friction * checks["friction_multiplier"] >= 1):
        raise ValueError("Check execution friction and stress multiplier")
    return start_dates, np.array(tails), means, friction


def run():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates, tail_confidences, mean_confidences, friction = validate_config(config)
    history_start, start_date, split_date, end = dates
    universe = config["universe"]
    reference = config["risk_free_reference"]
    model, execution, checks = (config[key] for key in ("model", "execution", "robustness"))
    default_confidence = mean_confidences[0]
    prices, fetched_at = load_prices([*universe, reference], history_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    opens = prices.xs("Open", axis=1, level="Price")[universe]
    closes = prices.xs("Close", axis=1, level="Price")[universe]
    start = closes.index.searchsorted(start_date)
    split = closes.index.searchsorted(split_date, side="right")
    if not 1 <= start < split - 1 < len(closes) - 2:
        raise ValueError("IS and OOS both require at least two observations")

    risk_free = prices[(reference, "Close")].pct_change(fill_method=None)
    risk_free.iloc[start] = prices[(reference, "Close")].iloc[start] / prices[(reference, "Open")].iloc[start] - 1
    lookback, lag = model["lookback_sessions"], execution["lag_sessions"]
    is_targets = build_targets(closes, start, split, lookback, lag, tail_confidences, mean_confidences, initial=True)
    trials = 1
    print("ROBUSTNESS (IS only)", flush=True)
    for confidence in mean_confidences[1:]:
        daily = simulate(opens, closes, is_targets[confidence], start, split, friction)
        trials += 1
        print(f"  mean_confidence={confidence:.2f}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}")

    higher_friction = checks["friction_multiplier"]
    daily = simulate(opens, closes, is_targets[default_confidence], start, split, friction * higher_friction)
    trials += 1
    stress = json.dumps(metrics(daily, risk_free), allow_nan=False)
    print(f"  cost_bps={execution['cost_bps'] * higher_friction:g}, "
          f"slippage_bps={execution['slippage_bps'] * higher_friction:g}: {stress}", flush=True)

    oos_targets = build_targets(closes, split, len(closes), lookback, lag, tail_confidences,
                                [default_confidence], initial=False)
    official_targets = is_targets[default_confidence] | oos_targets[default_confidence]
    official = simulate(opens, closes, official_targets, start, len(closes), friction)
    equal_weights = np.full(len(universe), 1 / len(universe))
    benchmark = simulate(opens, closes, dict.fromkeys(official_targets, equal_weights), start, len(closes), friction)
    boundary = split - start
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        "is": metrics(official.iloc[:boundary], risk_free),
        "oos": metrics(official.iloc[boundary:], risk_free),
        "full": metrics(official, risk_free),
        "benchmark": dict(name=config["benchmark"], **metrics(benchmark, risk_free)),
    }
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("Official backtest requires fills in IS and OOS")
    print("LOOKAHEAD_SELF_CHECK signal_lag: trailing closes only, earlier than fill open")
    print("LOOKAHEAD_SELF_CHECK availability: prior-session prices for signals, BIL for ex-post metrics only")
    print("LOOKAHEAD_SELF_CHECK adjustment: price ratios cancel adjustment factors common to both endpoints")
    print("LOOKAHEAD_SELF_CHECK split: IS-only variants, fixed default carries positions into OOS")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"IS {official.index[0].date()} to {official.index[boundary - 1].date()}: {results['is']}")
    print(f"OOS {official.index[boundary].date()} to {official.index[-1].date()}: {results['oos']}")
    print(f"FULL: {results['full']}")
    print(f"BENCHMARK: {results['benchmark']}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_at_deadline(signum, frame):
    raise TimeoutError("Strategy run exceeded its 14-minute budget")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(840)
    try:
        run()
    finally:
        signal.alarm(0)

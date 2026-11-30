"""Sparse S&P 500 tracking with a finite T-Rex+DA+NN calibration.

Paper: FDR-Controlled Portfolio Optimization for Sparse Financial Index Tracking,
Jasin Machkour, Daniel P. Palomar, Michael Muma (2024).
https://arxiv.org/abs/2401.15139 and https://arxiv.org/html/2401.15139v2
License: arXiv perpetual, non-exclusive distribution license.

Open-source references, consulted without copying code or sample data:
TRexSelector R reference (GPL-3.0-or-later):
https://github.com/jasinmachkour/TRexSelector
https://raw.githubusercontent.com/jasinmachkour/TRexSelector/main/R/trex.R
TRexSelector Python port (GPL-3.0):
https://github.com/ArnauVilella/TRexSelector-python
https://raw.githubusercontent.com/ArnauVilella/TRexSelector-python/main/trexselector/trex.py
https://pypi.org/project/trexselector/0.6.14/
TRexSelector successors (GPL-3.0-or-later):
https://github.com/trexselector/TRexSelector
https://cran.r-project.org/package=TRexSelector
https://pypi.org/project/trexselector/1.0.0/
ALAIT-ETE reference (GPL-3.0): https://github.com/dppalomar/sparseIndexTracking
Sparse optimization tutorial (code license unspecified, read only):
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization

Data source: finance.yahoo.com via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


TRADING_DAYS = 252
TOLERANCE = 1e-12


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Return the downloaded daily table and its UTC fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_key = repr(("v1", tuple(sorted(symbols)), start, end)).encode()
    cache_file = cache_dir / f"yahoo_daily_{hashlib.sha256(request_key).hexdigest()[:16]}.csv"
    if not cache_file.exists():
        import yfinance as yf

        # Keep yfinance's transient cookie and timezone files inside this folder.
        with TemporaryDirectory(dir=cache_dir) as transient_cache:
            yf.set_tz_cache_location(transient_cache)
            raw = yf.download(
                symbols,
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                ignore_tz=True,
                threads=4,
                timeout=12,
                progress=False,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if raw.empty or set(symbols) - set(raw["Close"].dropna(axis=1, how="all").columns):
            raise RuntimeError("Yahoo Finance did not return daily bars for every requested ticker")
        # yfinance exposes the table rather than HTTP response bytes. Preserve every
        # field it returned, before calendar alignment or model transformations.
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
            pending_path = Path(pending.name)
            pending.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            pending.write(payload)
        pending_path.replace(cache_file)

    with cache_file.open("rb") as cached:
        prefix = "# fetched_at="
        metadata = cached.readline().decode("utf-8").strip()
        if not metadata.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_file}")
        fetched_at = metadata[len(prefix):]
        datetime.fromisoformat(fetched_at)
        return pd.read_csv(
            cached, header=[0, 1], index_col=0, parse_dates=True
        ), fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, symbols, benchmark):
    """Validate a complete, fixed-universe snapshot on the SPY session calendar."""
    sessions = raw["Close"][benchmark].dropna().index
    if not isinstance(sessions, pd.DatetimeIndex) or not sessions.is_monotonic_increasing:
        raise ValueError("Yahoo sessions must be in date order")
    if sessions.has_duplicates:
        raise ValueError("Yahoo session dates must be unique")

    prices = {}
    for field in ("Open", "Close", "Adj Close", "Dividends"):
        table = raw[field].loc[sessions, symbols]
        if not np.isfinite(table.to_numpy()).all():
            raise ValueError(f"The fixed universe has missing {field} on a benchmark session")
        prices[field] = table
    for field in ("Open", "Close", "Adj Close"):
        if (prices[field] <= 0.0).to_numpy().any():
            raise ValueError(f"Nonpositive {field} in the fixed universe")

    distributions = prices["Dividends"]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(
            index=sessions, columns=symbols
        ).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0.0).to_numpy().any():
        raise ValueError("Distributions must be finite and nonnegative")
    prices["distributions"] = distributions
    return prices


def dummy_occurrences(standardized, centered_target, model, seed):
    """Collect original predictors on orthogonal matching pursuit paths."""
    observations, assets = standardized.shape
    dummy_count = model["dummies_per_asset"] * assets
    stops = model["max_dummy_hits"]
    experiments = model["experiments"]
    if not 1 <= stops <= min(dummy_count, observations - assets - 1):
        raise ValueError("Dummy stops must fit the number of predictors and observations")
    counts = np.zeros((stops, assets))
    generator = np.random.default_rng(seed)
    for _ in range(experiments):
        dummies = generator.standard_normal((observations, dummy_count))
        dummies -= dummies.mean(axis=0)
        dummies /= np.linalg.norm(dummies, axis=0)
        predictors = np.column_stack((standardized, dummies))
        residual = centered_target.copy()
        basis = np.empty((observations, assets + stops))
        remaining = np.ones(predictors.shape[1], dtype=bool)
        active_assets = np.zeros(assets, dtype=bool)
        n_active = dummy_hits = 0
        while dummy_hits < stops:
            correlations = np.where(remaining, np.abs(predictors.T @ residual), -np.inf)
            entrant = int(np.argmax(correlations))
            if not remaining[entrant]:
                raise RuntimeError("Forward path exhausted its candidate predictors")
            remaining[entrant] = False
            active_basis = basis[:, :n_active]
            direction = predictors[:, entrant] - active_basis @ (active_basis.T @ predictors[:, entrant])
            norm = np.linalg.norm(direction)
            if norm <= TOLERANCE:
                continue
            direction /= norm
            basis[:, n_active] = direction
            n_active += 1
            residual -= (residual @ direction) * direction
            if entrant < assets:
                active_assets[entrant] = True
            else:
                counts[dummy_hits] += active_assets
                dummy_hits += 1
    return counts / experiments, dummy_count


def select_assets(asset_returns, target_returns, model, signal_date):
    centered = asset_returns - asset_returns.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    if np.any(norms <= TOLERANCE):
        raise ValueError(f"Constant tracking predictor at {signal_date.date()}")
    standardized = centered / norms
    centered_target = target_returns - target_returns.mean()
    seed = np.random.SeedSequence([model["seed"], signal_date.toordinal()])
    votes, dummy_count = dummy_occurrences(standardized, centered_target, model, seed)
    stops, assets = votes.shape

    absolute_correlation = np.abs(standardized.T @ standardized)
    np.fill_diagonal(absolute_correlation, -1.0)
    thresholds = np.linspace(0.0, 1.0, model["correlation_grid_intervals"] + 1)
    neighbors = absolute_correlation[None, :, :] >= thresholds[:, None, None]
    discrepancies = np.abs(votes[:, :, None] - votes[:, None, :])
    nearest_vote_gap = np.min(
        np.where(neighbors[None], discrepancies[:, None], 1.0), axis=-1
    )
    nearest_vote_gap[:, ~neighbors.any(axis=-1)] = 0.0
    adjusted_votes = votes[:, None, :] / (2.0 - nearest_vote_gap)
    increments = np.diff(adjusted_votes, axis=0, prepend=0.0)
    estimated_nulls = (assets - adjusted_votes.sum(axis=-1)) / (
        dummy_count - np.arange(stops)[:, None]
    )

    selected = np.empty(0, dtype=int)
    best_fdp = np.inf
    subset_sizes = np.arange(1, assets + 1)
    for stop, scores in enumerate(adjusted_votes):
        # Each possible voting threshold keeps a prefix of the descending scores.
        order = np.argsort(-scores, axis=1, kind="stable")
        sorted_scores = np.take_along_axis(scores, order, axis=1)
        baseline = sorted_scores > 0.5
        next_scores = np.column_stack((sorted_scores[:, 1:], np.full(len(thresholds), 0.5)))
        threshold_exists = baseline & (sorted_scores > next_scores + TOLERANCE)

        # Paper Eqs. (14)–(16). Reject unstable allocations from finite vote paths.
        changes = np.take_along_axis(increments[:stop + 1], order[None], axis=2)
        prefix_change = np.cumsum(changes, axis=2)
        total_change = np.where(baseline[None], changes, 0.0).sum(axis=2, keepdims=True)
        has_mass = np.abs(total_change) > TOLERANCE
        share = np.divide(prefix_change, total_change, out=np.zeros_like(prefix_change), where=has_mass)
        stable = np.all(
            (has_mass | (np.abs(prefix_change) <= TOLERANCE))
            & (share >= -TOLERANCE) & (share <= 1.0 + TOLERANCE), axis=0
        )
        correction = (estimated_nulls[:stop + 1, :, None] * share).sum(axis=0)
        fdp = (np.cumsum(1.0 - sorted_scores, axis=1) + correction) / subset_sizes
        admissible = threshold_exists & stable & (correction > 0.0) & (fdp <= model["target_fdr"])
        rho_rows, prefixes = np.nonzero(admissible)
        if len(prefixes):
            longest = prefixes == prefixes.max()
            rows, ends = rho_rows[longest], prefixes[longest]
            best = np.argmin(fdp[rows, ends])
            row, end = rows[best], ends[best]
            size = end + 1
            if size > len(selected) or (size == len(selected) and fdp[row, end] < best_fdp):
                selected = order[row, :size]
                best_fdp = fdp[row, end]
    return selected


def tracking_weights(asset_returns, target_returns, model, signal_date):
    selected = select_assets(asset_returns, target_returns, model, signal_date)
    target_weights = np.zeros(asset_returns.shape[1])
    if len(selected) == 0:
        return target_weights
    if len(selected) == 1:
        target_weights[selected] = 1.0
        return target_weights

    design = asset_returns[:, selected]
    # Scale the whole objective for SLSQP without changing the ridge trade-off.
    quadratic = 1e4 * (design.T @ design + model["ridge"] * np.eye(len(selected)))
    linear = 1e4 * (design.T @ target_returns)

    def objective(weights):
        return weights @ quadratic @ weights - 2.0 * (linear @ weights)

    solution = minimize(
        objective,
        np.full(len(selected), 1.0 / len(selected)),
        jac=lambda weights: 2.0 * (quadratic @ weights - linear),
        bounds=[(0.0, 1.0)] * len(selected),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP",
        options={"ftol": 1e-10},
    )
    if not solution.success or abs(solution.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Tracking weight solve failed at {signal_date.date()}: {solution.message}")
    weights = np.maximum(solution.x, 0.0)
    target_weights[selected] = weights / weights.sum()
    return target_weights


def build_targets(returns, universe, benchmark, first, last, model, lag):
    dates = returns.index
    lookback = model["lookback_sessions"]
    if first - lag < lookback:
        raise ValueError("Insufficient warmup for the first close signal")

    targets = {}
    for fill_row in range(first, last + 1, model["rebalance_sessions"]):
        signal_row = fill_row - lag
        window = returns.iloc[signal_row + 1 - lookback:signal_row + 1]
        targets[dates[fill_row]] = tracking_weights(
            window[universe].to_numpy(), window[benchmark].to_numpy(), model, dates[signal_row]
        )
    return targets


def rebalance_at_open(positions, cash, weights, friction):
    opening_value = positions.sum() + cash
    tolerance = opening_value * 1e-10
    desired_change = opening_value * weights - positions
    sales = np.where(desired_change < -tolerance, -desired_change, 0.0)
    buys = np.where(desired_change > tolerance, desired_change, 0.0)
    cash += sales.sum() * (1.0 - friction)
    purchase_debit = buys.sum() * (1.0 + friction)
    if purchase_debit > cash:
        buys *= cash / purchase_debit
    cash -= buys.sum() * (1.0 + friction)
    if cash < -tolerance:
        raise RuntimeError("Opening fills exceeded available cash")
    turnover = (buys.sum() + sales.sum()) / opening_value
    n_trades = np.count_nonzero(buys > 0.0) + np.count_nonzero(sales > 0.0)
    return positions - sales + buys, max(cash, 0.0), turnover, n_trades


def simulate(prices, assets, first, last, targets, friction):
    dates = prices["Close"].index
    opens = prices["Open"][assets].to_numpy()
    closes = prices["Close"][assets].to_numpy()
    distributions = prices["distributions"][assets].to_numpy()
    cash = previous_value = 1.0
    positions = np.zeros(len(assets))
    records = []
    for row in range(first, last + 1):
        # Incumbent shares capture overnight price moves and ex-date entitlements.
        opening_positions = positions * (opens[row] / closes[row - 1])
        payout = positions @ (distributions[row] / closes[row - 1])
        turnover, n_trades = 0.0, 0
        if dates[row] in targets:
            opening_positions, cash, turnover, n_trades = rebalance_at_open(
                opening_positions, cash, targets[dates[row]], friction
            )
        positions = opening_positions * (closes[row] / opens[row])
        cash += payout
        total_value = cash + positions.sum()
        records.append((total_value / previous_value - 1.0, turnover, n_trades))
        previous_value = total_value
    return pd.DataFrame(records, index=dates[first:last + 1], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_proxy_returns):
    daily = daily_results["return"]
    excess = daily - cash_proxy_returns.loc[daily.index]
    cumulative = np.r_[1.0, np.cumprod(1.0 + daily.to_numpy())]
    sigma = daily.std(ddof=1)
    excess_sigma = excess.std(ddof=1)
    annual_scale = np.sqrt(TRADING_DAYS)
    return {
        "cagr": float(cumulative[-1] ** (TRADING_DAYS / len(daily)) - 1.0),
        "ann_vol": float(sigma * annual_scale),
        "sharpe": float(daily.mean() / sigma * annual_scale) if sigma > 0.0 else None,
        "sharpe_excess": float(excess.mean() / excess_sigma * annual_scale) if excess_sigma > 0.0 else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark, cash_proxy = config["benchmark"], config["risk_free_proxy"]
    symbols = [*universe, benchmark, cash_proxy]
    dates = config["dates"]
    execution = config["execution"]
    model = config["model"]
    robustness = config["robustness"]
    lag = execution["lag_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    high_friction = friction * robustness["friction_multiplier"]
    if len(set(symbols)) != len(symbols) or not universe:
        raise ValueError("The universe, benchmark and cash proxy must be distinct")
    if lag < 1 or model["rebalance_sessions"] < 1:
        raise ValueError("Rebalance cadence and signal lag must be positive")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or not friction < high_friction < 1:
        raise ValueError("Friction must be nonnegative and its stress multiplier must increase it")

    raw, fetched_at = fetch_prices(symbols, dates["price_start"], dates["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Adj Close total-return signals and BIL; split-adjusted "
          "Open/Close for fills and marks with distributions credited at ex-date close", flush=True)
    prices = prepare_prices(raw, symbols, benchmark)
    sessions = prices["Close"].index
    first = sessions.searchsorted(dates["start"])
    is_last = sessions.searchsorted(dates["is_end"], side="right") - 1
    last = sessions.searchsorted(dates["end"], side="right") - 1
    if not 0 < first < is_last < last - 1:
        raise ValueError("Both evaluation periods must contain at least two sessions")

    # Run all robustness cases on an independently truncated dataset before OOS.
    is_prices = prepare_prices(raw.loc[:sessions[is_last]], symbols, benchmark)
    is_returns = is_prices["Adj Close"].pct_change(fill_method=None)
    is_cash_proxy = is_returns[cash_proxy]
    base_is_targets = build_targets(is_returns, universe, benchmark, first, is_last, model, lag)
    base_is = simulate(is_prices, universe, first, is_last, base_is_targets, friction)
    if not base_is["n_trades"].any():
        raise RuntimeError("The default specification needs realized fills in sample")
    trial_count = 1
    print("ROBUSTNESS (IS ONLY)", flush=True)
    print("default:", json.dumps(metrics(base_is, is_cash_proxy), allow_nan=False))
    for target_fdr in robustness["target_fdr"]:
        variant = {**model, "target_fdr": target_fdr}
        variant_targets = build_targets(is_returns, universe, benchmark, first, is_last, variant, lag)
        variant_is = simulate(is_prices, universe, first, is_last, variant_targets, friction)
        trial_count += 1
        print(f"target_fdr={target_fdr}:", json.dumps(metrics(variant_is, is_cash_proxy), allow_nan=False))
    stress_is = simulate(is_prices, universe, first, is_last, base_is_targets, high_friction)
    trial_count += 1
    print(f"friction_multiplier={robustness['friction_multiplier']}:",
          json.dumps(metrics(stress_is, is_cash_proxy), allow_nan=False))

    returns = prices["Adj Close"].pct_change(fill_method=None)
    targets = build_targets(returns, universe, benchmark, first, last, model, lag)
    daily_results = simulate(prices, universe, first, last, targets, friction)
    for day, weights in base_is_targets.items():
        np.testing.assert_array_equal(weights, targets[day])
    pd.testing.assert_frame_equal(base_is, daily_results.loc[base_is.index])
    print(f"LOOKAHEAD_CHECK: signal window ends at close t, fill at open t+{lag}; "
          "market bars only, distributions applied after fills; adjacent price ratios for splits; "
          "IS targets and daily results match their full-run prefix.")

    benchmark_results = simulate(
        prices, [benchmark], first, last, {sessions[first]: np.ones(1)}, friction
    )
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "price_start": sessions[0].date().isoformat(),
            "start": sessions[first].date().isoformat(),
            "is_end": sessions[is_last].date().isoformat(),
            "oos_start": sessions[is_last + 1].date().isoformat(),
            "end": sessions[last].date().isoformat(),
        },
    }
    for label, period in (
        ("is", sessions[first:is_last + 1]),
        ("oos", sessions[is_last + 1:last + 1]),
        ("full", daily_results.index),
    ):
        strategy_period = daily_results.loc[period]
        benchmark_period = benchmark_results.loc[period]
        result[label] = metrics(strategy_period, returns[cash_proxy])
        benchmark_stats = metrics(benchmark_period, returns[cash_proxy])
        tracking_error = (strategy_period["return"] - benchmark_period["return"]).std() * np.sqrt(TRADING_DAYS)
        print(f"{label.upper()}:", json.dumps(result[label], allow_nan=False))
        print(f"BENCHMARK_{benchmark}_{label.upper()}:", json.dumps(benchmark_stats, allow_nan=False))
        print(f"TRACKING_ERROR_{label.upper()}: {tracking_error:.8f}")
    result["benchmark"] = benchmark_stats
    if any(result[label]["n_trades"] == 0 for label in ("is", "oos")):
        raise RuntimeError("The default specification must realize fills in both evaluation periods")
    print("BACKTEST_STATUS: 已回测")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("RESULTS_JSON:", json.dumps(result, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()
    signal.alarm(0)

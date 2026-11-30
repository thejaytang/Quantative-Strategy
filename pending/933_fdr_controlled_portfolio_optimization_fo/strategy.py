"""Quarterly sparse S&P 500 tracking with dependency-aware dummy experiments.

Data source: Yahoo Finance via yfinance, daily US equities, SPY and BIL.
Paper: Jasin Machkour, Daniel P. Palomar, Michael Muma (2024),
FDR-Controlled Portfolio Optimization for Sparse Financial Index Tracking.
https://arxiv.org/abs/2401.15139 (arXiv non-exclusive distribution license).

Research references (independent implementation, no copied source):
https://github.com/trexselector/TRexSelector (GPL-3.0-or-later).
https://cran.r-project.org/package=TRexSelector (GPL-3.0-or-later).
https://pypi.org/project/trexselector/ (GPL-3.0-or-later).
https://github.com/cran/TRexSelector/blob/1.0.0/R/trex.R (GPL-3.0-or-later).
https://github.com/cran/TRexSelector/blob/1.0.0/R/Phi_prime_fun.R (GPL-3.0-or-later).
https://github.com/dppalomar/sparseIndexTracking (GPL-3.0).
https://github.com/dppalomar/sparseIndexTracking/blob/master/R/spIndexTrack.R (GPL-3.0).
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
(Apache-2.0 documentation, consulted for search context only).
"""

import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from sklearn.linear_model import lars_path


TRADING_DAYS_PER_YEAR = 252
NUMERICAL_ZERO = 1e-12
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC; ex-date distributions reinvested at the open"


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    target_fdr: float
    experiments: int
    dummy_multiplier: int
    max_dummy_stops: int
    correlation_grid_points: int
    ridge_penalty: float
    random_seed: int


@dataclass(frozen=True)
class Market:
    close_returns: pd.DataFrame
    overnight_factors: pd.DataFrame
    intraday_factors: pd.DataFrame
    open_prices: pd.DataFrame


# --- DATA FETCH (network) ---
def fetch_raw(config):
    """Return the unmodified yfinance table and its snapshot timestamp."""
    dates = config["dates"]
    symbols = sorted([*config["universe"], config["benchmark"], config["risk_free_proxy"]])
    request = {
        "tickers": symbols,
        "start": dates["fetch_start"],
        "end": dates["end_exclusive"],
        "interval": "1d",
        "auto_adjust": False,
        "actions": True,
        "repair": False,
        "keepna": True,
        "ignore_tz": True,
        "group_by": "column",
        "multi_level_index": True,
    }
    fingerprint = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:16]
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    snapshot = cache_dir / f"yahoo_daily_{fingerprint}.csv"

    if not snapshot.exists():
        import yfinance as yf

        yf.set_tz_cache_location(str(cache_dir / "yfinance"))
        raw = yf.download(**request, progress=False, threads=4, timeout=10)
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no rows")
        for field in ("Open", "Close", "Dividends", "Stock Splits"):
            if field not in raw:
                raise RuntimeError(f"Yahoo Finance returned no {field} field")
            missing = [symbol for symbol in symbols if (field, symbol) not in raw
                       or raw[field, symbol].isna().all()]
            if missing:
                raise RuntimeError(f"Incomplete Yahoo Finance download for {field}: {missing}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=cache_dir,
                                suffix=".tmp", delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n")
                raw.to_csv(output)
                output.close()
                temporary.replace(snapshot)
            finally:
                temporary.unlink(missing_ok=True)

    with snapshot.open(encoding="utf-8", newline="") as source:
        prefix = "# fetched_at="
        header = source.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = header.removeprefix(prefix)
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
    raw.index = pd.to_datetime(raw.index)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, config):
    stocks = config["universe"]
    benchmarks = [config["benchmark"], config["risk_free_proxy"]]
    columns = [*stocks, *benchmarks]
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Market dates must be unique and sorted")

    open_prices = raw["Open"].loc[:, columns]
    open_prices = open_prices.where(np.isfinite(open_prices) & (open_prices > 0))
    close_prices = raw["Close"].loc[:, columns]
    close_prices = close_prices.where(np.isfinite(close_prices) & (close_prices > 0))
    benchmark_open = open_prices[benchmarks[0]].notna()
    if not benchmark_open.equals(close_prices[benchmarks[0]].notna()):
        raise ValueError("Inconsistent benchmark session data")
    sessions = raw.index[benchmark_open]
    open_prices = open_prices.loc[sessions]
    close_prices = close_prices.loc[sessions]
    if open_prices[benchmarks].isna().any().any() or close_prices[benchmarks].isna().any().any():
        raise ValueError("Missing SPY or cash-proxy price on a benchmark session")

    # Yahoo already expresses historical OHLC and dividends on a common split basis.
    distributions = raw["Dividends"].reindex(index=sessions, columns=columns).fillna(0.0)
    if "Capital Gains" in raw:
        distributions += raw["Capital Gains"].reindex(index=sessions, columns=columns).fillna(0.0)

    # Only observed quotes enter the rolling training window. Stale marks below
    # are for valuation when a name has a missing quote.
    close_returns = ((open_prices + distributions) / close_prices.shift(1)
                     * (close_prices / open_prices) - 1)
    marked_close = close_prices.combine_first(open_prices).ffill()
    previous_mark = marked_close.shift(1)
    marked_open = open_prices.combine_first(previous_mark)
    overnight = ((marked_open + distributions) / previous_mark).fillna(1.0)
    intraday = (marked_close / marked_open).fillna(1.0)
    return Market(close_returns, overnight, intraday, open_prices)


def dummy_votes(design, response, model, rng):
    """Collect inclusion frequencies immediately before each dummy entry."""
    observations, names = design.shape
    n_dummies = model.dummy_multiplier * names
    max_stops = min(model.max_dummy_stops, n_dummies, observations - 1)
    counts = np.zeros((max_stops, names))
    for _ in range(model.experiments):
        dummies = rng.standard_normal((observations, n_dummies))
        dummies -= dummies.mean(axis=0)
        dummies /= np.linalg.norm(dummies, axis=0)
        augmented = np.column_stack((design, dummies))
        _, entry_path, _ = lars_path(augmented, response, method="lar", Gram=False,
                                     max_iter=observations - 1, return_path=False)
        included = np.zeros(names, dtype=bool)
        stops = 0
        for feature in entry_path:
            if feature < names:
                included[feature] = True
                continue
            counts[stops] += included
            stops += 1
            if stops == max_stops:
                break
        max_stops = min(max_stops, stops)
        if max_stops == 0:
            break
    return counts[:max_stops] / model.experiments, n_dummies


def screen_names(design, response, model, rng):
    """Approximate the paper's nearest-neighbor FDP calibration on a bounded grid."""
    votes, n_dummies = dummy_votes(design, response, model, rng)
    names = design.shape[1]
    correlations = np.clip(np.abs(design.T @ design), 0.0, 1.0)
    np.fill_diagonal(correlations, -1.0)
    thresholds = np.linspace(0.0, 1.0, model.correlation_grid_points)
    neighborhoods = correlations[None, :, :] >= thresholds[:, None, None]
    best = np.empty(0, dtype=int)
    best_fdp = np.inf

    for stop, terminal_votes in enumerate(votes, start=1):
        differences = np.abs(terminal_votes[:, None] - terminal_votes)
        # Eq. (9) assigns a factor of 1/2 when a name has no neighbors.
        gaps = np.min(np.where(neighborhoods, differences, 1.0), axis=2)
        gaps = np.where(neighborhoods.any(axis=2), gaps, 0.0)
        for gap in gaps:
            penalized = votes[:stop] / (2.0 - gap)
            final_votes = penalized[-1]
            eligible = np.flatnonzero(final_votes > 0.5)
            if len(eligible) == 0:
                continue
            ranked = eligible[np.argsort(-final_votes[eligible], kind="stable")]
            ranked_votes = final_votes[ranked]
            # An included prefix must end after a full tie group.
            valid_cut = np.r_[ranked_votes[:-1] > ranked_votes[1:], True]
            increments = np.diff(penalized, axis=0, prepend=0.0)
            denominator = increments[:, eligible].sum(axis=1)
            expected_nulls = (names - penalized.sum(axis=1)) / (n_dummies - np.arange(stop))
            scale = np.divide(expected_nulls, denominator, out=np.zeros(stop),
                              where=denominator > NUMERICAL_ZERO)
            null_term = np.cumsum((scale @ increments)[ranked])
            size = np.arange(1, len(ranked) + 1)
            fdp = (np.cumsum(1.0 - ranked_votes) + null_term) / size
            feasible = valid_cut & (null_term > NUMERICAL_ZERO) & (fdp <= model.target_fdr)
            if not feasible.any():
                continue
            last = np.flatnonzero(feasible)[-1]
            count = last + 1
            if count > len(best) or (count == len(best) and fdp[last] < best_fdp):
                best = ranked[:count]
                best_fdp = fdp[last]
    return best


def fit_tracking_weights(returns, benchmark, ridge_penalty):
    """Solve the paper's long-only, fully invested ridge tracking problem."""
    size = returns.shape[1]
    if size == 1:
        return np.ones(1)
    # Scale the objective for numerical conditioning, preserving the minimizer.
    hessian = 1e4 * (returns.T @ returns + ridge_penalty * np.eye(size))
    linear = 1e4 * (returns.T @ benchmark)
    result = minimize(
        lambda w: float(w @ hessian @ w - 2.0 * linear @ w),
        np.full(size, 1.0 / size),
        jac=lambda w: 2.0 * (hessian @ w - linear),
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda w: float(w.sum() - 1.0),
                     "jac": lambda w: np.ones_like(w)},
        method="SLSQP",
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Tracking weight optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights[weights < NUMERICAL_ZERO] = 0.0
    return weights / weights.sum()


def build_targets(market, config, model):
    stocks = config["universe"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    data = market.close_returns.loc[:, [*stocks, config["benchmark"]]]
    index = data.index
    first = index.searchsorted(pd.Timestamp(config["dates"]["backtest_start"]))
    returns = data.to_numpy()
    targets = {}

    for fill_idx in range(first, len(index)):
        fill_date = index[fill_idx]
        if fill_idx > first and (fill_date.month == index[fill_idx - 1].month
                                 or fill_date.month not in execution["rebalance_months"]):
            continue
        signal_idx = fill_idx - lag
        start_idx = signal_idx + 1 - model.lookback_sessions
        if start_idx < 1:
            raise ValueError("Insufficient history before the first scheduled signal")
        signal_date = index[signal_idx]
        if signal_date >= fill_date:
            raise RuntimeError("A signal must precede its execution session")
        window = returns[start_idx:signal_idx + 1]
        stock_returns = window[:, :-1]
        response = window[:, -1]
        usable = np.flatnonzero(np.isfinite(stock_returns).all(axis=0))
        values = stock_returns[:, usable]
        centered = values - values.mean(axis=0)
        norms = np.linalg.norm(centered, axis=0)
        variable = norms > NUMERICAL_ZERO
        usable = usable[variable]
        targets[fill_date] = None
        if len(usable) < 2 or np.std(response) <= NUMERICAL_ZERO:
            continue
        standardized = centered[:, variable] / norms[variable]
        rng = np.random.default_rng([model.random_seed, signal_date.toordinal()])
        selected = usable[screen_names(standardized, response - response.mean(), model, rng)]
        if len(selected):
            target = np.zeros(len(stocks))
            target[selected] = fit_tracking_weights(stock_returns[:, selected], response,
                                                    model.ridge_penalty)
            targets[fill_date] = target
    return targets


def opening_rebalance(open_values, cash, target, friction):
    """Allocate from the opening marks after both buy and sell costs."""
    gross = cash + open_values.sum()
    low, high = 0.0, gross
    # Solve invested value + friction * gross traded dollars = available value.
    # Using the feasible lower bound keeps residual cash nonnegative.
    for _ in range(54):
        invested = (low + high) / 2.0
        required = invested + friction * np.abs(target * invested - open_values).sum()
        if required <= gross:
            low = invested
        else:
            high = invested
    new_values = target * low
    changes = np.abs(new_values - open_values)
    residual = gross - new_values.sum() - friction * changes.sum()
    if residual < -NUMERICAL_ZERO * gross:
        raise RuntimeError("Opening rebalance exceeded available cash")
    trades = int(np.count_nonzero(changes > NUMERICAL_ZERO * gross))
    return new_values, max(0.0, residual), changes.sum() / gross, trades


def simulate(market, config, targets, friction):
    stocks = config["universe"]
    index = market.close_returns.index
    first = index.searchsorted(pd.Timestamp(config["dates"]["backtest_start"]))
    overnight = market.overnight_factors.loc[:, stocks].to_numpy()
    intraday = market.intraday_factors.loc[:, stocks].to_numpy()
    quoted_at_open = market.open_prices.loc[:, stocks].notna().to_numpy()
    positions = np.zeros(len(stocks))
    cash = 1.0
    previous_value = cash
    rows = []

    for idx in range(first, len(index)):
        date = index[idx]
        open_values = positions * overnight[idx]
        turnover, trades = 0.0, 0
        empty_signal, missing_open = False, False
        if date in targets:
            target = targets[date]
            if target is None:
                empty_signal = True
            elif not quoted_at_open[idx, (open_values > 0.0) | (target > 0.0)].all():
                missing_open = True
            else:
                open_values, cash, turnover, trades = opening_rebalance(open_values, cash,
                                                                       target, friction)
        positions = open_values * intraday[idx]
        value = cash + positions.sum()
        rows.append((value / previous_value - 1.0, turnover, trades,
                     int(np.count_nonzero(positions)), cash, empty_signal, missing_open))
        previous_value = value

    return pd.DataFrame(rows, index=index[first:], columns=[
        "return", "turnover", "n_trades", "stock_count", "cash", "empty_signal", "missing_open",
    ])


def proxy_returns(market, symbol, dates):
    returns = market.close_returns.loc[dates, symbol].copy()
    returns.iloc[0] = market.intraday_factors.at[dates[0], symbol] - 1.0
    return returns


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free_returns.loc[daily_results.index].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = np.sqrt(TRADING_DAYS_PER_YEAR)
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (TRADING_DAYS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(annualizer * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def tracking_metrics(daily_results, benchmark_returns):
    active_return = daily_results["return"] - benchmark_returns.loc[daily_results.index]
    return {
        "tracking_error_ann": float(active_return.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)),
        "active_return_ann": float(active_return.mean() * TRADING_DAYS_PER_YEAR),
        "mean_stock_count": float(daily_results["stock_count"].mean()),
        "empty_signals": int(daily_results["empty_signal"].sum()),
        "missing_open_rebalances": int(daily_results["missing_open"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    model = Model(**config["model"])
    execution = config["execution"]
    cases = config["robustness"]["target_fdr_values"]
    cost_multiplier = config["robustness"]["higher_cost_multiplier"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 1e4
    dates = config["dates"]
    cutoff = pd.Timestamp(dates["oos_start"])
    all_symbols = [*config["universe"], config["benchmark"], config["risk_free_proxy"]]
    if len(all_symbols) != len(set(all_symbols)) or len(config["universe"]) < 2:
        raise ValueError("Stock universe and proxies must be distinct")
    if (execution["lag_sessions"] < 1 or not all(0 < fdr < 1 for fdr in [model.target_fdr, *cases])
            or not 0 < friction * cost_multiplier < 1 or cost_multiplier <= 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0):
        raise ValueError("Invalid signal lag, FDR target, or trading frictions")
    if (model.lookback_sessions < 3 or model.experiments < 1 or model.dummy_multiplier < 1
            or model.max_dummy_stops < 1 or model.correlation_grid_points < 2
            or model.ridge_penalty < 0 or len(set(cases)) != len(cases) or model.target_fdr in cases):
        raise ValueError("Invalid selector or sensitivity settings")
    if not pd.Timestamp(dates["fetch_start"]) < pd.Timestamp(dates["backtest_start"]) < cutoff < pd.Timestamp(dates["end_exclusive"]):
        raise ValueError("Expected warm-up, IS, OOS and exclusive end in chronological order")

    raw, fetched_at = fetch_raw(config)
    raw = raw.loc[(raw.index >= pd.Timestamp(dates["fetch_start"]))
                  & (raw.index < pd.Timestamp(dates["end_exclusive"]))]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    is_market = prepare_market(raw.loc[raw.index < cutoff], config)
    base_targets = build_targets(is_market, config, model)
    is_default = simulate(is_market, config, base_targets, friction)
    if len(is_default) < 2:
        raise ValueError("Insufficient in-sample data")
    is_benchmark = proxy_returns(is_market, config["benchmark"], is_default.index)
    is_risk_free = proxy_returns(is_market, config["risk_free_proxy"], is_default.index)
    print("ROBUSTNESS (IS ONLY)", flush=True)
    for target_fdr in cases:
        alternate_model = replace(model, target_fdr=target_fdr)
        alternate_targets = build_targets(is_market, config, alternate_model)
        alternate = simulate(is_market, config, alternate_targets, friction)
        stats = metrics(alternate, is_risk_free) | tracking_metrics(alternate, is_benchmark)
        print(f"target_fdr={target_fdr:.2f} {json.dumps(stats, allow_nan=False)}", flush=True)
    higher_cost = simulate(is_market, config, base_targets, friction * cost_multiplier)
    stats = metrics(higher_cost, is_risk_free) | tracking_metrics(higher_cost, is_benchmark)
    print(f"cost_and_slippage_multiplier={cost_multiplier:g} {json.dumps(stats, allow_nan=False)}", flush=True)
    print(f"PARAM_COMBOS_TRIED: {len(cases) + 2}", flush=True)

    market = prepare_market(raw, config)
    targets = build_targets(market, config, model)
    full = simulate(market, config, targets, friction)
    in_sample = full.loc[full.index < cutoff]
    out_of_sample = full.loc[full.index >= cutoff]
    if len(out_of_sample) < 2:
        raise ValueError("Insufficient out-of-sample data")
    pd.testing.assert_frame_equal(in_sample, is_default, check_exact=True)
    if full["n_trades"].sum() == 0 or (full["cash"] < 0.0).any():
        raise RuntimeError("Expected simulated fills and nonnegative cash")

    risk_free = proxy_returns(market, config["risk_free_proxy"], full.index)
    benchmark_returns = proxy_returns(market, config["benchmark"], full.index)
    benchmark = pd.DataFrame({"return": benchmark_returns, "turnover": 0.0, "n_trades": 0})
    benchmark.iloc[0, 1:] = [1.0, 1]
    results = {
        "strategy": config["strategy"],
        "data_range": f"{full.index[0].date()} to {full.index[-1].date()}",
    }
    for label, period in (("is", in_sample), ("oos", out_of_sample), ("full", full)):
        results[label] = metrics(period, risk_free)
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        tracking = tracking_metrics(period, benchmark_returns)
        print(f"{label.upper()} TRACKING: {json.dumps(tracking, allow_nan=False)}")
    results["benchmark"] = metrics(benchmark, risk_free)
    print(f"BENCHMARK {config['benchmark']}: {json.dumps(results['benchmark'], allow_nan=False)}")
    print("LOOKAHEAD_CHECK: positive session lag; open-only sizing; ex-date distributions; "
          "IS-only inputs match the IS prefix of the continuous run")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

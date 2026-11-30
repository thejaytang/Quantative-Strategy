"""C370 sparse index tracking with monthly hybrid simulated annealing.

Paper (CC BY 4.0): https://arxiv.org/abs/2303.13282
Full text (CC BY 4.0): https://arxiv.org/pdf/2303.13282
Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/quote/SPY/history/
Pre-period universe description: https://finance.yahoo.com/news/sector-sector-p-500-etfs-210000203.html

Read-only research references, with an independent implementation:
- skfolio (BSD-3-Clause): https://github.com/skfolio/skfolio
  https://skfolio.org/_modules/skfolio/optimization/convex/_benchmark_tracker.html
  https://pypi.org/project/skfolio/
- sparseIndexTracking (GPL-3.0): https://github.com/dppalomar/sparseIndexTracking
  https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R
- Palomar's Python tutorial (example license unclear):
  https://portfoliooptimizationbook.com/python-code/python-index-tracking.html
- QuantConnect research tutorial (example license unclear):
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
"""

import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted Open/Close; ex-date cash distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    query = " ".join((start, end, *symbols))
    key = hashlib.sha256(query.encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_daily_{key}.csv"

    if cache_path.is_file():
        metadata, csv_bytes = cache_path.read_bytes().split(b"\n", maxsplit=1)
        if not metadata.startswith(b"# fetched_at="):
            raise ValueError(f"Missing download timestamp in {cache_path}")
        fetched_at = metadata.removeprefix(b"# fetched_at=").decode("ascii")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as download_cache:
            yf.set_tz_cache_location(download_cache)
            downloaded = yf.download(
                symbols,
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                rounding=False,
                keepna=True,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                threads=4,
                timeout=10,
                progress=False,
            )

        if downloaded.empty:
            raise RuntimeError("Yahoo Finance did not return daily prices")
        coverage = downloaded["Close"].reindex(columns=symbols)
        last_session = pd.Timestamp(end) - pd.Timedelta(days=1)
        if coverage.isna().all().any() or last_session not in coverage.index:
            raise RuntimeError("Incomplete Yahoo Finance download; no snapshot was saved")
        if coverage.loc[last_session].isna().any():
            raise RuntimeError("Missing final-session prices; no snapshot was saved")

        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        # yfinance returns a table rather than CSV. Save its unmodified CSV serialization.
        csv_bytes = downloaded.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as snapshot:
            snapshot_path = Path(snapshot.name)
            snapshot.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            snapshot.write(csv_bytes)
        snapshot_path.replace(cache_path)

    raw_prices = pd.read_csv(
        io.BytesIO(csv_bytes),
        header=[0, 1],
        index_col=0,
        parse_dates=True,
    )
    return raw_prices, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, symbols, benchmark):
    # The SPY session index is also the trading calendar for these US ETFs.
    sessions = raw["Close"][benchmark].dropna().sort_index().index
    if not sessions.is_unique:
        raise ValueError("Yahoo data contain duplicate sessions")
    opens = raw["Open"].reindex(index=sessions, columns=symbols)
    closes = raw["Close"].reindex(index=sessions, columns=symbols)
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            invalid = prices.columns[(~np.isfinite(values) | (values <= 0)).any(axis=0)]
            raise ValueError(f"Incomplete or invalid session prices for {', '.join(invalid)}")

    distributions = raw["Dividends"].reindex(index=sessions, columns=symbols).fillna(0.0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(
            index=sessions, columns=symbols
        ).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid cash distributions in Yahoo data")

    # Reinvestment applies only to positions carried across the previous close.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    daily_returns = overnight * intraday - 1.0
    return overnight, intraday, daily_returns


def anneal_weights(asset_returns, benchmark_returns, model, rng):
    n_assets = asset_returns.shape[1]
    size = model["basket_size"]
    if not 1 <= size < n_assets:
        raise ValueError("basket_size must be positive and smaller than the universe")
    ages = np.arange(len(benchmark_returns) - 1, -1, -1)
    decay = np.exp2(-ages / model["half_life_sessions"])
    active = asset_returns - benchmark_returns[:, None]
    centered = active - active.mean(axis=0)
    benchmark_centered = benchmark_returns - benchmark_returns.mean()
    scale = decay @ np.square(benchmark_centered)
    if scale <= 0.0:
        raise ValueError("Benchmark history must have positive variance")
    covariance = centered.T @ (decay[:, None] * centered) / scale

    # With weights summing to one, variance of benchmark-relative returns is w' Q w.
    initial_weights = np.full(size, 1.0 / size)
    budget_gradient = np.ones(size)
    budget = {
        "type": "eq",
        "fun": lambda weights: weights.sum() - 1.0,
        "jac": lambda weights: budget_gradient,
    }
    bounds = [(0.0, 1.0)] * size
    solved = {}

    def fit_subset(subset):
        if subset not in solved:
            subset_covariance = covariance[np.ix_(subset, subset)]

            def objective(weights):
                gradient = subset_covariance @ weights
                return float(weights @ gradient), 2.0 * gradient

            result = minimize(
                objective,
                initial_weights,
                jac=True,
                method="SLSQP",
                bounds=bounds,
                constraints=budget,
                options={"ftol": 1e-11, "maxiter": 150},
            )
            if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
                raise RuntimeError(f"Tracking QP failed: {result.message}")
            solved[subset] = (result.fun, result.x)
        return solved[subset]

    temperatures = np.geomspace(
        model["initial_temperature"], model["final_temperature"], model["annealing_steps"]
    )
    asset_indices = set(range(n_assets))
    best_subset = tuple(sorted(np.argsort(covariance.diagonal(), kind="stable")[:size]))
    best_score, best_weights = fit_subset(best_subset)

    for restart in range(model["restarts"]):
        current = best_subset
        if restart:
            current = tuple(sorted(rng.choice(n_assets, size=size, replace=False)))
        score, weights = fit_subset(current)
        if score < best_score:
            best_score, best_subset, best_weights = score, current, weights
        outside = asset_indices.difference(current)

        for temperature in temperatures:
            removed = current[rng.integers(size)]
            added = rng.choice(sorted(outside))
            proposal = tuple(sorted((set(current) - {removed}) | {added}))
            proposal_score, proposal_weights = fit_subset(proposal)
            increase = proposal_score - score
            if increase <= 0.0 or rng.random() < np.exp(-increase / temperature):
                current, score = proposal, proposal_score
                outside.remove(added)
                outside.add(removed)
                if score < best_score:
                    best_score, best_subset, best_weights = score, current, proposal_weights

    target = np.zeros(n_assets)
    target[list(best_subset)] = np.where(best_weights > 1e-10, best_weights, 0.0)
    return target / target.sum()


def monthly_targets(returns, universe, benchmark, model, lag, start, end):
    if lag < 1:
        raise ValueError("lag_sessions must be at least one")
    if min(model["lookback_sessions"], model["half_life_sessions"]) < 1:
        raise ValueError("Lookback and half-life must be positive")
    if min(model["annealing_steps"], model["restarts"], model["final_temperature"]) <= 0:
        raise ValueError("Annealing steps, restarts and final temperature must be positive")
    if model["initial_temperature"] < model["final_temperature"]:
        raise ValueError("Annealing temperatures must decrease")

    history = returns.loc[:end, [*universe, benchmark]]
    months = history.index.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    for first_session in month_starts:
        fill = first_session - 1 + lag
        if fill >= len(history) or history.index[fill] < start:
            continue
        signal = first_session - 1
        left = signal - model["lookback_sessions"] + 1
        if left < 1:
            raise ValueError("Insufficient warmup for the first eligible signal")
        window = history.iloc[left : signal + 1].to_numpy()
        seed = np.random.SeedSequence([model["seed"], history.index[signal].toordinal()])
        targets[history.index[fill]] = anneal_weights(
            window[:, :-1], window[:, -1], model, np.random.default_rng(seed)
        )
    if not targets:
        raise ValueError("No lagged targets in the backtest period")
    return targets


def fill_at_open(positions, cash, target, drag):
    """Find the largest target allocation that can pay for both sides of the trade."""
    available = float(positions.sum() + cash)
    lower, upper = 0.0, available
    for _ in range(52):
        invested = (lower + upper) / 2.0
        traded = np.abs(invested * target - positions).sum()
        if invested + drag * traded <= available:
            lower = invested
        else:
            upper = invested

    next_positions = lower * target
    traded_by_asset = np.abs(next_positions - positions)
    remaining = float(available - (next_positions.sum() + drag * traded_by_asset.sum()))
    if remaining < -1e-12 * available:
        raise RuntimeError("Opening fills exceeded available cash")
    n_trades = np.count_nonzero(traded_by_asset > 1e-10 * available)
    return next_positions, max(0.0, remaining), float(traded_by_asset.sum() / available), n_trades


def simulate(overnight, intraday, targets, execution):
    drag = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or drag >= 1.0:
        raise ValueError("Opening costs and slippage must be nonnegative and total under 100%")
    positions = np.zeros(overnight.shape[1])
    cash, previous_total = 1.0, 1.0
    rows = []

    for session, to_open, to_close in zip(
        overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True
    ):
        positions *= to_open
        turnover, n_trades = 0.0, 0
        if session in targets:
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, targets[session], drag
            )
        positions *= to_close
        total = float(positions.sum() + cash)
        rows.append((total / previous_total - 1.0, turnover, n_trades))
        previous_total = total

    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def performance(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualization * volatility),
        "sharpe": float(annualization * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": (
            float(annualization * excess.mean() / excess_volatility) if excess_volatility else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def tracking_error(strategy_returns, benchmark_returns):
    return float((strategy_returns - benchmark_returns).std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR))


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark, risk_free = config["benchmark"], config["risk_free"]
    symbols = [*universe, benchmark, risk_free]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Universe, benchmark and cash proxy must have distinct symbols")
    dates = config["dates"]
    start, is_end, end = map(
        pd.Timestamp, (dates["backtest_start"], dates["is_end"], dates["backtest_end"])
    )
    if not pd.Timestamp(dates["data_start"]) < start < is_end < end:
        raise ValueError("Expected warmup, start, IS end and final session in chronological order")
    exclusive_end = (end + pd.Timedelta(days=1)).date().isoformat()
    raw, fetched_at = fetch_prices(symbols, dates["data_start"], exclusive_end)
    overnight, intraday, returns = prepare_prices(raw, symbols, benchmark)
    if any(date not in returns.index for date in (start, is_end, end)):
        raise ValueError("Configured start, split, or end date missing from Yahoo sessions")
    period_index = returns.loc[start:end].index
    if min(sum(period_index <= is_end), sum(period_index > is_end)) < 2:
        raise ValueError("IS and OOS must each contain at least two daily observations")

    reference_returns = returns.loc[start:end, [benchmark, risk_free]].copy()
    reference_returns.loc[start] = intraday.loc[start, [benchmark, risk_free]] - 1.0
    benchmark_daily = pd.DataFrame(
        {"return": reference_returns[benchmark], "turnover": 0.0, "n_trades": 0}
    )
    benchmark_daily.loc[start, ["turnover", "n_trades"]] = [1.0, 1]
    execution, model = config["execution"], config["model"]
    lag = execution["lag_sessions"]

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 0
    baseline_is = monthly_targets(returns, universe, benchmark, model, lag, start, is_end)
    trials += 1
    for variant in config["robustness"]:
        variant_model = model | variant.get("model", {})
        variant_execution = execution | variant.get("execution", {})
        variant_lag = variant_execution["lag_sessions"]
        targets = baseline_is
        if variant_model != model or variant_lag != lag:
            targets = monthly_targets(
                returns, universe, benchmark, variant_model, variant_lag, start, is_end
            )
        trial = simulate(
            overnight.loc[start:is_end, universe],
            intraday.loc[start:is_end, universe],
            targets,
            variant_execution,
        )
        trials += 1
        trial_metrics = performance(trial, reference_returns[risk_free])
        trial_metrics["tracking_error"] = tracking_error(
            trial["return"], reference_returns.loc[start:is_end, benchmark]
        )
        print(f"  {variant['name']} {json.dumps(trial_metrics, allow_nan=False)}", flush=True)

    # The OOS pass uses the same preset and consumes only past observations at each rebalance.
    oos_start = period_index[period_index > is_end][0]
    targets = baseline_is | monthly_targets(returns, universe, benchmark, model, lag, oos_start, end)
    daily_results = simulate(
        overnight.loc[start:end, universe], intraday.loc[start:end, universe], targets, execution
    )
    if daily_results["n_trades"].sum() <= 0:
        raise RuntimeError("The official strategy generated no simulated trades")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": start.date().isoformat(), "end": end.date().isoformat()},
        "benchmark": {"name": benchmark},
    }
    periods = {"is": slice(start, is_end), "oos": slice(oos_start, end), "full": slice(start, end)}
    for name, period in periods.items():
        daily_period = daily_results.loc[period]
        result[name] = performance(daily_period, reference_returns[risk_free])
        result["benchmark"][name] = performance(benchmark_daily.loc[period], reference_returns[risk_free])
        annual_error = tracking_error(daily_period["return"], reference_returns.loc[period, benchmark])
        print(f"{name.upper()} {json.dumps(result[name], allow_nan=False)} tracking_error={annual_error:.8f}")
        print(f"{benchmark} {name.upper()} {json.dumps(result['benchmark'][name], allow_nan=False)}")

    print("LOOK_AHEAD_CHECK: prior close signals, lagged opening fills, open-only sizing, "
          "ex-date distributions, price-only observations, and IS-only sensitivity")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""Public-data small-cap minimum-variance research backtest."""

import hashlib
import json
import signal
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
WEIGHT_TOLERANCE = 1e-8


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    identity_shrinkage: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.lookback_sessions < 2 or not 0 < self.identity_shrinkage <= 1:
            raise ValueError("Invalid lookback or identity shrinkage")
        if min(self.cost_bps, self.slippage_bps) < 0 or not self.friction < 1:
            raise ValueError("Invalid cost or slippage")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def download_prices(tickers, start, end):
    downloaded = {}
    remaining = tickers
    for attempt in range(3):
        batch = yf.download(
            remaining,
            start=start,
            end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=True,
            ignore_tz=True,
            threads=False,
            progress=False,
            timeout=12,
        )
        if batch is not None and not batch.empty:
            for ticker, close in batch["Close"].items():
                close = close.where(np.isfinite(close) & (close > 0)).dropna()
                if not close.empty:
                    downloaded[ticker] = close
        remaining = [ticker for ticker in tickers if ticker not in downloaded]
        if not remaining:
            break
        if attempt < 2:
            time.sleep(2 ** (attempt + 1))
    if remaining:
        raise RuntimeError(f"yfinance returned no price history for {', '.join(remaining)}")
    return pd.DataFrame(downloaded).sort_index().reindex(columns=tickers)


def load_prices(tickers, start, end, calendar_ticker):
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256(json.dumps([tickers, start, end]).encode()).hexdigest()[:16]
    path = CACHE / f"adjusted_closes_{key}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip()).isoformat()
            prices = pd.read_csv(source, index_col=0, parse_dates=True)
        return prices[tickers], fetched_at

    with TemporaryDirectory(dir=CACHE) as session_cache:
        yf.set_tz_cache_location(session_cache)
        prices = download_prices(tickers, start, end)
    if prices[calendar_ticker].last_valid_index() < pd.Timestamp(end) - pd.Timedelta(days=7):
        raise RuntimeError("The session series ends before the configured backtest end")
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as target:
        temporary = Path(target.name)
        try:
            print(fetched_at, file=target)
            prices.to_csv(target, index_label="date", date_format="%Y-%m-%d")
            target.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return prices, fetched_at


def nearest_correlation(matrix):
    """Higham alternating projections with Dykstra's correction."""
    correction = np.zeros_like(matrix)
    unit_diagonal = matrix.copy()
    positive = matrix
    for _ in range(2_000):
        previous_positive, previous_unit = positive, unit_diagonal
        residual = unit_diagonal - correction
        eigenvalues, eigenvectors = np.linalg.eigh(residual)
        positive = (eigenvectors * eigenvalues.clip(min=0)) @ eigenvectors.T
        correction = positive - residual
        unit_diagonal = positive.copy()
        np.fill_diagonal(unit_diagonal, 1.0)
        change = max(
            np.linalg.norm(positive - previous_positive),
            np.linalg.norm(unit_diagonal - previous_unit),
            np.linalg.norm(positive - unit_diagonal),
        )
        if change <= 1e-9 * np.linalg.norm(unit_diagonal):
            # Rescale the cone projection to preserve both feasibility conditions.
            scale = np.sqrt(positive.diagonal())
            return positive / np.outer(scale, scale)
    raise RuntimeError("Nearest-correlation projection failed to converge")


def long_only_gmv(covariance):
    scaled = covariance / covariance.diagonal().mean()
    equal = np.full(len(scaled), 1.0 / len(scaled))
    fit = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        equal,
        jac=lambda weights: scaled @ weights,
        bounds=[(0.0, 1.0)] * len(equal),
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        },
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not fit.success or not np.isfinite(fit.x).all() or abs(fit.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Minimum-variance optimization failed: {fit.message}")
    weights = np.where(fit.x > WEIGHT_TOLERANCE, fit.x, 0.0)
    return weights / weights.sum()


def make_targets(returns, closes, first, parameters, cfg):
    lag = cfg["signal_lag_sessions"]
    recent = cfg["recent_price_sessions"]
    targets, equal_targets = {}, {}
    incomplete_count = indefinite_count = 0
    for execution in range(first, len(returns), cfg["rebalance_sessions"]):
        stop = execution - lag + 1
        window = returns[stop - parameters.lookback_sessions:stop]
        enough_data = np.isfinite(window).sum(axis=0) >= cfg["min_observations"]
        recent_prices = closes[stop - recent:stop].all(axis=0)
        eligible = np.flatnonzero(enough_data & recent_prices)
        available = window[:, eligible]
        sigma = np.nanstd(available, axis=0)
        moving = sigma > 1e-8
        eligible, available, sigma = eligible[moving], available[:, moving], sigma[moving]
        if not eligible.size:
            raise RuntimeError(f"No eligible ETFs for execution row {execution}")

        observed = np.isfinite(available)
        incomplete_count += int(not observed.all())
        mask = observed.astype(float)
        overlap = mask.T @ mask
        centered = np.where(observed, (available - np.nanmean(available, axis=0)) / sigma, 0.0)
        correlation = np.divide(
            centered.T @ centered, overlap, out=np.zeros_like(overlap), where=overlap > 0
        )
        np.fill_diagonal(correlation, 1.0)
        if np.linalg.eigvalsh(correlation)[0] < -1e-10:
            indefinite_count += 1
            correlation = nearest_correlation(correlation)
        strength = parameters.identity_shrinkage
        cleaned = (1.0 - strength) * correlation + strength * np.eye(len(eligible))
        weights = np.zeros(returns.shape[1])
        weights[eligible] = long_only_gmv(cleaned * np.outer(sigma, sigma))
        targets[execution] = weights
        equal = np.zeros_like(weights)
        equal[eligible] = 1.0 / len(eligible)
        equal_targets[execution] = equal

    diagnostics = {"signals": len(targets), "incomplete": incomplete_count,
                   "indefinite_before_shrinkage": indefinite_count}
    return targets, equal_targets, diagnostics


def rebalance_weights(current, target, friction):
    # Solve for the fraction remaining after fees when target weights sum to one.
    lower, upper = 0.0, 1.0
    for _ in range(45):
        fraction = (lower + upper) / 2
        traded = np.abs(fraction * target - current).sum()
        if fraction + friction * traded > 1.0:
            upper = fraction
        else:
            lower = fraction
    retained = (lower + upper) / 2
    trades = np.abs(retained * target - current)
    return friction * trades.sum(), trades


def simulate(index, marks, closes, first, targets, friction, max_gap):
    weights = np.zeros(marks.shape[1])
    cash = 1.0
    stale = np.zeros(len(weights), dtype=int)
    rows = []
    skipped = 0
    for day in range(first, len(index)):
        stale = np.where(closes[day], 0, stale + 1)
        invested = weights > 0
        if (invested & (stale > max_gap)).any():
            raise RuntimeError(f"Missing marks for an active position through {index[day].date()}")

        moved = weights * (1.0 + marks[day])
        before_fees = cash + moved.sum()
        weights = moved / before_fees
        cash /= before_fees
        drag, turnover, trade_count = 0.0, 0.0, 0
        if day in targets:
            target = targets[day]
            if np.all(closes[day, invested | (target > 0)]):
                drag, trades = rebalance_weights(weights, target, friction)
                turnover = trades.sum()
                trade_count = int(np.count_nonzero(trades > WEIGHT_TOLERANCE))
                weights, cash = target, 0.0
            else:
                skipped += 1
        rows.append((before_fees * (1.0 - drag) - 1.0, turnover, trade_count))
    return pd.DataFrame(rows, index=index[first:], columns=["return", "turnover", "n_trades"]), skipped


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.reindex(returns.index)
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)

    def sharpe(series):
        deviation = series.std(ddof=1)
        return float(annualizer * series.mean() / deviation) if deviation > 0 else None

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * annualizer),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {"is": metrics(daily_results.loc[in_sample], risk_free),
            "oos": metrics(daily_results.loc[~in_sample], risk_free),
            "full": metrics(daily_results, risk_free)}


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    official = Parameters(**cfg["parameters"])
    variants = {label: replace(official, **changes) for label, changes in cfg["robustness"].items()}
    if len({official, *variants.values()}) != 1 + len(variants):
        raise ValueError("Configurations must specify distinct parameter combinations")
    if not (1 <= cfg["signal_lag_sessions"] and 1 <= cfg["rebalance_sessions"]
            and 2 <= cfg["recent_price_sessions"] and 2 <= cfg["min_observations"]
            and 0 <= cfg["max_mark_gap_sessions"]):
        raise ValueError("Invalid session settings")

    universe = cfg["universe"]
    calendar, risk_ticker = cfg["calendar_ticker"], cfg["risk_free_ticker"]
    tickers = list(dict.fromkeys([*universe, calendar, risk_ticker]))
    if len(set(universe)) != len(universe) or risk_ticker in universe:
        raise ValueError("Use a unique universe without the cash reference ticker")
    start, is_end, end = map(pd.Timestamp, [cfg["backtest_start"], cfg["is_end"], cfg["backtest_end"]])
    if not pd.Timestamp(cfg["data_start"]) < start <= is_end < end:
        raise ValueError("Invalid backtest dates")

    prices, fetched_at = load_prices(tickers, cfg["data_start"], cfg["backtest_end"], calendar)
    prices = prices.loc[prices[calendar].notna() & (prices.index <= end)]
    index = prices.index
    first, split = index.searchsorted(start), index.searchsorted(is_end, side="right")
    required_history = max(
        cfg["recent_price_sessions"], *(params.lookback_sessions for params in [official, *variants.values()])
    )
    if (first < required_history + cfg["signal_lag_sessions"]
            or split - first < 2 or len(index) - split < 2):
        raise RuntimeError("Price history is insufficient for warm-up, IS, or OOS")
    risk_free = prices[risk_ticker].pct_change(fill_method=None)
    if not np.isfinite(risk_free.iloc[first:]).all():
        raise RuntimeError(f"Incomplete {risk_ticker} cash reference in the backtest")

    sample_prices = prices[universe]
    returns = sample_prices.pct_change(fill_method=None).to_numpy()
    closes = sample_prices.notna().to_numpy()
    marks = sample_prices.ffill().pct_change(fill_method=None).fillna(0.0).to_numpy()
    max_gap = cfg["max_mark_gap_sessions"]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    param_combos_tried = 0
    for label, variant in variants.items():
        param_combos_tried += 1
        targets, _, _ = make_targets(returns[:split], closes[:split], first, variant, cfg)
        results, _ = simulate(index[:split], marks[:split], closes[:split], first, targets,
                              variant.friction, max_gap)
        print(f"  {label} {json.dumps(cfg['robustness'][label])} "
              f"{json.dumps(metrics(results, risk_free), allow_nan=False)}", flush=True)

    param_combos_tried += 1
    targets, equal_targets, diagnostics = make_targets(returns, closes, first, official, cfg)
    daily_results, skipped = simulate(index, marks, closes, first, targets, official.friction, max_gap)
    equal_results, equal_skipped = simulate(index, marks, closes, first, equal_targets,
                                            official.friction, max_gap)
    official_periods = period_metrics(daily_results, risk_free, is_end)
    benchmark = {"name": "Equal weight of eligible ETFs", **period_metrics(equal_results, risk_free, is_end)}
    data_range = {"start": str(index[first].date()), "end": str(index[-1].date())}
    print(f"PARAM_COMBOS_TRIED: {param_combos_tried}")
    print(f"PAIRWISE_DIAGNOSTICS: {json.dumps(diagnostics)}")
    print(f"SKIPPED_REBALANCES: strategy={skipped} benchmark={equal_skipped}")
    for label, values in official_periods.items():
        print(f"{label.upper()} STRATEGY: {json.dumps(values, allow_nan=False)}")
        print(f"{label.upper()} BENCHMARK: {json.dumps(benchmark[label], allow_nan=False)}")
    result = {"strategy": cfg["strategy"], "data_range": data_range,
              **official_periods, "benchmark": benchmark}
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


def runtime_limit(_signum, _frame):
    raise SystemExit("Backtest exceeded the 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, runtime_limit)
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

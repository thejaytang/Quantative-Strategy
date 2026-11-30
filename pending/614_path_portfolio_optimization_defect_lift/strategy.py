"""Long-only ETF study of symmetric second-order signature coordinates.

Paper: Miquel Noguer i Alonso (2026), https://arxiv.org/abs/2608.02355
Research implementations consulted for ideas, with independently written code:
https://github.com/owenfutter/signature_trading (no explicit license)
https://github.com/janka-moeller/Sig-SPT (no explicit license)
Related references: https://github.com/GeNiN01/Signature-Based-Portfolio-Allocation
https://github.com/gaetanX21/sig-trading and https://pypi.org/project/iisignature/
"""

import argparse
import gzip
import hashlib
import json
import signal
import sys
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yfinance as yf
import yaml
from scipy.linalg import solve
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
TRADING_DAYS = 252
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    signature_order: int
    training_sessions: int
    horizon_sessions: int
    risk_aversion: float
    max_weight: float


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def charge(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def validate_bars(bars, symbols, history_start, end):
    columns = pd.MultiIndex.from_product((FIELDS, symbols))
    bars = bars.reindex(columns=columns).sort_index().loc[history_start:end]
    if (bars.empty or bars.index.has_duplicates or bars.index[0] != history_start
            or bars.index[-1] != end):
        raise ValueError("Expected complete, unique sessions with the configured first and last dates")
    if (bars.index.to_series().diff() > pd.Timedelta(days=5)).any():
        raise ValueError("Unexpected gap in daily history")

    for field in FIELDS:
        frame = bars[field]
        invalid = ~np.isfinite(frame) | (frame < 0)
        if field in ("Open", "Close"):
            invalid |= frame == 0
        missing = invalid.sum()
        if missing.any():
            raise ValueError(f"Invalid {field} rows by symbol: {missing[missing > 0].to_dict()}")
    return bars


def get_bars(symbols, history_start, end, refresh):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request = ["yfinance_split_adjusted_actions_v1", symbols, str(history_start.date()), str(end.date())]
    key = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:20]
    snapshot = cache_dir / f"yahoo_daily_{key}.csv.gz"

    if snapshot.exists() and not refresh:
        with gzip.open(snapshot, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
                               float_precision="round_trip")
        if fetched_at.tzinfo is None:
            raise ValueError("The snapshot timestamp must include a time zone")
        return validate_bars(bars, symbols, history_start, end), fetched_at

    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as temp_dir:
        yf.set_tz_cache_location(temp_dir)
        for threads in (8, False):
            bars = yf.download(
                symbols, start=history_start.date(), end=(end + pd.Timedelta(days=1)).date(),
                interval="1d", group_by="column", multi_level_index=True, ignore_tz=True,
                auto_adjust=False, actions=True, repair=False, timeout=12, threads=threads,
                progress=False,
            )
            try:
                bars = validate_bars(bars, symbols, history_start, end)
                break
            except ValueError as exc:
                if not threads:
                    raise RuntimeError(f"Could not obtain a complete yfinance snapshot: {exc}") from exc
                print(f"Retrying Yahoo Finance download: {exc}", file=sys.stderr, flush=True)

    fetched_at = datetime.now(timezone.utc).replace(microsecond=0)
    with NamedTemporaryFile(dir=cache_dir, delete=False) as staging:
        pending = Path(staging.name)
    try:
        with gzip.open(pending, "wt", encoding="utf-8") as target:
            target.write(fetched_at.isoformat() + "\n")
            bars.to_csv(target, index_label="Date", float_format="%.17g")
        pending.replace(snapshot)
    finally:
        pending.unlink(missing_ok=True)
    return bars, fetched_at


def total_return_prices(bars):
    # Yahoo normalizes both quotes and payouts to the split-adjusted unit.
    opens = bars["Open"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    reinvestment = (1.0 + distributions / opens).cumprod()
    return opens * reinvestment, bars["Close"] * reinvestment


def signature_features(closes, model):
    log_closes = np.log(closes)
    lag = model.lookback_sessions
    increment = log_closes[lag:] - log_closes[:-lag]
    if model.signature_order == 1:
        return increment
    row, col = np.triu_indices(closes.shape[1])
    symmetric = 0.5 * increment[:, row] * increment[:, col]
    return np.column_stack((increment, symmetric))


def estimate_moments(train_features, train_returns, current_features):
    """Estimate a shrinkage-based linear projection and marginal return risk."""
    sample = np.column_stack((train_features, train_returns))
    center = sample.mean(axis=0)
    scale = sample.std(axis=0)
    if np.any(scale <= 1e-12):
        raise ValueError("A training coordinate has no usable variance")
    normalized = (sample - center) / scale
    covariance = LedoitWolf(assume_centered=True).fit(normalized).covariance_

    p = train_features.shape[1]
    current = (current_features - center[:p]) / scale[:p]
    coefficients = solve(covariance[:p, :p], covariance[:p, p:], assume_a="pos")
    return_scale = scale[p:]
    expected = center[p:] + (current @ coefficients) * return_scale
    risk = covariance[p:, p:] * np.outer(return_scale, return_scale)
    return expected, risk


def optimize_weights(expected, risk, model):
    size = expected.size
    scaled_risk = 100 * model.risk_aversion * risk
    scaled_expected = 100 * expected

    def objective(weights):
        risk_gradient = scaled_risk @ weights
        return (0.5 * weights @ risk_gradient - scaled_expected @ weights,
                risk_gradient - scaled_expected)

    result = minimize(
        objective, np.full(size, 1.0 / size), jac=True, method="SLSQP",
        bounds=[(0.0, model.max_weight)] * size,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if (not result.success or not np.isfinite(result.x).all()
            or abs(result.x.sum() - 1.0) > 1e-8):
        raise RuntimeError(f"Mean–variance optimization failed: {result.message}")
    weights = np.clip(result.x, 0, model.max_weight)
    return weights / weights.sum()


def build_targets(opens, closes, start, split, model, execution):
    dates = closes.index
    prices_at_open = opens.to_numpy()
    features = signature_features(closes.to_numpy(), model)
    lookback = model.lookback_sessions
    horizon = model.horizon_sessions
    lag = execution.signal_lag_sessions
    start_at = dates.searchsorted(start)
    split_at = dates.searchsorted(split)
    months = dates.to_period("M")
    cutoffs = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for cutoff in cutoffs:
        fill = cutoff + lag
        if fill < start_at or fill >= len(dates):
            continue

        latest_origin = cutoff - lag - horizon
        first_origin = latest_origin - model.training_sessions + 1
        if first_origin < lookback:
            raise ValueError(f"Insufficient training history for {dates[fill].date()}")
        origins = np.arange(first_origin, latest_origin + 1)
        entries = origins + lag
        exits = entries + horizon
        eligible = (entries >= split_at) | (exits < split_at)
        train_returns = prices_at_open[exits[eligible]] / prices_at_open[entries[eligible]] - 1.0
        expected, risk = estimate_moments(
            features[origins[eligible] - lookback], train_returns, features[cutoff - lookback],
        )
        targets[dates[fill]] = optimize_weights(expected, risk, model)
    if not targets:
        raise ValueError("No executions scheduled for the requested evaluation dates")
    return targets


def rebalance(units, price_open, cash, weights, charge):
    positions = units * price_open
    opening_value = positions.sum() + cash
    # Find a funded post-fee invested amount for the target mix.
    low, high = 0.0, opening_value
    for _ in range(54):
        invested = (low + high) / 2.0
        traded = np.abs(invested * weights - positions).sum()
        if invested + charge * traded <= opening_value:
            low = invested
        else:
            high = invested

    # Leave a rounding margin so summation and unit conversion stay funded.
    units_after = (low * (1.0 - 1e-14) * weights) / price_open
    positions_after = units_after * price_open
    changes = np.abs(positions_after - positions)
    traded = changes.sum()
    cash_after = opening_value - (positions_after.sum() + charge * traded)
    if cash_after < 0:
        raise RuntimeError("Opening rebalance exceeded available cash")
    return units_after, cash_after, traded / opening_value, int((changes > opening_value * 1e-12).sum())


def simulate(opens, closes, targets, execution):
    units = np.zeros(opens.shape[1])
    cash = value = 1.0
    records = []
    for date, price_open, price_close in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover = trades = 0
        if date in targets:
            units, cash, turnover, trades = rebalance(units, price_open, cash, targets[date], execution.charge)
        next_value = units @ price_close + cash
        records.append((next_value / value - 1.0, turnover, trades))
        value = next_value
    return pd.DataFrame(records, index=opens.index, columns=["returns", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["returns"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    path = np.append(1.0, np.cumprod(1.0 + returns))

    def sharpe(sample):
        volatility = sample.std(ddof=1)
        if volatility > 0:
            return float(np.sqrt(TRADING_DAYS) * sample.mean() / volatility)
        return None

    return {
        "cagr": float(path[-1] ** (TRADING_DAYS / len(returns)) - 1.0),
        "ann_vol": float(np.sqrt(TRADING_DAYS) * returns.std(ddof=1)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def all_periods(daily_results, risk_free, split):
    dates = daily_results.index
    return {
        "is": metrics(daily_results.loc[dates < split], risk_free),
        "oos": metrics(daily_results.loc[dates >= split], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def output(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Fetch a new Yahoo Finance snapshot")
    args = parser.parse_args()
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    assets = cfg["universe"]
    benchmark = cfg["benchmark"]
    cash_proxy = cfg["risk_free"]
    symbols = assets + [benchmark, cash_proxy]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Asset and comparison symbols must be distinct")
    history_start, start, split, end = (pd.Timestamp(cfg[key]) for key in ("history_start", "start", "oos_start", "end"))
    if not history_start < start < split < end:
        raise ValueError("Expected history_start < start < oos_start < end")

    model = Model(**cfg["model"])
    execution = Execution(**cfg["execution"])
    if (model.signature_order != 2 or model.horizon_sessions < 1 or model.training_sessions < 30
            or not 1.0 / len(assets) <= model.max_weight <= 1.0 or not model.risk_aversion > 0):
        raise ValueError("Invalid signature order, training size, horizon, or portfolio constraints")
    if execution.signal_lag_sessions < 2:
        raise ValueError("Use at least one complete publication buffer session before the fill open")
    multiplier = cfg["robustness"]["cost_multiplier"]
    lookbacks = cfg["robustness"]["lookback_sessions"]
    if (len(lookbacks) < 2 or min(model.lookback_sessions, *lookbacks) <= 0
            or len(set(lookbacks + [model.lookback_sessions])) != len(lookbacks) + 1
            or not multiplier > 1 or min(execution.cost_bps, execution.slippage_bps) < 0
            or not 0 < execution.charge * multiplier < 1):
        raise ValueError("Use distinct positive lookbacks and a positive, higher cost stress below 100%")

    expensive = replace(execution, cost_bps=execution.cost_bps * multiplier,
                        slippage_bps=execution.slippage_bps * multiplier)
    cases = [(f"lookback_sessions={days}", replace(model, lookback_sessions=days), execution)
             for days in lookbacks]
    cases += [("signature_order=1", replace(model, signature_order=1), execution),
              (f"cost_bps={expensive.cost_bps:g}, slippage_bps={expensive.slippage_bps:g}", model, expensive)]

    bars, fetched_at = get_bars(symbols, history_start, end, args.refresh)
    opens, closes = total_return_prices(bars)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward total-return reinvestment at ex-date open",
          flush=True)
    risk_free = closes[cash_proxy].pct_change(fill_method=None)
    asset_opens, asset_closes = opens[assets], closes[assets]
    in_sample = opens.index < split
    is_opens, is_closes = asset_opens.loc[in_sample], asset_closes.loc[in_sample]

    print("ROBUSTNESS (IS only)", flush=True)
    for label, variant, fills in cases:
        targets = build_targets(is_opens, is_closes, start, split, variant, fills)
        daily = simulate(is_opens.loc[start:], is_closes.loc[start:], targets, fills)
        output(label, metrics(daily, risk_free.loc[in_sample]))

    targets = build_targets(asset_opens, asset_closes, start, split, model, execution)
    official_daily = simulate(asset_opens.loc[start:], asset_closes.loc[start:], targets, execution)
    first_fill = next(iter(targets))
    benchmark_daily = simulate(opens.loc[start:, [benchmark]], closes.loc[start:, [benchmark]],
                               {first_fill: np.ones(1)}, execution)
    equal_weights = np.full(len(assets), 1.0 / len(assets))
    equal_daily = simulate(asset_opens.loc[start:], asset_closes.loc[start:],
                           dict.fromkeys(targets, equal_weights), execution)

    official_stats = all_periods(official_daily, risk_free, split)
    benchmark_stats = all_periods(benchmark_daily, risk_free, split)
    equal_stats = all_periods(equal_daily, risk_free, split)
    if any(period["n_trades"] == 0 for period in official_stats.values()):
        raise RuntimeError("Expected official simulated trades in each period")
    data_range = f"{official_daily.index[0].date()} to {official_daily.index[-1].date()}"
    print(f"OFFICIAL {cfg['strategy']} | {data_range} | OOS starts {split.date()}", flush=True)
    for period in ("is", "oos", "full"):
        output(f"{period.upper()} strategy", official_stats[period])
        output(f"{period.upper()} {benchmark} buy and hold", benchmark_stats[period])
        output(f"{period.upper()} equal weight", equal_stats[period])

    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}", flush=True)
    output("RESULTS_JSON", {
        "strategy": cfg["strategy"], "data_range": data_range, **official_stats,
        "benchmark": {"name": f"{benchmark} buy and hold", **benchmark_stats},
    })


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()

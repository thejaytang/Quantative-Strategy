"""Monthly cross-asset CARA allocation with Wishart covariance uncertainty.

Markov and Markov (2023), equations 36–37: https://arxiv.org/abs/2311.07478
https://arxiv.org/pdf/2311.07478
Riskfolio-Lib (BSD-3-Clause), estimation and optimization design reference:
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
skfolio (BSD-3-Clause), covariance uncertainty and walk-forward design references:
https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/convex/_mean_risk.py
https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/optimization/convex/_base.py
https://github.com/skfolio/skfolio/blob/main/README.rst
https://github.com/skfolio/skfolio/blob/main/LICENSE
https://pypi.org/project/skfolio/
QuantConnect portfolio construction tutorial, signal and execution design reference:
https://www.quantconnect.com/docs/v1/algorithm-framework/portfolio-construction
The implementation was written independently.
"""

import gzip
import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close, causal total return with distributions reinvested at the ex-date open"
)
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


@dataclass(frozen=True)
class Model:
    lookback: int
    risk_aversion: float
    wishart_df: float
    quadratic: bool = False


def load_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    for name in ("data_start", "start", "is_end", "end"):
        config[name] = pd.Timestamp(config[name])
    if not config["data_start"] < config["start"] <= config["is_end"] < config["end"]:
        raise ValueError("Expected data_start < start <= is_end < end")
    universe = config["universe"]
    if (
        len(set(universe)) != len(universe)
        or len(universe) < 2
        or any(not re.fullmatch(r"[A-Z]{1,8}", name) for name in universe)
        or config["excess_reference"] != "BIL"
        or "BIL" in universe
    ):
        raise ValueError("Use distinct ETF tickers and a separate BIL excess reference")
    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("The signal lag must be at least one whole session")
    rates = [config["cost_bps"], config["slippage_bps"]]
    if not all(0 <= rate < 10_000 for rate in rates) or sum(rates) >= 10_000:
        raise ValueError("Each cost must be nonnegative and their sum below 10,000 bps")
    return config


def validate_bars(bars, tickers, start, end):
    expected_columns = pd.MultiIndex.from_product([FIELDS, tickers])
    bars = bars.reindex(columns=expected_columns)
    if (
        bars.empty
        or not bars.index.is_monotonic_increasing
        or not bars.index.is_unique
        or not start <= bars.index[0] <= start + pd.Timedelta(days=7)
        or not end - pd.Timedelta(days=7) <= bars.index[-1] <= end
        or not np.isfinite(bars.to_numpy()).all()
        or (bars[["Open", "Close"]] <= 0).any().any()
        or (bars[["Dividends", "Capital Gains", "Stock Splits"]] < 0).any().any()
    ):
        raise ValueError("Incomplete or invalid Yahoo ETF history for the configured dates")
    return bars


def load_bars(tickers, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    symbols = "-".join(sorted(tickers))
    path = cache / f"yahoo_v1_{symbols}_{start.date()}_{end.date()}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as cached:
            fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
            bars = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        return validate_bars(bars, tickers, start, end), fetched_at

    # Keep the download library's temporary state out of the saved price snapshot.
    with TemporaryDirectory(prefix=".yfinance-", dir=cache) as session_dir:
        yf.set_tz_cache_location(session_dir)
        data = yf.download(
            tickers, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", auto_adjust=False, actions=True, repair=False,
            progress=False, group_by="column", multi_level_index=True,
            threads=True, timeout=12,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    data.index = pd.DatetimeIndex(data.index).tz_localize(None).normalize()
    bars = data.reindex(columns=pd.MultiIndex.from_product([FIELDS, tickers]))
    bars["Capital Gains"] = bars["Capital Gains"].fillna(0.0)
    bars = validate_bars(bars, tickers, start, end)
    with NamedTemporaryFile(dir=cache, delete=False) as pending:
        temp_path = Path(pending.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as cached:
            cached.write(fetched_at + "\n")
            bars.to_csv(cached)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return bars, fetched_at


def total_return_multipliers(bars):
    opens, closes = bars["Open"], bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    # Yahoo prices and distributions already share a split-adjusted per-share basis.
    # Old exposure receives the distribution at the ex-date open, before rebalancing.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    splits = bars["Stock Splits"]
    split_events = splits.gt(0) & splits.ne(1) & overnight.notna()
    gaps = opens / closes.shift(1)
    corrected_gaps = gaps * splits.where(split_events, 1)
    if (split_events & (abs(np.log(corrected_gaps)) < abs(np.log(gaps)))).any().any():
        raise ValueError("An apparent unadjusted split requires review of the Yahoo data")
    return overnight, intraday


def target_weights(window, model):
    count, assets = window.shape
    a, alpha = model.risk_aversion, model.wishart_df
    if count != model.lookback or count <= assets or not np.isfinite(window).all():
        raise ValueError("Insufficient trailing observations for the configured lookback")
    if not np.isfinite([a, alpha]).all() or a <= 0 or alpha <= assets - 1:
        raise ValueError("Expected positive risk aversion and Wishart df > assets - 1")

    mean = window.mean(axis=0) * SESSIONS_PER_YEAR
    covariance = np.cov(window, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    mean_error = covariance.diagonal() * (SESSIONS_PER_YEAR / count)
    scale = a * a / alpha
    buffer = 1e-5

    def objective(weights):
        risk_direction = covariance @ weights
        variance = weights @ risk_direction
        error_direction = mean_error * weights
        loss = -(mean @ weights) + (a / 2) * (weights @ error_direction)
        gradient = -mean + a * error_direction
        if model.quadratic:
            return loss + (a / 2) * variance, gradient + a * risk_direction
        ratio = scale * variance
        margin = 1 - ratio
        safe_margin = max(margin, buffer)
        # SLSQP may try infeasible points. Continue the penalty tangentially there.
        log_margin = np.log1p(-min(ratio, 1 - buffer)) + (margin - safe_margin) / buffer
        loss -= (alpha / (2 * a)) * log_margin
        gradient += (a / safe_margin) * risk_direction
        return loss, gradient

    constraints = [
        {"type": "ineq", "fun": lambda w: 1 - w.sum(), "jac": lambda w: -np.ones_like(w)}
    ]
    if not model.quadratic:
        constraints.append({
            "type": "ineq",
            "fun": lambda w: 1 - buffer - scale * (w @ covariance @ w),
            "jac": lambda w: -2 * scale * (covariance @ w),
        })
    result = minimize(
        objective, np.zeros(assets), jac=True, method="SLSQP", bounds=[(0.0, 1.0)] * assets,
        constraints=constraints, options={"ftol": 1e-11, "maxiter": 200},
    )
    weights = result.x
    if not result.success or not np.isfinite(weights).all() or weights.sum() > 1 + 1e-8:
        raise RuntimeError(f"Allocation optimizer failed ({result.message})")
    # Clear solver roundoff at the bounds before deriving cash.
    weights = np.where(weights > 1e-12, weights, 0.0)
    weights /= max(1.0, weights.sum())
    if not model.quadratic and 1 - scale * (weights @ covariance @ weights) < buffer / 2:
        raise RuntimeError("Allocation is outside the logarithm domain")
    return weights


def rebalance_at_open(positions, cash, target, rate):
    """Use opening notionals to solve for target weights after both fill charges."""
    before = positions.sum() + cash
    current = positions / before

    def funding(fraction):
        return fraction - 1 + rate * np.abs(fraction * target - current).sum()

    fraction = brentq(funding, 0.0, 1.0, xtol=1e-14)
    new_positions = (before * fraction) * target
    activity = np.abs(new_positions - positions)
    charges = rate * activity.sum()
    remaining_cash = before - new_positions.sum() - charges
    if remaining_cash < -1e-12 * before or not np.isfinite(remaining_cash):
        raise RuntimeError("The opening fills exceed available cash")
    trades = int(np.count_nonzero(activity > 1e-10 * before))
    return new_positions, max(0.0, remaining_cash), activity.sum() / before, trades


def simulate(overnight, intraday, config, model=None):
    index = overnight.index
    close_returns = (overnight * intraday - 1).to_numpy()
    first = index.searchsorted(config["start"])
    lag = config["signal_lag_sessions"]
    if first < lag + (model.lookback if model else 1) or first >= len(index):
        raise ValueError("The sample needs more pre-start trading sessions")

    rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    months = index.to_period("M")
    opening_moves, closing_moves = overnight.to_numpy(), intraday.to_numpy()
    assets = overnight.shape[1]
    equal = np.full(assets, 1.0 / assets)
    positions = np.zeros(assets)
    cash = prior_value = 1.0
    daily_results = []
    for day in range(first, len(index)):
        positions *= opening_moves[day]
        turnover = 0.0
        trades = 0
        if day == first or months[day] != months[day - 1]:
            if model:
                signal_end = day - lag + 1
                window = close_returns[signal_end - model.lookback:signal_end]
                try:
                    target = target_weights(window, model)
                except (RuntimeError, ValueError) as exc:
                    raise RuntimeError(f"Signal on {index[signal_end - 1].date()}: {exc}") from exc
            else:
                target = equal
            positions, cash, turnover, trades = rebalance_at_open(positions, cash, target, rate)
        positions *= closing_moves[day]
        value = positions.sum() + cash
        daily_results.append((value / prior_value - 1, turnover, trades))
        prior_value = value
    return pd.DataFrame(daily_results, index=index[first:], columns=["return", "turnover", "trades"])


def metrics(daily_results, reference, price_dates):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reporting period needs at least two sessions")
    excess = returns - reference.loc[returns.index]
    wealth = np.r_[1.0, np.cumprod(1 + returns.to_numpy())]
    prior_date = price_dates[price_dates.get_loc(returns.index[0]) - 1]
    years = (returns.index[-1] - prior_date).days / 365.2425
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, reference, price_dates, split):
    return {
        "is": metrics(daily_results.loc[:split], reference, price_dates),
        "oos": metrics(daily_results.loc[daily_results.index > split], reference, price_dates),
        "full": metrics(daily_results, reference, price_dates),
    }


def main():
    config = load_config()
    tickers = [*config["universe"], config["excess_reference"]]
    bars, fetched_at = load_bars(tickers, config["data_start"], config["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    overnight, intraday = total_return_multipliers(bars)
    reference = (overnight * intraday - 1)[config["excess_reference"]]
    overnight, intraday = overnight[config["universe"]], intraday[config["universe"]]
    model = Model(**config["model"])
    split = config["is_end"]
    official = simulate(overnight, intraday, config, model)
    performance = period_metrics(official, reference, bars.index, split)
    if performance["full"]["n_trades"] <= 0:
        raise RuntimeError("The official configuration generated no fills")
    benchmark = period_metrics(simulate(overnight, intraday, config), reference, bars.index, split)
    for period, values in performance.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    print("BENCHMARK (monthly equal weight): " + json.dumps(benchmark, allow_nan=False))

    variants = {
        f"{key}={value:g}": replace(model, **{key: value})
        for key in ("risk_aversion", "wishart_df")
        for value in config["robustness"][key]
    }
    variants["quadratic_limit"] = replace(model, quadratic=True)
    variants = {label: variant for label, variant in variants.items() if variant != model}
    print("ROBUSTNESS (IS only):")
    overnight_is, intraday_is = overnight.loc[:split], intraday.loc[:split]
    tried = 1
    for label, variant in variants.items():
        trial = simulate(overnight_is, intraday_is, config, variant)
        print(f"  {label}: {json.dumps(metrics(trial, reference.loc[:split], bars.index), allow_nan=False)}")
        tried += 1
    print(f"PARAM_COMBOS_TRIED: {tried}")
    print("回测状态：已回测，待审查")
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **performance,
        "benchmark": {"name": "monthly_equal_weight", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

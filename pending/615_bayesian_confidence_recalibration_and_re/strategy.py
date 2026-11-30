"""C206. Gaussian posterior confidence recalibration for sector ETFs.

Paper: https://arxiv.org/abs/2609.03741 (Han Yanç, 2026).
Open-source references, ideas only. No source code was copied.
https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/expected_returns/_shrunk_mu.py (BSD-3-Clause)
https://pypi.org/project/skfolio/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py (BSD-3-Clause)
https://pypi.org/project/riskfolio-lib/
https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def validate_config(config):
    model = config["model"]
    tickers = [*config["universe"], config["reserve"], config["benchmark"]]
    if len(config["universe"]) < 2 or len(tickers) != len(set(tickers)):
        raise ValueError("Use distinct sector, reserve, and benchmark tickers.")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key])
        for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Expected warmup, IS, and OOS in chronological order.")
    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("The signal lag must be at least one session.")
    if not all(0 <= config[key] < 5000 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Cost and slippage must each be in [0, 5000) bps.")
    for key in ("lookback_sessions", "horizon_sessions"):
        if type(model[key]) is not int or model[key] < 2:
            raise ValueError(f"{key} must be an integer of at least two sessions.")
    months = model["vintage_reset_months"]
    if not months or any(type(month) is not int or not 1 <= month <= 12 for month in months):
        raise ValueError("Specify at least one valid vintage reset month.")
    positive = ("covariance_shrinkage", "max_prior_sessions", "confidence_z", "risk_aversion")
    if any(not np.isfinite(model[key]) or model[key] <= 0 for key in positive):
        raise ValueError("Model scales must be positive and finite.")
    if model["covariance_shrinkage"] > 1:
        raise ValueError("Covariance shrinkage cannot exceed one.")
    if not 0 <= model["weight_change_penalty"] < np.inf:
        raise ValueError("The weight change penalty must be nonnegative and finite.")
    widths = config["robustness"]["confidence_z"]
    if (len(widths) < 2 or len(set(widths)) != len(widths)
            or any(not 0 < z < np.inf or z == model["confidence_z"] for z in widths)):
        raise ValueError("Specify at least two distinct positive sensitivity widths.")
    return tickers, data_start, start, is_end, end


def check_prices(bars, tickers, start, end):
    fields = pd.MultiIndex.from_product([["Open", "Close"], tickers])
    if not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing.")
    bars = bars.reindex(columns=fields)
    if (bars.empty or not np.isfinite(bars.to_numpy()).all()
            or (bars.to_numpy() <= 0).any()):
        raise ValueError("The adjusted price panel is incomplete or invalid.")
    tolerance = pd.Timedelta(days=7)
    if not (start <= bars.index[0] <= start + tolerance
            and end - tolerance <= bars.index[-1] <= end):
        raise ValueError("The price panel does not cover the requested date range.")
    if (bars.index[1:] - bars.index[:-1] > tolerance).any():
        raise ValueError("A gap in the price panel exceeds seven calendar days.")
    return bars


def load_prices(tickers, start, end):
    request = json.dumps(["yfinance 1d auto_adjust Open Close", tickers, str(start), str(end)])
    digest = hashlib.sha256(request.encode()).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"prices_{digest}.csv"
    if not path.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=CACHE) as working:
            yf.set_tz_cache_location(working)
            bars = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=True, ignore_tz=True, keepna=True,
                group_by="column", multi_level_index=True, progress=False,
                threads=4, timeout=12,
            )
            if bars is None:
                raise RuntimeError("yfinance returned no market data.")
            bars = check_prices(bars, tickers, start, end)
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            staged = Path(working) / "prices.csv"
            with staged.open("w", encoding="utf-8") as handle:
                handle.write(f"{fetched_at}\n")
                bars.to_csv(handle)
            staged.replace(path)

    with path.open(encoding="utf-8") as handle:
        fetched_at = handle.readline().strip()
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError("Cache fetch timestamp must include a time zone.")
        bars = pd.read_csv(handle, header=[0, 1], index_col=0, parse_dates=[0])
    return check_prices(bars, tickers, start, end), fetched_at


def fit_vintage(seed, model):
    """Fit a common-location Gaussian prior and freeze the likelihood covariance."""
    rows, assets = seed.shape
    covariance = np.cov(seed, rowvar=False, ddof=1)
    shrinkage = model["covariance_shrinkage"]
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    np.linalg.cholesky(covariance)
    sample_mean = seed.mean(axis=0)
    ones = np.ones(assets)
    precision_ones = np.linalg.solve(covariance, ones)
    center = (precision_ones @ sample_mean) / precision_ones.sum()
    residual = sample_mean - center
    dispersion = (residual @ np.linalg.solve(covariance, residual)) / (assets - 1)
    prior_count = 1.0 / max(dispersion - 1.0 / rows, 1.0 / model["max_prior_sessions"])
    return covariance, seed.sum(axis=0) + prior_count * center, rows + prior_count


def target_weights(mean, covariance, effective_count, seed_count, previous, model, inherited):
    """Optimize against the lower face of the drift box over long-only weights."""
    posterior_variances = np.diag(covariance) / effective_count
    half_width = model["confidence_z"] * np.sqrt(posterior_variances)
    if inherited:
        # At fixed likelihood covariance V_t is V_seed times seed_count / effective_count.
        half_width *= np.sqrt(seed_count / effective_count)
    worst_mean = SESSIONS_PER_YEAR * (mean - half_width)
    predictive = covariance * (1 + model["horizon_sessions"] / effective_count)
    risk = SESSIONS_PER_YEAR * model["risk_aversion"] * predictive
    penalty = model["weight_change_penalty"]

    def objective(weights):
        change = weights - previous
        return 0.5 * (weights @ risk @ weights + penalty * (change @ change)) - worst_mean @ weights

    def gradient(weights):
        return risk @ weights + penalty * (weights - previous) - worst_mean

    result = minimize(
        objective, previous, jac=gradient, method="SLSQP", bounds=[(0, 1)] * len(mean),
        constraints={"type": "ineq", "fun": lambda w: 1.0 - w.sum(),
                     "jac": lambda w: -np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Sector weight optimization failed: {result.message}")
    sectors = np.maximum(result.x, 0.0)
    sectors /= max(1.0, sectors.sum())
    return np.append(sectors, max(0.0, 1.0 - sectors.sum()))


def fill_at_open(open_positions, cash, weights, rate):
    """Size fractional exposures at the open with both sides of friction funded."""
    before = open_positions.sum() + cash
    current = open_positions / before

    def budget(post_fraction):
        return post_fraction + rate * np.abs(post_fraction * weights - current).sum() - 1

    post_fraction = brentq(budget, 0.0, 1.0, xtol=1e-14)
    filled = weights * (post_fraction * before)
    changes = filled - open_positions
    turnover = float(np.abs(changes).sum() / before)
    trades = int(np.count_nonzero(np.abs(changes) > before * 1e-10))
    remaining = cash - changes.sum() - rate * turnover * before
    if remaining < -1e-12 * before:
        raise RuntimeError("Opening rebalance has insufficient cash.")
    return filled, max(0.0, remaining), turnover, trades


def simulate(bars, sectors, reserve, start, model, lag, rate, inherited=False):
    dates = bars.index
    tickers = [*sectors, reserve]
    opens = bars["Open"][tickers].to_numpy()
    closes = bars["Close"][tickers].to_numpy()
    returns = closes[1:] / closes[:-1] - 1
    excess = returns[:, :-1] - returns[:, [-1]]
    first = dates.searchsorted(start)
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    signal_days = {day: day + lag for day in month_ends if first <= day + lag < len(dates)}
    if not signal_days or min(signal_days) < model["lookback_sessions"] or first < 1:
        raise ValueError("Not enough warmup or evaluation sessions for monthly rebalancing.")

    positions = np.zeros(len(tickers))
    cash = 1.0
    pending = {}
    seed_day = None
    daily_results = []
    for day in range(min(first, min(signal_days)), len(dates)):
        before = positions.sum() + cash
        turnover = 0.0
        trades = 0
        if day in pending:
            open_positions = positions * (opens[day] / closes[day - 1])
            positions, cash, turnover, trades = fill_at_open(
                open_positions, cash, pending.pop(day), rate,
            )
            positions *= closes[day] / opens[day]
        else:
            positions *= closes[day] / closes[day - 1]
        after = positions.sum() + cash
        if day >= first:
            daily_results.append((after / before - 1, turnover, trades))

        if day in signal_days:
            if seed_day is None or dates[day].month in model["vintage_reset_months"]:
                lookback = model["lookback_sessions"]
                # excess[k] ends at close k+1. Stop at the current signal close.
                covariance, seed_sum, seed_count = fit_vintage(excess[day - lookback:day], model)
                seed_day = day
            effective_count = seed_count + day - seed_day
            mean = (seed_sum + excess[seed_day:day].sum(axis=0)) / effective_count
            previous = positions[:-1] / after
            pending[signal_days[day]] = target_weights(
                mean, covariance, effective_count, seed_count, previous, model, inherited,
            )
    return pd.DataFrame(daily_results, index=dates[first:], columns=["return", "turnover", "trades"])


def benchmark_results(bars, ticker, start, rate):
    close = bars["Close"][ticker]
    daily = pd.DataFrame({"return": close.pct_change(), "turnover": 0.0, "trades": 0}).loc[start:]
    first = daily.index[0]
    invested = 1.0 / (1.0 + rate)
    daily.loc[first, "return"] = invested * close.loc[first] / bars["Open"].loc[first, ticker] - 1.0
    daily.loc[first, "turnover"] = invested
    daily.loc[first, "trades"] = 1
    return daily


def metrics(daily, reserve_returns):
    returns = daily["return"]
    excess = returns - reserve_returns.loc[daily.index]
    if len(daily) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise ValueError("Insufficient returns for a performance period.")
    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(vol * scale),
        "sharpe": float(scale * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    tickers, data_start, start, is_end, end = validate_config(config)
    bars, fetched_at = load_prices(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close (splits and distributions)")
    sectors, reserve = config["universe"], config["reserve"]
    lag = config["signal_lag_sessions"]
    rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    model = config["model"]

    # The sensitivity and alternative protocol runs are physically truncated at the split.
    is_bars = bars.loc[:is_end]
    is_reserve_returns = is_bars["Close"][reserve].pct_change()
    trials = [(f"confidence_z={z:g}", {**model, "confidence_z": z}, False)
              for z in config["robustness"]["confidence_z"]]
    if config["robustness"]["compare_inherited"]:
        trials.append(("inherited_within_vintage", model, True))
    for name, variant, inherited in trials:
        daily = simulate(is_bars, sectors, reserve, start, variant, lag, rate, inherited)
        print(f"ROBUSTNESS IS {name}: {json.dumps(metrics(daily, is_reserve_returns), allow_nan=False)}")

    daily = simulate(bars, sectors, reserve, start, model, lag, rate)
    market = benchmark_results(bars, config["benchmark"], start, rate)
    reserve_returns = bars["Close"][reserve].pct_change()
    is_daily = daily.loc[:is_end]
    oos_daily = daily.loc[daily.index > is_end]
    if is_daily["trades"].sum() == 0 or oos_daily["trades"].sum() == 0:
        raise RuntimeError("The official strategy did not produce transactions in both periods.")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(is_daily, reserve_returns),
        "oos": metrics(oos_daily, reserve_returns),
        "full": metrics(daily, reserve_returns),
        "benchmark": metrics(market, reserve_returns),
    }
    print(f"IS: {json.dumps(results['is'], allow_nan=False)}")
    print(f"OOS: {json.dumps(results['oos'], allow_nan=False)}")
    print(f"FULL: {json.dumps(results['full'], allow_nan=False)}")
    print(f"BENCHMARK {config['benchmark']} IS: {json.dumps(metrics(market.loc[:is_end], reserve_returns), allow_nan=False)}")
    print(f"BENCHMARK {config['benchmark']} OOS: {json.dumps(metrics(market.loc[market.index > is_end], reserve_returns), allow_nan=False)}")
    print(f"BENCHMARK {config['benchmark']} FULL: {json.dumps(results['benchmark'], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

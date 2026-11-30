"""Rolling cross-asset Black–Litterman research with zero-threshold skew normal.

Park and Nguyen (2023), Sections 2–4: https://arxiv.org/abs/2310.12333
Full text: https://arxiv.org/pdf/2310.12333
Journal code and data availability: https://link.springer.com/article/10.1007/s11579-025-00387-1
PyPortfolioOpt (MIT), Gaussian update and notebook, consulted for ideas:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
QuantConnect LEAN (Apache-2.0), equilibrium model and rolling windows, consulted for ideas:
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py
"""

from datetime import datetime, timezone
from functools import partial
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
PRICE_FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
SESSIONS_PER_YEAR = 252
HALF_MEAN = np.sqrt(2 / np.pi)
HALF_VARIANCE = 1 - HALF_MEAN**2
HALF_THIRD_MOMENT = HALF_MEAN * (2 * HALF_MEAN**2 - 1)


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    request = ["yahoo-daily-actions-v1", start, end, tickers]
    key = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_{key}.csv"
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, tickers], names=["Price", "Ticker"])

    if cache_path.exists():
        with cache_path.open(encoding="utf-8") as stream:
            fetched_at = json.loads(stream.readline())["fetched_at"]
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as runtime_dir:
            yf.set_tz_cache_location(runtime_dir)
            bars = yf.download(
                tickers, start=start, end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, repair=False, keepna=True,
                ignore_tz=True, threads=False, progress=False, timeout=12,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    bars = bars.reindex(columns=columns).sort_index()
    if (bars.empty or not isinstance(bars.index, pd.DatetimeIndex)
            or bars.index.has_duplicates or not np.isfinite(bars.to_numpy()).all()):
        raise ValueError("Incomplete Yahoo Finance daily prices or corporate actions")
    if (bars.index[0] < pd.Timestamp(start) or bars.index[-1] > pd.Timestamp(end)
            or bars.index[0] > pd.Timestamp(start) + pd.Timedelta(days=7)
            or bars.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance prices do not cover the requested dates")

    if not cache_path.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir,
                                prefix="yahoo_", suffix=".tmp", delete=False) as stream:
            temp_path = Path(stream.name)
            try:
                stream.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(stream)
            except Exception:
                temp_path.unlink(missing_ok=True)
                raise
        temp_path.replace(cache_path)
    return bars, fetched_at


def total_return_prices(bars):
    # Yahoo OHLC and distributions are already split-normalized. Reinvest each
    # ex-date distribution at that day's open in the total-return price units.
    opens, closes = bars["Open"], bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    if ((opens <= 0).to_numpy().any() or (closes <= 0).to_numpy().any()
            or (distributions < 0).to_numpy().any()):
        raise ValueError("Invalid Yahoo Finance quote or distribution")
    reinvestment = (1 + distributions / opens).cumprod()
    return opens * reinvestment, closes * reinvestment


def predictive_moments(close_history, policy, model):
    risk_window = model["risk_lookback_sessions"]
    momentum_window = model["momentum_lookback_sessions"]
    if len(close_history) <= max(risk_window, momentum_window):
        raise ValueError("A signal has insufficient prior trading sessions")

    horizon = model["sessions_per_month"]
    risk_prices = close_history[-(risk_window + 1):]
    risk_returns = risk_prices[1:] / risk_prices[:-1] - 1
    excess_returns = risk_returns[:, :-1] - risk_returns[:, -1:]
    centered = excess_returns - excess_returns.mean(axis=0)
    cov = horizon * (centered.T @ centered) / (risk_window - 1)
    shrinkage = model["covariance_shrinkage"]
    cov = (1 - shrinkage) * cov + shrinkage * np.diag(np.diag(cov))

    # R|M = M + b (|Z| - E|Z|) + e. Estimate b by matching the marginal third
    # moments, then bound the share of variance explained by the common shock.
    third_moments = horizon * np.mean(centered**3, axis=0)
    third_moments *= 1 - model["third_moment_shrinkage"]
    shape = np.cbrt(third_moments / HALF_THIRD_MOMENT)
    largest_share = HALF_VARIANCE * (shape @ np.linalg.solve(cov, shape))
    shape_cap = model["max_shape_variance_share"]
    if largest_share > shape_cap:
        shape *= np.sqrt(shape_cap / largest_share)

    gaussian_cov = cov - HALF_VARIANCE * np.outer(shape, shape)
    latent_scale = gaussian_cov + np.outer(shape, shape)
    prior_mean = model["risk_aversion"] * (cov @ policy)
    prior_cov = model["tau"] * latent_scale
    error_cov = model["monthly_view_error"]**2 * np.eye(len(policy))

    # Each absolute view uses 12-month BIL-relative momentum on a monthly scale.
    log_momentum = np.log(close_history[-1] / close_history[-1 - momentum_window])
    views = np.expm1(horizon / momentum_window * (log_momentum[:-1] - log_momentum[-1]))
    gain = np.linalg.solve(prior_cov + error_cov, prior_cov).T
    post_mean = prior_mean + gain @ (views - prior_mean)
    # With P = I and independent view errors, (I - gain) @ prior_cov equals gain @ error_cov.
    post_cov = gain @ error_cov
    predictive_cov = gaussian_cov + post_cov + HALF_VARIANCE * np.outer(shape, shape)
    return post_mean, (predictive_cov + predictive_cov.T) / 2, shape


def signal_weights(close_history, policy, model):
    mean, cov, shape = predictive_moments(close_history, policy, model)
    risk_aversion = model["risk_aversion"]
    scale = model["monthly_risk_scale"]
    skew_coefficient = model["skew_preference"] * HALF_THIRD_MOMENT / scale

    def loss(weights):
        exposure = weights @ shape
        cov_product = cov @ weights
        risk = weights @ cov_product - skew_coefficient * exposure**3
        gradient = risk_aversion * (cov_product - 1.5 * skew_coefficient * exposure**2 * shape) - mean
        return (0.5 * risk_aversion * risk - weights @ mean) / scale, gradient / scale

    cap = model["max_asset_weight"]
    result = minimize(
        loss, np.full(len(policy), 1 / len(policy)), jac=True, method="SLSQP",
        bounds=[(0, cap)] * len(policy),
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)}],
        options={"ftol": 1e-11, "maxiter": 120},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Weight optimization failed: {result.message}")
    weights = np.clip(result.x, 0, cap)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, opens, weights, friction):
    old_values = positions * opens
    open_value = old_values.sum() + cash
    lo, hi = 0.0, open_value

    # Solve for a fully funded target after proportional costs on buys and sells.
    # The retained lower endpoint leaves enough cash even with opening gaps.
    for _ in range(52):
        target = (lo + hi) / 2
        new_values = target * weights
        gross = np.abs(new_values - old_values).sum()
        if open_value - new_values.sum() - friction * gross >= 0:
            lo = target
        else:
            hi = target

    new_values = lo * weights
    changes = np.abs(new_values - old_values)
    cash_after = open_value - new_values.sum() - friction * changes.sum()
    if cash_after < 0:
        raise RuntimeError("Opening rebalance produced negative cash")
    turnover = changes.sum() / open_value
    trades = int(np.count_nonzero(changes > 1e-10 * open_value))
    return new_values / opens, cash_after, turnover, trades


def simulate(opens, closes, start, execution, target_weights):
    open_rows, close_rows = opens.to_numpy(), closes.to_numpy()
    months = closes.index.to_period("M")
    first = closes.index.searchsorted(pd.Timestamp(start))
    lag = execution["signal_lag_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    positions = np.zeros(closes.shape[1] - 1)
    cash = previous_value = 1.0
    rows = []

    for i in range(first, len(closes)):
        turnover = trades = 0
        if i == first or months[i] != months[i - 1]:
            weights = target_weights(close_rows[: i - lag + 1])
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, open_rows[i, :-1], weights, friction,
            )

        value = cash + positions @ close_rows[i, :-1]
        rf_start = open_rows[i, -1] if i == first else close_rows[i - 1, -1]
        rf_return = close_rows[i, -1] / rf_start - 1
        rows.append((value / previous_value - 1, rf_return, turnover, trades))
        previous_value = value

    return pd.DataFrame(rows, index=closes.index[first:],
                        columns=["return", "rf_return", "turnover", "trades"])


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("A performance period requires at least two trading sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["rf_return"].to_numpy()
    value = np.r_[1.0, np.cumprod(1 + returns)]
    ann_scale = np.sqrt(SESSIONS_PER_YEAR)
    std, excess_std = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(value[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(std * ann_scale),
        "sharpe": float(returns.mean() * ann_scale / std) if std else None,
        "sharpe_excess": float(excess.mean() * ann_scale / excess_std) if excess_std else None,
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates, execution, model = config["dates"], config["execution"], config["model"]
    tickers = [*config["universe"], config["risk_free_proxy"]]
    policy = np.array([config["policy_weights"][symbol] for symbol in tickers[:-1]], dtype=float)
    if len(set(tickers)) != len(tickers) or (policy < 0).any() or not np.isclose(policy.sum(), 1):
        raise ValueError("Use distinct tickers and nonnegative policy weights summing to one")
    policy /= policy.sum()
    if not dates["warmup_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Invalid warmup, sample or split dates")
    alternatives = config["robustness"]
    cost_multiplier = alternatives["cost_multiplier"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    lag = execution["signal_lag_sessions"]
    if (not isinstance(lag, int) or lag < 1 or min(cost, slippage) < 0
            or (cost + slippage) * max(1, cost_multiplier) >= 10_000):
        raise ValueError("Require a positive session lag and a valid execution cost")
    if not (0 < model["max_shape_variance_share"] < 1 and 0 < model["covariance_shrinkage"] <= 1
            and 0 <= model["third_moment_shrinkage"] <= 1 and model["tau"] > 0
            and model["monthly_view_error"] > 0 and model["monthly_risk_scale"] > 0
            and 1 / len(policy) <= model["max_asset_weight"] <= 1):
        raise ValueError("Invalid covariance, view or optimizer parameters")

    bars, fetched_at = load_prices(tickers, dates["warmup_start"], dates["end"])
    opens, closes = total_return_prices(bars)
    start, is_end = dates["start"], dates["is_end"]
    first = closes.index.searchsorted(pd.Timestamp(start))
    min_prior_rows = max(model["risk_lookback_sessions"], model["momentum_lookback_sessions"]) + 1
    if first - lag + 1 < min_prior_rows:
        raise ValueError("Not enough warmup sessions before the first signal")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC via yfinance with forward total-return "
          "adjustment from ex-date distributions reinvested at the open")

    def run(is_only, settings, fill_settings):
        return simulate(
            opens.loc[:is_end] if is_only else opens,
            closes.loc[:is_end] if is_only else closes,
            start, fill_settings, partial(signal_weights, policy=policy, model=settings),
        )

    strategy_is = run(True, model, execution)
    trials = [(f"skew_preference={preference:g}", dict(model, skew_preference=preference), execution)
              for preference in alternatives["skew_preferences"]]
    if alternatives["compare_gaussian"]:
        trials.append(("gaussian_bl", dict(model, third_moment_shrinkage=1.0, skew_preference=0.0), execution))
    trials.append((f"cost_and_slippage_x{cost_multiplier:g}", model,
                   dict(execution, cost_bps=cost * cost_multiplier, slippage_bps=slippage * cost_multiplier)))
    print("ROBUSTNESS (IS only)")
    for name, settings, fill_settings in trials:
        sensitivity = metrics(run(True, settings, fill_settings))
        print(f"  {name}: {json.dumps(sensitivity, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")

    official = run(False, model, execution)
    in_sample = official.loc[:is_end]
    out_of_sample = official.loc[official.index > pd.Timestamp(is_end)]
    pd.testing.assert_frame_equal(strategy_is, in_sample, check_exact=True)
    benchmark = simulate(opens, closes, start, execution, lambda _: policy)
    results = {
        "strategy": config["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        "is": metrics(in_sample),
        "oos": metrics(out_of_sample),
        "full": metrics(official),
        "benchmark": metrics(benchmark),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos", "benchmark")) == 0:
        raise RuntimeError("Expected executed trades in both strategy periods and the benchmark")
    print("LOOK_AHEAD_CHECK: Signals use completed closes at least one session before the opening fill. "
          "Prices are split-normalized with ex-date distributions. The IS prefix matches exactly.")
    print("已回测 | 确有交易 | 待审查")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

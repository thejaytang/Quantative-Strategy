#!/usr/bin/env python3
"""Research adaptation of MILLION (Deng, Wang, Zhao, and Zheng, 2024).

Paper: https://arxiv.org/abs/2412.03038
Authors' research artifact (no repository license found):
https://github.com/LIWEIDENG0830/MILLION
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
https://pypi.org/project/pyportfolioopt/
QuantConnect Research mean-variance notebook (Apache-2.0):
https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
FinRL Yahoo equity data tutorial (MIT):
https://finrl.readthedocs.io/en/latest/tutorial/Introduction/MultipleStockTrading.html
These references informed the design. The implementation is independent.
"""

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def price_fields(panel, symbols, start, end):
    market_open = panel["Open"].reindex(columns=symbols)
    market_close = panel["Close"].reindex(columns=symbols)
    dates = panel.index
    if (
        dates.empty or not dates.is_monotonic_increasing or dates.has_duplicates
        or dates[0] < start or dates[0] > start + pd.Timedelta(days=7)
        or dates[-1] > end or dates[-1] < end - pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo price history does not cover the configured dates.")
    for field in (market_open, market_close):
        valid = np.isfinite(field) & field.gt(0)
        if not valid.to_numpy().all():
            missing = valid.columns[~valid.all()].tolist()
            raise ValueError(f"Missing or invalid Yahoo prices for {missing}.")
    return market_open, market_close


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    request = ["adjusted_open_close_v1", sorted(symbols), str(start), str(end)]
    key = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:16]
    snapshot = CACHE / f"yahoo_{key}.csv.gz"
    if snapshot.is_file():
        with gzip.open(snapshot, "rt", encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            panel = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        market_open, market_close = price_fields(panel, symbols, start, end)
        return market_open, market_close, fetched_at

    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as temporary_cache:
        yf.set_tz_cache_location(temporary_cache)
        for attempt in range(2):
            raw = yf.download(
                symbols, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                auto_adjust=True, ignore_tz=True, progress=False,
                threads=False, timeout=8,
            )
            try:
                market_open, market_close = price_fields(raw, symbols, start, end)
                break
            except (KeyError, ValueError) as exc:
                if attempt == 1:
                    raise RuntimeError("Could not load the complete Yahoo price panel.") from exc

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    adjusted = pd.concat({"Open": market_open, "Close": market_close}, axis=1)
    with NamedTemporaryFile(dir=CACHE, prefix=".prices_", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with gzip.open(temporary_path, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at + "\n")
            adjusted.to_csv(stream)
        temporary_path.replace(snapshot)
    finally:
        temporary_path.unlink(missing_ok=True)
    return market_open, market_close, fetched_at


def ridge_forecast(features, outcomes, config):
    """Fit jointly to absolute returns and squared within-date return differences."""
    n_dates, n_symbols, n_features = features.shape
    design = features.reshape(-1, n_features)
    scaler = StandardScaler().fit(design)
    design = scaler.transform(design).reshape(n_dates, n_symbols, n_features)
    relative_design = design - design.mean(axis=1, keepdims=True)
    relative_outcomes = outcomes - outcomes.mean(axis=1, keepdims=True)
    mean_outcome = outcomes.mean()
    relative_scale = np.sqrt(config["relative_error_weight"])
    # Centering within each date is equivalent, up to scale, to using every pair.
    fit_x = np.concatenate(
        (design.reshape(-1, n_features), relative_scale * relative_design.reshape(-1, n_features))
    )
    fit_y = np.concatenate(
        (outcomes.ravel() - mean_outcome, relative_scale * relative_outcomes.ravel())
    )
    model = Ridge(
        alpha=outcomes.size * config["ridge_penalty_per_row"],
        fit_intercept=False, solver="cholesky",
    ).fit(fit_x, fit_y)
    return scaler, model, mean_outcome


def allocation(prediction, returns, config):
    cap = config["max_weight"]
    count = len(prediction)
    # The linear return objective fills positions in descending prediction order.
    ranked = np.argsort(-prediction, kind="stable")
    return_weights = np.empty(count)
    return_weights[ranked] = np.clip(1.0 - cap * np.arange(count), 0.0, cap)

    sample = np.cov(returns, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    shrinkage = config["diagonal_shrinkage"]
    covariance = (1 - shrinkage) * sample + shrinkage * np.diag(np.diag(sample))

    def variance(weights):
        return weights @ covariance @ weights

    minimum = minimize(
        variance, np.full(count, 1 / count), jac=lambda weights: 2 * covariance @ weights,
        method="SLSQP", bounds=[(0, cap)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 300},
    )
    if not minimum.success or not np.isclose(minimum.x.sum(), 1, atol=1e-10, rtol=0):
        raise RuntimeError(f"Minimum-variance solve failed: {minimum.message}")
    minimum_weights = minimum.x
    cap_variance = config["target_annual_volatility"] ** 2
    if cap_variance <= variance(minimum_weights):
        return minimum_weights
    if cap_variance >= variance(return_weights):
        return return_weights

    direction = return_weights - minimum_weights
    fraction = brentq(
        lambda share: variance(minimum_weights + share * direction) - cap_variance, 0, 1
    )
    return minimum_weights + fraction * direction


def monthly_targets(market_open, market_close, start, model_config, risk_config, lag):
    """Map month-end close signals to execution sessions after the configured lag."""
    returns = market_close.pct_change(fill_method=None)
    momentum_window = model_config["momentum_sessions"]
    volatility_window = model_config["volatility_sessions"]
    volatility = returns.rolling(volatility_window).std()
    features = np.stack(
        (
            market_close.pct_change(momentum_window, fill_method=None),
            volatility,
            volatility.div(volatility.mean(axis=1), axis=0),
        ),
        axis=-1,
    )
    end_offset = lag + model_config["forecast_sessions"] - 1
    outcomes = (market_close.shift(-end_offset) / market_open.shift(-lag) - 1).to_numpy()
    returns = returns.to_numpy()
    months = market_close.index.to_period("M")
    signals = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal in signals:
        execution = signal + lag
        if execution >= len(months) or market_close.index[execution] < start:
            continue
        # The final training label matures at the signal close, inclusive.
        train_stop = signal - end_offset + 1
        train_start = train_stop - model_config["training_sessions"]
        covariance_start = signal + 1 - risk_config["covariance_sessions"]
        if train_start < max(momentum_window, volatility_window) or covariance_start < 1:
            raise ValueError("Increase the data warm-up before the configured backtest.")
        scaler, model, mean_outcome = ridge_forecast(
            features[train_start:train_stop], outcomes[train_start:train_stop], model_config
        )
        forecast = model.predict(scaler.transform(features[signal])) + mean_outcome
        covariance_returns = returns[covariance_start:signal + 1]
        targets[execution] = allocation(forecast, covariance_returns, risk_config)
    return targets


def rebalance(open_positions, cash, target, fee_rate):
    """Size fractional adjusted units with opening prices and reserve both fees."""
    gross = open_positions.sum() + cash
    existing = open_positions / gross
    # On [0, 1], budget usage is increasing for a fee rate below 100%.
    lower, upper = 0.0, 1.0
    for _ in range(48):
        fraction = (lower + upper) / 2
        budget = fraction + fee_rate * np.abs(fraction * target - existing).sum()
        if budget <= 1:
            lower = fraction
        else:
            upper = fraction
    new_positions = gross * lower * target
    trades = np.abs(new_positions - open_positions)
    cash = gross - new_positions.sum() - fee_rate * trades.sum()
    if cash < -1e-12 * gross:
        raise RuntimeError("Rebalance would require negative cash.")
    return new_positions, max(cash, 0.0), trades.sum() / gross, int((trades > gross * 1e-10).sum())


def simulate(market_open, market_close, start, targets, fee_rate):
    gap = market_open.div(market_close.shift()).to_numpy()
    session = market_close.div(market_open).to_numpy()
    first = market_close.index.searchsorted(start)
    if not 0 < first < len(market_close):
        raise ValueError("The simulation requires a session before the backtest start.")
    positions = np.zeros(market_close.shape[1])
    cash = 1.0
    previous_value = cash
    daily_results = []
    for row in range(first, len(market_close)):
        open_positions = positions * gap[row]
        turnover, fills = 0.0, 0
        if row in targets:
            open_positions, cash, turnover, fills = rebalance(
                open_positions, cash, targets[row], fee_rate
            )
        positions = open_positions * session[row]
        closing_value = positions.sum() + cash
        daily_results.append((closing_value / previous_value - 1, turnover, fills))
        previous_value = closing_value
    return pd.DataFrame(
        daily_results, index=market_close.index[first:], columns=["return", "turnover", "n_trades"]
    )


def metrics(period, risk_free):
    returns = period["return"]
    if len(returns) < 2:
        raise ValueError("A performance period needs at least two sessions.")
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    std = returns.std()
    excess_std = excess.std()
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(std * annualizer),
        "sharpe": float(annualizer * returns.mean() / std) if std else 0.0,
        "sharpe_excess": float(annualizer * excess.mean() / excess_std) if excess_std else 0.0,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(period["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(period["n_trades"].sum()),
    }


def run_strategy(market_open, market_close, start, model_config, risk_config, lag, fee_rate):
    targets = monthly_targets(market_open, market_close, start, model_config, risk_config, lag)
    return simulate(market_open, market_close, start, targets, fee_rate)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key])
        for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    execution, model, risk = (config[key] for key in ("execution", "model", "risk"))
    lag = execution["signal_lag_sessions"]
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    symbols = config["universe"]
    benchmark, proxy = config["benchmark"], config["risk_free_proxy"]
    if not data_start < start < is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Check chronological dates and positive integer execution lag.")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or fee_rate >= 1:
        raise ValueError("Check nonnegative fees below the full traded amount.")
    if len(symbols) < 2 or not 1 / len(symbols) <= risk["max_weight"] <= 1:
        raise ValueError("The long-only weight cap must allow an invested portfolio.")
    requested = [*symbols, benchmark, proxy]
    if len(set(requested)) != len(requested):
        raise ValueError("Use distinct tickers for the universe, benchmark and BIL proxy.")

    market_open, market_close, fetched_at = load_prices(requested, data_start, end)
    risk_free = market_close[proxy].pct_change(fill_method=None)
    strategy_open, strategy_close = market_open[symbols], market_close[symbols]
    is_open, is_close = strategy_open.loc[:is_end], strategy_close.loc[:is_end]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust, split- and distribution-adjusted open/close")

    print("ROBUSTNESS: in-sample only, fixed default and one change per trial")
    sensitivity = config["robustness"]
    trials = [("default", model, risk, fee_rate)]
    for window in sensitivity["momentum_sessions"]:
        trials.append((f"momentum_sessions={window}", {**model, "momentum_sessions": window},
                       risk, fee_rate))
    for target in sensitivity["target_annual_volatility"]:
        trials.append((f"target_annual_volatility={target}", model,
                       {**risk, "target_annual_volatility": target}, fee_rate))
    multiple = sensitivity["cost_multiplier"]
    if not 0 <= multiple * fee_rate < 1:
        raise ValueError("The robustness fee rate must be below the full traded amount.")
    trials.append((f"cost_and_slippage_x{multiple:g}", model, risk, multiple * fee_rate))
    trial_count = 0
    for label, trial_model, trial_risk, trial_fee in trials:
        sample = run_strategy(is_open, is_close, start, trial_model, trial_risk, lag, trial_fee)
        trial_count += 1
        if label == "default":
            default_is = sample
        print(f"  {label} {json.dumps(metrics(sample, risk_free), allow_nan=False)}")

    official = run_strategy(strategy_open, strategy_close, start, model, risk, lag, fee_rate)
    # The exact same spec on truncated input must match through the IS cutoff.
    pd.testing.assert_frame_equal(default_is, official.loc[:is_end], check_exact=True)
    first = market_close.index.searchsorted(start)
    passive = simulate(
        market_open[[benchmark]], market_close[[benchmark]], start, {first: np.ones(1)}, fee_rate
    )
    results = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
    }
    benchmark_results = {"ticker": benchmark}
    for label, select in (
        ("is", official.index <= is_end),
        ("oos", official.index > is_end),
        ("full", slice(None)),
    ):
        results[label] = metrics(official.loc[select], risk_free)
        if results[label]["n_trades"] == 0:
            raise RuntimeError(f"The official strategy has no fills in {label}.")
        benchmark_results[label] = metrics(passive.loc[select], risk_free)
        print(f"{label.upper()} {json.dumps(results[label], allow_nan=False)}")
        print(f"{benchmark} {label.upper()} {json.dumps(benchmark_results[label], allow_nan=False)}")
    results["benchmark"] = benchmark_results
    print("LOOK_AHEAD_CHECK: close-to-later-open signal; matured labels; no delayed-release inputs; "
          "adjusted ratios; identical full and truncated in-sample paths")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("STATUS: 已回测 / pending review")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

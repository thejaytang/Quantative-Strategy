"""Covariance-filtered cross-asset CVaR, optimized with SGLD.

Paper, equations (6)–(9) and Section 4: https://arxiv.org/abs/2611.00578
Open-source method references (independent implementation):
PyPortfolioOpt EfficientCVaR (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
QuantProjects conditional VaR and causal EWMA (MIT):
https://github.com/shahmeerkhurram/QuantProjects/blob/main/src/risk_engine/var.py
https://github.com/shahmeerkhurram/QuantProjects/blob/main/src/risk_engine/volatility.py
https://github.com/shahmeerkhurram/QuantProjects/blob/main/LICENSE
Joint residual sampling and correlation scaling tutorial:
https://riskhub.org/python-labs/filtered-historical-simulation-var
"""

from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from numba import njit
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance split-adjusted OHLC (auto_adjust=False), explicit ex-date distributions"


def load_prices(symbols, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    key = sha256(repr((symbols, str(start.date()), str(end.date()))).encode()).hexdigest()[:16]
    path = cache / f"yf_split_prices_and_distributions_v1_{key}.npz"

    if path.exists():
        with np.load(path, allow_pickle=False) as saved:
            dates, panel, fetched = saved["dates"], saved["panel"], saved["fetched_at"].item()
    else:
        with TemporaryDirectory(dir=cache) as temporary:
            yf.set_tz_cache_location(temporary)
            end_exclusive = end + pd.Timedelta(days=1)
            history = yf.download(
                symbols, start=str(start.date()), end=str(end_exclusive.date()), interval="1d",
                auto_adjust=False, actions=True, progress=False, timeout=15,
            )
        if history is None or history.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")

        def field(name):
            return history[name].reindex(columns=symbols).to_numpy(dtype=float)

        distributions = field("Dividends")
        if "Capital Gains" in history.columns.get_level_values(0):
            gains = field("Capital Gains")
            distributions = distributions + np.where(np.isnan(gains), 0.0, gains)
        panel = np.stack((field("Open"), field("Close"), distributions))
        dates = history.index.to_numpy(dtype="datetime64[D]")
        fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")

    index = pd.DatetimeIndex(dates, name="Date")
    if (index.empty or index.hasnans or not index.is_unique or not index.is_monotonic_increasing
            or index[0] != start or index[-1] != end or panel.shape != (3, len(index), len(symbols))):
        raise ValueError("Yahoo daily bars do not cover the configured trading dates and symbols")
    invalid = (~np.isfinite(panel)).any(axis=0) | (panel[:2] <= 0).any(axis=0) | (panel[2] < 0)
    if invalid.any():
        day, asset = np.argwhere(invalid)[0]
        raise ValueError(f"Missing or invalid Yahoo data for {symbols[asset]} on {index[day].date()}")

    if not path.exists():
        with TemporaryDirectory(dir=cache) as temporary:
            staged = Path(temporary) / path.name
            np.savez_compressed(staged, dates=dates, panel=panel, fetched_at=fetched)
            staged.replace(path)
    return (*[pd.DataFrame(values, index=index, columns=symbols) for values in panel], fetched)


def total_returns(closes, distributions):
    return ((closes + distributions) / closes.shift(1) - 1.0).iloc[1:]


def covariance_basis(covariance, shrinkage):
    regularized = (1.0 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    eigenvalues, basis = np.linalg.eigh(regularized)
    return basis, np.sqrt(np.maximum(eigenvalues, 1e-8))


def covariance_filter(moves, warmup, half_life, shrinkage):
    """Keep synchronized shocks, with each row scaled using earlier closes."""
    seed = moves[:warmup]
    covariance = seed.T @ seed / len(seed)
    decay = np.exp2(-1.0 / half_life)
    shocks = np.full_like(moves, np.nan)
    next_covariances = np.empty((len(moves), moves.shape[1], moves.shape[1]))
    for row in range(warmup, len(moves)):
        change = moves[row]
        basis, scale = covariance_basis(covariance, shrinkage)
        shocks[row] = basis @ ((basis.T @ change) / scale)
        covariance = decay * covariance + (1.0 - decay) * np.outer(change, change)
        next_covariances[row] = covariance
    return shocks, next_covariances


@njit
def sgld(losses, draws, normal_steps, eta_start, step_size, confidence, penalty, average_last):
    dimension = losses.shape[1]
    batch_size = draws.shape[1]
    tail_weight = 1.0 / ((1.0 - confidence) * batch_size)
    theta = np.zeros(dimension + 1)
    theta[0] = eta_start
    average = np.zeros(dimension)

    for step in range(len(draws)):
        logits = theta[1:]
        weights = np.exp(logits - np.max(logits))
        weights /= weights.sum()
        if step >= len(draws) - average_last:
            average += weights

        gradient = (2.0 * penalty) * theta
        gradient[0] += 1.0
        for sample in draws[step]:
            losses_today = losses[sample]
            portfolio_loss = np.dot(weights, losses_today)
            if portfolio_loss >= theta[0]:
                gradient[0] -= tail_weight
                gradient[1:] += tail_weight * weights * (losses_today - portfolio_loss)
        theta += normal_steps[step] - step_size * gradient

    return average / average.sum()


def monthly_targets(returns, start, lag, model, half_life):
    dates = returns.index
    month = dates.to_period("M")
    month_ends = np.flatnonzero(month[:-1] != month[1:])
    schedule = [(row, row + lag) for row in month_ends if row + lag < len(dates) and dates[row + lag] >= start]
    if not schedule:
        raise ValueError("No month-end signals have a fill in the evaluation interval")

    moves = 100.0 * returns.to_numpy()  # Percentage points for the CVaR objective and covariance.
    lookback = model["lookback"]
    warmup = model["covariance_warmup"] if half_life is not None else 0
    shrinkage = model["diagonal_shrinkage"]
    if schedule[0][0] + 1 - lookback < warmup:
        raise ValueError("Need more history before the first signal for covariance warm-up and scenario window")
    if half_life is not None:
        shocks, forecasts = covariance_filter(moves, warmup, half_life, shrinkage)

    noise_scale = np.sqrt(2.0 * model["step_size"] / model["inverse_temperature"])
    targets = {}
    for signal_row, fill_row in schedule:
        window = slice(signal_row + 1 - lookback, signal_row + 1)
        scenarios = moves[window]
        if half_life is not None:
            basis, scale = covariance_basis(forecasts[signal_row], shrinkage)
            scenarios = ((shocks[window] @ basis) * scale) @ basis.T

        losses = np.ascontiguousarray(-scenarios)
        signal_date = dates[signal_row]
        seed = [model["seed"], int(signal_date.strftime("%Y%m%d"))]
        rng = np.random.default_rng(seed)
        draws = rng.integers(lookback, size=(model["steps"], model["batch_size"]), dtype=np.int32)
        normal_steps = rng.normal(scale=noise_scale, size=(model["steps"], losses.shape[1] + 1))
        eta_start = np.quantile(losses.mean(axis=1), model["confidence"])
        weights = sgld(losses, draws, normal_steps, eta_start, model["step_size"], model["confidence"],
                       model["regularization"], model["average_last"])
        if not np.isfinite(weights).all() or (weights < 0).any() or not np.isclose(weights.sum(), 1.0):
            raise RuntimeError(f"Invalid SGLD weights at {signal_date.date()}")
        targets[dates[fill_row]] = weights
    return targets


def fill_at_open(positions, opens, cash, target_weights, friction):
    open_values = positions * opens
    budget = open_values.sum() + cash
    low, high = 0.0, budget
    # The post-fill investment plus friction on gross purchases and sales must fit the budget.
    for _ in range(52):
        invested = (low + high) / 2.0
        gross_value = np.abs(invested * target_weights - open_values).sum()
        if invested + friction * gross_value <= budget:
            low = invested
        else:
            high = invested

    next_positions = low * target_weights / opens
    traded = np.abs((next_positions - positions) * opens)
    cash = budget - np.dot(next_positions, opens) - friction * traded.sum()
    if cash < -1e-12 * budget:
        raise RuntimeError("Opening fills exceeded available cash")
    return next_positions, max(0.0, cash), traded


def backtest(opens, closes, distributions, dates, targets, friction, delay_days):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    pending_payments = deque()
    receivable = 0.0
    delay = pd.Timedelta(days=delay_days)
    rows = []
    for date, open_prices, close_prices, payout in zip(
        dates, opens.loc[dates].to_numpy(), closes.loc[dates].to_numpy(),
        distributions.loc[dates].to_numpy(), strict=True,
    ):
        # The position carried into the ex-date earns the distribution before opening orders.
        earned = float(np.dot(positions, payout))
        if earned > 0.0:
            pending_payments.append((date + delay, earned))
            receivable += earned
        while pending_payments and pending_payments[0][0] <= date:
            _, paid = pending_payments.popleft()
            receivable -= paid
            cash += paid
        if not pending_payments:
            receivable = 0.0

        turnover, n_trades = 0.0, 0
        if date in targets:
            opening_value = float(np.dot(positions, open_prices)) + cash + receivable
            positions, cash, traded = fill_at_open(positions, open_prices, cash, targets[date], friction)
            turnover = traded.sum() / opening_value
            n_trades = int((traded > 1e-10 * opening_value).sum())
        portfolio_value = float(np.dot(positions, close_prices)) + cash + receivable
        rows.append((portfolio_value / previous_value - 1.0, turnover, n_trades))
        previous_value = portfolio_value
    return pd.DataFrame(rows, index=dates, columns=["daily_return", "turnover", "n_trades"])


def metrics(daily_results, bill_returns):
    daily = daily_results["daily_return"].to_numpy()
    excess = daily - bill_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, (1.0 + daily).cumprod()]
    daily_vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annual_root = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(daily_vol * annual_root),
        "sharpe": float(daily.mean() * annual_root / daily_vol) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() * annual_root / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def expected_shortfall(daily_results, confidence):
    losses = -daily_results["daily_return"].to_numpy()
    threshold = np.quantile(losses, confidence, method="inverted_cdf")
    return threshold + np.maximum(losses - threshold, 0.0).mean() / (1.0 - confidence)


def validate_config(dates, symbols, model, execution, robustness):
    data_start, start, split, end = dates
    if not data_start < start < split < end or len(symbols) < 3 or len(set(symbols)) != len(symbols):
        raise ValueError("Expected ordered dates and distinct symbols for at least two assets plus BIL")
    positive_integers = [model[key] for key in ("lookback", "covariance_warmup", "batch_size", "steps", "average_last")]
    if any(type(value) is not int or value < 1 for value in [*positive_integers, execution["lag_sessions"]]):
        raise ValueError("Windows, iteration counts and signal lag must be positive integers")
    delay = execution["distribution_delay_days"]
    if type(delay) is not int or delay < 1 or model["average_last"] > model["steps"]:
        raise ValueError("Invalid distribution delay or SGLD averaging window")
    if not 0 < model["confidence"] < 1 or not 0 < model["diagonal_shrinkage"] <= 1:
        raise ValueError("Invalid confidence or covariance shrinkage")
    positive = [model[key] for key in ("step_size", "inverse_temperature", "regularization", "covariance_half_life")]
    if any(not np.isfinite(x) or x <= 0 for x in [*positive, *robustness["covariance_half_lives"]]):
        raise ValueError("SGLD and covariance parameters must be finite and positive")
    fees = (execution["cost_bps"], execution["slippage_bps"])
    multiplier = robustness["friction_multiplier"]
    if any(not 0 <= value < 10_000 for value in fees) or not 1 < multiplier or sum(fees) * multiplier >= 10_000:
        raise ValueError("Invalid trading friction or stress multiplier")


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates = [pd.Timestamp(cfg["dates"][key]) for key in ("data_start", "start", "is_end", "end")]
    data_start, start, split, end = dates
    universe, bill = cfg["universe"], cfg["risk_free"]
    model, execution, robustness = cfg["model"], cfg["execution"], cfg["robustness"]
    symbols = [*universe, bill]
    validate_config(dates, symbols, model, execution, robustness)
    opens, closes, distributions, fetched = load_prices(symbols, data_start, end)
    returns = total_returns(closes, distributions)
    asset_returns, bill_returns = returns[universe], returns[bill]
    sample = asset_returns.loc[start:end].index
    is_dates, oos_dates = sample[sample <= split], sample[sample > split]
    if len(is_dates) < 2 or len(oos_dates) < 2:
        raise ValueError("Both IS and OOS require at least two evaluation dates")

    lag = execution["lag_sessions"]
    delay = execution["distribution_delay_days"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    half_life = model["covariance_half_life"]
    prices = [panel[universe] for panel in (opens, closes, distributions)]
    print(f"DATA_FETCHED_AT: {fetched}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    targets = monthly_targets(asset_returns, start, lag, model, half_life)
    daily_results = backtest(*prices, sample, targets, friction, delay)
    benchmark_targets = dict.fromkeys(targets, np.full(len(universe), 1.0 / len(universe)))
    benchmark = backtest(*prices, sample, benchmark_targets, friction, delay)

    def summarize(label, daily):
        result = metrics(daily, bill_returns)
        es = expected_shortfall(daily, model["confidence"])
        print(f"{label} {daily.index[0].date()}..{daily.index[-1].date()}: {json.dumps(result)}; daily ES={es:.6f}")
        return result

    print("ROBUSTNESS (IS only)")
    summarize(f"Reference half-life {half_life}", daily_results.loc[is_dates])
    trials = 1
    for alternative in [*robustness["covariance_half_lives"], None]:
        alternative_targets = monthly_targets(asset_returns.loc[:split], start, lag, model, alternative)
        label = "Unfiltered empirical losses" if alternative is None else f"Half-life {alternative}"
        summarize(label, backtest(*prices, is_dates, alternative_targets, friction, delay))
        trials += 1
    multiplier = robustness["friction_multiplier"]
    summarize(f"Friction x{multiplier:g}", backtest(*prices, is_dates, targets, friction * multiplier, delay))
    trials += 1

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"EXECUTION: {lag}-session signal lag, first fill {min(targets).date()} open, "
          f"{execution['cost_bps']:g} bps cost plus {execution['slippage_bps']:g} bps slippage per side")
    results = {
        "strategy": cfg["strategy"],
        "data_range": [str(sample[0].date()), str(sample[-1].date())],
        "is": summarize("IS", daily_results.loc[is_dates]),
        "oos": summarize("OOS", daily_results.loc[oos_dates]),
        "full": summarize("FULL", daily_results),
        "benchmark": summarize("BENCHMARK equal weight", benchmark),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos", "full", "benchmark")) <= 0:
        raise RuntimeError("Expected simulated opening fills in each evaluation period")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

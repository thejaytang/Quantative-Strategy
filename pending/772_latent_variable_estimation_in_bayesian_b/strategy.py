"""Sector ETF research using the Gaussian shared-latent Black–Litterman model.

Paper: https://arxiv.org/abs/2505.02185
Paper code (method reference, no license listed):
https://github.com/thermau5/Latent_Variable_Estimation_Black_Litterman_Model_2025
Classical BL references (MIT, method reference):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb
https://pypi.org/project/pyportfolioopt/
LEAN reference (Apache-2.0, method reference):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

import numpy as np
import pandas as pd
from scipy.linalg import solve
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
QUOTE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    splits: pd.DataFrame

    def through(self, end):
        return Market(
            self.opens.loc[:end], self.closes.loc[:end],
            self.distributions.loc[:end], self.splits.loc[:end],
        )


def check_quotes(frame, ticker, start, end, sessions, *, is_rate):
    if frame.empty or frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
        raise ValueError(f"{ticker}: missing quotes or invalid calendar")
    if not (start <= frame.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= frame.index[-1] <= end):
        raise ValueError(f"{ticker}: incomplete history for {start.date()} to {end.date()}")
    if sessions is not None and not frame.index.equals(sessions):
        missing = sessions.difference(frame.index)
        extra = frame.index.difference(sessions)
        raise ValueError(f"{ticker}: incomplete or extra sessions: {missing[:5]}, {extra[:5]}")
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError(f"{ticker}: invalid opening/closing prices or actions")
    if not is_rate and (frame[["Open", "Close"]] <= 0).any().any():
        raise ValueError(f"{ticker}: nonpositive ETF price")
    if (frame[QUOTE_FIELDS[2:]] < 0).any().any():
        raise ValueError(f"{ticker}: negative corporate action amount")


def quotes(ticker, start, end, sessions=None, *, is_rate=False):
    path = CACHE / f"yahoo_v1_{ticker}_{start.date()}_{end.date()}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            frame = pd.read_csv(stream, index_col="Date", parse_dates=["Date"])
        check_quotes(frame, ticker, start, end, sessions, is_rate=is_rate)
        return frame, fetched_at

    end_exclusive = end + pd.Timedelta(days=1)
    for attempt in range(3):
        try:
            raw = yf.Ticker(ticker).history(
                start=str(start.date()), end=str(end_exclusive.date()),
                interval="1d", auto_adjust=False, actions=True, timeout=10,
            )
            frame = raw[["Open", "Close"]].copy()
            for field in QUOTE_FIELDS[2:]:
                frame[field] = raw[field] if field in raw else 0.0
            frame.index = frame.index.tz_localize(None).normalize().rename("Date")
            check_quotes(frame, ticker, start, end, sessions, is_rate=is_rate)
            break
        except Exception as exc:
            if attempt == 2:
                raise RuntimeError(f"Could not fetch complete Yahoo Finance history for {ticker}") from exc
            sleep(2 ** attempt)

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(dir=CACHE, prefix=".quotes-", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with gzip.open(temporary_path, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at.isoformat() + "\n")
            frame.to_csv(stream)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return frame, fetched_at


def load_market(config):
    start, end = pd.Timestamp(config["data_start"]), pd.Timestamp(config["end"])
    benchmark = config["benchmark"]
    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as request_cache:
        yf.set_tz_cache_location(request_cache)
        benchmark_quotes, fetched_at = quotes(benchmark, start, end)
        sessions = benchmark_quotes.index
        by_ticker = {}
        timestamps = [fetched_at]
        for ticker, listing_date in config["universe"].items():
            first_date = max(start, pd.Timestamp(listing_date))
            frame, fetched_at = quotes(ticker, first_date, end, sessions[sessions >= first_date])
            by_ticker[ticker] = frame.reindex(sessions)
            timestamps.append(fetched_at)
        by_ticker[benchmark] = benchmark_quotes
        rate, fetched_at = quotes(config["risk_free"], start, end, is_rate=True)
        timestamps.append(fetched_at)

    fields = pd.concat(by_ticker, axis=1).swaplevel(axis=1)
    distributions = (fields["Dividends"] + fields["Capital Gains"]).fillna(0.0)
    market = Market(fields["Open"], fields["Close"], distributions,
                    fields["Stock Splits"].fillna(0.0))
    return market, rate["Close"], max(timestamps)


def signal_inputs(market, model, symbols):
    closes = market.closes[symbols]
    opens = market.opens[symbols]
    distributions = market.distributions[symbols]
    close_returns = (closes + distributions) / closes.shift() - 1
    total_close = (1 + close_returns).cumprod()
    features = [(total_close / total_close.shift(days) - 1)
                for days in model["momentum_sessions"]]
    trend = total_close.rolling(model["trend_sessions"]).mean()
    features.append(total_close / trend - 1)
    features.append(close_returns.rolling(model["volatility_sessions"]).std())
    rsi_window = model["rsi_sessions"]
    rsi_base = close_returns.abs().rolling(rsi_window).mean()
    rsi = close_returns.clip(lower=0).rolling(rsi_window).mean() / rsi_base
    features.append(rsi.mask(rsi_base.eq(0), 0.5))
    completed_returns = (opens + distributions) / opens.shift() - 1
    return np.stack(features, axis=-1), completed_returns.to_numpy()


def predictive_distribution(features, observed, latest_features, model):
    """Fit the feature likelihood, then apply Theorem 3.2 and Corollary 3.2.1."""
    n_rows, n_assets, n_features = features.shape
    prior_mean = observed.mean(axis=0)
    centered_returns = observed - prior_mean
    sample_cov = (centered_returns.T @ centered_returns) / (n_rows - 1)
    shrinkage = model["covariance_shrinkage"]
    variance = np.maximum(np.diag(sample_cov), 1e-12)
    intrinsic_cov = (1 - shrinkage) * sample_cov + shrinkage * np.diag(variance)

    feature_mean = features.mean(axis=0)
    feature_scale = np.maximum(features.std(axis=0, ddof=1), 1e-12)
    scaled = (features - feature_mean) / feature_scale
    latest = (latest_features - feature_mean) / feature_scale
    penalty = model["ridge"] * n_rows

    # Per-asset preliminary regressions project the feature noise into return units.
    gram = np.einsum("tid,tie->ide", scaled, scaled)
    scores = np.einsum("tid,ti->id", scaled, centered_returns)
    prelim = np.linalg.solve(gram + penalty * np.eye(n_features), scores[..., None])[..., 0]
    dimension = n_assets * n_features
    bandwidth = (4 / ((dimension + 2) * n_rows)) ** (2 / (dimension + 4))
    feature_variance = bandwidth * np.sum(prelim ** 2 * scaled.var(axis=0, ddof=1), axis=1)
    feature_variance += variance / n_rows

    # Cross-asset GLS retains residual correlation while each asset uses its own features.
    identity = np.eye(n_assets)
    error_precision = solve(intrinsic_cov + np.diag(feature_variance), identity, assume_a="pos")
    normal_blocks = np.einsum("tid,tje,ij->idje", scaled, scaled, error_precision)
    normal = normal_blocks.reshape(dimension, dimension)
    normal += np.diag(penalty * np.repeat(np.diag(error_precision), n_features))
    weighted_responses = centered_returns @ error_precision
    rhs = np.einsum("tid,ti->id", scaled, weighted_responses).ravel()
    slopes = solve(normal, rhs, assume_a="pos").reshape(n_assets, n_features)
    feature_mean_return = prior_mean + np.sum(latest * slopes, axis=1)

    prior_precision = solve(model["tau"] * intrinsic_cov, identity, assume_a="pos")
    feature_precision = np.diag(1 / feature_variance)
    posterior_uncertainty = solve(prior_precision + feature_precision, identity, assume_a="pos")
    posterior_mean = posterior_uncertainty @ (
        prior_precision @ prior_mean + feature_precision @ feature_mean_return
    )
    return posterior_mean, intrinsic_cov + posterior_uncertainty


def max_sharpe_weights(mean, covariance):
    """Find the long-only tangency solution on the fully invested simplex."""
    if mean.max() <= 0:
        # For all nonpositive means, the triangle inequality bounds the ratio
        # above by the best standalone ratio.
        winner = np.argmax(mean / np.sqrt(np.diag(covariance)))
        return np.eye(len(mean))[winner]

    scores = mean / np.max(np.abs(mean))
    risk = covariance / np.max(np.diag(covariance))
    winner = np.argmax(scores)
    initial = np.eye(len(scores))[winner] / scores[winner]
    optimum = minimize(
        lambda x: 0.5 * x @ risk @ x, initial, jac=lambda x: risk @ x,
        method="SLSQP", bounds=[(0.0, None)] * len(scores),
        constraints={"type": "eq", "fun": lambda x: x @ scores - 1, "jac": lambda _: scores},
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not optimum.success or not np.isfinite(optimum.x).all() or abs(optimum.x @ scores - 1) > 1e-7:
        raise RuntimeError(f"Portfolio optimization failed: {optimum.message}")
    weights = optimum.x.clip(min=0)
    return weights / weights.sum()


def strategy_targets(market, config, model):
    dates = market.opens.index
    symbols = list(config["universe"])
    features, completed_returns = signal_inputs(market, model, symbols)
    lag = config["execution"]["lag_sessions"]
    offset = lag + 1
    lookback = model["lookback_sessions"]
    start = pd.Timestamp(config["start"])
    targets = {}

    for fill_row in range(1, len(dates)):
        if dates[fill_row] < start or dates[fill_row].month == dates[fill_row - 1].month:
            continue
        signal_row = fill_row - lag
        first_return = signal_row - lookback + 1
        if first_return < offset:
            raise ValueError("Insufficient history before the first scheduled signal")
        responses = completed_returns[first_return:signal_row + 1]
        predictors = features[first_return - offset:signal_row + 1 - offset]
        current = features[signal_row]
        # Each return ends by the signal date. Its feature predates the return's first open.
        # A newly listed fund enters after a complete causal window is available.
        eligible = (np.isfinite(responses).all(axis=0) &
                    np.isfinite(predictors).all(axis=(0, 2)) &
                    np.isfinite(current).all(axis=1))
        if eligible.sum() < 2:
            raise ValueError(f"Too few eligible sectors at {dates[signal_row].date()}")
        mean, covariance = predictive_distribution(
            predictors[:, eligible], responses[:, eligible], current[eligible], model,
        )
        chosen = pd.Series(0.0, index=market.opens.columns)
        chosen.loc[np.asarray(symbols)[eligible]] = max_sharpe_weights(mean, covariance)
        targets[dates[fill_row]] = (dates[signal_row], chosen.to_numpy())
    return targets


def fill_open(positions, cash, prices, weights, buy_factor, sell_factor):
    current = positions * prices
    liquid_value = cash + current.sum()
    if liquid_value <= 0 or (weights[prices <= 0] > 0).any():
        raise ValueError("Opening prices or funding unavailable for a target")
    if np.max(np.abs(liquid_value * weights - current)) <= 1e-12 * liquid_value:
        return positions, cash, 0.0, 0

    def cash_after(target_value):
        changes = target_value * weights - current
        return cash + (-changes).clip(min=0).sum() * sell_factor - changes.clip(min=0).sum() * buy_factor

    # Solve for a fully invested target net of friction. The lower bracket is spendable.
    low, high = 0.0, liquid_value
    for _ in range(46):
        candidate = (low + high) / 2
        if cash_after(candidate) >= 0:
            low = candidate
        else:
            high = candidate
    target = low * weights
    changes = target - current
    remaining_cash = cash_after(low)
    positions = np.divide(target, prices, out=np.zeros_like(target), where=prices > 0)
    friction = (changes.clip(min=0).sum() * (buy_factor - 1) +
                (-changes).clip(min=0).sum() * (1 - sell_factor))
    if remaining_cash < 0 or not np.isclose(
        liquid_value, target.sum() + remaining_cash + friction, rtol=1e-12, atol=0,
    ):
        raise RuntimeError("Opening fill violated the budget")
    turnover = np.abs(changes).sum() / liquid_value
    trade_count = np.count_nonzero(np.abs(changes) > 1e-10 * liquid_value)
    return positions, remaining_cash, turnover, trade_count


def simulate(market, targets, start, execution):
    dates = market.opens.index
    opens = market.opens.fillna(0.0).to_numpy()
    closes = market.closes.fillna(0.0).to_numpy()
    distributions = market.distributions.to_numpy()
    fee = execution["cost_bps"] / 10_000
    slip = execution["slippage_bps"] / 10_000
    buy_factor = (1 + fee) * (1 + slip)
    sell_factor = (1 - fee) * (1 - slip)
    payment_delay = pd.Timedelta(days=execution["distribution_delay_days"])

    positions = np.zeros(opens.shape[1])
    payments = deque()
    cash = previous_value = 1.0
    receivables = 0.0
    daily_rows = []
    first_row = dates.searchsorted(start)
    filled_positions = {}
    for row in range(first_row, len(dates)):
        day = dates[row]
        while payments and payments[0][0] <= day:
            _, amount = payments.popleft()
            cash += amount
            receivables = receivables - amount if payments else 0.0

        prior_positions = positions
        turnover, trade_count = 0.0, 0
        if day in targets:
            _, weights = targets[day]
            positions, cash, turnover, trade_count = fill_open(
                positions, cash, opens[row], weights, buy_factor, sell_factor,
            )
            filled_positions[day] = positions.copy()

        # Ex-date entitlement belongs to positions carried into today's session.
        earned = prior_positions @ distributions[row]
        if earned > 0:
            payments.append((day + payment_delay, earned))
            receivables += earned
        value = cash + positions @ closes[row] + receivables
        daily_rows.append((value / previous_value - 1, turnover, trade_count, cash))
        previous_value = value

    daily_results = pd.DataFrame(daily_rows, index=dates[first_row:],
                                 columns=["return", "turnover", "n_trades", "cash"])
    return daily_results, filled_positions


def risk_free_returns(rate, dates):
    # Previous-date ^IRX, a percent discount quote for a 91-day T-bill.
    last_quotes = rate.reindex(dates - pd.Timedelta(days=1), method="ffill",
                               tolerance=pd.Timedelta(days=10))
    if last_quotes.isna().any():
        raise ValueError("A lagged ^IRX quote is missing")
    days_elapsed = dates.to_series().diff().dt.days.fillna(1)
    discount = last_quotes.to_numpy() / 100
    return discount / (360 - 91 * discount) * days_elapsed


def metrics(rows, cash_returns):
    returns = rows["return"]
    wealth = np.concatenate(([1.0], (1 + returns).cumprod().to_numpy()))
    excess = returns - cash_returns.loc[rows.index]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std() * scale),
        "sharpe": float(returns.mean() / returns.std() * scale),
        "sharpe_excess": float(excess.mean() / excess.std() * scale),
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(rows["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(rows["n_trades"].sum()),
    }


def causal_checks(market, config, targets, sample_targets, sample_rows, rows, sample_fills):
    dates = market.opens.index
    lag = config["execution"]["lag_sessions"]
    is_end = pd.Timestamp(config["is_end"])
    start = pd.Timestamp(config["start"])
    execution = config["execution"]
    for fill_day, (signal_day, _) in targets.items():
        if dates.get_loc(fill_day) - dates.get_loc(signal_day) != lag:
            raise RuntimeError("Signal lag did not match the configuration")
    pd.testing.assert_frame_equal(sample_rows, rows.loc[:is_end], check_exact=True)
    if set(sample_targets) != {day for day in targets if day <= is_end}:
        raise RuntimeError("Truncating at the IS boundary changed the schedule")
    for day, (signal_day, weights) in sample_targets.items():
        if signal_day != targets[day][0]:
            raise RuntimeError("Truncating at the IS boundary changed the signal date")
        np.testing.assert_array_equal(weights, targets[day][1])

    # Perturb the execution-day close and distribution without changing the open.
    previous_fill, chosen_day = sorted(sample_fills)[-2:]
    prefix = market.through(chosen_day)
    altered_closes = prefix.closes.copy()
    altered_distributions = prefix.distributions.copy()
    altered_closes.loc[chosen_day] *= 1.5
    carry_ticker = market.opens.columns[np.argmax(sample_fills[previous_fill])]
    altered_distributions.loc[chosen_day, carry_ticker] += 1.0
    shocked = replace(prefix, closes=altered_closes, distributions=altered_distributions)
    shock_targets = strategy_targets(shocked, config, config["model"])
    _, shock_fills = simulate(shocked, shock_targets, start, execution)
    np.testing.assert_array_equal(shock_targets[chosen_day][1], sample_targets[chosen_day][1])
    np.testing.assert_array_equal(shock_fills[chosen_day], sample_fills[chosen_day])

    # The historical split-adjusted unit can be rescaled without changing economic returns.
    ticker = next(iter(config["universe"]))
    scaled_fields = [field.copy() for field in (prefix.opens, prefix.closes, prefix.distributions)]
    for field in scaled_fields:
        field[ticker] *= 2.0
    scaled = Market(*scaled_fields, prefix.splits)
    scaled_targets = strategy_targets(scaled, config, config["model"])
    scaled_rows, _ = simulate(scaled, scaled_targets, start, execution)
    for day, (_, weights) in scaled_targets.items():
        np.testing.assert_allclose(weights, sample_targets[day][1], rtol=0, atol=1e-10)
    pd.testing.assert_frame_equal(scaled_rows, sample_rows.loc[:chosen_day],
                                  check_exact=False, rtol=1e-9, atol=1e-10)

    # A vendor-adjusted quote should not still show a jump matching the split factor.
    split_jump = (market.opens + market.distributions) / market.closes.shift()
    action_mask = market.splits.gt(0) & split_jump.notna()
    split_factors = market.splits.where(action_mask)
    residual = np.log(split_jump.where(action_mask)).abs()
    raw_residual = np.log(split_jump.where(action_mask) * split_factors).abs()
    if (raw_residual < residual).any().any():
        raise RuntimeError("A reported split appears to be unadjusted in the source quotes")
    if rows["cash"].min() < 0:
        raise RuntimeError("Negative cash in the strategy")
    print(f"LOOK_AHEAD_CHECK: signal lag, completed labels, prior-date ^IRX, fill-day "
          f"close/distribution isolation, split units ({int(action_mask.to_numpy().sum())} "
          f"reported split events), identical truncated IS replay")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    start, is_end = pd.Timestamp(config["start"]), pd.Timestamp(config["is_end"])
    model, execution, robust = config["model"], config["execution"], config["robustness"]
    if not (pd.Timestamp(config["data_start"]) < start <= is_end < pd.Timestamp(config["end"])):
        raise ValueError("Expected warmup, IS and OOS dates in increasing order")
    if (execution["lag_sessions"] < 1 or execution["distribution_delay_days"] < 1
            or not all(0 <= execution[key] * robust["friction_multiplier"] < 10_000
                       for key in ("cost_bps", "slippage_bps"))):
        raise ValueError("Invalid lag, distribution delay, or friction")

    market, rate, fetched_at = load_market(config)
    cash_returns = risk_free_returns(rate, market.opens.loc[start:].index)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, auto_adjust=False | "
          "explicit ex-date cash distributions with delayed settlement")

    sample_market = market.through(is_end)
    sample_targets = strategy_targets(sample_market, config, model)
    sample_rows, sample_fills = simulate(sample_market, sample_targets, start, execution)
    trials = 1
    print("ROBUSTNESS (IS only)")
    print(f"  default: {json.dumps(metrics(sample_rows, cash_returns), allow_nan=False)}")
    for key in ("lookback_sessions", "tau"):
        for value in robust[key]:
            alternative_targets = strategy_targets(sample_market, config, dict(model, **{key: value}))
            alternative, _ = simulate(sample_market, alternative_targets, start, execution)
            trials += 1
            print(f"  {key}={value}: {json.dumps(metrics(alternative, cash_returns), allow_nan=False)}")
    multiplier = robust["friction_multiplier"]
    higher_friction = dict(execution, cost_bps=execution["cost_bps"] * multiplier,
                           slippage_bps=execution["slippage_bps"] * multiplier)
    alternative, _ = simulate(sample_market, sample_targets, start, higher_friction)
    trials += 1
    print(f"  friction_x{multiplier}: {json.dumps(metrics(alternative, cash_returns), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")

    targets = strategy_targets(market, config, model)
    rows, _ = simulate(market, targets, start, execution)
    causal_checks(market, config, targets, sample_targets, sample_rows, rows, sample_fills)
    benchmark_weights = (market.opens.columns == config["benchmark"]).astype(float)
    benchmark_targets = {day: (signal_day, benchmark_weights) for day, (signal_day, _) in targets.items()}
    benchmark, _ = simulate(market, benchmark_targets, start, execution)
    if benchmark["cash"].min() < 0:
        raise RuntimeError("Negative cash in the benchmark")
    result = {
        "strategy": config["strategy"],
        "data_range": [str(rows.index[0].date()), str(rows.index[-1].date())],
        "is": metrics(rows.loc[:is_end], cash_returns),
        "oos": metrics(rows.loc[rows.index > is_end], cash_returns),
        "full": metrics(rows, cash_returns),
        "benchmark": {"name": f"{config['benchmark']} with monthly dividend reinvestment",
                      **metrics(benchmark, cash_returns)},
    }
    if min(result[period]["n_trades"] for period in ("is", "oos", "benchmark")) == 0:
        raise RuntimeError("Expected actual fills in each evaluation period")
    print(f"SAMPLE: {result['data_range'][0]} to {result['data_range'][1]} | IS through {is_end.date()}")
    print(f"MIN_CASH: strategy={rows['cash'].min():.12g} | benchmark={benchmark['cash'].min():.12g}")
    print("已回测 | 确有交易 | 待审查")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: {json.dumps(result[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

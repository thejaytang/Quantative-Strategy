"""Rolling ETF allocation inspired by Shi and Xu (2025).

Paper: https://arxiv.org/abs/2507.19824
Related implementations and documentation (ideas only):
https://github.com/MaximusAnax/portfolio_optimizer (MIT)
https://github.com/gcosta151/RS-Portfolio-Opt-Python (Apache-2.0)
https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html
https://pypi.org/project/statsmodels/ (BSD-3-Clause, called as a dependency)
"""

import hashlib
import json
import os
import signal
import warnings
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
TRADING_DAYS = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted Open/Close (auto_adjust=False), with forward "
    "total-return adjustment from ex-date distributions and the same session's open"
)


def fetch_prices(config):
    symbols = config["universe"]
    start = pd.Timestamp(config["warmup_start"])
    end = pd.Timestamp(config["end"])
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    key = hashlib.sha256(repr((symbols, str(start), str(end))).encode()).hexdigest()[:16]
    snapshot = cache / f"yahoo_ohlc_actions_{key}.csv"
    if snapshot.exists():
        with snapshot.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    else:
        frames = {}
        with TemporaryDirectory(dir=cache, prefix="yahoo_session_") as session_cache:
            yf.set_tz_cache_location(session_cache)
            for ticker in symbols:
                bars = yf.Ticker(ticker).history(
                    start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    auto_adjust=False,
                    actions=True,
                    timeout=15,
                )
                if bars.empty or "Dividends" not in bars or "Stock Splits" not in bars:
                    raise ValueError(f"Incomplete Yahoo history for {ticker}")
                bars.index = pd.DatetimeIndex(bars.index).tz_localize(None).normalize()
                frames[ticker] = bars[["Open", "Close"]].assign(
                    Distribution=bars["Dividends"] + bars.get("Capital Gains", 0.0)
                )
        prices = pd.concat(frames, axis=1).sort_index()
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if (
        prices.empty
        or not prices.index.is_unique
        or not prices.index.is_monotonic_increasing
        or prices.index[0] < start
        or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] < end - pd.Timedelta(days=7)
        or prices.index[-1] > end
        or not np.isfinite(prices.to_numpy()).all()
    ):
        raise ValueError("Missing, misaligned or malformed Yahoo history")
    if not snapshot.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache, delete=False) as out:
            staged = Path(out.name)
            out.write(fetched_at + "\n")
            prices.to_csv(out)
        try:
            os.replace(staged, snapshot)
        finally:
            staged.unlink(missing_ok=True)
    return prices, fetched_at


def total_return_prices(prices, symbols):
    opens = prices.xs("Open", axis=1, level=1)[symbols]
    closes = prices.xs("Close", axis=1, level=1)[symbols]
    distributions = prices.xs("Distribution", axis=1, level=1)[symbols]
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Yahoo prices and distributions are outside the expected range")
    # Yahoo already normalizes prices and distributions for splits. Reinvest
    # distributions into synthetic units at the ex-date open without any close input.
    adjustment = (1.0 + distributions / opens).cumprod()
    return opens * adjustment, closes * adjustment


def fit_regimes(market_returns):
    model = MarkovRegression(market_returns * 100.0, k_regimes=2, switching_variance=True)
    start = model.start_params
    start[model.parameters["regime_transition"]] = [0.95, 0.05]
    with warnings.catch_warnings(), np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        warnings.simplefilter("ignore", ConvergenceWarning)
        try:
            fit = model.fit(start_params=start, em_iter=12, maxiter=100, cov_type="none", disp=False)
        except (ValueError, RuntimeError, np.linalg.LinAlgError):
            return None
    if not fit.mle_retvals["converged"] or not np.isfinite(fit.llf):
        return None
    # statsmodels stores transitions and joint probabilities as [destination, origin].
    transition = fit.regime_transition[:, :, 0].T
    current = fit.filtered_marginal_probabilities[-1]
    pairs = fit.smoothed_joint_probabilities.transpose(2, 1, 0)
    if not all(np.isfinite(item).all() for item in (transition, current, pairs)):
        return None
    return transition, current, pairs


def conditional_moments(gross_returns, posterior_pairs, prior):
    """Estimate gross-return moments by destination, then by origin and destination."""
    # Use one feature vector so all means and second moments use identical weights.
    outer_returns = np.einsum("ta,tb->tab", gross_returns, gross_returns)
    samples = np.concatenate((gross_returns, outer_returns.reshape(len(gross_returns), -1)), axis=1)
    mass = posterior_pairs.sum(axis=0)
    weighted_sum = np.einsum("tij,tk->ijk", posterior_pairs, samples)

    pooled = samples.mean(axis=0)
    destination = (weighted_sum.sum(axis=0) + prior * pooled) / (mass.sum(axis=0)[:, None] + prior)
    by_pair = (weighted_sum + prior * destination[None, :, :]) / (mass[..., None] + prior)
    return by_pair, np.broadcast_to(destination, by_pair.shape)


def forecast_moments(transition, current, moments, horizon, n_assets):
    """Compound first and cross-product moments over all Markov paths."""
    gross_mean = moments[..., :n_assets]
    gross_cross = moments[..., n_assets:].reshape(2, 2, n_assets, n_assets)
    mean_kernel = transition[:, :, None] * gross_mean
    cross_kernel = transition[:, :, None, None] * gross_cross
    first = np.ones((2, n_assets))
    second = np.ones((2, n_assets, n_assets))
    for _ in range(horizon):
        first = np.einsum("ija,ja->ia", mean_kernel, first)
        second = np.einsum("ijab,jab->iab", cross_kernel, second)
    mean = current @ first
    covariance = np.einsum("i,iab->ab", current, second) - np.outer(mean, mean)
    covariance = (covariance + covariance.T) / 2.0
    covariance += np.eye(n_assets) * max(1e-10, 1e-10 - np.linalg.eigvalsh(covariance)[0])
    return mean - 1.0, covariance


def rolling_forecasts(opens, closes, config, include_destination=False):
    dates = opens.index
    months = dates.to_period("M")
    lag = config["signal_lag_sessions"]
    lookback = config["lookback_sessions"]
    market = closes[config["regime_ticker"]].pct_change().to_numpy()
    open_values = opens.to_numpy()
    # Row d measures open d to open d+1. The last usable row at close t is t-1.
    gross = open_values[1:] / open_values[:-1]
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    forecasts = {}
    fallback_dates = []
    for fill in first_sessions + lag - 1:
        if fill >= len(dates) or dates[fill] < pd.Timestamp(config["start"]):
            continue
        cutoff = fill - lag
        first = cutoff - lookback + 1
        if first < 1:
            raise ValueError("Warmup is too short for the first monthly fit")

        # Pair at row d is state close d-1 -> state close d. Drop the left
        # boundary pair and the final pair, whose open d+1 is still unknown.
        past_gross = gross[first + 1:cutoff]
        fit = fit_regimes(market[first:cutoff + 1])
        if fit is None:
            fallback_dates.append(dates[fill])
            transition = np.eye(2)
            current = np.full(2, 0.5)
            posterior_pairs = np.full((len(past_gross), 2, 2), 0.25)
        else:
            transition, current, pairs = fit
            posterior_pairs = pairs[1:-1]
        current = current @ np.linalg.matrix_power(transition, lag - 1)
        by_pair, by_destination = conditional_moments(
            past_gross, posterior_pairs, config["moment_prior_sessions"]
        )
        cases = (by_pair, by_destination) if include_destination else (by_pair,)
        forecasts[dates[fill]] = tuple(
            forecast_moments(transition, current, moments, config["forecast_sessions"], len(opens.columns))
            for moments in cases
        )
    return forecasts, fallback_dates


def choose_weights(mean, covariance, risk_aversion):
    n_assets = len(mean)

    def loss(weights):
        return 100.0 * (0.5 * risk_aversion * (weights @ covariance @ weights) - weights @ mean)

    def gradient(weights):
        return 100.0 * (risk_aversion * (covariance @ weights) - mean)

    solution = minimize(
        loss, np.full(n_assets, 1.0 / n_assets), jac=gradient, method="SLSQP",
        bounds=[(0.0, 1.0)] * n_assets,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or not np.isfinite(solution.x).all():
        raise RuntimeError(f"Mean-variance optimization failed: {solution.message}")
    weights = np.where(solution.x > 1e-10, solution.x, 0.0)
    return weights / weights.sum()


def rebalance(positions, cash, opening, weights, friction):
    current = positions * opening
    before = current.sum() + cash

    def required(value):
        return value + friction * np.abs(value * weights - current).sum() - before

    # Net the sell and buy legs at the open. Solve for the amount left after
    # both costs before converting target dollar amounts to synthetic units.
    available = brentq(required, 0.0, before, xtol=1e-14)
    target = available * weights
    changes = target - current
    gross_traded = np.abs(changes).sum()
    residual_cash = before - target.sum() - friction * gross_traded
    if residual_cash < -1e-10 * before:
        raise RuntimeError("Rebalance exceeded available cash")
    return (
        target / opening,
        max(residual_cash, 0.0),
        gross_traded / before,
        int(np.count_nonzero(np.abs(changes) > 1e-10 * before)),
    )


def simulate(opens, closes, targets, friction):
    positions = np.zeros(len(opens.columns))
    cash = previous_value = 1.0
    daily = []
    for date, opening, closing in zip(opens.index, opens.to_numpy(), closes.to_numpy(), strict=True):
        turnover, trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, trades = rebalance(positions, cash, opening, targets[date], friction)
        value = positions @ closing + cash
        daily.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily, reference_returns):
    returns = daily["return"].to_numpy()
    excess = returns - reference_returns.loc[daily.index].to_numpy()
    path = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** (TRADING_DAYS / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() * np.sqrt(TRADING_DAYS) / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(TRADING_DAYS) / excess_vol) if excess_vol else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1.0)),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily["n_trades"].sum()),
    }


def check_config(config):
    if not (
        pd.Timestamp(config["warmup_start"]) < pd.Timestamp(config["start"])
        <= pd.Timestamp(config["is_end"]) < pd.Timestamp(config["end"])
    ):
        raise ValueError("Dates must be ordered as warmup, start, IS end, and final end")
    if not isinstance(config["signal_lag_sessions"], int) or config["signal_lag_sessions"] < 1:
        raise ValueError("The signal lag must be at least one trading session")
    if config["lookback_sessions"] < 30 or config["forecast_sessions"] < 1:
        raise ValueError("The lookback must be at least 30 sessions and the horizon at least one")
    if config["moment_prior_sessions"] <= 0 or config["risk_aversion"] <= 0:
        raise ValueError("Moment prior and risk aversion must be positive")
    symbols = config["universe"]
    if len(symbols) != len(set(symbols)) or not {"SPY", "BIL"}.issubset(symbols):
        raise ValueError("SPY and BIL must be included in the ETF universe without duplicates")
    for key in ("regime_ticker", "excess_reference", "benchmark_ticker"):
        if config[key] not in symbols:
            raise ValueError(f"{key} must also be in the ETF universe")
    if config["excess_reference"] != "BIL":
        raise ValueError("Use BIL for excess Sharpe in this specification")
    if any(config[key] < 0 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Cost and slippage must be nonnegative")
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    multiplier = config["robustness"]["higher_cost_multiplier"]
    if multiplier <= 1.0 or friction * multiplier >= 1.0:
        raise ValueError("The cost sensitivity must increase costs, with total below 100% per leg")
    return friction


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    friction = check_config(config)
    prices, fetched_at = fetch_prices(config)
    warm_opens, warm_closes = total_return_prices(prices, config["universe"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    start, split = pd.Timestamp(config["start"]), pd.Timestamp(config["is_end"])
    reference = config["excess_reference"]
    reference_returns = warm_closes[reference].pct_change().loc[start:].copy()
    opens, closes = warm_opens.loc[start:], warm_closes.loc[start:]
    reference_returns.iloc[0] = closes[reference].iloc[0] / opens[reference].iloc[0] - 1.0
    is_opens, is_closes = opens.loc[:split], closes.loc[:split]
    if len(is_opens) < 2 or len(opens) - len(is_opens) < 2:
        raise ValueError("Both evaluation periods need at least two sessions")

    is_forecasts, is_fallbacks = rolling_forecasts(
        warm_opens.loc[:split], warm_closes.loc[:split], config, include_destination=True
    )
    official_aversion = config["risk_aversion"]
    is_targets = {date: choose_weights(*moments[0], official_aversion) for date, moments in is_forecasts.items()}
    trials = 1
    print("ROBUSTNESS: IS only", flush=True)
    for aversion in config["robustness"]["risk_aversion"]:
        targets = {date: choose_weights(*moments[0], aversion) for date, moments in is_forecasts.items()}
        result = simulate(is_opens, is_closes, targets, friction)
        trials += 1
        print(f"  risk_aversion={aversion}: {json.dumps(metrics(result, reference_returns), allow_nan=False)}")
    destination_targets = {
        date: choose_weights(*moments[1], official_aversion) for date, moments in is_forecasts.items()
    }
    alternative = simulate(is_opens, is_closes, destination_targets, friction)
    trials += 1
    print(f"  destination_only: {json.dumps(metrics(alternative, reference_returns), allow_nan=False)}")
    multiplier = config["robustness"]["higher_cost_multiplier"]
    alternative = simulate(is_opens, is_closes, is_targets, friction * multiplier)
    trials += 1
    print(f"  cost_and_slippage_x{multiplier}: {json.dumps(metrics(alternative, reference_returns), allow_nan=False)}")

    full_forecasts, fallback_dates = rolling_forecasts(warm_opens, warm_closes, config)
    targets = {date: choose_weights(*moments[0], official_aversion) for date, moments in full_forecasts.items()}
    if is_targets.keys() != {date for date in targets if date <= split} or any(
        not np.array_equal(weights, targets[date]) for date, weights in is_targets.items()
    ):
        raise RuntimeError("IS signals changed when OOS data was appended")
    results = simulate(opens, closes, targets, friction)
    if not results["n_trades"].loc[:split].any() or not results["n_trades"].loc[results.index > split].any():
        raise RuntimeError("The default specification requires executed trades in both periods")
    benchmark_ticker = config["benchmark_ticker"]
    benchmark_weights = (opens.columns == benchmark_ticker).astype(float)
    benchmark = simulate(opens, closes, {opens.index[0]: benchmark_weights}, friction)

    def periods(daily):
        return {
            "is": metrics(daily.loc[:split], reference_returns),
            "oos": metrics(daily.loc[daily.index > split], reference_returns),
            "full": metrics(daily, reference_returns),
        }

    official = periods(results)
    benchmark_results = periods(benchmark)
    print(f"REGIME_FIT_FALLBACKS: IS={len(is_fallbacks)} FULL={len(fallback_dates)}")
    for period, values in official.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} ({benchmark_ticker}): "
              f"{json.dumps(benchmark_results[period], allow_nan=False)}")
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": str(opens.index[0].date()), "end": str(opens.index[-1].date())},
        **official,
        "benchmark": {"name": f"{benchmark_ticker} buy and hold", **benchmark_results},
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测")
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1):
        main()

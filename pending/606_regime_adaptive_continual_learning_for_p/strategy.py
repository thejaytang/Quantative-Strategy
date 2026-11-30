"""Cross-asset regime allocation inspired by ReCAP.

Paper: https://arxiv.org/abs/2606.00143
Authors' minimal ReCAP code (no license listed): https://github.com/Dumail/ReCAP
Related HMM allocation (no license listed): https://github.com/cookfishbro/regime-switching-allocation
Related research notebook: https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
Packages reviewed: https://pypi.org/project/hmmlearn/ and https://pypi.org/project/scikit-learn/
The allocation and execution code below is original.
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import json
import signal

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    regimes: int
    training_sessions: int
    prior_sessions: int
    covariance_diagonal_share: float
    gmm_regularization: float
    gmm_restarts: int
    risk_aversion: float
    max_asset_weight: float
    annual_volatility_target: float
    seed: int


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    distribution_delay_days: int


def price_panels(raw, assets, risk_free, first, last):
    close = raw["Close"][assets]
    sessions = close.index[close.notna().any(axis=1)]
    if not sessions.is_unique or not sessions.is_monotonic_increasing or len(sessions) < 2:
        raise ValueError("Incomplete or unordered Yahoo Finance history.")
    if sessions[-1] < last - pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance history ends before the configured range.")
    close = close.loc[sessions]
    opens = raw["Open"].loc[sessions, assets]
    risk_free_close = raw["Close"][risk_free].reindex(sessions)
    trade_data = pd.concat([opens, close], axis=1).to_numpy()
    rf_data = risk_free_close.loc[first - pd.Timedelta(days=7):last].to_numpy()
    if not np.isfinite(trade_data).all() or (trade_data <= 0).any():
        raise ValueError("Missing or invalid ETF price on a trading session.")
    if not len(rf_data) or not np.isfinite(rf_data).all() or (rf_data <= 0).any():
        raise ValueError("Missing or invalid risk-free ETF prices.")

    symbols = [*assets, risk_free]
    distributions = raw["Dividends"].loc[sessions, symbols].fillna(0.0)
    if "Capital Gains" in raw:
        gains = raw["Capital Gains"].reindex(index=sessions, columns=symbols).fillna(0.0)
        distributions = distributions + gains
    if not np.isfinite(distributions).to_numpy().all() or (distributions < 0).to_numpy().any():
        raise ValueError("Invalid Yahoo Finance cash distribution.")
    rf = (risk_free_close + distributions[risk_free]).div(risk_free_close.shift(1)).sub(1)
    return opens, close, distributions[assets], rf


def load_market(config, first, last):
    assets = config["universe"]
    risk_free = config["risk_free_ticker"]
    feature = config["features"]
    symbols = sorted({*assets, risk_free, feature["long_yield"], feature["short_yield"]})
    start = config["dates"]["history_start"]
    end = (last + pd.Timedelta(days=1)).date().isoformat()
    cache_key = sha256(repr(("split-adjusted-actions-v1", symbols, start, end)).encode()).hexdigest()[:16]
    cache_file = CACHE_DIR / f"yahoo_{cache_key}.csv"
    if cache_file.exists():
        with cache_file.open() as stream:
            fetched = datetime.fromisoformat(stream.readline().strip()).isoformat()
            raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        return raw, price_panels(raw, assets, risk_free, first, last), fetched

    CACHE_DIR.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix=".yfinance-", dir=CACHE_DIR) as vendor_cache:
        yf.set_tz_cache_location(vendor_cache)
        for _ in range(2):
            raw = yf.download(
                symbols, start=str(start), end=end, auto_adjust=False, actions=True,
                progress=False, threads=5, timeout=12, multi_level_index=True,
            )
            try:
                panels = price_panels(raw, assets, risk_free, first, last)
                rates = raw["Close"][[feature["long_yield"], feature["short_yield"]]].dropna()
                if rates.empty or rates.index[-1] < last - pd.Timedelta(days=7):
                    raise ValueError("Incomplete Treasury quote history.")
                break
            except (ValueError, KeyError) as error:
                failure = error
        else:
            raise RuntimeError("Yahoo Finance download failed data checks.") from failure
    fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE_DIR, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(fetched + "\n")
            raw.to_csv(stream)
            stream.flush()
            pending.replace(cache_file)
        finally:
            pending.unlink(missing_ok=True)
    return raw, panels, fetched


def build_features(close, distributions, rate_quotes, settings):
    trend = settings["trend_sessions"]
    equity, duration = settings["equity"], settings["long_treasury"]
    nominal, real = settings["nominal_treasury"], settings["inflation_linked_treasury"]
    high_yield, short_yield = settings["long_yield"], settings["short_yield"]
    rate_delay = settings["yield_lag_sessions"]

    growth = (close + distributions).div(close.shift(1))
    log_returns = np.log(growth)
    trend_returns = log_returns.rolling(trend).sum()
    paired_quotes = rate_quotes[[high_yield, short_yield]].dropna()
    curve = paired_quotes[high_yield] - paired_quotes[short_yield]
    aligned_curve = curve.reindex(close.index, method="ffill").shift(rate_delay)
    quote_dates = curve.index.to_series().reindex(close.index, method="ffill").shift(rate_delay)
    age = close.index.to_series() - quote_dates
    recent = age.le(pd.Timedelta(days=settings["yield_max_age_days"]))
    if (age[recent] <= pd.Timedelta(0)).any():
        raise ValueError("A Treasury quote entered a same-date feature.")

    features = pd.DataFrame({
        "equity_trend": trend_returns[equity],
        "equity_volatility": log_returns[equity].rolling(settings["volatility_sessions"]).std(),
        "equity_treasury_correlation": log_returns[equity].rolling(trend).corr(log_returns[duration]),
        "inflation_linked_relative_return": trend_returns[real] - trend_returns[nominal],
        "treasury_curve": aligned_curve.where(recent),
    })
    return features


def conditional_moments(returns, probabilities, model):
    pooled_mean = returns.mean(axis=0)
    pooled_cov = np.cov(returns, rowvar=False, ddof=0)
    diagonal_share = model.covariance_diagonal_share
    pooled_cov = (1.0 - diagonal_share) * pooled_cov + diagonal_share * np.diag(np.diag(pooled_cov))
    pooled_second = pooled_cov + np.outer(pooled_mean, pooled_mean)
    prior_sessions = model.prior_sessions
    means, covariances = [], []
    for p in probabilities.T:
        denominator = p.sum() + prior_sessions
        mean = (p @ returns + prior_sessions * pooled_mean) / denominator
        second = ((returns.T * p) @ returns + prior_sessions * pooled_second) / denominator
        cov = second - np.outer(mean, mean)
        means.append(mean)
        covariances.append(cov)
    return np.asarray(means), np.asarray(covariances)


def optimize_state(mean, covariance, model):
    """Maximize annualized mean minus a variance penalty on the capped simplex."""
    mean = mean * SESSIONS_PER_YEAR
    covariance = covariance * SESSIONS_PER_YEAR

    def objective(weight):
        return 0.5 * model.risk_aversion * (weight @ covariance @ weight) - mean @ weight

    def gradient(weight):
        return model.risk_aversion * (covariance @ weight) - mean

    n_assets = len(mean)
    result = minimize(
        objective, np.full(n_assets, 1.0 / n_assets), jac=gradient, method="SLSQP",
        bounds=[(0.0, model.max_asset_weight)] * n_assets,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"State allocation failed: {result.message}")
    return result.x


def strategy_weights(features, opens, distributions, decision, model, lag):
    # A feature at s has a label from open(s+lag) through open(s+lag+1).
    # The last included exit open is on the decision date.
    end = decision - lag
    start = end - model.training_sessions
    if start < 0:
        raise ValueError("Insufficient pre-sample history for the configured training window.")
    history = features[start:end]
    current = features[decision:decision + 1]
    entry = opens[start + lag:decision]
    exit_open = opens[start + lag + 1:decision + 1]
    exit_distribution = distributions[start + lag + 1:decision + 1]
    usable = np.isfinite(history).all(axis=1)
    if usable.sum() < 0.95 * model.training_sessions or not np.isfinite(current).all():
        raise ValueError("Missing regime features in the decision or training window.")
    returns = ((exit_open + exit_distribution) / entry - 1.0)[usable]
    history = history[usable]
    scaler = StandardScaler().fit(history)
    standardized = scaler.transform(history)
    mixture = GaussianMixture(
        n_components=model.regimes, covariance_type="diag", reg_covar=model.gmm_regularization,
        n_init=model.gmm_restarts, max_iter=200, tol=1e-3, random_state=model.seed,
    ).fit(standardized)
    if not mixture.converged_:
        raise RuntimeError("Gaussian mixture failed to converge.")
    historical_probabilities = mixture.predict_proba(standardized)
    current_probabilities = mixture.predict_proba(scaler.transform(current))[0]
    means, covariances = conditional_moments(returns, historical_probabilities, model)
    allocations = [optimize_state(mean, cov, model) for mean, cov in zip(means, covariances)]
    weights = current_probabilities @ np.asarray(allocations)

    state_means = means @ weights
    state_variances = np.einsum("i,kij,j->k", weights, covariances, weights)
    between_states = (state_means - current_probabilities @ state_means) ** 2
    variance = current_probabilities @ (state_variances + between_states)
    estimated_volatility = np.sqrt(max(variance, 1e-12) * SESSIONS_PER_YEAR)
    return weights * min(1.0, model.annual_volatility_target / estimated_volatility)


def monthly_fills(sessions, first, lag):
    for decision in range(1, len(sessions) - lag):
        date = sessions[decision]
        if date >= first and date.month != sessions[decision - 1].month:
            yield decision, decision + lag


def build_targets(features, opens, distributions, first, model, execution):
    features_array = features.to_numpy()
    open_array = opens.to_numpy()
    distribution_array = distributions.to_numpy()
    targets = {}
    for decision, fill in monthly_fills(opens.index, first, execution.lag_sessions):
        weights = strategy_weights(
            features_array, open_array, distribution_array, decision, model, execution.lag_sessions
        )
        if not np.isfinite(weights).all() or weights.min() < -1e-10 or weights.sum() > 1.0 + 1e-10:
            raise ValueError("Invalid target weights.")
        targets[opens.index[fill]] = np.maximum(weights, 0.0)
    return targets


def rebalance(positions, cash, open_prices, weights, execution):
    before = positions * open_prices
    available_value = before.sum() + cash
    changes = weights * available_value - before
    changes[np.abs(changes) < 1e-10 * available_value] = 0.0
    sell = np.maximum(-changes, 0.0)
    buy = np.maximum(changes, 0.0)

    fee = execution.cost_bps / 10_000
    slip = execution.slippage_bps / 10_000
    sell_proceeds = (1.0 - slip) * (1.0 - fee)
    buy_expense = (1.0 + slip) * (1.0 + fee)
    cash += sell.sum() * sell_proceeds
    buy_total = buy.sum() * buy_expense
    if buy_total > cash:
        buy *= cash / buy_total
    cash -= buy.sum() * buy_expense
    if cash < -1e-12 * available_value:
        raise RuntimeError("Opening fills exceeded spendable cash.")
    positions = (before - sell + buy) / open_prices
    return positions, max(0.0, cash), float(sell.sum() + buy.sum()), int(np.count_nonzero(sell + buy))


def simulate(opens, close, distributions, targets, first, execution):
    opens = opens.loc[first:]
    close = close.loc[opens.index]
    distributions = distributions.loc[opens.index]
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    pending_cash = 0.0
    settlements = deque()
    delay = pd.Timedelta(days=execution.distribution_delay_days)
    rows = []
    for date, opening, closing, distribution in zip(
        opens.index, opens.to_numpy(), close.to_numpy(), distributions.to_numpy()
    ):
        while settlements and settlements[0][0] <= date:
            _, amount = settlements.popleft()
            cash += amount
            pending_cash -= amount
        # The owner before the ex-date opening earns the distribution.
        amount = positions @ distribution
        if amount > 0:
            settlements.append((date + delay, amount))
            pending_cash += amount

        turnover, trades = 0.0, 0
        if date in targets:
            opening_value = positions @ opening + cash + pending_cash
            positions, cash, gross, trades = rebalance(positions, cash, opening, targets[date], execution)
            turnover = gross / opening_value
        value = positions @ closing + cash + pending_cash
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily, risk_free):
    returns = daily["return"]
    if len(returns) < 2 or risk_free.reindex(returns.index).isna().any():
        raise ValueError("Insufficient observations for the requested performance period.")
    growth = (1.0 + returns).cumprod()
    volatility = returns.std()
    excess = returns - risk_free.reindex(returns.index)
    excess_volatility = excess.std()
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(growth)) - 1.0),
        "ann_vol": float(annualization * volatility),
        "sharpe": float(annualization * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualization * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily["turnover"].sum()),
        "n_trades": int(daily["n_trades"].sum()),
    }


def split_metrics(daily, risk_free, cutoff):
    return {
        "is": metrics(daily.loc[:cutoff], risk_free),
        "oos": metrics(daily.loc[daily.index > cutoff], risk_free),
        "full": metrics(daily, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    dates = config["dates"]
    first, cutoff, last = (pd.Timestamp(dates[key]) for key in ("first_session", "is_end", "last_session"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    if not pd.Timestamp(dates["history_start"]) < first < cutoff < last:
        raise ValueError("Expected history start < first session < IS end < last session.")
    if execution.lag_sessions < 1 or config["features"]["yield_lag_sessions"] < 1:
        raise ValueError("Execution and Treasury quote lags must be at least one trading session.")
    if execution.distribution_delay_days < 1 or not 0 <= execution.slippage_bps < 10_000:
        raise ValueError("Invalid distribution delay or slippage.")
    if not 0 <= execution.cost_bps < config["robustness"]["higher_cost_bps"] < 10_000:
        raise ValueError("Invalid execution costs or high-cost case.")
    assets = config["universe"]
    if len(assets) < 2 or len(set(assets)) != len(assets):
        raise ValueError("The universe must contain at least two distinct ETFs.")
    if not 1.0 / len(assets) <= model.max_asset_weight <= 1.0:
        raise ValueError("The universe or weight cap makes the allocation infeasible.")
    if min(model.regimes, model.training_sessions, model.prior_sessions, model.gmm_restarts,
           model.gmm_regularization, model.risk_aversion, model.annual_volatility_target) <= 0:
        raise ValueError("Model parameters must be positive.")
    if not 0 <= model.covariance_diagonal_share <= 1:
        raise ValueError("Covariance diagonal share must be between zero and one.")

    raw, (opens, close, distributions, risk_free), fetched = load_market(config, first, last)
    is_opens, is_close, is_distributions = (frame.loc[:cutoff] for frame in (opens, close, distributions))
    is_features = build_features(is_close, is_distributions, raw["Close"].loc[:cutoff], config["features"])
    print(f"DATA_FETCHED_AT: {fetched}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date cash distributions")
    print("ROBUSTNESS: IS only")
    is_targets = build_targets(is_features, is_opens, is_distributions, first, model, execution)
    is_reference = simulate(is_opens, is_close, is_distributions, is_targets, first, execution)
    print("  default | " + json.dumps(metrics(is_reference, risk_free), allow_nan=False))
    trials = {(model, execution)}
    stress = config["robustness"]
    for regimes in dict.fromkeys(stress["regimes"]):
        variant = replace(model, regimes=regimes)
        if (variant, execution) in trials:
            continue
        targets = build_targets(is_features, is_opens, is_distributions, first, variant, execution)
        daily = simulate(is_opens, is_close, is_distributions, targets, first, execution)
        trials.add((variant, execution))
        print(f"  regimes={regimes} | " + json.dumps(metrics(daily, risk_free), allow_nan=False))
    higher_cost = replace(execution, cost_bps=stress["higher_cost_bps"])
    daily = simulate(is_opens, is_close, is_distributions, is_targets, first, higher_cost)
    trials.add((model, higher_cost))
    print(f"  cost_bps={higher_cost.cost_bps} | " + json.dumps(metrics(daily, risk_free), allow_nan=False))

    features = build_features(close, distributions, raw["Close"], config["features"])
    targets = build_targets(features, opens, distributions, first, model, execution)
    official = simulate(opens, close, distributions, targets, first, execution)
    pd.testing.assert_frame_equal(is_reference, official.loc[:cutoff], check_exact=True)
    for date, weights in is_targets.items():
        np.testing.assert_array_equal(weights, targets[date])
    is_fills = official.loc[:cutoff, "n_trades"].sum()
    oos_fills = official.loc[official.index > cutoff, "n_trades"].sum()
    if min(is_fills, oos_fills) == 0:
        raise RuntimeError("The official strategy must execute in both evaluation periods.")

    benchmark_weights = np.full(len(assets), 1.0 / len(assets))
    benchmark_targets = {
        opens.index[fill]: benchmark_weights
        for _, fill in monthly_fills(opens.index, first, execution.lag_sessions)
    }
    benchmark = simulate(opens, close, distributions, benchmark_targets, first, execution)
    stats = split_metrics(official, risk_free, cutoff)
    benchmark_stats = split_metrics(benchmark, risk_free, cutoff)
    data_range = f"{official.index[0].date()} to {official.index[-1].date()}"
    name = "Monthly equal-weight ETF basket"
    print("LOOKAHEAD_SELF_CHECK: close signal, later open sizing and fills, nonnegative cash.")
    print("LOOKAHEAD_SELF_CHECK: Treasury quotes delayed, ETF distributions credited to prior positions.")
    print("LOOKAHEAD_SELF_CHECK: split-normalized units, explicit distributions, no adjusted-close fill inputs.")
    print("LOOKAHEAD_SELF_CHECK: standalone IS weights and daily results exactly match the full-run prefix.")
    print(f"已回测 | {data_range} | IS end {cutoff.date()} | Excess reference {config['risk_free_ticker']}")
    for period in ("is", "oos", "full"):
        print(f"  {period.upper()} strategy | " + json.dumps(stats[period], allow_nan=False))
        print(f"  {period.upper()} benchmark | " + json.dumps(benchmark_stats[period], allow_nan=False))
    result = {"strategy": config["strategy"], "data_range": data_range, **stats,
              "benchmark": {"name": name, **benchmark_stats}}
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1):
        main()

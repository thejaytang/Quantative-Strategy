"""C220, a discrete multi-asset adaptation of Pohlschmidt and Zhu (2026).

Paper: https://arxiv.org/abs/2610.14821
Implementation references, with no third-party source copied:
pykalman (New BSD): https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py
https://pypi.org/project/pykalman/
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
QuantConnect Research (Apache-2.0): https://github.com/QuantConnect/Research
https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb
Related research note: https://aiquantforge.com/articles/ex-ante-and-scenario-conditional-value-of-information-in-dynamic-portfolio-choic
"""

import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


BASE = Path(__file__).resolve().parent
CACHE = BASE / "data_cache"
SESSIONS = 252
REGIMES = {-1: "easing", 0: "unchanged", 1: "tightening"}


@dataclass(frozen=True)
class Model:
    price_window_sessions: int
    prior_annual_excess: float
    prior_annual_drift_variance: float
    covariance_diagonal_weight: float
    decision_horizon_years: float
    risk_aversion: float
    max_risky_weight: float
    macro_series: str
    macro_publication_lag_days: int
    macro_change_sessions: int
    macro_change_threshold_pp: float
    macro_history_months: int
    macro_min_matching_months: int
    macro_precision_fraction: float
    learn_prices: bool = True


def write_cache(frame, destination):
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as output:
        temporary = Path(output.name)
        try:
            frame.to_csv(output)
            output.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)


def load_prices(tickers, start, end):
    end_exclusive = end + pd.Timedelta(days=1)
    tag = "_".join(tickers)
    path = CACHE / f"yahoo_ohlc_actions_{tag}_{start.date()}_{end.date()}.csv"
    if path.exists():
        prices = pd.read_csv(path, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=CACHE) as temporary:
            yf.set_tz_cache_location(temporary)
            prices = yf.download(
                list(tickers), start=str(start.date()), end=str(end_exclusive.date()),
                auto_adjust=False, actions=True, repair=False, threads=False,
                ignore_tz=True, progress=False, timeout=15,
            )
    if prices.empty or not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("No dated Yahoo Finance prices")
    prices = prices.sort_index().loc[start:end]
    fields = ["Open", "Close", "Dividends", "Stock Splits"]
    required = pd.MultiIndex.from_product([fields, tickers])
    bars = prices.reindex(columns=required).to_numpy()
    if (
        prices.empty or not prices.index.is_unique
        or prices.index[0] > start + pd.Timedelta(days=7)
        or prices.index[-1] < end - pd.Timedelta(days=7)
        or not np.isfinite(bars).all()
        or (prices[["Open", "Close"]] <= 0).any().any()
    ):
        raise ValueError("Incomplete or invalid Yahoo Finance history")
    if not path.exists():
        write_cache(prices, path)
    return prices, path.stat().st_mtime


def load_policy(series, start, end):
    start = start - pd.Timedelta(days=15)
    path = CACHE / f"fred_{series}_{start.date()}_{end.date()}.csv"
    if path.exists():
        raw = pd.read_csv(path, index_col=0, parse_dates=True)
    else:
        query = urlencode({"id": series, "cosd": start.date(), "coed": end.date()})
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?{query}"
        with urlopen(url, timeout=20) as response:
            raw = pd.read_csv(response, index_col=0, parse_dates=True)
    rates = pd.to_numeric(raw[series], errors="coerce").dropna().sort_index().loc[start:end]
    if (
        rates.empty or not rates.index.is_unique or not np.isfinite(rates).all()
        or rates.index[-1] < end - pd.Timedelta(days=7)
    ):
        raise ValueError(f"Incomplete or invalid FRED {series} history")
    if not path.exists():
        write_cache(rates, path)
    return rates, path.stat().st_mtime


def market_relatives(prices, tickers):
    """Open uses only the prior close, the opening print and known ex-date events."""
    closes = prices["Close"].loc[:, tickers]
    opens = prices["Open"].loc[:, tickers]
    distributions = prices["Dividends"].loc[:, tickers]
    if "Capital Gains" in prices:
        distributions = distributions.add(prices["Capital Gains"], fill_value=0)
    # Yahoo already expresses OHLC and distributions in split-normalized units.
    # The ex-date adjustment models total-return reinvestment for prior exposure.
    opening_basis = closes.shift(1) - distributions
    if (opening_basis.iloc[1:] <= 0).any().any():
        raise ValueError("Invalid ex-date opening basis")
    return opens.div(opening_basis), closes.div(opens)


def policy_regimes(index, rates, model):
    cutoff = index - pd.Timedelta(days=model.macro_publication_lag_days)
    available = pd.Series(rates.reindex(cutoff, method="ffill").to_numpy(), index=index)
    change = available.diff(model.macro_change_sessions)
    threshold = model.macro_change_threshold_pp
    return (change.ge(threshold).astype(float) - change.le(-threshold)).where(change.notna())


def quadratic_weights(drift, risk, model):
    dimension = len(drift)
    penalty = model.risk_aversion * risk

    def loss(weights):
        return 0.5 * weights @ penalty @ weights - drift @ weights

    result = minimize(
        loss, np.zeros(dimension), jac=lambda weights: penalty @ weights - drift,
        bounds=[(0.0, model.max_risky_weight)] * dimension,
        constraints=[{"type": "ineq", "fun": lambda weights: 1.0 - weights.sum(),
                      "jac": lambda weights: -np.ones_like(weights)}],
        method="SLSQP", options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Allocation solver failed: {result.message}")
    risky = np.clip(result.x, 0.0, model.max_risky_weight)
    risky /= max(risky.sum(), 1.0)
    return np.r_[risky, max(0.0, 1.0 - risky.sum())]


def monthly_targets(excess, regimes, first_day, lag, model):
    """Map execution rows to an earlier signal row, long-only weights and its regime."""
    dates = excess.index
    months = dates.to_period("M")
    starts = np.r_[0, np.flatnonzero(months[1:] != months[:-1]) + 1]
    prior_covariance = np.eye(excess.shape[1]) * model.prior_annual_drift_variance
    prior_mean = np.full(excess.shape[1], model.prior_annual_excess)
    price_observations = excess.to_numpy()
    cumulative = np.vstack([np.zeros(excess.shape[1]), np.cumsum(price_observations[1:], axis=0)])
    block_excess = cumulative[starts[1:]] - cumulative[starts[:-1]]
    block_years = np.diff(starts) / SESSIONS
    block_regimes = regimes.iloc[starts[:-1]].to_numpy()
    targets = {}
    window = model.price_window_sessions
    for row in starts:
        fill = row + lag
        if fill >= len(dates) or dates[row] < first_day or row < window:
            continue
        cutoff = row - window
        sample = price_observations[cutoff + 1:row + 1]
        covariance = np.cov(sample, rowvar=False) * SESSIONS
        covariance = np.atleast_2d(covariance)
        shrinkage = model.covariance_diagonal_weight
        covariance = (
            (1 - shrinkage) * covariance
            + shrinkage * np.diag(np.diag(covariance))
            + np.eye(excess.shape[1]) * 1e-8
        )
        regime = regimes.iat[row]
        mean, uncertainty = prior_mean, prior_covariance
        if model.learn_prices:
            years = window / SESSIONS
            evidence = sample.sum(axis=0)
            # Every macro block ends before the first return of the price window.
            stop = np.searchsorted(starts[1:], cutoff, side="right")
            first = max(0, stop - model.macro_history_months)
            match = block_regimes[first:stop] == regime
            if model.macro_precision_fraction > 0 and match.sum() >= model.macro_min_matching_months:
                observed_years = block_years[first:stop][match].sum()
                macro_mean = block_excess[first:stop][match].sum(axis=0) / observed_years
                macro_years = model.macro_precision_fraction * min(years, observed_years)
                evidence = evidence + macro_years * macro_mean
                years += macro_years
            # Gaussian information update with observation covariance Σ per year.
            scaled_prior_precision = covariance / model.prior_annual_drift_variance
            system = scaled_prior_precision + years * np.eye(excess.shape[1])
            mean = np.linalg.solve(system, scaled_prior_precision @ prior_mean + evidence)
            uncertainty = np.linalg.solve(system, covariance)
        risk = covariance + model.decision_horizon_years * uncertainty
        targets[fill] = (row, quadratic_weights(mean, risk, model), REGIMES.get(regime))
    return targets


def rebalance(positions, cash, weights, rate):
    """Scale all targets to the most affordable post-cost exposure at the open."""
    opening_value = positions.sum() + cash
    low, high = 0.0, opening_value
    for _ in range(53):
        estimate = (low + high) / 2
        target = estimate * weights
        total = target.sum() + rate * np.abs(target - positions).sum()
        if total <= opening_value:
            low = estimate
        else:
            high = estimate
    target = low * weights
    traded = np.abs(target - positions)
    cash = opening_value - (target.sum() + rate * traded.sum())
    if cash < 0 or np.any(target < 0):
        raise RuntimeError("Rebalance exceeds available cash or implies short exposure")
    return target, cash, traded.sum() / opening_value, int((traded > opening_value * 1e-10).sum())


def simulate(overnight, intraday, targets, first_day, lag, rate):
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    regime = None
    records = []
    overnight_values, intraday_values = overnight.to_numpy(), intraday.to_numpy()
    for row in range(overnight.index.searchsorted(first_day), len(overnight)):
        positions = positions * overnight_values[row]
        turnover, trades = 0.0, 0
        if row in targets:
            signal_row, weights, regime = targets[row]
            if row - signal_row != lag or lag < 1:
                raise RuntimeError("Signal must precede execution by the configured session lag")
            positions, cash, turnover, trades = rebalance(positions, cash, weights, rate)
        positions = positions * intraday_values[row]
        value = positions.sum() + cash
        records.append((value / previous_value - 1, turnover, trades, regime))
        previous_value = value
    return pd.DataFrame(records, index=overnight.loc[first_day:].index,
                        columns=["return", "turnover", "n_trades", "regime"])


def metrics(daily, cash_returns):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Too few sessions for performance metrics")
    excess = returns - cash_returns.loc[returns.index]
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annualized = np.sqrt(SESSIONS)
    volatility, excess_volatility = returns.std(), excess.std()
    return {
        "cagr": float(wealth[-1] ** (SESSIONS / len(returns)) - 1),
        "ann_vol": float(volatility * annualized),
        "sharpe": float(returns.mean() * annualized / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * annualized / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily["turnover"].sum() * SESSIONS / len(returns)),
        "n_trades": int(daily["n_trades"].sum()),
    }


def robustness_variants(model, settings, rate):
    for window in settings["price_window_sessions"]:
        yield f"price_window_{window}", replace(model, price_window_sessions=window), rate
    for fraction in settings["macro_precision_fraction"]:
        yield f"macro_precision_{fraction}", replace(model, macro_precision_fraction=fraction), rate
    yield "price_only", replace(model, macro_precision_fraction=0.0), rate
    yield "fixed_drift_belief", replace(model, learn_prices=False), rate
    yield "higher_cost", model, rate * settings["execution_cost_multiplier"]


def main():
    signal.alarm(12 * 60)
    config = yaml.safe_load((BASE / "config.yaml").read_text(encoding="utf-8"))
    history, first, split, end = (
        pd.Timestamp(config["dates"][key]) for key in ("history_start", "start", "is_end", "end")
    )
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    model = Model(**config["model"])
    if (
        not history < first < split < end
        or not isinstance(lag, int) or lag < 1
        or min(execution["cost_bps"], execution["slippage_bps"]) < 0 or rate >= 1
        or not 0 <= rate * config["robustness"]["execution_cost_multiplier"] < 1
        or model.macro_publication_lag_days < 1
        or model.price_window_sessions < 2
        or model.prior_annual_drift_variance <= 0
        or not 0 < model.max_risky_weight <= 1
        or not 0 <= model.covariance_diagonal_weight <= 1
        or model.macro_min_matching_months < 1 or model.macro_change_sessions < 1
        or model.macro_change_threshold_pp <= 0 or model.macro_precision_fraction < 0
        or model.macro_history_months < model.macro_min_matching_months
        or model.risk_aversion <= 0 or model.decision_horizon_years < 0
    ):
        raise ValueError("Invalid dates, execution settings or model parameters")
    risky = config["universe"]
    cash_proxy, benchmark = config["cash_proxy"], config["benchmark"]
    if not risky or len(set(risky)) != len(risky) or cash_proxy in risky:
        raise ValueError("Risky universe must contain unique tickers distinct from the cash proxy")
    portfolio = [*risky, cash_proxy]
    tickers = sorted(set([*portfolio, benchmark]))

    CACHE.mkdir(exist_ok=True)
    prices, price_time = load_prices(tickers, history, end)
    rates, policy_time = load_policy(model.macro_series, history, end)
    overnight, intraday = market_relatives(prices, tickers)
    returns = overnight * intraday - 1
    regimes = policy_regimes(returns.index, rates, model)
    excess = returns[risky].sub(returns[cash_proxy], axis=0)

    print("DATA_FETCHED_AT: " + datetime.fromtimestamp(max(price_time, policy_time), timezone.utc)
          .isoformat(timespec="seconds"), flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized OHLC, prior-close ex-date total-return adjustment")
    targets = monthly_targets(excess, regimes, first, lag, model)
    if not targets:
        raise RuntimeError("No executable signal in the requested period")
    daily = simulate(overnight[portfolio], intraday[portfolio], targets, first, lag, rate)
    is_daily = daily.loc[:split]
    oos_daily = daily.loc[daily.index > split]
    if not is_daily["n_trades"].sum() or not oos_daily["n_trades"].sum():
        raise RuntimeError("Both periods must contain actual simulated fills")

    benchmark_fill = min(targets)
    benchmark_targets = {benchmark_fill: (targets[benchmark_fill][0], np.ones(1), None)}
    benchmark_daily = simulate(overnight[[benchmark]], intraday[[benchmark]],
                               benchmark_targets, first, lag, rate)
    cash_returns = returns[cash_proxy]
    is_excess, is_regimes = excess.loc[:split], regimes.loc[:split]
    is_overnight, is_intraday = overnight.loc[:split, portfolio], intraday.loc[:split, portfolio]
    prefix_targets = monthly_targets(is_excess, is_regimes, first, lag, model)
    official_prefix = {row: target for row, target in targets.items() if row < len(is_excess)}
    if prefix_targets.keys() != official_prefix.keys() or any(
        source != official_prefix[row][0] or regime != official_prefix[row][2]
        or not np.array_equal(weights, official_prefix[row][1])
        for row, (source, weights, regime) in prefix_targets.items()
    ):
        raise RuntimeError("Sample-prefix check failed: future observations changed earlier targets")

    print("ROBUSTNESS (IS only)")
    print("official_default: " + json.dumps(metrics(is_daily, cash_returns), allow_nan=False))
    trials = 1
    comparisons = {}
    for name, variant, fees in robustness_variants(model, config["robustness"], rate):
        variant_targets = monthly_targets(is_excess, is_regimes, first, lag, variant)
        variant_daily = simulate(is_overnight, is_intraday, variant_targets, first, lag, fees)
        print(f"{name}: " + json.dumps(metrics(variant_daily, cash_returns), allow_nan=False))
        if name in {"price_only", "fixed_drift_belief"}:
            comparisons[name] = variant_daily["return"]
        trials += 1

    differences = {
        name: (is_daily["return"] - series) * SESSIONS for name, series in comparisons.items()
    }
    for regime, rows in is_daily.groupby("regime"):
        print(f"REGIME_IS {regime}: " + json.dumps({
            "sessions": len(rows),
            "mean_annualized_return_difference": {
                name: float(series.loc[rows.index].mean()) for name, series in differences.items()
            },
        }, allow_nan=False))

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        "is": metrics(is_daily, cash_returns),
        "oos": metrics(oos_daily, cash_returns),
        "full": metrics(daily, cash_returns),
        "benchmark": {"ticker": benchmark, **metrics(benchmark_daily, cash_returns)},
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOKAHEAD_CHECK: earlier targets identical with truncated history; "
          "positive fill lag, delayed policy observations, open sizing and ex-date adjustment")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: " + json.dumps(result[label], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))
    signal.alarm(0)


if __name__ == "__main__":
    main()

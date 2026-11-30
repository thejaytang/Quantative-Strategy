"""C316: cardinality-constrained S&P 500 tracking with SPDR sector and industry ETFs.

Paper: https://arxiv.org/abs/2503.18609
2025 full text: https://arxiv.org/pdf/2503.18609v1
Author data companion, consulted for provenance: https://github.com/cristianoarbex/cardinalityPortfolioData
Related implementations, consulted for ideas only:
https://portfoliooptimizationbook.com/python-code/python-index-tracking.html
https://github.com/dppalomar/sparseIndexTracking (GPL-3.0)
https://github.com/skfolio/skfolio (BSD-3-Clause)
https://pypi.org/project/skfolio/
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
Universe reference:
https://www.spglobal.com/spdji/en/documents/additional-material/sp-indices-fa-us-index-funds-and-exchange-traded-funds-201111.pdf
"""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close"]
ACTION_FIELDS = ["Dividends", "Capital Gains", "Stock Splits"]


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    rebalance_months: int
    cardinality: int
    min_weight: float
    mean_penalty: float
    enhancement_annual: float


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    distribution_cash_lag_sessions: int


def get_bars(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(repr((tickers, start, end)).encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_ohlc_actions_v1_{cache_key}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return bars, fetched_at

    collected = {}
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(prefix="yf_", dir=CACHE) as cache_dir:
        yf.set_tz_cache_location(cache_dir)
        for _ in range(3):
            remaining = [ticker for ticker in tickers if ticker not in collected]
            if not remaining:
                break
            response = yf.download(
                remaining, start=start, end=end_exclusive, interval="1d",
                auto_adjust=False, repair=False, actions=True, ignore_tz=True,
                timeout=12, threads=4, progress=False, group_by="ticker",
                multi_level_index=True,
            )
            for ticker in remaining:
                if ticker not in response.columns.get_level_values(0):
                    continue
                series = response[ticker].copy()
                required = PRICE_FIELDS + ["Dividends"]
                if not set(required).issubset(series) or series[PRICE_FIELDS].dropna().empty:
                    continue
                for field in ACTION_FIELDS:
                    if field not in series:
                        series[field] = 0.0
                    series[field] = series[field].fillna(0.0)
                collected[ticker] = series[PRICE_FIELDS + ACTION_FIELDS]

    missing = set(tickers) - collected.keys()
    if missing:
        raise RuntimeError(f"Yahoo Finance returned no usable data for {sorted(missing)}")
    bars = pd.concat({ticker: collected[ticker] for ticker in tickers}, axis=1).sort_index()
    bars.index = pd.DatetimeIndex(bars.index).tz_localize(None).normalize()
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        with gzip.open(temp_path, "wt") as destination:
            destination.write(fetched_at + "\n")
            bars.to_csv(destination)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return bars, fetched_at


def market_data(bars, universe, benchmark, risk_free):
    def field(name):
        return bars.xs(name, axis=1, level=1)

    if not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be unique and ascending")
    opens, closes = (field(name) for name in PRICE_FIELDS)
    session_mask = opens.notna().any(axis=1) | closes.notna().any(axis=1)
    opens, closes = opens.loc[session_mask], closes.loc[session_mask]
    opens = opens.where(np.isfinite(opens) & (opens > 0))
    closes = closes.where(np.isfinite(closes) & (closes > 0))
    references = [benchmark, risk_free]
    if opens[references].isna().any().any() or closes[references].isna().any().any():
        raise ValueError("Missing benchmark or risk-free quote")
    distributions = (field("Dividends") + field("Capital Gains")).loc[session_mask]
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid Yahoo cash distributions")
    # Yahoo daily Open/Close are already split-normalized. Use only same-date
    # cash distributions and two adjacent closes to compute total returns.
    gross = (closes + distributions) / closes.shift(1)
    return opens[universe], closes[universe], distributions[universe], np.log(gross), opens[benchmark]


def single_asset_lad(asset, response):
    """The through-origin LAD slope is the weighted median of response/asset."""
    nonzero = asset != 0
    if not nonzero.any():
        return 0.0
    ratios = response[nonzero] / asset[nonzero]
    order = np.argsort(ratios, kind="stable")
    cumulative = np.cumsum(np.abs(asset[nonzero][order]))
    return ratios[order[np.searchsorted(cumulative, cumulative[-1] / 2)]]


def multiple_lad_residual(assets, target):
    """Solve the boxed LAD dual, with one equality per regression coefficient."""
    result = linprog(
        -target, A_eq=assets.T, b_eq=np.zeros(assets.shape[1]),
        bounds=(-1, 1), method="highs-ds",
    )
    if not result.success:
        raise RuntimeError(f"LAD regression failed: {result.message}")
    # HiGHS reports derivatives of the minimized dual value in the RHS.
    coefficients = -result.eqlin.marginals
    return target - assets @ coefficients


def forward_lad(returns, target, cardinality):
    """Apply the paper's no-intercept residual screen and multivariate refit."""
    candidates = list(range(returns.shape[1]))
    selected = []
    residual = target
    for step in range(cardinality):
        slopes = [single_asset_lad(returns[:, column], residual) for column in candidates]
        losses = np.mean(np.abs(residual[:, None] - returns[:, candidates] * slopes), axis=0)
        best = int(np.argmin(losses))
        selected.append(candidates.pop(best))
        if step == 0:
            residual = target - returns[:, selected[0]] * slopes[best]
        elif step + 1 < cardinality:
            residual = multiple_lad_residual(returns[:, selected], target)
    return selected


def fit_weights(window, universe, benchmark, model):
    usable = np.flatnonzero(np.isfinite(window[universe].to_numpy()).all(axis=0))
    if len(usable) < model.cardinality:
        raise ValueError(f"Insufficient trailing ETF data at {window.index[-1].date()}")
    asset_returns = window[universe].to_numpy()[:, usable]
    daily_enhancement = np.log1p(model.enhancement_annual) / SESSIONS_PER_YEAR
    target = window[benchmark].to_numpy() + daily_enhancement
    # Percent units keep the linear program's numerical tolerances small
    # relative to daily returns. They do not change the LAD coefficients.
    chosen = forward_lad(100 * asset_returns, 100 * target, model.cardinality)
    price_paths = np.vstack((np.ones(len(chosen)), np.exp(asset_returns[:, chosen].cumsum(axis=0))))

    def loss(weights):
        basket = price_paths @ weights
        residual = 100 * (np.diff(np.log(basket)) - target)
        gradient = 100 * np.diff(price_paths / basket[:, None], axis=0)
        mean_residual = residual.mean()
        value = np.mean(residual ** 2) + model.mean_penalty * mean_residual ** 2
        derivative = 2 * (gradient.T @ residual / len(residual)
                          + model.mean_penalty * mean_residual * gradient.mean(axis=0))
        return value, derivative

    result = minimize(
        loss, np.full(len(chosen), 1 / len(chosen)), jac=True, method="SLSQP",
        bounds=[(model.min_weight, 1.0)] * len(chosen),
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if (not result.success or not np.isfinite(result.x).all()
            or abs(result.x.sum() - 1) > 1e-8 or result.x.min() < model.min_weight - 1e-8):
        raise RuntimeError(f"Weight optimization failed at {window.index[-1].date()}: {result.message}")
    weights = np.zeros(len(universe))
    weights[usable[chosen]] = result.x / result.x.sum()
    return weights


def rebalance(positions, cash, quotes, weights, execution):
    """Size the post-cost basket at opening quotes with cash available at that open."""
    needed = (positions > 0) | (weights > 0)
    if not np.isfinite(quotes[needed]).all():
        raise ValueError("Missing opening quote on a rebalance")
    open_prices = quotes[needed]
    old_values = positions[needed] * open_prices
    active_weights = weights[needed]
    opening_value = cash + old_values.sum()
    commission = execution.cost_bps / 10_000
    slip = execution.slippage_bps / 10_000
    buy_factor = (1 + slip) * (1 + commission)
    sell_factor = (1 - slip) * (1 - commission)

    def remaining_cash(delta):
        return (cash + np.maximum(-delta, 0).sum() * sell_factor
                - np.maximum(delta, 0).sum() * buy_factor)

    # Feasible side of the funding equation, including both execution frictions.
    low, high = 0.0, opening_value
    for _ in range(48):
        midpoint = (low + high) / 2
        if remaining_cash(midpoint * active_weights - old_values) >= 0:
            low = midpoint
        else:
            high = midpoint

    new_positions = np.zeros_like(positions)
    new_positions[needed] = low * active_weights / open_prices
    delta = (new_positions[needed] - positions[needed]) * open_prices
    cash_after = remaining_cash(delta)
    if cash_after < -1e-12 * opening_value:
        raise RuntimeError("Rebalance exceeded cash available at the open")
    turnover = float(np.abs(delta).sum() / opening_value)
    trades = int(np.count_nonzero(np.abs(delta) > 1e-10 * opening_value))
    return new_positions, max(cash_after, 0.0), turnover, trades


def simulate(market, universe, benchmark, start, end, model, execution):
    opens, closes, distributions, log_returns, _ = market
    first = closes.index.searchsorted(pd.Timestamp(start))
    last = closes.index.searchsorted(pd.Timestamp(end), side="right")
    if first - execution.lag_sessions - model.lookback_sessions + 1 < 1 or first >= last:
        raise ValueError("Insufficient simulation dates or warm-up")
    if not (0 < model.cardinality < len(universe)
            and model.cardinality < model.lookback_sessions
            and model.rebalance_months > 0 and 12 % model.rebalance_months == 0
            and 0 < model.min_weight < 1 / model.cardinality
            and model.mean_penalty >= 0 and model.enhancement_annual > -1
            and execution.lag_sessions >= 1 and execution.distribution_cash_lag_sessions >= 1
            and 0 <= execution.cost_bps < 10_000 and 0 <= execution.slippage_bps < 10_000):
        raise ValueError("Invalid strategy parameters")

    dates = closes.index
    periods = (dates.year * 12 + dates.month - 1) // model.rebalance_months
    opening_quotes = opens.to_numpy()
    closing_quotes = closes.to_numpy()
    payouts = distributions.to_numpy()
    positions = np.zeros(len(universe))
    cash = previous_value = 1.0
    due = np.zeros(last + execution.distribution_cash_lag_sessions)
    receivables = 0.0
    observations = []
    for index in range(first, last):
        cash += due[index]
        receivables -= due[index]
        distribution = float(positions @ payouts[index])
        turnover, trades = 0.0, 0
        if index == first or periods[index] != periods[index - 1]:
            signal = index - execution.lag_sessions
            window = log_returns.iloc[signal + 1 - model.lookback_sessions:signal + 1]
            weights = fit_weights(window, universe, benchmark, model)
            positions, cash, turnover, trades = rebalance(
                positions, cash, opening_quotes[index], weights, execution)

        # Existing shares are entitled on the ex-date, including shares sold
        # at that open. The receivable enters valuation after execution.
        due[index + execution.distribution_cash_lag_sessions] += distribution
        receivables += distribution
        invested = positions > 0
        close = closing_quotes[index, invested]
        if not np.isfinite(close).all():
            raise ValueError(f"Missing close for an open position on {dates[index].date()}")
        value = cash + receivables + positions[invested] @ close
        observations.append((value / previous_value - 1, turnover, trades))
        previous_value = value

    return pd.DataFrame(observations, index=dates[first:last], columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free_returns):
    daily_returns = daily_results["return"]
    path = np.r_[1.0, (1 + daily_returns).cumprod().to_numpy()]
    years = len(daily_results) / SESSIONS_PER_YEAR
    ann_vol = daily_returns.std() * np.sqrt(SESSIONS_PER_YEAR)
    excess = daily_returns - risk_free_returns.loc[daily_results.index]
    sharpe = daily_returns.mean() * SESSIONS_PER_YEAR / ann_vol if ann_vol > 0 else None
    sharpe_excess = (excess.mean() / excess.std() * np.sqrt(SESSIONS_PER_YEAR)
                     if excess.std() > 0 else None)
    return {
        "cagr": float(path[-1] ** (1 / years) - 1),
        "ann_vol": float(ann_vol),
        "sharpe": float(sharpe) if sharpe is not None else None,
        "sharpe_excess": float(sharpe_excess) if sharpe_excess is not None else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1)),
        "total_return": float(path[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def tracking_error(daily_results, comparison):
    active = daily_results["return"] - comparison.loc[daily_results.index, "return"]
    return float(np.sqrt(SESSIONS_PER_YEAR * np.mean(active ** 2)))


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe, benchmark, risk_free = (config[key] for key in ("universe", "benchmark", "risk_free_proxy"))
    tickers = [*universe, benchmark, risk_free]
    if len(tickers) != len(set(tickers)):
        raise ValueError("Universe, benchmark and risk-free tickers must be distinct")
    data_start, start, is_end, end = (config[key] for key in
                                     ("data_start", "backtest_start", "is_end", "backtest_end"))
    if not data_start < start < is_end < end:
        raise ValueError("Expected warm-up, backtest start, IS end and backtest end in chronological order")
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    bars, fetched_at = get_bars(tickers, data_start, end)
    market = market_data(bars, universe, benchmark, risk_free)
    closes, log_returns, benchmark_open = market[1], market[3], market[4]
    if (closes.index[0] > pd.Timestamp(data_start) + pd.Timedelta(days=7)
            or closes.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=7)):
        raise ValueError("Yahoo bars do not cover the requested dates")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized Open/Close; ex-date cash distributions", flush=True)
    print("OFFICIAL_PARAMETERS: " + json.dumps({"model": asdict(model), "execution": asdict(execution)}))

    in_sample_market = tuple(frame.loc[:is_end] for frame in market)
    is_dates = closes.loc[start:is_end].index
    comparison = pd.DataFrame({"return": np.expm1(log_returns.loc[start:end, benchmark]),
                               "turnover": 0.0, "trades": 0})
    first = comparison.index[0]
    benchmark_close = bars.loc[first, (benchmark, "Close")]
    comparison.loc[first] = [benchmark_close / benchmark_open.loc[first] - 1, 1.0, 1]
    risk_free_returns = np.expm1(log_returns[risk_free])
    risk_free_returns.loc[first] = bars.loc[first, (risk_free, "Close")] / bars.loc[first, (risk_free, "Open")] - 1
    is_comparison, is_rate = comparison.loc[is_dates], risk_free_returns.loc[is_dates]

    trials = 0
    print(f"ROBUSTNESS: IS only through {is_end}; official parameters fixed in config.yaml")
    for variant in config["robustness"]:
        scenario = simulate(
            in_sample_market, universe, benchmark, start, is_end,
            replace(model, **variant.get("model", {})),
            replace(execution, **variant.get("execution", {})),
        )
        trials += 1
        print(json.dumps({"variant": variant, "is": metrics(scenario, is_rate),
                          "tracking_error": tracking_error(scenario, is_comparison)}, allow_nan=False))

    official = simulate(market, universe, benchmark, start, end, model, execution)
    trials += 1
    split = official.index.searchsorted(pd.Timestamp(is_end), side="right")
    periods = {"is": official.iloc[:split], "oos": official.iloc[split:], "full": official}
    if any(period["trades"].sum() <= 0 for period in periods.values()):
        raise RuntimeError("Official run must contain executed trades in IS and OOS")

    result = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
    }
    for label, period in periods.items():
        result[label] = metrics(period, risk_free_returns)
        print(label.upper(), json.dumps(result[label], allow_nan=False))
        print(f"{label.upper()}_TRACKING_ERROR: {tracking_error(period, comparison):.8f}")
        print(f"BENCHMARK_{label.upper()} {benchmark} "
              + json.dumps(metrics(comparison.loc[period.index], risk_free_returns), allow_nan=False))
    result["benchmark"] = {"symbol": benchmark, **metrics(comparison, risk_free_returns)}
    prior_trials = config["prior_combos_tried"]
    print(f"CURRENT_SPEC_COMBOS_TRIED: {trials}")
    print(f"PRIOR_METHOD_COMBOS_TRIED: {prior_trials}")
    print(f"PARAM_COMBOS_TRIED: {trials + prior_trials}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

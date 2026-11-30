"""Walk-forward ETF allocation using a discrete factor model with forward views.

Paper: https://arxiv.org/abs/2509.11528
Related replication package: https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010
Author research pages: https://anasabdelhakmi.github.io/ and https://www.andreaslimoncello.net/research
Research references, with no source code incorporated:
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/black_litterman.html (MIT)
https://pypi.org/project/pyportfolioopt/ (MIT)
https://www.statsmodels.org/stable/examples/notebooks/generated/autoregressions.html (BSD-3-Clause)
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py (Apache-2.0)
"""

from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.linalg import pinvh
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]
SESSIONS_PER_YEAR = 252
SESSIONS_PER_MONTH = 21
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted Open/Close; total return with ex-date cash "
    "distributions reinvested at the open"
)


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(f"{symbols}:{start}:{end}:v1".encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_{cache_key}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        return prices, fetched_at

    exclusive_end = (end + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=CACHE) as temporary:
        yf.set_tz_cache_location(temporary)
        frames = {}
        for symbol in symbols:
            ticker = yf.Ticker(symbol)
            for _ in range(2):
                frame = ticker.history(
                    start=start.date().isoformat(), end=exclusive_end, interval="1d",
                    auto_adjust=False, actions=True, repair=False, timeout=10,
                )
                if not frame.empty:
                    break
            if frame.empty:
                raise RuntimeError(f"No Yahoo Finance daily history for {symbol}")
            frame.index = frame.index.tz_localize(None).normalize()
            if "Capital Gains" not in frame:
                frame["Capital Gains"] = 0.0
            frames[symbol] = frame[PRICE_FIELDS]

        prices = pd.concat(frames, axis=1).swaplevel(axis=1).sort_index(axis=1)
        validate_prices(prices)
        fetched_at = datetime.now(timezone.utc)
        temporary_path = Path(temporary) / path.name
        with gzip.open(temporary_path, "wt") as stream:
            stream.write(fetched_at.isoformat() + "\n")
            prices.to_csv(stream)
        temporary_path.replace(path)
    return prices, fetched_at


def validate_prices(prices):
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance sessions must be unique and sorted")
    if not np.isfinite(prices.to_numpy()).all():
        raise ValueError("Incomplete or non-finite prices or cash actions; check the source history")
    if (prices[["Open", "Close"]] <= 0).any().any():
        raise ValueError("Non-positive open or close in Yahoo Finance history")


def prepare_prices(prices, assets, model, publication_lag):
    close = prices["Close"]
    opening = prices["Open"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    # The opening multiplier contains the current open, ex-date cash, and previous close.
    overnight = (opening + distributions) / close.shift(1)
    intraday = close / opening
    log_total_return = np.log(overnight[assets] * intraday[assets]).cumsum()

    index = prices.index
    window = pd.DateOffset(months=model["dividend_lookback_months"])
    dividend_totals = prices["Dividends"][assets].cumsum().to_numpy()
    prefix = np.vstack([np.zeros(len(assets)), dividend_totals])
    left = index.searchsorted(index - window, side="right")
    yields = pd.DataFrame(
        (prefix[1:] - prefix[left]) / close[assets].to_numpy(), index=index, columns=assets
    )
    yields.loc[index < index[0] + window] = np.nan
    return overnight, intraday, log_total_return, yields.shift(publication_lag)


def fit_diagonal(past, observed, max_slope=None):
    """Fit one intercept and slope per column, with a mean-reversion bound for AR fits."""
    past_mean = past.mean(axis=0)
    observed_mean = observed.mean(axis=0)
    centered = past - past_mean
    squared = (centered ** 2).sum(axis=0)
    product = (centered * (observed - observed_mean)).sum(axis=0)
    slope = np.divide(product, squared, out=np.zeros_like(product), where=squared > 1e-16)
    if max_slope is not None:
        slope = np.clip(slope, 0.0, max_slope)
    return observed_mean - slope * past_mean, slope


def ar_forecast(current, intercept, slope, steps):
    persistence = slope ** steps
    return persistence * current + intercept * (1.0 - persistence) / (1.0 - slope)


def estimate_weights(factors, returns, daily_factors, view_matrix, model):
    past, observed = factors[:-1], factors[1:]
    factor_intercept, monthly_slope = fit_diagonal(past, observed, max_slope=0.995)
    return_intercept, exposure = fit_diagonal(past, returns)
    factor_errors = observed - (factor_intercept + monthly_slope * past)
    return_errors = returns - (return_intercept + exposure * past)
    joint = np.cov(np.column_stack([factor_errors, return_errors]), rowvar=False)
    n = past.shape[1]
    log_mean = return_intercept + exposure * observed[-1]
    log_cov = joint[n:, n:]

    if view_matrix is not None:
        horizon = model["view_horizon_months"]
        prior = ar_forecast(observed[-1], factor_intercept, monthly_slope, horizon)
        daily_intercept, daily_slope = fit_diagonal(
            daily_factors[:-1], daily_factors[1:], max_slope=0.9999
        )
        view = ar_forecast(daily_factors[-1], daily_intercept, daily_slope, horizon * SESSIONS_PER_MONTH)

        # Propagate the first factor innovation to the view horizon, then condition
        # the joint distribution of next-month returns and the noisy terminal views.
        powers = monthly_slope ** np.arange(horizon)[:, None]
        terminal_cov = joint[:n, :n] * (powers.T @ powers)
        return_view_cov = (joint[n:, :n] * powers[-1]) @ view_matrix.T
        view_cov = (1.0 + model["view_noise_scale"]) * (view_matrix @ terminal_cov @ view_matrix.T)
        gain = return_view_cov @ pinvh(view_cov)
        log_mean = log_mean + gain @ (view_matrix @ (view - prior))
        log_cov = log_cov - gain @ return_view_cov.T

    log_cov = (log_cov + log_cov.T) / 2.0
    gross_mean = np.exp(log_mean + np.diag(log_cov) / 2.0)
    expected_return = gross_mean - 1.0
    risk = np.outer(gross_mean, gross_mean) * np.expm1(log_cov)
    shrinkage = model["covariance_shrinkage"]
    risk = (1.0 - shrinkage) * risk + shrinkage * np.diag(np.diag(risk))
    risk *= model["risk_aversion"]

    result = minimize(
        lambda weights: 0.5 * weights @ risk @ weights - expected_return @ weights,
        x0=np.full(n, 1.0 / n),
        jac=lambda weights: risk @ weights - expected_return,
        method="SLSQP",
        bounds=[(0.0, model["max_weight"])] * n,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-10, "maxiter": 150},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Allocation optimizer failed: {result.message}")
    return result.x / result.x.sum()


def monthly_targets(log_prices, daily_yields, start, end, lag, model, with_views=True):
    sessions = daily_yields.loc[:end].index
    months = sessions.to_period("M")
    month_ends = sessions[~months.duplicated(keep="last")]
    monthly_yields = daily_yields.loc[month_ends].to_numpy()
    monthly_returns = log_prices.loc[month_ends].diff().to_numpy()
    lookback = model["lookback_months"]
    daily_lookback = model["daily_view_lookback_sessions"]
    assets = daily_yields.columns
    view_matrix = None
    if with_views:
        view_matrix = np.array([
            [spread.get(asset, 0.0) for asset in assets] for spread in model["view_spreads"]
        ])

    targets = {}
    for i, signal_date in enumerate(month_ends):
        signal_idx = sessions.get_loc(signal_date)
        fill_idx = signal_idx + lag
        if fill_idx >= len(sessions) or sessions[fill_idx] < start:
            continue
        fill_date = sessions[fill_idx]
        if fill_date <= signal_date:
            raise RuntimeError("Execution must follow the signal close")
        if i < lookback or signal_idx < daily_lookback:
            raise ValueError(f"Insufficient history at {signal_date.date()}")

        factors = monthly_yields[i - lookback:i + 1]
        returns = monthly_returns[i - lookback + 1:i + 1]
        daily_factors = daily_yields.iloc[signal_idx - daily_lookback:signal_idx + 1].to_numpy()
        if not all(np.isfinite(values).all() for values in (factors, returns, daily_factors)):
            raise ValueError(f"Incomplete training window at {signal_date.date()}")
        targets[fill_date] = estimate_weights(factors, returns, daily_factors, view_matrix, model)
    return targets


def rebalance(positions, cash, weights, cost_bps, slippage_bps):
    opening_value = positions.sum() + cash
    differences = opening_value * weights - positions
    differences[np.abs(differences) < opening_value * 1e-10] = 0.0
    sells = np.maximum(-differences, 0.0)
    buys = np.maximum(differences, 0.0)
    fee = cost_bps / 10_000.0
    slip = slippage_bps / 10_000.0
    available = cash + sells.sum() * (1.0 - slip) * (1.0 - fee)
    buy_multiplier = (1.0 + slip) * (1.0 + fee)
    if buys.sum() > 0.0:
        buys *= min(1.0, available / (buy_multiplier * buys.sum()))
    cash = available - buy_multiplier * buys.sum()
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Buy fills exceeded available cash")
    traded = sells + buys
    return positions - sells + buys, max(0.0, cash), traded.sum() / opening_value, np.count_nonzero(traded)


def simulate(overnight, intraday, targets, start, end, execution):
    overnight = overnight.loc[start:end]
    intraday = intraday.loc[overnight.index]
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    rows = []
    for date, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        positions *= gap
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = rebalance(
                positions, cash, targets[date], execution["cost_bps"], execution["slippage_bps"]
            )
        positions *= session
        value = cash + positions.sum()
        rows.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    excess = returns - risk_free.loc[returns.index]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() / volatility * scale) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    assets = config["universe"]
    benchmark, risk_free_symbol = config["benchmark"], config["risk_free"]
    symbols = list(dict.fromkeys([*assets, benchmark, risk_free_symbol]))
    data_start, start, is_end, end = (pd.Timestamp(config["dates"][key]) for key in
                                      ("data_start", "start", "is_end", "end"))
    execution, model = config["execution"], config["model"]
    lag, publication_lag = execution["signal_lag_sessions"], execution["factor_publication_lag_sessions"]
    if min(lag, publication_lag) < 1 or not data_start < start < is_end < end:
        raise ValueError("Require positive lags and ordered sample dates")
    if len(set(assets)) != len(assets) or not 1.0 / len(assets) <= model["max_weight"] <= 1.0:
        raise ValueError("Require a unique universe and a feasible long-only weight cap")
    if any(not 0.0 <= execution[key] < 10_000.0 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Invalid trading costs")
    if any(set(spread) - set(assets) for spread in model["view_spreads"]):
        raise ValueError("View spreads must reference the allocation universe")

    prices, fetched_at = load_prices(symbols, data_start, end)
    validate_prices(prices)
    if not {start, is_end, end}.issubset(prices.index):
        raise ValueError("Backtest start, split and end must be present in the session calendar")
    overnight, intraday, log_prices, yields = prepare_prices(prices, assets, model, publication_lag)
    risk_free = overnight[risk_free_symbol] * intraday[risk_free_symbol] - 1.0
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    targets = monthly_targets(log_prices, yields, start, end, lag, model)
    daily_results = simulate(overnight[assets], intraday[assets], targets, start, end, execution)
    if daily_results["cash"].min() < 0.0:
        raise RuntimeError("Cash went below zero")
    official = {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }
    if min(official[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("Both evaluation periods must contain fills")

    baseline = simulate(overnight[[benchmark]], intraday[[benchmark]],
                        {start: np.ones(1)}, start, end, execution)
    benchmark_metrics = {"ticker": benchmark, **metrics(baseline, risk_free)}
    for period, result in official.items():
        print(f"{period.upper()}: {json.dumps(result, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark_metrics, allow_nan=False)}")

    print("ROBUSTNESS (IS only; the default is fixed)")
    print(f"default: {json.dumps(official['is'], allow_nan=False)}")
    robustness = config["robustness"]
    windows = dict.fromkeys(robustness["lookback_months"])
    variants = [(f"lookback_months={window}", {**model, "lookback_months": window}, True)
                for window in windows if window != model["lookback_months"]]
    if robustness["no_views"]:
        variants.append(("without_views", model, False))
    for label, spec, with_views in variants:
        trial_targets = monthly_targets(log_prices.loc[:is_end], yields.loc[:is_end],
                                        start, is_end, lag, spec, with_views)
        trial = simulate(overnight[assets], intraday[assets], trial_targets, start, is_end, execution)
        print(f"{label}: {json.dumps(metrics(trial, risk_free), allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print(f"FILLS: {official['full']['n_trades']} across {len(targets)} scheduled rebalances")
    print("STATUS: 已回测 | pending review")
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": benchmark_metrics,
    }
    print(f"RESULTS_JSON: {json.dumps(output, ensure_ascii=False, allow_nan=False)}")


if __name__ == "__main__":
    main()

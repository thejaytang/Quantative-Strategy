"""Long-only portfolio transfer from U.S. to global sector ETFs.

Transfer Learning for Portfolio Optimization (2023).
Haoyang Cao, Haotian Gu, Xin Guo, Mathieu Rosenbaum.
https://arxiv.org/abs/2307.13546 (CC BY-NC-ND 4.0).
https://arxiv.org/pdf/2307.13546 (CC BY-NC-ND 4.0).

Reference implementations (ideas only, no copied code):
https://github.com/PyPortfolio/PyPortfolioOpt (MIT).
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py (MIT).
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py (MIT).
https://pypi.org/project/pyportfolioopt/ (MIT).
https://github.com/Kali-Uga/etf-portfolio-optimization (MIT).
https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb (MIT).

Data source: Yahoo Finance daily ETF prices and distributions via yfinance.
"""

import json
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def load_raw_prices(tickers, start, end):
    """Load or capture the raw yfinance table before any modeling transforms."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = sha256(f"yfinance-daily-actions-v1|{tickers}|{start}|{end}".encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{key}.csv"
    prefix = b"# fetched_at="

    if not snapshot.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                list(tickers), start=str(start), end=str(end + timedelta(days=1)),
                interval="1d", group_by="ticker", auto_adjust=False, actions=True,
                repair=False, keepna=True, ignore_tz=True, progress=False,
                multi_level_index=True, threads=4, timeout=12,
            )
        if raw is None or raw.empty or not isinstance(raw.columns, pd.MultiIndex):
            raise RuntimeError("Yahoo Finance returned no ETF price table.")
        prepare_prices(raw, tickers)
        if raw.index[-1] != pd.Timestamp(end):
            raise RuntimeError(f"Yahoo Finance history does not reach {end}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # The yfinance API returns a table. Cache its untouched CSV serialization.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as output:
            pending = Path(output.name)
            try:
                output.write(prefix + fetched_at.encode("ascii") + b"\n" + csv_bytes)
                output.close()
                pending.replace(snapshot)
            finally:
                pending.unlink(missing_ok=True)

    first_line, _, csv_bytes = snapshot.read_bytes().partition(b"\n")
    if not first_line.startswith(prefix):
        raise ValueError(f"Missing snapshot timestamp in {snapshot}.")
    fetched_at = first_line[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers):
    dates = raw.index
    if (
        not isinstance(dates, pd.DatetimeIndex) or dates.hasnans
        or not dates.is_unique or not dates.is_monotonic_increasing
        or not dates.equals(dates.normalize())
    ):
        raise ValueError("Expected unique, ordered session dates.")

    def column(ticker, field):
        if (ticker, field) not in raw:
            raise ValueError(f"Missing {field} for {ticker}.")
        return raw[ticker, field]

    opens = pd.DataFrame({ticker: column(ticker, "Open") for ticker in tickers})
    closes = pd.DataFrame({ticker: column(ticker, "Close") for ticker in tickers})
    distributions = pd.DataFrame({ticker: column(ticker, "Dividends") for ticker in tickers})
    for ticker in tickers:
        if (ticker, "Capital Gains") in raw:
            distributions[ticker] = distributions[ticker] + column(ticker, "Capital Gains")
    for name, table in (("open", opens), ("close", closes), ("distribution", distributions)):
        bad = ~np.isfinite(table) | (table < 0)
        if name != "distribution":
            bad |= table == 0
        if bad.to_numpy().any():
            first_row, first_col = np.argwhere(bad.to_numpy())[0]
            raise ValueError(f"Invalid {name} for {table.columns[first_col]} on {dates[first_row]:%F}.")
    return opens, closes, distributions


def estimate_moments(window):
    estimate = LedoitWolf().fit(window)
    return estimate.location_ * SESSIONS_PER_YEAR, estimate.covariance_ * SESSIONS_PER_YEAR


def psd_root(matrix):
    eigenvalues, eigenvectors = np.linalg.eigh(matrix)
    return (eigenvectors * np.sqrt(np.maximum(eigenvalues, 0))) @ eigenvectors.T


def gaussian_distance(source, target):
    """Wasserstein-2 distance for Gaussian moment estimates in matched coordinates."""
    source_mean, source_cov = source
    target_mean, target_cov = target
    root = psd_root(target_cov)
    overlap = np.trace(psd_root(root @ source_cov @ root))
    mean_gap = source_mean - target_mean
    squared_distance = mean_gap @ mean_gap + np.trace(source_cov + target_cov) - 2 * overlap
    return np.sqrt(max(squared_distance, 0))


def fit_weights(moments, anchor, strength):
    """Maximize annualized return per unit volatility with an optional weight prior."""
    mean, covariance = moments
    size = len(mean)
    equal = np.full(size, 1 / size)
    corners = np.eye(size)
    single_asset_scores = mean / np.sqrt(np.diag(covariance))
    best_corner = corners[int(np.argmax(single_asset_scores))]

    def loss(weights):
        cov_times_weights = covariance @ weights
        volatility = np.sqrt(weights @ cov_times_weights)
        expected_return = mean @ weights
        difference = weights - anchor
        value = -expected_return / volatility + strength * (difference @ difference)
        gradient = (
            -mean / volatility + expected_return * cov_times_weights / volatility**3
            + 2 * strength * difference
        )
        return value, gradient

    if strength == 0 and np.max(mean) <= 0:
        # With all means nonpositive, diversification cannot beat the best single-asset ratio.
        return best_corner

    constraint = {
        "type": "eq", "fun": lambda weights: np.sum(weights) - 1,
        "jac": lambda weights: np.ones_like(weights),
    }
    solutions = []
    starts = (equal, best_corner) if strength == 0 else (equal, anchor, best_corner)
    for start in starts:
        result = minimize(
            loss, start, jac=True, method="SLSQP", bounds=[(0, 1)] * size,
            constraints=constraint, options={"ftol": 1e-10, "maxiter": 150},
        )
        if result.success and np.isfinite(result.fun) and abs(result.x.sum() - 1) < 1e-8:
            weights = np.maximum(result.x, 0)
            solutions.append(weights / weights.sum())
    if not solutions:
        raise RuntimeError("The portfolio optimizer did not converge from any starting point.")
    return min([*solutions, *corners], key=lambda weights: loss(weights)[0])


def monthly_inputs(returns, start, end, source, target, config):
    """Build each fit from returns available at its signal close."""
    inputs = {}
    dates = returns.index
    months = dates.to_period("M")
    lag = config["signal_lag_sessions"]
    source_window = config["source_lookback"]
    target_window = config["target_lookback"]
    for first_session in np.flatnonzero(months[1:] != months[:-1]) + 1:
        signal = first_session - 1
        fill = signal + lag
        if fill >= len(dates) or not start <= dates[fill] <= end:
            continue
        if signal < source_window:
            raise ValueError("Insufficient warm-up before the first simulation fill.")
        source_moments = estimate_moments(
            returns[source].iloc[signal - source_window + 1:signal + 1].to_numpy()
        )
        target_moments = estimate_moments(
            returns[target].iloc[signal - target_window + 1:signal + 1].to_numpy()
        )
        source_weights = fit_weights(source_moments, np.zeros(len(source)), 0)
        source_mean, source_cov = source_moments
        source_sharpe = (source_mean @ source_weights) / np.sqrt(source_weights @ source_cov @ source_weights)
        distance = gaussian_distance(source_moments, target_moments)
        # Reduce the prior's influence for poor source quality or dissimilar distributions.
        gate = np.clip(source_sharpe, 0, 1) / (1 + distance / np.sqrt(np.trace(target_moments[1])))
        inputs[dates[fill]] = (dates[signal], target_moments, source_weights, gate)
    if not inputs:
        raise ValueError("The configured simulation dates contain no scheduled fills.")
    return inputs


def target_weights(inputs, strength):
    return {
        fill: fit_weights(moments, source_weights, strength * gate)
        for fill, (_, moments, source_weights, gate) in inputs.items()
    }


def fill_at_open(positions, cash, prices, weights, expense_rate):
    values = positions * prices
    open_value = values.sum() + cash

    def spent(invested):
        target_values = weights * invested
        turnover_value = np.abs(target_values - values).sum()
        return target_values.sum() + turnover_value * expense_rate

    # Solve the self-financing budget at the open with one fee and slippage rate per side.
    lower, upper = 0.0, open_value
    for _ in range(48):
        middle = (lower + upper) / 2
        if spent(middle) <= open_value:
            lower = middle
        else:
            upper = middle
    target_values = weights * lower
    trade_values = np.abs(target_values - values)
    remaining = open_value - spent(lower)
    if remaining < 0:
        raise RuntimeError("Opening fills exceed available cash.")
    trade_count = int(np.count_nonzero(trade_values > open_value * 1e-10))
    return target_values / prices, remaining, trade_values.sum() / open_value, trade_count


def simulate(prices, weights_by_fill, start, end, capital, cost_bps, slippage_bps):
    opens, closes, distributions = (table.loc[start:end] for table in prices)
    positions = np.zeros(len(opens.columns))
    cash = capital
    previous_value = capital
    expense_rate = (cost_bps + slippage_bps) / 10_000
    daily_results = []
    daily_opens, daily_closes, daily_distributions = (
        table.to_numpy() for table in (opens, closes, distributions)
    )
    for date, opening, closing, distribution in zip(
        opens.index, daily_opens, daily_closes, daily_distributions, strict=True
    ):
        # The previous close's positions earn any ex-date distribution. Credit at the close.
        distribution_cash = positions @ distribution
        turnover, trades = 0.0, 0
        if date in weights_by_fill:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, opening, weights_by_fill[date], expense_rate
            )
        cash += distribution_cash
        value = positions @ closing + cash
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    daily = daily_results["return"]
    excess = daily - risk_free.loc[daily.index]
    growth = np.concatenate(([1.0], (1 + daily).cumprod().to_numpy()))

    def sharpe(series):
        volatility = series.std()
        return float(np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility) if volatility > 0 else None

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(daily.std() * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(daily),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as settings:
        config = yaml.safe_load(settings)
    source, target = map(list, zip(*config["sectors"].values(), strict=True))
    risk_free_symbol = config["risk_free_proxy"]
    tickers = (*source, *target, risk_free_symbol)
    start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("backtest_start", "is_end", "backtest_end")
    )
    if len(source) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Use distinct source, target and risk-free tickers.")
    if not pd.Timestamp(config["data_start"]) < start < is_end < end:
        raise ValueError("Use chronological warm-up, in-sample and out-of-sample dates.")
    if not config["source_lookback"] > config["target_lookback"] >= 2:
        raise ValueError("The source lookback must be longer than the target lookback.")
    lag = config["signal_lag_sessions"]
    if type(lag) is not int or not 1 <= lag <= 15:
        raise ValueError("Use a positive signal lag of at most 15 sessions.")
    strength = config["transfer_strength"]
    alternatives = config["robustness"]["transfer_strengths"]
    multiplier = config["robustness"]["cost_multiplier"]
    strengths = [strength, *alternatives]
    if not all(np.isfinite(value) and value >= 0 for value in strengths) or len(set(strengths)) != len(strengths):
        raise ValueError("Use distinct, nonnegative transfer strengths.")
    cost, slippage, capital = (config[key] for key in ("cost_bps", "slippage_bps", "initial_capital"))
    if not (capital > 0 and cost >= 0 and slippage >= 0 and 1 < multiplier and 0 < (cost + slippage) * multiplier < 10_000):
        raise ValueError("Invalid starting capital, cost, slippage or stress multiplier.")

    raw, fetched_at = load_raw_prices(tickers, config["data_start"], config["backtest_end"])
    opens, closes, distributions = prepare_prices(raw, tickers)
    if closes.index[-1] != end:
        raise ValueError("The price snapshot does not cover the last configured session.")
    returns = (closes + distributions).div(closes.shift(1)).sub(1)
    risk_free = returns[risk_free_symbol]
    prices = (opens[target], closes[target], distributions[target])

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted daily Open/Close, distributions credited on ex-date")
    print("ROBUSTNESS (IS only)")
    is_inputs = monthly_inputs(returns.loc[:is_end], start, is_end, source, target, config)
    base_is_weights = target_weights(is_inputs, strength)
    for value in alternatives:
        variant = simulate(prices, target_weights(is_inputs, value), start, is_end, capital, cost, slippage)
        print(f"  transfer_strength={value:g} {json.dumps(metrics(variant, risk_free), allow_nan=False)}")
    stressed = simulate(prices, base_is_weights, start, is_end, capital, cost * multiplier, slippage * multiplier)
    print(f"  cost_and_slippage_multiplier={multiplier:g} {json.dumps(metrics(stressed, risk_free), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {2 + len(alternatives)}")

    future_inputs = monthly_inputs(
        returns, is_end + pd.Timedelta(days=1), end, source, target, config,
    )
    inputs = {**is_inputs, **future_inputs}
    calendar = returns.index
    for fill, (signal, _, _, _) in inputs.items():
        if calendar.get_loc(fill) - calendar.get_loc(signal) != lag:
            raise RuntimeError("A signal and its opening fill violate the configured lag.")
    official = simulate(
        prices, {**base_is_weights, **target_weights(future_inputs, strength)},
        start, end, capital, cost, slippage,
    )
    equal = np.full(len(target), 1 / len(target))
    benchmark = simulate(prices, dict.fromkeys(inputs, equal), start, end, capital, cost, slippage)
    official_metrics = period_metrics(official, risk_free, is_end)
    benchmark_metrics = period_metrics(benchmark, risk_free, is_end)
    if min(official_metrics["is"]["n_trades"], official_metrics["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Both sample periods must contain simulated executions.")
    print(f"TRANSFER_ACTIVE_REBALANCES: {sum(gate > 0 and strength > 0 for _, _, _, gate in inputs.values())}/{len(inputs)}")
    print("BENCHMARK: Equal-weight target ETFs, monthly, matched fill timing and expenses")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official_metrics[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()}: {json.dumps(benchmark_metrics[period], allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat()},
        **official_metrics,
        "benchmark": {"name": "Equal-weight target ETFs, monthly", **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

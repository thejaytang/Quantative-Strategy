"""GWB-II asset allocation with trailing relative momentum views.

Paper: A Geometric Approach To Asset Allocation With Investor Views,
Alexandre V. Antonov, Koushik Balasubramanian, Alexander Lipton,
Marcos Lopez de Prado (2024), CC BY 4.0.
https://arxiv.org/abs/2406.01199
https://arxiv.org/pdf/2406.01199
https://creativecommons.org/licenses/by/4.0/
Author publication page (reference reading, no code license listed):
https://adialab.squarespace.com/research-series/geometric-approach-to-asset-allocation-with-investor-views

Open-source references (ideas only):
POT (MIT)
https://pythonot.github.io/auto_examples/barycenters/plot_gaussian_barycenter.html
https://pythonot.github.io/_modules/ot/gaussian.html
https://pypi.org/project/POT/
https://github.com/PythonOT/POT/blob/master/LICENSE
PyPortfolioOpt (MIT)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/BlackLitterman.rst
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
Split and distribution reference: https://help.yahoo.com/kb/SLN28256.html
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized open/close (yfinance auto_adjust=False) "
    "with cash distributions reinvested at the ex-date open for prior positions"
)


# --- DATA FETCH (network) ---
def download_missing_tables(missing, start, end, cache_dir):
    import yfinance as yf

    exclusive_end = end + pd.Timedelta(days=1)
    yf.config.debug.hide_exceptions = False
    yf.config.network.retries = 0

    with TemporaryDirectory(prefix="yfinance-", dir=cache_dir) as download_dir:
        yf.set_tz_cache_location(download_dir)
        for symbol, cache_file in missing.items():
            try:
                raw = yf.Ticker(symbol).history(
                    start=start.date().isoformat(),
                    end=exclusive_end.date().isoformat(),
                    interval="1d",
                    auto_adjust=False,
                    back_adjust=False,
                    actions=True,
                    repair=False,
                    keepna=True,
                    timeout=10,
                )
            except Exception as error:
                raise RuntimeError(f"Yahoo Finance download failed for {symbol}: {error}") from error
            if raw.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily rows for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            payload = raw.to_csv(lineterminator="\n").encode("utf-8")
            temp_file = Path(download_dir) / cache_file.name
            temp_file.write_bytes(f"# fetched_at={fetched_at}\n".encode("ascii") + payload)
            temp_file.replace(cache_file)


def fetch_raw_tables(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_files = {}
    for symbol in symbols:
        if re.fullmatch(r"[A-Z][A-Z0-9]{0,9}", symbol) is None:
            raise ValueError(f"Expected a plain ETF symbol, got {symbol!r}")
        cache_files[symbol] = cache_dir / f"{symbol}_{start.date()}_{end.date()}.csv"
    missing = {symbol: file for symbol, file in cache_files.items() if not file.is_file()}
    if missing:
        download_missing_tables(missing, start, end, cache_dir)

    tables = {}
    fetched_times = []
    for symbol, cache_file in cache_files.items():
        header, separator, payload = cache_file.read_bytes().partition(b"\n")
        marker = b"# fetched_at="
        if not separator or not header.startswith(marker):
            raise ValueError(f"Missing timestamp in {cache_file}")
        fetched_at = datetime.fromisoformat(header[len(marker):].decode("ascii"))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Expected a timezone in {cache_file}")
        fetched_times.append(fetched_at)
        tables[symbol] = pd.read_csv(BytesIO(payload), index_col="Date")

    return tables, max(fetched_times).astimezone(timezone.utc).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketReturns:
    overnight: pd.DataFrame
    intraday: pd.DataFrame
    daily: pd.DataFrame

    def through(self, end):
        return MarketReturns(self.overnight.loc[:end], self.intraday.loc[:end], self.daily.loc[:end])


def prepare_market(raw_tables, symbols, start, end):
    overnight, intraday = {}, {}
    sessions = None
    for symbol in symbols:
        raw = raw_tables[symbol]
        dates = pd.DatetimeIndex(pd.to_datetime(raw.index.str.slice(0, 10), format="%Y-%m-%d"))
        if dates.empty or dates.has_duplicates or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid date index for {symbol}")
        if not (start <= dates[0] <= start + pd.Timedelta(days=7)):
            raise ValueError(f"{symbol} is missing the start of the download window")
        if not (end - pd.Timedelta(days=7) <= dates[-1] <= end):
            raise ValueError(f"{symbol} is missing the end of the download window")
        if sessions is None:
            sessions = dates
        elif not dates.equals(sessions):
            raise ValueError(f"Daily session coverage differs for {symbol}")

        prices = raw.set_axis(dates)
        open_close = prices[["Open", "Close"]]
        if not np.isfinite(open_close.to_numpy()).all() or (open_close <= 0).any().any():
            raise ValueError(f"Missing or nonpositive daily open/close for {symbol}")
        distributions = prices["Dividends"]
        if "Capital Gains" in prices:
            distributions = distributions + prices["Capital Gains"]
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Invalid cash distributions for {symbol}")

        # Yahoo OHLC and distributions are already in common split-adjusted units.
        # Only the overnight leg includes the payout for investors in the previous close.
        overnight[symbol] = (prices["Open"] + distributions) / prices["Close"].shift(1)
        intraday[symbol] = prices["Close"] / prices["Open"]

    overnight = pd.DataFrame(overnight)
    intraday = pd.DataFrame(intraday)
    return MarketReturns(overnight, intraday, overnight * intraday - 1.0)


def projection_matrix(views, symbols):
    if any(set(view).difference(symbols) for view in views):
        raise ValueError("All view symbols must appear in the universe")
    projection = np.array(
        [[view.get(symbol, 0.0) for symbol in symbols] for view in views],
        dtype=float,
    )
    if not np.isfinite(projection).all() or not np.allclose(projection.sum(axis=1), 0.0):
        raise ValueError("Relative views must be finite and sum to zero")
    if np.linalg.matrix_rank(projection) != len(views):
        raise ValueError("Relative views must be linearly independent")
    return projection / np.linalg.norm(projection, axis=1, keepdims=True)


def annual_covariance(daily_returns, diagonal_shrinkage):
    covariance = np.cov(daily_returns, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    diagonal = np.diag(np.diag(covariance))
    return (1.0 - diagonal_shrinkage) * covariance + diagonal_shrinkage * diagonal


def gwb_update(prior_mean, prior_cov, projection, view_mean, view_cov, confidence):
    """Apply the projected Gaussian update in Theorem 5.1 and Section 5."""
    strength = confidence / (1.0 - confidence)
    identity = np.eye(len(prior_mean))
    inverse_penalty = np.linalg.solve(identity + strength * (projection.T @ projection), identity)
    projected_prior = inverse_penalty @ prior_cov @ inverse_penalty
    eigenvalues, eigenvectors = np.linalg.eigh(projected_prior)
    if eigenvalues[0] <= 0.0:
        raise ValueError("GWB requires a positive definite prior covariance")
    root = (eigenvectors * np.sqrt(eigenvalues)) @ eigenvectors.T
    inverse_root = (eigenvectors / np.sqrt(eigenvalues)) @ eigenvectors.T

    view_projection = projection @ root
    inner_cov = view_projection.T @ view_cov @ view_projection
    # The inner covariance is singular for rectangular views. Clip roundoff.
    eigenvalues, eigenvectors = np.linalg.eigh(inner_cov)
    inner_root = (eigenvectors * np.sqrt(np.maximum(eigenvalues, 0.0))) @ eigenvectors.T
    transport = inverse_root @ inverse_penalty
    update = inverse_penalty + strength * (transport.T @ inner_root @ transport)
    posterior_mean = inverse_penalty @ (prior_mean + strength * (projection.T @ view_mean))
    posterior_cov = update @ prior_cov @ update.T
    return posterior_mean, posterior_cov


def optimize_weights(expected, covariance, risk_aversion, equal_weights):
    scaled_cov = risk_aversion * covariance

    def objective(weights):
        return 0.5 * (weights @ scaled_cov @ weights) - expected @ weights

    def gradient(weights):
        return scaled_cov @ weights - expected

    result = minimize(
        objective,
        equal_weights,
        jac=gradient,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * len(expected),
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        },
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Mean-variance optimization failed: {result.message}")
    weights = result.x.clip(0.0, 1.0)
    return weights / weights.sum()


def signal_weights(available_returns, projection, model, equal_weights):
    prior_window = model["prior_cov_sessions"]
    view_window = model["view_cov_sessions"]
    momentum_window = model["momentum_sessions"]
    required = max(prior_window, view_window, momentum_window)
    history = available_returns[-required:]
    if len(history) < required or not np.isfinite(history).all():
        raise ValueError("Insufficient trailing price history for monthly signal")

    shrinkage = model["diagonal_shrinkage"]
    risk_aversion = model["risk_aversion"]
    prior_cov = annual_covariance(history[-prior_window:], shrinkage)
    prior_mean = risk_aversion * (prior_cov @ equal_weights)
    growth = np.prod(1.0 + history[-momentum_window:], axis=0)
    momentum = growth ** (SESSIONS_PER_YEAR / momentum_window) - 1.0
    view_mean = projection @ momentum
    view_cov = projection @ annual_covariance(history[-view_window:], shrinkage) @ projection.T
    expected, covariance = gwb_update(prior_mean, prior_cov, projection, view_mean, view_cov, model["confidence"])
    return optimize_weights(expected, covariance, risk_aversion, equal_weights)


def monthly_schedule(sessions, start, lag_sessions):
    months = sessions.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    first_fill = sessions.searchsorted(start)
    return {
        int(signal + lag_sessions): int(signal)
        for signal in month_ends
        if first_fill <= signal + lag_sessions < len(sessions)
    }


def fill_at_open(positions, cash, target_weights, friction):
    """Find the largest affordable target, including two-sided friction."""
    opening_value = positions.sum() + cash
    affordable, upper = 0.0, opening_value
    for _ in range(48):
        trial = (affordable + upper) / 2.0
        traded = np.abs(trial * target_weights - positions).sum()
        if trial + friction * traded <= opening_value:
            affordable = trial
        else:
            upper = trial

    new_positions = affordable * target_weights
    changes = np.abs(new_positions - positions)
    traded = changes.sum()
    cash = opening_value - new_positions.sum() - friction * traded
    if cash < -1e-12 * opening_value:
        raise ArithmeticError("Open fill exceeded available cash")
    trade_count = np.count_nonzero(changes > 1e-9 * opening_value)
    return new_positions, max(cash, 0.0), traded / opening_value, trade_count


def run_path(market, symbols, start, lag_sessions, friction, projection, model=None):
    sessions = market.daily.index
    schedule = monthly_schedule(sessions, start, lag_sessions)
    if not schedule:
        raise ValueError("No monthly rebalance can execute in the requested period")
    overnight = market.overnight[symbols].to_numpy()
    intraday = market.intraday[symbols].to_numpy()
    daily = market.daily[symbols].to_numpy()
    equal_weights = np.full(len(symbols), 1.0 / len(symbols))
    positions = np.zeros(len(symbols))
    cash = previous_value = 1.0
    rows = []
    first_row = sessions.searchsorted(start)
    for row in range(first_row, len(sessions)):
        positions *= overnight[row]
        turnover, trade_count = 0.0, 0
        if row in schedule:
            signal = schedule[row]
            if not 0 <= signal < row:
                raise ValueError("The signal must precede the open fill")
            target = equal_weights if model is None else signal_weights(
                daily[:signal + 1], projection, model, equal_weights
            )
            positions, cash, turnover, trade_count = fill_at_open(positions, cash, target, friction)

        positions *= intraday[row]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, trade_count))
        previous_value = value

    return pd.DataFrame(rows, index=sessions[first_row:], columns=["returns", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["returns"]
    excess = returns - cash_returns.loc[returns.index]
    if len(returns) < 2 or excess.isna().any():
        raise ValueError("Insufficient observations for performance metrics")
    growth = (1.0 + returns).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    years = len(returns) / SESSIONS_PER_YEAR
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(returns.mean() / volatility * annual_scale) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annual_scale) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / peak - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(path, cash_returns, is_end):
    in_sample = path.index <= is_end
    return {
        "is": metrics(path.loc[in_sample], cash_returns),
        "oos": metrics(path.loc[~in_sample], cash_returns),
        "full": metrics(path, cash_returns),
    }


def robustness_cases(model, spec, friction):
    for confidence in spec["confidence"]:
        yield f"confidence={confidence}", {**model, "confidence": confidence}, friction
    for window in spec["view_cov_sessions"]:
        yield f"view_cov_sessions={window}", {**model, "view_cov_sessions": window}, friction
    multiplier = spec["friction_multiplier"]
    yield f"cost_and_slippage_multiplier={multiplier}", model, friction * multiplier


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start = pd.Timestamp(config["data_start"])
    start = pd.Timestamp(config["backtest_start"])
    is_end = pd.Timestamp(config["is_end"])
    end = pd.Timestamp(config["backtest_end"])
    lag = config["lag_sessions"]
    symbols = config["universe"]
    cash_proxy = config["cash_proxy"]
    all_symbols = [*symbols, cash_proxy]
    model = config["model"]
    if not data_start < start < is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Invalid date boundaries or signal lag")
    if len(symbols) < 2 or len(all_symbols) != len(set(all_symbols)):
        raise ValueError("Expected a unique universe and cash proxy")
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    friction = (cost + slippage) / 10_000.0
    if not 0 <= friction < 1 or cost < 0 or slippage < 0:
        raise ValueError("Invalid costs")
    projection = projection_matrix(config["relative_views"], symbols)
    cases = list(robustness_cases(model, config["robustness"], friction))
    for _, settings, trial_friction in [("official", model, friction), *cases]:
        windows = [settings[key] for key in ("prior_cov_sessions", "momentum_sessions", "view_cov_sessions")]
        if (
            any(type(window) is not int or window < 2 for window in windows)
            or not 0 <= settings["confidence"] < 1
            or not 0 <= settings["diagonal_shrinkage"] <= 1
            or not 0 < settings["risk_aversion"]
            or not 0 <= trial_friction < 1
        ):
            raise ValueError("Invalid model or sensitivity parameters")

    raw_tables, fetched_at = fetch_raw_tables(all_symbols, data_start, end)
    market = prepare_market(raw_tables, all_symbols, data_start, end)
    cash_returns = market.daily[cash_proxy]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    in_sample_market = market.through(is_end)
    in_sample_cash = in_sample_market.daily[cash_proxy]
    print("ROBUSTNESS (IS only)")
    trials_run = 0
    for label, settings, trial_friction in cases:
        trial = run_path(in_sample_market, symbols, start, lag, trial_friction, projection, settings)
        print(f"  {label} " + json.dumps(metrics(trial, in_sample_cash), allow_nan=False))
        trials_run += 1

    official = run_path(market, symbols, start, lag, friction, projection, model)
    trials_run += 1
    benchmark = run_path(market, symbols, start, lag, friction, projection)
    official_metrics = period_metrics(official, cash_returns, is_end)
    benchmark_metrics = period_metrics(benchmark, cash_returns, is_end)
    if not all(period["n_trades"] > 0 for period in official_metrics.values()):
        raise ValueError("The official path must record fills in every reported period")

    result = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        **official_metrics,
        "benchmark": {"name": "monthly equal weight, same ETF universe and friction", **benchmark_metrics},
    }
    print("已回测 · 确有交易 · pending review")
    for key in ("is", "oos", "full"):
        print(f"{key.upper()} " + json.dumps(official_metrics[key], allow_nan=False))
        print(f"BENCHMARK {key.upper()} " + json.dumps(benchmark_metrics[key], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials_run}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

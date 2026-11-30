"""Monthly long-only allocation using nonlinear return factors.

Paper: David Breazu (2026), Nonlinear Factor Decomposition via Kolmogorov-Arnold
Networks: A Spectral Approach to Asset Return Analysis, CC BY 4.0.
https://arxiv.org/abs/2603.28257
https://arxiv.org/html/2603.28257v2

Research references (ideas only):
PyKAN, Ziming Liu, MIT: https://github.com/KindXiaoming/pykan
PyKAN distribution, MIT: https://pypi.org/project/pykan/
efficient-kan, Huanqi Cao, MIT: https://github.com/Blealtan/efficient-kan

Data source: Yahoo Finance daily bars and actions via yfinance (Apache-2.0).
https://finance.yahoo.com/
https://github.com/ranaroussi/yfinance
"""

import hashlib
import io
import json
import os
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

# Monthly fits use small matrices and benefit from single-threaded BLAS.
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd
import yaml
from scipy.interpolate import BSpline
from scipy.linalg import cho_solve, cholesky, solve_triangular
from scipy.optimize import minimize

SESSIONS_PER_YEAR = 252
SPLINE_DEGREE = 3
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, Yahoo split-adjusted OHLC and ex-date "
    "distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def load_market(tickers, start, end):
    """Return the unchanged yfinance daily table and its download time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = f"yahoo_daily_actions_v1|{','.join(sorted(tickers))}|{start.date()}|{end.date()}"
    snapshot = cache_dir / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"

    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as work:
            yf.set_tz_cache_location(work)
            table = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                ignore_tz=True, group_by="column", multi_level_index=True,
                threads=6, timeout=10, progress=False,
            )
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if table is None or table.empty:
                raise RuntimeError("Yahoo Finance returned an empty table")
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                if table[field].reindex(columns=tickers).isna().any().any():
                    raise RuntimeError(f"Yahoo Finance returned incomplete {field} observations")
            # yfinance exposes a DataFrame. Preserve its complete CSV serialization.
            raw_csv = table.to_csv(lineterminator="\n").encode("utf-8")
            pending = Path(work) / snapshot.name
            pending.write_bytes(f"# fetched_at={fetched_at}\n".encode("ascii") + raw_csv)
            pending.replace(snapshot)

    with snapshot.open("rb") as saved:
        header = saved.readline().decode("ascii").strip()
        raw_csv = saved.read()
    prefix = "# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {snapshot}")
    fetched_at = header.removeprefix(prefix)
    datetime.fromisoformat(fetched_at)
    raw_table = pd.read_csv(io.BytesIO(raw_csv), header=[0, 1], index_col=0, parse_dates=True)
    return raw_table, fetched_at
# --- END DATA FETCH ---


def total_return_quotes(raw_table, tickers, data_start, end):
    """Build forward-scaled prices so an open mark uses no same-session close."""
    table = raw_table.loc[data_start:end]
    if (
        not isinstance(table.index, pd.DatetimeIndex) or not table.index.is_unique
        or not table.index.is_monotonic_increasing or len(table) < 2
        or table.index[-1] < end - pd.Timedelta(days=4)
    ):
        raise ValueError("Yahoo bars do not cover the requested sample on an ordered daily index")

    opening, closing, dividends, splits = (
        table[field].reindex(columns=tickers)
        for field in ("Open", "Close", "Dividends", "Stock Splits")
    )
    distributions = dividends
    if "Capital Gains" in table.columns.get_level_values(0):
        distributions = dividends + table["Capital Gains"].reindex(columns=tickers, fill_value=0)
    for prices in (opening, closing):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("An input symbol has a missing or nonpositive quotation")
    for actions in (distributions, splits):
        if not np.isfinite(actions.to_numpy()).all() or (actions < 0).any().any():
            raise ValueError("Missing or negative corporate action data")

    # Yahoo Open/Close and actions use split-adjusted units. Applying split
    # ratios again would introduce spurious returns.
    overnight = (opening + distributions) / closing.shift(1)
    intraday = closing / opening
    close_growth = overnight * intraday
    close_growth.iloc[0] = 1.0
    total_close = close_growth.cumprod()
    total_open = total_close.shift(1) * overnight
    log_returns = np.log(close_growth).iloc[1:]
    return total_open, total_close, log_returns


def covariance(observations):
    centered = observations - observations.mean(axis=0)
    return (centered.T @ centered) / (len(observations) - 1)


def spline_features(standardized, settings):
    boundary = settings["spline_boundary"]
    grid = np.linspace(-boundary, boundary, settings["spline_intervals"] + 1)
    knots = np.r_[np.repeat(grid[0], SPLINE_DEGREE), grid, np.repeat(grid[-1], SPLINE_DEGREE)]
    bounded = np.clip(standardized, -boundary, boundary)
    bases = BSpline.design_matrix(bounded.ravel(), knots, SPLINE_DEGREE)
    return np.column_stack((standardized, bases.toarray().reshape(len(standardized), -1)))


def factor_covariance(fit, recent, settings, use_splines):
    mean = fit.mean(axis=0)
    scale = fit.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("A stock has zero return variance in the fitting window")
    fit_z = (fit - mean) / scale
    recent_z = (recent - mean) / scale
    k = settings["factors"]

    if use_splines:
        design = spline_features(fit_z, settings)
        basis_mean = design.mean(axis=0)
        design -= basis_mean
        gram = design.T @ design / len(fit)
        gram.flat[:: len(gram) + 1] += settings["ridge"]
        cross = design.T @ fit_z / len(fit)
        lower = cholesky(gram, lower=True)
        whitened = solve_triangular(lower, cross, lower=True)
        # Reduced-rank ridge: the decoder spans the leading eigenvectors
        # of the ridge explained cross-product in standardized return space.
        directions = np.linalg.eigh(whitened.T @ whitened)[1][:, -k:]
        encoder = cho_solve((lower, True), cross @ directions)
        fit_factors = design @ encoder
        recent_factors = (spline_features(recent_z, settings) - basis_mean) @ encoder
    else:
        directions = np.linalg.eigh(covariance(fit_z))[1][:, -k:]
        fit_factors = fit_z @ directions
        recent_factors = recent_z @ directions

    loadings = scale[:, None] * directions
    residuals = fit - mean - fit_factors @ loadings.T
    residual_cov = covariance(residuals)
    diagonal_weight = settings["residual_diagonal_weight"]
    residual_cov = (
        (1 - diagonal_weight) * residual_cov + diagonal_weight * np.diag(np.diag(residual_cov))
    )
    recent_weight = settings["recent_factor_weight"]
    factor_cov = (1 - recent_weight) * covariance(fit_factors) + recent_weight * covariance(recent_factors)
    return loadings @ factor_cov @ loadings.T + residual_cov


def minimum_variance(cov, weight_cap):
    scaled_cov = cov / np.diag(cov).mean()
    count = len(cov)
    result = minimize(
        fun=lambda weights: float(weights @ scaled_cov @ weights),
        x0=np.full(count, 1 / count),
        jac=lambda weights: 2 * scaled_cov @ weights,
        bounds=[(0, weight_cap)] * count,
        constraints=[{
            "type": "eq", "fun": lambda weights: weights.sum() - 1,
            "jac": lambda weights: np.ones(count),
        }],
        method="SLSQP", options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    return result.x


def monthly_targets(log_returns, evaluation_days, settings, lag, use_splines=True):
    dates = log_returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for close_row in month_ends:
        fill_row = close_row + lag
        if fill_row >= len(dates) or dates[fill_row] not in evaluation_days:
            continue
        risk_start = close_row + 1 - settings["risk_sessions"]
        fit_start = risk_start - settings["fit_sessions"]
        if fit_start < 0:
            raise ValueError(f"Insufficient warm-up history before {dates[close_row].date()}")
        fit = log_returns.iloc[fit_start:risk_start].to_numpy()
        recent = log_returns.iloc[risk_start:close_row + 1].to_numpy()
        cov = factor_covariance(fit, recent, settings, use_splines)
        targets[dates[fill_row]] = minimum_variance(cov, settings["max_weight"])
    if not targets:
        raise ValueError("No scheduled fills in the evaluation period")
    return targets


def simulate(opening, closing, targets, execution, friction_multiple=1.0):
    commission = execution["cost_bps"] * friction_multiple / 10_000
    slippage = execution["slippage_bps"] * friction_multiple / 10_000
    buy_factor = (1 + slippage) * (1 + commission)
    sell_factor = (1 - slippage) * (1 - commission)

    positions = np.zeros(opening.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    quotes = zip(opening.index, opening.to_numpy(), closing.to_numpy(), strict=True)
    for day, open_prices, close_prices in quotes:
        turnover = trades = 0
        weights = targets.get(day)
        if weights is not None:
            open_values = positions * open_prices
            opening_value = open_values.sum() + cash
            change = opening_value * weights - open_values
            change[np.abs(change) <= opening_value * 1e-12] = 0.0

            sells = np.maximum(-change, 0.0)
            cash += sells.sum() * sell_factor
            buys = np.maximum(change, 0.0)
            requested_cash = buys.sum() * buy_factor
            if requested_cash > 0:
                spent = min(cash, requested_cash)
                buys *= spent / requested_cash
                cash -= spent

            positions = (open_values - sells + buys) / open_prices
            turnover = (sells.sum() + buys.sum()) / opening_value
            trades = np.count_nonzero(sells) + np.count_nonzero(buys)

        value = float(positions @ close_prices + cash)
        if cash < 0 or (positions < 0).any() or not np.isfinite(value) or value <= 0:
            raise ArithmeticError(f"Invalid portfolio state on {day.date()}")
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opening.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_proxy):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_proxy.loc[daily_results.index].to_numpy()
    path = np.r_[1.0, np.cumprod(1 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    annualizer = np.sqrt(SESSIONS_PER_YEAR)

    def sharpe(values):
        vol = values.std(ddof=1)
        return float(annualizer * values.mean() / vol) if vol > 0 else None

    return {
        "cagr": float(path[-1] ** (1 / years) - 1),
        "ann_vol": float(annualizer * returns.std(ddof=1)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1)),
        "total_return": float(path[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_metrics(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}")


def validate_config(tickers, stocks, dates, settings, execution, robustness):
    if len(set(tickers)) != len(tickers) or not all(
        ticker.isascii() and ticker.isalpha() and ticker.isupper() for ticker in tickers
    ):
        raise ValueError("Configure distinct uppercase U.S. equity symbols")
    if not all(earlier < later for earlier, later in zip(dates, dates[1:])):
        raise ValueError("Configure ordered download, evaluation, split and end dates")
    if (
        not 1 <= settings["factors"] < len(stocks) or settings["risk_sessions"] < 2
        or settings["spline_intervals"] < 1 or settings["spline_boundary"] <= 0
        or settings["ridge"] <= 0 or not 1 / len(stocks) <= settings["max_weight"] <= 1
        or not 0 <= settings["recent_factor_weight"] <= 1
        or not 0 <= settings["residual_diagonal_weight"] <= 1
    ):
        raise ValueError("Invalid factor or covariance parameters")
    windows = [settings["fit_sessions"], *robustness["fit_sessions"]]
    if min(windows) < 2 or len(set(windows)) != len(windows):
        raise ValueError("Configure distinct fitting windows of at least two sessions")
    friction = robustness["friction_multiple"]
    if (
        not isinstance(execution["lag_sessions"], int) or execution["lag_sessions"] < 1
        or friction <= 1
        or not all(0 <= execution[key] * friction < 10_000 for key in ("cost_bps", "slippage_bps"))
    ):
        raise ValueError("Invalid execution lag or friction")


def main():
    started = monotonic()
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    stocks = config["universe"]["stocks"]
    benchmark_symbol = config["universe"]["benchmark"]
    cash_symbol = config["universe"]["cash_proxy"]
    tickers = [*stocks, benchmark_symbol, cash_symbol]
    dates = tuple(pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "is_end", "end"))
    data_start, start, is_end, end = dates
    settings = config["signal"]
    execution = config["execution"]
    robustness = config["robustness"]
    validate_config(tickers, stocks, dates, settings, execution, robustness)

    raw_table, fetched_at = load_market(tickers, data_start, end)
    opening, closing, log_returns = total_return_quotes(raw_table, tickers, data_start, end)
    cash_proxy = np.expm1(log_returns[cash_symbol])
    stock_returns = log_returns[stocks]
    opening = opening.loc[start:end]
    closing = closing.loc[start:end]
    if opening.isna().any().any():
        raise ValueError("The first evaluation open requires a previous close")
    is_days = opening.index <= is_end
    if np.count_nonzero(is_days) < 2 or np.count_nonzero(~is_days) < 2:
        raise ValueError("Both evaluation periods need at least two market sessions")

    lag = execution["lag_sessions"]
    opening_is = opening.loc[is_days, stocks]
    closing_is = closing.loc[is_days, stocks]
    fit_input_is = stock_returns.loc[:is_end]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"BENCHMARK: {benchmark_symbol} buy and hold; excess-return proxy {cash_symbol}")
    print("ROBUSTNESS: in-sample only; default parameters fixed")
    trials = 0
    for window in robustness["fit_sessions"]:
        schedule = monthly_targets(fit_input_is, opening_is.index, {**settings, "fit_sessions": window}, lag)
        variants = simulate(opening_is, closing_is, schedule, execution)
        trials += 1
        print_metrics(f"IS fit_sessions={window}", metrics(variants, cash_proxy))

    linear_schedule = monthly_targets(fit_input_is, opening_is.index, settings, lag, use_splines=False)
    linear = simulate(opening_is, closing_is, linear_schedule, execution)
    trials += 1
    print_metrics("IS linear PCA", metrics(linear, cash_proxy))

    default_is_schedule = monthly_targets(fit_input_is, opening_is.index, settings, lag)
    multiple = robustness["friction_multiple"]
    higher_friction = simulate(opening_is, closing_is, default_is_schedule, execution, multiple)
    trials += 1
    print_metrics(f"IS friction_multiple={multiple:g}", metrics(higher_friction, cash_proxy))

    schedule = monthly_targets(stock_returns, opening.index, settings, lag)
    daily_results = simulate(opening[stocks], closing[stocks], schedule, execution)
    trials += 1
    if not daily_results.loc[is_days, "n_trades"].any() or not daily_results.loc[~is_days, "n_trades"].any():
        raise RuntimeError("The official configuration needs fills in both periods")

    benchmark_results = simulate(
        opening[[benchmark_symbol]], closing[[benchmark_symbol]],
        {min(schedule): np.ones(1)}, execution,
    )
    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        "is": metrics(daily_results.loc[is_days], cash_proxy),
        "oos": metrics(daily_results.loc[~is_days], cash_proxy),
        "full": metrics(daily_results, cash_proxy),
        "benchmark": metrics(benchmark_results, cash_proxy),
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"ELAPSED_SECONDS: {monotonic() - started:.2f}")
    print("STATUS: 已回测 / pending review")
    for period in ("is", "oos", "full"):
        print_metrics(period.upper(), output[period])
    print_metrics("BENCHMARK_IS", metrics(benchmark_results.loc[is_days], cash_proxy))
    print_metrics("BENCHMARK_OOS", metrics(benchmark_results.loc[~is_days], cash_proxy))
    print_metrics("BENCHMARK_FULL", output["benchmark"])
    print_metrics("RESULTS_JSON", output)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

"""Rolling Kendall ICVC minimum variance on public ETF prices.

Paper: https://arxiv.org/abs/2410.17366
Kendall ICVC and appendices: https://arxiv.org/html/2410.17366
ICVC method reference: https://arxiv.org/abs/1611.00798
Author's research page checked for replication code: https://tomasespana.github.io/
PyPortfolioOpt (MIT), optimizer and risk-model design references:
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Quantopian, sample-covariance comparison:
https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py
The implementation is original.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, isotonic_regression, minimize
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False split-normalized OHLC; forward total-return indices "
    "with ex-date distributions reinvested at the open"
)
REQUIRED_FIELDS = ["Open", "Close", "Dividends", "Stock Splits"]
FIELDS = REQUIRED_FIELDS + ["Capital Gains"]


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    open_index: np.ndarray
    close_index: np.ndarray
    close_returns: np.ndarray
    reference_returns: pd.Series


def load_bars(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    request = [tickers, start.date().isoformat(), end_exclusive.date().isoformat(),
               "1d", "split-normalized actions v1"]
    key = sha256(json.dumps(request).encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_daily_{key}.csv.gz"
    cached = path.is_file()
    if cached:
        with gzip.open(path, "rt", encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=CACHE, prefix="yfinance_request_") as temp:
            yf.set_tz_cache_location(temp)
            bars = yf.download(
                tickers, start=request[1], end=request[2], interval="1d",
                auto_adjust=False, actions=True, repair=False, ignore_tz=True,
                threads=8, timeout=12, multi_level_index=True, progress=False,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, tickers])
    if bars is None or bars.empty or not required.isin(bars.columns).all():
        missing = [] if bars is None else required.difference(bars.columns).tolist()
        raise RuntimeError(f"Incomplete Yahoo Finance download. Missing fields: {missing}")
    bars = bars.reindex(columns=pd.MultiIndex.from_product([FIELDS, tickers])).sort_index()
    # Yahoo may omit capital gains for tickers that report no such distributions.
    bars["Capital Gains"] = bars["Capital Gains"].fillna(0.0)
    dates = bars.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates or dates.hasnans
            or not start <= dates[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise RuntimeError("Yahoo Finance rows do not cover the requested date range.")

    for field in FIELDS:
        values = bars[field].to_numpy()
        invalid = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            invalid |= values == 0
        if invalid.any():
            row, col = np.argwhere(invalid)[0]
            raise RuntimeError(f"Invalid {field} for {tickers[col]} on {dates[row].date()}.")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise RuntimeError("Missing time zone in the download timestamp.")

    if not cached:
        with TemporaryDirectory(dir=CACHE, prefix="save_") as temp:
            pending = Path(temp) / path.name
            with gzip.open(pending, "wt", encoding="utf-8") as target:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(target, index_label="Date")
            pending.replace(path)
    return bars, fetched_at


def make_market(bars, assets, risk_free):
    opens = bars["Open"].to_numpy()
    closes = bars["Close"].to_numpy()
    distributions = (bars["Dividends"] + bars["Capital Gains"]).to_numpy()
    splits = bars["Stock Splits"].to_numpy()[1:]
    price_gaps = opens[1:] / closes[:-1]
    split_sizes = np.abs(np.log(np.where(splits > 0, splits, 1.0)))
    suspicious = (split_sizes >= np.log(1.25)) & (np.abs(np.log(price_gaps)) > split_sizes / 2)
    if suspicious.any():
        row, col = np.argwhere(suspicious)[0]
        raise RuntimeError(f"Possible unadjusted split for {bars['Open'].columns[col]} "
                           f"on {bars.index[row + 1].date()}.")

    # An ex-date distribution accrues to units carried into the open.
    overnight = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday = closes / opens
    close_growth = overnight * intraday[1:]
    first_open = np.ones(opens.shape[1])
    close_index = np.vstack([first_open, close_growth.cumprod(axis=0)]) * intraday[0]
    open_index = np.vstack([first_open, close_index[:-1] * overnight])
    asset_columns = bars["Open"].columns.get_indexer(assets)
    reference_column = bars["Open"].columns.get_loc(risk_free)
    returns = np.vstack([np.full(opens.shape[1], np.nan), close_growth - 1.0])
    return Market(
        bars.index, open_index[:, asset_columns], close_index[:, asset_columns],
        returns[:, asset_columns], pd.Series(returns[:, reference_column], index=bars.index),
    )


def normalize_sessions(returns, center):
    centered = returns - center
    daily_scale = np.linalg.norm(centered, axis=1, keepdims=True)
    return np.divide(centered, daily_scale, out=np.zeros_like(centered), where=daily_scale > 0)


def standardize(training, test):
    center = training.mean(axis=0)
    normalized = normalize_sessions(training, center)
    scale = normalized.std(axis=0, ddof=1)
    if (scale <= 0).any():
        raise RuntimeError("A return series has zero variation in an ICVC training fold.")
    return normalized / scale, normalize_sessions(test, center) / scale


def risk_directions(returns, method):
    if method == "kendall":
        left, right = np.triu_indices(len(returns), k=1)
        signs = np.sign(returns[left] - returns[right])
        scale = np.linalg.norm(signs, axis=0)
        if (scale == 0).any():
            raise RuntimeError("A Kendall training column has no unequal observations.")
        normalized = signs / scale
        correlation = normalized.T @ normalized
    else:
        correlation = np.corrcoef(returns, rowvar=False)
    # eigh orders directions by increasing estimated eigenvalue.
    return np.linalg.eigh(correlation)[1]


def icvc_covariance(returns, folds, method):
    projections = []
    for test_rows in np.array_split(np.arange(len(returns)), folds):
        train_rows = np.ones(len(returns), dtype=bool)
        train_rows[test_rows] = False
        training, test = standardize(returns[train_rows], returns[test_rows])
        directions = risk_directions(training, method)
        projections.append((test @ directions).var(axis=0, ddof=1))

    average_variances = np.mean(projections, axis=0)
    spectrum = isotonic_regression(average_variances, increasing=True).x
    spectrum = np.maximum(spectrum, average_variances.mean() * 1e-8)
    standardized, _ = standardize(returns, returns[:0])
    directions = risk_directions(standardized, method)
    scaled_directions = directions * returns.std(axis=0, ddof=1)[:, None]
    return (scaled_directions * spectrum) @ scaled_directions.T


def minimum_variance(covariance, max_weight):
    size = len(covariance)
    scaled = covariance / covariance.diagonal().mean()
    result = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        x0=np.full(size, 1.0 / size), jac=lambda weights: scaled @ weights,
        method="SLSQP", bounds=[(0.0, max_weight)] * size,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                      "jac": lambda weights: np.ones_like(weights)}],
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success:
        raise RuntimeError(f"Minimum variance solver failed: {result.message}")
    weights = np.where(result.x > 1e-10, result.x, 0.0)
    weights /= weights.sum()
    if not np.isfinite(weights).all() or weights.max() > max_weight + 1e-8:
        raise RuntimeError("Minimum variance solver produced infeasible weights.")
    return weights


def monthly_schedule(dates, start_row, lag_sessions):
    months = dates.to_period("M")
    first_sessions = 1 + np.flatnonzero(months[1:] != months[:-1])
    fill_rows = first_sessions + lag_sessions - 1
    return {fill: first_session - 1 for fill, first_session in zip(fill_rows, first_sessions)
            if start_row <= fill < len(dates)}


def compute_targets(close_returns, schedule, lookback, folds, max_weight, method):
    targets = {}
    for fill, signal in schedule.items():
        first = signal + 1 - lookback
        if first < 1:
            raise RuntimeError("Insufficient pre-start history for the rolling window.")
        covariance = icvc_covariance(close_returns[first:signal + 1], folds, method)
        targets[fill] = minimum_variance(covariance, max_weight)
    return targets


def fill_at_open(units, cash, opening_prices, weights, rate):
    current_values = units * opening_prices
    open_value = cash + current_values.sum()

    def budget(target_value):
        traded = np.abs(weights * target_value - current_values).sum()
        return target_value + rate * traded - open_value

    target_value = brentq(budget, 0.0, open_value, xtol=open_value * 1e-13)
    changes = weights * target_value - current_values
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    cash_after_sells = cash + (1.0 - rate) * sells.sum()
    buy_cost = (1.0 + rate) * buys.sum()
    if buy_cost > cash_after_sells:
        buys *= cash_after_sells / buy_cost
    cash = max(0.0, cash_after_sells - (1.0 + rate) * buys.sum())
    units = (current_values - sells + buys) / opening_prices
    turnover = (buys + sells) / open_value
    trades = int(np.count_nonzero(turnover > 1e-9))
    return units, cash, float(turnover.sum()), trades


def simulate(market, targets, start_row, stop_row, rate):
    units = np.zeros(market.open_index.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row in range(start_row, stop_row):
        turnover = trades = 0
        if row in targets:
            units, cash, turnover, trades = fill_at_open(
                units, cash, market.open_index[row], targets[row], rate,
            )
        close_value = cash + units @ market.close_index[row]
        daily_results.append((close_value / previous_value - 1.0, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(daily_results, index=market.dates[start_row:stop_row],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily, reference_returns):
    returns = daily["return"].to_numpy()
    excess = returns - reference_returns.loc[daily.index].to_numpy()
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    years = len(returns) / SESSIONS_PER_YEAR
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() / volatility * annualization) if volatility else None,
        "sharpe_excess": (float(excess.mean() / excess_volatility * annualization)
                          if excess_volatility else None),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, reference, is_end):
    in_sample = daily.index <= is_end
    return {"is": metrics(daily.loc[in_sample], reference),
            "oos": metrics(daily.loc[~in_sample], reference),
            "full": metrics(daily, reference)}


def print_result(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}", flush=True)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    assets = config["universe"]["assets"]
    risk_free = config["universe"]["risk_free"]
    tickers = [*assets, risk_free]
    if len(assets) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Use at least two distinct assets and a separate cash reference.")
    start, backtest_start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "backtest_start", "is_end", "end")
    )
    if not start < backtest_start <= is_end < end:
        raise ValueError("Dates must specify warmup, IS, and OOS in chronological order.")

    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    rate = (cost + slippage) / 10_000
    if execution["rebalance"] != "monthly" or not isinstance(lag, int) or lag < 1:
        raise ValueError("Use monthly rebalancing with a lag of at least one session.")

    model = config["model"]
    lookback = model["lookback_sessions"]
    folds = model["folds"]
    max_weight = model["max_weight"]
    nearby = config["robustness"]["lookback_sessions"]
    multiplier = config["robustness"]["friction_multiplier"]
    if (not 1.0 / len(assets) <= max_weight <= 1.0 or folds < 2
            or min([lookback, *nearby]) < 2 * folds):
        raise ValueError("Each fold needs at least two sessions and the weight cap must be feasible.")
    if len(set([lookback, *nearby])) != 1 + len(nearby):
        raise ValueError("Robustness windows must be distinct from each other and the default.")
    if not (cost >= 0 and slippage >= 0 and multiplier > 1 and 0 < rate * multiplier < 1):
        raise ValueError("Set positive combined friction with a stress rate below 100%.")

    bars, fetched_at = load_bars(tickers, start, end)
    market = make_market(bars, assets, risk_free)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    first = int(market.dates.searchsorted(backtest_start))
    split = int(market.dates.searchsorted(is_end, side="right"))
    stop = len(market.dates)
    if min(split - first, stop - split) < 2:
        raise RuntimeError("Both IS and OOS need at least two sessions.")
    schedule = monthly_schedule(market.dates, first, lag)
    is_schedule = {fill: signal for fill, signal in schedule.items() if fill < split}
    oos_schedule = {fill: signal for fill, signal in schedule.items() if fill >= split}
    if not is_schedule or not oos_schedule:
        raise RuntimeError("Both IS and OOS need scheduled fills.")

    is_returns = market.close_returns[:split]
    is_targets = compute_targets(is_returns, is_schedule, lookback, folds, max_weight, "kendall")
    cases = [(f"Kendall ICVC, {window} sessions", window, "kendall", rate) for window in nearby]
    cases += [("Pearson ICVC", lookback, "pearson", rate),
              (f"Kendall ICVC, {multiplier:g}x cost and slippage", lookback, "kendall", rate * multiplier)]
    print("ROBUSTNESS: IS only", flush=True)
    for label, window, method, case_rate in cases:
        targets = is_targets if window == lookback and method == "kendall" else compute_targets(
            is_returns, is_schedule, window, folds, max_weight, method,
        )
        daily = simulate(market, targets, first, split, case_rate)
        print_result(label, metrics(daily, market.reference_returns))

    oos_targets = compute_targets(market.close_returns, oos_schedule, lookback, folds,
                                  max_weight, "kendall")
    daily = simulate(market, {**is_targets, **oos_targets}, first, stop, rate)
    equal = np.full(len(assets), 1.0 / len(assets))
    benchmark_daily = simulate(market, dict.fromkeys(schedule, equal), first, stop, rate)
    official = period_metrics(daily, market.reference_returns, is_end)
    if official["is"]["n_trades"] == 0 or official["oos"]["n_trades"] == 0:
        raise RuntimeError("The default strategy must execute trades in both periods.")
    benchmark = period_metrics(benchmark_daily, market.reference_returns, is_end)
    for period, result in official.items():
        print_result(f"DEFAULT {period.upper()}", result)
    for period, result in benchmark.items():
        print_result(f"BENCHMARK {period.upper()}", result)
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}", flush=True)
    print("BACKTEST_STATUS: 已回测", flush=True)
    print_result("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"data_start": market.dates[0].date().isoformat(),
                       "start": daily.index[0].date().isoformat(),
                       "is_end": market.dates[split - 1].date().isoformat(),
                       "oos_start": market.dates[split].date().isoformat(),
                       "end": daily.index[-1].date().isoformat()},
        **official,
        "benchmark": {"name": "monthly_equal_weight", **benchmark["full"], **benchmark},
    })


if __name__ == "__main__":
    # The many small matrix solves are faster without BLAS thread overhead.
    with threadpool_limits(limits=1, user_api="blas"):
        main()

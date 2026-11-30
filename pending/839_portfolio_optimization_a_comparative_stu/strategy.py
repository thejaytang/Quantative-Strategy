"""Monthly sector ETF Ward HRP, with a long-only mean-variance benchmark.

Paper: Portfolio Optimization: A Comparative Study, Jaydip Sen and
Subhasis Dasgupta (2023), https://arxiv.org/abs/2307.05048 (arXiv
non-exclusive distribution license). Published chapter (CC BY 3.0):
https://www.intechopen.com/chapters/87767

Data source: Yahoo Finance public daily ETF bars and distributions via
yfinance (Apache-2.0), https://github.com/ranaroussi/yfinance.
Yahoo price definitions: https://finance.yahoo.com/quote/XLRE/history/

Algorithm references (ideas only, independent implementation):
PyPortfolioOpt HRPOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/hierarchical_portfolio.py
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/hierarchical_portfolio.html
https://pypi.org/project/pyportfolioopt/
López de Prado HRP sample (site states GNU GPL, with non-business restriction):
https://www.quantresearch.org/Software.htm
https://www.quantresearch.org/HRP.py.txt
Quantopian HRP discussion (license unspecified, read-only):
https://quantopian-archive.netlify.app/forum/threads/hierarchical-risk-parity-comparing-various-portfolio-diversification-techniques.html
QuantConnect portfolio optimization discussion (license unspecified, read-only):
https://www.quantconnect.com/forum/discussion/8128/portfolio-optimization-research-amp-algorithm-for-better-workflows/
Other implementations surveyed: skfolio (BSD-3-Clause),
https://github.com/skfolio/skfolio and https://pypi.org/project/skfolio/.
cottrell/hrp (informal permission in README, upstream terms unclear),
https://github.com/cottrell/hrp.
"""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.optimize import minimize
import yaml


PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), "
    "cash distributions on ex-date, close-to-close total returns for signals"
)
SESSIONS_PER_YEAR = 252


class NyseHolidays(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr,
        USPresidentsDay,
        GoodFriday,
        USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01",
                observance=nearest_workday),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
        Holiday("Bush day of mourning", year=2018, month=12, day=5),
        Holiday("Carter day of mourning", year=2025, month=1, day=9),
    ]


@dataclass(frozen=True)
class Specification:
    lookback: int
    linkage_method: str
    lag: int
    commission_bps: float
    slippage_bps: float


def validate_specification(specification):
    if type(specification.lag) is not int or specification.lag < 1:
        raise ValueError("signal_lag_sessions must be a positive integer")
    if type(specification.lookback) is not int or specification.lookback < 2:
        raise ValueError("lookback_sessions must be an integer of at least two")
    if specification.linkage_method not in {"ward", "single"}:
        raise ValueError("linkage must be ward or single")
    for rate in (specification.commission_bps, specification.slippage_bps):
        if not np.isfinite(rate) or not 0 <= rate < 10_000:
            raise ValueError("Friction rates must be in [0, 10000) basis points")


# --- DATA FETCH (network) ---
def load_market_data(symbols, sessions):
    """Return the downloaded table and its original fetch time."""
    start = sessions[0].date().isoformat()
    end = (sessions[-1] + pd.Timedelta(days=1)).date().isoformat()
    key = sha256("|".join(sorted(symbols)).encode()).hexdigest()[:12]
    cache_dir = Path("data_cache")
    cache_path = cache_dir / f"yahoo_daily_{start}_{end}_{key}.csv"
    if not cache_path.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir) as temporary:
            yf.set_tz_cache_location(temporary)
            raw = yf.download(
                list(symbols), start=start, end=end, interval="1d",
                actions=True, auto_adjust=False, repair=False, keepna=True,
                progress=False, threads=False, timeout=15, ignore_tz=True,
            )
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned no daily ETF bars")
            market_frames(raw, symbols, sessions)
            stamp = datetime.now(UTC).isoformat(timespec="seconds")
            payload = raw.to_csv(lineterminator="\n").encode("utf-8")
            temporary_path = Path(temporary) / "download.csv"
            temporary_path.write_bytes(f"# fetched_at={stamp}\n".encode() + payload)
            temporary_path.replace(cache_path)

    header, separator, payload = cache_path.read_bytes().partition(b"\n")
    if not separator or not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {cache_path}")
    stamp = header.removeprefix(b"# fetched_at=").decode("ascii")
    if datetime.fromisoformat(stamp).utcoffset() is None:
        raise ValueError(f"Fetch timestamp has no time zone in {cache_path}")
    raw = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True)
    return raw, stamp
# --- END DATA FETCH ---


def market_frames(raw, symbols, sessions):
    if not raw.index.equals(sessions):
        missing = sessions.difference(raw.index).strftime("%Y-%m-%d").tolist()
        extra = raw.index.difference(sessions).strftime("%Y-%m-%d").tolist()
        raise ValueError(f"Unexpected Yahoo calendar: missing={missing}, extra={extra}")

    fields = {}
    for field in ("Open", "Close", "Dividends", "Capital Gains"):
        if field not in raw.columns.get_level_values(0):
            raise ValueError(f"Yahoo data are missing the {field} field")
        frame = raw[field].reindex(columns=symbols)
        values = frame.to_numpy(dtype=float)
        invalid = ~np.isfinite(values)
        invalid |= values <= 0 if field in {"Open", "Close"} else values < 0
        if invalid.any():
            row, column = np.argwhere(invalid)[0]
            raise ValueError(f"Invalid {field} for {symbols[column]} on {sessions[row].date()}")
        fields[field] = frame
    return fields["Open"], fields["Close"], fields["Dividends"] + fields["Capital Gains"]


def ward_hrp(window, method):
    if not np.isfinite(window).all():
        raise ValueError("Non-finite data in HRP estimation window")
    centered = window - window.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    if (norms <= 0).any():
        raise ValueError("HRP requires positive variance for all sectors")
    covariance = centered.T @ centered / (len(window) - 1)
    # Euclidean distances between these vectors are sqrt((1 - correlation) / 2).
    observations = (centered / (2 * norms)).T
    order = leaves_list(linkage(observations, method=method))
    weights = np.empty(window.shape[1])

    def basket_variance(group):
        block = covariance[np.ix_(group, group)]
        inverse = 1 / np.diag(block)
        proportions = inverse / inverse.sum()
        return proportions @ block @ proportions

    def allocate(group, share):
        if len(group) == 1:
            weights[group[0]] = share
            return
        left, right = np.split(group, [len(group) // 2])
        left_variance = basket_variance(left)
        right_variance = basket_variance(right)
        if min(left_variance, right_variance) <= 0:
            raise ValueError("HRP found a non-positive subportfolio variance")
        left_share = right_variance / (left_variance + right_variance)
        allocate(left, share * left_share)
        allocate(right, share * (1 - left_share))

    allocate(order, 1.0)
    return weights


def mean_variance_weights(window):
    """Maximize the estimated zero-rate Sharpe subject to long-only weights."""
    mean = window.mean(axis=0)
    covariance = np.cov(window, rowvar=False)
    best_mean = np.argmax(mean)
    vertex = np.zeros(len(mean))
    if mean[best_mean] <= 0:
        # With all means non-positive, mixing cannot beat the best single Sharpe.
        vertex[np.argmax(mean / np.sqrt(np.diag(covariance)))] = 1.0
        return vertex

    mean = mean / mean[best_mean]
    covariance = covariance / np.diag(covariance).max()
    vertex[best_mean] = 1.0
    # The positive-Sharpe problem is equivalent to minimum variance at unit mean
    # before normalizing the solution to sum to one.
    solution = minimize(
        lambda exposure: 0.5 * (exposure @ covariance @ exposure), vertex,
        jac=lambda exposure: covariance @ exposure,
        constraints={"type": "eq", "fun": lambda exposure: mean @ exposure - 1,
                     "jac": lambda exposure: mean},
        bounds=[(0, None)] * len(mean), method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not solution.success or not np.isclose(mean @ solution.x, 1, atol=1e-8, rtol=0):
        raise RuntimeError(f"Mean-variance optimization failed: {solution.message}")
    exposure = np.maximum(solution.x, 0)
    return exposure / exposure.sum()


def opening_targets(total_returns, start_row, specification, method):
    targets = {}
    months = total_returns.index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    for signal_row in month_ends:
        fill_row = signal_row + specification.lag
        if not start_row <= fill_row < len(months):
            continue
        first_return = signal_row + 1 - specification.lookback
        if first_return < 1:
            raise ValueError("Insufficient warm-up returns before first eligible fill")
        window = total_returns.iloc[first_return:signal_row + 1].to_numpy()
        if method == "mean_variance_max_sharpe":
            target = mean_variance_weights(window)
        else:
            target = ward_hrp(window, specification.linkage_method)
        if not np.isfinite(target).all() or (target < 0).any() or not np.isclose(target.sum(), 1):
            raise ValueError("Invalid long-only target weights")
        targets[fill_row] = target
    return targets


def rebalance_at_open(positions, cash, prices, weights, commission, slippage):
    current = positions * prices
    opening_value = current.sum() + cash
    differences = opening_value * weights - current
    differences[np.abs(differences) <= opening_value * 1e-12] = 0

    sell = np.maximum(-differences, 0)
    desired_buy = np.maximum(differences, 0)
    available = cash + sell.sum() * (1 - slippage) * (1 - commission)
    buy_rate = (1 + slippage) * (1 + commission)
    desired_spend = desired_buy.sum() * buy_rate
    spend = min(available, desired_spend)
    fraction = spend / desired_spend if desired_spend > 0 else 0.0
    buy = desired_buy * fraction

    positions = np.maximum(current - sell, 0) / prices + buy / prices
    cash = available - spend
    turnover = (sell.sum() + buy.sum()) / opening_value
    trades = np.count_nonzero(sell + buy)
    return positions, cash, turnover, trades


def simulate(opens, closes, distributions, total_returns, start, specification, method="hrp"):
    start_row = opens.index.searchsorted(start)
    targets = opening_targets(total_returns, start_row, specification, method)
    open_values, close_values, payments = (
        frame.to_numpy() for frame in (opens, closes, distributions)
    )
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    commission = specification.commission_bps / 10_000
    slippage = specification.slippage_bps / 10_000
    daily_results = []

    for row in range(start_row, len(opens)):
        payout = positions @ payments[row]
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, open_values[row], targets[row], commission, slippage,
            )
        # Yesterday's positions earn today's ex-date distribution. It enters cash
        # at this close and is unavailable to fund any trades at today's open.
        cash += payout
        value = positions @ close_values[row] + cash
        if not np.isfinite(value) or value <= 0 or cash < 0:
            raise RuntimeError(f"Invalid portfolio value or cash on {opens.index[row].date()}")
        daily_results.append((value / previous_value - 1, turnover, trades, cash / value))
        previous_value = value

    return pd.DataFrame(
        daily_results, index=opens.index[start_row:],
        columns=["return", "turnover", "n_trades", "cash_fraction"],
    )


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    excess = returns - risk_free_returns.loc[returns.index]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1,
        "ann_vol": volatility * annualizer,
        "sharpe": returns.mean() / volatility * annualizer if volatility > 0 else None,
        "sharpe_excess": excess.mean() / excess_volatility * annualizer if excess_volatility > 0 else None,
        "max_drawdown": (growth / np.maximum.accumulate(growth) - 1).min(),
        "total_return": growth[-1] - 1,
        "turnover": daily_results["turnover"].sum(),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free_returns),
        "oos": metrics(daily_results.loc[~in_sample], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def robustness_cases(config, baseline):
    cases = {
        f"lookback_{lookback}": replace(baseline, lookback=lookback)
        for lookback in config["lookback_sessions"]
    }
    alternative = config["linkage"]
    cases[f"linkage_{alternative}"] = replace(baseline, linkage_method=alternative)
    multiplier = config["higher_cost_multiplier"]
    cases[f"frictions_x{multiplier}"] = replace(
        baseline, commission_bps=baseline.commission_bps * multiplier,
        slippage_bps=baseline.slippage_bps * multiplier,
    )
    if len(set(cases.values()) | {baseline}) != len(cases) + 1:
        raise ValueError("Robustness cases must differ from each other and the official specification")
    return cases


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free = config["risk_free"]
    symbols = [*universe, risk_free]
    if len(universe) < 2 or len(set(symbols)) != len(symbols) or not all(
        re.fullmatch(r"[A-Z][A-Z0-9.]{0,5}", symbol) for symbol in symbols
    ):
        raise ValueError("Use distinct US ETF symbols for the universe and risk-free proxy")
    if config["benchmark"] != "mean_variance_max_sharpe":
        raise ValueError("benchmark must be mean_variance_max_sharpe")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not pd.Timestamp("2016-01-01") <= data_start < start <= is_end < end <= pd.Timestamp("2025-12-31"):
        raise ValueError("Check date order and the supported 2016–2025 calendar")
    sessions = pd.date_range(data_start, end, freq=pd.offsets.CustomBusinessDay(calendar=NyseHolidays()))
    start = sessions[sessions.searchsorted(start)]
    if sum((sessions >= start) & (sessions <= is_end)) < 2 or sum(sessions > is_end) < 2:
        raise ValueError("Both IS and OOS must contain at least two sessions")

    baseline = Specification(
        config["lookback_sessions"], config["linkage"], config["signal_lag_sessions"],
        config["commission_bps"], config["slippage_bps"],
    )
    cases = robustness_cases(config["robustness"], baseline)
    for specification in (baseline, *cases.values()):
        validate_specification(specification)
    raw, fetched_at = load_market_data(symbols, sessions)
    opens, closes, distributions = market_frames(raw, symbols, sessions)
    total_returns = (closes + distributions) / closes.shift(1) - 1
    risk_free_returns = total_returns[risk_free]
    inputs = tuple(frame[universe] for frame in (opens, closes, distributions, total_returns))

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    is_inputs = tuple(frame.loc[:is_end] for frame in inputs)
    for name, specification in cases.items():
        alternative = simulate(*is_inputs, start, specification)
        print(f"  {name}: {json.dumps(metrics(alternative, risk_free_returns.loc[:is_end]), allow_nan=False)}")

    official = simulate(*inputs, start, baseline)
    benchmark = simulate(*inputs, start, baseline, method=config["benchmark"])
    official_metrics = period_metrics(official, risk_free_returns, is_end)
    benchmark_metrics = period_metrics(benchmark, risk_free_returns, is_end)
    if any(period["n_trades"] == 0 for series in (official_metrics, benchmark_metrics)
           for period in series.values()):
        raise RuntimeError("Official strategy and benchmark must both record IS and OOS trades")

    benchmark_metrics = {"name": config["benchmark"], **benchmark_metrics}
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
            "is_end": official.index[official.index <= is_end][-1].date().isoformat(),
            "oos_start": official.index[official.index > is_end][0].date().isoformat(),
        },
        **official_metrics,
        "benchmark": benchmark_metrics,
    }
    print(f"PARAM_COMBOS_TRIED: {len(cases) + 2}")
    for period, values in official_metrics.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark_metrics, allow_nan=False)}")
    print("RUN_STATUS: 已回测")
    print(f"RESULTS_JSON: {json.dumps(result, ensure_ascii=False, allow_nan=False)}")


if __name__ == "__main__":
    main()

"""Monthly US sector allocation using rolling dynamic factor analysis.

Paper: https://arxiv.org/abs/2510.15938
Reference model and replication example (MIT):
https://github.com/briangodwinlim/DynamicFactorAnalysis
https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/dynamicfactoranalysis/DynamicFactorModel.py
https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/examples/DynamicFactorModel/DynamicFactorModel.ipynb
https://github.com/briangodwinlim/DynamicFactorAnalysis/blob/main/LICENSE
statsmodels library and documentation (BSD 3-Clause):
https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_dfm_coincident.html
https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor.DynamicFactor.html
https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor_mq.DynamicFactorMQ.html
https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.dynamic_factor_mq.DynamicFactorMQ.fit_em.html
https://pypi.org/project/statsmodels/
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
Other approaches reviewed:
https://github.com/MiniKetch/dynamic-factors
https://github.com/vivek-v-rao/ETF-Risk-Lab
https://github.com/minkeymouse/dfm-python
https://pypi.org/project/dfm-python/
https://www.quantconnect.com/research/17896/factor-sector-rotation-with-kavout/
https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/factors
https://github.com/jsboige/CoursIA/blob/main/MyIA.AI.Notebooks/QuantConnect/partner-course-quant-trading/kit-transitoire/README.en.md
The portfolio simulation and signal rules are written for this study.
"""

import hashlib
import json
import signal
import warnings
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from statsmodels.tsa.statespace.dynamic_factor_mq import DynamicFactorMQ
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split/dividend-adjusted open and close (total-return basis)"
SESSIONS_PER_YEAR = 252


def check_bars(bars, columns, start, end):
    if not bars.columns.equals(columns):
        raise ValueError("Unexpected price fields or tickers")
    dates = bars.index
    if bars.empty or dates.has_duplicates or dates.hasnans or not dates.is_monotonic_increasing:
        raise ValueError("Daily price index is empty or invalid")
    boundary_tolerance = pd.Timedelta(days=7)
    if not start <= dates[0] <= start + boundary_tolerance:
        raise ValueError(f"Price history starts outside the expected range: {dates[0]}")
    if not end - boundary_tolerance <= dates[-1] <= end:
        raise ValueError(f"Price history ends outside the expected range: {dates[-1]}")
    invalid = ~np.isfinite(bars) | (bars <= 0)
    if invalid.any().any():
        affected = [f"{field} {ticker}" for field, ticker in invalid.columns[invalid.any()]]
        raise ValueError(f"Daily prices are incomplete: {', '.join(affected)}")


def load_prices(tickers, start, end):
    fields = pd.MultiIndex.from_product([["Open", "Close"], tickers], names=["Price", "Ticker"])
    identity = ",".join([*tickers, str(start.date()), str(end.date()), "adjusted-oc-v1"])
    cache_id = hashlib.sha256(identity.encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_{cache_id}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, float_precision="round_trip")
        bars.index = pd.to_datetime(bars.index)
        check_bars(bars, fields, start, end)
        return bars, fetched_at

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix="yf_session_") as session_dir:
        yf.set_tz_cache_location(session_dir)
        downloaded = yf.download(
            tickers, start=start.date().isoformat(), end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d", group_by="column", auto_adjust=True, ignore_tz=True, multi_level_index=True,
            progress=False, threads=False, timeout=15,
        )
    bars = downloaded.reindex(columns=fields)
    check_bars(bars, fields, start, end)
    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(f"{fetched_at.isoformat()}\n")
            bars.to_csv(stream)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return bars, fetched_at


def monthly_schedule(dates, start, end, lag):
    months = dates.to_period("M")
    # The first reported exchange session of a new month confirms the prior close as month-end.
    signal_rows = np.flatnonzero(months[1:] != months[:-1])
    schedule = {}
    for close_row in signal_rows:
        open_row = close_row + lag
        if open_row < len(dates) and start <= dates[open_row] <= end:
            schedule[dates[open_row]] = close_row
    return schedule


def fit_common_paths(returns, schedule, model):
    """Each path is the common component in a forward-filtered scoring block."""
    fit_days = model["fit_sessions"]
    filter_days = model["filter_sessions"]
    paths = {}
    cap_hits = 0
    for fill_date, close_row in schedule.items():
        end = close_row + 1
        cutoff = end - filter_days
        start = cutoff - fit_days
        if start < 1 or returns.index[close_row] >= fill_date:
            raise ValueError(f"Invalid or insufficient signal history for {fill_date.date()}")
        window = returns.iloc[start:end].reset_index(drop=True)
        train = window.iloc[:fit_days]
        scale = train.std(ddof=0)
        if not np.isfinite(scale).all() or (scale <= 0).any():
            raise ValueError(f"Invalid training scales for {fill_date.date()}")
        standardized = (window - train.mean()) / scale
        dfm = DynamicFactorMQ(
            standardized.iloc[:fit_days], factors=["common"],
            factor_multiplicities=model["factors"], factor_orders=model["factor_order"],
            idiosyncratic_ar1=False, standardize=False,
        )
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="EM algorithm reached maximum number of iterations.*")
            fit = dfm.fit_em(maxiter=model["em_max_iterations"], tolerance=model["em_tolerance"])
        cap_hits += int(fit.mle_retvals["iter"] >= model["em_max_iterations"])
        if not np.isfinite(fit.params).all() or not np.isfinite(fit.llf):
            raise ValueError(f"Non-finite dynamic factor fit for {fill_date.date()}")

        # extend() keeps the fitted coefficients and carries the last training state forward.
        scoring = fit.extend(standardized.iloc[fit_days:])
        components = scoring.filter_results.design[:, :, 0] @ scoring.filtered_state
        if not np.isfinite(components).all():
            raise ValueError(f"Non-finite filtered states for {fill_date.date()}")
        paths[fill_date] = components.T * scale.to_numpy()
    return paths, cap_hits


def target_weights(paths, trend_sessions, sectors_selected):
    targets = {}
    for date, path in paths.items():
        scores = path[-trend_sessions:].mean(axis=0)
        selected = np.argsort(-scores, kind="stable")[:sectors_selected]
        weights = np.zeros(len(scores))
        weights[selected] = 1.0 / sectors_selected
        targets[date] = weights
    return targets


def simulate(opens, closes, targets, one_way_cost):
    """Track values in dollars, using adjusted prices only as within-ETF growth ratios."""
    opening = opens.to_numpy()
    closing = closes.to_numpy()
    positions = np.zeros(opening.shape[1])
    cash = 1.0
    previous_value = cash
    rows = []
    for row, date in enumerate(opens.index):
        if row:
            positions *= opening[row] / closing[row - 1]
        open_value = cash + positions.sum()
        traded_fraction = 0.0
        trades = 0
        if date in targets:
            desired_change = open_value * targets[date] - positions
            desired_change[np.abs(desired_change) <= 1e-12 * open_value] = 0.0
            sells = np.maximum(-desired_change, 0.0)
            buys = np.maximum(desired_change, 0.0)
            sale_amount = sells.sum()
            cash += sale_amount * (1.0 - one_way_cost)
            purchase_cost = buys.sum() * (1.0 + one_way_cost)
            if purchase_cost > cash:
                buys *= cash / purchase_cost
            cash -= buys.sum() * (1.0 + one_way_cost)
            if cash < -1e-12 * open_value:
                raise ArithmeticError(f"Negative cash at {date.date()}")
            cash = max(cash, 0.0)
            positions -= sells
            positions += buys
            traded_fraction = (sale_amount + buys.sum()) / open_value
            trades = int(np.count_nonzero(sells) + np.count_nonzero(buys))

        # The current close enters only after all open quantities and costs are fixed.
        positions *= closing[row] / opening[row]
        close_value = cash + positions.sum()
        rows.append((close_value / previous_value - 1.0, traded_fraction, trades))
        previous_value = close_value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2 or not risk_free.index.equals(returns.index):
        raise ValueError("Metrics require aligned returns and at least two sessions")
    excess = returns - risk_free
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std()
    excess_vol = excess.std()
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annual_scale * vol),
        "sharpe": float(annual_scale * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annual_scale * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_report(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free.loc[in_sample]),
        "oos": metrics(daily_results.loc[~in_sample], risk_free.loc[~in_sample]),
        "full": metrics(daily_results, risk_free),
    }


def main():
    settings = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = settings["universe"]
    benchmark = settings["benchmark"]
    risk_free_proxy = settings["risk_free_proxy"]
    tickers = [*universe, benchmark, risk_free_proxy]
    data_start, is_start, is_end, oos_end = (
        pd.Timestamp(settings[key]) for key in ("data_start", "is_start", "is_end", "oos_end")
    )
    lag = settings["signal_lag_sessions"]
    model = settings["model"]
    robustness = settings["robustness"]
    trend = model["trend_sessions"]
    alternate_trends = robustness["trend_sessions"]
    alternate_fit = robustness["fit_sessions"]
    transaction_bps = settings["transaction_cost_bps"]
    slippage_bps = settings["slippage_bps"]
    cost = (transaction_bps + slippage_bps) / 10_000
    higher_cost = cost * robustness["higher_cost_multiplier"]

    if not data_start < is_start <= is_end < oos_end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Expected ordered split dates and a positive trading-session lag")
    if len(set(tickers)) != len(tickers) or not 1 <= model["sectors_selected"] <= len(universe):
        raise ValueError("Expected distinct tickers and a feasible sector count")
    if min(transaction_bps, slippage_bps) < 0 or not 0.0 < cost < higher_cost < 1.0:
        raise ValueError("Invalid transaction cost or higher-cost stress")
    if not all(1 <= value <= model["filter_sessions"] for value in [trend, *alternate_trends]):
        raise ValueError("Each trend window must fit inside the filter block")
    if len(set([trend, *alternate_trends])) != 1 + len(alternate_trends) or alternate_fit == model["fit_sessions"]:
        raise ValueError("Robustness combinations must differ from the default")

    bars, fetched_at = load_prices(tickers, data_start, oos_end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    opens, closes = bars["Open"], bars["Close"]
    returns = closes[universe].pct_change(fill_method=None)
    schedule = monthly_schedule(bars.index, is_start, oos_end, lag)
    is_schedule = {date: close_row for date, close_row in schedule.items() if date <= is_end}
    if not is_schedule or len(is_schedule) == len(schedule):
        raise ValueError("Both periods require at least one scheduled rebalance")

    test_opens, test_closes = opens.loc[is_start:], closes.loc[is_start:]
    risk_free = test_closes[risk_free_proxy].pct_change(fill_method=None)
    risk_free.iloc[0] = test_closes[risk_free_proxy].iloc[0] / test_opens[risk_free_proxy].iloc[0] - 1.0
    is_opens, is_closes = test_opens.loc[:is_end, universe], test_closes.loc[:is_end, universe]
    is_risk_free = risk_free.loc[:is_end]
    sectors_selected = model["sectors_selected"]

    # Fit the base specification in IS first. Alternatives receive no OOS observations.
    with threadpool_limits(limits=1, user_api="blas"):
        is_paths, is_cap_hits = fit_common_paths(returns.loc[:is_end], is_schedule, model)
        long_fit_model = {**model, "fit_sessions": alternate_fit}
        long_fit_paths, long_cap_hits = fit_common_paths(returns.loc[:is_end], is_schedule, long_fit_model)
        is_targets = target_weights(is_paths, trend, sectors_selected)
        variants = [
            (f"trend_sessions={days}", target_weights(is_paths, days, sectors_selected), cost)
            for days in alternate_trends
        ]
        variants.extend([
            (f"fit_sessions={alternate_fit}", target_weights(long_fit_paths, trend, sectors_selected), cost),
            (f"combined_one_way_cost_bps={higher_cost * 10_000:g}", is_targets, higher_cost),
        ])
        print("ROBUSTNESS (IS only)", flush=True)
        for label, targets, variant_cost in variants:
            result = simulate(is_opens, is_closes, targets, variant_cost)
            print(f"  {label} {json.dumps(metrics(result, is_risk_free), allow_nan=False)}", flush=True)
        oos_schedule = {date: close_row for date, close_row in schedule.items() if date > is_end}
        oos_paths, oos_cap_hits = fit_common_paths(returns, oos_schedule, model)

    official_targets = {**is_targets, **target_weights(oos_paths, trend, sectors_selected)}
    official_daily = simulate(test_opens[universe], test_closes[universe], official_targets, cost)
    official = period_report(official_daily, risk_free, is_end)
    baseline_targets = {test_opens.index[0]: np.ones(1)}
    baseline_daily = simulate(test_opens[[benchmark]], test_closes[[benchmark]], baseline_targets, cost)
    baseline = period_report(baseline_daily, risk_free, is_end)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Default strategy must simulate trades in both periods")

    print(f"EM_ITERATION_CAP_HITS: IS={is_cap_hits}/{len(is_paths)} "
          f"OOS={oos_cap_hits}/{len(oos_paths)} alternate_IS={long_cap_hits}/{len(long_fit_paths)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for period in ("is", "oos", "full"):
        print(f"  DEFAULT {period.upper()} {json.dumps(official[period], allow_nan=False)}")
        print(f"  {benchmark} {period.upper()} {json.dumps(baseline[period], allow_nan=False)}")
    print("LOOK_AHEAD_CHECK: rolling train before filter; month-end close to later open; "
          "market bars only; adjusted price ratios; IS-only alternatives")
    print("REVIEW_STATUS: 已回测 / 待复核")
    output = {
        "strategy": settings["strategy"],
        "data_range": {"start": test_opens.index[0].date().isoformat(), "end": test_opens.index[-1].date().isoformat()},
        **official,
        "benchmark": {"name": f"{benchmark} buy and hold", **baseline["full"], **baseline},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


def expire(_signum, _frame):
    raise TimeoutError("Backtest exceeded the 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, expire)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

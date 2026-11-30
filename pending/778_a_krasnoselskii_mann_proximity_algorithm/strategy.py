"""Long-only cross-asset MPAERL research backtest for C318.

Paper (equation 7 and section 6): https://arxiv.org/abs/2409.13608
Full preprint: https://arxiv.org/pdf/2409.13608
Author repositories checked: https://github.com/laizhr
PyPortfolioOpt (MIT), efficient frontier and feasibility reference:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
Cvxportfolio (Apache-2.0), rolling data timing and cost reference:
https://www.cvxportfolio.com/en/1.2.0/examples/paper_examples/hello_world.html
https://github.com/cvxgrp/cvxportfolio
https://pypi.org/project/cvxportfolio/
The implementation was written independently.
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import LinearConstraint, brentq, minimize


ROOT = Path(__file__).resolve().parent
TRADING_DAYS = 252
MONTHS_PER_YEAR = 12
PRICE_BASIS = "yfinance split-adjusted Open/Close, total return from ex-date distributions"


def fetch_bars(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_key = repr(("daily_actions_v1", symbols, start.isoformat(), end.isoformat()))
    cache_file = cache_dir / f"yahoo_{hashlib.sha256(cache_key.encode()).hexdigest()[:16]}.csv"

    if cache_file.is_file():
        with cache_file.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return bars, fetched_at

    with TemporaryDirectory(dir=cache_dir) as yf_state:
        yf.set_tz_cache_location(yf_state)
        raw = yf.download(
            symbols, start=start.strftime("%Y-%m-%d"),
            end=(end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            interval="1d", auto_adjust=False, actions=True, ignore_tz=True,
            group_by="column", multi_level_index=True, threads=4, progress=False, timeout=10,
        )

    fields = raw.columns.get_level_values(0)
    if raw.empty or not {"Open", "Close"}.issubset(fields):
        raise RuntimeError("Yahoo Finance returned no usable daily opening and closing prices")

    opening = raw["Open"].reindex(columns=symbols)
    closing = raw["Close"].reindex(columns=symbols)
    check_quotes(opening, closing, start, end)
    distributions = pd.DataFrame(0.0, index=raw.index, columns=symbols)
    for field in ("Dividends", "Capital Gains"):
        if field in fields:
            distributions += raw[field].reindex(columns=symbols).fillna(0.0)

    bars = pd.concat({"Open": opening, "Close": closing, "Distribution": distributions}, axis=1)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as destination:
        temp_path = Path(destination.name)
        try:
            destination.write(f"{fetched_at}\n")
            bars.to_csv(destination, float_format="%.17g")
            destination.flush()
            temp_path.replace(cache_file)
        finally:
            temp_path.unlink(missing_ok=True)
    return bars, fetched_at


def check_quotes(opening, closing, start, end):
    dates = closing.index
    if dates.empty or not dates.is_unique or not dates.is_monotonic_increasing:
        raise RuntimeError("Yahoo Finance session dates are empty, duplicated, or out of order")
    if not start <= dates[0] <= start + pd.Timedelta(days=7):
        raise RuntimeError("Yahoo Finance did not cover the requested start of the price history")
    if not end - pd.Timedelta(days=7) <= dates[-1] <= end:
        raise RuntimeError("Yahoo Finance did not cover the requested end of the price history")
    for prices in (opening, closing):
        missing = ~np.isfinite(prices) | (prices <= 0)
        if missing.to_numpy().any():
            row, col = np.argwhere(missing.to_numpy())[0]
            raise RuntimeError(f"Missing or invalid price for {prices.columns[col]} on {dates[row].date()}")


def daily_factors(bars):
    opening = bars["Open"]
    closing = bars["Close"]
    distributions = bars["Distribution"]
    # Both prices and distributions are quoted on Yahoo's split-adjusted basis.
    # Only the previous close and today's effective distribution enter the opening mark.
    adjusted_prior_close = closing.shift(1) - distributions
    if ((adjusted_prior_close.iloc[1:] <= 0).to_numpy().any()
            or not np.isfinite(distributions.to_numpy()).all()
            or (distributions < 0).to_numpy().any()):
        raise RuntimeError("Invalid ex-date distribution amount")
    overnight = opening / adjusted_prior_close
    overnight.iloc[0] = 1.0
    intraday = closing / opening
    return overnight, intraday


def optimize_weights(window, cap, return_band):
    expected = window.mean(axis=0) * MONTHS_PER_YEAR
    centered = window - window.mean(axis=0)
    covariance = (centered.T @ centered) * (MONTHS_PER_YEAR / len(window))
    # Scale the objective for the solver without altering the optimum.
    covariance /= max(float(np.diag(covariance).mean()), 1e-12)
    num_assets = len(expected)
    ones = np.ones(num_assets)
    start_weights = ones / num_assets
    constraints = [LinearConstraint(ones, 1.0, 1.0)]

    if return_band is not None:
        # A linear return reaches its extrema by filling the cap in sorted order.
        cap_fills = np.clip(1.0 - cap * np.arange(num_assets), 0.0, cap)
        ascending = np.argsort(expected, kind="stable")
        low_weights = np.empty(num_assets)
        high_weights = np.empty(num_assets)
        low_weights[ascending] = cap_fills
        high_weights[ascending[::-1]] = cap_fills
        feasible_low = float(expected @ low_weights)
        feasible_high = float(expected @ high_weights)
        if feasible_high - feasible_low > 1e-10:
            low, high = np.clip(return_band, feasible_low, feasible_high)
            blend = ((low + high) / 2 - feasible_low) / (feasible_high - feasible_low)
            start_weights = (1 - blend) * low_weights + blend * high_weights
            constraints.append(LinearConstraint(expected, low, high))

    result = minimize(
        lambda weights: weights @ covariance @ weights,
        start_weights,
        jac=lambda weights: 2 * (covariance @ weights),
        method="SLSQP", bounds=[(0.0, cap)] * num_assets, constraints=constraints,
        options={"ftol": 1e-11, "maxiter": 300},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights /= weights.sum()
    if weights.max() > cap + 1e-8 or any(
        np.any(constraint.A @ weights < constraint.lb - 1e-8)
        or np.any(constraint.A @ weights > constraint.ub + 1e-8)
        for constraint in constraints
    ):
        raise RuntimeError("Optimizer weights violate the budget, cap, or feasible return band")
    return weights, float(expected @ weights)


def make_targets(daily_total, test_start, lag, lookback, cap, return_band):
    dates = daily_total.index
    months = dates.to_period("M")
    month_ends = pd.Series(np.arange(len(dates)), index=months).groupby(level=0).last()
    if not month_ends.index.equals(pd.period_range(months[0], months[-1], freq="M")):
        raise RuntimeError("Price history is missing one or more calendar months")
    # For each asset, ratios of cumulative total returns link one month-end to the next.
    month_values = daily_total.cumprod().iloc[month_ends.to_numpy()]
    monthly = month_values.pct_change(fill_method=None).to_numpy()

    targets = {}
    expected_returns = []
    for month_index, signal_row in enumerate(month_ends):
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < test_start:
            continue
        if month_index < lookback:
            raise RuntimeError(f"Insufficient warmup at the {dates[signal_row].date()} signal")
        window = monthly[month_index - lookback + 1:month_index + 1]
        try:
            weights, expected_return = optimize_weights(window, cap, return_band)
        except RuntimeError as error:
            raise RuntimeError(f"Signal on {dates[signal_row].date()}: {error}") from error
        targets[dates[fill_row]] = weights
        expected_returns.append(expected_return)
    if not targets:
        raise RuntimeError("The date range produced no filled signals")
    return targets, np.array(expected_returns)


def resize_at_open(positions, cash, target, friction):
    opening_value = float(positions.sum() + cash)

    def budget_gap(invested):
        turnover = np.abs(target * invested - positions).sum()
        return invested + friction * turnover - opening_value

    # Solve for the invested value after paying costs on both buys and sells.
    invested = brentq(budget_gap, 0.0, opening_value, xtol=opening_value * 1e-14)
    fills = target * invested
    changes = np.abs(fills - positions)
    traded = float(changes.sum())
    remaining = opening_value - float(fills.sum()) - friction * traded
    if remaining < -opening_value * 1e-12:
        raise RuntimeError("Fill quantities exceed available cash after costs")
    trade_count = int(np.count_nonzero(changes > opening_value * 1e-10))
    return fills, max(remaining, 0.0), traded / opening_value, trade_count


def simulate(overnight, intraday, targets, test_start, friction):
    overnight = overnight.loc[test_start:]
    intraday = intraday.loc[test_start:]
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    rows = []

    for date, overnight_factors, intraday_factors in zip(
        overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True
    ):
        positions *= overnight_factors
        traded = trades = 0
        if date in targets:
            positions, cash, traded, trades = resize_at_open(positions, cash, targets[date], friction)
        positions *= intraday_factors
        value = float(positions.sum() + cash)
        rows.append((value / previous_value - 1.0, traded, trades))
        previous_value = value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise RuntimeError("At least two sessions are needed to report period metrics")
    excess = returns - risk_free.loc[returns.index]
    equity = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    root_days = TRADING_DAYS ** 0.5
    return {
        "cagr": float(equity[-1] ** (TRADING_DAYS / len(returns)) - 1),
        "ann_vol": vol * root_days,
        "sharpe": float(root_days * returns.mean() / vol) if vol else 0.0,
        "sharpe_excess": float(root_days * excess.mean() / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float(np.min(equity / np.maximum.accumulate(equity) - 1)),
        "total_return": float(equity[-1] - 1),
        "turnover": float(TRADING_DAYS * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def friction_rate(cost_bps, slippage_bps):
    if not (cost_bps >= 0 and slippage_bps >= 0 and cost_bps + slippage_bps < 10_000):
        raise ValueError("Cost and slippage must be nonnegative and total less than 10,000 bps")
    return (cost_bps + slippage_bps) / 10_000


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    symbols = config["universe"]
    risk_symbol = config["risk_free"]
    data_symbols = list(dict.fromkeys([*symbols, risk_symbol]))
    data_start, test_start, split, test_end = (
        pd.Timestamp(config[key]) for key in ("data_start", "test_start", "oos_start", "test_end")
    )
    lag = config["execution_lag_sessions"]
    cap = config["max_weight"]
    lookback = config["lookback_months"]
    band = config["annual_return_band"]
    friction = friction_rate(config["cost_bps"], config["slippage_bps"])
    if not data_start < test_start < split <= test_end or type(lag) is not int or lag < 1:
        raise ValueError("Use chronological data and test dates and a positive integer execution lag")
    if len(set(symbols)) != len(symbols) or not symbols or not 1 / len(symbols) <= cap <= 1:
        raise ValueError("Use a distinct nonempty universe and a feasible weight cap")

    bars, fetched_at = fetch_bars(data_symbols, data_start, test_end)
    check_quotes(bars["Open"], bars["Close"], data_start, test_end)
    overnight, intraday = daily_factors(bars)
    risk_free = overnight[risk_symbol] * intraday[risk_symbol] - 1
    overnight = overnight[symbols]
    intraday = intraday[symbols]
    in_sample = overnight.index < split
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_BASIS}")

    robustness = config["robustness"]
    higher = robustness["higher_friction"]
    variants = [
        (f"annual band {bounds}", lookback, bounds, friction)
        for bounds in robustness["nearby_return_bands"]
    ] + [
        (f"window {months} months", months, band, friction)
        for months in robustness["nearby_lookbacks_months"]
    ] + [
        (f"cost {higher['cost_bps']} bps + slippage {higher['slippage_bps']} bps",
         lookback, band, friction_rate(higher["cost_bps"], higher["slippage_bps"])),
        ("global minimum variance without return band", lookback, None, friction),
    ]
    print("ROBUSTNESS (IS only)")
    early_overnight, early_intraday = overnight.loc[in_sample], intraday.loc[in_sample]
    early_total = early_overnight * early_intraday
    for label, months, bounds, rate in variants:
        targets, _ = make_targets(early_total, test_start, lag, months, cap, bounds)
        daily = simulate(early_overnight, early_intraday, targets, test_start, rate)
        print(f"  {label}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}")

    targets, expected_returns = make_targets(overnight * intraday, test_start, lag, lookback, cap, band)
    official = simulate(overnight, intraday, targets, test_start, friction)
    equal_weights = np.full(len(symbols), 1 / len(symbols))
    benchmark_targets = dict.fromkeys(targets, equal_weights)
    benchmark = simulate(overnight, intraday, benchmark_targets, test_start, friction)

    def summarize(daily):
        return {
            "is": metrics(daily.loc[daily.index < split], risk_free),
            "oos": metrics(daily.loc[daily.index >= split], risk_free),
            "full": metrics(daily, risk_free),
        }

    strategy_metrics = summarize(official)
    benchmark_metrics = summarize(benchmark)
    if min(strategy_metrics[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("The official run did not contain fills in both reporting periods")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_metrics[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} (monthly equal weight): "
              f"{json.dumps(benchmark_metrics[period], allow_nan=False)}")
    lower, upper = band
    tolerance = 1e-7
    print(f"SIGNAL_DIAGNOSTICS: {len(targets)} fills scheduled, annual expected return "
          f"{expected_returns.min():.6f} to {expected_returns.max():.6f}, "
          f"{np.count_nonzero(np.isclose(expected_returns, lower, atol=tolerance, rtol=0))} at lower bound, "
          f"{np.count_nonzero(np.isclose(expected_returns, upper, atol=tolerance, rtol=0))} at upper bound, "
          f"{np.count_nonzero((expected_returns < lower - tolerance) | (expected_returns > upper + tolerance))} "
          "outside nominal band after feasibility adjustment")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
        **strategy_metrics,
        "benchmark": {"name": "monthly equal weight", **benchmark_metrics["full"], **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

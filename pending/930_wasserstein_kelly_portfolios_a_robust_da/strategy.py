"""C359: Monthly, long-only Wasserstein-2 Kelly allocation.

Paper: Jonathan Yu-Meng Li (2023), Wasserstein-Kelly Portfolios: A Robust
Data-Driven Solution to Optimize Portfolio Growth.
https://arxiv.org/abs/2302.13979
https://arxiv.org/html/2302.13979
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html
Author's research index, consulted for replication availability:
https://www.jonli.net/research/

Open-source references, consulted for ideas only:
OPES (MIT): https://github.com/opes-core/opes
https://github.com/opes-core/opes/blob/main/docs/docs/examples/which_kelly_is_best.md
https://github.com/opes-core/opes/blob/main/opes/objectives/distributionally_robust.py
https://pypi.org/project/opes/
skwdro (BSD-3-Clause): https://github.com/iutzeler/skwdro
https://github.com/iutzeler/skwdro/blob/dev/examples/builtin_models/portfolio.py
https://github.com/iutzeler/skwdro/blob/dev/skwdro/operations_research/_portfolio.py
https://skwdro.readthedocs.io/latest/examples/Builtin/portfolio.html
https://pypi.org/project/skwdro/

Data source: finance.yahoo.com via yfinance.
"""

import io
import json
import re
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def check_snapshot(raw, tickers, start, end):
    if raw is None or raw.empty or raw.columns.nlevels != 2:
        raise RuntimeError("Yahoo Finance returned no daily ETF table")
    if raw.index[0].date() > start + pd.Timedelta(days=7) or (
        raw.index[-1].date() < end - pd.Timedelta(days=7)
    ):
        raise RuntimeError("Yahoo Finance data do not cover the requested dates")
    if raw.index[0].date() < start or raw.index[-1].date() > end:
        raise RuntimeError("Yahoo Finance data extend past the requested dates")
    for ticker in tickers:
        for field in ("Open", "Close", "Dividends", "Stock Splits"):
            if (ticker, field) not in raw or raw[ticker, field].isna().any():
                raise RuntimeError(f"Incomplete Yahoo Finance data for {ticker} {field}")


def fetch_data(tickers, start, end):
    """Return the unmodified yfinance table and its snapshot timestamp."""
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    cache = directory / f"yahoo_{start}_{end}_{'_'.join(sorted(tickers))}.csv"
    if cache.exists():
        first_line, separator, csv = cache.read_bytes().partition(b"\n")
        prefix = b"# fetched_at="
        if not separator or not first_line.startswith(prefix):
            raise ValueError(f"Invalid fetch timestamp header in {cache}")
        fetched_at = datetime.fromisoformat(first_line[len(prefix):].decode("ascii"))
        if fetched_at.utcoffset() is None:
            raise ValueError(f"Fetch timestamp has no timezone in {cache}")
        raw = pd.read_csv(io.BytesIO(csv), header=[0, 1], index_col=0, parse_dates=True)
        check_snapshot(raw, tickers, start, end)
        return raw, fetched_at

    import yfinance as yf

    with TemporaryDirectory(dir=directory, prefix="yfinance-") as transient_cache:
        yf.set_tz_cache_location(transient_cache)
        raw = yf.download(
            tickers, start=str(start), end=str(end + pd.Timedelta(days=1)),
            interval="1d", group_by="ticker", ignore_tz=True, auto_adjust=False,
            actions=True, repair=False, keepna=True, progress=False, threads=False,
            timeout=10,
        )
    check_snapshot(raw, tickers, start, end)

    fetched_at = datetime.now(timezone.utc)
    csv = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=directory, suffix=".tmp", delete=False) as snapshot:
        temporary = Path(snapshot.name)
        try:
            snapshot.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii"))
            snapshot.write(csv)
            snapshot.close()
            temporary.replace(cache)
        finally:
            temporary.unlink(missing_ok=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def get_prices(raw, tickers):
    if (
        not isinstance(raw.index, pd.DatetimeIndex)
        or raw.index.hasnans
        or not raw.index.is_unique
        or not raw.index.is_monotonic_increasing
    ):
        raise ValueError("Expected sorted, unique daily dates")
    opens = raw.xs("Open", axis=1, level=1).loc[:, tickers]
    closes = raw.xs("Close", axis=1, level=1).loc[:, tickers]
    cash_payouts = raw.xs("Dividends", axis=1, level=1).loc[:, tickers].copy()
    for ticker in tickers:
        if (ticker, "Capital Gains") in raw:
            cash_payouts[ticker] += raw[ticker, "Capital Gains"]

    if not all(np.isfinite(frame.to_numpy()).all() for frame in (opens, closes, cash_payouts)):
        raise ValueError("Missing or non-finite price or payout")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (cash_payouts < 0).any().any():
        raise ValueError("Unexpected nonpositive price or negative payout")
    return opens, closes, cash_payouts


def worst_case_gross(log_returns, weights, radius):
    """Solve the inner Wasserstein-2 problem in the empirical scenarios."""
    if radius == 0:
        return np.exp(log_returns)

    # Jensen's inequality permits a single destination per source scenario.
    # The KKT solution shifts opposite the log-growth gradient and uses the
    # entire RMS transport budget. Iterate this system to a numerical residual.
    shifts = np.zeros_like(log_returns)
    for _ in range(100):
        gross = np.exp(log_returns + shifts)
        contributions = gross * weights
        probabilities = contributions / contributions.sum(axis=1, keepdims=True)
        rms = np.sqrt(np.square(probabilities).sum(axis=1).mean())
        new_shifts = -radius * probabilities / rms
        if np.max(np.abs(new_shifts - shifts)) <= 1e-12:
            return np.exp(log_returns + new_shifts)
        shifts = new_shifts
    raise RuntimeError("Wasserstein inner optimization did not converge")


def optimize_weights(log_returns, radius_multiplier):
    radius = radius_multiplier * abs(float(log_returns.mean()))
    size = log_returns.shape[1]
    uniform = np.full(size, 1.0 / size)
    ones = np.ones(size)

    def objective(weights):
        gross = worst_case_gross(log_returns, weights, radius)
        growth = gross @ weights
        # This linear term vanishes on the simplex and centers the gradient.
        value = np.log(growth).mean() - (weights.sum() - 1.0)
        gradient = (gross / growth[:, None]).mean(axis=0) - 1.0
        return -1e4 * value, -1e4 * gradient

    result = minimize(
        objective, uniform, jac=True, method="SLSQP", bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: ones},
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Wasserstein outer optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, 1.0)
    return weights / weights.sum()


def rebalance(positions, cash, open_prices, target, friction):
    open_values = positions * open_prices
    opening_value = float(open_values.sum() + cash)

    def funding_gap(invested_value):
        turnover_value = np.abs(target * invested_value - open_values).sum()
        return invested_value + friction * turnover_value - opening_value

    invested_value = brentq(funding_gap, 0.0, opening_value, xtol=1e-14)
    changes = target * invested_value - open_values
    changes[np.abs(changes) < 1e-10 * opening_value] = 0.0
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sales.sum() * (1.0 - friction)
    buy_cost = float(buys.sum() * (1.0 + friction))
    if buy_cost > available:
        buys *= available / buy_cost
    cash = max(0.0, float(available - buys.sum() * (1.0 + friction)))
    positions = (open_values - sales + buys) / open_prices
    turnover = float((sales.sum() + buys.sum()) / opening_value)
    trades = int(np.count_nonzero(sales + buys))
    return positions, cash, turnover, trades


def backtest(prices, start, lookback, lag, radius_multiplier, friction, fixed_target=None):
    opens, closes, payouts = prices
    days = closes.index
    window_start = days.searchsorted(start)
    log_returns = np.log((closes + payouts) / closes.shift(1)).to_numpy()
    opens = opens.to_numpy()
    closes = closes.to_numpy()
    payouts = payouts.to_numpy()
    months = days.to_period("M")
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []

    for i in range(window_start, len(days)):
        if i == 0:
            raise ValueError("A prior session is required before the backtest")
        # Ex-date proceeds accrue to the previous close's positions. They are
        # available to spend only after today's open has passed.
        payout_due = float(positions @ payouts[i])
        turnover = 0.0
        trades = 0
        if months[i] != months[i - 1]:
            signal_index = i - lag
            first_return = signal_index - lookback + 1
            if first_return < 1:
                raise ValueError(f"Insufficient warmup before {days[i].date()}")
            target = fixed_target
            if target is None:
                target = optimize_weights(log_returns[first_return:signal_index + 1],
                                          radius_multiplier)
            positions, cash, turnover, trades = rebalance(
                positions, cash, opens[i], target, friction,
            )
        cash += payout_due
        value = float(cash + positions @ closes[i])
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

    return pd.DataFrame(rows, columns=["return", "turnover", "n_trades"], index=days[window_start:])


def metrics(daily_results, risk_free):
    if len(daily_results) < 2:
        raise ValueError("A reported period must contain at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(returns.mean() / volatility * annual_scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annual_scale)
        if excess_volatility else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report_periods(daily_results, risk_free, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index >= split], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_ticker = config["risk_free_proxy"]
    traded_tickers = list(dict.fromkeys([*universe, benchmark]))
    tickers = [*traded_tickers, risk_free_ticker]
    if (
        len(set(universe)) < 2 or len(set(universe)) != len(universe)
        or len(set(tickers)) != len(tickers) or risk_free_ticker != "BIL"
        or not all(re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in tickers)
    ):
        raise ValueError("Expected unique US ETF symbols and BIL as the risk-free proxy")

    data_start = pd.Timestamp(config["data_start"])
    start = pd.Timestamp(config["backtest_start"])
    split = pd.Timestamp(config["oos_start"])
    end = pd.Timestamp(config["end_date"])
    lookback = config["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    if not data_start < start < split <= end or lookback < 2 or lag < 1:
        raise ValueError("Invalid dates, lookback or lag")
    official = (config["radius_multiplier"], config["cost_bps"], config["slippage_bps"])
    tests = config["robustness"]
    variants = [(radius, *official[1:]) for radius in tests["radius_multipliers"]]
    variants.append((official[0], tests["higher_cost_bps"], tests["higher_slippage_bps"]))
    trial_specs = [official, *variants]
    if len(set(trial_specs)) != len(trial_specs):
        raise ValueError("Robustness cases must be distinct parameter combinations")
    for radius, cost, slippage in trial_specs:
        if not (0 <= radius < np.inf and cost >= 0 and slippage >= 0 and cost + slippage < 1e4):
            raise ValueError("Invalid radius or execution frictions")

    raw, fetched_at = fetch_data(tickers, data_start.date(), end.date())
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions")

    raw_is = raw.loc[raw.index < split]
    proxy_open, proxy_close, proxy_payouts = get_prices(raw, [risk_free_ticker])
    risk_free = ((proxy_close + proxy_payouts) / proxy_close.shift(1) - 1.0)[risk_free_ticker]
    first_day = risk_free.index[risk_free.index.searchsorted(start)]
    risk_free.at[first_day] = proxy_close.at[first_day, risk_free_ticker] / proxy_open.at[
        first_day, risk_free_ticker
    ] - 1.0

    print("ROBUSTNESS (IS ONLY)")
    prices_is = get_prices(raw_is, universe)
    for radius, cost, slippage in variants:
        daily = backtest(prices_is, start, lookback, lag, radius, (cost + slippage) / 1e4)
        summary = metrics(daily, risk_free.loc[risk_free.index < split])
        print(f"delta={radius:g} cost_bps={cost:g} slippage_bps={slippage:g} "
              f"{json.dumps(summary, allow_nan=False)}")

    radius, cost, slippage = official
    friction = (cost + slippage) / 1e4
    daily = backtest(get_prices(raw, universe), start, lookback, lag, radius, friction)
    periods = report_periods(daily, risk_free, split)
    if periods["is"]["n_trades"] == 0 or periods["oos"]["n_trades"] == 0:
        raise RuntimeError("Expected simulated fills in both official periods")
    daily_benchmark = backtest(
        get_prices(raw, [benchmark]), start, lookback, lag, radius, friction,
        fixed_target=np.ones(1),
    )
    benchmark_periods = report_periods(daily_benchmark, risk_free, split)

    print(f"PARAM_COMBOS_TRIED: {len(trial_specs)}")
    print(f"已回测 | 审查状态：待审 | 官方配置 delta={radius:g} cost_bps={cost:g}"
          f" slippage_bps={slippage:g}")
    for period, summary in periods.items():
        print(f"{period.upper()} {json.dumps(summary, allow_nan=False)}")
    for period, summary in benchmark_periods.items():
        print(f"BENCHMARK {benchmark} {period.upper()} {json.dumps(summary, allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        **periods,
        "benchmark": {"ticker": benchmark, **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def stop_on_deadline(_signal_number, _frame):
    raise TimeoutError("The research run reached its 14-minute time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

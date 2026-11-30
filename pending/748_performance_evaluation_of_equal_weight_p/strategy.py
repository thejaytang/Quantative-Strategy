"""C297: annual long-only tangency allocation across the original U.S. sector ETFs.

Paper: Abhiraj Sen and Jaydip Sen (2023), https://arxiv.org/abs/2309.13696
PyPortfolioOpt (MIT), convex tangency formulation and minimum variance:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
QuantConnect LEAN (Apache-2.0), rolling returns and model/target separation:
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
https://github.com/QuantConnect/Lean/blob/master/LICENSE
Quantopian Markowitz tutorial, background reading:
https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/presentations/LECTURE_Stanford_Quantopian_Tutorial_and_Markowitz_Optimization
Independent SciPy optimizer and daily open-fill simulation.
"""

import gzip
import json
import signal
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
EQUITY_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


def load_prices(universe, rate_ticker, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    fields = list(pd.MultiIndex.from_product([EQUITY_FIELDS, universe]))
    columns = pd.MultiIndex.from_tuples([*fields, ("Close", rate_ticker)])
    key = sha256(f"yahoo-split-actions-v1:{columns.tolist()}:{start}:{end}".encode())
    snapshot = cache_dir / f"yfinance-{key.hexdigest()[:16]}.csv.gz"

    from_cache = snapshot.exists()
    if from_cache:
        with gzip.open(snapshot, "rt") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
    else:
        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            bars = yf.download([*universe, rate_ticker], start=start,
                               end=end + pd.Timedelta(days=1), interval="1d",
                               auto_adjust=False, repair=False, actions=True,
                               ignore_tz=True, threads=True, progress=False, timeout=15)
        if bars is None or bars.empty:
            raise RuntimeError("Yahoo Finance returned no prices")
        for ticker in universe:
            if ("Capital Gains", ticker) not in bars:
                bars["Capital Gains", ticker] = 0.0
        prices = bars.reindex(columns=columns)
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")

    observed = prices["Close"][universe].notna().any(axis=1)
    equity = prices.loc[observed, fields]
    if (not prices.columns.equals(columns) or not prices.index.is_unique
            or not prices.index.is_monotonic_increasing or prices.index.hasnans
            or equity.empty or not np.isfinite(equity.to_numpy()).all()):
        raise ValueError("Incomplete equity bars or actions on a trading session")
    if (not start <= equity.index[0] <= start + pd.Timedelta(days=4)
            or not end - pd.Timedelta(days=4) <= equity.index[-1] <= end
            or (equity[["Open", "Close"]] <= 0).any().any()
            or (equity[EQUITY_FIELDS[2:]] < 0).any().any()):
        raise ValueError("Invalid prices, actions, or requested date coverage")
    quotes = prices["Close", rate_ticker].dropna()
    if quotes.empty or not np.isfinite(quotes.to_numpy()).all():
        raise ValueError("Missing or invalid Treasury bill quotes")

    if not from_cache:
        with NamedTemporaryFile(dir=cache_dir, delete=False) as handle:
            partial = Path(handle.name)
        try:
            with gzip.open(partial, "wt") as stream:
                stream.write(fetched_at + "\n")
                prices.to_csv(stream, date_format="%Y-%m-%d")
            partial.replace(snapshot)
        finally:
            partial.unlink(missing_ok=True)
    return equity, quotes, fetched_at


def price_moves(equity):
    opens, closes = equity["Open"], equity["Close"]
    previous_close = closes.shift(1)
    split = equity["Stock Splits"].replace(0.0, np.nan)
    log_gap = np.log(opens / previous_close)
    if ((log_gap + np.log(split)).abs() + 0.05 < log_gap.abs()).any().any():
        raise ValueError("Yahoo Finance prices appear discontinuous at a recorded split")

    distributions = equity["Dividends"] + equity["Capital Gains"]
    # Total-return units credit distributions to the previous close's units at the ex-date open.
    overnight = (opens + distributions) / previous_close
    intraday = closes / opens
    return overnight, intraday


def solve_weights(sample, annual_rate, method):
    count = sample.shape[1]
    equal = np.full(count, 1.0 / count)
    if method == "equal_weight":
        return equal

    covariance = sample.cov().to_numpy() * SESSIONS_PER_YEAR
    variance = np.diag(covariance)
    if (variance <= 0).any():
        raise ValueError("A sector has zero variance in the training window")
    covariance /= variance.mean()
    constraint = np.ones(count)
    initial = equal
    if method == "max_sharpe":
        excess = sample.mean().to_numpy() * SESSIONS_PER_YEAR - annual_rate
        if excess.max() <= 0:
            # With all premia nonpositive, diversification cannot improve the best standalone ratio.
            return np.eye(count)[np.argmax(excess / np.sqrt(variance))]
        constraint = excess / excess.max()
        initial = np.eye(count)[np.argmax(excess)]

    solution = minimize(lambda x: x @ covariance @ x, initial,
                        jac=lambda x: 2 * (covariance @ x), method="SLSQP",
                        bounds=[(0, None)] * count,
                        constraints={"type": "eq", "fun": lambda x: constraint @ x - 1,
                                     "jac": lambda x: constraint},
                        options={"ftol": 1e-12, "maxiter": 300})
    if (not solution.success or not np.isfinite(solution.x).all()
            or abs(constraint @ solution.x - 1) > 1e-8 or solution.x.min() < -1e-8):
        raise RuntimeError(f"{method} solver failed: {solution.message}")
    weights = np.maximum(solution.x, 0.0)
    weights[weights < 1e-10] = 0.0
    return weights / weights.sum()


def annual_targets(returns, annual_rates, start, window, lag, method):
    dates = returns.index
    year_ends = np.flatnonzero(dates.year[:-1] != dates.year[1:])
    targets = {}
    for signal_row in year_ends:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        sample = returns.iloc[max(0, signal_row + 1 - window):signal_row + 1]
        rate = annual_rates.iloc[signal_row]
        if len(sample) != window or sample.isna().any().any() or not np.isfinite(rate):
            raise ValueError(f"Incomplete training data at {dates[signal_row].date()}")
        targets[dates[fill_row]] = solve_weights(sample, rate, method)
    return targets


def open_fill(positions, cash, weights, friction):
    open_value = positions.sum() + cash
    # Find the largest post-cost investment that the simultaneous sales and cash can fund.
    low, high = 0.0, open_value
    for _ in range(53):
        candidate = (low + high) / 2
        gross = np.abs(candidate * weights - positions).sum()
        if candidate + friction * gross <= open_value:
            low = candidate
        else:
            high = candidate
    target_values = low * weights
    tickets = np.abs(target_values - positions)
    remaining_cash = open_value - target_values.sum() - friction * tickets.sum()
    if remaining_cash < -open_value * 1e-12:
        raise RuntimeError("The proposed fills exceed available funds")
    return target_values, max(remaining_cash, 0.0), tickets


def simulate(overnight, intraday, targets, capital, friction):
    positions = np.zeros(overnight.shape[1])
    cash, previous_value = capital, capital
    daily_results = []
    for date, gap, session_move in zip(overnight.index, overnight.to_numpy(),
                                       intraday.to_numpy(), strict=True):
        positions *= gap
        turnover, n_trades = 0.0, 0
        if date in targets:
            open_value = positions.sum() + cash
            positions, cash, tickets = open_fill(positions, cash, targets[date], friction)
            turnover = tickets.sum() / open_value
            n_trades = int(np.count_nonzero(tickets > open_value * 1e-10))
        positions *= session_move
        close_value = positions.sum() + cash
        daily_results.append((close_value / previous_value - 1, turnover, n_trades, cash))
        previous_value = close_value
    return pd.DataFrame(daily_results, index=overnight.index,
                        columns=["return", "turnover", "n_trades", "cash"])


def metrics(daily_results, daily_rate):
    returns = daily_results["return"]
    excess = returns - daily_rate.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    annual_vol = returns.std() * np.sqrt(SESSIONS_PER_YEAR)
    excess_vol = excess.std() * np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annual_vol),
        "sharpe": float(SESSIONS_PER_YEAR * returns.mean() / annual_vol),
        "sharpe_excess": float(SESSIONS_PER_YEAR * excess.mean() / excess_vol),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    data_start, start, split, end = (pd.Timestamp(config[key]) for key in
                                     ("data_start", "start", "oos_start", "end"))
    universe, benchmark = config["universe"], config["benchmark"]
    rate_ticker = config["risk_free_ticker"]
    lag, rate_lag = config["signal_lag_sessions"], config["risk_free_lag_sessions"]
    window, capital = config["lookback_sessions"], config["initial_capital"]
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    robustness = config["robustness"]
    nearby = robustness["lookback_sessions"]
    extra_cost = robustness["extra_cost_bps"]
    friction = (cost + slippage) / 10_000
    higher_friction = (cost + slippage + extra_cost) / 10_000
    if (not data_start < start < split <= end or lag < 1 or rate_lag < 1
            or config["rebalance"] != "annual" or benchmark != "equal_weight"
            or rate_ticker in universe or len(set(universe)) != len(universe)
            or len(universe) < 2 or capital <= 0 or cost < 0 or slippage < 0
            or not 0 <= friction < higher_friction < 1
            or len(nearby) < 2 or len(set([window, *nearby])) != len(nearby) + 1
            or min(window, *nearby) <= len(universe)):
        raise ValueError("Invalid backtest configuration")

    equity, quotes, fetched_at = load_prices(universe, rate_ticker, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; total return with ex-date open reinvestment")

    def run(bars, rate_quotes, method, lookback, fill_cost):
        overnight, intraday = price_moves(bars)
        returns = overnight * intraday - 1
        annual_rates = rate_quotes.reindex(bars.index, method="ffill").shift(rate_lag) / 100
        targets = annual_targets(returns, annual_rates, start, lookback, lag, method)
        daily = simulate(overnight.loc[start:], intraday.loc[start:], targets, capital, fill_cost)
        return daily, annual_rates / SESSIONS_PER_YEAR

    is_bars, is_quotes = equity.loc[equity.index < split], quotes.loc[quotes.index < split]
    primary = "max_sharpe"
    print("ROBUSTNESS (IS ONLY)")
    baseline, is_rates = run(is_bars, is_quotes, primary, window, friction)
    variants = [(f"lookback_sessions={value}", value, friction) for value in nearby]
    variants.append((f"extra_cost_bps={extra_cost}", window, higher_friction))
    print("IS default: " + json.dumps(metrics(baseline, is_rates), allow_nan=False))
    for label, lookback, fill_cost in variants:
        daily, _ = run(is_bars, is_quotes, primary, lookback, fill_cost)
        print(f"IS {label}: " + json.dumps(metrics(daily, is_rates), allow_nan=False))

    results = {}
    methods = (primary, "minimum_variance", benchmark)
    for method in methods:
        daily, rates = run(equity, quotes, method, window, friction)
        segments = {"is": daily.loc[daily.index < split], "oos": daily.loc[daily.index >= split],
                    "full": daily}
        scores = {period: metrics(segment, rates) for period, segment in segments.items()}
        if method == primary:
            pd.testing.assert_frame_equal(segments["is"], baseline, check_exact=True)
            if min(scores[period]["n_trades"] for period in ("is", "oos")) <= 0:
                raise RuntimeError("The official strategy must have fills in IS and OOS")
            date_range = {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())}
        results[method] = scores
        for period, score in scores.items():
            print(f"{method.upper()} {period.upper()}: " + json.dumps(score, allow_nan=False))
        print(f"MIN_CASH {method.upper()}: {daily['cash'].min():.12g}")

    print(f"LOOK_AHEAD_CHECK: year-end close window, lagged open fills, lagged {rate_ticker}, "
          "split-adjusted prices and ex-date actions, exact truncated-IS match")
    print(f"PARAM_COMBOS_TRIED: {len(methods) + len(variants)}")
    print("确有交易，已回测，待审阅")
    payload = {"strategy": config["strategy"], "data_range": date_range, **results[primary],
               "benchmark": results[benchmark]["full"]}
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

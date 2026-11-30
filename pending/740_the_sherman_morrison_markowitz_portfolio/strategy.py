"""C293 state-conditional Sherman-Morrison-Markowitz sector allocation.

Paper: https://arxiv.org/abs/2601.18124
Related research, ideas only:
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
https://pypi.org/project/pyportfolioopt/
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html
QuantConnect LEAN (Apache-2.0):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MaximumSharpeRatioPortfolioOptimizer.cs
"""

from datetime import UTC, datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
SESSIONS_PER_YEAR = 252


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(f"yahoo-daily-actions-v1:{tickers}:{start}:{end}".encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yfinance-{key}.csv.gz"
    columns = pd.MultiIndex.from_product([FIELDS, tickers])

    if snapshot.exists():
        with gzip.open(snapshot, "rt") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
    else:
        with TemporaryDirectory(dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                tickers, start=start, end=end + pd.Timedelta(days=1), interval="1d",
                auto_adjust=False, repair=False, actions=True, multi_level_index=True,
                ignore_tz=True, threads=False, progress=False, timeout=15,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily data")
        prices = raw.reindex(columns=columns).copy()
        for ticker in tickers:
            field = ("Capital Gains", ticker)
            if field not in raw.columns:
                prices[field] = 0.0
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")

    if (prices.empty or not prices.columns.equals(columns)
            or not isinstance(prices.index, pd.DatetimeIndex) or prices.index.hasnans
            or not prices.index.is_unique or not prices.index.is_monotonic_increasing
            or not np.isfinite(prices.to_numpy()).all()):
        raise ValueError("Incomplete or malformed daily prices or corporate actions")
    if not (start <= prices.index[0] <= start + pd.Timedelta(days=4)
            and end - pd.Timedelta(days=4) <= prices.index[-1] <= end):
        raise ValueError("Daily bars do not span the requested date range")
    if (prices[["Open", "Close"]] <= 0).any().any() or (prices[list(FIELDS[2:])] < 0).any().any():
        raise ValueError("Expected positive prices and nonnegative corporate actions")

    if not snapshot.exists():
        with NamedTemporaryFile(dir=cache_dir, delete=False) as handle:
            partial = Path(handle.name)
        try:
            with gzip.open(partial, "wt") as stream:
                stream.write(fetched_at + "\n")
                prices.to_csv(stream, date_format="%Y-%m-%d")
            partial.replace(snapshot)
        finally:
            partial.unlink(missing_ok=True)
    return prices, fetched_at


def market_moves(prices):
    opens, closes = prices["Open"], prices["Close"]
    previous_close = closes.shift(1)
    distributions = prices["Dividends"] + prices["Capital Gains"]
    # Use Yahoo's split-adjusted share units. Guard against unreconciled splits.
    split = prices["Stock Splits"].replace(0.0, np.nan)
    price_gap = np.log(opens / previous_close)
    if ((price_gap + np.log(split)).abs() + 0.05 < price_gap.abs()).any().any():
        raise ValueError("An ex-split opening gap is consistent with an unadjusted split")

    # As in an ex-date reinvestment index, existing positions receive the distribution at the open.
    overnight = (opens + distributions) / previous_close
    intraday = closes / opens
    return overnight, intraday


def prepare_signals(prices, universe, benchmark, risk_free, trend_window, lag):
    overnight, intraday = market_moves(prices)
    close_gross = overnight * intraday
    market_trend = np.log(close_gross[benchmark]).rolling(trend_window).sum()
    open_returns = intraday.shift(1) * overnight - 1.0
    excess = open_returns[universe].sub(open_returns[risk_free], axis="index")
    # A feature from close t predicts the open-to-open leg ending at t + lag + 1.
    label_trend = market_trend.shift(lag + 1)
    return overnight, intraday, close_gross[risk_free] - 1.0, excess, market_trend, label_trend


def sector_weights(sample, same_state, model, second_moment):
    conditioned = sample[same_state]
    prior = model["state_prior_observations"]
    count = len(conditioned) + prior
    mean = (conditioned.sum(axis=0) + prior * sample.mean(axis=0)) / count
    raw_second = (conditioned.T @ conditioned + (prior / len(sample)) * (sample.T @ sample)) / count
    covariance = raw_second - np.outer(mean, mean)
    shrink = model["covariance_diagonal_weight"]
    variances = np.maximum(covariance.diagonal(), 1e-12)
    covariance = (1.0 - shrink) * covariance + shrink * np.diag(variances)

    # Equation (1) with A2 = regularized covariance + mean @ mean.T.
    markowitz = np.linalg.solve(covariance, mean)
    long_direction = np.maximum(markowitz, 0.0)
    long_sum = long_direction.sum()
    if long_sum == 0 or mean @ long_direction <= 0:
        return np.zeros_like(long_direction)
    exposure = 1 / (1 + mean @ markowitz) if second_moment else 1.0
    return (long_direction / long_sum) * exposure


def monthly_targets(excess, market_trend, label_trend, start, lag, model, second_moment=True):
    dates = excess.index
    months = dates.to_period("M")
    targets = {}
    for signal_row in np.flatnonzero(months[1:] != months[:-1]):
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue

        first_row = signal_row + 1 - model["lookback_sessions"]
        sample = excess.iloc[max(first_row, 0):signal_row + 1].to_numpy()
        label_trends = label_trend.iloc[max(first_row, 0):signal_row + 1].to_numpy()
        if (first_row < 0 or not np.isfinite(sample).all() or not np.isfinite(label_trends).all()
                or not np.isfinite(market_trend.iloc[signal_row])):
            raise ValueError("Insufficient warm-up data at the first eligible month-end")
        same_state = (label_trends >= 0) == (market_trend.iloc[signal_row] >= 0)
        risky = sector_weights(sample, same_state, model, second_moment)
        targets[dates[fill_row]] = np.append(risky, 1.0 - risky.sum())
    return targets


def open_fill(values, cash, target, rate):
    open_value = values.sum() + cash
    desired = target * open_value - values
    desired[np.abs(desired) < open_value * 1e-12] = 0.0
    sells = np.maximum(-desired, 0.0)
    available = cash + sells.sum() * (1.0 - rate)
    buys = np.maximum(desired, 0.0)
    required = buys.sum() * (1.0 + rate)
    if required > available:
        buys *= available / required
    remaining = available - buys.sum() * (1.0 + rate)
    if remaining < -open_value * 1e-12:
        raise ArithmeticError("Opening fills overspent available cash")
    gross_fills = buys + sells
    return values - sells + buys, max(remaining, 0.0), gross_fills


def simulate(overnight, intraday, targets, capital, rate):
    cash = capital
    previous_value = capital
    positions = np.zeros(overnight.shape[1])
    rows = []
    for date, overnight_gross, intraday_gross in zip(overnight.index, overnight.to_numpy(),
                                                    intraday.to_numpy(), strict=True):
        positions *= overnight_gross
        turnover = 0.0
        n_trades = 0
        if date in targets:
            open_value = positions.sum() + cash
            positions, cash, gross_fills = open_fill(positions, cash, targets[date], rate)
            turnover = gross_fills.sum() / open_value
            n_trades = np.count_nonzero(gross_fills)

        positions *= intraday_gross
        close_value = positions.sum() + cash
        rows.append((close_value / previous_value - 1.0, turnover, n_trades))
        previous_value = close_value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    reference = risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(reference.to_numpy()).all():
        raise ValueError("A metrics period needs at least two sessions and complete reference data")
    excess = returns - reference
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    years = len(returns) / SESSIONS_PER_YEAR
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(annualizer * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open() as stream:
        config = yaml.safe_load(stream)
    universe = config["universe"]
    benchmark, risk_free = config["benchmark"], config["risk_free"]
    tickers = [*universe, benchmark, risk_free]
    if not universe or len(set(tickers)) != len(tickers):
        raise ValueError("Use distinct sector, benchmark and risk-free tickers")
    data_start, start, split, end = (pd.Timestamp(config["dates"][key])
                                     for key in ("data_start", "evaluation_start", "oos_start", "end"))
    if not data_start < start < split <= end:
        raise ValueError("Use ordered warm-up, IS and OOS dates")
    model, execution, robustness = (config[key] for key in ("model", "execution", "robustness"))
    lag, capital = execution["lag_sessions"], execution["initial_capital"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    rate = (cost + slippage) / 10_000
    stress = robustness["friction_multiplier"]
    lookbacks = [model["lookback_sessions"], *robustness["lookback_sessions"]]
    if (any(type(n) is not int or n < 2 for n in [*lookbacks, model["market_trend_sessions"]])
            or len(set(lookbacks)) != len(lookbacks) or len(lookbacks) < 3
            or not model["state_prior_observations"] > 0
            or not 0 < model["covariance_diagonal_weight"] <= 1
            or type(lag) is not int or lag < 1 or not capital > 0
            or not (cost >= 0 and slippage >= 0 and stress > 1 and 0 < rate * stress < 1)):
        raise ValueError("Invalid lookback, shrinkage, lag, capital or friction configuration")

    prices, fetched_at = load_prices(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; distributions reinvested at ex-date open")

    def fit_and_simulate(bars, spec, friction, second_moment=True):
        overnight, intraday, reference, excess, trend, label_trend = prepare_signals(
            bars, universe, benchmark, risk_free, spec["market_trend_sessions"], lag,
        )
        targets = monthly_targets(excess, trend, label_trend, start, lag, spec, second_moment)
        assets = [*universe, risk_free]
        daily = simulate(overnight.loc[start:, assets], intraday.loc[start:, assets], targets,
                         capital, friction)
        return daily, reference

    is_prices = prices.loc[prices.index < split]
    print("ROBUSTNESS (IS ONLY)")
    baseline, is_reference = fit_and_simulate(is_prices, model, rate)
    print("IS default: " + json.dumps(metrics(baseline, is_reference), allow_nan=False))
    variants = [(f"lookback_sessions={n}", {**model, "lookback_sessions": n}, rate, True)
                for n in lookbacks[1:]]
    variants.extend([
        ("centered_markowitz", model, rate, False),
        (f"friction_multiplier={stress}", model, rate * stress, True),
    ])
    for label, spec, friction, second_moment in variants:
        daily, reference = fit_and_simulate(is_prices, spec, friction, second_moment)
        print(f"IS {label}: " + json.dumps(metrics(daily, reference), allow_nan=False))

    official, reference = fit_and_simulate(prices, model, rate)
    pd.testing.assert_frame_equal(official.loc[official.index < split], baseline, check_exact=True)
    overnight, intraday = market_moves(prices.loc[:, pd.IndexSlice[:, [benchmark]]])
    benchmark_daily = simulate(overnight.loc[start:], intraday.loc[start:],
                               {official.index[0]: np.ones(1)}, capital, rate)

    def period_metrics(daily):
        return {
            "is": metrics(daily.loc[daily.index < split], reference),
            "oos": metrics(daily.loc[daily.index >= split], reference),
            "full": metrics(daily, reference),
        }

    results = period_metrics(official)
    benchmark_results = period_metrics(benchmark_daily)
    if any(results[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy must have fills in both periods")

    print("LOOK_AHEAD_CHECK: month-end close, lagged open fills, labels ending by signal close, "
          "ETF bars and ex-date actions only, split-adjusted ratios, exact IS prefix match")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(results[period], allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: "
              + json.dumps(benchmark_results[period], allow_nan=False))

    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **results,
        "benchmark": {"ticker": benchmark, **benchmark_results},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

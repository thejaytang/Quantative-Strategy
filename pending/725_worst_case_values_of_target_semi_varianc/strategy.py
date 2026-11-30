"""Research backtest of a symmetric moment-based worst-case downside portfolio.

Paper, Theorem 3.1 and model (5.3): https://arxiv.org/abs/2410.01732
Related open-source implementations reviewed for ideas; no code copied:
  PyPortfolioOpt (MIT): https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_semivariance.html
  PyPortfolioOpt package: https://pypi.org/project/pyportfolioopt/
  Riskfolio-Lib (BSD-3-Clause): https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html
  Riskfolio-Lib package: https://pypi.org/project/Riskfolio-Lib/
Related walk-forward example: https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
Notebook discussion: https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/
Author publication list: https://zhanyij.github.io/publications/
"""

import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import LinearConstraint, brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]
FETCH_PREFIX = "# fetched_at="


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    daily_target_return: float
    diagonal_shrinkage: float
    max_weight: float
    minimum_variance: bool = False


def load_prices(symbols, start, end):
    cache = ROOT / "data_cache"
    cache.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date()
    frames = {}
    fetch_times = []
    # Keep yfinance's short-lived network state separate from the public bar cache.
    with TemporaryDirectory(dir=cache, prefix="yfinance_") as scratch:
        yf.set_tz_cache_location(scratch)
        for symbol in symbols:
            if not re.fullmatch(r"[A-Z]{1,5}", symbol):
                raise ValueError(f"Expected a US ETF ticker: {symbol}")
            path = cache / f"yahoo_{symbol}_{start}_{end}.csv"
            if not path.exists():
                bars = yf.download(
                    symbol, start=start, end=end_exclusive, auto_adjust=False,
                    actions=True, repair=False, keepna=True, progress=False,
                    threads=False, timeout=10, multi_level_index=False,
                )
                if bars is None or bars.empty or not {"Open", "Close", "Dividends"} <= set(bars):
                    raise RuntimeError(f"Yahoo did not return prices and actions for {symbol}")
                if "Capital Gains" not in bars:
                    bars["Capital Gains"] = 0.0
                bars.index = bars.index.tz_localize(None).normalize()
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                bars = bars[PRICE_FIELDS].sort_index()
                if not np.isfinite(bars.to_numpy()).all():
                    raise RuntimeError(f"Yahoo returned missing or nonfinite rows for {symbol}")
                with NamedTemporaryFile(mode="w", dir=cache, delete=False) as temporary:
                    temporary.write(FETCH_PREFIX + fetched_at + "\n")
                    bars.to_csv(temporary, index_label="Date")
                Path(temporary.name).replace(path)

            with path.open() as cached:
                header = cached.readline().strip()
                if not header.startswith(FETCH_PREFIX):
                    raise RuntimeError(f"Missing fetch timestamp in {path.name}")
                fetch_times.append(datetime.fromisoformat(header.removeprefix(FETCH_PREFIX)))
                frames[symbol] = pd.read_csv(cached, index_col="Date", parse_dates=["Date"])[PRICE_FIELDS]

    bars = pd.concat(frames, axis=1).sort_index().swaplevel(axis=1)
    if not bars.index.is_unique or not np.isfinite(bars.to_numpy()).all():
        raise RuntimeError("ETF calendars differ or cached prices contain duplicate or missing data")
    if (bars.index[0] - pd.Timestamp(start)).days not in range(8):
        raise RuntimeError("Yahoo data do not reach the configured warmup start")
    if (pd.Timestamp(end) - bars.index[-1]).days not in range(8):
        raise RuntimeError("Yahoo data do not reach the configured sample end")
    return bars, max(fetch_times)


def market_moves(bars):
    open_prices = bars["Open"]
    close_prices = bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    ex_date_base = close_prices.shift() - distributions
    if (open_prices <= 0).any().any() or (close_prices <= 0).any().any():
        raise RuntimeError("Opening and closing prices must be positive")
    if (distributions < 0).any().any() or (ex_date_base.iloc[1:] <= 0).any().any():
        raise RuntimeError("Invalid ex-date distribution adjustment")
    # Yahoo OHLC are already split-adjusted. The ex-date factor uses the prior close,
    # so the opening return has no dependency on the current close or Adj Close.
    overnight = open_prices.div(ex_date_base).iloc[1:]
    intraday = close_prices.div(open_prices).iloc[1:]
    close_returns = close_prices.div(ex_date_base).iloc[1:] - 1.0
    return overnight, intraday, close_returns


def downside_risk_and_gradient(weights, mean_return, covariance, target_return):
    covariance_times_weights = covariance @ weights
    variance = weights @ covariance_times_weights
    gap = target_return - weights @ mean_return
    if gap <= 0.0:
        return 0.5 * variance, covariance_times_weights
    sigma = np.sqrt(variance)
    if gap >= sigma:
        return variance + gap**2, 2.0 * (covariance_times_weights - gap * mean_return)
    return 0.5 * (gap + sigma)**2, (gap + sigma) * (
        covariance_times_weights / sigma - mean_return
    )


def optimize_weights(window, model):
    # Percentage-point units keep objective and constraint tolerances comparable.
    returns = window.to_numpy() * 100.0
    mean_return = returns.mean(axis=0)
    sample_cov = np.cov(returns, rowvar=False, ddof=1)
    covariance = (1.0 - model.diagonal_shrinkage) * sample_cov
    covariance += model.diagonal_shrinkage * np.diag(np.diag(sample_cov))
    floor = mean_return.mean()
    equal_weights = np.full(len(mean_return), 1.0 / len(mean_return))
    target_return = 100.0 * model.daily_target_return

    def objective(weights):
        if model.minimum_variance:
            gradient = covariance @ weights
            return 0.5 * (weights @ gradient), gradient
        return downside_risk_and_gradient(weights, mean_return, covariance, target_return)

    constraints = (
        LinearConstraint(np.ones(len(mean_return)), 1.0, 1.0),
        LinearConstraint(mean_return, floor, np.inf),
    )
    result = minimize(
        objective, equal_weights, method="SLSQP", jac=True,
        bounds=[(0.0, model.max_weight)] * len(mean_return), constraints=constraints,
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Portfolio optimization failed on {window.index[-1].date()}: {result.message}")
    weights = np.clip(result.x, 0.0, model.max_weight)
    weights /= weights.sum()
    if weights.max() > model.max_weight + 1e-8 or weights @ mean_return < floor - 1e-8:
        raise RuntimeError(f"Infeasible weights on {window.index[-1].date()}")
    return weights


def make_targets(close_returns, start, lag, model):
    dates = close_returns.index
    months = dates.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        first_row = signal_row + 1 - model.lookback_sessions
        if first_row < 0:
            raise RuntimeError(f"Insufficient lookback before the {dates[fill_row].date()} fill")
        window = close_returns.iloc[first_row:signal_row + 1]
        targets[dates[fill_row]] = optimize_weights(window, model)
    return targets


def rebalance_at_open(positions, cash, target_weights, friction):
    opening_value = positions.sum() + cash

    def funding_gap(invested):
        traded = np.abs(target_weights * invested - positions).sum()
        return (invested - opening_value) + friction * traded

    invested = brentq(funding_gap, 0.0, opening_value, xtol=1e-14)
    next_positions = invested * target_weights
    traded = np.abs(next_positions - positions)
    residual_cash = opening_value - next_positions.sum() - friction * traded.sum()
    if residual_cash < -1e-12 * opening_value:
        raise RuntimeError("Opening fills would create negative cash")
    turnover = traded.sum() / opening_value
    n_trades = int(np.count_nonzero(traded > 1e-10 * opening_value))
    return next_positions, max(0.0, residual_cash), turnover, n_trades


def simulate(overnight, intraday, targets, friction):
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    rows = []
    for date, open_move, close_move in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        positions *= open_move
        turnover = n_trades = 0
        if date in targets:
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, targets[date], friction,
            )
        positions *= close_move
        closing_value = positions.sum() + cash
        rows.append((closing_value / previous_value - 1.0, turnover, n_trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise RuntimeError("Need at least two sessions per period")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    index_values = np.r_[1.0, np.cumprod(1.0 + returns)]
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(index_values[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(daily_vol * annual_scale),
        "sharpe": float(returns.mean() * annual_scale / daily_vol) if daily_vol > 0.0 else None,
        "sharpe_excess": float(excess.mean() * annual_scale / excess_vol) if excess_vol > 0.0 else None,
        "max_drawdown": float(np.min(index_values / np.maximum.accumulate(index_values) - 1.0)),
        "total_return": float(index_values[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    universe = config["universe"]
    benchmark = config["benchmark"]
    proxy = config["risk_free_proxy"]
    data_start, start, split, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    lag = config["signal_lag_sessions"]
    model = Model(**config["model"])
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    friction = (cost_bps + slippage_bps) / 10_000.0
    if not (data_start < start <= split < end and isinstance(lag, int) and lag >= 1):
        raise ValueError("Check date order and positive session lag")
    if len(universe) < 2 or len(set(universe)) != len(universe) or proxy in universe or proxy == benchmark:
        raise ValueError("Use unique ETF symbols and a separate risk-free proxy")
    if model.lookback_sessions < 2 or not 0 < model.diagonal_shrinkage <= 1:
        raise ValueError("Use a positive covariance shrinkage and at least two trailing returns")
    if not 1 / len(universe) < model.max_weight <= 1 or min(cost_bps, slippage_bps) < 0:
        raise ValueError("Check the feasible weight cap and nonnegative frictions")

    sensitivity = config["robustness"]
    variants = [
        (f"lookback_{days}", replace(model, lookback_sessions=days), friction)
        for days in sensitivity["lookback_sessions"]
    ]
    variants += [
        (f"target_{target:g}", replace(model, daily_target_return=target), friction)
        for target in sensitivity["daily_target_return"]
    ]
    variants += [
        ("minimum_variance", replace(model, minimum_variance=True), friction),
        (f"frictions_{sensitivity['cost_multiplier']:g}x", model, friction * sensitivity["cost_multiplier"]),
    ]
    trials = [("default", model, friction), *variants]
    if any(not 0 <= rate < 1 or spec.lookback_sessions < 2 for _, spec, rate in trials):
        raise ValueError("Check variant lookbacks and total trading frictions")

    symbols = list(dict.fromkeys([*universe, benchmark, proxy]))
    bars, fetched_at = load_prices(symbols, data_start.date(), end.date())
    overnight, intraday, close_returns = market_moves(bars)
    signals = close_returns[universe]
    risk_free = close_returns[proxy]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date total return using prior close less distributions")
    print("ROBUSTNESS (IS only)")
    in_sample_results = None
    for name, spec, rate in trials:
        targets = make_targets(signals.loc[:split], start, lag, spec)
        daily_results = simulate(
            overnight.loc[start:split, universe], intraday.loc[start:split, universe], targets, rate,
        )
        print(f"  {name}: {json.dumps(metrics(daily_results, risk_free), allow_nan=False)}")
        if name == "default":
            in_sample_results = daily_results

    targets = make_targets(signals, start, lag, model)
    official = simulate(overnight.loc[start:, universe], intraday.loc[start:, universe], targets, friction)
    pd.testing.assert_frame_equal(official.loc[:split], in_sample_results, check_exact=True)
    passive = simulate(
        overnight.loc[start:, [benchmark]], intraday.loc[start:, [benchmark]],
        {next(iter(targets)): np.ones(1)}, friction,
    )
    periods = {"is": official.loc[:split], "oos": official.loc[official.index > split], "full": official}
    results = {period: metrics(daily, risk_free) for period, daily in periods.items()}
    if min(results[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("Both official periods must have simulated fills")

    print("LOOK_AHEAD_CHECK: month-end close signals; lagged open sizing; ETF closes and ex-date actions only; "
          "split-adjusted ratios; default IS prefix matches exactly; variants stop at IS end")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    for period, values in results.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    benchmark_full = metrics(passive, risk_free)
    print(f"BENCHMARK ({benchmark}, buy and hold): {json.dumps(benchmark_full, allow_nan=False)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat()},
        **results,
        "benchmark": benchmark_full,
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

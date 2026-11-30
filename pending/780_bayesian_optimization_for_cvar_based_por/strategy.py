"""Monthly empirical CVaR allocation with constrained Bayesian optimization.

Paper (Millar and Li, 2025): https://arxiv.org/abs/2503.17737
Research references (ideas only, independently implemented):
Notebook (no license found): https://github.com/m-rachman/Bayesian-Optimization-for-CVaR-based-Portfolio-Optimization/blob/main/experimentation.ipynb
Trieste (Apache-2.0): https://secondmind-labs.github.io/trieste/4.4.0/notebooks/explicit_constraints.html
PyPortfolioOpt (MIT): https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_cvar.html
QuantConnect community example: https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/
"""

from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.spatial.distance import cdist
from scipy.special import ndtr
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS = 252
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


def check_prices(prices, columns, start, end):
    if (prices.empty or not prices.columns.equals(columns)
            or not prices.index.is_unique or not prices.index.is_monotonic_increasing):
        raise ValueError("Yahoo data must contain ordered, unique daily bars for the whole universe")
    if not (start <= prices.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= prices.index[-1] <= end):
        raise ValueError("Yahoo data does not cover the configured date range")
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (prices[["Open", "Close"]] <= 0).any().any():
        raise ValueError("Invalid or missing aligned Yahoo prices or corporate actions")
    if (prices[["Dividends", "Capital Gains", "Stock Splits"]] < 0).any().any():
        raise ValueError("Unexpected negative corporate action")


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    query = f"yahoo_daily_v1|{' '.join(tickers)}|{start.date()}|{end.date()}"
    cache_file = cache_dir / (hashlib.sha256(query.encode()).hexdigest()[:20] + ".csv.gz")
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, tickers])
    if cache_file.exists():
        with gzip.open(cache_file, "rt", encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip()).isoformat()
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        check_prices(prices, columns, start, end)
        return prices, fetched_at

    with TemporaryDirectory(prefix="yahoo_", dir=cache_dir) as scratch:
        yf.set_tz_cache_location(scratch)
        download = yf.download(
            tickers, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(), interval="1d",
            auto_adjust=False, actions=True, threads=False, ignore_tz=True,
            progress=False, timeout=15,
        )
    prices = download.reindex(columns=columns)
    check_prices(prices, columns, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
        staging_path = Path(temporary.name)
    try:
        with gzip.open(staging_path, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream)
        staging_path.replace(cache_file)
    finally:
        staging_path.unlink(missing_ok=True)
    return prices, fetched_at


def daily_factors(prices):
    # Yahoo OHLC already reflects splits. Ex-date distributions are reinvested at that open.
    opening = prices["Open"]
    closing = prices["Close"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    overnight = (opening + distributions) / closing.shift(1)
    intraday = closing / opening
    return overnight, intraday, overnight * intraday - 1.0


def empirical_cvar(returns, weights, confidence):
    losses = np.sort(-(returns @ weights.T), axis=0)[::-1]
    tail_mass = (1.0 - confidence) * len(returns)
    whole = min(int(tail_mass), len(losses) - 1)
    return (losses[:whole].sum(axis=0) + (tail_mass - whole) * losses[whole]) / tail_mass


def feasible_vertices(expected, floor):
    # A plane cuts the simplex along edges joining assets on opposite sides of the floor.
    corners = np.eye(len(expected))
    below, above = np.where((expected[:, None] < floor) & (expected[None, :] > floor))
    fraction = (floor - expected[below]) / (expected[above] - expected[below])
    boundary = corners[below] * (1.0 - fraction[:, None]) + corners[above] * fraction[:, None]
    return np.vstack((corners[expected >= floor], boundary))


def bayesian_weights(returns, expected, floor, model, rng):
    confidence = model["confidence"]
    vertices = feasible_vertices(expected, floor)
    draws = model["candidate_draws"]
    simplex = rng.dirichlet(np.full(len(expected), 0.5), size=draws)
    feasible = simplex[simplex @ expected >= floor]
    mixtures = rng.dirichlet(np.full(len(vertices), 0.25), size=draws) @ vertices
    pool = np.vstack((feasible, mixtures))
    sample = rng.choice(len(pool), size=model["initial_draws"], replace=False)
    observed = np.vstack((vertices, pool[sample]))
    losses = empirical_cvar(returns, observed, confidence)
    gp = GaussianProcessRegressor(
        kernel=Matern(length_scale=model["gp_length_scale"], nu=2.5),
        alpha=model["gp_noise_variance"], optimizer=None, normalize_y=True,
    )
    for _ in range(model["ei_steps"]):
        best = observed[np.argmin(losses)]
        local = np.vstack([best + step * (vertices - best) for step in (0.05, 0.15, 0.35)])
        candidates = np.vstack((pool, local))
        fresh = cdist(candidates, observed, metric="sqeuclidean").min(axis=1) > 1e-16
        candidates = candidates[fresh]
        if not len(candidates):
            break
        gp.fit(observed, losses)
        mean, std = gp.predict(candidates, return_std=True)
        improvement = losses.min() - mean
        z = improvement / np.maximum(std, 1e-12)
        ei = improvement * ndtr(z) + std * np.exp(-0.5 * z**2) / np.sqrt(2 * np.pi)
        proposed = candidates[[np.argmax(ei)]]
        observed = np.vstack((observed, proposed))
        losses = np.append(losses, empirical_cvar(returns, proposed, confidence))
    best = int(np.argmin(losses))
    return observed[best], float(losses[best])


def exact_weights(returns, expected, floor, confidence):
    n_days, n_assets = returns.shape
    # Decision vector consists of weights, the VaR threshold, and excess losses.
    objective = np.r_[np.zeros(n_assets), 1.0, np.full(n_days, 1 / ((1 - confidence) * n_days))]
    loss_limits = np.column_stack((-returns, -np.ones(n_days), -np.eye(n_days)))
    constraints = np.vstack((loss_limits, np.r_[-expected, np.zeros(n_days + 1)]))
    result = linprog(
        objective, A_ub=constraints, b_ub=np.r_[np.zeros(n_days), -floor],
        A_eq=np.r_[np.ones(n_assets), np.zeros(n_days + 1)][None, :], b_eq=[1.0],
        bounds=[(0.0, 1.0)] * n_assets + [(None, None)] + [(0.0, None)] * n_days,
        method="highs", options={"time_limit": 5.0},
    )
    if not result.success:
        raise RuntimeError(f"CVaR linear program failed: {result.message}")
    weights = result.x[:n_assets]
    return weights, float(empirical_cvar(returns, weights[None, :], confidence)[0])


def allocate(returns, model, signal_day, defensive_asset, exact):
    expected = returns.mean(axis=0) * SESSIONS
    floor = model["minimum_annual_return"]
    if expected.max() < floor:
        weights = np.zeros(len(expected))
        weights[defensive_asset] = 1.0
        return weights, np.nan
    if exact:
        weights, cvar = exact_weights(returns, expected, floor, model["confidence"])
    else:
        rng = np.random.default_rng(model["seed"] + signal_day.toordinal())
        weights, cvar = bayesian_weights(returns, expected, floor, model, rng)
    if (weights < 0).any() or not np.isclose(weights.sum(), 1.0, atol=1e-10, rtol=0):
        raise RuntimeError("Optimizer returned invalid weights")
    if weights @ expected < floor - 1e-7:
        raise RuntimeError("Optimizer violated the minimum expected return")
    return weights, cvar


def apply_fill(open_values, cash, weights, rate):
    # Find a post-cost allocation with enough cash for both sides of every fill.
    before = open_values.sum() + cash
    lower, upper = 0.0, before
    for _ in range(48):
        trial = (lower + upper) / 2
        trial_values = weights * trial
        spent = trial_values.sum() + rate * np.abs(trial_values - open_values).sum()
        if spent <= before:
            lower = trial
        else:
            upper = trial
    after = weights * lower
    dollars = np.abs(after - open_values)
    cash = before - (after.sum() + rate * dollars.sum())
    if cash < 0:
        raise RuntimeError("Fill caused negative cash")
    return after, cash, dollars.sum() / before, int(np.count_nonzero(dollars > before * 1e-10))


def run_path(market, start, model, execution, defensive_asset, benchmark_asset=None, exact=False):
    returns = market[2]
    dates = returns.index
    overnight_factors, intraday_factors, scenarios = (
        field.to_numpy(dtype=float) for field in market
    )
    first = dates.searchsorted(start)
    lag = execution["lag_sessions"]
    lookback = model["lookback_sessions"]
    if first < lookback + lag or first == len(dates):
        raise ValueError("Insufficient warmup or evaluation data")
    rate = (execution["commission_bps"] + execution["slippage_bps"]) / 10000
    positions = np.zeros(returns.shape[1])
    cash = 1.0
    daily_results = []
    signal_results = []
    for i in range(first, len(dates)):
        before = positions.sum() + cash
        positions = positions * overnight_factors[i]
        turnover, trades = 0.0, 0
        if benchmark_asset is not None:
            if i == first:
                weights = np.eye(returns.shape[1])[benchmark_asset]
                positions, cash, turnover, trades = apply_fill(positions, cash, weights, rate)
        elif dates[i].month != dates[i - 1].month:
            signal_row = i - lag
            signal_day = dates[signal_row]
            window = scenarios[signal_row - lookback + 1:signal_row + 1]
            if signal_day >= dates[i] or len(window) != lookback or not np.isfinite(window).all():
                raise RuntimeError("Invalid signal lag or unavailable return window")
            weights, cvar = allocate(window, model, signal_day, defensive_asset, exact)
            positions, cash, turnover, trades = apply_fill(positions, cash, weights, rate)
            signal_results.append((dates[i], signal_day, cvar))
        positions = positions * intraday_factors[i]
        daily_results.append(((positions.sum() + cash) / before - 1.0, turnover, trades))
    daily = pd.DataFrame(daily_results, index=dates[first:], columns=["return", "turnover", "trades"])
    signals = pd.DataFrame(signal_results, columns=["fill", "signal", "cvar"]).set_index("fill")
    return daily, signals


def metrics(daily, risk_free):
    returns = daily["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    wealth = float(growth[-1])
    ann_vol = float(returns.std(ddof=1) * np.sqrt(SESSIONS))
    excess_vol = float(excess.std(ddof=1) * np.sqrt(SESSIONS))
    return {
        "cagr": wealth ** (SESSIONS / len(returns)) - 1.0,
        "ann_vol": ann_vol,
        "sharpe": float(returns.mean() * SESSIONS / ann_vol) if ann_vol > 0 else None,
        "sharpe_excess": float(excess.mean() * SESSIONS / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": wealth - 1.0,
        "turnover": float(daily["turnover"].mean() * SESSIONS),
        "n_trades": int(daily["trades"].sum()),
    }


def validate_config(config, warmup, start, split, end):
    tickers = config["universe"]
    execution, model = config["execution"], config["model"]
    if not warmup < start <= split < end:
        raise ValueError("Require warmup_start < start <= is_end < end")
    if (len(tickers) != len(set(tickers)) or len(tickers) < 2
            or not {config["benchmark"], config["risk_free_proxy"]} <= set(tickers)):
        raise ValueError("Require unique universe tickers including benchmark and risk-free proxy")
    if (execution["lag_sessions"] < 1 or min(execution["commission_bps"], execution["slippage_bps"]) < 0
            or execution["commission_bps"] + execution["slippage_bps"] >= 10000):
        raise ValueError("Require a positive session lag and valid one-way costs")
    if (model["lookback_sessions"] < 2 or not 0 < model["confidence"] < 1
            or not 1 <= model["initial_draws"] <= model["candidate_draws"]
            or model["ei_steps"] < 1):
        raise ValueError("Invalid CVaR window or Bayesian search budget")


def robustness_cases(model, execution, spec):
    for key in ("confidence", "minimum_annual_return"):
        for value in spec[key]:
            yield f"{key}={value}", {**model, key: value}, execution, False
    multiple = spec["execution_cost_multiplier"]
    if multiple <= 1.0 or multiple * (execution["commission_bps"] + execution["slippage_bps"]) >= 10000:
        raise ValueError("Require a higher-cost multiplier that keeps total costs below 100%")
    higher_costs = {
        **execution,
        "commission_bps": execution["commission_bps"] * multiple,
        "slippage_bps": execution["slippage_bps"] * multiple,
    }
    yield f"execution_cost_multiplier={multiple}", model, higher_costs, False
    if spec["exact_linear_program"]:
        yield "exact_linear_program", model, execution, True


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    warmup, start, split, end = (pd.Timestamp(config["dates"][key]) for key in
                                 ("warmup_start", "start", "is_end", "end"))
    validate_config(config, warmup, start, split, end)
    tickers = config["universe"]
    defensive_asset = tickers.index(config["risk_free_proxy"])
    model, execution = config["model"], config["execution"]
    prices, fetched_at = load_prices(tickers, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at open")

    market = daily_factors(prices)
    market_is = daily_factors(prices.loc[:split])
    for prefix, full in zip(market_is, market):
        pd.testing.assert_frame_equal(prefix, full.loc[:split], check_exact=True)
    risk_free = market[2][config["risk_free_proxy"]].loc[start:].copy()
    risk_free.iloc[0] = market[1][config["risk_free_proxy"]].loc[risk_free.index[0]] - 1.0

    checks = []
    for name, variant_model, variant_execution, exact in robustness_cases(
        model, execution, config["robustness"]
    ):
        daily, signals = run_path(market_is, start, variant_model, variant_execution,
                                  defensive_asset, exact=exact)
        if daily.index[-1] > split:
            raise RuntimeError("A robustness run crossed the IS boundary")
        checks.append((name, metrics(daily, risk_free), signals))

    daily, signals = run_path(market, start, model, execution, defensive_asset)
    benchmark, _ = run_path(market, start, model, execution, defensive_asset,
                            benchmark_asset=tickers.index(config["benchmark"]))
    if not daily["trades"].sum() or daily.index[0] > split or daily.index[-1] <= split:
        raise RuntimeError("The default backtest needs fills and both reporting periods")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        "is": metrics(daily.loc[:split], risk_free),
        "oos": metrics(daily.loc[daily.index > split], risk_free),
        "full": metrics(daily, risk_free),
        "benchmark": metrics(benchmark, risk_free),
    }
    print("ROBUSTNESS (IS ONLY)")
    print("BASELINE_IS: " + json.dumps(result["is"], allow_nan=False))
    for name, summary, variant_signals in checks:
        if name == "exact_linear_program":
            difference = signals.loc[:split, "cvar"] - variant_signals["cvar"]
            gap = None if difference.dropna().empty else float(difference.mean() * 10000)
            print(f"EXACT_LP_IS_MEAN_BO_CVAR_GAP_BPS: {gap}")
        print(f"{name}: " + json.dumps(summary, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {1 + len(checks)}")
    print("LOOKAHEAD_SELF_CHECK: lagged close-only signal window | opening bars size fills | "
          "ex-date actions and split-adjusted OHLC | IS prefixes match and variants end in IS")
    print(f"MONTHLY_REBALANCE_EVENTS: {len(signals)}")
    print(f"INFEASIBLE_FLOOR_FALLBACKS: {signals['cvar'].isna().sum()}")
    print(f"BENCHMARK_DEFINITION: {config['benchmark']} buy and hold with initial opening fee and slippage")
    print("BENCHMARK_IS: " + json.dumps(metrics(benchmark.loc[:split], risk_free), allow_nan=False))
    print("BENCHMARK_OOS: " + json.dumps(metrics(benchmark.loc[benchmark.index > split], risk_free), allow_nan=False))
    for period in ("is", "oos", "full", "benchmark"):
        print(period.upper() + ": " + json.dumps(result[period], allow_nan=False))
    print("STATUS: 已回测 / pending review")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()
    signal.alarm(0)

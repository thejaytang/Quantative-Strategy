"""Walk-forward cross-asset allocation using two-stage Bayesian CVaR optimization.

Paper: https://arxiv.org/abs/2503.17737
Public research references, with independently written code in this file:
https://github.com/m-rachman/Bayesian-Optimization-for-CVaR-based-Portfolio-Optimization (no license listed)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py (MIT)
https://pypi.org/project/pyportfolioopt/
https://github.com/secondmind-labs/trieste (Apache-2.0, the paper's BO library)
https://pypi.org/project/trieste/
https://github.com/QuantConnect/HandsOnAITradingBook/blob/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, vstack
from scipy.special import ndtr
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted OHLC; distributions reinvested at ex-date open; auto_adjust=False"
)


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    alpha: float
    annual_excess_floor: float
    return_band_fraction: float
    initial_band_points: int
    candidate_directions: int
    proposals: int
    seed: int


def load_bars(symbols, start, end):
    if any(not re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols):
        raise ValueError("The data source expects US-listed ETF tickers")
    CACHE.mkdir(exist_ok=True)
    request_key = sha256(f"{','.join(symbols)}|{start.date()}|{end.date()}".encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_ohlc_actions_v1_{request_key}.csv"
    needs_fetch = not path.exists()
    if needs_fetch:
        with TemporaryDirectory(dir=CACHE, prefix="request_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            bars = yf.download(
                symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                auto_adjust=False, actions=True, repair=False, progress=False,
                keepna=True, threads=False, timeout=12, multi_level_index=True,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    else:
        with path.open() as cached:
            fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
            bars = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=[0])

    expected = pd.MultiIndex.from_product([FIELDS, symbols])
    bars = bars.reindex(columns=expected)
    bars.index = pd.DatetimeIndex(bars.index).tz_localize(None).normalize()
    if (bars.empty or not bars.index.is_unique or not bars.index.is_monotonic_increasing
            or not np.isfinite(bars.to_numpy()).all()):
        raise RuntimeError("Yahoo bars/actions are incomplete or ETF trading sessions disagree")
    if not (0 <= (bars.index[0] - start).days <= 7 and 0 <= (end - bars.index[-1]).days <= 7):
        raise RuntimeError("Yahoo data do not cover the requested warmup and sample dates")
    if needs_fetch:
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(fetched_at + "\n")
            bars.to_csv(temporary, index_label="Date")
        try:
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return bars, fetched_at


def market_moves(bars):
    opens, closes = bars["Open"], bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    splits = bars["Stock Splits"]
    if (opens.le(0).any().any() or closes.le(0).any().any()
            or distributions.lt(0).any().any() or splits.lt(0).any().any()):
        raise ValueError("Invalid ETF price or corporate action")
    # Prior positions earn the ex-date distribution at the open, where it is reinvested.
    overnight = ((opens + distributions) / closes.shift()).iloc[1:]
    intraday = (closes / opens).iloc[1:]
    split_events = splits.iloc[1:].gt(0)
    log_gaps = np.log(overnight)
    wrong_basis = split_events & (log_gaps.abs() > np.log(1.3)) & (
        (log_gaps + np.log(splits.iloc[1:].where(split_events, 1))).abs() < 0.1
    )
    if wrong_basis.any().any():
        raise RuntimeError("A split date appears to have incompatible opening and prior closing prices")
    return overnight, intraday, overnight * intraday - 1


def tail_loss(returns, alpha):
    tail_size = len(returns) * (1 - alpha)
    whole = min(int(tail_size), len(returns) - 1)
    boundary = len(returns) - whole - 1
    losses = np.partition(-returns, boundary)
    return (losses[boundary + 1:].sum() + (tail_size - whole) * losses[boundary]) / tail_size


def active_pool(raw, excess, peak_index, target):
    """Move random simplex points into the active band along lines to two vertices."""
    raw_return = raw @ excess
    above = raw_return >= target
    projected = raw.copy()
    projected[above] *= (target[above] / raw_return[above])[:, None]
    fraction = (target[~above] - raw_return[~above]) / (excess[peak_index] - raw_return[~above])
    projected[~above] *= (1 - fraction)[:, None]
    projected[~above, peak_index] += fraction
    return projected


def reserve_weights(size):
    weights = np.zeros(size)
    weights[-1] = 1
    return weights


def allocate_bayesian(window, annual_excess, spec, rng):
    excess = annual_excess[:-1]
    peak_index = int(np.argmax(excess))
    floor = spec.annual_excess_floor
    ceiling = floor * (1 + spec.return_band_fraction)
    if excess[peak_index] < floor:
        return reserve_weights(window.shape[1]), (0, 0)

    size = len(excess)
    directions = rng.dirichlet(np.ones(size + 1), size=spec.candidate_directions)[:, :size]
    desired = rng.uniform(floor, min(ceiling, excess[peak_index]), size=len(directions))
    band = active_pool(directions, excess, peak_index, desired)
    axes = np.eye(size)
    feasible_axes = excess >= floor
    boundary_axes = axes[feasible_axes] * (floor / excess[feasible_axes])[:, None]
    tested = [*np.zeros((1, size)), *axes, *boundary_axes, *band[:spec.initial_band_points]]
    candidates = np.vstack((band[spec.initial_band_points:], directions))
    expected = list(np.asarray(tested) @ excess)
    evaluated = []
    observed_losses = []
    reserve_returns = window[:, -1]
    risky_excess = window[:, :-1] - reserve_returns[:, None]

    def screen(point, forecast):
        if floor - 1e-12 <= forecast <= ceiling + 1e-12:
            evaluated.append(point)
            observed_losses.append(tail_loss(reserve_returns + risky_excess @ point, spec.alpha))

    for point, forecast in zip(tested, expected, strict=True):
        screen(point, forecast)

    kernel = Matern(length_scale=1.0, nu=2.5)
    return_gp = GaussianProcessRegressor(kernel=kernel, alpha=1e-7,
                                         optimizer=None, normalize_y=True)
    loss_gp = GaussianProcessRegressor(kernel=kernel, alpha=1e-7,
                                       optimizer=None, normalize_y=True)
    for _ in range(spec.proposals):
        return_gp.fit(tested, expected)
        loss_gp.fit(evaluated, observed_losses)
        return_mean, return_sd = return_gp.predict(candidates, return_std=True)
        loss_mean, loss_sd = loss_gp.predict(candidates, return_std=True)
        return_sd = np.maximum(return_sd, 1e-12)
        loss_sd = np.maximum(loss_sd, 1e-12)
        improvement = min(observed_losses) - loss_mean
        z = improvement / loss_sd
        ei = improvement * ndtr(z) + loss_sd * np.exp(-0.5 * z**2) / np.sqrt(2 * np.pi)
        acquisition = ei * ndtr((return_mean - floor) / return_sd) * ndtr(
            (ceiling - return_mean) / return_sd
        )
        chosen = int(np.argmax(acquisition))
        point = candidates[chosen]
        candidates = np.delete(candidates, chosen, axis=0)
        forecast = float(point @ excess)
        tested.append(point)
        expected.append(forecast)
        screen(point, forecast)

    risky = evaluated[int(np.argmin(observed_losses))]
    weights = np.append(risky, max(0.0, 1 - risky.sum()))
    return weights / weights.sum(), (len(expected), len(observed_losses))


def allocate_exact(window, annual_excess, spec):
    """Solve historical CVaR with the same excess floor and a full simplex."""
    rows, size = window.shape
    if annual_excess.max() < spec.annual_excess_floor:
        return reserve_weights(size)
    loss_constraints = hstack((csr_matrix(-window), csr_matrix(-np.ones((rows, 1))), -eye(rows)))
    floor_constraint = csr_matrix(np.r_[-annual_excess, np.zeros(rows + 1)][None, :])
    solution = linprog(
        np.r_[np.zeros(size), 1, np.full(rows, 1 / (rows * (1 - spec.alpha)))],
        A_ub=vstack((loss_constraints, floor_constraint), format="csr"),
        b_ub=np.r_[np.zeros(rows), -spec.annual_excess_floor],
        A_eq=np.r_[np.ones(size), np.zeros(rows + 1)][None, :], b_eq=[1],
        bounds=[(0, 1)] * size + [(None, None)] + [(0, None)] * rows, method="highs",
    )
    if not solution.success:
        raise RuntimeError(f"Exact CVaR optimization failed: {solution.message}")
    weights = np.maximum(0, solution.x[:size])
    return weights / weights.sum()


def make_targets(close_returns, start, lag, spec, exact=False):
    dates = close_returns.index
    first = int(dates.searchsorted(start))
    starts_month = dates[1:].to_period("M") != dates[:-1].to_period("M")
    month_opens = np.flatnonzero(starts_month) + 1
    fill_plan = np.r_[first, month_opens[month_opens > first]]
    targets = {}
    screens, risk_evaluations, reserve_only = 0, 0, 0
    data = close_returns.to_numpy()
    for first_open in fill_plan:
        signal_pos = first_open - 1
        fill_pos = signal_pos + lag
        if fill_pos >= len(dates):
            break
        window_start = signal_pos + 1 - spec.lookback_sessions
        if window_start < 0 or not dates[signal_pos] < dates[fill_pos]:
            raise ValueError("The backtest requires a full window before a lagged open")
        window = data[window_start:signal_pos + 1]
        annual_mean = window.mean(axis=0) * SESSIONS_PER_YEAR
        excess = annual_mean - annual_mean[-1]
        if exact:
            weights = allocate_exact(window, excess, spec)
        else:
            rng = np.random.default_rng([spec.seed, dates[signal_pos].toordinal()])
            weights, (checked, evaluated) = allocate_bayesian(window, excess, spec, rng)
            screens += checked
            risk_evaluations += evaluated
        if weights[-1] == 1.0:
            reserve_only += 1
        elif weights @ excess < spec.annual_excess_floor - 1e-7:
            raise RuntimeError("A target missed its expected excess return floor")
        targets[dates[fill_pos]] = weights
    return targets, {"rebalances": len(targets), "reserve_only": reserve_only,
                     "return_screens": screens, "cvar_evaluations": risk_evaluations}


def rebalance(at_open, cash, weights, friction):
    """Compute fractional positions on opening marks, net of both trading frictions."""
    total_at_open = at_open.sum() + cash
    low, high = 0.0, total_at_open
    for _ in range(50):
        amount = (low + high) / 2
        proposed = amount * weights
        required = proposed.sum() + friction * np.abs(proposed - at_open).sum()
        if required <= total_at_open:
            low = amount
        else:
            high = amount
    positions = low * weights
    traded = np.abs(positions - at_open)
    cash_left = total_at_open - (positions.sum() + friction * traded.sum())
    if cash_left < 0:
        raise RuntimeError("Opening fills exceed the available simulated capital")
    return positions, cash_left, traded.sum() / total_at_open, int(
        np.count_nonzero(traded > 1e-9 * total_at_open)
    )


def simulate(overnight, intraday, targets, friction):
    positions = np.zeros(len(overnight.columns))
    cash, prior_total = 1.0, 1.0
    daily_rows = []
    for day, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True):
        at_open = positions * gap
        turnover, trades = 0.0, 0
        if day in targets:
            at_open, cash, turnover, trades = rebalance(at_open, cash, targets[day], friction)
        positions = at_open * session
        total = positions.sum() + cash
        daily_rows.append((total / prior_total - 1, turnover, trades))
        prior_total = total
    return pd.DataFrame(daily_rows, index=overnight.index, columns=["return", "turnover", "trades"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metrics period needs at least two sessions")
    excess = returns - risk_free.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum()),
        "n_trades": int(daily["trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    model = Model(**config["model"])
    lag = config["execution"]["signal_lag_sessions"]
    cost = config["execution"]["commission_bps"]
    slippage = config["execution"]["slippage_bps"]
    friction = (cost + slippage) * 1e-4
    dates = config["dates"]
    data_start, start, split, end = map(pd.Timestamp, [dates["data_start"], dates["start"], dates["is_end"], dates["end"]])
    reserve, benchmark = config["reserve_etf"], config["benchmark"]
    universe = [*config["universe"], reserve]
    if (not data_start < start < split < end or not isinstance(lag, int) or lag < 1
            or not 0 <= friction < 1 or min(cost, slippage) < 0
            or len(set(universe)) != len(universe) or len(universe) < 2):
        raise ValueError("Invalid date, lag, friction or universe configuration")
    robustness = config["robustness"]
    trials = {model: "default"}
    for alpha in robustness["alpha"]:
        trials.setdefault(replace(model, alpha=alpha), f"alpha={alpha}")
    for band in robustness["return_band_fraction"]:
        trials.setdefault(replace(model, return_band_fraction=band), f"return_band_fraction={band}")
    exact_trial = bool(robustness["include_exact_cvar"])
    for spec in trials:
        if (not 0 < spec.alpha < 1 or spec.lookback_sessions < 2
                or spec.annual_excess_floor <= 0 or spec.return_band_fraction <= 0
                or not 0 < spec.initial_band_points < spec.candidate_directions
                or not 0 < spec.proposals <= 2 * spec.candidate_directions - spec.initial_band_points
                or spec.seed < 0):
            raise ValueError("Invalid CVaR model configuration")

    symbols = list(dict.fromkeys([*universe, benchmark]))
    bars, fetched_at = load_bars(symbols, data_start, end)
    overnight, intraday, close_returns = market_moves(bars)
    risk_free = close_returns[reserve]
    open_moves = overnight.loc[start:end, universe]
    session_moves = intraday.loc[start:end, universe]
    signal_returns = close_returns[universe]
    is_returns = signal_returns.loc[:split]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    for spec, label in trials.items():
        targets, _ = make_targets(is_returns, start, lag, spec)
        daily = simulate(open_moves.loc[:split], session_moves.loc[:split], targets, friction)
        if spec == model:
            is_default = daily
        print(f"{label}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}", flush=True)
    if exact_trial:
        targets, _ = make_targets(is_returns, start, lag, model, exact=True)
        daily = simulate(open_moves.loc[:split], session_moves.loc[:split], targets, friction)
        print(f"exact_cvar_no_upper_band: {json.dumps(metrics(daily, risk_free), allow_nan=False)}", flush=True)

    targets, diagnostics = make_targets(signal_returns, start, lag, model)
    official = simulate(open_moves, session_moves, targets, friction)
    pd.testing.assert_frame_equal(official.loc[:split], is_default, check_exact=True)
    passive = simulate(overnight.loc[start:end, [benchmark]], intraday.loc[start:end, [benchmark]],
                       {next(iter(targets)): np.ones(1)}, friction)
    periods = {"is": official.loc[:split], "oos": official.loc[official.index > split], "full": official}
    results = {period: metrics(daily, risk_free) for period, daily in periods.items()}
    if min(results[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("Both official periods must contain simulated fills")
    benchmark_metrics = metrics(passive, risk_free)
    print(f"OPTIMIZER_COUNTS: {json.dumps(diagnostics)}")
    print("LOOK_AHEAD_CHECK: close-only trailing windows; lagged open sizing; ex-date actions at open; "
          "split-adjusted ratios; truncated default IS re-run matches; variants end at IS cutoff")
    print(f"PARAM_COMBOS_TRIED: {len(trials) + int(exact_trial)}")
    for period, summary in results.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    print(f"BENCHMARK ({benchmark} buy and hold): {json.dumps(benchmark_metrics, allow_nan=False)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat()},
        **results,
        "benchmark": benchmark_metrics,
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    with threadpool_limits(limits=1):
        main()

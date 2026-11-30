"""Cross-asset allocation from the mixed-CARA dollar equilibrium.

Liang, Xia and Yuan (2023), Section 5 and Remark 5.2:
https://arxiv.org/abs/2311.06745
https://arxiv.org/html/2311.06745#S5
https://pubsonline.informs.org/doi/suppl/10.1287/moor.2023.0345/suppl_file/moor.2023.0345.sm1.pdf
https://pubsonline.informs.org/doi/suppl/10.1287/moor.2023.0345
https://fy-yuan.github.io/publications/
https://fy-yuan.github.io/assets/Nonlinear_slides.pdf

Research references. The implementation was written independently.
Riskfolio-Lib (BSD-3-Clause), drawdown tail aggregation:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
skfolio (BSD-3-Clause), drawdown constraints and walk-forward evaluation:
https://skfolio.org/auto_examples/mean_risk/plot_4_mean_variance_cdar.html
https://skfolio.org/auto_examples/online_learning/plot_3_online_portfolio_optimization_evaluation.html
https://github.com/skfolio/skfolio
https://pypi.org/project/skfolio/
QuantConnect, monthly rolling optimization notebook:
https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
STRATEGY = "684_dynamic_portfolio_selection_for_nonlinea"
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted Open and Close (auto_adjust=False) with "
    "explicit ex-date dividend and capital-gain reinvestment at the open"
)


@dataclass(frozen=True)
class Settings:
    universe: list[str]
    bill_etf: str
    data_start: str
    start: str
    is_end: str
    end: str
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    lookback_sessions: int
    horizon_sessions: int
    drift_shrinkage: float
    covariance_shrinkage: float
    risk_aversion_low: float
    risk_aversion_high: float
    drawdown_tail_fraction: float
    drawdown_scale: float
    high_weight_floor: float
    risky_weight_cap: float
    robust_lookbacks: list[int]
    robust_horizons: list[int]
    robust_fixed_high_weight: float
    robust_cost_multiplier: float

    @property
    def fill_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self):
        if (len(set(self.universe)) != len(self.universe) or len(self.universe) < 3
                or self.bill_etf not in self.universe):
            raise ValueError("The ETF universe must be unique and include the bill proxy")
        data_start, start, is_end, end = map(pd.Timestamp, (self.data_start, self.start, self.is_end, self.end))
        if not data_start < start <= is_end < end:
            raise ValueError("Expected data_start < start <= is_end < end")
        if self.signal_lag_sessions < 1 or self.lookback_sessions < 2 or self.horizon_sessions < 1:
            raise ValueError("A positive lag and horizon and at least two lookback sessions are required")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.fill_rate < 1):
            raise ValueError("Execution costs must give a rate between zero and one")
        if not (0 <= self.drift_shrinkage <= 1 and 0 <= self.covariance_shrinkage <= 1
                and 0 < self.risky_weight_cap <= 1):
            raise ValueError("Invalid moment shrinkage or risky asset cap")
        if not (0 < self.risk_aversion_low < self.risk_aversion_high
                and 0 < self.high_weight_floor < 0.5 and 0 < self.robust_fixed_high_weight < 1
                and 0 < self.drawdown_tail_fraction <= 1 and self.drawdown_scale > 0):
            raise ValueError("Invalid utility or drawdown parameters")


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    overnight: np.ndarray
    intraday: np.ndarray
    close_returns: np.ndarray
    bill_index: int


def download_panel(cfg):
    end_exclusive = (pd.Timestamp(cfg.end) + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=CACHE) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        history = yf.download(
            cfg.universe, start=cfg.data_start, end=end_exclusive, interval="1d",
            auto_adjust=False, repair=False, actions=True, keepna=True,
            group_by="column", threads=False, progress=False, timeout=15,
        )
    if history is None or history.empty:
        raise RuntimeError("Yahoo Finance returned no daily bars")

    def field(name):
        return history[name].reindex(columns=cfg.universe).to_numpy(dtype=float)

    distributions = field("Dividends")
    if "Capital Gains" in history.columns.get_level_values(0):
        gains = history["Capital Gains"].reindex(columns=cfg.universe, fill_value=0.0)
        distributions = distributions + gains.to_numpy(dtype=float)
    panel = np.stack([field("Open"), field("Close"), distributions])
    return history.index.to_numpy(dtype="datetime64[D]"), panel


def validate_panel(dates, panel, cfg):
    index = pd.DatetimeIndex(dates, name="date")
    start, end = pd.Timestamp(cfg.data_start), pd.Timestamp(cfg.end)
    if (index.empty or index.hasnans or not index.is_unique or not index.is_monotonic_increasing
            or panel.shape != (3, len(index), len(cfg.universe))
            or not start <= index[0] <= start + pd.Timedelta(days=5)
            or not end - pd.Timedelta(days=5) <= index[-1] <= end):
        raise ValueError("Yahoo panel does not cover the requested dates and symbols")
    invalid = (~np.isfinite(panel)).any(axis=0) | (panel[:2] <= 0).any(axis=0) | (panel[2] < 0)
    if invalid.any():
        row, column = np.argwhere(invalid)[0]
        raise ValueError(f"Invalid Yahoo bar for {cfg.universe[column]} on {index[row].date()}")
    return index


def load_market(cfg):
    CACHE.mkdir(exist_ok=True)
    key = sha256(repr((cfg.universe, cfg.data_start, cfg.end)).encode()).hexdigest()[:16]
    path = CACHE / f"yf_daily_distributions_v1_{key}.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as saved:
            dates, panel = saved["dates"], saved["panel"]
            fetched_at = saved["fetched_at"].item()
        index = validate_panel(dates, panel, cfg)
    else:
        dates, panel = download_panel(cfg)
        index = validate_panel(dates, panel, cfg)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with TemporaryDirectory(dir=CACHE) as batch:
            staged = Path(batch) / path.name
            np.savez_compressed(staged, dates=dates, panel=panel, fetched_at=fetched_at)
            staged.replace(path)

    opens, closes, distributions = panel
    overnight = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday = closes[1:] / opens[1:]
    return Market(
        index[1:], overnight, intraday, overnight * intraday - 1, cfg.universe.index(cfg.bill_etf)
    ), fetched_at


def stress_probability(risky_returns, cfg):
    reference = np.r_[1.0, np.cumprod(1 + risky_returns.mean(axis=1))]
    drawdowns = 1 - reference[1:] / np.maximum.accumulate(reference)[1:]
    tail_size = int(np.ceil(len(drawdowns) * cfg.drawdown_tail_fraction))
    tail_start = len(drawdowns) - tail_size
    tail_depth = np.partition(drawdowns, tail_start)[tail_start:].mean()
    return cfg.high_weight_floor + (1 - 2 * cfg.high_weight_floor) * (
        tail_depth / (tail_depth + cfg.drawdown_scale)
    )


def initial_risk_tolerance(squared_sharpe, high_weight, cfg):
    """Evaluate G at the time-to-go variance implied by paper equation (5.2)."""
    aversion = np.array([cfg.risk_aversion_low, cfg.risk_aversion_high])
    aversion_squared = aversion**2
    mixture = np.array([1 - high_weight, high_weight])
    log_mixture = np.log(mixture)

    def tolerance(variance):
        if variance <= 0:
            return (mixture @ aversion) / (mixture @ aversion_squared)
        # The normal moment of the exponential utility gives a scalar root for H.
        offsets = log_mixture + 0.5 * variance * aversion_squared

        def log_moment(shift):
            return np.logaddexp.reduce(offsets + aversion * shift)

        shift = brentq(
            log_moment, -0.5 * variance * aversion[1], -0.5 * variance * aversion[0], xtol=1e-14,
        )
        tilted_mixture = np.exp(offsets + aversion * shift)
        return (tilted_mixture @ aversion) / (tilted_mixture @ aversion_squared)

    def variance_rate(_, state):
        return [squared_sharpe * tolerance(state[0])**2]

    horizon = cfg.horizon_sessions / SESSIONS_PER_YEAR
    solution = solve_ivp(variance_rate, (0, horizon), [0.0], rtol=1e-7, atol=1e-11)
    if not solution.success:
        raise RuntimeError(f"CARA variance integration failed: {solution.message}")
    return tolerance(solution.y[0, -1])


def project_risky_weights(covariance, drift, tolerance, weight_cap):
    """Project the theoretical demand in covariance distance onto feasible weights."""
    linear_term = tolerance * drift

    def objective(weights):
        marginal_risk = covariance @ weights
        value = 0.5 * weights @ marginal_risk - weights @ linear_term
        return 100 * value, 100 * (marginal_risk - linear_term)

    result = minimize(
        objective, np.zeros_like(drift), method="SLSQP", jac=True,
        bounds=[(0, weight_cap)] * len(drift),
        constraints=[{
            "type": "ineq", "fun": lambda w: 1 - w.sum(), "jac": lambda w: -np.ones_like(w),
        }],
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Long-only projection failed: {result.message}")
    weights = np.clip(result.x, 0, weight_cap)
    weights[weights < 1e-10] = 0
    return weights / max(1.0, weights.sum())


def target_weights(window, cfg, bill_index, fixed_high_weight):
    risky_mask = np.arange(window.shape[1]) != bill_index
    risky_returns = window[:, risky_mask]
    excess_returns = risky_returns - window[:, [bill_index]]
    drift = excess_returns.mean(axis=0) * SESSIONS_PER_YEAR * (1 - cfg.drift_shrinkage)
    sample_covariance = np.cov(excess_returns, rowvar=False, ddof=1) * SESSIONS_PER_YEAR
    shrinkage = cfg.covariance_shrinkage
    covariance = (1 - shrinkage) * sample_covariance
    covariance += np.diag(shrinkage * sample_covariance.diagonal() + 1e-8)
    squared_sharpe = max(0.0, drift @ np.linalg.solve(covariance, drift))
    high_weight = stress_probability(risky_returns, cfg) if fixed_high_weight is None else fixed_high_weight
    tolerance = initial_risk_tolerance(squared_sharpe, high_weight, cfg)
    weights = np.zeros(window.shape[1])
    weights[risky_mask] = project_risky_weights(covariance, drift, tolerance, cfg.risky_weight_cap)
    weights[bill_index] = max(0.0, 1 - weights.sum())
    return weights


def execute_open(open_positions, cash, weights, fill_rate):
    """Size dollar trades from the opening marks and leave enough cash for fees."""
    opening_value = open_positions.sum() + cash
    current_weights = open_positions / opening_value

    def budget_residual(allocation_fraction):
        turnover = np.abs(weights * allocation_fraction - current_weights).sum()
        return allocation_fraction + fill_rate * turnover - (1 - 1e-12)

    fraction = brentq(budget_residual, 0, 1, xtol=1e-14)
    filled_positions = opening_value * fraction * weights
    changes = filled_positions - open_positions
    sells = np.maximum(-changes, 0).sum()
    buys = np.maximum(changes, 0).sum()
    cash_after = cash + sells * (1 - fill_rate) - buys * (1 + fill_rate)
    if not cash_after >= 0:
        raise RuntimeError("Opening rebalance exceeded available cash")
    trades = np.count_nonzero(np.abs(changes) > opening_value * 1e-10)
    return filled_positions, cash_after, (buys + sells) / opening_value, trades


def backtest(market, cfg, end, *, equal_weight=False, fixed_high_weight=None):
    dates = market.dates
    start_idx = dates.searchsorted(pd.Timestamp(cfg.start))
    stop_idx = dates.searchsorted(pd.Timestamp(end), side="right")
    first_signal_idx = start_idx - cfg.signal_lag_sessions
    if first_signal_idx + 1 < cfg.lookback_sessions or stop_idx - start_idx < 2:
        raise ValueError("Insufficient observations for warmup or evaluation window")

    asset_count = len(cfg.universe)
    positions = np.zeros(asset_count)
    equal_weights = np.full(asset_count, 1 / asset_count)
    cash = previous_value = 1.0
    records = []
    months = dates.to_period("M")
    for idx in range(start_idx, stop_idx):
        open_positions = positions * market.overnight[idx]
        turnover = trades = 0
        if idx == start_idx or months[idx] != months[idx - 1]:
            signal_end = idx - cfg.signal_lag_sessions + 1
            window = market.close_returns[signal_end - cfg.lookback_sessions:signal_end]
            weights = equal_weights if equal_weight else target_weights(
                window, cfg, market.bill_index, fixed_high_weight,
            )
            open_positions, cash, turnover, trades = execute_open(open_positions, cash, weights, cfg.fill_rate)
        positions = open_positions * market.intraday[idx]
        value = positions.sum() + cash
        records.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    daily_results = pd.DataFrame(
        records, index=dates[start_idx:stop_idx], columns=["return", "turnover", "trades"],
    )
    daily_results["bill_return"] = market.close_returns[start_idx:stop_idx, market.bill_index]
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all():
        raise ValueError("Insufficient finite daily returns for performance metrics")
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)

    def sharpe(series):
        vol = series.std(ddof=1)
        return float(series.mean() / vol * annualizer) if vol > 0 else 0.0

    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * annualizer),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - daily_results["bill_return"].to_numpy()),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, is_end):
    in_sample = daily_results.index <= pd.Timestamp(is_end)
    return {
        "is": metrics(daily_results.loc[in_sample]),
        "oos": metrics(daily_results.loc[~in_sample]),
        "full": metrics(daily_results),
    }


def run_robustness(market, cfg, default_is):
    print("ROBUSTNESS (IS only)")
    print(f"  default {json.dumps(default_is, allow_nan=False)}")
    cases = [
        (f"lookback_{size}", replace(cfg, lookback_sessions=size), None)
        for size in cfg.robust_lookbacks if size != cfg.lookback_sessions
    ]
    cases += [
        (f"horizon_{size}", replace(cfg, horizon_sessions=size), None)
        for size in cfg.robust_horizons if size != cfg.horizon_sessions
    ]
    cases.append((f"fixed_high_weight_{cfg.robust_fixed_high_weight:g}", cfg, cfg.robust_fixed_high_weight))
    higher_cost = replace(
        cfg, cost_bps=cfg.cost_bps * cfg.robust_cost_multiplier,
        slippage_bps=cfg.slippage_bps * cfg.robust_cost_multiplier,
    )
    if higher_cost.fill_rate != cfg.fill_rate:
        cases.append((f"cost_and_slippage_{cfg.robust_cost_multiplier:g}x", higher_cost, None))
    trial_count = 0
    for name, case, fixed_high_weight in cases:
        case.validate()
        stats = metrics(backtest(market, case, cfg.is_end, fixed_high_weight=fixed_high_weight))
        print(f"  {name} {json.dumps(stats, allow_nan=False)}")
        trial_count += 1
    return trial_count


def main():
    signal.alarm(14 * 60)
    with (ROOT / "config.yaml").open(encoding="utf-8") as config_file:
        cfg = Settings(**yaml.safe_load(config_file))
    cfg.validate()
    market, fetched_at = load_market(cfg)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    official = backtest(market, cfg, cfg.end)
    official_metrics = period_metrics(official, cfg.is_end)
    if official_metrics["full"]["n_trades"] == 0:
        raise RuntimeError("Official backtest recorded no trades")
    benchmark = period_metrics(backtest(market, cfg, cfg.end, equal_weight=True), cfg.is_end)
    for label, periods in (("", official_metrics), ("BENCHMARK_", benchmark)):
        for period, values in periods.items():
            print(f"{label}{period.upper()}: {json.dumps(values, allow_nan=False)}")

    trial_count = 1 + run_robustness(market, cfg, official_metrics["is"])
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测 · 待审")
    output = {
        "strategy": STRATEGY,
        "data_range": {
            "start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat(),
        },
        **official_metrics,
        "benchmark": benchmark["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(output, allow_nan=False)}")
    signal.alarm(0)


if __name__ == "__main__":
    main()

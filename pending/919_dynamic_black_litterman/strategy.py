"""Discrete multi-horizon Dynamic Black-Litterman research.

Dynamic Black-Litterman, Anas Abdelhakmi and Andrew Lim (2024 preprint).
arXiv non-exclusive distribution license, research reference only
https://arxiv.org/abs/2404.18822
https://arxiv.org/pdf/2404.18822
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html
Journal and supplement (INFORMS copyright, archive reuse license unavailable)
https://pubsonline.informs.org/doi/10.1287/opre.2024.1010
https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010
https://pubsonline.informs.org/doi/suppl/10.1287/opre.2024.1010/suppl_file/opre.2024.1010.cd.zip

PyPortfolioOpt (MIT), equilibrium prior and linear Gaussian update reference
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/cookbook/4-Black-Litterman-Allocation.ipynb
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
alphamodel (Apache-2.0), time-varying views and rolling allocation reference
https://github.com/roprisor/alphamodel
https://raw.githubusercontent.com/roprisor/alphamodel/master/alphamodel/ss_bl_hmm.py
https://raw.githubusercontent.com/roprisor/alphamodel/master/examples/bl/bl_frontier_hmm_mps_spy.py
https://github.com/roprisor/alphamodel/blob/master/LICENSE
Independent implementation and market-data download.
Data source: https://finance.yahoo.com/ via yfinance, daily ETF bars and corporate actions.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10
REQUIRED_FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


# --- DATA FETCH (network) ---
def yahoo_cache_path(tickers, start, end):
    request = ["yfinance-daily-unadjusted-actions", tickers, str(start), str(end)]
    key = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:16]
    return Path("data_cache") / f"yahoo_daily_{key}.csv"


def download_yahoo(tickers, start, end, cache_dir):
    from curl_cffi import Session
    import yfinance as yf

    class FinanceSession(Session):
        def request(self, method, url, **kwargs):
            allowed = ("https://query1.finance.yahoo.com/", "https://query2.finance.yahoo.com/")
            if not url.startswith(allowed):
                # The public chart endpoint can work without the library's cookie bootstrap.
                raise ConnectionError("Only Yahoo Finance chart hosts are enabled")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    with TemporaryDirectory(dir=cache_dir, prefix="yf_") as runtime_dir:
        yf.set_tz_cache_location(runtime_dir)
        with FinanceSession(impersonate="chrome") as session:
            return yf.download(
                tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=False, actions=True, keepna=True, repair=False,
                ignore_tz=True, threads=False, progress=False, timeout=7, session=session,
            )


def load_bars(tickers, start, end):
    path = yahoo_cache_path(tickers, start, end)
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        bars = download_yahoo(tickers, start, end, path.parent)
        validate_bars(bars, tickers, start, end)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Persist the yfinance table before any column selection or price adjustment.
        raw_csv = bars.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                stream.write(raw_csv)
                stream.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)

    with path.open("rb") as stream:
        prefix = b"# fetched_at="
        header = stream.readline()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        fetched_at = header[len(prefix):].strip().decode("ascii")
        datetime.fromisoformat(fetched_at)
        bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return bars, fetched_at
# --- END DATA FETCH ---


def validate_bars(bars, tickers, start, end):
    dates = bars.index
    if (bars.empty or not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates
            or not dates.is_monotonic_increasing):
        raise ValueError("Yahoo Finance returned missing, unordered or duplicate daily bars")
    if not (start <= dates[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("Yahoo Finance bars do not cover the requested dates")
    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, tickers])
    values = bars.reindex(columns=required).to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Yahoo Finance bars have missing prices or corporate actions")
    prices = values[:, :2 * len(tickers)]
    if (prices <= 0).any() or (values[:, 2 * len(tickers):] < 0).any():
        raise ValueError("Yahoo Finance bars have invalid prices or corporate actions")


def market_arrays(bars, tickers):
    opens = bars["Open"][tickers].to_numpy(dtype=float)
    closes = bars["Close"][tickers].to_numpy(dtype=float)
    distributions = (bars["Dividends"][tickers] + bars["Capital Gains"][tickers]).to_numpy(dtype=float)
    return opens, closes, distributions


def relative_log_index(closes, distributions):
    # A distribution enters the signal on its ex-date close. The last column is BIL.
    log_returns = np.log((closes[1:] + distributions[1:]) / closes[:-1])
    relative_returns = log_returns[:, :-1] - log_returns[:, -1:]
    return np.vstack([np.zeros(closes.shape[1] - 1), np.cumsum(relative_returns, axis=0)])


@dataclass(frozen=True)
class View:
    horizon: int
    lookback: int
    exposures: np.ndarray


def configured_views(specs, universe):
    views = []
    for spec in specs:
        exposures = np.zeros((len(spec["exposures"]), len(universe)))
        for row, coefficients in enumerate(spec["exposures"]):
            for ticker, coefficient in coefficients.items():
                exposures[row, universe.index(ticker)] = coefficient
        if np.linalg.matrix_rank(exposures) != len(exposures):
            raise ValueError("Rows within each view horizon must be linearly independent")
        horizon, lookback = spec["horizon_sessions"], spec["lookback_sessions"]
        if min(horizon, lookback) <= 0:
            raise ValueError("View horizons and lookbacks must be positive")
        views.append(View(horizon, lookback, exposures))
    if not views:
        raise ValueError("Configure at least one view horizon")
    return views


def equilibrium(log_index, row, policy, model):
    window = model["covariance_lookback_sessions"]
    if row < window:
        raise ValueError("Insufficient warmup for the covariance window")
    returns = np.diff(log_index[row - window:row + 1], axis=0)
    sample_covariance = np.cov(returns, rowvar=False, ddof=1)
    diagonal = np.diag(np.diag(sample_covariance))
    shrinkage = model["covariance_shrinkage"]
    covariance = (1.0 - shrinkage) * sample_covariance + shrinkage * diagonal
    log_drift = model["risk_aversion"] * (covariance @ policy) - 0.5 * np.diag(covariance)
    return log_drift, covariance


def posterior_moments(log_index, signal_row, policy, model, views, update_path):
    drift, covariance = equilibrium(log_index, signal_row, policy, model)
    forecast_days = model["allocation_horizon_sessions"]
    gap = model["momentum_gap_sessions"]
    first_issue = max(model["covariance_lookback_sessions"], gap + max(v.lookback for v in views))
    if signal_row < first_issue:
        raise ValueError("Insufficient warmup for the first view")

    rows, times, residuals, noise_blocks = [], [], [], []
    for view in views:
        # Issue on a fixed session schedule, including intervening months without a fill.
        elapsed = (signal_row - first_issue) % view.horizon
        issued = signal_row - elapsed
        remaining = view.horizon - elapsed
        exposures = view.exposures
        issue_drift, issue_covariance = equilibrium(log_index, issued, policy, model)
        view_variance = view.horizon * (exposures @ issue_covariance @ exposures.T)
        momentum = log_index[issued - gap] - log_index[issued - gap - view.lookback]
        tilt = model["momentum_scale"] * (view.horizon / view.lookback) * (exposures @ momentum)
        forecast = view.horizon * (exposures @ issue_drift) + tilt
        progress = log_index[signal_row] - log_index[issued] if update_path else elapsed * drift

        rows.append(exposures)
        times.extend([remaining] * len(exposures))
        residuals.append(forecast - exposures @ (progress + remaining * drift))
        noise_blocks.append(model["view_noise"] * view_variance)

    exposures = np.vstack(rows)
    remaining = np.array(times)
    exposure_covariance = covariance @ exposures.T
    # Independent Gaussian increments share only the overlapping sessions.
    view_covariance = (exposures @ exposure_covariance) * np.minimum.outer(remaining, remaining)
    offset = 0
    for noise in noise_blocks:
        block = slice(offset, offset + len(noise))
        view_covariance[block, block] += noise
        offset += len(noise)
    cross_covariance = exposure_covariance * np.minimum(forecast_days, remaining)
    solved = np.linalg.solve(view_covariance, np.column_stack([np.concatenate(residuals),
                                                              cross_covariance.T]))
    conditional_log_mean = forecast_days * drift + cross_covariance @ solved[:, 0]
    conditional_log_cov = forecast_days * covariance - cross_covariance @ solved[:, 1:]
    conditional_log_cov = (conditional_log_cov + conditional_log_cov.T) / 2
    gross_mean = np.exp(conditional_log_mean + np.diag(conditional_log_cov) / 2)
    simple_cov = np.outer(gross_mean, gross_mean) * np.expm1(conditional_log_cov)
    return gross_mean - 1, simple_cov


def allocate(mean, covariance, policy, model):
    penalty = model["risk_aversion"] * covariance
    cap = model["max_risky_weight"]

    def objective(weights):
        gradient = penalty @ weights
        return float(0.5 * weights @ gradient - mean @ weights), gradient - mean

    solution = minimize(
        objective, np.minimum(policy, cap), jac=True, method="SLSQP",
        bounds=[(0.0, cap)] * len(policy),
        constraints=({"type": "ineq", "fun": lambda w: 1.0 - w.sum(),
                      "jac": lambda w: -np.ones_like(w)},),
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not solution.success or solution.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Allocation optimizer failed: {solution.message}")
    weights = np.clip(solution.x, 0.0, cap)
    weights /= max(1.0, weights.sum())
    return np.r_[weights, max(0.0, 1.0 - weights.sum())]


def fill_at_open(positions, cash, quotes, weights, commission, slippage):
    open_value = cash + positions @ quotes
    proposed = (weights * open_value) / quotes - positions
    proposed[np.abs(proposed * quotes) <= TRADE_TOLERANCE * open_value] = 0.0
    sales = np.minimum(proposed, 0.0)
    cash += (-sales @ quotes) * (1.0 - slippage) * (1.0 - commission)

    buys = np.maximum(proposed, 0.0)
    buy_cash = (buys @ quotes) * (1.0 + slippage) * (1.0 + commission)
    if buy_cash > cash:
        buys *= cash / buy_cash
        buy_cash = (buys @ quotes) * (1.0 + slippage) * (1.0 + commission)
    cash -= buy_cash
    changed = sales + buys
    positions = positions + changed
    if cash < -1e-12 * open_value or (positions < 0.0).any():
        raise RuntimeError("Opening fill exceeded available cash or positions")
    turnover = (np.abs(changed) @ quotes) / open_value
    return positions, max(0.0, cash), turnover, np.count_nonzero(changed)


def simulate(dates, market, start, end, execution, target_at):
    opens, closes, distributions = market
    lag = execution["signal_lag_sessions"]
    commission = execution["cost_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    if lag < 1 or not (0 <= commission < 1 and 0 <= slippage < 1):
        raise ValueError("Invalid signal lag, commission or slippage")
    first = dates.searchsorted(start)
    stop = dates.searchsorted(end, side="right")
    if first < lag or stop - first < 2:
        raise ValueError("Sample lacks a preceding signal or enough trading sessions")
    positions = np.zeros(opens.shape[1])
    cash = prior_value = 1.0
    daily_results = []
    last_month = None
    for row in range(first, stop):
        month = dates[row].to_period("M")
        # Opening on the ex-date is too late to acquire that day's distribution.
        prior_positions = positions
        turnover, trades = 0.0, 0
        if month != last_month:
            signal_row = row - lag
            if dates[signal_row] >= dates[row]:
                raise RuntimeError("Signal must precede the fill")
            weights = target_at(signal_row)
            positions, cash, turnover, trades = fill_at_open(positions, cash, opens[row], weights,
                                                            commission, slippage)
            last_month = month
        cash += prior_positions @ distributions[row]
        close_value = cash + positions @ closes[row]
        if not np.isfinite(close_value) or close_value <= 0.0:
            raise RuntimeError("Invalid portfolio value")
        bil_return = (closes[row, -1] / opens[row, -1] - 1.0 if row == first else
                      (closes[row, -1] + distributions[row, -1]) / closes[row - 1, -1] - 1.0)
        daily_results.append((close_value / prior_value - 1.0, bil_return, turnover, trades))
        prior_value = close_value
    return pd.DataFrame(daily_results, index=dates[first:stop],
                        columns=["return", "bil_return", "turnover", "n_trades"])


def sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / deviation) if deviation else None


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Performance requires at least two daily returns")
    values = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - daily_results["bil_return"].to_numpy()),
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1.0)),
        "total_return": float(values[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    tickers = [*universe, config["risk_free_proxy"]]
    policy = np.array([config["policy_weights"][ticker] for ticker in universe])
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    warmup, start, split, end = (dates[key] for key in ("warmup_start", "start", "is_end", "end"))
    execution, model = config["execution"], config["model"]
    robustness = config["robustness"]
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Use distinct ETF tickers including the risk-free proxy")
    if (policy < 0).any() or not np.isclose(policy.sum(), 1.0):
        raise ValueError("Policy weights must be nonnegative and sum to one")
    if not warmup < start < split < end:
        raise ValueError("Invalid sample dates")
    if model["momentum_gap_sessions"] < 0:
        raise ValueError("The momentum window must end on or before the view issue date")
    views = configured_views(model["views"], universe)

    bars, fetched_at = load_bars(tickers, warmup, end)
    validate_bars(bars, tickers, warmup, end)
    market = market_arrays(bars, tickers)
    sessions = bars.index
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC via yfinance, ex-date dividend and "
          "capital-gain distributions added to close total returns and credited to cash at close")

    def run(until, parameters, fees, update_path=True):
        cutoff = sessions.searchsorted(until, side="right")
        period_market = tuple(values[:cutoff] for values in market)
        log_index = relative_log_index(period_market[1], period_market[2])

        def target_at(row):
            mean, covariance = posterior_moments(log_index[:row + 1], row, policy,
                                                parameters, views, update_path)
            return allocate(mean, covariance, policy, parameters)

        return simulate(sessions[:cutoff], period_market, start, until, fees, target_at)

    default_is = run(split, model, execution)
    print("ROBUSTNESS: in-sample only; defaults fixed in config.yaml")
    print("ROBUSTNESS_DEFAULT: " + json.dumps(metrics(default_is), allow_nan=False))
    trials = 1
    for key in ("view_noise", "momentum_scale"):
        for value in robustness[key]:
            outcome = run(split, {**model, key: value}, execution)
            print(f"ROBUSTNESS_{key}={value}: " + json.dumps(metrics(outcome), allow_nan=False))
            trials += 1
    cost_multiplier = robustness["cost_multiplier"]
    higher_costs = {**execution, "cost_bps": execution["cost_bps"] * cost_multiplier,
                    "slippage_bps": execution["slippage_bps"] * cost_multiplier}
    for label, fees, use_progress in (("without_path_update", execution, False),
                                      (f"cost_multiplier={cost_multiplier}", higher_costs, True)):
        outcome = run(split, model, fees, update_path=use_progress)
        print(f"ROBUSTNESS_{label}: " + json.dumps(metrics(outcome), allow_nan=False))
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")

    official = run(end, model, execution)
    pd.testing.assert_frame_equal(official.loc[:split], default_is, check_exact=True)
    benchmark = simulate(sessions, market, start, end, execution, lambda row: np.r_[policy, 0.0])
    results = {
        "strategy": config["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        "is": metrics(default_is),
        "oos": metrics(official.loc[official.index > split]),
        "full": metrics(official),
        "benchmark": metrics(benchmark),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos", "benchmark")) <= 0:
        raise RuntimeError("Expected simulated fills in both periods and the benchmark")
    print("LOOK_AHEAD_CHECK: completed closes only; opening quotes size fills; ex-date cash "
          "arrives after the opening fill; split-normalized units; isolated IS prefix identical")
    print("已回测 | 确有交易 | 待审查")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: " + json.dumps(results[period], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

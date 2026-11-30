"""Monthly robust equilibrium approximation for cross-asset ETFs.

Robust Equilibrium Strategy for Mean-Variance Portfolio Selection (2023)
Mengge Li, Shuaijie Qian, Chao Zhou
https://arxiv.org/abs/2305.07166 (arXiv non-exclusive distribution license)
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Research references, independently implemented:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb (BSD-3-Clause)
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py (BSD-3-Clause)
https://pypi.org/project/riskfolio-lib/ (BSD-3-Clause)
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt (BSD-3-Clause)
https://www.quantconnect.com/docs/v2/writing-algorithms/historical-data/history-requests
(public documentation, example license not established, search comparison only)

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance ETF bars and actions.
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt (Apache-2.0)
https://github.com/lexiforest/curl_cffi/blob/main/LICENSE (MIT)
"""

import json
import signal
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from io import BytesIO
from itertools import product
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.stats import chi2, t


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
class YahooFinanceChart:
    """Transport for yfinance's price history reader using public chart endpoints."""

    PRIMARY = "https://query2.finance.yahoo.com"
    FALLBACK = "https://query1.finance.yahoo.com"

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=12):
        if not url.startswith(self.PRIMARY + "/v8/finance/chart/"):
            raise ValueError(f"Unexpected Yahoo Finance URL: {url}")
        path = url.removeprefix(self.PRIMARY)
        for host in (self.PRIMARY, self.FALLBACK):
            response = self.session.get(host + path, params=params, timeout=timeout)
            if response.status_code == 200:
                return response
        raise RuntimeError(f"Yahoo Finance HTTP {response.status_code} for {path}")

    cache_get = get


def fetch_market(symbols, start, end):
    """Return complete yfinance tables and the newest source timestamp."""
    from curl_cffi import requests
    from yfinance.scrapers.history import PriceHistory

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    prefix = b"# fetched_at="
    raw = {}
    timestamps = []
    with requests.Session(impersonate="chrome", allow_redirects=False) as session:
        chart = YahooFinanceChart(session)
        for symbol in symbols:
            path = cache / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}_raw_daily.csv"
            if not path.is_file():
                history = PriceHistory(chart, symbol, "America/New_York", session)
                table = history.history(
                    start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=12,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no data for {symbol}")
                timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # yfinance supplies a table. Serialize all its columns before transformation.
                payload = prefix + timestamp.encode("ascii") + b"\n" + table.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    try:
                        temporary.write(payload)
                        temporary.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)

            header, separator, body = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(prefix):
                raise ValueError(f"Missing source timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
            raw[symbol] = pd.read_csv(BytesIO(body), index_col=0)
    return raw, max(timestamps).isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opening_moves: np.ndarray
    intraday_moves: np.ndarray
    distribution_yields: np.ndarray
    relative_returns: np.ndarray
    defensive_returns: np.ndarray


def prepare_market(raw, symbols, start, end):
    dates = None
    opening_moves, intraday_moves, distribution_yields = [], [], []
    for symbol in symbols:
        table = raw[symbol]
        sessions = (
            pd.to_datetime(table.index, utc=True)
            .tz_convert("America/New_York").tz_localize(None).normalize()
        )
        if (len(sessions) < 2 or not sessions.is_monotonic_increasing or not sessions.is_unique
                or sessions.hasnans or not 0 <= (sessions[0].date() - start).days <= 4
                or not 0 <= (end - sessions[-1].date()).days <= 4):
            raise ValueError(f"Incomplete or invalid date coverage for {symbol}")
        if dates is None:
            dates = sessions
        if not dates.equals(sessions):
            raise ValueError(f"ETF date grid differs for {symbol}")

        opens, closes = table["Open"].to_numpy(float), table["Close"].to_numpy(float)
        distributions = table["Dividends"].to_numpy(float)
        if "Capital Gains" in table:
            distributions = distributions + table["Capital Gains"].to_numpy(float)
        if (not np.isfinite(opens).all() or not np.isfinite(closes).all()
                or np.any(opens <= 0) or np.any(closes <= 0)
                or not np.isfinite(distributions).all() or np.any(distributions < 0)):
            raise ValueError(f"Invalid price or distribution for {symbol}")

        # Yahoo prices and distributions are split-normalized. Ratios cancel the units.
        opening_moves.append(np.r_[np.nan, opens[1:] / closes[:-1]])
        intraday_moves.append(closes / opens)
        distribution_yields.append(np.r_[np.nan, distributions[1:] / closes[:-1]])

    overnight = np.column_stack(opening_moves)
    intraday = np.column_stack(intraday_moves)
    payout = np.column_stack(distribution_yields)
    total_gross = overnight * intraday + payout
    defensive_gross = total_gross[:, -1]
    return Market(dates, overnight, intraday, payout,
                  total_gross[:, :-1] / defensive_gross[:, None] - 1.0,
                  defensive_gross - 1.0)


def robust_weights(window, model):
    """Solve the constrained local objective from the log-wealth diffusion case."""
    n_obs, n_assets = window.shape
    sample_vol = window.std(axis=0, ddof=1)
    if not np.isfinite(window).all() or np.any(sample_vol <= 0):
        raise ValueError("A rolling return window contains missing or constant series")

    tail = (1.0 - model["confidence"]) / 2.0
    mean_error = t.ppf(1.0 - tail, n_obs - 1) * sample_vol / np.sqrt(n_obs)
    # Nonnegative exposures make the lower drift corner adverse for every portfolio.
    lower_drift = (window.mean(axis=0) - mean_error) * SESSIONS_PER_YEAR
    if np.all(lower_drift <= 0):
        return np.r_[np.zeros(n_assets), 1.0]

    annual_vol = sample_vol * np.sqrt(SESSIONS_PER_YEAR)
    lower_vol = annual_vol * np.sqrt((n_obs - 1) / chi2.ppf(1.0 - tail, n_obs - 1))
    upper_vol = annual_vol * np.sqrt((n_obs - 1) / chi2.ppf(tail, n_obs - 1))
    correlation = np.corrcoef(window, rowvar=False)
    stress = model["correlation_stress"]
    # Correlation rises toward the all-ones matrix. For long weights the endpoint dominates.
    stressed_correlation = (1.0 - stress) * correlation + stress
    volatility_vertices = np.array(list(product(*zip(lower_vol, upper_vol))))
    # A positive semidefinite quadratic in volatilities attains its box maximum at a vertex.
    scenarios = (stressed_correlation * volatility_vertices[:, :, None]
                 * volatility_vertices[:, None, :])

    # The last optimization variable bounds the variance of every adverse scenario.
    objective = np.r_[-lower_drift, 0.5 + model["risk_aversion"]]

    def constraints(point):
        weights, variance = point[:-1], point[-1]
        return np.r_[1.0 - weights.sum(), variance - (scenarios @ weights) @ weights]

    def constraint_jacobian(point):
        budget_gradient = np.r_[-np.ones(n_assets), 0.0]
        variance_gradients = np.column_stack((-2.0 * (scenarios @ point[:-1]),
                                              np.ones(len(scenarios))))
        return np.vstack((budget_gradient, variance_gradients))

    result = minimize(
        lambda point: objective @ point, np.zeros(n_assets + 1),
        jac=lambda point: objective, method="SLSQP",
        bounds=[(0.0, 1.0)] * n_assets + [(0.0, None)],
        constraints={"type": "ineq", "fun": constraints, "jac": constraint_jacobian},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all() or min(constraints(result.x)) < -1e-8:
        raise RuntimeError(f"Robust allocation failed: {result.message}")
    weights = result.x[:-1].clip(min=0.0)
    weights[weights < 1e-8] = 0.0
    return np.r_[weights, max(0.0, 1.0 - weights.sum())]


def rebalance(open_positions, cash, weights, charge):
    """Fund target positions and their costs with the capital available at the open."""
    available = open_positions.sum() + cash
    weights = weights / weights.sum()
    feasible, upper = 0.0, available
    for _ in range(48):
        # Use the lower bracket so rounding cannot finance an unpaid purchase.
        capital = (feasible + upper) / 2.0
        proposed = capital * weights
        traded = np.abs(proposed - open_positions).sum()
        if proposed.sum() + charge * traded <= available:
            feasible = capital
        else:
            upper = capital

    positions = feasible * weights
    traded = np.abs(positions - open_positions)
    cash_left = available - (positions.sum() + charge * traded.sum())
    if cash_left < 0:
        raise RuntimeError("Rebalance exceeded available capital")
    trade_flags = traded > 1e-10 * available
    return positions, cash_left, traded.sum() / available, trade_flags


def simulate(market, config, end, model=None):
    dates = market.dates
    start_index = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    end_index = dates.searchsorted(pd.Timestamp(end), side="right")
    lag = config["signal_lag_sessions"]
    if start_index < lag or end_index <= start_index:
        raise ValueError("Backtest dates do not allow delayed execution")

    n_assets = market.opening_moves.shape[1]
    positions, cash = np.zeros(n_assets), 1.0
    equal_weights = np.r_[np.full(n_assets - 1, 1.0 / (n_assets - 1)), 0.0]
    charge = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    daily_results = []

    for day in range(start_index, end_index):
        previous_value = cash + positions.sum()
        previous_positions = positions
        positions = previous_positions * market.opening_moves[day]
        turnover, trades, risky_trades = 0.0, 0, 0
        if day == start_index or dates[day].month != dates[day - 1].month:
            weights = equal_weights
            if model is not None:
                last_observed = day - lag
                start_window = last_observed - model["lookback_sessions"] + 1
                if start_window < 1:
                    raise ValueError("Pre-sample history is shorter than the rolling window")
                weights = robust_weights(market.relative_returns[start_window:last_observed + 1], model)
            positions, cash, turnover, flags = rebalance(positions, cash, weights, charge)
            trades, risky_trades = int(flags.sum()), int(flags[:-1].sum())

        positions *= market.intraday_moves[day]
        # Only the previous close's positions qualify. Distributions enter cash after the fill.
        cash += previous_positions @ market.distribution_yields[day]
        daily_return = (cash + positions.sum()) / previous_value - 1.0
        daily_results.append((daily_return, market.defensive_returns[day], turnover, trades, risky_trades))

    return pd.DataFrame(daily_results, index=dates[start_index:end_index],
                        columns=["return", "defensive_return", "turnover", "n_trades", "risky_trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all():
        raise ValueError("A performance period has too few or invalid returns")
    excess = returns - daily_results["defensive_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def summarize(daily_results, in_sample_end):
    in_sample = daily_results.index <= pd.Timestamp(in_sample_end)
    return {
        "is": metrics(daily_results.loc[in_sample]),
        "oos": metrics(daily_results.loc[~in_sample]),
        "full": metrics(daily_results),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    symbols = [*config["universe"], config["defensive_etf"]]
    start, end = config["data_start"], config["end"]
    is_end = config["in_sample_end"]
    model = config["model"]
    robustness = config["robustness"]
    confidences = [model["confidence"], *robustness["confidence_values"]]
    multiplier = robustness["execution_cost_multiplier"]
    if (not 2 <= len(config["universe"]) <= 8 or len(set(symbols)) != len(symbols)
            or any(not (symbol.isascii() and symbol.isalpha() and symbol.isupper()) for symbol in symbols)):
        raise ValueError("Configure distinct uppercase ETF symbols and two to eight risky ETFs")
    if not start < config["backtest_start"] <= is_end < end:
        raise ValueError("Configure chronological warmup, IS, and OOS dates")
    if (config["signal_lag_sessions"] < 1 or model["lookback_sessions"] <= len(symbols)
            or not 0 <= model["correlation_stress"] < 1 or model["risk_aversion"] <= 0
            or len(set(confidences)) != len(confidences) or not all(0 < level < 1 for level in confidences)):
        raise ValueError("Invalid lag or robust model settings")
    costs = config["cost_bps"] + config["slippage_bps"]
    if (config["cost_bps"] < 0 or config["slippage_bps"] < 0 or multiplier <= 1
            or not 0 < costs * multiplier < 10_000):
        raise ValueError("Invalid transaction costs or stress multiplier")

    raw, fetched_at = fetch_market(symbols, start, end)
    market = prepare_market(raw, symbols, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-normalized OHLC and ex-date distributions (auto_adjust=False)")

    print("ROBUSTNESS (IS only)")
    trials = 1
    for confidence in robustness["confidence_values"]:
        variant = {**model, "confidence": confidence}
        print(f"  confidence={confidence:g} {json.dumps(metrics(simulate(market, config, is_end, variant)))}")
        trials += 1
    expensive = {**config, "cost_bps": config["cost_bps"] * multiplier,
                 "slippage_bps": config["slippage_bps"] * multiplier}
    print(f"  execution_cost_multiplier={multiplier:g} "
          f"{json.dumps(metrics(simulate(market, expensive, is_end, model)))}")
    trials += 1

    official = simulate(market, config, end, model)
    benchmark = simulate(market, config, end)
    official_metrics = summarize(official, is_end)
    benchmark_metrics = summarize(benchmark, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official_metrics[period])}")
        print(f"BENCHMARK {period.upper()} (monthly equal weight): {json.dumps(benchmark_metrics[period])}")

    risky_trades = int(official["risky_trades"].sum())
    if not risky_trades:
        raise RuntimeError("The official run contained no risky ETF trades")
    print(f"RISKY_ETF_TRADES: {risky_trades}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: prior-close inputs; open sizing; cash distributions after fills; "
          "split-consistent relatives; IS-only variants")
    print("已回测 · 待审")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **official_metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

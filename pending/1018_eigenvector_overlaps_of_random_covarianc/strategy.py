"""C440 research backtest using subwindow eigenvector overlaps.

Paper: Eigenvector Overlaps of Random Covariance Matrices and their Submatrices
Elie Attal, Romain Allez (2025), https://arxiv.org/abs/2501.08768
Full text: https://arxiv.org/html/2501.08768v1
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt

Research references for spectral clipping and rolling evaluation:
Riskfolio-Lib (BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
Alexarmanto/Finance_Random_Matrix_Theory (no explicit license located)
https://github.com/Alexarmanto/Finance_Random_Matrix_Theory
https://github.com/Alexarmanto/Finance_Random_Matrix_Theory/blob/main/src/rmt_cleaning.py
https://github.com/Alexarmanto/Finance_Random_Matrix_Theory/blob/main/notebooks/04_backtest_results.ipynb
QuantConnect Research index (Apache-2.0), discovery only:
https://github.com/QuantConnect/Research
https://github.com/QuantConnect/Research/blob/master/LICENSE
Quantopian research index (no explicit license located), discovery only:
https://github.com/quantopian/research_public

The model and simulation were implemented independently.
"""

import json
import re
import signal
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---

class YahooChart:
    """Limit yfinance's history transport to anonymous Yahoo Finance chart URLs."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=8):
        base = "https://query2.finance.yahoo.com/v8/finance/chart/"
        if not url.startswith(base):
            raise ValueError(f"Unexpected yfinance URL: {url}")
        for chart_host in ("query2", "query1"):
            chart_url = url.replace("query2", chart_host, 1)
            try:
                response = self.session.get(
                    chart_url, params=params, timeout=timeout, allow_redirects=False,
                )
            except OSError as error:
                failure = str(error)
                continue
            if response.status_code == 200:
                return response
            failure = f"HTTP {response.status_code}"
        raise RuntimeError(f"Yahoo Finance chart failed for {url}: {failure}")

    cache_get = get


def fetch_market(symbols, start, end):
    """Return the unchanged yfinance tables and the most recent fetch time."""
    from yfinance import config as yf_config, set_tz_cache_location
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    set_tz_cache_location(str(cache_dir / "yfinance"))
    yf_config.debug.hide_exceptions = False
    tables, times = {}, []
    with new_session() as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = cache_dir / f"yahoo_daily_{symbol}_{start}_{end}.csv"
            if not path.is_file():
                table = PriceHistory(chart, symbol, "America/New_York", session).history(
                    start=start, end=end, interval="1d", actions=True, auto_adjust=False,
                    back_adjust=False, repair=False, keepna=True, timeout=8,
                )
                if table.empty:
                    raise RuntimeError(f"No Yahoo Finance daily bars for {symbol}")
                now = datetime.now(timezone.utc).isoformat(timespec="seconds")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    try:
                        temporary.write(f"# fetched_at={now}\n".encode("utf-8"))
                        temporary.write(table.to_csv(lineterminator="\n").encode("utf-8"))
                        temporary.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)
            header, csv_bytes = path.read_bytes().split(b"\n", 1)
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Invalid fetch timestamp in {path}")
            times.append(datetime.fromisoformat(header.decode("utf-8").split("=", 1)[1]))
            tables[symbol] = pd.read_csv(BytesIO(csv_bytes), index_col=0)
    return tables, max(times).isoformat()

# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    sessions: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    log_returns: np.ndarray
    dollar_volume: np.ndarray
    risk_free: np.ndarray

    def before(self, date):
        end = self.sessions.searchsorted(date)
        return Market(
            self.sessions[:end], self.opens[:end], self.closes[:end],
            self.distributions[:end], self.log_returns[:end],
            self.dollar_volume[:end], self.risk_free[:end],
        )


def prepare_market(raw, universe, risk_free):
    bars = {}
    for symbol in (*universe, risk_free):
        table = raw[symbol].copy()
        # The daily labels are New York exchange dates, with mixed UTC offsets.
        table.index = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Unexpected Yahoo Finance session labels for {symbol}")
        bars[symbol] = table

    sessions = bars[risk_free].index
    opens, closes, payouts, volumes = [], [], [], []
    for symbol, table in bars.items():
        if not table.index.equals(sessions):
            raise ValueError(f"Daily sessions for {symbol} differ from {risk_free}")
        prices = table[["Open", "Close"]].to_numpy(dtype=float)
        volume = table["Volume"].to_numpy(dtype=float)
        distribution = table["Dividends"].to_numpy(dtype=float)
        if "Capital Gains" in table:
            distribution = distribution + table["Capital Gains"].to_numpy(dtype=float)
        if (
            not np.isfinite(prices).all() or (prices <= 0).any()
            or not np.isfinite(volume).all() or (volume < 0).any()
            or not np.isfinite(distribution).all() or (distribution < 0).any()
        ):
            raise ValueError(f"Invalid daily prices, volume, or distributions for {symbol}")
        opens.append(prices[:, 0])
        closes.append(prices[:, 1])
        payouts.append(distribution)
        volumes.append(volume)

    close = np.column_stack(closes)
    distribution = np.column_stack(payouts)
    gross_moves = np.empty_like(close)
    gross_moves[0] = np.nan
    gross_moves[1:] = (close[1:] + distribution[1:]) / close[:-1]
    return Market(
        sessions, np.column_stack(opens[:-1]), close[:, :-1], distribution[:, :-1],
        np.log(gross_moves[:, :-1]), close[:, :-1] * np.column_stack(volumes[:-1]),
        gross_moves[:, -1] - 1.0,
    )


def correlation_spectrum(returns):
    centered = returns - returns.mean(axis=0)
    scale = centered.std(axis=0, ddof=1)
    if (scale <= 0).any() or not np.isfinite(scale).all():
        raise ValueError("The risk window requires positive finite asset volatility")
    standardized = centered / scale
    samples, assets = returns.shape
    eigenvalues, directions = np.linalg.eigh(standardized.T @ standardized / (samples - 1))
    edge = (1.0 + np.sqrt(assets / (samples - 1))) ** 2
    return eigenvalues, directions, eigenvalues > edge, scale


def cleaned_covariance(window, use_overlap):
    eigenvalues, directions, signal, scale = correlation_spectrum(window)
    plateau = eigenvalues[~signal].mean()
    if not np.isfinite(plateau) or plateau <= 0:
        raise ValueError("Nonpositive Marchenko–Pastur noise level")

    strengths = eigenvalues[signal] - plateau
    main_modes = directions[:, signal]
    if use_overlap and signal.any():
        split = len(window) // 2
        overlaps = []
        for subwindow in (window[:split], window[split:]):
            _, submodes, sub_signal, _ = correlation_spectrum(subwindow)
            projected = submodes[:, sub_signal].T @ main_modes
            overlaps.append(np.sum(projected ** 2, axis=0))
        strengths *= np.clip(np.min(overlaps, axis=0), 0.0, 1.0)

    correlation = plateau * np.eye(len(scale)) + (main_modes * strengths) @ main_modes.T
    restore_scale = scale / np.sqrt(correlation.diagonal())
    return correlation * np.outer(restore_scale, restore_scale)


def minimum_variance(covariance, max_weight):
    scaled = covariance / np.median(covariance.diagonal())
    size = scaled.shape[0]
    total = np.ones(size)
    result = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        total / size, jac=lambda weights: scaled @ weights, method="SLSQP",
        bounds=[(0.0, max_weight)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: total},
        options={"ftol": 1e-11, "maxiter": 300},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-9:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, max_weight)
    return weights / weights.sum()


def monthly_targets(market, start, model, lag, use_overlap=True, equal_weight=False):
    months = market.sessions.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    first = market.sessions.searchsorted(start)
    targets = {}
    for row in signal_rows:
        fill = row + lag
        if fill < first or fill >= len(months):
            continue
        liquidity_start = row + 1 - model["liquidity_lookback"]
        risk_start = row + 1 - model["covariance_lookback"]
        if liquidity_start < 0 or risk_start < 1:
            raise ValueError("Insufficient pre-start sessions for the configured windows")
        median_volume = np.median(market.dollar_volume[liquidity_start:row + 1], axis=0)
        selected = np.argsort(-median_volume, kind="stable")[:model["universe_size"]]
        weights = np.zeros(market.opens.shape[1])
        if equal_weight:
            weights[selected] = 1.0 / len(selected)
        else:
            window = market.log_returns[risk_start:row + 1, selected]
            weights[selected] = minimum_variance(cleaned_covariance(window, use_overlap), model["max_weight"])
        targets[fill] = weights
    return targets


def rebalance(prices, positions, cash, weights, friction):
    old_values = positions * prices
    opening_value = old_values.sum() + cash

    # Solve invested value + two-sided proportional friction = opening value.
    # Keep the lower bracket feasible so roundoff cannot require cash borrowing.
    low, high = 0.0, opening_value
    for _ in range(52):
        invested = (low + high) / 2.0
        desired_values = invested * weights
        traded = np.abs(desired_values - old_values).sum()
        if desired_values.sum() + friction * traded <= opening_value:
            low = invested
        else:
            high = invested

    new_values = low * weights
    changes = np.abs(new_values - old_values)
    traded = changes.sum()
    remaining = opening_value - (new_values.sum() + friction * traded)
    if remaining < 0.0:
        raise RuntimeError("Opening trades exceed available funds")
    n_trades = int(np.count_nonzero(changes > 1e-10 * opening_value))
    return new_values / prices, remaining, traded / opening_value, n_trades


def simulate(market, start, targets, friction):
    first = market.sessions.searchsorted(start)
    if not targets:
        raise ValueError("Evaluation range contains no scheduled fills")
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row in range(first, len(market.sessions)):
        # Shares held before today's open earn the ex-date distribution at today's close.
        distribution = positions @ market.distributions[row]
        turnover = n_trades = 0
        if row in targets:
            positions, cash, turnover, n_trades = rebalance(
                market.opens[row], positions, cash, targets[row], friction,
            )
        cash += distribution
        value = positions @ market.closes[row] + cash
        daily_results.append((value / previous_value - 1.0, turnover, n_trades, market.risk_free[row]))
        previous_value = value
    return pd.DataFrame(
        daily_results, index=market.sessions[first:],
        columns=["return", "turnover", "n_trades", "risk_free"],
    )


def sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / deviation) if deviation > 0 else None


def metrics(daily):
    if len(daily) < 2:
        raise ValueError("A reported period needs at least two sessions")
    returns = daily["return"].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - daily["risk_free"].to_numpy()),
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, split):
    return {
        "is": metrics(daily[daily.index < split]),
        "oos": metrics(daily[daily.index >= split]),
        "full": metrics(daily),
    }


def report(label, summary):
    print(f"{label}: {json.dumps(summary, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    model, execution, robustness = (config[name] for name in ("model", "execution", "robustness"))
    data_start, end = (config[name] for name in ("data_start", "end_exclusive"))
    start, split = (pd.Timestamp(config[name]) for name in ("backtest_start", "oos_start"))
    if not pd.Timestamp(data_start) < start < split < pd.Timestamp(end):
        raise ValueError("Expected ordered data, evaluation, split, and exclusive end dates")

    universe = tuple(sorted(config["universe"]))
    symbols = (*universe, config["risk_free"])
    count = model["universe_size"]
    valid_symbols = all(re.fullmatch(r"[A-Z][A-Z0-9.]{0,11}", item) for item in symbols)
    if len(set(symbols)) != len(symbols) or not valid_symbols:
        raise ValueError("Use distinct US ticker symbols for the universe and risk-free reference")
    if not 2 <= count <= len(universe) or not 1 / count <= model["max_weight"] <= 1:
        raise ValueError("Universe size or maximum weight is infeasible")

    lookback = model["covariance_lookback"]
    alternatives = robustness["covariance_lookbacks"]
    if (
        len(set([lookback, *alternatives])) != 1 + len(alternatives)
        or any(length // 2 <= count for length in [lookback, *alternatives])
        or model["liquidity_lookback"] < 1
    ):
        raise ValueError("Each half-window needs more rows than assets and lookbacks must be distinct")

    lag = execution["signal_lag_sessions"]
    bps = [execution["cost_bps"], execution["slippage_bps"]]
    friction = sum(bps) / 10000.0
    stress = robustness["friction_multiplier"]
    if (
        not isinstance(lag, int) or lag < 1 or not all(value > 0 for value in bps)
        or not 1 < stress or not friction * stress < 1
    ):
        raise ValueError("Use positive costs and slippage, lag of at least one session, and a feasible stress")

    raw, fetched_at = fetch_market(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close and explicit ex-date cash distributions; auto_adjust=False")
    market = prepare_market(raw, universe, config["risk_free"])
    in_sample = market.before(split)

    print("ROBUSTNESS (IS only)")
    is_targets = monthly_targets(in_sample, start, model, lag)
    default_is = simulate(in_sample, start, is_targets, friction)
    report("IS default", metrics(default_is))
    trials = 1
    for length in alternatives:
        nearby = {**model, "covariance_lookback": length}
        targets = monthly_targets(in_sample, start, nearby, lag)
        report(f"IS lookback={length}", metrics(simulate(in_sample, start, targets, friction)))
        trials += 1
    targets = monthly_targets(in_sample, start, model, lag, use_overlap=False)
    report("IS plain MP clipping", metrics(simulate(in_sample, start, targets, friction)))
    trials += 1
    report(f"IS friction x{stress}", metrics(simulate(in_sample, start, is_targets, friction * stress)))
    trials += 1

    targets = monthly_targets(market, start, model, lag)
    daily = simulate(market, start, targets, friction)
    pd.testing.assert_frame_equal(default_is, daily[daily.index < split], check_exact=True)
    print("IS_PREFIX_CHECK: daily results match the IS-only run")

    benchmark_targets = monthly_targets(market, start, model, lag, equal_weight=True)
    benchmark_daily = simulate(market, start, benchmark_targets, friction)
    official = period_metrics(daily, split)
    benchmark = period_metrics(benchmark_daily, split)
    if any(period["n_trades"] == 0 for period in official.values()):
        raise RuntimeError("The default simulation must execute trades in each reported period")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for name in official:
        report(name.upper(), official[name])
        report(f"BENCHMARK {name.upper()}", benchmark[name])
    report("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        **official,
        "benchmark": {"name": "monthly_equal_weight_liquid_universe", **benchmark},
    })


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()
    signal.alarm(0)

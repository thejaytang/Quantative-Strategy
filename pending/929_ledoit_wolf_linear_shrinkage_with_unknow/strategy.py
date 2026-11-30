"""Research backtest of monthly long-only minimum variance with LW_u.

Data source: Yahoo Finance daily price and distribution tables via yfinance.
Paper: Ledoit-Wolf linear shrinkage with unknown mean, Benoit Oriol and
Alexandre Miot, 2023. https://arxiv.org/abs/2304.07045
2023 manuscript: arXiv non-exclusive distribution license.
2025 arXiv revision: CC BY-NC-SA 4.0 listing, CC BY-NC 4.0 journal PDF.
https://arxiv.org/abs/2304.07045v1

References for comparison; no reference strategy code is copied:
Ledoit cov1Para, MIT: https://github.com/oledoit/covShrinkage/blob/main/cov1Para.m
scikit-learn, BSD-3-Clause:
https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/covariance/_shrunk_covariance.py
https://pypi.org/project/scikit-learn/
PyPortfolioOpt, MIT:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
Quantopian lecture, license unclear:
https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook
yfinance, Apache-2.0: https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


# --- DATA FETCH (network) ---
class YahooChart:
    """Supply yfinance's history reader with only the public chart endpoint."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=8):
        if not url.startswith("https://query2.finance.yahoo.com/v8/finance/chart/"):
            raise ValueError(f"Unexpected chart URL: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        response.raise_for_status()
        return response

    cache_get = get


def fetch_data(symbols, start, end):
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    tables = {}
    fetch_times = []
    with new_session() as session:
        chart = YahooChart(session)
        for symbol in symbols:
            if not re.fullmatch(r"[A-Z]{1,6}", symbol):
                raise ValueError(f"Expected a configured US ticker, got {symbol!r}")
            path = directory / f"{symbol}_{start}_{end}.csv"
            if not path.exists():
                raw = PriceHistory(chart, symbol, "America/New_York", session=session).history(
                    start=start, end=end, interval="1d", auto_adjust=False, repair=False,
                    actions=True, keepna=True, timeout=8,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily data for {symbol}")
                stamp = datetime.now(timezone.utc).isoformat()
                # The chart service sends JSON. Preserve the yfinance table in
                # CSV before any model-side selection, alignment or calculation.
                payload = raw.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=directory, delete=False) as temp:
                    temp.write(f"# fetched_at={stamp}\n".encode("ascii") + payload)
                Path(temp.name).replace(path)
            header, separator, payload = path.read_bytes().partition(b"\n")
            prefix = b"# fetched_at="
            if not separator or not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {path}")
            fetch_times.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
            tables[symbol] = pd.read_csv(BytesIO(payload), index_col="Date")
    return tables, max(fetch_times).isoformat()
# --- END DATA FETCH ---


def daily_panel(tables, universe, risk_free_proxy):
    """Use BIL's session index and require every configured instrument on it."""
    normalized = {}
    for symbol, table in tables.items():
        table = table.copy()
        dates = pd.to_datetime(table.index, utc=True).tz_convert("America/New_York")
        table.index = dates.tz_localize(None).normalize()
        if not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Unsorted or repeated Yahoo Finance sessions for {symbol}")
        normalized[symbol] = table

    sessions = normalized[risk_free_proxy].index
    symbols = [*universe, risk_free_proxy]
    for symbol in symbols:
        if not normalized[symbol].index.equals(sessions):
            raise ValueError(f"Yahoo Finance sessions for {symbol} differ from {risk_free_proxy}")
    opens = pd.DataFrame({s: normalized[s]["Open"] for s in symbols}, index=sessions)
    closes = pd.DataFrame({s: normalized[s]["Close"] for s in symbols}, index=sessions)
    distributions = pd.DataFrame({
        s: normalized[s]["Dividends"] + normalized[s].get("Capital Gains", 0.0) for s in symbols
    }, index=sessions)
    for frame, description in ((opens, "Open"), (closes, "Close"), (distributions, "distribution")):
        invalid = ~np.isfinite(frame) | (frame.le(0) if description != "distribution" else frame.lt(0))
        if invalid.to_numpy().any():
            row, col = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {description} for {frame.columns[col]} on {sessions[row].date()}")
    return opens, closes, distributions


def shrunk_covariance(returns, estimator):
    """Oriol–Miot Definition 3 (LW_u), with Definition 6 (LW_s) for comparison."""
    n, p = returns.shape
    centered = returns - returns.mean(axis=0)
    sample = (centered.T @ centered) / (n - 1)
    mean_variance = np.trace(sample) / p
    target = mean_variance * np.eye(p)
    distance_squared = np.sum((sample - target) ** 2) / p
    if distance_squared == 0:
        return target * ((n - 1) / n if estimator == "LW_s" else 1.0)

    # Expand the sum of squared rank-one residuals in Lemma 4 without making
    # n outer-product matrices. Their sample mean is exactly sample.
    row_energy = np.sum(centered ** 2, axis=1)
    preliminary = (row_energy @ row_energy / (n - 1) ** 2 - np.sum(sample ** 2) / n) / p
    if estimator == "LW_s":
        intensity = np.clip(preliminary / distance_squared, 0.0, 1.0)
        return ((1.0 - intensity) * sample + intensity * target) * ((n - 1) / n)

    # Lemmas 4, 7 and 9 give the finite-sample unknown-mean correction.
    inverse_gamma = (n * n - 3 * n + 3) / (n * (n - 1))
    correction = (n - 2) / (n * (n - 1) ** 2)
    c0 = inverse_gamma - 1 / n - correction
    c1 = correction
    c2 = (p + 1) * c1
    q0 = (n - 2) / (p * (n - 1))
    q1 = 1 / (p * (n - 1))
    q2 = (p - 1) / (p * (n - 1))
    trace_adjustment = (c1 - c2) / (1 - q1 - q2)
    c0 += trace_adjustment * q0
    c1 += trace_adjustment * q1
    c2 -= trace_adjustment * q2
    noise_squared = (preliminary - c1 * distance_squared - c2 * mean_variance ** 2) / c0
    intensity = np.clip(noise_squared / distance_squared, 0.0, 1.0)
    return (1.0 - intensity) * sample + intensity * target


def minimum_variance_weights(covariance):
    p = len(covariance)
    variance_scale = np.trace(covariance) / p
    if not np.isfinite(variance_scale) or variance_scale <= 0:
        raise ValueError("Nonpositive or nonfinite average variance")
    scaled = covariance / variance_scale
    ones = np.ones(p)

    def objective(weights):
        gradient = scaled @ weights
        return 0.5 * (weights @ gradient), gradient

    result = minimize(
        objective, ones / p, jac=True, method="SLSQP", bounds=[(0.0, 1.0)] * p,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: ones},
        options={"ftol": 1e-12, "maxiter": 250},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8 or result.x.min() < -1e-8:
        raise RuntimeError(f"Minimum-variance solve failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights /= weights.sum()
    gradient = scaled @ weights
    if weights @ gradient - gradient.min() > 1e-5:
        raise RuntimeError("Minimum-variance solve failed the first-order optimality check")
    return weights


def rebalance(positions, cash, open_prices, weights, commission, slippage):
    values = positions * open_prices
    before = cash + values.sum()
    changes = before * weights - values
    threshold = before * 1e-10
    sells = np.where(changes < -threshold, -changes, 0.0)
    buys = np.where(changes > threshold, changes, 0.0)
    cash += sells.sum() * (1 - slippage) * (1 - commission)
    buy_factor = (1 + slippage) * (1 + commission)
    desired_payment = buys.sum() * buy_factor
    payment = min(cash, desired_payment)
    if desired_payment > 0.0:
        buys *= payment / desired_payment
    cash -= payment
    positions = (values - sells + buys) / open_prices
    turnover = (sells.sum() + buys.sum()) / before
    fills = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, cash, turnover, fills


def backtest(opens, closes, distributions, config, lookback, slippage_bps, estimator="LW_u"):
    sessions = closes.index
    start = sessions.searchsorted(pd.Timestamp(config["start"]))
    lag = config["lag_sessions"]
    if start < lookback + lag or start >= len(sessions):
        raise ValueError("Insufficient sessions for the configured start and signal lookback")
    commission = config["commission_bps"] / 10_000
    slippage = slippage_bps / 10_000
    if not (0 <= commission < 1 and 0 <= slippage < 1):
        raise ValueError("Commission and slippage must be nonnegative and below 10,000 bps")

    returns = ((closes + distributions) / closes.shift(1) - 1).to_numpy()
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    payouts = distributions.to_numpy()
    months = sessions.to_period("M")
    positions = np.zeros(closes.shape[1])
    cash = 1.0
    last_value = cash
    daily_results = []

    for day in range(start, len(sessions)):
        # Only units carried into the session are entitled to its distribution.
        # Credit it after execution, so it cannot finance trades at this open.
        distribution_cash = positions @ payouts[day]
        turnover = 0.0
        fills = 0
        if day == start or months[day] != months[day - 1]:
            last_signal = day - lag
            if estimator == "equal_weight":
                weights = np.full(len(positions), 1.0 / len(positions))
            else:
                window = returns[last_signal - lookback + 1:last_signal + 1]
                weights = minimum_variance_weights(shrunk_covariance(window, estimator))
            positions, cash, turnover, fills = rebalance(
                positions, cash, open_prices[day], weights, commission, slippage,
            )
        cash += distribution_cash
        value = cash + positions @ close_prices[day]
        daily_results.append((value / last_value - 1.0, turnover, fills))
        last_value = value

    return pd.DataFrame(daily_results, index=sessions[start:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, proxy_returns):
    returns = daily_results["return"]
    excess = returns - proxy_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Insufficient returns or missing risk-free proxy observations")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(np.sqrt(252) * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(np.sqrt(252) * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def summarize(daily_results, proxy_returns, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], proxy_returns),
        "oos": metrics(daily_results.loc[daily_results.index >= split], proxy_returns),
        "full": metrics(daily_results, proxy_returns),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = [symbol for suite in config["universe"].values() for symbol in suite]
    proxy = config["risk_free_proxy"]
    symbols = [*universe, proxy]
    if len(universe) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("The universe and risk-free proxy require distinct tickers")
    if not config["download_start"] < config["start"] < config["oos_start"] < config["end_exclusive"]:
        raise ValueError("Invalid order of configured dates")
    if not isinstance(config["lag_sessions"], int) or config["lag_sessions"] < 1:
        raise ValueError("The signal lag must be at least one trading session")

    lookback = config["lookback"]
    slippage = config["slippage_bps"]
    robustness = config["robustness"]
    variants = [(n, slippage, "LW_u") for n in robustness["lookbacks"]]
    variants.append((lookback, robustness["higher_slippage_bps"], "LW_u"))
    if robustness["compare_lw_s"]:
        variants.append((lookback, slippage, "LW_s"))
    combinations = [(lookback, slippage, "LW_u"), *variants]
    if len(set(combinations)) != len(combinations) or any(n < 4 for n, _, _ in combinations):
        raise ValueError("Lookbacks must be at least four sessions and each variant must be distinct")

    # Canonical dates also keep the cache filenames derived from config predictable.
    download_start = pd.Timestamp(config["download_start"]).date().isoformat()
    end = pd.Timestamp(config["end_exclusive"]).date().isoformat()
    tables, fetched_at = fetch_data(symbols, download_start, end)
    opens, closes, distributions = daily_panel(tables, universe, proxy)
    if (closes.index[0] > pd.Timestamp(download_start) + pd.Timedelta(days=4)
            or closes.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=5)):
        raise ValueError("Yahoo Finance history does not cover the requested date boundaries")
    proxy_returns = (closes[proxy] + distributions[proxy]) / closes[proxy].shift(1) - 1
    prices = tuple(frame[universe] for frame in (opens, closes, distributions))
    split = pd.Timestamp(config["oos_start"])

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close with ex-date cash distributions "
          "(yfinance auto_adjust=False)")
    print("ROBUSTNESS (IS only):")
    is_prices = tuple(frame.loc[frame.index < split] for frame in prices)
    is_proxy = proxy_returns.loc[proxy_returns.index < split]
    for window, slip, estimator in variants:
        daily = backtest(*is_prices, config, window, slip, estimator)
        result = metrics(daily, is_proxy)
        print(f"  {estimator} lookback={window} slippage_bps={slip}: {json.dumps(result, allow_nan=False)}")

    official = backtest(*prices, config, lookback, slippage)
    equal_weight = backtest(*prices, config, lookback, slippage, "equal_weight")
    strategy_periods = summarize(official, proxy_returns, split)
    benchmark_periods = summarize(equal_weight, proxy_returns, split)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK equal_weight {period.upper()}: {json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(combinations)}")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
            "is_end": official.index[official.index < split][-1].date().isoformat(),
            "oos_start": official.index[official.index >= split][0].date().isoformat(),
        },
        **strategy_periods,
        "benchmark": benchmark_periods["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

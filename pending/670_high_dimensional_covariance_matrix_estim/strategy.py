"""Long-only ETF minimum variance with two-step covariance filtering.

C247 paper: https://arxiv.org/abs/2412.08756
Full method: https://arxiv.org/html/2412.08756v1
Two-step precursor: https://arxiv.org/abs/2212.14650
Analytical shrinkage equations: https://www.ledoit.net/Analytical_AoS_2020.pdf
Author's empirical supplement (data only, not used):
https://github.com/agarciam/High-dimensional-covariance-matrix-estimators-on-simulated-portfolios_empirical_data
Implementation references, consulted without copying code:
https://github.com/oledoit/covShrinkage (MIT repository, QIS.m marked BSD-2-Clause)
https://github.com/matzhaugen/analytic_shrinkage
https://pypi.org/project/nonlinshrink/ (MIT per package metadata)
https://github.com/cran/bahc (GPL)
https://github.com/PyPortfolio/PyPortfolioOpt (MIT)
https://pypi.org/project/pyportfolioopt/
https://www.quantconnect.com/research/17879/a-risk-parity-approach-to-leveraged-etfs/
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cophenet, linkage
from scipy.optimize import minimize
from scipy.spatial.distance import squareform
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized OHLC; total return from "
    "ex-date distributions and previous close"
)
REQUIRED_FIELDS = ["Open", "Close", "Dividends", "Stock Splits"]
ANNUAL_SESSIONS = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    estimator: str
    max_weight: float


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    request = [tickers, start.date().isoformat(), end_exclusive.date().isoformat(),
               ADJUSTMENT, REQUIRED_FIELDS, "Capital Gains"]
    key = sha256(json.dumps(request).encode()).hexdigest()[:16]
    cache_file = CACHE / f"yahoo_daily_{key}.csv.gz"
    cached = cache_file.exists()
    fields = pd.MultiIndex.from_product([REQUIRED_FIELDS + ["Capital Gains"], tickers])
    if cached:
        with gzip.open(cache_file, "rt", encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
                               float_precision="round_trip")
    else:
        with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            bars = yf.download(
                tickers, start=request[1], end=request[2], interval="1d",
                auto_adjust=False, actions=True, repair=False, ignore_tz=True,
                threads=8, timeout=12, multi_level_index=True, progress=False,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, tickers])
    if bars is None or bars.empty or not required.isin(bars.columns).all():
        raise RuntimeError("Yahoo Finance did not supply all required price and action series.")
    bars = bars.reindex(columns=fields).sort_index()
    # Yahoo omits the capital gains series for funds without reported capital gains.
    bars["Capital Gains"] = bars["Capital Gains"].fillna(0.0)
    sessions = bars.index
    if (not isinstance(sessions, pd.DatetimeIndex) or sessions.has_duplicates
            or sessions.hasnans or not start <= sessions[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=4) <= sessions[-1] <= end):
        raise RuntimeError("Yahoo Finance dates do not cover the specified sample.")
    prices = bars.loc[:, ["Open", "Close"]].to_numpy()
    invalid_prices = ~np.isfinite(prices) | (prices <= 0.0)
    if invalid_prices.any():
        row, col = np.argwhere(invalid_prices)[0]
        field, ticker = fields[col]
        raise RuntimeError(f"Missing or invalid {field} for {ticker} on {sessions[row].date()}.")
    actions = bars.loc[:, ["Dividends", "Capital Gains", "Stock Splits"]].to_numpy()
    if not np.isfinite(actions).all() or (actions < 0.0).any():
        raise RuntimeError("The Yahoo Finance action series contain invalid entries.")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise RuntimeError("A timezone-aware download timestamp is required.")

    if not cached:
        with NamedTemporaryFile(dir=CACHE, delete=False) as target:
            temporary_path = Path(target.name)
        try:
            with gzip.open(temporary_path, "wt", encoding="utf-8") as target:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(target, index_label="Date")
            temporary_path.replace(cache_file)
        finally:
            temporary_path.unlink(missing_ok=True)
    return bars, fetched_at


def adjusted_previous_close(bars):
    # Yahoo daily Open and Close already use the same split-normalized units.
    # An ex-date cash distribution reduces the previous close used in the return ratio.
    distributions = bars["Dividends"] + bars["Capital Gains"]
    previous = bars["Close"].shift(1).sub(distributions)
    if (previous.iloc[1:] <= 0.0).any().any():
        raise RuntimeError("A cash distribution exceeds the previous close.")
    return previous


def hierarchy_covariance(returns):
    sample = np.cov(returns, rowvar=False, ddof=1)
    deviations = np.sqrt(np.diag(sample))
    if (deviations <= 0.0).any():
        raise RuntimeError("A covariance window contains a constant price series.")
    scale = np.outer(deviations, deviations)
    distance = 1.0 - np.clip(sample / scale, -1.0, 1.0)
    np.fill_diagonal(distance, 0.0)
    tree = linkage(squareform(distance, checks=False), method="average")
    return (1.0 - squareform(cophenet(tree))) * scale


def analytical_eigenvalues(eigenvalues, degrees_of_freedom):
    """Ledoit–Wolf (2020) spectral density and Hilbert transform, for p < n."""
    bandwidths = eigenvalues * degrees_of_freedom ** (-1.0 / 3.0)
    x = (eigenvalues[:, None] - eigenvalues[None, :]) / bandwidths
    edge = np.sqrt(5.0)
    parabola = 1.0 - (x / edge) ** 2
    coefficient = 3.0 / (4.0 * edge)
    density = coefficient * np.mean(np.maximum(parabola, 0.0) / bandwidths, axis=1)

    # The log term has limit zero at either endpoint. For large |x| the
    # closed form loses precision from cancellation, so use its tail expansion.
    local = np.abs(x) <= 50.0
    regular = local & (np.abs(x) != edge)
    hilbert_kernel = np.empty_like(x)
    hilbert_kernel[local] = -0.3 * x[local]
    local_x = x[regular]
    hilbert_kernel[regular] += coefficient * parabola[regular] * np.log(
        np.abs((edge - local_x) / (edge + local_x))
    )
    inverse = 1.0 / x[~local]
    hilbert_kernel[~local] = -inverse * (1.0 + inverse**2 + (15.0 / 7.0) * inverse**4)
    hilbert = np.mean(hilbert_kernel / bandwidths, axis=1) / np.pi
    ratio = len(eigenvalues) / degrees_of_freedom
    scaled = np.pi * ratio * eigenvalues
    return eigenvalues / ((scaled * density) ** 2 + (1.0 - ratio - scaled * hilbert) ** 2)


def min_variance(returns, model):
    covariance = hierarchy_covariance(returns)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    # A tree filter can produce a near-singular or indefinite matrix.
    eigenvalues = np.maximum(eigenvalues, 1e-8 * np.diag(covariance).mean())
    if model.estimator == "alca_analytical":
        eigenvalues = analytical_eigenvalues(eigenvalues, len(returns) - 1)
    scaled_risk = (eigenvectors * (eigenvalues / eigenvalues.mean())) @ eigenvectors.T
    assets = scaled_risk.shape[0]
    result = minimize(
        lambda weights: 0.5 * weights @ scaled_risk @ weights,
        np.full(assets, 1.0 / assets),
        jac=lambda weights: scaled_risk @ weights,
        bounds=[(0.0, model.max_weight)] * assets,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                      "jac": lambda weights: np.ones_like(weights)}],
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 200},
    )
    weights = result.x
    if (not result.success or not np.isfinite(weights).all()
            or abs(weights.sum() - 1.0) > 1e-9 or weights.min() < -1e-9
            or weights.max() > model.max_weight + 1e-9):
        raise RuntimeError(f"Minimum variance optimization failed ({result.message}).")
    weights = np.clip(weights, 0.0, model.max_weight)
    return weights / weights.sum()


def make_targets(returns, start, model, lag):
    months = returns.index.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    start_row = returns.index.searchsorted(start)
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if not start_row <= fill_row < len(returns):
            continue
        first_return = signal_row + 1 - model.lookback_sessions
        if first_return < 1:
            raise RuntimeError("Insufficient price history for the first covariance window.")
        trailing = returns.iloc[first_return:signal_row + 1].to_numpy()
        targets[fill_row] = min_variance(trailing, model)
    if not targets:
        raise RuntimeError("No month-end signal has an eligible fill in this sample.")
    return targets


def rebalance(open_values, cash, weights, cost, slippage):
    opening_value = open_values.sum() + cash
    low, high = 0.0, opening_value
    # Solve from the affordable side: allocation plus friction equals opening value.
    for _ in range(48):
        deployed = (low + high) / 2.0
        proposed = deployed * weights
        traded = np.abs(proposed - open_values).sum()
        if (opening_value - proposed.sum()) - (cost + slippage) * traded >= 0.0:
            low = deployed
        else:
            high = deployed
    after_fill = low * weights
    changes = np.abs(after_fill - open_values)
    traded = changes.sum()
    cash_left = (opening_value - after_fill.sum()) - cost * traded - slippage * traded
    if cash_left < -1e-12 * opening_value:
        raise RuntimeError("Rebalancing exceeded available cash.")
    trade_count = int(np.count_nonzero(changes > 1e-10 * opening_value))
    return after_fill, max(0.0, cash_left), traded / opening_value, trade_count


def simulate(opens, closes, previous_close, targets, start, cost, slippage):
    sessions = opens.index
    first = sessions.searchsorted(start)
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    overnight = open_prices[first:] / previous_close.to_numpy()[first:]
    positions = np.zeros(opens.shape[1])
    cash, prior_value = 1.0, 1.0
    daily_rows = []
    for local_row, row in enumerate(range(first, len(sessions))):
        open_values = positions * overnight[local_row]
        turnover, n_trades = 0.0, 0
        if row in targets:
            open_values, cash, turnover, n_trades = rebalance(
                open_values, cash, targets[row], cost, slippage,
            )
        units = open_values / open_prices[row]
        positions = units * close_prices[row]
        value = positions.sum() + cash
        daily_rows.append((value / prior_value - 1.0, turnover, n_trades))
        prior_value = value
    return pd.DataFrame(daily_rows, index=sessions[first:],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["return"]
    values = (1.0 + returns).cumprod()
    excess = returns - reference.loc[returns.index]
    return {
        "cagr": float(values.iloc[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1.0),
        "ann_vol": float(returns.std() * np.sqrt(ANNUAL_SESSIONS)),
        "sharpe": float(returns.mean() / returns.std() * np.sqrt(ANNUAL_SESSIONS)),
        "sharpe_excess": float(excess.mean() / excess.std() * np.sqrt(ANNUAL_SESSIONS)),
        "max_drawdown": float((values / values.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(values.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * ANNUAL_SESSIONS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def periods(daily_results, reference, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    tickers = config["universe"]
    risk_free = config["risk_free_proxy"]
    warmup, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    lag = config["signal_lag_sessions"]
    cost = config["cost_bps"] / 10_000
    slippage = config["slippage_bps"] / 10_000
    model = Model(**config["model"])
    if (not warmup < start < is_end < end or not isinstance(lag, int) or lag < 1
            or not 0.0 <= cost or not 0.0 <= slippage or cost + slippage >= 1.0
            or len(set(tickers)) != len(tickers) or risk_free in tickers):
        raise ValueError("Invalid dates, lag, friction, or universe.")

    variants = []
    for entry in config["robustness"]:
        overrides = dict(entry)
        name = overrides.pop("name")
        multiplier = overrides.pop("friction_multiplier", 1.0)
        if not 0.0 <= multiplier or multiplier * (cost + slippage) >= 1.0:
            raise ValueError("Invalid robustness friction multiplier.")
        variants.append((name, replace(model, **overrides), multiplier))
    for specification in [model] + [choice for _, choice, _ in variants]:
        if (specification.estimator not in {"alca_analytical", "alca"}
                or specification.lookback_sessions - 1 <= len(tickers)
                or not 1.0 / len(tickers) <= specification.max_weight <= 1.0):
            raise ValueError("Invalid covariance estimator, lookback, or weight cap.")

    bars, fetched_at = load_prices(tickers + [risk_free], warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {ADJUSTMENT}", flush=True)
    previous_close = adjusted_previous_close(bars)
    opens = bars["Open"].loc[:, tickers]
    closes = bars["Close"].loc[:, tickers]
    lagged_prices = previous_close.loc[:, tickers]
    returns = closes.div(lagged_prices).sub(1.0)
    reference = bars["Close"][risk_free].div(previous_close[risk_free]).sub(1.0)
    first_session = opens.index[opens.index.searchsorted(start)]
    reference.loc[first_session] = bars["Close"].at[first_session, risk_free] / (
        bars["Open"].at[first_session, risk_free]
    ) - 1.0

    print("ROBUSTNESS (IS only)", flush=True)
    trial_count = 0
    for name, choice, multiplier in variants:
        targets = make_targets(returns.loc[:is_end], start, choice, lag)
        daily = simulate(opens.loc[:is_end], closes.loc[:is_end], lagged_prices.loc[:is_end],
                         targets, start, multiplier * cost, multiplier * slippage)
        trial_count += 1
        print(f"{name}: {json.dumps(metrics(daily, reference), allow_nan=False)}", flush=True)

    targets = make_targets(returns, start, model, lag)
    daily_results = simulate(opens, closes, lagged_prices, targets, start, cost, slippage)
    trial_count += 1
    equal_weights = np.full(len(tickers), 1.0 / len(tickers))
    benchmark_targets = dict.fromkeys(targets, equal_weights)
    baseline = simulate(opens, closes, lagged_prices, benchmark_targets, start, cost, slippage)
    results = periods(daily_results, reference, is_end)
    benchmark = periods(baseline, reference, is_end)
    if not all(results[period]["n_trades"] > 0 for period in ("is", "oos")):
        raise RuntimeError("The default specification requires fills in both periods.")

    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} (monthly equal weight): "
              f"{json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": first_session.date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": "monthly_equal_weight", **benchmark["full"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()
    signal.alarm(0)

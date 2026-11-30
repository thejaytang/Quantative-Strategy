"""C422: rolling random-matrix denoising and nested clustered allocation.

Random matrix theory and nested clustered portfolios on Mexican markets
Andrés García-Medina and Benito Rodriguéz-Camejo (2023), CC BY 4.0.
https://arxiv.org/abs/2306.05667
https://arxiv.org/pdf/2306.05667

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance

Method references only, independently implemented:
skfolio (BSD-3-Clause):
https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py
https://skfolio.org/auto_examples/clustering/plot_4_nco.html
https://pypi.org/project/skfolio/
Riskfolio-Lib (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/HCPortfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/AuxFunctions.py
https://pypi.org/project/riskfolio-lib/
AFML exercise notebook (BSD-3-Clause):
https://github.com/boyboi86/AFML/blob/master/AFML%2016.1.1.ipynb
Quantopian fork of MlFinLab (all rights reserved):
https://github.com/quantopian/mlfinlab
QuantConnect example (reuse license unspecified, consulted only):
https://www.quantconnect.com/terminal/cache/embedded_backtest_86a893516efe1d0620c5fb91dfa7864f.html
"""

import json
import re
import signal
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import minimum_spanning_tree
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---

class YahooChart:
    """Anonymous Yahoo chart transport for yfinance's PriceHistory parser."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=10):
        base = "https://query2.finance.yahoo.com"
        if not url.startswith(f"{base}/v8/finance/chart/"):
            raise ValueError(f"Unexpected yfinance chart URL: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            alternate = url.replace(base, "https://query1.finance.yahoo.com", 1)
            response = self.session.get(
                alternate, params=params, timeout=timeout, allow_redirects=False
            )
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo Finance chart HTTP {response.status_code}: {url}")
        return response

    cache_get = get


def fetch_market(symbols, start, end):
    """Return unmodified yfinance tables and the newest per-symbol cache timestamp."""
    from yfinance import config as yf_config
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    yf_config.debug.hide_exceptions = False
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    raw = {}
    timestamps = []
    with new_session() as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = cache_dir / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}_daily.csv"
            if not path.is_file():
                table = PriceHistory(chart, symbol, "America/New_York", session).history(
                    start=start.isoformat(), end=end.isoformat(), interval="1d",
                    auto_adjust=False, back_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=8,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily data for {symbol}")
                timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                snapshot = f"# fetched_at={timestamp}\n".encode() + table.to_csv().encode()
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
                    temporary_path = Path(temp.name)
                    try:
                        temp.write(snapshot)
                        temp.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)

            header, csv_bytes = path.read_bytes().split(b"\n", 1)
            prefix = b"# fetched_at="
            if not header.startswith(prefix):
                raise ValueError(f"Invalid snapshot timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header[len(prefix):].decode()))
            raw[symbol] = pd.read_csv(BytesIO(csv_bytes), index_col=0)
    return raw, max(timestamps).isoformat()

# --- END DATA FETCH ---


def market_moves(raw, symbols, risk_free, end):
    """Split-normalized OHLC and effective-date cash distributions."""
    tables = {}
    for symbol in symbols:
        table = raw[symbol].copy()
        table.index = (
            pd.to_datetime(table.index, utc=True)
            .tz_convert("America/New_York").tz_localize(None).normalize()
        )
        table = table.loc[table.index <= end].sort_index()
        if table.empty or not table.index.is_unique:
            raise ValueError(f"Empty or duplicate sessions for {symbol}")
        tables[symbol] = table

    calendar = tables[risk_free].index
    opens = pd.DataFrame(index=calendar)
    closes = pd.DataFrame(index=calendar)
    distributions = pd.DataFrame(index=calendar)
    for symbol, table in tables.items():
        if not table.index.equals(calendar):
            raise ValueError(f"Session dates for {symbol} differ from {risk_free}")
        opens[symbol] = table["Open"]
        closes[symbol] = table["Close"]
        distributions[symbol] = table["Dividends"] + table.get("Capital Gains", 0.0)

    for values in (opens, closes):
        if not np.isfinite(values.to_numpy()).all() or (values <= 0.0).to_numpy().any():
            raise ValueError("Invalid open or close price in the selected universe")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0.0).to_numpy().any():
        raise ValueError("Invalid cash distribution in the selected universe")

    # The overnight owner receives the distribution. The current close is used
    # only in the intraday move, after any opening fill has already occurred.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def denoised_risk(window, denoise):
    vols = window.std(axis=0, ddof=1)
    if not np.isfinite(vols).all() or (vols <= 0.0).any():
        raise ValueError("Invalid asset volatility in the historical window")
    correlation = np.corrcoef(window, rowvar=False)
    if denoise:
        eigenvalues, eigenvectors = np.linalg.eigh(correlation)
        dimension_ratio = window.shape[1] / (len(window) - 1)
        mp_upper = (1.0 + np.sqrt(dimension_ratio)) ** 2
        noise = eigenvalues <= mp_upper
        if noise.any():
            eigenvalues[noise] = eigenvalues[noise].mean()
        correlation = (eigenvectors * eigenvalues) @ eigenvectors.T
        correlation /= np.sqrt(np.outer(correlation.diagonal(), correlation.diagonal()))
    covariance = correlation * np.outer(vols, vols)
    return correlation, covariance


def spectral_labels(correlation, max_clusters, seed):
    size = len(correlation)
    distance = np.sqrt(np.maximum((1.0 - correlation) / 2.0, 0.0))
    distance = np.maximum(distance, 1e-8)
    np.fill_diagonal(distance, 0.0)

    # Passing the complete graph as sparse input preserves small positive edges.
    tree = minimum_spanning_tree(csr_matrix(distance)).toarray()
    edges = tree + tree.T
    affinity = np.divide(1.0, edges, out=np.zeros_like(edges), where=edges > 0.0)
    inverse_degrees = 1.0 / np.sqrt(affinity.sum(axis=1))
    laplacian = np.eye(size) - affinity * np.outer(inverse_degrees, inverse_degrees)
    eigenvalues, eigenvectors = np.linalg.eigh(laplacian)

    candidate_counts = np.arange(2, min(max_clusters, size - 1) + 1)
    gaps = eigenvalues[candidate_counts] - eigenvalues[candidate_counts - 1]
    count = int(candidate_counts[gaps.argmax()])
    embedding = eigenvectors[:, :count]
    embedding = embedding / np.linalg.norm(embedding, axis=1, keepdims=True)
    return KMeans(n_clusters=count, n_init=10, random_state=seed).fit_predict(embedding)


def min_variance(covariance):
    size = len(covariance)
    if size == 1:
        return np.ones(1)
    scaled = covariance / covariance.diagonal().max()
    result = minimize(
        lambda w: float(w @ scaled @ w), np.full(size, 1.0 / size),
        jac=lambda w: 2.0 * (scaled @ w), method="SLSQP", bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8 or result.x.min() < -1e-8:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = np.where(result.x > 1e-10, result.x, 0.0)
    return weights / weights.sum()


def nested_weights(window, model, denoise):
    correlation, covariance = denoised_risk(window, denoise)
    labels = spectral_labels(correlation, model["max_clusters"], model["random_seed"])
    clusters = np.unique(labels)
    within = np.zeros((len(labels), len(clusters)))
    for column, cluster in enumerate(clusters):
        members = np.flatnonzero(labels == cluster)
        within[members, column] = min_variance(covariance[np.ix_(members, members)])
    between = min_variance(within.T @ covariance @ within)
    return within @ between


def monthly_targets(overnight, intraday, first, model, lag, denoise=True):
    # On a new month's first session, its previous month's final close is known.
    months = overnight.index.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    log_returns = np.log((overnight * intraday).to_numpy())
    lookback = model["lookback_sessions"]
    targets = {}
    for month_start in month_starts:
        fill = month_start - 1 + lag
        if first <= fill < len(months):
            if month_start <= lookback:
                raise ValueError("Insufficient warm-up for the first signal window")
            window = log_returns[month_start - lookback:month_start]
            targets[fill] = nested_weights(window, model, denoise)
    return targets


def rebalance(open_values, cash, weights, friction):
    """Size both sides at the open, with sales funding purchases and friction."""
    equity = float(open_values.sum()) + cash

    def budget_gap(invested):
        return invested + friction * np.abs(weights * invested - open_values).sum() - equity

    invested = brentq(budget_gap, 0.0, equity, xtol=1e-14)
    change = weights * invested - open_values
    sold = np.maximum(-change, 0.0)
    bought = np.maximum(change, 0.0)
    spendable = cash + float(sold.sum()) * (1.0 - friction)
    buy_cost = float(bought.sum()) * (1.0 + friction)
    if buy_cost > spendable:
        bought *= spendable / buy_cost
    cash = max(0.0, spendable - float(bought.sum()) * (1.0 + friction))
    traded = sold + bought
    return open_values - sold + bought, cash, traded / equity


def simulate(overnight, intraday, first, targets, friction):
    overnight_moves = overnight.to_numpy()
    intraday_moves = intraday.to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    records = []
    for session in range(first, len(overnight)):
        open_values = positions * overnight_moves[session]
        turnover = 0.0
        n_trades = 0
        if session in targets:
            open_values, cash, trade_fractions = rebalance(
                open_values, cash, targets[session], friction
            )
            turnover = float(trade_fractions.sum())
            n_trades = int(np.count_nonzero(trade_fractions > 1e-10))
        positions = open_values * intraday_moves[session]
        value = float(positions.sum()) + cash
        records.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(records, index=overnight.index[first:],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily, reference):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    cumulative = np.r_[1.0, np.cumprod(1.0 + returns)]
    scale = np.sqrt(252.0)

    def sharpe(values):
        volatility = float(values.std(ddof=1))
        return float(scale * values.mean() / volatility) if volatility > 0.0 else None

    return {
        "cagr": float(cumulative[-1] ** (252.0 / len(daily)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * scale),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1.0).min()),
        "total_return": float(cumulative[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * 252.0),
        "n_trades": int(daily["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free = config["risk_free"]
    symbols = [*universe, risk_free]
    if len(universe) < 3 or len(symbols) != len(set(symbols)) or any(
        not re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols
    ):
        raise ValueError("Configure at least three distinct US ETF tickers and a separate reference")
    dates = config["dates"]
    start = pd.Timestamp(dates["backtest_start"])
    split = pd.Timestamp(dates["oos_start"])
    end = pd.Timestamp(dates["backtest_end"])
    fetch_start = pd.Timestamp(dates["fetch_start"])
    if not fetch_start < start < split <= end:
        raise ValueError("The download, evaluation and OOS dates must be ordered")
    model = config["model"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    checks = config["robustness"]
    friction = (cost + slippage) / 10_000.0
    stress = checks["friction_multiplier"]
    lookbacks = [model["lookback_sessions"], *checks["lookback_sessions"]]
    if (not isinstance(lag, int) or lag < 1 or min(cost, slippage) < 0
            or not 1 < stress or not 0 < friction * stress < 1
            or len(lookbacks) != len(set(lookbacks)) or min(lookbacks) <= len(universe)
            or model["max_clusters"] < 2):
        raise ValueError("Invalid lag, friction, lookback or cluster configuration")

    raw, fetched_at = fetch_market(symbols, fetch_start.date(), (end + pd.Timedelta(days=1)).date())
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC, "
          "ex-date cash distributions reinvested at the open", flush=True)

    is_end = split - pd.Timedelta(days=1)
    is_overnight, is_intraday = market_moves(raw, symbols, risk_free, is_end)
    is_first = int(is_overnight.index.searchsorted(start))
    if not 0 < is_first < len(is_overnight) - 1:
        raise ValueError("Insufficient warm-up or IS data")
    is_reference = is_overnight[risk_free] * is_intraday[risk_free] - 1.0
    is_overnight = is_overnight[universe]
    is_intraday = is_intraday[universe]

    is_targets = monthly_targets(is_overnight, is_intraday, is_first, model, lag)
    is_default = simulate(is_overnight, is_intraday, is_first, is_targets, friction)
    trials = 1
    print("ROBUSTNESS (IS ONLY)", flush=True)
    print("IS default: " + json.dumps(metrics(is_default, is_reference), allow_nan=False))
    for length in checks["lookback_sessions"]:
        nearby = {**model, "lookback_sessions": length}
        targets = monthly_targets(is_overnight, is_intraday, is_first, nearby, lag)
        daily = simulate(is_overnight, is_intraday, is_first, targets, friction)
        print(f"IS lookback_sessions={length}: " + json.dumps(metrics(daily, is_reference), allow_nan=False))
        trials += 1
    sample_targets = monthly_targets(is_overnight, is_intraday, is_first, model, lag, denoise=False)
    daily = simulate(is_overnight, is_intraday, is_first, sample_targets, friction)
    print("IS sample_covariance: " + json.dumps(metrics(daily, is_reference), allow_nan=False))
    trials += 1
    daily = simulate(is_overnight, is_intraday, is_first, is_targets, friction * stress)
    print(f"IS friction_multiplier={stress}: " + json.dumps(metrics(daily, is_reference), allow_nan=False))
    trials += 1

    overnight, intraday = market_moves(raw, symbols, risk_free, end)
    first = int(overnight.index.searchsorted(start))
    oos_first = int(overnight.index.searchsorted(split))
    if (first != is_first or not first < oos_first < len(overnight) - 1
            or not 0 <= (overnight.index[first] - start).days <= 4
            or not 0 <= (overnight.index[oos_first] - split).days <= 4
            or not 0 <= (end - overnight.index[-1]).days <= 4):
        raise ValueError("Yahoo Finance data do not cover the requested evaluation dates")
    reference = overnight[risk_free] * intraday[risk_free] - 1.0
    overnight = overnight[universe]
    intraday = intraday[universe]
    targets = monthly_targets(overnight, intraday, first, model, lag)
    official = simulate(overnight, intraday, first, targets, friction)
    pd.testing.assert_frame_equal(official.loc[:is_end], is_default, check_exact=True)

    equal = np.full(len(universe), 1.0 / len(universe))
    benchmark = simulate(overnight, intraday, first, dict.fromkeys(targets, equal), friction)
    periods = {"is": official.index < split, "oos": official.index >= split,
               "full": slice(None)}
    strategy_metrics = {key: metrics(official.loc[rows], reference) for key, rows in periods.items()}
    benchmark_metrics = {key: metrics(benchmark.loc[rows], reference) for key, rows in periods.items()}
    if min(strategy_metrics[key]["n_trades"] for key in ("is", "oos")) <= 0:
        raise RuntimeError("The default backtest must have fills in both evaluation periods")

    for key in periods:
        print(f"STRATEGY_{key.upper()}: " + json.dumps(strategy_metrics[key], allow_nan=False))
        print(f"BENCHMARK_{key.upper()} (monthly equal weight): "
              + json.dumps(benchmark_metrics[key], allow_nan=False))
    print("LOOK_AHEAD_CHECK: historical close windows, lagged open fills, effective-date "
          "distributions, split-normalized ratios, exact IS prefix, IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        **strategy_metrics,
        "benchmark": benchmark_metrics["full"],
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    with threadpool_limits(limits=1):
        main()

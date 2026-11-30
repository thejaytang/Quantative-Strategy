"""Rolling quality-diversity allocation for a fixed cross-asset ETF universe.

Kamer Ali Yuksel (2023), Generative Meta-Learning Robust Quality-Diversity Portfolio.
https://arxiv.org/abs/2307.07811 (arXiv version: CC BY 4.0).

Research references, read for ideas only:
https://github.com/kayuksel/generative-opt (AGPL-3.0).
https://raw.githubusercontent.com/kayuksel/generative-opt/main/main.py (AGPL-3.0).
https://raw.githubusercontent.com/kayuksel/generative-opt/main/gnn_es_index.py (AGPL-3.0).
https://github.com/skfolio/skfolio (BSD-3-Clause).
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/ensemble/_stacking.py (BSD-3-Clause).
https://github.com/skfolio/skfolio/blob/main/docs/user_guide/optimization.rst (BSD-3-Clause).
https://pypi.org/project/skfolio/ (BSD-3-Clause).
https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py (no license identified).
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models (read-only documentation, no open license identified).

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance daily ETF bars and distributions.
"""

import json
import signal
from datetime import datetime, timedelta, timezone
from io import BytesIO
from itertools import combinations, product
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
class YahooChart:
    """Anonymous chart access for the yfinance history parser on Yahoo Finance only."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=10):
        primary = "https://query2.finance.yahoo.com"
        alternate = "https://query1.finance.yahoo.com"
        if not url.startswith(f"{primary}/v8/finance/chart/"):
            raise ValueError(f"Unexpected yfinance chart URL: {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            response = self.session.get(alternate + url[len(primary):], params=params,
                                        timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo Finance returned HTTP {response.status_code} for {url}")
        return response

    cache_get = get


def fetch_market(symbols, start, end):
    """Return the unmodified library tables and newest source snapshot time."""
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    prefix = b"# fetched_at="
    raw, timestamps = {}, []
    with new_session() as session:
        chart = YahooChart(session)
        for symbol in symbols:
            path = cache_dir / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}_raw_daily.csv"
            if not path.is_file():
                table = PriceHistory(chart, symbol, "America/New_York", session).history(
                    start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=12,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no data for {symbol}")
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # The library returns a table. Its complete CSV is the raw snapshot.
                payload = prefix + stamp.encode("ascii") + b"\n" + table.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    try:
                        temporary.write(payload)
                        temporary.close()
                        temporary_path.replace(path)
                    finally:
                        temporary_path.unlink(missing_ok=True)

            header, separator, body = path.read_bytes().partition(b"\n")
            if not separator or not header.startswith(prefix):
                raise ValueError(f"Invalid fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
            raw[symbol] = pd.read_csv(BytesIO(body), index_col=0)
    return raw, max(timestamps).isoformat()
# --- END DATA FETCH ---


def market_moves(raw, symbols, data_start, end):
    dates = None
    overnight, intraday = [], []
    for symbol in symbols:
        table = raw[symbol]
        sessions = (pd.to_datetime(table.index, utc=True).tz_convert("America/New_York")
                    .tz_localize(None).normalize())
        if (len(sessions) < 2 or not sessions.is_monotonic_increasing or not sessions.is_unique
                or sessions.hasnans or sessions[0].date() < data_start or sessions[-1].date() != end):
            raise ValueError(f"Missing or invalid dated coverage for {symbol}")
        if dates is None:
            dates = sessions
        if not dates.equals(sessions):
            raise ValueError(f"The ETF session calendars differ for {symbol}")

        opens, closes = table["Open"].to_numpy(float), table["Close"].to_numpy(float)
        distributions = table["Dividends"].to_numpy(float).copy()
        if "Capital Gains" in table:
            distributions += table["Capital Gains"].to_numpy(float)
        if (not np.isfinite(opens).all() or (opens <= 0).any()
                or not np.isfinite(closes).all() or (closes <= 0).any()
                or not np.isfinite(distributions).all() or (distributions < 0).any()):
            raise ValueError(f"Missing or invalid price or distribution for {symbol}")

        # Split-normalized units cancel in price relatives. Synthetic cash distributions
        # accrue to prior weights and are reinvested in the same ETF at the ex-date open.
        overnight.append(np.r_[np.nan, (opens[1:] + distributions[1:]) / closes[:-1]])
        intraday.append(closes / opens)
    return dates, np.column_stack(overnight), np.column_stack(intraday)


def min_variance(returns, shrinkage, max_weight):
    covariance = np.cov(returns, rowvar=False)
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    covariance /= np.trace(covariance)
    count = len(covariance)
    result = minimize(
        lambda weights: float(weights @ covariance @ weights),
        np.full(count, 1 / count),
        jac=lambda weights: 2 * (covariance @ weights),
        bounds=[(0.0, max_weight)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones(count)},
        method="SLSQP", options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    return result.x / result.x.sum()


def cluster(rows, count, seed):
    labels = KMeans(n_clusters=count, n_init=10, random_state=seed).fit_predict(rows)
    if len(np.unique(labels)) != count:
        raise ValueError("K-means did not find the requested number of distinct clusters")
    return labels


def target_weights(window, model):
    asset_count = window.shape[1]
    slices = window.reshape(-1, model["slice_sessions"], asset_count)
    upper = np.triu_indices(asset_count, k=1)
    dispersion = np.log(slices.std(axis=1, ddof=1))
    common_moves = [np.corrcoef(block, rowvar=False)[upper].mean() for block in slices]
    features = StandardScaler().fit_transform(np.column_stack([dispersion, common_moves]))
    regimes = cluster(features, model["regime_clusters"], model["seed"])

    candidates = []
    for regime in range(model["regime_clusters"]):
        history = slices[regimes == regime].reshape(-1, asset_count)
        profiles = StandardScaler().fit_transform(history).T
        labels = cluster(profiles, model["asset_clusters"], model["seed"])
        groups = [np.flatnonzero(labels == label) for label in range(model["asset_clusters"])]
        for support in product(*groups):
            weights = np.zeros(asset_count)
            weights[list(support)] = min_variance(
                history[:, support], model["covariance_shrinkage"], model["max_asset_weight"],
            )
            candidates.append(weights)

    candidates = np.stack(candidates)
    candidate_returns = window @ candidates.T
    quality = candidate_returns.var(axis=0) / window.mean(axis=1).var()
    correlations = np.corrcoef(candidate_returns, rowvar=False)
    members = np.array(list(combinations(range(len(candidates)), model["ensemble_size"])))
    first, second = np.triu_indices(model["ensemble_size"], k=1)
    max_correlations = correlations[members[:, first], members[:, second]].max(axis=1)
    scores = quality[members].mean(axis=1) + model["diversity_penalty"] * max_correlations
    return candidates[members[scores.argmin()]].mean(axis=0)


def monthly_targets(dates, close_returns, start_row, model, lag):
    targets = {}
    lookback = model["lookback_sessions"]
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    for row in month_starts:
        fill = row + lag - 1
        if not start_row <= fill < len(dates):
            continue
        if row <= lookback:
            raise ValueError("Insufficient warm-up history for the first month-end signal")
        # The last close in this slice is row - 1. No bar on the fill date enters the fit.
        targets[fill] = target_weights(close_returns[row - lookback:row], model)
    return targets


def rebalance(values, cash, target, cost_rate):
    """Solve for fully funded target notionals using only opening values."""
    opening_value = values.sum() + cash
    lower, upper = 0.0, opening_value
    for _ in range(48):
        mid = (lower + upper) / 2
        trial = mid * target
        spend = trial.sum() + cost_rate * np.abs(trial - values).sum()
        if spend <= opening_value:
            lower = mid
        else:
            upper = mid

    filled = lower * target
    traded = np.abs(filled - values)
    traded_total = traded.sum()
    remaining = opening_value - (filled.sum() + cost_rate * traded_total)
    if remaining < 0 or (filled < 0).any():
        raise RuntimeError("The opening fill exceeded available cash or created a short position")
    return filled, remaining, traded_total / opening_value, np.count_nonzero(traded > opening_value * 1e-12)


def simulate(dates, overnight, intraday, start_row, targets, cost_rate):
    values = np.zeros(overnight.shape[1])
    cash = 1.0
    records = []
    for row in range(start_row, len(dates)):
        previous_value = values.sum() + cash
        values = values * overnight[row]
        turnover, trades = 0.0, 0
        if row in targets:
            values, cash, turnover, trades = rebalance(values, cash, targets[row], cost_rate)
        values = values * intraday[row]
        records.append(((values.sum() + cash) / previous_value - 1, turnover, trades))
    return pd.DataFrame(records, index=dates[start_row:], columns=["return", "turnover", "trades"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.loc[daily.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1 + returns)]
    years = len(daily) / SESSIONS_PER_YEAR
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(values[-1] ** (1 / years) - 1),
        "ann_vol": float(scale * vol),
        "sharpe": float(scale * returns.mean() / vol) if vol else None,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol else None,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1).min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    sample, model, execution, checks = (config[key] for key in ("sample", "model", "execution", "robustness"))
    data_start, start, oos_start, end = (sample[key] for key in ("data_start", "start", "oos_start", "end"))
    symbols = [*config["universe"], config["risk_free"]]
    asset_count = len(symbols) - 1
    lag = execution["lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost + slippage) / 10_000
    stress = checks["friction_multiplier"]
    if not data_start < start < oos_start < end:
        raise ValueError("Sample dates must be strictly ordered")
    if (len(set(symbols)) != len(symbols) or not all(s.isascii() and s.isalpha() for s in symbols)
            or not 2 <= model["asset_clusters"] < asset_count):
        raise ValueError("Use distinct ETF symbols and fewer asset clusters than universe assets")
    if lag < 1 or min(cost, slippage) < 0 or stress <= 1 or friction * stress >= 1:
        raise ValueError("Use a positive lag, nonnegative execution costs and a feasible cost stress")
    if (not 2 <= model["ensemble_size"] <= model["regime_clusters"]
            or not 1 / model["asset_clusters"] <= model["max_asset_weight"] <= 1
            or not 0 <= model["covariance_shrinkage"] <= 1):
        raise ValueError("Invalid ensemble size, asset weight limit or covariance shrinkage")
    slice_length = model["slice_sessions"]
    lengths = [model["lookback_sessions"], *checks["lookback_sessions"]]
    if (slice_length < 2 or any(length % slice_length or length // slice_length < model["regime_clusters"]
                               for length in lengths)
            or min([model["diversity_penalty"], *checks["diversity_penalty"]]) < 0):
        raise ValueError("Use complete historical slices, enough regimes, and nonnegative diversity penalties")

    raw, fetched_at = fetch_market(symbols, data_start, end)
    dates, overnight, intraday = market_moves(raw, symbols, data_start, end)
    start_row = dates.searchsorted(pd.Timestamp(start))
    split_row = dates.searchsorted(pd.Timestamp(oos_start))
    if not 0 < start_row < split_row - 1 < len(dates) - 2:
        raise ValueError("Need a pre-start close and at least two observations in each period")
    if dates[start_row].date() != start or dates[split_row].date() != oos_start:
        raise ValueError("The configured evaluation boundaries must be present in the source table")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close, cash distributions synthetically "
          "reinvested at ex-date open", flush=True)
    close_returns = overnight * intraday - 1
    risk_free = pd.Series(close_returns[:, -1], index=dates)
    close_returns = close_returns[:, :-1]
    overnight, intraday = overnight[:, :-1], intraday[:, :-1]
    is_rows = slice(None, split_row)
    is_dates, is_overnight, is_intraday = dates[is_rows], overnight[is_rows], intraday[is_rows]
    is_returns, is_risk_free = close_returns[is_rows], risk_free.iloc[is_rows]

    print("ROBUSTNESS (IS ONLY)", flush=True)
    is_targets = monthly_targets(is_dates, is_returns, start_row, model, lag)
    is_default = simulate(is_dates, is_overnight, is_intraday, start_row, is_targets, friction)
    print("IS default: " + json.dumps(metrics(is_default, is_risk_free), allow_nan=False), flush=True)
    trials = 0
    for key in ("lookback_sessions", "diversity_penalty"):
        for value in checks[key]:
            targets = monthly_targets(is_dates, is_returns, start_row, model | {key: value}, lag)
            daily = simulate(is_dates, is_overnight, is_intraday, start_row, targets, friction)
            trials += 1
            print(f"IS {key}={value}: " + json.dumps(metrics(daily, is_risk_free), allow_nan=False), flush=True)
    daily = simulate(is_dates, is_overnight, is_intraday, start_row, is_targets, friction * stress)
    trials += 1
    print(f"IS friction_multiplier={stress}: " + json.dumps(metrics(daily, is_risk_free), allow_nan=False), flush=True)

    targets = monthly_targets(dates, close_returns, start_row, model, lag)
    official = simulate(dates, overnight, intraday, start_row, targets, friction)
    pd.testing.assert_frame_equal(official.iloc[:len(is_default)], is_default, check_exact=True)
    trials += 1
    equal_weights = np.full(asset_count, 1 / asset_count)
    benchmark = simulate(dates, overnight, intraday, start_row, dict.fromkeys(targets, equal_weights), friction)

    split = split_row - start_row
    periods = {"is": slice(None, split), "oos": slice(split, None), "full": slice(None)}
    results = {name: metrics(official.iloc[rows], risk_free) for name, rows in periods.items()}
    benchmarks = {name: metrics(benchmark.iloc[rows], risk_free) for name, rows in periods.items()}
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected opening fills in both periods")
    for name in periods:
        print(f"STRATEGY_{name.upper()}: " + json.dumps(results[name], allow_nan=False))
        print(f"BENCHMARK_{name.upper()} (monthly equal weight): "
              + json.dumps(benchmarks[name], allow_nan=False))

    print("LOOK_AHEAD_CHECK: Prior close windows, next-session-or-later open sizing, "
          "effective-date distributions, split-normalized price relatives, exact IS prefix, IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测 · 待审")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat()},
        **results,
        "benchmark": benchmarks["full"],
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    with threadpool_limits(limits=1):
        main()

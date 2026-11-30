"""Rolling convex mean-variance-skewness-kurtosis allocation for C388.

Paper (CC BY 4.0): Andries Steenkamp (2023), Convex scalarizations of the
mean-variance-skewness-kurtosis problem in portfolio selection.
https://arxiv.org/abs/2302.10573
https://arxiv.org/html/2302.10573
Data source: Yahoo Finance public daily ETF bars and distributions via yfinance.

Research references (ideas only, independently implemented):
highOrderPortfolios (GPL-3.0):
https://github.com/dppalomar/highOrderPortfolios/blob/master/R/MVSK.R
Riskfolio-Lib (BSD-3-Clause):
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb
https://pypi.org/project/riskfolio-lib/
"""

import hashlib
import json
import re
import signal
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).parent
MARKET_TZ = "America/New_York"
SESSIONS_PER_YEAR = 252


def load_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    tickers = [*config["universe"], config["risk_free"]]
    if len(tickers) < 3 or len(set(tickers)) != len(tickers):
        raise ValueError("Use at least two distinct ETFs and a separate BIL series.")
    if config["risk_free"] != "BIL" or any(not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in tickers):
        raise ValueError("Use US-listed ETF symbols and BIL for excess returns.")
    if not config["data_start"] < config["start"] < config["is_end"] < config["end"]:
        raise ValueError("Require data_start < start < is_end < end.")
    if config["rebalance"] != "monthly":
        raise ValueError("Use monthly rebalancing.")
    for field, lower in (("lag_sessions", 1), ("lookback_sessions", 4), ("dividend_cash_lag_sessions", 1)):
        if type(config[field]) is not int or config[field] < lower:
            raise ValueError(f"{field} must be an integer of at least {lower}.")
    if not np.isfinite(config["return_scale"]) or config["return_scale"] <= 0:
        raise ValueError("Use a finite positive return scale.")
    weights = config["moment_weights"]
    if len(weights) != 4 or not np.isclose(sum(weights), 1.0):
        raise ValueError("Provide four default moment coefficients summing to one.")
    skew_weights = config["robustness"]["skew_weights"]
    if len(skew_weights) < 2 or len(set([weights[2], *skew_weights])) != len(skew_weights) + 1:
        raise ValueError("Provide at least two distinct skew sensitivities besides the default.")
    for skew in [weights[2], *skew_weights]:
        coefficients = np.array([weights[0], weights[1], skew, weights[3]])
        if not np.isfinite(coefficients).all() or (coefficients <= 0).any():
            raise ValueError("The four MVSK coefficients must be finite and positive.")
        if 3 * skew**2 > 8 * weights[1] * weights[3]:
            raise ValueError("MVSK coefficients must satisfy Steenkamp's global convexity condition.")
    frictions = np.array([config["cost_bps"], config["slippage_bps"]])
    multiple = config["robustness"]["friction_multiplier"]
    if (not np.isfinite(frictions).all() or (frictions <= 0).any()
            or not np.isfinite(multiple) or not 1 < multiple
            or frictions.sum() * multiple >= 10_000):
        raise ValueError("Use positive fees and slippage with stressed total friction below 100%.")
    return config


# --- DATA FETCH (network) ---
class YahooChart:
    """Give yfinance's history parser an anonymous chart-only transport."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params=None, timeout=10):
        if not url.startswith("https://query2.finance.yahoo.com/v8/finance/chart/"):
            raise ValueError("Only the public Yahoo Finance chart endpoint is enabled.")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo Finance chart returned HTTP {response.status_code}.")
        return response

    cache_get = get


def fetch_data(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = f"yf-chart-1d-unadjusted-with-actions-v1/{','.join(tickers)}/{start}/{end}"
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"prices_{digest}.csv"
    if not snapshot.exists():
        import yfinance as yf
        from yfinance._http import new_session
        from yfinance.scrapers.history import PriceHistory

        yf.config.debug.hide_exceptions = False
        tables = {}
        with new_session() as session:
            transport = YahooChart(session)
            for ticker in tickers:
                table = PriceHistory(transport, ticker, MARKET_TZ, session).history(
                    start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
                    interval="1d", actions=True, auto_adjust=False, repair=False,
                    keepna=True, timeout=12,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily data for {ticker}.")
                tables[ticker] = table
        raw = pd.concat(tables, axis=1, names=["Ticker", "Field"])
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            path = Path(temporary.name)
            try:
                temporary.write(f"# fetched_at={fetched_at}\n".encode())
                temporary.write(raw.to_csv().encode())
                temporary.flush()
                path.replace(snapshot)
            finally:
                path.unlink(missing_ok=True)

    with snapshot.open("rb") as source:
        prefix, separator, fetched_at = source.readline().decode().strip().partition("=")
        if prefix != "# fetched_at" or not separator or datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError("Price snapshot is missing a timezone-aware fetch timestamp.")
        raw = pd.read_csv(source, header=[0, 1], index_col=0)
    return raw, fetched_at


# --- END DATA FETCH ---


def prepare_market(raw, tickers, start, end):
    raw = raw.copy()
    raw.index = pd.to_datetime(raw.index, utc=True).tz_convert(MARKET_TZ).tz_localize(None).normalize()
    raw = raw.sort_index()
    if raw.empty or not raw.index.is_unique:
        raise ValueError("Expected distinct daily session dates.")
    first_quote, last_quote = raw.index[[0, -1]].date
    if not (start <= first_quote <= start + timedelta(days=7) and end - timedelta(days=7) <= last_quote <= end):
        raise ValueError("Daily history does not cover the configured date range.")
    opens = raw.xs("Open", axis=1, level=1).loc[:, tickers]
    closes = raw.xs("Close", axis=1, level=1).loc[:, tickers]
    distributions = raw.xs("Dividends", axis=1, level=1).loc[:, tickers]
    if "Capital Gains" in raw.columns.get_level_values(1):
        gains = raw.xs("Capital Gains", axis=1, level=1).reindex(columns=tickers, fill_value=0.0)
        distributions = distributions + gains
    if any(not np.isfinite(frame.to_numpy()).all() or (frame <= 0).to_numpy().any() for frame in (opens, closes)):
        raise ValueError("Missing or invalid prices on at least one ETF session.")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).to_numpy().any():
        raise ValueError("Missing or invalid distributions on at least one ETF session.")
    return opens, closes, distributions


def solve_mvsk(sample, coefficients):
    mean = sample.mean(axis=0)
    centered = sample - mean
    count, assets = centered.shape
    mean_penalty, variance, skew, fourth = coefficients
    # n - 1 for the variance increases its coefficient in the per-scenario polynomial.
    variance *= count / (count - 1)

    def loss_and_gradient(weights):
        projected = centered @ weights
        squared = projected**2
        loss = -mean_penalty * (mean @ weights) + np.mean(squared * (variance - skew * projected + fourth * squared))
        slope = 2 * variance * projected - 3 * skew * squared + 4 * fourth * squared * projected
        gradient = -mean_penalty * mean + centered.T @ slope / count
        return loss, gradient

    equal = np.full(assets, 1 / assets)
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)}
    result = minimize(
        loss_and_gradient, equal, jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * assets, constraints=budget,
        options={"ftol": 1e-13, "maxiter": 150},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-9:
        raise RuntimeError(f"MVSK solver failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights /= weights.sum()
    _, gradient = loss_and_gradient(weights)
    # Convexity bounds the objective gap by the improvement of the linearization.
    gap = weights @ gradient - gradient.min()
    if not np.isfinite(gap) or gap > 2e-6:
        raise RuntimeError(f"MVSK first-order optimality gap {gap:.3g} exceeds tolerance.")
    return weights


def schedule(signals, first, config, coefficients):
    index = signals.index
    months = index.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    lookback = config["lookback_sessions"]
    lag = config["lag_sessions"]
    targets = {}
    equal = np.full(signals.shape[1], 1 / signals.shape[1])
    for month_start in month_starts:
        signal_index = month_start - 1
        fill_index = signal_index + lag
        if not first <= fill_index < len(index):
            continue
        if signal_index < lookback or index[signal_index] >= index[fill_index]:
            raise ValueError("A fill is missing its full strictly prior close window.")
        window = signals.iloc[signal_index - lookback + 1:signal_index + 1].to_numpy()
        try:
            weights = equal if coefficients is None else solve_mvsk(window, coefficients)
        except RuntimeError as error:
            raise RuntimeError(f"Signal {index[signal_index].date()}: {error}") from error
        targets[fill_index] = weights
    return targets


def fill_at_open(positions, cash, weights, friction):
    capital = float(positions.sum() + cash)
    before = positions / capital

    def budget_error(invested):
        return invested + friction * np.abs(invested * weights - before).sum() - 1

    invested = brentq(budget_error, 0, 1, xtol=1e-14)
    change = capital * invested * weights - positions
    change[np.abs(change) < 1e-10 * capital] = 0.0
    sold = np.maximum(-change, 0.0)
    bought = np.maximum(change, 0.0)
    available = cash + sold.sum() * (1 - friction)
    buying_cost = bought.sum() * (1 + friction)
    if buying_cost > available:
        bought *= available / buying_cost
    cash_left = max(0.0, available - bought.sum() * (1 + friction))
    turnover = (bought.sum() + sold.sum()) / capital
    n_trades = np.count_nonzero(bought + sold)
    return positions - sold + bought, cash_left, turnover, n_trades


def simulate(market, first, targets, friction, distribution_lag):
    opens, closes, distributions = (frame.to_numpy() for frame in market)
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    pending = deque([0.0] * distribution_lag)
    receivables = 0.0
    rows = []
    for i in range(first, len(closes)):
        cash_release = pending.popleft()
        cash += cash_release
        # Ex-date distributions belong to the units held before the opening rebalance.
        accrued = float((positions * (distributions[i] / closes[i - 1])).sum())
        pending.append(accrued)
        receivables += accrued - cash_release
        positions *= opens[i] / closes[i - 1]
        turnover = n_trades = 0
        if i in targets:
            positions, cash, turnover, n_trades = fill_at_open(positions, cash, targets[i], friction)
        positions *= closes[i] / opens[i]
        value = positions.sum() + cash + receivables
        rows.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=market[0].index[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bill_returns):
    daily = daily_results["return"].to_numpy()
    excess = daily - bill_returns.loc[daily_results.index].to_numpy()
    path = np.r_[1.0, np.cumprod(1.0 + daily)]
    annualizer = SESSIONS_PER_YEAR / len(daily)
    vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    root_year = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path[-1]**annualizer - 1),
        "ann_vol": float(vol * root_year),
        "sharpe": float(root_year * daily.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(root_year * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(path / np.maximum.accumulate(path) - 1)),
        "total_return": float(path[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualizer),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bill_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], bill_returns),
        "oos": metrics(daily_results.loc[~in_sample], bill_returns),
        "full": metrics(daily_results, bill_returns),
    }


def main():
    started = time.monotonic()
    config = load_config()
    universe, bill = config["universe"], config["risk_free"]
    tickers = [*universe, bill]
    raw, fetched_at = fetch_data(tickers, config["data_start"], config["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions")
    opens, closes, distributions = prepare_market(raw, tickers, config["data_start"], config["end"])
    market = tuple(frame[universe] for frame in (opens, closes, distributions))
    close_returns = (closes + distributions) / closes.shift(1) - 1
    signals = close_returns[universe] * config["return_scale"]
    bill_returns = close_returns[bill]
    index = signals.index
    first = int(index.searchsorted(pd.Timestamp(config["start"])))
    is_end = pd.Timestamp(config["is_end"])
    is_stop = int(index.searchsorted(is_end, side="right"))
    if first < 1 or is_stop - first < 2 or len(index) - is_stop < 2:
        raise ValueError("Warm-up plus at least two sessions in each evaluation period are required.")
    weights = tuple(config["moment_weights"])
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    cash_lag = config["dividend_cash_lag_sessions"]

    print("ROBUSTNESS (IS ONLY)")
    only_is_signals = signals.iloc[:is_stop]
    only_is_market = tuple(frame.iloc[:is_stop] for frame in market)
    variants = [
        (f"skew_weight={skew:g}", (weights[0], weights[1], skew, weights[3]), friction)
        for skew in config["robustness"]["skew_weights"]
    ]
    multiple = config["robustness"]["friction_multiplier"]
    variants.extend([
        (f"friction_x{multiple:g}", weights, friction * multiple),
        ("mean_variance_only", (*weights[:2], 0.0, 0.0), friction),
    ])
    trial_count = 0
    for label, variant_weights, variant_friction in variants:
        targets = schedule(only_is_signals, first, config, variant_weights)
        results = simulate(only_is_market, first, targets, variant_friction, cash_lag)
        stats = metrics(results, bill_returns.iloc[:is_stop])
        trial_count += 1
        print(f"IS {label} {json.dumps(stats, allow_nan=False)}")

    targets = schedule(signals, first, config, weights)
    daily_results = simulate(market, first, targets, friction, cash_lag)
    trial_count += 1
    official = period_metrics(daily_results, bill_returns, is_end)
    if any(period["n_trades"] == 0 for period in official.values()):
        raise RuntimeError("The official strategy must have fills in IS and OOS.")
    benchmark_targets = schedule(signals, first, config, None)
    benchmark_results = simulate(market, first, benchmark_targets, friction, cash_lag)
    benchmark = period_metrics(benchmark_results, bill_returns, is_end)

    for label in ("is", "oos", "full"):
        print(f"OFFICIAL {label.upper()} {json.dumps(official[label], allow_nan=False)}")
        print(f"BENCHMARK EQUAL_WEIGHT {label.upper()} {json.dumps(benchmark[label], allow_nan=False)}")
    print("LOOKAHEAD_CHECK signal lag: windows end at month-end close; size and fill at the configured later open.")
    print("LOOKAHEAD_CHECK availability: ETF bars and ex-date events enter close estimates; BIL only enters evaluation.")
    print("LOOKAHEAD_CHECK adjustment: split-only price ratios and explicit distributions; fill-day close only marks the result.")
    print("LOOKAHEAD_CHECK IS/OOS: sensitivity uses IS data only; OOS uses rolling windows and fixed default coefficients.")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print(f"ELAPSED_SECONDS: {time.monotonic() - started:.2f}")
    print("STATUS: 已回测 / pending review")

    summary = {
        "strategy": config["strategy"],
        "data_range": {
            "start": index[first].date().isoformat(),
            "is_end": index[is_stop - 1].date().isoformat(),
            "oos_start": index[is_stop].date().isoformat(),
            "end": index[-1].date().isoformat(),
        },
        **official,
        "benchmark": {"name": "monthly equal weight (same ETF universe)", **benchmark["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(summary, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()
    signal.alarm(0)

r"""C561, A Global Optimal Theory of Portfolio beyond R-$\sigma$ Model.

Yifan Liu and Shi-Dong Liang, arXiv (2026), https://arxiv.org/abs/2601.00281
Full text: https://arxiv.org/html/2601.00281
arXiv non-exclusive distribution license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/
References for an independent implementation:
PyPortfolioOpt (MIT), https://github.com/PyPortfolio/PyPortfolioOpt
    Minimum variance with a fully invested long-only constraint.
    https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
    https://pypi.org/project/pyportfolioopt/
nolds (MIT), https://github.com/CSchoel/nolds
    Linear detrended fluctuation analysis and log-scale fitting.
    https://github.com/CSchoel/nolds/blob/main/nolds/measures.py
    https://pypi.org/project/nolds/
Data source: public Yahoo Finance ETF prices and distributions, https://finance.yahoo.com/
    yfinance (Apache-2.0), https://github.com/ranaroussi/yfinance
    Adjustment convention: https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance split-adjusted quotes with causal ex-date total-return factors"


# --- DATA FETCH (network) ---
def download_missing(symbols, start, end, cache_dir):
    from curl_cffi.requests import Session
    import yfinance as yf

    class FinanceSession(Session):
        def request(self, method, url, **options):
            # The public chart endpoint works without the optional Yahoo cookie hosts.
            allowed = ("https://query1.finance.yahoo.com/", "https://query2.finance.yahoo.com/")
            if not url.startswith(allowed):
                raise OSError("Only Yahoo Finance hosts are enabled")
            options["allow_redirects"] = False
            return super().request(method, url, **options)

    yf.set_tz_cache_location(str(cache_dir / "yfinance"))
    yf.config.debug.hide_exceptions = False
    yf.config.network.retries = 0
    with FinanceSession(impersonate="chrome") as session:
        for symbol, cache_path in symbols.items():
            raw = yf.Ticker(symbol, session=session).history(
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                keepna=True,
                repair=False,
                rounding=False,
                timeout=8,
            )
            if raw.empty:
                raise RuntimeError(f"Yahoo Finance returned an empty table for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # Yahoo sends JSON. Preserve the complete table returned by yfinance as CSV.
            payload = raw.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
                temporary_path = Path(temporary.name)
                try:
                    temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    temporary.write(payload)
                    temporary.close()
                    temporary_path.replace(cache_path)
                finally:
                    temporary_path.unlink(missing_ok=True)


def fetch_raw(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {symbol: cache_dir / f"{symbol}_{start}_{end}.csv" for symbol in symbols}
    missing = {symbol: path for symbol, path in paths.items() if not path.is_file()}
    if missing:
        download_missing(missing, start, end, cache_dir)

    raw_tables = {}
    timestamps = []
    for symbol, path in paths.items():
        with path.open("rb") as stream:
            header = stream.readline().decode("utf-8").strip()
            prefix = "# fetched_at="
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix(prefix)))
            raw_tables[symbol] = pd.read_csv(stream, index_col="Date")
    return raw_tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def total_return_prices(raw_tables, benchmark):
    opens = {}
    closes = {}
    for symbol, raw in raw_tables.items():
        dates = pd.DatetimeIndex(pd.to_datetime(raw.index.astype(str).str[:10], format="%Y-%m-%d"))
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid session dates for {symbol}")
        quotes = raw.set_axis(dates)
        open_quote = quotes["Open"]
        close_quote = quotes["Close"]
        price_values = quotes[["Open", "Close"]].to_numpy()
        if not np.isfinite(price_values).all() or (price_values <= 0).any():
            raise ValueError(f"Missing or nonpositive price for {symbol}")

        distributions = quotes["Dividends"] + quotes.get("Capital Gains", 0.0)
        ex_date_ratio = distributions / close_quote.shift(1)
        ex_date_ratio.iloc[0] = 0.0  # Normalization at the first bar.
        if not np.isfinite(ex_date_ratio).all() or (ex_date_ratio < 0).any() or (ex_date_ratio >= 1).any():
            raise ValueError(f"Invalid distribution for {symbol}")

        # Yahoo Open and Close already use the same split basis. Reinvest an ex-date
        # distribution at previous close less the distribution, before repricing at open.
        # The open conversion uses only past closes and announced corporate actions.
        factor = (1.0 - ex_date_ratio).cumprod().rdiv(1.0)
        opens[symbol] = open_quote * factor
        closes[symbol] = close_quote * factor

    sessions = closes[benchmark].index
    for symbol, series in closes.items():
        if not series.index.equals(sessions):
            missing = sessions.difference(series.index)
            extra = series.index.difference(sessions)
            raise ValueError(f"Session coverage differs for {symbol}: missing={list(missing)}, extra={list(extra)}")
    return pd.DataFrame(opens), pd.DataFrame(closes)


def hurst_dfa(log_returns, scales):
    profile = np.cumsum(log_returns - log_returns.mean(axis=0), axis=0)
    fluctuations = []
    for scale in scales:
        n_blocks = len(profile) // scale
        blocks = profile[:n_blocks * scale].reshape(n_blocks, scale, profile.shape[1])
        time = np.arange(scale) - (scale - 1) / 2
        centered = blocks - blocks.mean(axis=1, keepdims=True)
        slopes = np.einsum("t,bta->ba", time, centered) / (time @ time)
        residuals = centered - time[None, :, None] * slopes[:, None, :]
        fluctuations.append(np.sqrt(np.mean(residuals ** 2, axis=(0, 1))))

    fluctuations = np.asarray(fluctuations)
    if not np.isfinite(fluctuations).all() or (fluctuations <= 0).any():
        raise ValueError("DFA needs positive finite fluctuations at every scale")
    log_scales = np.log(scales)
    log_scales -= log_scales.mean()
    return log_scales @ np.log(fluctuations) / (log_scales @ log_scales)


def maximum_score_weights(scores):
    winners = scores == scores.max()
    return winners / winners.sum()


def minimum_variance_weights(returns):
    n_assets = returns.shape[1]
    cov = np.cov(returns, rowvar=False) * SESSIONS_PER_YEAR

    result = minimize(
        lambda weights: weights @ cov @ weights,
        x0=np.full(n_assets, 1.0 / n_assets),
        jac=lambda weights: 2.0 * cov @ weights,
        bounds=[(0.0, 1.0)] * n_assets,
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones(n_assets),
        },
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8 or result.x.min() < -1e-8:
        raise RuntimeError(f"Minimum variance optimization failed: {result.message}")
    weights = np.where(result.x > 1e-10, result.x, 0.0)
    return weights / weights.sum()


def estimate_weights(log_returns, scales, estimator):
    returns = np.expm1(log_returns)
    return_weights = maximum_score_weights(returns.mean(axis=0))
    variance_weights = minimum_variance_weights(returns)
    if estimator == "without_hurst":
        return (return_weights + variance_weights) / 2.0

    hurst_weights = maximum_score_weights(hurst_dfa(log_returns, scales))
    anchors = np.stack([return_weights, variance_weights, hurst_weights])
    if estimator == "incenter":
        side_lengths = np.linalg.norm(anchors[[1, 2, 0]] - anchors[[2, 0, 1]], axis=1)
        if side_lengths.sum() > 0:
            return np.average(anchors, axis=0, weights=side_lengths)
    return anchors.mean(axis=0)


def scheduled_weights(closes, first_signal_from, lookback, lag, scales, estimator):
    log_returns = np.log(closes / closes.shift(1)).to_numpy()
    months = closes.index.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    for signal in first_sessions:
        fill = signal + lag
        if signal < lookback or closes.index[signal] < first_signal_from or fill >= len(closes):
            continue
        window = log_returns[signal - lookback + 1:signal + 1]
        targets[closes.index[fill]] = estimate_weights(window, scales, estimator)
    if not targets:
        raise ValueError("No executable monthly signal. Check the test dates and warm-up")
    return targets


def fill_at_open(positions, cash, prices, weights, cost_rate):
    position_values = positions * prices
    value = cash + position_values.sum()
    deltas = value * weights - position_values
    sells = np.maximum(-deltas, 0.0)
    buys = np.maximum(deltas, 0.0)
    available_cash = cash + sells.sum() * (1.0 - cost_rate)
    required_cash = buys.sum() * (1.0 + cost_rate)
    if required_cash > available_cash:
        buys *= available_cash / required_cash
    cash = available_cash - buys.sum() * (1.0 + cost_rate)
    if cash < -1e-12 * value:
        raise RuntimeError("Open fills exceeded available cash")
    positions = (position_values - sells + buys) / prices
    gross = buys + sells
    return positions, max(cash, 0.0), float(gross.sum() / value), int((gross > 1e-10 * value).sum())


def simulate(opens, closes, targets, cost_rate):
    first_fill = next(iter(targets))
    opens = opens.loc[first_fill:]
    closes = closes.loc[first_fill:]
    positions = np.zeros(closes.shape[1])
    cash = prior_value = 1.0
    rows = []
    for date, at_open, at_close in zip(closes.index, opens.to_numpy(), closes.to_numpy()):
        turnover = 0.0
        trades = 0
        if date in targets:
            positions, cash, turnover, trades = fill_at_open(positions, cash, at_open, targets[date], cost_rate)
        value = cash + positions @ at_close
        rows.append((value / prior_value - 1.0, turnover, trades))
        prior_value = value
    return pd.DataFrame(rows, index=closes.index, columns=["return", "turnover", "trades"])


def period_metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reporting period needs at least two sessions")
    excess = returns - risk_free.loc[returns.index]
    path = (1.0 + returns).cumprod().to_numpy()
    peak = np.maximum.accumulate(np.r_[1.0, path])[1:]
    years = len(returns) / SESSIONS_PER_YEAR
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(path[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None,
        "max_drawdown": float((path / peak - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def reporting_periods(daily_results, risk_free, is_end):
    return {
        "is": period_metrics(daily_results.loc[:is_end], risk_free),
        "oos": period_metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": period_metrics(daily_results, risk_free),
    }


def run_strategy(opens, closes, config, lookback, estimator):
    targets = scheduled_weights(
        closes,
        pd.Timestamp(config["first_signal_from"]),
        lookback,
        config["signal_lag_sessions"],
        config["dfa_scales"],
        estimator,
    )
    cost_rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    return simulate(opens, closes, targets, cost_rate)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_symbol = config["risk_free_proxy"]
    symbols = list(dict.fromkeys([*universe, benchmark, risk_free_symbol]))
    if len(set(universe)) != len(universe) or len(universe) < 2:
        raise ValueError("The universe needs at least two distinct tickers")
    if any(not re.fullmatch(r"[A-Z][A-Z0-9]{0,5}", symbol) for symbol in symbols):
        raise ValueError("Use U.S.-listed ETF ticker symbols")
    start, end = (pd.Timestamp(config[key]).date().isoformat() for key in ("data_start", "data_end_exclusive"))
    is_end = pd.Timestamp(config["is_end"])
    if not pd.Timestamp(start) < pd.Timestamp(config["first_signal_from"]) < is_end < pd.Timestamp(end):
        raise ValueError("The warm-up, signal start, IS split and end dates must be ordered")
    lag = config["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Execution lag must be at least one whole session")
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    if not (0 <= cost_bps and 0 <= slippage_bps and cost_bps + slippage_bps < 10_000):
        raise ValueError("Costs and slippage must be nonnegative and sum to less than 10,000 bps")

    official = (config["lookback_sessions"], config["estimator"])
    alternatives = [(lookback, official[1]) for lookback in config["robustness"]["lookback_sessions"]]
    alternatives += [(official[0], estimator) for estimator in config["robustness"]["estimators"]]
    if len(set([official, *alternatives])) != 1 + len(alternatives):
        raise ValueError("Each robustness case must be distinct")
    scales = config["dfa_scales"]
    if len(set(scales)) < 3 or min(scales) < 3 or 3 * max(scales) > min(case[0] for case in [official, *alternatives]):
        raise ValueError("DFA needs at least three distinct scales with at least three blocks per scale")
    if any(estimator not in {"centroid", "incenter", "without_hurst"} for _, estimator in [official, *alternatives]):
        raise ValueError("Unknown estimator")

    tables, fetched_at = fetch_raw(symbols, start, end)
    opens, closes = total_return_prices(tables, benchmark)
    risk_free = closes[risk_free_symbol].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    print("ROBUSTNESS (IS only)")
    combos_tried = 0
    is_opens = opens.loc[:is_end, universe]
    is_closes = closes.loc[:is_end, universe]
    is_risk_free = risk_free.loc[:is_end]
    for lookback, estimator in alternatives:
        daily_results = run_strategy(is_opens, is_closes, config, lookback, estimator)
        combos_tried += 1
        sensitivity = period_metrics(daily_results, is_risk_free)
        print(f"{lookback} sessions / {estimator} IS metrics", json.dumps(sensitivity, allow_nan=False))

    daily_results = run_strategy(opens[universe], closes[universe], config, *official)
    combos_tried += 1
    metrics = reporting_periods(daily_results, risk_free, is_end)
    if metrics["is"]["n_trades"] == 0 or metrics["oos"]["n_trades"] == 0:
        raise RuntimeError("Expected strategy fills in both IS and OOS")

    cost_rate = (cost_bps + slippage_bps) / 10_000
    benchmark_results = simulate(
        opens[[benchmark]], closes[[benchmark]], {daily_results.index[0]: np.ones(1)}, cost_rate
    )
    benchmark_metrics = reporting_periods(benchmark_results, risk_free, is_end)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(), "end": daily_results.index[-1].date().isoformat()},
        **metrics,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    for period, values in metrics.items():
        print(f"{period.upper()} metrics", json.dumps(values, allow_nan=False))
    for period, values in benchmark_metrics.items():
        print(f"{benchmark} {period.upper()} benchmark", json.dumps(values, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {combos_tried}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

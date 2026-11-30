"""Walk-forward OSCAR asset selection for a long-only ETF portfolio.

Paper (CC BY 4.0): Bae, Jeon, Park, Lee and Kim (2025), A Cholesky
decomposition-based asset selection heuristic for sparse tangent portfolio
optimization. https://arxiv.org/abs/2502.11701
Method and experiments: https://arxiv.org/html/2502.11701v1

Research references, with independent implementation here:
PyPortfolioOpt (MIT), convex maximum Sharpe formulation:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
SparsePortfolioSelection.jl (MIT), explicit mixed-integer cardinality:
https://github.com/ryancorywright/SparsePortfolioSelection.jl/blob/master/src/miop_formulation.jl
https://github.com/ryancorywright/SparsePortfolioSelection.jl/blob/master/LICENSE.md

Data source: Yahoo Finance US ETF daily prices and distributions via yfinance
(Apache-2.0), https://github.com/ranaroussi/yfinance
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.optimize import nnls
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC, distributions reinvested at the ex-date open"


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Return the retrieval timestamp and the raw yfinance daily table."""
    from datetime import datetime, timezone
    from hashlib import sha256
    from io import BytesIO
    from tempfile import NamedTemporaryFile

    class PublicChart:
        """Transport for yfinance's daily parser, limited to the public chart endpoint."""

        def __init__(self, session):
            self.session = session

        def get(self, url, params, timeout):
            if not url.startswith("https://query2.finance.yahoo.com/v8/finance/chart/"):
                raise ValueError(f"Unexpected chart endpoint: {url}")
            response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
            if response.status_code != 200:
                raise RuntimeError(f"Yahoo Finance HTTP {response.status_code} for {url}")
            return response

        cache_get = get

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = sha256(json.dumps([symbols, start, end]).encode()).hexdigest()[:20]
    cache_path = cache_dir / f"yahoo_daily_{key}.csv"
    if not cache_path.exists():
        from yfinance import config as yf_config
        from yfinance._http import new_session
        from yfinance.scrapers.history import PriceHistory

        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        tables = {}
        yf_config.debug.hide_exceptions = False
        with new_session() as session:
            chart = PublicChart(session)
            for symbol in symbols:
                source = PriceHistory(chart, symbol, "America/New_York", session=session)
                table = source.history(
                    start=start, end=end_exclusive, interval="1d", auto_adjust=False,
                    actions=True, repair=False, keepna=True, timeout=12,
                )
                if table.empty:
                    raise ValueError(f"Empty Yahoo Finance history for {symbol}")
                tables[symbol] = table
        raw = pd.concat(tables, names=["Ticker", "Date"])
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # The chart API serves JSON. Preserve the CSV bytes of the returned table.
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as output:
            temp_path = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                output.write(payload)
                output.close()
                temp_path.replace(cache_path)
            finally:
                temp_path.unlink(missing_ok=True)

    header, payload = cache_path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing download timestamp in {cache_path}")
    fetched_at = header[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    return fetched_at, pd.read_csv(BytesIO(payload))
# --- END DATA FETCH ---


def market_moves(raw, symbols):
    """Compute overnight and intraday gross returns from daily prices and actions."""
    dates = pd.to_datetime(raw["Date"], utc=True).dt.tz_convert("America/New_York")
    dates = dates.dt.tz_localize(None).dt.normalize()
    quotes = raw.assign(Date=dates).set_index(["Date", "Ticker"]).unstack("Ticker").sort_index()
    opens = quotes["Open"].loc[:, symbols]
    closes = quotes["Close"].loc[:, symbols]
    distributions = quotes["Dividends"].loc[:, symbols]
    if "Capital Gains" in quotes.columns.get_level_values(0):
        distributions = distributions + quotes["Capital Gains"].loc[:, symbols].fillna(0.0)

    for label, prices in (("Open", opens), ("Close", closes)):
        bad_rows = (~np.isfinite(prices) | (prices <= 0)).any(axis=1)
        if bad_rows.any():
            raise ValueError(f"Missing or invalid {label} in ETF panel on {prices.index[bad_rows][0].date()}")
    if not np.isfinite(distributions).to_numpy().all() or (distributions < 0).to_numpy().any():
        raise ValueError("Missing or invalid distributions in ETF panel")

    # Previous exposure alone earns the ex-date distribution. The amount is
    # modeled as reinvested at the open, using only data available at that time.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def oscar_weights(returns, risk_free, selection_size, shrinkage):
    excess_mean = returns.mean(axis=0) - risk_free.mean()
    covariance = np.atleast_2d(np.cov(returns, rowvar=False, ddof=1))
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    lower = np.linalg.cholesky(covariance)

    # If w is proportional to inv(covariance) @ excess_mean, L.T @ w is
    # proportional to solve(L, excess_mean). Sort stably in config order.
    scores = solve_triangular(lower, excess_mean, lower=True)
    selected = np.argsort(-np.abs(scores), kind="stable")[:selection_size]
    weights = np.zeros(returns.shape[1])
    if excess_mean[selected].max() <= 0:
        return weights

    # NNLS minimizes x.T @ covariance @ x / 2 - excess_mean.T @ x, x >= 0.
    # Its nonzero minimizer has the long-only maximum Sharpe direction.
    subset_lower = np.linalg.cholesky(covariance[np.ix_(selected, selected)])
    subset_scores = solve_triangular(subset_lower, excess_mean[selected], lower=True)
    direction, _ = nnls(subset_lower.T, subset_scores)
    weights[selected] = direction / direction.sum()
    return weights


def rebalance(positions, cash, weights, friction):
    """Move toward target weights at the open with sells funding capped buys."""
    value = cash + positions.sum()
    desired_changes = weights * value - positions
    sales = np.maximum(-desired_changes, 0.0)
    buys = np.maximum(desired_changes, 0.0)
    cash += sales.sum() * (1 - friction)
    desired_buys = buys.sum()
    if desired_buys > 0:
        buys *= min(1.0, cash / ((1 + friction) * desired_buys))
    cash -= buys.sum() * (1 + friction)
    if cash < -value * 1e-12:
        raise RuntimeError("Purchases exceeded cash after costs")
    cash = max(cash, 0.0)
    turnover = (sales.sum() + buys.sum()) / value
    trades = np.count_nonzero(sales + buys > value * 1e-12)
    return positions - sales + buys, cash, turnover, trades


def simulate(overnight, intraday, risk_free, config, passive=False):
    dates = overnight.index
    start_row = dates.searchsorted(config["start"])
    close_returns = (overnight * intraday - 1).to_numpy()
    overnight_values = overnight.to_numpy()
    intraday_values = intraday.to_numpy()
    risk_free_values = risk_free.to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    previous_value = 1.0
    lag = config["signal_lag_sessions"]
    lookback = config["lookback_sessions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    daily = []
    if not lookback + lag <= start_row < len(dates):
        raise ValueError("Insufficient history for the configured start and window")

    for row in range(start_row, len(dates)):
        positions *= overnight_values[row]
        turnover, trades = 0.0, 0
        target = None
        signal_row = row - lag
        if passive:
            if row == start_row:
                target = np.ones(1)
        elif dates[signal_row].month != dates[signal_row + 1].month:
            # A month boundary is known from the exchange calendar. Use only
            # close returns through the earlier session, then fill at this open.
            window = slice(signal_row - lookback + 1, signal_row + 1)
            target = oscar_weights(
                close_returns[window], risk_free_values[window],
                config["selection_size"], config["diagonal_shrinkage"],
            )
        if target is not None:
            positions, cash, turnover, trades = rebalance(positions, cash, target, friction)

        positions *= intraday_values[row]
        value = cash + positions.sum()
        daily.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily, index=dates[start_row:], columns=["return", "turnover", "n_trades"])


def sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(returns.mean() / deviation * np.sqrt(SESSIONS_PER_YEAR)) if deviation > 0 else None


def metrics(daily, risk_free):
    returns = daily["return"]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    end_value = growth[-1]
    return {
        "cagr": float(end_value ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[returns.index]),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(end_value - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, risk_free, split):
    before_split = daily.index < pd.Timestamp(split)
    if min(before_split.sum(), (~before_split).sum()) < 2:
        raise ValueError("Both IS and OOS need at least two sessions")
    return {
        "is": metrics(daily.loc[before_split], risk_free),
        "oos": metrics(daily.loc[~before_split], risk_free),
        "full": metrics(daily, risk_free),
    }


def validate_config(config):
    symbols = config["universe"] + [config["benchmark"], config["risk_free_proxy"]]
    if len(set(symbols)) != len(symbols) or not config["universe"]:
        raise ValueError("List distinct universe, benchmark and risk-free symbols")
    if not all(symbol.isascii() and symbol.isalpha() and symbol.isupper() for symbol in symbols):
        raise ValueError("Expected uppercase US ETF symbols")
    if not config["data_start"] < config["start"] < config["oos_start"] <= config["end"]:
        raise ValueError("Expected data_start < start < oos_start <= end")
    if type(config["signal_lag_sessions"]) is not int or config["signal_lag_sessions"] < 1:
        raise ValueError("Signals must precede fills by at least one session")
    variants = [config] + [config | override for override in config["robustness"]]
    for settings in variants:
        if (type(settings["lookback_sessions"]) is not int
                or settings["lookback_sessions"] < max(2, len(config["universe"]))):
            raise ValueError("Expected a lookback at least as large as the universe")
        if (type(settings["selection_size"]) is not int
                or not 1 <= settings["selection_size"] <= len(config["universe"])):
            raise ValueError("Selection size is outside the universe")
        if not 0 < settings["diagonal_shrinkage"] <= 1:
            raise ValueError("Diagonal shrinkage must be positive and at most one")
        cost, slip = settings["cost_bps"], settings["slippage_bps"]
        if not (cost >= 0 and slip >= 0 and cost + slip < 10_000):
            raise ValueError("Invalid transaction frictions")
    return symbols


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    symbols = validate_config(config)
    fetched_at, raw = fetch_prices(symbols, config["data_start"], config["end"])
    overnight, intraday = market_moves(raw, symbols)
    risk_free_symbol = config["risk_free_proxy"]
    risk_free = overnight[risk_free_symbol] * intraday[risk_free_symbol] - 1
    universe = config["universe"]
    benchmark = config["benchmark"]
    split = config["oos_start"]

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    daily = simulate(overnight[universe], intraday[universe], risk_free, config)
    official = period_metrics(daily, risk_free, split)
    if official["full"]["n_trades"] == 0:
        raise RuntimeError("The official backtest recorded no trades")
    passive = simulate(overnight[[benchmark]], intraday[[benchmark]], risk_free, config, passive=True)
    benchmark_results = {"ticker": benchmark} | period_metrics(passive, risk_free, split)

    for period, values in official.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark_results, allow_nan=False)}")

    print("ROBUSTNESS: IS only, one change at a time")
    in_sample = overnight.index < pd.Timestamp(split)
    trials = 1
    for override in config["robustness"]:
        daily_is = simulate(
            overnight.loc[in_sample, universe], intraday.loc[in_sample, universe],
            risk_free.loc[in_sample], config | override,
        )
        trials += 1
        print(json.dumps({"change": override, "is": metrics(daily_is, risk_free)}, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    start, end = daily.index[[0, -1]]
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": start.date().isoformat(), "end": end.date().isoformat()},
        **official,
        "benchmark": benchmark_results,
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

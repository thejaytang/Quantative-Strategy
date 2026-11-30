"""C616 research backtest for signed correlation network balance.

Paper: Local and Global Balance in Financial Correlation Networks: an Application
to Investment Decisions, Paolo Bartesaghi, Rosanna Grassi, Pierpaolo Uberti (2025).
https://arxiv.org/abs/2512.10606 and https://arxiv.org/html/2512.10606v1
arXiv perpetual non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Research references (no code copied):
- https://github.com/fernandodiazdiaz/Global_balance-and_Systemic_Risk
  (no code license stated). Companion implementation of the trace and node ratios.
- https://github.com/sztal/msb (MIT, https://github.com/sztal/msb/blob/master/LICENSE).
  Spectral approximation of truncated exponential diagonals and traces.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), public ETF daily bars
and distributions. yfinance, Apache-2.0:
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized Open and Close, yfinance auto_adjust=False; "
    "ex-date distributions incorporated separately"
)


# --- DATA FETCH (network) ---
def download_yahoo(symbols, start, exclusive_end, cache_dir):
    import yfinance as yf
    from curl_cffi import Session

    chart_prefixes = (
        "https://query1.finance.yahoo.com/v8/finance/chart/",
        "https://query2.finance.yahoo.com/v8/finance/chart/",
    )
    deadline = monotonic() + 300

    class YahooChartSession(Session):
        def request(self, method, url, *args, **kwargs):
            if method.upper() != "GET" or not url.startswith(chart_prefixes):
                raise ConnectionError("Only public Yahoo Finance chart downloads are enabled")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError("Yahoo Finance download time budget expired")
            kwargs["timeout"] = min(10, remaining)
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    yf.set_tz_cache_location(str(cache_dir))
    yf.config.network.retries = 0
    with YahooChartSession(impersonate="chrome") as session:
        return yf.download(
            symbols, start=start, end=exclusive_end, interval="1d", auto_adjust=False,
            actions=True, repair=False, keepna=True, ignore_tz=True, threads=False,
            progress=False, timeout=10, session=session, multi_level_index=True,
        )


def fetch_raw_table(symbols, first_date, last_date):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = first_date.date().isoformat()
    exclusive_end = (last_date + pd.Timedelta(days=1)).date().isoformat()
    ticker_key = "-".join(sorted(symbols))
    snapshot = cache_dir / f"yahoo_{ticker_key}_{start}_{exclusive_end}.csv"
    if not snapshot.is_file():
        with TemporaryDirectory(dir=cache_dir) as staging_dir:
            staging = Path(staging_dir)
            raw = download_yahoo(symbols, start, exclusive_end, staging)
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned no daily bars")
            for symbol in symbols:
                for field in ("Open", "Close", "Dividends", "Stock Splits"):
                    if (field, symbol) not in raw or raw[field, symbol].isna().any():
                        raise RuntimeError(f"Incomplete Yahoo Finance {field} for {symbol}")

            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            temporary = staging / snapshot.name
            # Yahoo serves JSON. Preserve the complete yfinance table as CSV before preprocessing.
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            temporary.write_bytes(f"# fetched_at={fetched_at}\n".encode("ascii") + csv_bytes)
            temporary.replace(snapshot)

    with snapshot.open("rb") as source:
        prefix = b"# fetched_at="
        header = source.readline()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = datetime.fromisoformat(header[len(prefix):].decode("ascii").strip())
        if fetched_at.tzinfo is None:
            raise ValueError(f"Missing time zone in {snapshot} fetch timestamp")
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at.isoformat()
# --- END DATA FETCH ---


def validate_parameters(config):
    for key in ("lookback_sessions", "rebalance_every_sessions", "signal_lag_sessions",
                "distribution_cash_delay_days"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    if config["lookback_sessions"] <= len(config["universe"]):
        raise ValueError("The return window must exceed the number of ETF series")
    for key in ("global_balance_min", "local_gap_min"):
        if not 0 < config[key] < 1:
            raise ValueError(f"{key} must be between zero and one")
    for key in ("cost_bps", "slippage_bps"):
        if not 0 < config[key] < 10_000:
            raise ValueError(f"{key} must be positive and below 10,000 bps")


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    date_keys = ("data_start", "backtest_start", "is_end", "backtest_end")
    for key in date_keys:
        config[key] = pd.Timestamp(config[key])
    data_start, start, cutoff, end = (config[key] for key in date_keys)
    if not data_start < start < cutoff < end:
        raise ValueError("The warm-up, start, IS cutoff and end must be in chronological order")
    universe = config["universe"]
    symbols = [*universe, config["risk_free_ticker"]]
    if (len(universe) < 3 or len(set(symbols)) != len(symbols)
            or any(not re.fullmatch(r"[A-Z]{1,8}", symbol) for symbol in symbols)):
        raise ValueError("Use at least three distinct plain-letter ETF tickers plus the cash proxy")
    if config["risk_free_ticker"] != "BIL":
        raise ValueError("This implementation uses BIL for excess Sharpe")
    if not np.isfinite(config["starting_cash"]) or config["starting_cash"] <= 0:
        raise ValueError("Starting cash must be finite and positive")
    validate_parameters(config)

    variant_keys = ("global_balance_min", "local_gap_min", "lookback_sessions",
                    "cost_bps", "slippage_bps")
    combinations = {tuple(config[key] for key in variant_keys)}
    for name, overrides in config["robustness"].items():
        if not overrides or set(overrides) - set(variant_keys):
            raise ValueError(f"Unsupported sensitivity parameters for {name}")
        variant = config | overrides
        validate_parameters(variant)
        combination = tuple(variant[key] for key in variant_keys)
        if combination in combinations:
            raise ValueError(f"Repeated sensitivity parameters for {name}")
        combinations.add(combination)
    return config


def prepare_prices(raw, symbols, first_date, last_date):
    dates = raw.index
    if not isinstance(dates, pd.DatetimeIndex) or not dates.is_monotonic_increasing:
        raise ValueError("The Yahoo snapshot must have chronological dates")
    if (raw.empty or not dates.is_unique or dates[0] < first_date or dates[-1] > last_date
            or (dates[0] - first_date).days > 7 or (last_date - dates[-1]).days > 7):
        raise ValueError("Yahoo snapshot dates do not cover the requested range")

    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    dividends = raw["Dividends"].loc[:, symbols]
    splits = raw["Stock Splits"].loc[:, symbols]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = dividends + raw["Capital Gains"].reindex(columns=symbols, fill_value=0)
    else:
        distributions = dividends
    for label, panel, lower_bound in (
        ("Open", opens, np.finfo(float).tiny), ("Close", closes, np.finfo(float).tiny),
        ("distributions", distributions, 0.0), ("Stock Splits", splits, 0.0),
    ):
        values = panel.to_numpy(dtype=float)
        invalid = ~np.isfinite(values) | (values < lower_bound)
        if invalid.any():
            row, col = np.argwhere(invalid)[0]
            raise ValueError(f"Invalid {label} for {symbols[col]} on {dates[row].date()}")
    return opens, closes, distributions


def exponential_diagonal(matrix):
    eigenvalues, eigenvectors = np.linalg.eigh(matrix)
    return np.square(eigenvectors) @ np.exp(eigenvalues)


def balance_scores(correlation):
    signed = exponential_diagonal(correlation)
    unsigned = exponential_diagonal(np.abs(correlation))
    return signed.sum() / unsigned.sum(), signed / unsigned


def signal_targets(log_returns, first_fill, config):
    lookback = config["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    step = config["rebalance_every_sessions"]
    if first_fill - lag - lookback + 1 < 1:
        raise ValueError("Insufficient close history for the first lagged signal")

    daily_log_returns = log_returns.to_numpy()
    n_assets = daily_log_returns.shape[1]
    equal_weights = np.full(n_assets, 1.0 / n_assets)
    targets = {}
    for fill_row in range(first_fill, len(log_returns), step):
        signal_row = fill_row - lag
        window = daily_log_returns[signal_row - lookback + 1:signal_row + 1]
        if np.any(np.ptp(window, axis=0) == 0):
            raise ValueError(f"Constant return series at {log_returns.index[signal_row].date()}")
        correlation = np.corrcoef(window, rowvar=False)
        global_balance, local_balance = balance_scores(correlation)
        selected = (global_balance - local_balance) >= config["local_gap_min"]
        if global_balance >= config["global_balance_min"] and selected.any():
            targets[fill_row - first_fill] = selected / selected.sum()
        else:
            targets[fill_row - first_fill] = equal_weights
    return targets


def fill_at_open(positions, cash, opening, weights, commission, slippage):
    current_values = positions * opening
    liquid_value = cash + current_values.sum()
    changes = weights * liquid_value - current_values
    tolerance = liquid_value * 1e-12
    sales = np.where(changes < -tolerance, -changes, 0.0)
    purchases = np.where(changes > tolerance, changes, 0.0)
    cash += sales.sum() * (1 - slippage) * (1 - commission)
    debit = purchases.sum() * (1 + slippage) * (1 + commission)
    if debit > 0:
        cash_used = min(debit, cash)
        purchases *= cash_used / debit
        cash -= cash_used
    positions = np.maximum(positions - sales / opening, 0.0) + purchases / opening
    turnover = (sales.sum() + purchases.sum()) / liquid_value
    fills = np.count_nonzero(sales) + np.count_nonzero(purchases)
    return positions, cash, turnover, fills


def simulate(opens, closes, distributions, targets, config):
    dates = opens.index
    opens, closes, distributions = (panel.to_numpy() for panel in (opens, closes, distributions))
    positions = np.zeros(opens.shape[1])
    cash = previous_value = float(config["starting_cash"])
    receivables = 0.0
    payments = np.zeros(len(dates) + 1)
    wait = pd.Timedelta(days=config["distribution_cash_delay_days"])
    payment_rows = dates.searchsorted(dates + wait)
    commission = config["cost_bps"] / 10_000
    slippage = config["slippage_bps"] / 10_000

    records = []
    for row in range(len(dates)):
        cash += payments[row]
        receivables -= payments[row]
        distribution = positions @ distributions[row]
        receivables += distribution
        payments[payment_rows[row]] += distribution

        turnover, fills = 0.0, 0
        if row in targets:
            positions, cash, turnover, fills = fill_at_open(
                positions, cash, opens[row], targets[row], commission, slippage,
            )
        closing_value = cash + receivables + positions @ closes[row]
        if cash < 0 or not np.isfinite(closing_value) or closing_value <= 0:
            raise ArithmeticError(f"Invalid simulated state on {dates[row].date()}")
        records.append((closing_value / previous_value - 1, turnover, fills))
        previous_value = closing_value
    return pd.DataFrame(records, index=dates, columns=["daily_return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["daily_return"]
    if len(returns) < 2 or not risk_free.index.equals(returns.index) or risk_free.isna().any():
        raise ValueError("At least two strategy and matched BIL observations are required")
    excess = returns - risk_free
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    values = np.r_[1.0, np.cumprod(1 + returns.to_numpy())]
    drawdown = values / np.maximum.accumulate(values) - 1
    vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annualization * vol),
        "sharpe": float(annualization * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualization * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": float(values[-1] - 1),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, cutoff):
    within_sample = daily_results.index <= cutoff
    return {
        "is": metrics(daily_results.loc[within_sample], risk_free.loc[within_sample]),
        "oos": metrics(daily_results.loc[~within_sample], risk_free.loc[~within_sample]),
        "full": metrics(daily_results, risk_free),
    }


def main():
    config = read_config()
    universe = config["universe"]
    cash_proxy = config["risk_free_ticker"]
    symbols = [*universe, cash_proxy]
    first_date, last_date = config["data_start"], config["backtest_end"]
    raw, fetched_at = fetch_raw_table(symbols, first_date, last_date)
    opens, closes, distributions = prepare_prices(raw, symbols, first_date, last_date)
    total_returns = (closes + distributions).div(closes.shift(1)) - 1
    log_returns = np.log1p(total_returns[universe])
    first_fill = opens.index.searchsorted(config["backtest_start"])
    dates = opens.index[first_fill:]
    cutoff = config["is_end"]
    risk_free = total_returns.loc[dates, cash_proxy]
    prices = tuple(panel.loc[dates, universe] for panel in (opens, closes, distributions))

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    trials = 0
    within_sample = dates <= cutoff
    is_prices = tuple(panel.loc[within_sample] for panel in prices)
    is_risk_free = risk_free.loc[within_sample]
    is_log_returns = log_returns.loc[:cutoff]
    for name, overrides in config["robustness"].items():
        variant = config | overrides
        variant_targets = signal_targets(is_log_returns, first_fill, variant)
        variant_results = simulate(*is_prices, variant_targets, variant)
        stats = metrics(variant_results, is_risk_free)
        concentration_events = sum(np.count_nonzero(w) < len(universe) for w in variant_targets.values())
        print(f"  {name} {json.dumps(overrides)}: {json.dumps(stats, allow_nan=False)}"
              f" concentration_rebalances={concentration_events}")
        trials += 1

    targets = signal_targets(log_returns, first_fill, config)
    official = simulate(*prices, targets, config)
    trials += 1
    even = np.full(len(universe), 1.0 / len(universe))
    baseline = simulate(*prices, dict.fromkeys(targets, even), config)
    strategy_stats = period_metrics(official, risk_free, cutoff)
    benchmark_stats = period_metrics(baseline, risk_free, cutoff)
    concentration_dates = [dates[row] for row, w in targets.items() if np.count_nonzero(w) < len(universe)]
    is_events = sum(day <= cutoff for day in concentration_dates)
    oos_events = len(concentration_dates) - is_events
    print(f"CONCENTRATION_REBALANCES: IS={is_events} OOS={oos_events} FULL={len(concentration_dates)}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_stats[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_stats[period], allow_nan=False)}")
    if not strategy_stats["full"]["n_trades"]:
        raise RuntimeError("The official simulation produced no fills")

    result = {
        "strategy": config["strategy"],
        "data_range": [dates[0].date().isoformat(), dates[-1].date().isoformat()],
        **strategy_stats,
        "benchmark": {"name": "same_universe_equal_weight", **benchmark_stats["full"]},
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测")
    print("REVIEW: 待审")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

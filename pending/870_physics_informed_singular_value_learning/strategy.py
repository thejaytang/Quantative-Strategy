"""Research backtest for C541.

Efstratios Manolakis, Christian Bongiorno, Rosario Nunzio Mantegna (2026),
Physics-Informed Singular-Value Learning for Cross-Covariances Forecasting
in Financial Markets. https://arxiv.org/abs/2601.07687
Full text: https://arxiv.org/html/2601.07687v4 (arXiv perpetual non-exclusive license).
CRIENet (MIT): https://github.com/bongiornoc/CrossRIEnet and https://pypi.org/project/crienet/
BBP simulation reference (no license declared; read only):
https://github.com/CFMTech/Optimal_cleaning_for_singular_values_of_cross-covariance_matrices
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(Apache-2.0, https://github.com/ranaroussi/yfinance).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import signal

import numpy as np
import pandas as pd
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import isotonic_regression, minimize
import yaml


# --- DATA FETCH (network) ---
class YahooChart:
    """Use yfinance's history parser with the public, cookie-free chart route."""

    def __init__(self, session):
        self.session = session

    def get(self, url, params, timeout):
        chart_routes = (
            "https://query1.finance.yahoo.com/v8/finance/chart/",
            "https://query2.finance.yahoo.com/v8/finance/chart/",
        )
        if not url.startswith(chart_routes):
            raise ValueError(f"Unexpected Yahoo chart route: {url}")
        response = self.session.get(
            url, params=params, timeout=timeout, allow_redirects=False
        )
        if response.status_code != 200:
            raise RuntimeError(f"Yahoo chart returned HTTP {response.status_code}: {url}")
        return response

    cache_get = get


def download_price_table(symbols, start, end_exclusive):
    from yfinance import config as yf_config
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    tables = {}
    with new_session() as session:
        chart = YahooChart(session)
        for symbol in symbols:
            history = PriceHistory(chart, symbol, "America/New_York", session)
            hide_exceptions = yf_config.debug.hide_exceptions
            try:
                yf_config.debug.hide_exceptions = False
                raw = history.history(
                    start=start,
                    end=end_exclusive,
                    interval="1d",
                    auto_adjust=False,
                    actions=True,
                    repair=False,
                    keepna=True,
                    timeout=15,
                )
            finally:
                yf_config.debug.hide_exceptions = hide_exceptions
            if raw.empty:
                raise ValueError(f"No Yahoo daily history for {symbol}")
            tables[symbol] = raw
    return pd.concat(tables, names=["Ticker", "Date"])


def load_price_table(config):
    universe = config["universe"]
    symbols = sorted([*universe["replication"], *universe["target"], universe["risk_free"]])
    start = config["dates"]["data_start"]
    end_exclusive = str((pd.Timestamp(config["dates"]["end"]) + pd.Timedelta(days=1)).date())
    request_key = sha256(",".join(symbols).encode("ascii")).hexdigest()[:16]
    cache = Path("data_cache") / f"yahoo_daily_{start}_{end_exclusive}_{request_key}.csv"
    if not cache.exists():
        table = download_price_table(symbols, start, end_exclusive)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cache.parent.mkdir(exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="wb", dir=cache.parent, suffix=".tmp", delete=False
            ) as output:
                temporary = Path(output.name)
                output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                output.write(table.to_csv().encode("utf-8"))
            temporary.replace(cache)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    with cache.open("rb") as source:
        prefix = b"# fetched_at="
        header = source.readline()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache}")
        fetched_at = header[len(prefix):].decode("ascii").strip()
        datetime.fromisoformat(fetched_at)
        return pd.read_csv(source), fetched_at
# --- END DATA FETCH ---


@dataclass
class Prices:
    opens: pd.DataFrame
    closes: pd.DataFrame
    adjusted_closes: pd.DataFrame
    distributions: pd.DataFrame


def prepare_prices(raw, assets, risk_free, dates):
    table = raw.assign(
        Date=pd.to_datetime(raw["Date"], utc=True)
        .dt.tz_convert("America/New_York")
        .dt.tz_localize(None)
        .dt.normalize()
    )
    panel = table.set_index(["Date", "Ticker"]).unstack("Ticker").sort_index()
    sessions = panel["Close"][assets].loc[dates["data_start"]:dates["end"]].index
    reporting_sessions = sessions[sessions >= dates["start"]]
    if reporting_sessions.empty or reporting_sessions[-1] != pd.Timestamp(dates["end"]):
        raise ValueError("Price history does not reach the configured last session")

    def field(name):
        values = panel[name].loc[sessions, [*assets, risk_free]]
        risky = values[assets].to_numpy()
        reference = values.loc[reporting_sessions, risk_free].to_numpy()
        if not np.isfinite(risky).all() or not np.isfinite(reference).all():
            raise ValueError(f"Missing or non-finite {name} in the required daily panel")
        if name in ("Open", "Close", "Adj Close") and min(risky.min(), reference.min()) <= 0:
            raise ValueError(f"Nonpositive {name} in daily price history")
        return values

    return Prices(
        field("Open"),
        field("Close"),
        field("Adj Close"),
        field("Dividends") + field("Capital Gains"),
    )


def correlation(sample):
    vol = sample.std(axis=0, ddof=1)
    if np.any(vol <= 0):
        raise ValueError("Nonpositive sample volatility")
    standardized = (sample - sample.mean(axis=0)) / vol
    return standardized.T @ standardized / (len(sample) - 1), vol


def tracking_weights(sample, n_replication, target_weights, model):
    empirical, vol = correlation(sample)
    cross = empirical[:n_replication, n_replication:]
    blend = model["spectral_blend"]
    if blend:
        left, singular, right_t = np.linalg.svd(cross, full_matrices=False)
        block_days = model["validation_days"]
        first_block = len(sample) - model["validation_blocks"] * block_days
        projected = []
        for start in range(first_block, len(sample), block_days):
            before, _ = correlation(sample[:start])
            observed, _ = correlation(sample[start:start + block_days])
            fold_left, _, fold_right_t = np.linalg.svd(
                before[:n_replication, n_replication:], full_matrices=False
            )
            fold_cross = observed[:n_replication, n_replication:]
            projected.append(np.diag(fold_left.T @ fold_cross @ fold_right_t.T))
        ordered = isotonic_regression(np.mean(projected, axis=0), increasing=False).x
        cleaned = (1 - blend) * singular + blend * np.clip(ordered, 0, singular)
        cross = (left * cleaned) @ right_t

    ridge = model["marginal_shrinkage"]
    corr_x = (1 - ridge) * empirical[:n_replication, :n_replication] + ridge * np.eye(n_replication)
    corr_y = (1 - ridge) * empirical[n_replication:, n_replication:] + ridge * np.eye(len(target_weights))
    root_x = cholesky(corr_x, lower=True)
    root_y = cholesky(corr_y, lower=True)
    left_whitened = solve_triangular(root_x, cross, lower=True)
    whitened = solve_triangular(root_y, left_whitened.T, lower=True).T
    max_canonical = np.linalg.svd(whitened, compute_uv=False)[0]
    cross /= max(1.0, max_canonical / (1.0 - 1e-8))

    vol_x = vol[:n_replication]
    cov_x = corr_x * np.outer(vol_x, vol_x)
    target_cov = vol_x * (cross @ (vol[n_replication:] * target_weights))
    variance_scale = np.mean(vol_x ** 2)
    cov_x /= variance_scale
    target_cov /= variance_scale

    def objective(weights):
        return weights @ (cov_x @ weights - 2 * target_cov)

    def gradient(weights):
        return 2 * (cov_x @ weights - target_cov)

    ones = np.ones(n_replication)
    result = minimize(
        objective,
        ones / n_replication,
        jac=gradient,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n_replication,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: ones},
        options={"ftol": 1e-12},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8 or result.x.min() < -1e-8:
        raise RuntimeError(f"Tracking optimization failed: {result.message}")
    weights = np.maximum(result.x, 0)
    return weights / weights.sum()


def rebalance_sessions(index, start):
    active = index[index >= start]
    return active[~active.to_period("M").duplicated()]


def build_targets(returns, fill_sessions, n_replication, target_weights, model, lag):
    lookback = model["lookback_days"]
    targets = {}
    for fill_index in returns.index.get_indexer(fill_sessions):
        signal_end = fill_index - lag + 1
        signal_start = signal_end - lookback
        if signal_start < 1:
            raise ValueError("Insufficient daily warmup for lag and lookback")
        sample = returns.iloc[signal_start:signal_end].to_numpy()
        targets[returns.index[fill_index]] = tracking_weights(
            sample, n_replication, target_weights, model
        )
    return targets


def rebalance_at_open(positions, cash, price, weights, friction):
    current_values = positions * price
    available = cash + current_values.sum()

    def trade_for(invested):
        desired = invested * weights
        changes = np.abs(desired - current_values)
        remaining_cash = (available - desired.sum()) - friction * changes.sum()
        return desired, changes, remaining_cash

    # Find the largest allocation whose buys and friction are funded by cash and sells.
    low, high = 0.0, available
    for _ in range(48):
        middle = (low + high) / 2
        if trade_for(middle)[2] >= 0:
            low = middle
        else:
            high = middle
    desired, changes, remaining_cash = trade_for(low)
    if remaining_cash < 0:
        raise RuntimeError("Negative cash after open rebalance")
    return desired / price, remaining_cash, changes


def simulate(prices, sessions, assets, targets, execution):
    opens = prices.opens.loc[sessions, assets].to_numpy()
    closes = prices.closes.loc[sessions, assets].to_numpy()
    distributions = prices.distributions.loc[sessions, assets].to_numpy()
    delay = execution["distribution_delay_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10000
    positions = np.zeros(len(assets))
    cash = previous_value = execution["initial_value"]
    due = np.zeros(len(sessions) + delay)
    receivables = 0.0
    daily_results = []
    for day, stamp in enumerate(sessions):
        earned = positions @ distributions[day]
        due[day + delay] = earned
        cash += due[day]
        receivables += earned - due[day]
        turnover = 0.0
        trades = 0
        if stamp in targets:
            open_value = cash + positions @ opens[day] + receivables
            positions, cash, changes = rebalance_at_open(
                positions, cash, opens[day], targets[stamp], friction
            )
            turnover = changes.sum() / open_value
            trades = np.count_nonzero(changes > 1e-10 * open_value)
        end_value = cash + positions @ closes[day] + receivables
        daily_results.append((end_value / previous_value - 1, turnover, trades))
        previous_value = end_value
    return pd.DataFrame(daily_results, index=sessions, columns=["return", "turnover", "trades"])


def metrics(daily, risk_free):
    returns = daily["return"]
    values = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annual = 252

    def sharpe(series):
        vol = series.std(ddof=1)
        return float(series.mean() / vol * np.sqrt(annual)) if vol > 0 else None

    return {
        "cagr": float(values[-1] ** (annual / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(annual)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[returns.index]),
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily["turnover"].mean() * annual),
        "n_trades": int(daily["trades"].sum()),
    }


def print_json(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe, dates = config["universe"], config["dates"]
    replication, target = universe["replication"], universe["target"]
    risk_symbol = universe["risk_free"]
    assets = replication + target
    if not replication or not target or len(set([*assets, risk_symbol])) != len(assets) + 1:
        raise ValueError("Replication and target groups must be nonempty and all symbols disjoint")
    if not (dates["data_start"] < dates["start"] <= dates["is_end"] < dates["end"]):
        raise ValueError("Dates must be ordered from warmup through IS and OOS")
    execution, model = config["execution"], config["model"]
    lag = execution["lag_sessions"]
    if lag < 1 or execution["distribution_delay_sessions"] < 1 or execution["initial_value"] <= 0:
        raise ValueError("Execution requires positive lag, distribution delay and capital")

    cases = [("official", model, execution)]
    for case in config["robustness"]:
        overrides = {key: value for key, value in case.items() if key != "name"}
        if not overrides.keys() <= (model.keys() | execution.keys()) - {
            "lag_sessions", "distribution_delay_sessions", "initial_value"
        }:
            raise ValueError(f"Unknown robustness override in {case['name']}")
        case_model = {key: overrides.get(key, value) for key, value in model.items()}
        case_execution = {key: overrides.get(key, value) for key, value in execution.items()}
        cases.append((case["name"], case_model, case_execution))

    for name, spec, fills in cases:
        block_days = spec["validation_days"]
        block_count = spec["validation_blocks"]
        fees = [fills["cost_bps"], fills["slippage_bps"]]
        if (
            block_days < 2
            or block_count < 1
            or spec["lookback_days"] - block_count * block_days < 2
            or not 0 <= spec["spectral_blend"] <= 1
            or not 0 < spec["marginal_shrinkage"] <= 1
            or min(fees) < 0
            or sum(fees) >= 10000
        ):
            raise ValueError(f"Invalid model or execution settings: {name}")

    raw, fetched_at = load_price_table(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(
        "PRICE_ADJUSTMENT: Yahoo Adj Close total-return signals; split-adjusted "
        "open/close and separate cash distributions in the simulator"
    )
    prices = prepare_prices(raw, assets, risk_symbol, dates)
    returns = prices.adjusted_closes[assets].pct_change(fill_method=None)
    sessions = returns.loc[dates["start"]:dates["end"]].index
    in_sample = sessions[sessions <= dates["is_end"]]
    out_of_sample = sessions[sessions > dates["is_end"]]
    if min(len(in_sample), len(out_of_sample)) < 2:
        raise ValueError("Both reported periods require at least two daily observations")
    fill_sessions = rebalance_sessions(sessions, dates["start"])
    is_fills = fill_sessions[fill_sessions <= dates["is_end"]]
    target_weights = np.full(len(target), 1 / len(target))
    target_allocations = {date: target_weights for date in fill_sessions}
    risk_free = prices.adjusted_closes.loc[sessions, risk_symbol].pct_change(fill_method=None)
    risk_free.iloc[0] = (
        prices.closes.at[sessions[0], risk_symbol] / prices.opens.at[sessions[0], risk_symbol] - 1
    )

    combinations_tried = 0
    benchmark_is = simulate(prices, in_sample, target, target_allocations, execution)
    print("ROBUSTNESS: IS only, with fixed official parameters")
    for name, spec, fills in cases[1:]:
        weights = build_targets(
            returns.loc[:dates["is_end"]], is_fills, len(replication), target_weights, spec, lag
        )
        run = simulate(prices, in_sample, replication, weights, fills)
        combinations_tried += 1
        summary = metrics(run, risk_free)
        summary["tracking_error"] = float((run["return"] - benchmark_is["return"]).std() * np.sqrt(252))
        print_json(f"ROBUSTNESS_IS {name}", summary)

    weights = build_targets(returns, fill_sessions, len(replication), target_weights, model, lag)
    official = simulate(prices, sessions, replication, weights, execution)
    combinations_tried += 1
    benchmark = simulate(prices, sessions, target, target_allocations, execution)
    period_sessions = {"is": in_sample, "oos": out_of_sample, "full": sessions}
    results = {}
    benchmark_results = {}
    for name, period in period_sessions.items():
        section, baseline = official.loc[period], benchmark.loc[period]
        results[name] = metrics(section, risk_free)
        benchmark_results[name] = metrics(baseline, risk_free)
        tracking_error = (section["return"] - baseline["return"]).std() * np.sqrt(252)
        print_json(name.upper(), results[name])
        print_json(f"BENCHMARK {name.upper()}", benchmark_results[name])
        print(f"TRACKING_ERROR {name.upper()}: {tracking_error:.8f}")

    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("Official backtest requires trades in IS and OOS")
    print(f"PARAM_COMBOS_TRIED: {combinations_tried}")
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(sessions[0].date()), "end": str(sessions[-1].date())},
        **results,
        "benchmark": {"tickers": target, **benchmark_results},
    })


def stop_at_deadline(_signum, _frame):
    raise SystemExit("Research run reached the 14-minute execution limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_at_deadline)
    signal.alarm(840)
    main()

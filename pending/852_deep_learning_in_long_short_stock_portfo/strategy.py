"""C501: monthly neural-network equity ranking, research only.

Paper: Junjie Guo (2024), Deep Learning in Long-Short Stock Portfolio
Allocation: An Empirical Study. arXiv perpetual non-exclusive license.
https://arxiv.org/abs/2411.13555
Full text: https://arxiv.org/html/2411.13555v3

Research references (ideas only):
- ML Cross-Sectional Alpha Ranking System, MIT.
  https://github.com/justinliu00/ml-cross-sectional-alpha-ranking
- Microsoft Qlib, MIT. https://github.com/microsoft/qlib
  Package listing: https://pypi.org/project/pyqlib/
- Stock Return Predictor, MIT.
  https://github.com/poornachandrag659-cloud/stock-return-predictor
- QuantConnect scikit-learn tutorial, license unspecified on page, read-only.
  https://www.quantconnect.com/docs/v2/research-environment/machine-learning/popular-libraries/scikit-learn

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
Yahoo split adjustment documentation (no open-source license stated):
https://help.yahoo.com/kb/SLN28256.html
"""

import json
import math
import signal
import warnings
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def fetch_market_data(symbols, start, end):
    """Return untransformed yfinance tables and the oldest snapshot timestamp."""
    import yfinance as yf
    from curl_cffi.requests import Session

    class FinanceSession(Session):
        def request(self, method, url, **kwargs):
            allowed = (
                "https://finance.yahoo.com/",
                "https://query1.finance.yahoo.com/",
                "https://query2.finance.yahoo.com/",
            )
            if not url.startswith(allowed):
                raise PermissionError("Only Yahoo Finance chart hosts are enabled")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    yf.set_tz_cache_location(str(cache_dir / "yfinance"))
    yf.config.network.retries = 0
    yf.config.debug.hide_exceptions = False
    tables = {}
    timestamps = []
    with FinanceSession(impersonate="chrome") as session:
        for symbol in symbols:
            key = sha256(f"{symbol}|{start}|{end}|raw-actions-v1".encode()).hexdigest()[:16]
            path = cache_dir / f"yahoo_{key}.csv"
            if not path.exists():
                history = yf.Ticker(symbol, session=session).history(
                    start=start, end=end, interval="1d", auto_adjust=False,
                    actions=True, repair=False, keepna=True, timeout=8,
                )
                if history.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily rows for {symbol}")
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                csv_bytes = history.to_csv().encode("utf-8")
                # Publish a complete snapshot even if two runs fetch the same symbol.
                temporary = cache_dir / f".{key}-{datetime.now(timezone.utc):%H%M%S%f}.tmp"
                temporary.write_bytes(f"# fetched_at={stamp}\n".encode() + csv_bytes)
                temporary.replace(path)

            header, csv_bytes = path.read_bytes().split(b"\n", 1)
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Invalid cache header in {path}")
            timestamps.append(datetime.fromisoformat(header.decode().split("=", 1)[1]))
            tables[symbol] = pd.read_csv(BytesIO(csv_bytes))

    return tables, min(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def make_price_panel(raw_tables, benchmark, last_session):
    frames = {}
    for symbol, table in raw_tables.items():
        # New York exchange dates appear before the offset in the raw Date column.
        dates = pd.to_datetime(table["Date"].str.slice(0, 10), format="%Y-%m-%d")
        frame = table.set_index(dates).sort_index()
        if frame.index.has_duplicates or frame.empty:
            raise ValueError(f"Missing or duplicate trading dates for {symbol}")
        frames[symbol] = frame

    sessions = frames[benchmark].index
    if sessions[-1] != last_session:
        raise ValueError(f"Expected final benchmark session {last_session.date()}, got {sessions[-1].date()}")

    opens = pd.DataFrame({symbol: frame["Open"] for symbol, frame in frames.items()}, index=sessions)
    closes = pd.DataFrame({symbol: frame["Close"] for symbol, frame in frames.items()}, index=sessions)
    volumes = pd.DataFrame({symbol: frame["Volume"] for symbol, frame in frames.items()}, index=sessions)
    distributions = pd.DataFrame(
        {symbol: frame["Dividends"].add(frame.get("Capital Gains", 0)) for symbol, frame in frames.items()},
        index=sessions,
    )
    for field, table in (("Open", opens), ("Close", closes), ("Distribution", distributions)):
        invalid = ~np.isfinite(table) | (table < 0 if field == "Distribution" else table <= 0)
        if invalid.to_numpy().any():
            row, column = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {field} for {table.columns[column]} on {table.index[row].date()}")
    return opens, closes, volumes, distributions


def total_return(prices, distributions):
    return (prices + distributions).div(prices.shift(1)).sub(1.0)


def make_features(closes, volumes, distributions, model):
    returns = total_return(closes, distributions)
    growth = (1.0 + returns).cumprod()
    up = returns.clip(lower=0).rolling(model["rsi_sessions"]).mean()
    down = -returns.clip(upper=0).rolling(model["rsi_sessions"]).mean()
    movement = up + down
    rsi = (up / movement).mask(movement == 0, 0.5)
    positive_volumes = volumes.where(volumes > 0)
    volume_ratio = positive_volumes.div(positive_volumes.rolling(model["volume_sessions"]).mean())
    volatility = returns.rolling(model["volatility_sessions"]).std()
    momentum = [growth.pct_change(periods=days, fill_method=None) for days in model["momentum_sessions"]]
    daily_features = [returns, rsi, volume_ratio, volatility, *momentum]
    return np.stack(
        [feature.shift(lag).to_numpy() for lag in model["feature_lags"] for feature in daily_features],
        axis=2,
    )


def make_training_targets(opens, distributions, lag, horizon):
    # A row signalled on t owns the interval from open t+lag through open t+lag+horizon.
    growth = (1.0 + total_return(opens, distributions)).cumprod()
    future_returns = growth.shift(-lag - horizon).div(growth.shift(-lag)).sub(1.0)
    relative = future_returns.sub(future_returns.mean(axis=1), axis=0)
    return relative.to_numpy() * 100.0


def fit_model(features, targets, cutoff, horizon, lag, model, alpha):
    stop = cutoff - horizon - lag + 1  # Last target matures at or before the cutoff open.
    start = max(0, stop - model["training_sessions"])
    if stop - start < model["min_training_sessions"]:
        raise ValueError("Insufficient history of matured labels before the signal")
    n_features = features.shape[-1]
    samples = features[start:stop].reshape(-1, n_features)
    labels = targets[start:stop].reshape(-1)
    valid = np.isfinite(samples).all(axis=1) & np.isfinite(labels)
    if valid.reshape(-1, features.shape[1]).any(axis=1).sum() < model["min_training_sessions"]:
        raise ValueError("Too few training sessions with complete feature rows")

    predictor = make_pipeline(
        StandardScaler(),
        MLPRegressor(
            hidden_layer_sizes=tuple(model["hidden_layers"]), alpha=alpha,
            max_iter=model["epochs"], tol=0.0, n_iter_no_change=model["epochs"],
            random_state=model["seed"], early_stopping=False,
        ),
    )
    with warnings.catch_warnings():
        # Training uses the fixed epoch budget with no validation-based stopping.
        warnings.simplefilter("ignore", ConvergenceWarning)
        predictor.fit(samples[valid], labels[valid])
    return predictor


def monthly_weights(sessions, features, targets, first, last, is_last, config, alpha):
    model = config["model"]
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    horizon = model["target_sessions"]
    month = sessions.to_period("M")
    cutoff_used = None
    weights_by_day = {}
    for fill_day in range(first, last + 1):
        if month[fill_day] == month[fill_day - 1]:
            continue
        signal_day = fill_day - lag
        if sessions[signal_day] <= pd.Timestamp(config["universe_public_date"]):
            raise ValueError("Signal date must follow disclosure of the stock sample")
        cutoff = min(signal_day, is_last)
        if cutoff != cutoff_used:
            predictor = fit_model(features, targets, cutoff, horizon, lag, model, alpha)
            cutoff_used = cutoff

        snapshot = features[signal_day]
        eligible = np.flatnonzero(np.isfinite(snapshot).all(axis=1))
        if len(eligible) < 2:
            raise ValueError(f"Insufficient eligible stocks on {sessions[signal_day].date()}")
        scores = predictor.predict(snapshot[eligible])
        if not np.isfinite(scores).all():
            raise ValueError(f"Invalid predictions on {sessions[signal_day].date()}")
        count = math.ceil(len(eligible) * execution["long_fraction"])
        selected = eligible[np.argsort(-scores, kind="stable")[:count]]
        weights = np.zeros(features.shape[1])
        weights[selected] = 1.0 / count
        weights_by_day[fill_day] = weights

    return weights_by_day


def rebalance(positions, cash, open_prices, weights, friction):
    values = positions * open_prices
    available_value = cash + values.sum()
    proposed = weights * available_value - values
    sales = np.minimum(proposed, 0.0)
    cash -= sales.sum() * (1.0 - friction)
    purchases = np.maximum(proposed, 0.0)
    full_cost = purchases.sum() * (1.0 + friction)
    if full_cost > cash:
        purchases *= cash / full_cost
    cash -= purchases.sum() * (1.0 + friction)
    if cash < -1e-8:
        raise ArithmeticError("Simulated spendable cash fell below zero")
    positions[:] = (values + sales + purchases) / open_prices
    notional = purchases - sales
    turnover = notional.sum() / available_value
    n_trades = int(np.count_nonzero(notional > available_value * 1e-10))
    return max(cash, 0.0), turnover, n_trades


def simulate(opens, closes, distributions, first, last, weights_by_day, execution):
    if any(not 0 <= execution[key] < 1000 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Each one-way friction component must be between 0 and 1000 bps")
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    dates = opens.index[first:last + 1]
    open_values = opens.to_numpy()
    close_values = closes.to_numpy()
    payouts = distributions.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_value = execution["initial_cash"]
    accrued_distributions = 0.0
    rows = []
    for day in range(first, last + 1):
        # Overnight positions earn ex-date distributions. Accrued amounts are excluded
        # from spendable cash because the feed does not supply payment dates.
        accrued_distributions += positions @ payouts[day]
        turnover, n_trades = 0.0, 0
        if day in weights_by_day:
            cash, turnover, n_trades = rebalance(
                positions, cash, open_values[day], weights_by_day[day], friction,
            )
        value = cash + accrued_distributions + positions @ close_values[day]
        rows.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value

    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    daily = daily_results["return"].to_numpy()
    excess = daily - reference.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + daily)]
    daily_vol = np.std(daily, ddof=1)
    excess_vol = np.std(excess, ddof=1)
    return {
        "cagr": float(growth[-1] ** (252.0 / len(daily)) - 1.0),
        "ann_vol": float(daily_vol * math.sqrt(252.0)),
        "sharpe": float(daily.mean() * math.sqrt(252.0) / daily_vol) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() * math.sqrt(252.0) / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe = config["universe"]
    benchmark = config["benchmark"]
    cash_reference = config["cash_reference"]
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    horizon = config["model"]["target_sessions"]
    last_session = pd.Timestamp(config["last_session"])
    if lag < 1 or horizon < 1 or not 0 < execution["long_fraction"] <= 1:
        raise ValueError("Use a positive execution lag and prediction horizon, and a long fraction in (0, 1]")
    if execution["initial_cash"] <= 0:
        raise ValueError("Initial cash must be positive")

    symbols = list(dict.fromkeys([*universe, benchmark, cash_reference]))
    raw_tables, fetched_at = fetch_market_data(symbols, config["data_start"], config["data_end_exclusive"])
    opens, closes, volumes, distributions = make_price_panel(raw_tables, benchmark, last_session)
    sessions = opens.index
    first = sessions.get_loc(pd.Timestamp(config["evaluation_start"]))
    is_last = sessions.get_loc(pd.Timestamp(config["is_end"]))
    last = len(sessions) - 1
    if not lag <= first < is_last < last - 1:
        raise ValueError("The evaluation and split dates must leave room for both periods and the execution lag")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC (auto_adjust=False); explicit ex-date distributions")
    equity_opens, equity_closes = opens[universe], closes[universe]
    equity_distributions = distributions[universe]
    reference = total_return(closes[cash_reference], distributions[cash_reference])
    features = make_features(equity_closes, volumes[universe], equity_distributions, config["model"])
    targets = make_training_targets(
        equity_opens.iloc[:is_last + 1], equity_distributions.iloc[:is_last + 1], lag, horizon,
    )

    alpha = config["model"]["alpha"]
    is_weights = monthly_weights(sessions, features, targets, first, is_last, is_last, config, alpha)
    is_daily = simulate(
        equity_opens, equity_closes, equity_distributions, first, is_last, is_weights, execution,
    )

    print("ROBUSTNESS (IS ONLY)", flush=True)
    print(f"default: {json.dumps(metrics(is_daily, reference), allow_nan=False)}")
    trial_count = 1
    alternatives = config["robustness"]
    for alternative_alpha in alternatives["alphas"]:
        alternative = monthly_weights(sessions, features, targets, first, is_last, is_last, config, alternative_alpha)
        alternative_daily = simulate(equity_opens, equity_closes, equity_distributions, first, is_last, alternative, execution)
        print(f"alpha={alternative_alpha:g}: {json.dumps(metrics(alternative_daily, reference), allow_nan=False)}")
        trial_count += 1

    high_friction = dict(
        execution, cost_bps=alternatives["high_cost_bps"], slippage_bps=alternatives["high_slippage_bps"],
    )
    alternative_daily = simulate(
        equity_opens, equity_closes, equity_distributions, first, is_last, is_weights, high_friction,
    )
    print(f"high_cost_and_slippage: {json.dumps(metrics(alternative_daily, reference), allow_nan=False)}")
    trial_count += 1

    oos_weights = monthly_weights(sessions, features, targets, is_last + 1, last, is_last, config, alpha)
    weights = {**is_weights, **oos_weights}
    daily = simulate(equity_opens, equity_closes, equity_distributions, first, last, weights, execution)
    comparison = simulate(
        opens[[benchmark]], closes[[benchmark]], distributions[[benchmark]],
        first, last, {first: np.ones(1)}, execution,
    )
    split = is_last - first + 1
    if is_daily["n_trades"].sum() == 0 or daily.iloc[split:]["n_trades"].sum() == 0:
        raise RuntimeError("The official simulation needs fills in both evaluation periods")
    periods = {"is": slice(None, split), "oos": slice(split, None), "full": slice(None)}
    results = {key: metrics(daily.iloc[period], reference) for key, period in periods.items()}
    benchmark_results = {key: metrics(comparison.iloc[period], reference) for key, period in periods.items()}

    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("LOOK_AHEAD_CHECK: prior-close features; later-open fills and sizing; split-normalized ratios; "
          "ex-date distributions; matured training labels; frozen OOS fit; IS-only alternatives")
    print(f"已回测 | 研究用途 | 待审查 | 基准 {benchmark} | 超额夏普参考 {cash_reference}")
    for key in periods:
        print(f"{key.upper()}: {json.dumps(results[key], allow_nan=False)}")
        print(f"BENCHMARK_{key.upper()}: {json.dumps(benchmark_results[key], allow_nan=False)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": sessions[first].date().isoformat(), "end": sessions[last].date().isoformat()},
        **results,
        "benchmark": benchmark_results["full"],
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


def time_limit_reached(signum, frame):
    raise TimeoutError("Strategy reached its 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit_reached)
    signal.alarm(840)
    try:
        with threadpool_limits(limits=1):
            main()
    finally:
        signal.alarm(0)

"""C119, Simple Portfolios that Deliver Consistent Decent Returns.

Oskar Edén Wallberg and Alexander Karolin, 2026, CC BY 4.0:
https://arxiv.org/abs/2610.36491
Research references, read only:
https://github.com/AlexEmrik/consistent-decent-returns (no license posted)
https://github.com/oskaredenwallberg/covforge (MIT in metadata; LICENSE has a notice only)
https://pypi.org/project/covforge/ (MIT metadata)
Data source: Yahoo Finance via yfinance, https://github.com/ranaroussi/yfinance
(Apache-2.0 for the download dependency).
"""

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close, auto_adjust=False; "
    "explicit ex-date distributions, delayed cash receipt"
)


# --- DATA FETCH (network) ---
def download_yahoo_tables(tickers, start, end, cache_dir):
    import yfinance as yf

    snapshots = {}
    with TemporaryDirectory(dir=cache_dir) as download_cache:
        yf.set_tz_cache_location(download_cache)
        for ticker in tickers:
            table = yf.Ticker(ticker).history(
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                timeout=15,
            )
            if table.empty or not {"Open", "Close"}.issubset(table.columns):
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            snapshots[ticker] = (fetched_at, table.to_csv().encode("utf-8"))
    return snapshots


def fetch_data(config):
    """Return untransformed Yahoo tables and the timestamp of the latest snapshot."""
    tickers = list(dict.fromkeys([*config["universe"], config["risk_free_ticker"]]))
    if any(not re.fullmatch(r"\^?[A-Z0-9.]+", ticker) for ticker in tickers):
        raise ValueError("Expected US ETF and index symbols")
    start = date.fromisoformat(config["data_start"]).isoformat()
    end = date.fromisoformat(config["end_exclusive"]).isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {ticker: cache_dir / f"{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.exists()]
    if missing:
        for ticker, (fetched_at, payload) in download_yahoo_tables(
            missing, start, end, cache_dir
        ).items():
            with NamedTemporaryFile(dir=cache_dir, delete=False) as pending_file:
                pending_file.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                pending_file.write(payload)
            Path(pending_file.name).replace(paths[ticker])

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        header, _, payload = path.read_bytes().partition(b"\n")
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamps.append(datetime.fromisoformat(header[13:].decode("ascii")))
        tables[ticker] = pd.read_csv(BytesIO(payload), index_col=0)
    return tables, max(timestamps).isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    cash_returns: pd.Series


def prepare_market(raw_tables, config):
    for ticker, raw in raw_tables.items():
        # Discard the timezone suffix after extracting the local session date.
        raw.index = pd.to_datetime(raw.index.astype(str).str[:10], format="%Y-%m-%d")
        if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
            raise ValueError(f"Invalid session dates for {ticker}")
    calendar = raw_tables[config["calendar_ticker"]].index
    if (
        calendar[0] - pd.Timestamp(config["data_start"]) > pd.Timedelta(days=7)
        or pd.Timestamp(config["end_exclusive"]) - calendar[-1] > pd.Timedelta(days=7)
    ):
        raise ValueError("Yahoo price coverage falls short of the configured dates")

    opens = pd.DataFrame(index=calendar)
    closes = pd.DataFrame(index=calendar)
    distributions = pd.DataFrame(index=calendar)
    for ticker in config["universe"]:
        bars = raw_tables[ticker].reindex(calendar)
        first = bars["Close"].first_valid_index()
        if first is None:
            raise ValueError(f"No session bars for {ticker}")
        live_prices = bars.loc[first:, ["Open", "Close"]].to_numpy()
        if not np.isfinite(live_prices).all() or (live_prices <= 0).any():
            raise ValueError(f"Missing or invalid live price for {ticker}")
        opens[ticker] = bars["Open"]
        closes[ticker] = bars["Close"]
        distributions[ticker] = bars["Dividends"].fillna(0.0)
        if "Capital Gains" in bars:
            distributions[ticker] += bars["Capital Gains"].fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid distribution")

    yield_quotes = raw_tables[config["risk_free_ticker"]]["Close"].dropna()
    latest_quote = yield_quotes.reindex(calendar, method="ffill", tolerance=pd.Timedelta(days=7))
    prior_quote = latest_quote.shift(1)
    elapsed_days = calendar.to_series().diff().dt.days
    bill_price = 1.0 - prior_quote / 100.0 * 91.0 / 360.0
    cash_returns = np.expm1(-np.log(bill_price) * elapsed_days / 91.0)
    if not np.isfinite(cash_returns.loc[config["start"]:].to_numpy()).all():
        raise ValueError("Missing or invalid prior-session risk-free quote")
    return MarketData(opens, closes, distributions, cash_returns)


def fit_factor_correlation(correlation, rank, iterations):
    eigenvalues, eigenvectors = np.linalg.eigh(correlation)
    loadings = eigenvectors[:, -rank:] * np.sqrt(np.maximum(eigenvalues[-rank:], 0.0))
    unit_variance = np.diag(correlation)
    residual_floor = 1e-6
    residual = np.maximum(unit_variance - np.sum(loadings**2, axis=1), residual_floor)
    identity = np.eye(rank)
    for _ in range(iterations):
        weighted_loadings = loadings / residual[:, None]
        posterior_precision = identity + loadings.T @ weighted_loadings
        posterior_covariance = np.linalg.solve(posterior_precision, identity)
        projection = posterior_covariance @ weighted_loadings.T
        cross_moment = correlation @ projection.T
        factor_moment = projection @ cross_moment + posterior_covariance
        loadings = np.linalg.solve(factor_moment, cross_moment.T).T
        residual = np.maximum(
            unit_variance - np.sum(loadings * cross_moment, axis=1), residual_floor
        )
    fitted = loadings @ loadings.T + np.diag(residual)
    scales = np.sqrt(np.diag(fitted))
    return fitted / np.outer(scales, scales)


def risk_parity_weights(correlation, daily_vol):
    """Solve the log-barrier problem in unit-volatility coordinates."""
    risk_budget = 1.0 / len(daily_vol)
    exposure = np.full(len(daily_vol), np.sqrt(risk_budget))
    for _ in range(500):
        for i, row in enumerate(correlation):
            other_exposure = row @ exposure - exposure[i]
            exposure[i] = (np.sqrt(other_exposure**2 + 4.0 * risk_budget) - other_exposure) / 2.0
        if np.max(np.abs(exposure * (correlation @ exposure) - risk_budget)) < 1e-10:
            risky_weights = exposure / daily_vol
            return risky_weights / risky_weights.sum()
    raise RuntimeError("Equal-risk-contribution solve did not converge")


def target_weights(returns, standardized, daily_vol, signal, model):
    first = signal + 1 - model["min_history_sessions"]
    if first < 0:
        return np.zeros(returns.shape[1])
    active = returns.iloc[first:signal + 1].notna().all(axis=0)
    target = np.zeros(len(active))
    if not active.any():
        return target

    vol = daily_vol.iloc[signal, active.to_numpy()].to_numpy()
    if (vol <= 0).any() or not np.isfinite(vol).all():
        raise ValueError("Non-positive or missing estimated volatility")
    count = int(active.sum())
    fitted_correlation = np.eye(count)
    if count > 1:
        history = standardized.loc[:, active].iloc[:signal + 1].dropna().to_numpy()
        ages = np.arange(len(history) - 1, -1, -1)
        weighted_history = history * np.exp2(-0.5 * ages / model["corr_halflife"])[:, None]
        second_moment = weighted_history.T @ weighted_history
        scales = np.sqrt(np.diag(second_moment))
        correlation = second_moment / np.outer(scales, scales)
        fitted_correlation = fit_factor_correlation(
            correlation, min(model["factors"], count - 1), model["em_iterations"]
        )

    risky_weights = risk_parity_weights(fitted_correlation, vol)
    risk_exposure = risky_weights * vol
    annual_vol = np.sqrt(SESSIONS_PER_YEAR * (risk_exposure @ fitted_correlation @ risk_exposure))
    target[active.to_numpy()] = risky_weights * min(1.0, model["target_ann_vol"] / annual_vol)
    return target


def signals_by_open(calendar, lag):
    months = calendar.to_period("M")
    first_opens = np.flatnonzero(months[1:] != months[:-1]) + 1
    return {int(first_open + lag - 1): int(first_open - 1) for first_open in first_opens}


def rebalance_at_open(open_prices, positions, cash, target, friction):
    """Fund target weights from open marks, after paying fees on the actual delta."""
    marked = positions * open_prices
    liquid_value = marked.sum() + cash
    low, high = 0.0, liquid_value
    for _ in range(45):
        investable = (low + high) / 2.0
        gross = np.abs(target * investable - marked).sum()
        if investable + friction * gross <= liquid_value:
            low = investable
        else:
            high = investable
    new_values = target * low
    delta = new_values - marked
    gross = float(np.abs(delta).sum())
    free_cash = cash - float(delta.sum()) - friction * gross
    if free_cash < -1e-12 * liquid_value:
        raise ArithmeticError("Rebalance exceeded the cash budget")
    trade_count = int(np.count_nonzero(np.abs(delta) > 1e-10 * liquid_value))
    return new_values / open_prices, max(0.0, free_cash), gross, trade_count


def simulate(market, config, end_exclusive, model=None, cost_multiplier=1.0):
    calendar = market.closes.index
    start = int(calendar.searchsorted(config["start"]))
    stop = int(calendar.searchsorted(end_exclusive))
    calendar = calendar[:stop]
    open_rows = market.opens.iloc[:stop].fillna(1.0).to_numpy()
    close_rows = market.closes.iloc[:stop].fillna(1.0).to_numpy()
    distributions = market.distributions.iloc[:stop].to_numpy()
    interest = market.cash_returns.iloc[:stop].to_numpy()
    schedule = signals_by_open(calendar, config["signal_lag_sessions"])
    friction = cost_multiplier * (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    if not 0 <= friction < 1:
        raise ValueError("Trading friction must be between zero and 100% per side")
    if model is not None:
        closes = market.closes.iloc[:stop]
        returns = (closes + market.distributions.iloc[:stop]) / closes.shift(1) - 1.0
        daily_vol = (
            returns.pow(2)
            .ewm(halflife=model["vol_halflife"], min_periods=model["min_vol_samples"])
            .mean()
            .pow(0.5)
        )
        limit = model["winsor_limit"]
        standardized = (returns / daily_vol).clip(lower=-limit, upper=limit)
    else:
        fixed = pd.Series(config["benchmark_weights"]).reindex(market.closes.columns, fill_value=0)
        benchmark_target = fixed.to_numpy(dtype=float)
        if (benchmark_target < 0).any() or not np.isclose(benchmark_target.sum(), 1.0):
            raise ValueError("Benchmark weights must be long-only and sum to one")

    positions = np.zeros(market.closes.shape[1])
    cash = previous_value = 1.0
    unpaid_distributions = 0.0
    releases = np.zeros(stop + config["distribution_lag_sessions"])
    daily_rows = []
    for i in range(start, stop):
        cash = cash * (1.0 + interest[i]) + releases[i]
        unpaid_distributions -= releases[i]
        payout = float(positions @ distributions[i])
        gross = 0.0
        trades = 0
        turnover = 0.0
        if i in schedule:
            if model is None:
                target = benchmark_target
            else:
                target = target_weights(returns, standardized, daily_vol, schedule[i], model)
            value_before_fill = float(positions @ open_rows[i]) + cash + unpaid_distributions
            positions, cash, gross, trades = rebalance_at_open(
                open_rows[i], positions, cash, target, friction
            )
            turnover = 0.5 * gross / value_before_fill

        releases[i + config["distribution_lag_sessions"]] += payout
        unpaid_distributions += payout
        value_at_close = float(positions @ close_rows[i]) + cash + unpaid_distributions
        daily_rows.append((value_at_close / previous_value - 1.0, turnover, trades))
        previous_value = value_at_close
    return pd.DataFrame(
        daily_rows, index=calendar[start:stop], columns=["return", "turnover", "trades"]
    )


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or np.any(returns <= -1.0) or not np.isfinite(returns).all():
        raise ValueError("Insufficient or invalid period returns")
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    daily_vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(scale * daily_vol),
        "sharpe": float(scale * returns.mean() / daily_vol) if daily_vol else 0.0,
        "sharpe_excess": float(scale * excess.mean() / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def robustness_cases(config):
    robustness = config["robustness"]
    model = config["model"]
    for parameter in ("vol_halflife", "corr_halflife"):
        for value in robustness[parameter]:
            yield f"{parameter}={value}", {**model, parameter: value}, 1.0
    factor = robustness["cost_multiplier"]
    yield f"cost_and_slippage_x{factor:g}", model, factor


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if config["signal_lag_sessions"] < 1 or config["distribution_lag_sessions"] < 1:
        raise ValueError("Signal and distribution lags must be positive")
    if not config["data_start"] < config["start"] < config["oos_start"] < config["end_exclusive"]:
        raise ValueError("Invalid warm-up or evaluation dates")
    model = config["model"]
    if not 1 <= model["min_vol_samples"] <= model["min_history_sessions"]:
        raise ValueError("Invalid history requirements")
    if not 1 <= model["factors"] < len(config["universe"]):
        raise ValueError("The factor rank must be positive and smaller than the universe")

    raw_tables, fetched_at = fetch_data(config)
    market = prepare_market(raw_tables, config)
    end = config["end_exclusive"]
    split = config["oos_start"]
    official = simulate(market, config, end, model=model)
    benchmark = simulate(market, config, end)
    is_rows = official.index < pd.Timestamp(split)
    if not official.loc[is_rows, "trades"].any() or not official.loc[~is_rows, "trades"].any():
        raise RuntimeError("The default strategy must execute trades in both periods")
    result = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        "is": metrics(official.loc[is_rows], market.cash_returns),
        "oos": metrics(official.loc[~is_rows], market.cash_returns),
        "full": metrics(official, market.cash_returns),
        "benchmark": metrics(benchmark, market.cash_returns),
    }

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: {json.dumps(result[label], allow_nan=False)}")
    print("ROBUSTNESS (IS ONLY)")
    trials = 1
    for label, variant, multiplier in robustness_cases(config):
        rows = simulate(market, config, split, model=variant, cost_multiplier=multiplier)
        print(f"{label}: {json.dumps(metrics(rows, market.cash_returns), allow_nan=False)}")
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

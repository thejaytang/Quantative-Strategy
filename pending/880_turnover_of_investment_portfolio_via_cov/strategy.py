"""Covariance-based turnover estimates for a blend of ETF sleeves.

Turnover of investment portfolio via covariance matrix of returns
A.V. Kuliga, I.N. Shnurnikov (2024), https://arxiv.org/abs/2412.03305
Full paper: https://arxiv.org/pdf/2412.03305
arXiv non-exclusive distribution license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Open-source references, read for design comparison. All implementation is original.
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py
License: https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Package: https://pypi.org/project/pyportfolioopt/
Cvxportfolio (GNU GPL v3): https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py
Simulator: https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py
License: https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE
Package: https://pypi.org/project/cvxportfolio/

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance, daily ETF prices and actions.
"""

import json
from typing import NamedTuple

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC; forward total-return adjustment using ex-date distributions"


# --- DATA FETCH (network) ---
def load_yahoo(tickers, data_start, end):
    """Return the unmodified yfinance table and its original fetch time."""
    from datetime import datetime, timezone
    from io import BytesIO
    from pathlib import Path
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbols = sorted(tickers)
    cache = cache_dir / f"yahoo_ohlc_actions_{data_start.date()}_{end.date()}_{'-'.join(symbols)}.csv"
    marker = "# fetched_at="

    if cache.is_file():
        label, payload = cache.read_bytes().split(b"\n", 1)
        fetched_at = label.decode().removeprefix(marker)
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as client_cache:
            yf.set_tz_cache_location(client_cache)
            raw = yf.download(
                symbols,
                start=data_start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                ignore_tz=True,
                progress=False,
                threads=4,
                timeout=15,
            )
        if raw.empty or "Open" not in raw or raw["Open"].reindex(columns=symbols).isna().all().any():
            raise RuntimeError("Yahoo did not return daily prices for every requested ETF.")
        fetched_at = datetime.now(timezone.utc).isoformat()
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write(f"{marker}{fetched_at}\n".encode("ascii"))
            temp_file.write(payload)
        temp_path.replace(cache)

    raw = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0)
    return raw, fetched_at
# --- END DATA FETCH ---


class SleeveHistory(NamedTuple):
    targets: np.ndarray
    gross_returns: np.ndarray
    trades: np.ndarray


def total_return_prices(raw, tickers):
    dates = pd.to_datetime(raw.index)
    if not dates.is_monotonic_increasing or not dates.is_unique:
        raise ValueError("Yahoo session dates must be unique and chronological.")

    opening = raw["Open"].loc[:, tickers].set_axis(dates)
    closing = raw["Close"].loc[:, tickers].set_axis(dates)
    if any(not np.isfinite(prices).to_numpy().all() or (prices <= 0).to_numpy().any()
           for prices in (opening, closing)):
        raise ValueError("Missing or invalid OHLC in the requested sample.")

    distributions = raw["Dividends"].loc[:, tickers].set_axis(dates)
    if "Capital Gains" in raw:
        capital_gains = raw["Capital Gains"].reindex(columns=tickers, fill_value=0).set_axis(dates)
        distributions = distributions + capital_gains

    # Yahoo quotes and distributions share a split-adjusted basis. Apply each
    # ex-date adjustment using the previous close and the announced amount.
    ex_date_yield = distributions / closing.shift(1)
    ex_date_yield.iloc[0] = 0.0
    if not np.isfinite(ex_date_yield).to_numpy().all() or (ex_date_yield >= 1).to_numpy().any():
        raise ValueError("Invalid distribution amount in the requested sample.")
    adjustment = (1.0 / (1.0 - ex_date_yield)).cumprod()
    return opening * adjustment, closing * adjustment


def sleeve_targets(closing, config, lag):
    risk_assets = config["universe"]
    rules = config["sleeves"]
    risk_close = closing[risk_assets]
    trend = risk_close.rolling(rules["trend_days"]).mean()
    momentum = risk_close.pct_change(rules["momentum_days"], fill_method=None)
    volatility = risk_close.pct_change(fill_method=None).rolling(rules["volatility_days"]).std()
    inverse_volatility = 1.0 / volatility.where(volatility > 0)
    top_k = rules["top_k"]

    selections = (
        risk_close.gt(trend),
        momentum.where(momentum > 0).rank(axis=1, ascending=False, method="first").le(top_k),
        volatility.rank(axis=1, method="first").le(top_k),
        volatility.notna(),
    )
    ready = (trend.notna() & momentum.notna() & inverse_volatility.notna()).all(axis=1)
    targets = []
    for selected in selections:
        scores = inverse_volatility.where(selected, 0.0)
        score_sum = scores.sum(axis=1)
        weights = scores.div(score_sum.where(score_sum > 0), axis=0).fillna(0.0)
        weights[config["cash_proxy"]] = score_sum.eq(0).astype(float)
        weights.loc[~ready] = np.nan
        targets.append(weights.shift(lag).loc[:, closing.columns].to_numpy())
    return np.stack(targets, axis=1)


def build_sleeve_history(opening, closing, config, lag):
    targets = sleeve_targets(closing, config, lag)
    open_values = opening.to_numpy()
    close_values = closing.to_numpy()

    intraday = (close_values / open_values)[:, None, :]
    prior_close = targets[:-1] * intraday[:-1]
    prior_close_weights = prior_close / prior_close.sum(axis=2, keepdims=True)
    overnight = (open_values[1:] / close_values[:-1])[:, None, :]
    pretrade = prior_close_weights * overnight
    overnight_growth = pretrade.sum(axis=2, keepdims=True)

    trades = np.full_like(targets, np.nan)
    trades[1:] = targets[1:] - pretrade / overnight_growth
    gross_returns = np.full(targets.shape[:2], np.nan)
    gross_returns[1:] = overnight_growth[:, :, 0] * (targets[1:] * intraday[1:]).sum(axis=2) - 1.0
    return SleeveHistory(targets, gross_returns, trades)


def allocate_sleeves(gross_returns, sleeve_trades, settings, friction):
    if not np.isfinite(gross_returns).all() or not np.isfinite(sleeve_trades).all():
        raise ValueError("The monthly allocation window needs more warm-up sessions.")

    covariance = np.cov(gross_returns, rowvar=False)
    volatility = np.sqrt(covariance.diagonal())
    if np.any(volatility <= 0):
        raise ValueError("Each sleeve needs positive volatility in the allocation window.")
    turnover = np.abs(sleeve_trades).sum(axis=2).mean(axis=0)
    turnover_to_vol = turnover / volatility
    count = len(turnover)
    kappa = np.prod(turnover_to_vol) ** (1.0 / count)
    mean_return = gross_returns.mean(axis=0)
    shrinkage = settings["mean_shrinkage"]
    mean_return = (1.0 - shrinkage) * mean_return + shrinkage * mean_return.mean()
    risk_aversion = settings["risk_aversion"]
    penalty = settings["turnover_penalty"] * friction * kappa

    def objective(weights):
        risk = covariance @ weights
        variance = weights @ risk
        deviation = np.sqrt(max(variance, np.finfo(float).tiny))
        value = -weights @ mean_return + 0.5 * risk_aversion * variance + penalty * deviation
        gradient = -mean_return + risk_aversion * risk + penalty * risk / deviation
        return SESSIONS_PER_YEAR * value, SESSIONS_PER_YEAR * gradient

    fit = minimize(
        objective,
        np.full(count, 1.0 / count),
        jac=True,
        method="SLSQP",
        bounds=[(0.0, settings["max_sleeve_weight"])] * count,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not fit.success or abs(fit.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Monthly sleeve optimization failed: {fit.message}")

    weights = fit.x / fit.x.sum()
    estimated_turnover = kappa * np.sqrt(max(weights @ covariance @ weights, 0.0))
    spread = turnover_to_vol.max() / turnover_to_vol.min() if turnover_to_vol.min() > 0 else np.nan
    return weights, estimated_turnover, spread


def rebalance_at_open(positions, cash, open_prices, target, friction):
    opening_values = positions * open_prices
    opening_value = cash + opening_values.sum()
    changes = target * opening_value - opening_values
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    proceeds = cash + (1.0 - friction) * sales.sum()
    buy_need = (1.0 + friction) * buys.sum()
    if buy_need > proceeds:
        buys *= proceeds / buy_need
        cash = 0.0
    else:
        cash = proceeds - buy_need

    positions = (opening_values - sales + buys) / open_prices
    turnover = (buys.sum() + sales.sum()) / opening_value
    count = np.count_nonzero(buys + sales > TRADE_TOLERANCE * opening_value)
    return positions, cash, turnover, count


def run_strategy(opening, closing, sleeves, first, stop, lag, settings):
    friction = (settings["cost_bps"] + settings["slippage_bps"]) / 10_000
    lookback = settings["lookback"]
    if first - lag + 1 < lookback:
        raise ValueError("Not enough sessions before the official start date.")

    months = opening.index.to_period("M")
    open_values, close_values = opening.to_numpy(), closing.to_numpy()
    positions = np.zeros(open_values.shape[1])
    cash, previous_value = 1.0, 1.0
    daily_rows = []
    for row in range(first, stop):
        new_month = row == first or months[row] != months[row - 1]
        if new_month:
            history_end = row - lag + 1
            history = slice(history_end - lookback, history_end)
            weights, estimate, spread = allocate_sleeves(
                sleeves.gross_returns[history], sleeves.trades[history], settings, friction
            )

        target = weights @ sleeves.targets[row]
        positions, cash, turnover, count = rebalance_at_open(
            positions, cash, open_values[row], target, friction
        )
        value = cash + positions @ close_values[row]
        sleeve_trades = sleeves.trades[row]
        without_crossing = weights @ np.abs(sleeve_trades).sum(axis=1)
        with_crossing = np.abs(weights @ sleeve_trades).sum()
        daily_rows.append((value / previous_value - 1.0, turnover, count, cash, estimate,
                           with_crossing, without_crossing, spread if new_month else np.nan))
        previous_value = value

    columns = ["return", "turnover", "n_trades", "cash", "estimate", "with_crossing",
               "without_crossing", "ratio_spread"]
    return pd.DataFrame(daily_rows, index=opening.index[first:stop], columns=columns)


def run_benchmark(opening, closing, first, ticker, execution):
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    start_open = np.array([opening[ticker].iloc[first]])
    positions, cash, turnover, count = rebalance_at_open(
        np.zeros(1), 1.0, start_open, np.ones(1), friction
    )
    values = cash + positions[0] * closing[ticker].iloc[first:]
    returns = values.pct_change(fill_method=None)
    returns.iloc[0] = values.iloc[0] - 1.0
    daily_results = pd.DataFrame({"return": returns, "turnover": 0.0, "n_trades": 0})
    daily_results.loc[returns.index[0], ["turnover", "n_trades"]] = [turnover, count]
    return daily_results


def metrics(daily_results, bill_returns):
    returns = daily_results["return"]
    excess = returns - bill_returns.loc[returns.index]
    growth = (1.0 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.append(1.0, growth))[1:]
    deviation = returns.std()
    excess_deviation = excess.std()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(deviation * scale),
        "sharpe": float(returns.mean() * scale / deviation) if deviation > 0 else None,
        "sharpe_excess": float(excess.mean() * scale / excess_deviation) if excess_deviation > 0 else None,
        "max_drawdown": float(np.min(growth / peaks - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bill_returns, oos):
    return {
        "is": metrics(daily_results.loc[daily_results.index < oos], bill_returns),
        "oos": metrics(daily_results.loc[daily_results.index >= oos], bill_returns),
        "full": metrics(daily_results, bill_returns),
    }


def turnover_diagnostics(daily_results):
    errors = daily_results["estimate"] - daily_results["with_crossing"]
    spread = daily_results["ratio_spread"].dropna()
    return {
        "daily_estimate": daily_results["estimate"].mean(),
        "daily_with_crossing": daily_results["with_crossing"].mean(),
        "daily_without_crossing": daily_results["without_crossing"].mean(),
        "daily_forecast_bias": errors.mean(),
        "daily_forecast_mae": errors.abs().mean(),
        "median_ratio_spread": float(spread.median()) if not spread.empty else None,
    }


def main():
    with open("config.yaml", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    data_start, start, oos_start, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "oos_start", "end")
    )
    if not data_start < start < oos_start < end:
        raise ValueError("Dates must follow data_start < start < oos_start < end.")
    execution = config["execution"]
    lag = execution["lag_sessions"]
    if not isinstance(lag, int) or isinstance(lag, bool) or lag < 1:
        raise ValueError("Execution lag must be at least one whole session.")
    tickers = list(dict.fromkeys([*config["universe"], config["cash_proxy"], config["benchmark"]]))
    raw, fetched_at = load_yahoo(tickers, data_start, end)
    opening, closing = total_return_prices(raw, tickers)
    opening = opening.loc[data_start:end]
    closing = closing.loc[data_start:end]
    first = opening.index.searchsorted(start)
    split = opening.index.searchsorted(oos_start)
    if not first + 2 <= split <= len(opening) - 2:
        raise ValueError("The data must support both IS and OOS metrics.")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    # Sleeves trade the configured investments. A benchmark outside that set
    # is used only for the benchmark calculation.
    sleeve_assets = [*config["universe"], config["cash_proxy"]]
    strategy_open, strategy_close = opening[sleeve_assets], closing[sleeve_assets]
    sleeves = build_sleeve_history(strategy_open, strategy_close, config, lag)
    bill_returns = closing[config["cash_proxy"]].pct_change(fill_method=None)
    bill_returns.iloc[first] = closing[config["cash_proxy"]].iloc[first] / opening[config["cash_proxy"]].iloc[first] - 1.0

    defaults = {**config["allocation"], **execution}
    trials = {"official": defaults}
    for label, overrides in config["robustness"].items():
        if label == "official" or not overrides.keys() <= defaults.keys() - {"lag_sessions"}:
            raise ValueError(f"Invalid robustness specification: {label}")
        settings = {**defaults, **overrides}
        if settings in trials.values():
            raise ValueError(f"Repeated parameter combination: {label}")
        trials[label] = settings

    is_sleeves = SleeveHistory(*(series[:split] for series in sleeves))
    for label, settings in trials.items():
        if not 0.25 <= settings["max_sleeve_weight"] <= 1.0 or settings["lookback"] < 2:
            raise ValueError(f"Invalid monthly allocation bounds or window: {label}")
        costs = [settings["cost_bps"], settings["slippage_bps"]]
        if min(costs) < 0 or sum(costs) >= 10_000:
            raise ValueError(f"Invalid trading friction: {label}")
        if label != "official":
            daily_is = run_strategy(
                strategy_open.iloc[:split], strategy_close.iloc[:split], is_sleeves,
                first, split, lag, settings,
            )
            print(f"ROBUSTNESS {label} (IS): " + json.dumps(metrics(daily_is, bill_returns), allow_nan=False))

    daily_results = run_strategy(strategy_open, strategy_close, sleeves, first, len(opening), lag, defaults)
    actual_oos = opening.index[split]
    results = period_metrics(daily_results, bill_returns, actual_oos)
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("The official specification needs simulated trades in both periods.")

    benchmark = run_benchmark(opening, closing, first, config["benchmark"], execution)
    benchmark_metrics = period_metrics(benchmark, bill_returns, actual_oos)
    for label, period in (("IS", daily_results.iloc[:split - first]),
                          ("OOS", daily_results.iloc[split - first:])):
        print(f"TURNOVER_ESTIMATION {label}: " + json.dumps(turnover_diagnostics(period), allow_nan=False))
    for label, period in results.items():
        print(f"{label.upper()}: " + json.dumps(period, allow_nan=False))
    print("BENCHMARK: " + json.dumps(benchmark_metrics, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")

    data_range = {
        "start": opening.index[first].date().isoformat(),
        "is_end": opening.index[split - 1].date().isoformat(),
        "oos_start": actual_oos.date().isoformat(),
        "end": opening.index[-1].date().isoformat(),
    }
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": data_range,
        **results,
        "benchmark": {"name": f"{config['benchmark']} buy-and-hold", **benchmark_metrics["full"], **benchmark_metrics},
    }, allow_nan=False))


if __name__ == "__main__":
    main()

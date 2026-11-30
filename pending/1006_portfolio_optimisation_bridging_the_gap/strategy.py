"""Two-stage cross-asset ETF portfolio optimisation for research.

Paper: Portfolio optimisation: bridging the gap between theory and practice,
Cristiano Arbex Valle (2024), CC BY 4.0, https://arxiv.org/abs/2407.00887.
Paper appendix and experiment inputs (no repository license stated, read-only):
https://github.com/cristianoarbex/portfolioSimulationData
PyPortfolioOpt discrete allocation (MIT, formulation reference):
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/discrete_allocation.html
https://pypi.org/project/pyportfolioopt/
Cvxportfolio simulator (GPL-3.0-or-later, simulation design reference):
https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/simulator.py
https://pypi.org/project/cvxportfolio/
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(Apache-2.0, https://pypi.org/project/yfinance/).
"""

import io
import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import Bounds, LinearConstraint, milp, minimize


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    mean_shrinkage: float
    covariance_shrinkage: float
    risk_aversion: float
    max_weight: float
    turnover_penalty: float
    no_trade_band_bps: float
    cost_bps: float
    slippage_bps: float


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    splits: pd.DataFrame
    distributions: pd.DataFrame
    returns: pd.DataFrame


# --- DATA FETCH (network) ---
def fetch_market_data(symbols, data_start, end):
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    snapshot = cache_dir / f"yahoo_{data_start}_{end}_{'-'.join(symbols)}.csv"
    if not snapshot.exists():
        # Yahoo quotes are split-normalised through retrieval. Include actions
        # through the last completed date to undo that normalisation.
        download_end = datetime.now(ZoneInfo("America/New_York")).date()
        if pd.Timestamp(download_end) <= end:
            raise ValueError("Configured end must precede today's New York date")

        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            for _ in range(2):
                raw = yf.download(
                    symbols, start=data_start.date().isoformat(),
                    end=download_end.isoformat(), interval="1d", actions=True,
                    auto_adjust=False, back_adjust=False, repair=False,
                    ignore_tz=True, progress=False, timeout=10,
                )
                if raw is not None and not raw.empty and all(
                    ("Close", symbol) in raw and raw["Close"][symbol].notna().any()
                    for symbol in symbols
                ):
                    break
            else:
                raise RuntimeError("Yahoo Finance did not return every configured symbol")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        raw_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as output:
            output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            output.write(raw_bytes)
        Path(output.name).replace(snapshot)

    with snapshot.open("rb") as source:
        first_line = source.readline().decode("ascii").rstrip("\n")
        if not first_line.startswith("# fetched_at="):
            raise ValueError(f"Missing retrieval timestamp in {snapshot.name}")
        fetched_at = first_line.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(
            io.BytesIO(source.read()), header=[0, 1], index_col=0,
            parse_dates=True,
        )
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, symbols, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Expected unique daily observations from Yahoo Finance")
    raw = raw.sort_index()
    available = raw["Close"].reindex(columns=symbols).notna().any(axis=1)
    dates = raw.index[available & (raw.index <= end)]
    if dates.empty or raw.index[-1] < end:
        raise ValueError("Yahoo snapshot does not cover the requested end date")

    splits = raw["Stock Splits"].reindex(columns=symbols).fillna(0).replace(0, 1)
    if not np.isfinite(splits.to_numpy()).all() or (splits <= 0).any().any():
        raise ValueError("Invalid Yahoo split ratio")
    # Undo the provider's subsequent-split factors to recover each session's
    # share units. This factor reverses a quote convention, not a return signal.
    quote_scale = splits.iloc[::-1].cumprod().shift(1, fill_value=1).iloc[::-1]
    quote_scale = quote_scale.loc[dates]
    opens = raw["Open"].reindex(index=dates, columns=symbols) * quote_scale
    closes = raw["Close"].reindex(index=dates, columns=symbols) * quote_scale
    for prices in (opens, closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Missing or invalid daily ETF quote in the sample")

    dividends = raw["Dividends"].reindex(index=dates, columns=symbols).fillna(0)
    if "Capital Gains" in raw:
        gains = raw["Capital Gains"].reindex(index=dates, columns=symbols).fillna(0)
        dividends = dividends + gains
    distributions = dividends * quote_scale
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid Yahoo cash distribution")

    splits = splits.loc[dates]
    returns = ((closes + distributions) * splits / closes.shift(1) - 1).iloc[1:]
    return Market(opens, closes, splits, distributions, returns)


def target_weights(window, params):
    mean = window.mean(axis=0) * SESSIONS_PER_YEAR
    mean = (1 - params.mean_shrinkage) * mean + params.mean_shrinkage * mean.mean()
    sample_covariance = np.cov(window, rowvar=False) * SESSIONS_PER_YEAR
    diagonal = np.diag(np.diag(sample_covariance))
    covariance = (
        (1 - params.covariance_shrinkage) * sample_covariance
        + params.covariance_shrinkage * diagonal
    )

    def objective(weights):
        return 0.5 * params.risk_aversion * (weights @ covariance @ weights) - mean @ weights

    def gradient(weights):
        return params.risk_aversion * (covariance @ weights) - mean

    size = len(mean)
    equal_weights = np.full(size, 1 / size)
    result = minimize(
        objective, equal_weights, jac=gradient, method="SLSQP",
        bounds=Bounds(0, params.max_weight),
        constraints=[LinearConstraint(np.ones(size), 1, 1)],
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Continuous optimisation failed: {result.message}")
    return result.x


def monthly_targets(market, symbols, dates, lag, params):
    sessions = market.closes.index
    months = sessions.to_period("M")
    targets = {}
    for fill_index in sessions.get_indexer(dates):
        signal_index = fill_index - lag
        if signal_index < 0 or months[signal_index] == months[signal_index + 1]:
            continue
        signal_date = sessions[signal_index]
        signal_window = market.returns.loc[:signal_date, symbols].tail(params.lookback_sessions)
        if len(signal_window) != params.lookback_sessions:
            raise ValueError(f"Insufficient lookback data before {signal_date.date()}")
        targets[sessions[fill_index]] = target_weights(signal_window.to_numpy(), params)
    return targets


def integer_positions(positions, prices, cash, target, params):
    """Minimise target deviation and turnover subject to a funded integer trade."""
    opening_value = cash + positions @ prices
    unit_weight = prices / opening_value
    current_weights = positions * unit_weight
    friction = (params.cost_bps + params.slippage_bps) / 10_000
    band = params.no_trade_band_bps / 10_000
    size = len(positions)

    upper = np.floor(params.max_weight / unit_weight)
    keep = (abs(target - current_weights) <= band) & (positions <= upper)
    lower = np.where(keep, positions, 0)
    upper = np.where(keep, positions, upper)

    # Variables are shares, absolute target deviations and absolute turnover
    # by symbol. Both absolute terms are in units of opening portfolio value.
    share_value = np.diag(unit_weight)
    identity = np.eye(size)
    zeros = np.zeros((size, size))
    restrictions = np.vstack([
        np.hstack([share_value, -identity, zeros]),
        np.hstack([-share_value, -identity, zeros]),
        np.hstack([share_value, zeros, -identity]),
        np.hstack([-share_value, zeros, -identity]),
        np.r_[unit_weight, np.zeros(size), np.full(size, friction)],
    ])
    bounds = np.r_[target, -target, current_weights, -current_weights, 1.0]
    # Residual cash is 1 minus shares' value and actual trade friction.
    objective = np.r_[-unit_weight, np.ones(size), np.full(size, params.turnover_penalty - friction)]
    result = milp(
        objective, integrality=np.r_[np.ones(size), np.zeros(2 * size)],
        bounds=Bounds(np.r_[lower, np.zeros(2 * size)], np.r_[upper, np.full(2 * size, np.inf)]),
        constraints=LinearConstraint(restrictions, -np.inf, bounds),
        options={"time_limit": 1.0, "mip_rel_gap": 0.0001},
    )
    if not result.success:
        raise RuntimeError(f"Integer optimisation failed: {result.message}")
    return result.x[:size].round().astype(np.int64)


def simulate(market, symbols, dates, targets, delay, capital, params):
    opens = market.opens.loc[dates, symbols].to_numpy()
    closes = market.closes.loc[dates, symbols].to_numpy()
    splits = market.splits.loc[dates, symbols].to_numpy()
    distributions = market.distributions.loc[dates, symbols].to_numpy()
    prior_closes = market.closes.shift(1).loc[dates, symbols].to_numpy()
    positions = np.zeros(len(symbols), dtype=np.int64)
    cash = capital
    outstanding = 0.0
    payable = np.zeros(len(dates) + delay)
    friction = (params.cost_bps + params.slippage_bps) / 10_000
    daily_results = []

    for i, date in enumerate(dates):
        cash += payable[i]
        outstanding -= payable[i]
        split_positions = positions * splits[i]
        positions = np.floor(split_positions + 1e-10).astype(np.int64)
        fractions = np.maximum(split_positions - positions, 0)

        turnover, trades = 0.0, 0
        if date in targets:
            desired = integer_positions(positions, opens[i], cash, targets[date], params)
            change = desired - positions
            sells = np.maximum(-change, 0) @ opens[i]
            buys = np.maximum(change, 0) @ opens[i]
            turnover = (sells + buys) / (cash + positions @ opens[i] + outstanding)
            trades = int(np.count_nonzero(change))
            cash += sells * (1 - friction) - buys * (1 + friction)
            if cash < -1e-8 or (desired < 0).any():
                raise RuntimeError(f"Unfunded or negative position on {date.date()}")
            cash = max(cash, 0.0)
            positions = desired

        received = float(split_positions @ distributions[i])
        if (splits[i] != 1).any():
            # Approximate cash in lieu of fractional shares using the prior
            # close recast in the split's new share units.
            received += float(fractions @ (prior_closes[i] / splits[i]))
        payable[i + delay] = received
        outstanding += received
        daily_results.append((cash + positions @ closes[i] + outstanding, turnover, trades, cash))

    result = pd.DataFrame(daily_results, index=dates, columns=["value", "turnover", "trades", "cash"])
    prior_value = result["value"].shift(1, fill_value=capital)
    result["return"] = result["value"] / prior_value - 1
    return result


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    annual_scale = SESSIONS_PER_YEAR ** 0.5

    def sharpe(values):
        deviation = values.std()
        return float(values.mean() * annual_scale / deviation) if deviation > 0 else None

    growth = (1 + returns).cumprod()
    final = float(growth.iloc[-1])
    return {
        "cagr": final ** (SESSIONS_PER_YEAR / len(returns)) - 1,
        "ann_vol": float(returns.std() * annual_scale),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((growth / growth.cummax().clip(lower=1) - 1).min()),
        "total_return": final - 1,
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def validate_parameters(params, size):
    friction = (params.cost_bps + params.slippage_bps) / 10_000
    if not (
        params.lookback_sessions >= 2
        and 0 <= params.mean_shrinkage <= 1
        and 0 <= params.covariance_shrinkage <= 1
        and params.risk_aversion > 0
        and 1 / size <= params.max_weight <= 1
        and 0 <= params.no_trade_band_bps < 10_000
        and min(params.cost_bps, params.slippage_bps) >= 0
        and friction < min(params.turnover_penalty, 1)
    ):
        raise ValueError("Invalid optimisation or execution parameters")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free = config["risk_free"]
    symbols = list(dict.fromkeys([*universe, benchmark, risk_free]))
    if len(universe) < 2 or len(set(universe)) != len(universe) or not all(
        re.fullmatch(r"[A-Z][A-Z0-9.]*", symbol) for symbol in symbols
    ):
        raise ValueError("Expected distinct ETF symbols in the universe")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    lag = config["signal_lag_sessions"]
    delay = config["distribution_delay_sessions"]
    capital = config["initial_capital"]
    if not data_start < start < is_end < end or min(lag, delay) < 1 or capital <= 0:
        raise ValueError("Invalid backtest dates, lags, or initial capital")
    params = Parameters(**{name: config[name] for name in Parameters.__dataclass_fields__})
    variants = [(changes, replace(params, **changes)) for changes in config["robustness"]]
    if len({params, *(variant for _, variant in variants)}) != len(variants) + 1:
        raise ValueError("Robustness specifications must be distinct")
    for specification in [params, *(variant for _, variant in variants)]:
        validate_parameters(specification, len(universe))

    raw, fetched_at = fetch_market_data(symbols, data_start, end)
    market = prepare_market(raw, symbols, end)
    dates = market.closes.loc[start:end].index
    is_dates = dates[dates <= is_end]
    oos_dates = dates[dates > is_end]
    if min(len(is_dates), len(oos_dates)) < 2:
        raise ValueError("Expected at least two sessions in each reporting period")
    risk_free_returns = market.returns[risk_free]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance unadjusted-for-dividends daily OHLC; split factors reversed for share sizing; ex-date cash distributions")

    print("ROBUSTNESS: IS only")
    for changes, variant in variants:
        targets = monthly_targets(market, universe, is_dates, lag, variant)
        result = simulate(market, universe, is_dates, targets, delay, capital, variant)
        print(json.dumps({"parameters": changes, "is": metrics(result, risk_free_returns)}, allow_nan=False))
    targets = monthly_targets(market, universe, dates, lag, params)
    results = simulate(market, universe, dates, targets, delay, capital, params)
    passive_params = replace(params, max_weight=1.0, no_trade_band_bps=0)
    passive = simulate(
        market, [benchmark], dates, {dates[0]: np.ones(1)}, delay, capital, passive_params,
    )
    report = {
        "strategy": config["strategy"],
        "data_range": [dates[0].date().isoformat(), dates[-1].date().isoformat()],
        "is": metrics(results.loc[is_dates], risk_free_returns),
        "oos": metrics(results.loc[oos_dates], risk_free_returns),
        "full": metrics(results, risk_free_returns),
        "benchmark": metrics(passive, risk_free_returns),
    }
    if min(report["is"]["n_trades"], report["oos"]["n_trades"]) == 0:
        raise RuntimeError("Official strategy has no simulated trades in a reporting period")
    print(f"PARAM_COMBOS_TRIED: {len(variants) + 1}")
    for label in ("is", "oos", "full", "benchmark"):
        name = f"BENCHMARK {benchmark}" if label == "benchmark" else label.upper()
        print(f"{name}: {json.dumps(report[label], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

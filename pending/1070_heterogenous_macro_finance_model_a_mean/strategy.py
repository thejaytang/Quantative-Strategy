"""Coupled financial-stress states for monthly SPY/BIL allocation.

Paper: Heterogenous Macro-Finance Model: A Mean-field Game Approach,
Hoang Vu, Tomoyuki Ichiba, 2025. arXiv non-exclusive distribution license.
https://arxiv.org/abs/2502.10666
https://arxiv.org/html/2502.10666v1
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Published implementations consulted for ideas, with no code copied:
EconPDEs.jl (MIT), constrained expert states and crisis regions.
https://github.com/matthieugomez/EconPDEs.jl
https://www.matthieugomez.com/EconPDEs.jl/dev/examples/asset_pricing/brunnermeier_sannikov/
https://github.com/matthieugomez/EconPDEs.jl/blob/main/LICENSE.md
Credit Spread Analyzer (MIT), ETF credit proxies and lagged exposure overlays.
https://github.com/AndrewFSee/credit-spread-analyzer
https://raw.githubusercontent.com/AndrewFSee/credit-spread-analyzer/main/src/models/regime.py
https://raw.githubusercontent.com/AndrewFSee/credit-spread-analyzer/main/src/analysis/leading_indicator.py
Deep-MacroFin (MIT), related continuous-time equilibrium methods.
https://pypi.org/project/deep-macrofin/

Data source: Yahoo Finance daily ETF prices and distributions via yfinance.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


TRADING_DAYS = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted Open/Close; cash distributions on ex-date; auto_adjust=False"


# --- DATA FETCH (network) ---
import yfinance as yf


def fetch_data(tickers, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {}
    for ticker in tickers:
        if not re.fullmatch(r"[A-Z]{1,6}", ticker):
            raise ValueError(f"Expected a U.S. ETF ticker, got {ticker!r}")
        paths[ticker] = cache / f"yahoo_{ticker}_{start:%Y%m%d}_{end:%Y%m%d}.csv"

    missing = {ticker: path for ticker, path in paths.items() if not path.is_file()}
    if missing:
        # Keep yfinance's transient metadata and anonymous session cookies local to the download.
        with TemporaryDirectory(dir=cache) as support_cache:
            yf.set_tz_cache_location(support_cache)
            yf.config.debug.hide_exceptions = False
            try:
                for ticker, path in missing.items():
                    download_csv(ticker, path, start, end + pd.Timedelta(days=1))
            finally:
                yf.set_tz_cache_location(str(cache))

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open("rb") as stream:
            header = stream.readline().decode().rstrip("\r\n")
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[ticker] = pd.read_csv(stream)

    return tables, max(timestamps).isoformat(timespec="seconds")


def download_csv(ticker, path, start, end_exclusive):
    raw = yf.Ticker(ticker).history(
        start=start.date().isoformat(),
        end=end_exclusive.date().isoformat(),
        interval="1d",
        actions=True,
        auto_adjust=False,
        repair=False,
        keepna=True,
        timeout=10,
    )
    if raw.empty:
        raise ValueError(f"Yahoo returned no data for {ticker}")
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    contents = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as staged:
        staged.write(contents)
        staged_path = Path(staged.name)
    staged_path.replace(path)


# --- END DATA FETCH ---


def market_frames(tables, equity, bills, data_start, start, end):
    prices = {}
    for ticker, table in tables.items():
        # Yahoo's timestamps represent dates in the local U.S. exchange timezone.
        dates = pd.DatetimeIndex(pd.to_datetime(table["Date"].str.slice(0, 10), format="%Y-%m-%d"))
        if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid session dates for {ticker}")
        table = table.set_index(dates).loc[data_start:end]
        frame = table[["Open", "Close", "Dividends"]].copy()
        if "Capital Gains" in table:
            frame["Dividends"] += table["Capital Gains"]
        prices[ticker] = frame

    sessions = prices[equity].index
    if (sessions.empty or sessions[0] > data_start + pd.Timedelta(days=7)
            or sessions[-1] < end - pd.Timedelta(days=7)):
        raise ValueError(f"{equity} does not cover the requested date range")

    for ticker, frame in prices.items():
        required_dates = sessions[sessions >= start] if ticker == bills else sessions
        required = frame.reindex(required_dates)
        if (not np.isfinite(required.to_numpy()).all()
                or (required[["Open", "Close"]] <= 0).any().any()
                or (required["Dividends"] < 0).any()):
            raise ValueError(f"Missing or invalid prices or distributions for {ticker}")

    def field(name):
        return pd.DataFrame({ticker: frame[name] for ticker, frame in prices.items()}, index=sessions)

    return field("Open"), field("Close"), field("Dividends")


def stress_scores(total_return, universe, settings):
    log_returns = np.log1p(total_return)
    equity = log_returns[universe["equity"]]
    banks = log_returns[universe["regional_banks"]]
    bonds = log_returns[universe["corporate_bonds"]]
    treasuries = log_returns[universe["intermediate_treasuries"]]
    shock = settings["shock_sessions"]
    measures = pd.DataFrame({
        "bank_stress": (equity - banks).rolling(shock).sum(),
        "credit_stress": (treasuries - bonds).rolling(shock).sum(),
        "market_volatility": 0.5 * np.log(equity.pow(2).rolling(shock).mean()),
    })
    baseline = measures.rolling(settings["baseline_sessions"])
    clip = settings["clip_z"]
    scores = (measures - baseline.mean().shift(1)) / baseline.std().shift(1)
    return scores.clip(-clip, clip)


def equity_targets(total_return, universe, settings):
    scores = stress_scores(total_return, universe, settings)
    inputs = scores.dropna()
    if inputs.empty or not inputs.index.equals(scores.loc[inputs.index[0]:].index):
        raise ValueError("Insufficient or interrupted history for the stress states")

    stress_speed = 1 - 0.5 ** (1 / settings["expert_stress_half_life"])
    recovery_speed = 1 - 0.5 ** (1 / settings["expert_recovery_half_life"])
    market_speed = 1 - 0.5 ** (1 / settings["market_half_life"])
    feedback = settings["cross_feedback"]
    expert_mix = settings["expert_weight"]
    expert_stress = market_stress = 0.0
    composite = []

    for bank_z, credit_z, volatility_z in inputs.itertuples(index=False, name=None):
        expert_input = 0.5 * (bank_z + credit_z) + feedback * max(market_stress, 0.0)
        market_input = 0.5 * (volatility_z + credit_z) + feedback * max(expert_stress, 0.0)
        expert_speed = stress_speed if expert_input > expert_stress else recovery_speed
        expert_stress += expert_speed * (expert_input - expert_stress)
        market_stress += market_speed * (market_input - market_stress)
        composite.append(expert_mix * expert_stress + (1 - expert_mix) * market_stress)

    tiers = np.searchsorted(settings["stress_thresholds"], composite, side="right")
    weights = np.asarray(settings["equity_weights"], dtype=float)[tiers]
    return pd.Series(weights, index=inputs.index).reindex(total_return.index)


def monthly_targets(close_targets, start, lag):
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Execution lag must be at least one trading session")
    months = pd.Series(close_targets.index.to_period("M"), index=close_targets.index)
    first_session = months.ne(months.shift(1))
    targets = close_targets.shift(lag).loc[first_session].loc[start:]
    if targets.empty or targets.isna().any() or targets.index[0] != close_targets.loc[start:].index[0]:
        raise ValueError("Start on the first session of a month after the signal warmup")
    return targets


def simulate(open_prices, close_prices, distributions, targets, cost_bps, slippage_bps):
    rate = (cost_bps + slippage_bps) / 10_000
    if not (cost_bps >= 0 and slippage_bps >= 0 and rate < 1):
        raise ValueError("Costs and slippage must be nonnegative with a combined rate below 100%")
    if not targets.between(0, 1).all():
        raise ValueError("Equity weights must be between zero and one")

    positions = np.zeros(2)
    cash = previous_value = 1.0
    rows = []
    open_targets = targets.reindex(open_prices.index).to_numpy()
    for opens, closes, payments, equity_weight in zip(
        open_prices.to_numpy(), close_prices.to_numpy(), distributions.to_numpy(), open_targets, strict=True
    ):
        cash += float(positions @ payments)
        turnover, trade_count = 0.0, 0
        if np.isfinite(equity_weight):
            # Mark existing shares at the open, sell first, then fund purchases from cash.
            marked = positions * opens
            open_value = cash + marked.sum()
            desired = open_value * np.array([equity_weight, 1 - equity_weight]) - marked
            desired[np.abs(desired) < 1e-12 * open_value] = 0.0

            sold = np.maximum(-desired, 0.0)
            cash += float(sold.sum()) * (1 - rate)
            bought = np.maximum(desired, 0.0)
            purchase_cost = float(bought.sum()) * (1 + rate)
            if purchase_cost > cash:
                bought *= cash / purchase_cost
            cash -= float(bought.sum()) * (1 + rate)
            if cash < -1e-12 * open_value:
                raise ArithmeticError("The rebalance spent more than its available cash")
            cash = max(cash, 0.0)
            positions = (marked - sold + bought) / opens
            turnover = float((bought + sold).sum() / open_value)
            trade_count = int(np.count_nonzero(bought + sold))

        current_value = cash + float(positions @ closes)
        rows.append((current_value / previous_value - 1, turnover, trade_count))
        previous_value = current_value

    return pd.DataFrame(rows, index=open_prices.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bills_return):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("At least two sessions are required to compute metrics")
    excess = returns - bills_return.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    ann_factor = np.sqrt(TRADING_DAYS)

    def sharpe(series):
        volatility = series.std()
        return float(ann_factor * series.mean() / volatility) if volatility > 0 else None

    return {
        "cagr": float(growth[-1] ** (TRADING_DAYS / len(returns)) - 1),
        "ann_vol": float(returns.std() * ann_factor),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe, signal, execution = (config[key] for key in ("universe", "signal", "execution"))
    data_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Expected data_start < start < is_end < end")

    equity, bills = universe["equity"], universe["bills"]
    tables, fetched_at = fetch_data(universe.values(), data_start, end)
    opens, closes, distributions = market_frames(tables, equity, bills, data_start, start, end)
    total_return = (closes + distributions) / closes.shift(1) - 1
    lag = execution["execution_lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    close_targets = equity_targets(total_return, universe, signal)
    targets = monthly_targets(close_targets, start, lag)

    # Prior results and execution targets must be invariant to discarding later data.
    is_returns = total_return.loc[:is_end]
    is_close_targets = equity_targets(is_returns, universe, signal)
    pd.testing.assert_series_equal(close_targets.loc[:is_end], is_close_targets)
    is_targets = monthly_targets(is_close_targets, start, lag)
    pd.testing.assert_series_equal(targets.loc[:is_end], is_targets)

    traded = [equity, bills]
    market = tuple(frame.loc[start:, traded] for frame in (opens, closes, distributions))
    bills_return = total_return.loc[market[0].index, bills].copy()
    first_day = bills_return.index[0]
    bills_return.at[first_day] = closes.at[first_day, bills] / opens.at[first_day, bills] - 1
    daily_results = simulate(*market, targets, cost, slippage)
    benchmark_targets = pd.Series(1.0, index=targets.index)
    benchmark_results = simulate(*market, benchmark_targets, cost, slippage)

    def periods(history):
        return {
            "is": metrics(history.loc[:is_end], bills_return),
            "oos": metrics(history.loc[history.index > is_end], bills_return),
            "full": metrics(history, bills_return),
        }

    official = periods(daily_results)
    benchmark = periods(benchmark_results)
    if targets.nunique() < 2 or official["full"]["n_trades"] < 2:
        raise ValueError("The official run must change exposure and record actual simulated fills")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("LOOK_AHEAD_CHECK: lagged open fills; ETF close data; split-consistent ratios; IS prefix matched")
    print("ROBUSTNESS (IS only)")
    robustness = config["robustness"]
    baseline_cases = [
        (f"baseline_sessions={window}", {**signal, "baseline_sessions": window}, slippage)
        for window in robustness["baseline_sessions"]
    ]
    variants = [
        *baseline_cases,
        ("no_cross_feedback", {**signal, "cross_feedback": robustness["no_feedback"]}, slippage),
        ("higher_slippage", signal, robustness["high_slippage_bps"]),
    ]
    is_market = tuple(frame.loc[:is_end] for frame in market)
    print(f"default: {json.dumps(official['is'], allow_nan=False)}")
    for label, settings, variant_slippage in variants:
        variant_close = equity_targets(is_returns, universe, settings)
        variant_targets = monthly_targets(variant_close, start, lag)
        variant_results = simulate(*is_market, variant_targets, cost, variant_slippage)
        print(f"{label}: {json.dumps(metrics(variant_results, bills_return), allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(official[label], allow_nan=False)}")
        print(f"BENCHMARK {equity} {label.upper()}: {json.dumps(benchmark[label], allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": f"{daily_results.index[0].date()} to {daily_results.index[-1].date()}",
        **official,
        "benchmark": {"name": equity, **benchmark["full"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

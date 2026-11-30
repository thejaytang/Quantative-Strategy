"""Monthly long-only EWMA-PC1 equity portfolio.

Paper: Andrew Kangmin Kim and Aurora Neyan Zhou (2026),
EWMA Principal Eigenportfolios of Equity Returns: Market Representation and
Beta-Hedging Performance. https://arxiv.org/abs/2611.20363
Full text: https://arxiv.org/html/2611.20363v1 (arXiv perpetual non-exclusive license).

References, read for methodology; implementation written independently:
PyPortfolioOpt exp_cov (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
CuML equity eigenportfolio notebook (no license declared):
https://github.com/titmy/eigen-portfolio-construction/blob/master/Eigen_Protfolio_Construction_with_CuML.ipynb
Related educational notes, read only (licenses not confirmed):
https://github.com/quantopian/research_public/blob/master/notebooks/lectures/PCA/notebook.ipynb
https://www.quantconnect.com/docs/v2/research-environment/applying-research/pca-and-pairs-trading

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
"""

import hashlib
import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split/dividend-adjusted OHLC (total-return)"


@dataclass(frozen=True)
class Parameters:
    volatility_half_life: float
    matrix_half_life: float
    min_volatility_observations: int
    min_names: int
    max_return_gap_days: int
    volatility_floor: float
    standardized_return_clip: float
    min_signed_loading_fraction: float
    cost_bps: float
    slippage_bps: float

    @property
    def trading_cost(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def load_raw_prices(tickers, data_start, end):
    """Return the unfiltered yfinance table and its original fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start_date = data_start.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    cache_key = json.dumps([sorted(tickers), start_date, end_exclusive, "auto_adjust=true"])
    digest = hashlib.sha256(cache_key.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_daily_{digest}.csv"

    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as staging:
            # Keep yfinance's transient cookie and timezone caches inside this folder.
            yf.set_tz_cache_location(staging)
            raw = yf.download(
                tickers,
                start=start_date,
                end=end_exclusive,
                interval="1d",
                auto_adjust=True,
                actions=False,
                repair=False,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                progress=False,
                threads=False,
                timeout=12,
            )
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned no price history.")
            for field in ("Open", "Close"):
                missing = raw[field].reindex(columns=tickers).isna().all()
                if missing.any():
                    symbols = ", ".join(missing.index[missing])
                    raise RuntimeError(f"Yahoo Finance returned no {field} history for {symbols}.")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance returns a table. Serialize that table before any research transforms.
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            staged_snapshot = Path(staging) / snapshot.name
            staged_snapshot.write_bytes(f"# fetched_at={fetched_at}\n".encode() + csv_bytes)
            staged_snapshot.replace(snapshot)

    metadata, csv_bytes = snapshot.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not metadata.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {snapshot}.")
    fetched_at = metadata[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, references, data_start, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.has_duplicates:
        raise ValueError("Expected a unique date index in the price table.")
    raw = raw.sort_index().loc[data_start:end]
    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    opens = opens.where(np.isfinite(opens) & opens.gt(0))
    closes = closes.where(np.isfinite(closes) & closes.gt(0))
    if len(opens) == 0 or opens.index[-1] < end - pd.Timedelta(days=4):
        raise ValueError("Yahoo price history does not reach the configured end date.")
    for prices in (opens, closes):
        if prices.loc[:, references].isna().any().any():
            raise ValueError("Missing open or close for a benchmark or the BIL proxy.")
    return opens, closes


def pc1_weights(second_moment, eligible, volatility, min_signed_fraction):
    active_matrix = second_moment[np.ix_(eligible, eligible)]
    _, eigenvectors = np.linalg.eigh(active_matrix)
    loading = eigenvectors[:, -1] / volatility[eligible]
    signed_sum = loading.sum()
    if abs(signed_sum) <= min_signed_fraction * np.abs(loading).sum():
        return None
    long_loading = np.maximum(np.sign(signed_sum) * loading, 0)
    weights = np.zeros(len(volatility))
    weights[eligible] = long_loading / long_loading.sum()
    return weights


def build_targets(closes, start, warmup_sessions, lag, interval, params):
    """Generate fill dates from session indices and target weights from prior closes."""
    first_fill = closes.index.searchsorted(start)
    if first_fill - lag + 1 < warmup_sessions:
        raise ValueError("Insufficient history before the initial signal.")
    fill_rows = np.arange(first_fill, len(closes), interval)
    signal_rows = {row - lag: closes.index[row] for row in fill_rows}
    returns = closes.pct_change(fill_method=None)
    long_gap = closes.index.to_series().diff().dt.days.gt(params.max_return_gap_days)
    returns.loc[long_gap] = np.nan
    vol_decay = 2 ** (-1 / params.volatility_half_life)
    matrix_decay = 2 ** (-1 / params.matrix_half_life)
    second_moment = np.eye(closes.shape[1])
    variance = np.zeros(closes.shape[1])
    observations = np.zeros(closes.shape[1], dtype=int)
    targets = {}

    for row, daily_return in enumerate(returns.to_numpy()[:max(signal_rows) + 1]):
        valid = np.isfinite(daily_return)
        eligible = valid & (observations >= params.min_volatility_observations)
        volatility = np.maximum(np.sqrt(variance), params.volatility_floor)
        standardized = np.zeros_like(variance)
        standardized[eligible] = np.clip(
            daily_return[eligible] / volatility[eligible],
            -params.standardized_return_clip,
            params.standardized_return_clip,
        )
        second_moment *= matrix_decay
        second_moment += (1 - matrix_decay) * np.outer(standardized, standardized)

        squared = daily_return[valid] ** 2
        variance[valid] = np.where(
            observations[valid] == 0,
            squared,
            vol_decay * variance[valid] + (1 - vol_decay) * squared,
        )
        observations[valid] += 1

        if row in signal_rows:
            eligible = valid & (observations >= params.min_volatility_observations)
            if eligible.sum() < params.min_names:
                continue
            volatility = np.maximum(np.sqrt(variance), params.volatility_floor)
            weights = pc1_weights(
                second_moment, eligible, volatility, params.min_signed_loading_fraction,
            )
            if weights is not None:
                targets[signal_rows[row]] = weights

    return targets, len(fill_rows) - len(targets)


def fill_at_open(positions, cash, inferred_open, has_open, weights, cost):
    """Sell first and scale buys to available cash, including costs."""
    opening_values = positions * inferred_open
    opening_value = cash + opening_values.sum()
    desired = opening_value * weights
    directions = np.where(has_open, desired - opening_values, 0)
    directions[np.abs(directions) <= opening_value * 1e-12] = 0
    sells = np.maximum(-directions, 0)
    buys = np.maximum(directions, 0)
    cash += sells.sum() * (1 - cost)
    buy_cost = buys.sum() * (1 + cost)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash -= buys.sum() * (1 + cost)
    if cash < -opening_value * 1e-12:
        raise RuntimeError("A rebalance exceeded available cash.")
    next_values = opening_values + buys - sells
    positions[has_open] = next_values[has_open] / inferred_open[has_open]
    turnover = (sells.sum() + buys.sum()) / opening_value
    trades = np.count_nonzero(sells) + np.count_nonzero(buys)
    return max(0.0, cash), turnover, trades


def backtest(opens, closes, targets, trading_cost):
    """Simulate fractional adjusted units and value the portfolio after each close."""
    cash = close_value = 1.0
    positions = np.zeros(opens.shape[1])
    last_mark = np.zeros_like(positions)
    rows = []
    for day, open_prices, close_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        has_open = np.isfinite(open_prices)
        open_marks = np.where(has_open, open_prices, last_mark)
        turnover = trades = 0
        if day in targets:
            cash, turnover, trades = fill_at_open(
                positions, cash, open_marks, has_open, targets[day], trading_cost,
            )
        last_mark = np.where(np.isfinite(close_prices), close_prices, open_marks)
        value = cash + positions @ last_mark
        if not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Invalid portfolio value on {day.date()}.")
        rows.append((value / close_value - 1, turnover, trades))
        close_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, bill_returns):
    daily = daily_results["return"].to_numpy()
    excess = daily - bill_returns.loc[daily_results.index].to_numpy()
    log_growth = np.r_[0.0, np.log1p(daily).cumsum()]
    peak = np.maximum.accumulate(log_growth)
    daily_vol = daily.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(np.expm1(log_growth[-1] * SESSIONS_PER_YEAR / len(daily))),
        "ann_vol": float(daily_vol * annualizer),
        "sharpe": float(daily.mean() / daily_vol * annualizer) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float(np.expm1(log_growth - peak).min()),
        "total_return": float(np.expm1(log_growth[-1])),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def report(label, daily_results, bill_returns, is_end):
    periods = {
        "is": daily_results.loc[:is_end],
        "oos": daily_results.loc[daily_results.index > is_end],
        "full": daily_results,
    }
    result = {}
    for name, daily in periods.items():
        result[name] = metrics(daily, bill_returns)
        print(f"{label} {name.upper()}: {json.dumps(result[name], allow_nan=False)}")
    return result


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe = config["universe"]
    benchmark, equal_weight, risk_free = (
        config[key] for key in ("benchmark", "equal_weight_benchmark", "risk_free_proxy")
    )
    references = [benchmark, equal_weight, risk_free]
    tickers = [*universe, *references]
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    warmup = config["warmup_sessions"]
    lag = config["execution_lag_sessions"]
    interval = config["rebalance_interval"]
    if not data_start < start < is_end < end:
        raise ValueError("Dates must be in increasing order.")
    if any(type(value) is not int or value < 1 for value in (warmup, lag, interval)):
        raise ValueError("Warm-up, execution lag and rebalance interval must be positive integers.")
    if len(tickers) != len(set(tickers)):
        raise ValueError("Universe and reference symbols must be distinct.")
    if not all(re.fullmatch(r"[A-Z]{1,5}(?:-[A-Z])?", ticker) for ticker in tickers):
        raise ValueError("Use US-listed stock or ETF ticker symbols.")

    params = Parameters(**config["parameters"])
    robustness = [(changes, replace(params, **changes)) for changes in config["robustness"]]
    cases = [params, *(case for _, case in robustness)]
    if len(cases) != len(set(cases)):
        raise ValueError("Repeated parameter combinations.")
    for case in cases:
        if (
            not 2 <= case.min_names <= len(universe)
            or min(case.volatility_half_life, case.matrix_half_life,
                   case.min_volatility_observations, case.max_return_gap_days,
                   case.volatility_floor, case.standardized_return_clip) <= 0
            or not 0 < case.min_signed_loading_fraction < 1
            or min(case.cost_bps, case.slippage_bps) < 0
            or not 0 <= case.trading_cost < 1
        ):
            raise ValueError(f"Invalid parameters: {case}")

    raw, fetched_at = load_raw_prices(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    opens, closes = prepare_prices(raw, tickers, references, data_start, end)
    eval_opens = opens.loc[start:]
    eval_closes = closes.loc[start:]
    if len(eval_opens.loc[:is_end]) < 2 or len(eval_opens.loc[eval_opens.index > is_end]) < 2:
        raise ValueError("Both evaluation periods need at least two sessions.")
    first_day = eval_opens.index[0]
    bill_returns = closes[risk_free].pct_change(fill_method=None).loc[start:].copy()
    bill_returns.loc[first_day] = closes.at[first_day, risk_free] / opens.at[first_day, risk_free] - 1
    stock_closes = closes[universe]
    stock_eval_opens = eval_opens[universe]
    stock_eval_closes = eval_closes[universe]

    print("ROBUSTNESS (IS only)")
    for changes, case in robustness:
        targets, _ = build_targets(stock_closes.loc[:is_end], start, warmup, lag, interval, case)
        result = backtest(
            stock_eval_opens.loc[:is_end], stock_eval_closes.loc[:is_end], targets,
            case.trading_cost,
        )
        stats = metrics(result, bill_returns)
        print(f"{json.dumps(changes)}: {json.dumps(stats, allow_nan=False)}")

    targets, missed = build_targets(stock_closes, start, warmup, lag, interval, params)
    official = backtest(stock_eval_opens, stock_eval_closes, targets, params.trading_cost)
    strategy_result = report("STRATEGY", official, bill_returns, is_end)
    if min(strategy_result["is"]["n_trades"], strategy_result["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official run requires fills in both evaluation periods.")
    benchmark_result = None
    for symbol in (benchmark, equal_weight):
        comparison = backtest(
            eval_opens[[symbol]], eval_closes[[symbol]], {first_day: np.ones(1)}, params.trading_cost,
        )
        result = report(f"BENCHMARK {symbol}", comparison, bill_returns, is_end)
        if symbol == benchmark:
            benchmark_result = result["full"]
    print(f"MISSED_REBALANCES: {missed}")
    print(f"PARAM_COMBOS_TRIED: {len(cases)}")
    summary = {
        "strategy": config["strategy"],
        "data_range": {"start": str(first_day.date()), "end": str(official.index[-1].date())},
        **strategy_result,
        "benchmark": benchmark_result,
    }
    print("RESULTS_JSON: " + json.dumps(summary, allow_nan=False))


if __name__ == "__main__":
    main()

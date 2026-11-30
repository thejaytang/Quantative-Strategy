"""Constrained pairs liquidation on daily US equity prices.

Paper: Ruyi Liu, Jingzhi Tie, Zhen Wu, Qing Zhang (2023),
Pairs Trading: An Optimal Selling Rule with Constraints (CC0 1.0).
https://arxiv.org/abs/2307.15300
Data source: Yahoo Finance (https://finance.yahoo.com), via yfinance.
Read-only research references, with no source code copied:
ArbitrageLab OU model (BSD-3-Clause)
https://github.com/hudson-and-thames/arbitragelab/blob/master/arbitragelab/optimal_mean_reversion/ou_model.py
https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt
https://pypi.org/project/arbitragelab/
sbaijal rolling OU threshold framework (no license posted)
https://github.com/sbaijal/pairs-trading-optimal-threshold
QuantConnect optimal stopping tutorial (no license posted on the page)
https://www.quantconnect.com/research/15294/optimal-pairs-trading/
Pairs Trading with State-Space Models replication (no license posted)
https://github.com/HUGO-ROCHA-MONDRAGON/PAIRS_TRADING_SSM
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC, normalized from first close; ex-date cash distributions"


@dataclass(frozen=True)
class Parameters:
    signal_lag_sessions: int
    entry_lookback_sessions: int
    entry_z: float
    gbm_lookback_sessions: int
    discount_rate: float
    reopen_rate: float
    suspension_rate: float
    permission_seed: int
    leg_fraction: float
    loss_ratio: float
    max_age_sessions: int
    commission_bps: float
    slippage_bps: float
    borrow_bps: float

    def __post_init__(self):
        if (
            self.signal_lag_sessions < 1
            or min(self.entry_lookback_sessions, self.gbm_lookback_sessions) < 2
            or self.max_age_sessions < 1
            or not (0 < self.leg_fraction < 0.5)
            or not (self.entry_z > 0 and self.loss_ratio > 1)
            or not (min(self.discount_rate, self.reopen_rate, self.suspension_rate) > 0)
            or not (0 <= self.commission_bps < 10000 and 0 <= self.slippage_bps < 10000)
            or not (0 <= self.borrow_bps < 10000)
        ):
            raise ValueError("Invalid signal, execution, financing or model parameters")

    @property
    def buy_factor(self):
        return (1 + self.slippage_bps / 10000) * (1 + self.commission_bps / 10000)

    @property
    def sell_factor(self):
        return (1 - self.slippage_bps / 10000) * (1 - self.commission_bps / 10000)


@dataclass(frozen=True)
class Signal:
    fill_index: int
    reason: str
    threshold: float | None = None


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Return unmodified Yahoo history tables and the timestamp of each CSV."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    if any(not symbol.isascii() or not symbol.isalpha() or not symbol.isupper() for symbol in symbols):
        raise ValueError("Use US equity or ETF ticker symbols")
    paths = {symbol: cache_dir / f"{symbol}_{start}_{end}.csv" for symbol in symbols}
    missing = [symbol for symbol, path in paths.items() if not path.exists()]
    if missing:
        import yfinance as yf

        # Keep yfinance's temporary timezone and anonymous session metadata here.
        with TemporaryDirectory(dir=cache_dir, prefix="yf_") as work_dir:
            yf.set_tz_cache_location(work_dir)
            for symbol in missing:
                downloaded = yf.download(
                    symbol, start=start,
                    end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, ignore_tz=True, threads=False, progress=False,
                    multi_level_index=False, timeout=12,
                )
                if downloaded is None or downloaded.empty:
                    raise RuntimeError(f"Yahoo returned no daily history for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as out:
                    temporary_path = Path(out.name)
                    out.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    # yfinance returns a DataFrame. Preserve its complete CSV serialization.
                    out.write(downloaded.to_csv().encode("utf-8"))
                temporary_path.replace(paths[symbol])

    raw, timestamps = {}, {}
    for symbol, path in paths.items():
        with path.open(encoding="utf-8") as source:
            tag, separator, stamp = source.readline().strip().partition("=")
            if tag != "# fetched_at" or not separator or not stamp:
                raise ValueError(f"Missing fetch timestamp in {path.name}")
            timestamps[symbol] = datetime.fromisoformat(stamp)
            raw[symbol] = pd.read_csv(source, index_col=0, parse_dates=True)
    return raw, timestamps
# --- END DATA FETCH ---


def prepare_prices(raw, symbols, dates):
    market = {}
    start = pd.Timestamp(dates["download_start"])
    end = pd.Timestamp(dates["backtest_end"])
    for symbol in symbols:
        table = raw[symbol].sort_index().loc[start:end]
        if table.empty or not table.index.is_unique:
            raise ValueError(f"Empty or duplicate daily history for {symbol}")
        price = table[["Open", "Close"]].copy()
        price["Distribution"] = table["Dividends"]
        if "Capital Gains" in table:
            price["Distribution"] += table["Capital Gains"]
        # A future split multiplies the saved prices and this initial scale equally.
        market[symbol] = price / price["Close"].iloc[0]

    calendar = market[symbols[2]].index
    if calendar[0] > start + pd.Timedelta(days=7) or calendar[-1] < end - pd.Timedelta(days=4):
        raise ValueError("SPY history does not cover the configured dates")
    for symbol in symbols:
        first = market[symbol].index[0]
        if symbol != symbols[3] and first > calendar[0]:
            raise ValueError(f"{symbol} lacks the start of the price history")
        aligned = market[symbol].reindex(calendar[calendar >= first])
        if not np.isfinite(aligned.to_numpy()).all() or (aligned[["Open", "Close"]] <= 0).any().any():
            raise ValueError(f"Missing or invalid daily price or distribution for {symbol}")
        market[symbol] = aligned
    return market


def liquidation_threshold(drift_long, drift_short, half_ratio_variance, rho, reopen, suspend, proceeds_ratio):
    """Liu et al. (21), expressed with the positive terms in Appendix (26)."""
    if not (rho > max(drift_long, drift_short) and half_ratio_variance > 0):
        return None
    sigma = half_ratio_variance
    linear = drift_short - drift_long - sigma
    discount_long = rho - drift_long
    discount_short = rho - drift_short

    def negative_root(discount):
        discriminant = math.sqrt(linear**2 + 4 * sigma * discount)
        if linear >= 0:
            return (-linear - discriminant) / (2 * sigma)
        return -2 * discount / (discriminant - linear)

    delta_one = negative_root(discount_long)
    delta_three = negative_root(discount_long + reopen + suspend)
    discount_closed = discount_long + reopen
    discriminant = math.sqrt(linear**2 + 4 * sigma * discount_closed)
    gamma_two = (-linear + discriminant) / (2 * sigma)
    eta = reopen / suspend
    gap = delta_one - delta_three
    wait_long = discount_long / (discount_long + reopen)
    wait_short = discount_short / (discount_short + reopen)
    common = (1 + eta) * (gamma_two - delta_three)
    numerator = common * -delta_one + wait_long * gap * gamma_two
    denominator = common * (1 - delta_one) + wait_short * gap * (gamma_two - 1)
    return proceeds_ratio * numerator / denominator


def permission_chain(size, parameters):
    """Sample exp(Q / 252) in market time, independently of prices."""
    rng = np.random.default_rng(parameters.permission_seed)
    stationary_on = parameters.reopen_rate / (parameters.reopen_rate + parameters.suspension_rate)
    jump = -math.expm1(-(parameters.reopen_rate + parameters.suspension_rate) / SESSIONS_PER_YEAR)
    switch_on = stationary_on * jump
    switch_off = (1 - stationary_on) * jump
    draws = rng.random(size)
    allowed = np.empty(size, dtype=bool)
    allowed[0] = draws[0] < stationary_on
    for index in range(1, size):
        if allowed[index - 1]:
            allowed[index] = draws[index] >= switch_off
        else:
            allowed[index] = draws[index] < switch_on
    return allowed


def entry_statistics(log_prices, parameters):
    log_ratio = log_prices.iloc[:, 1] - log_prices.iloc[:, 0]
    history = log_ratio.shift(1).rolling(parameters.entry_lookback_sessions)
    entry_scores = ((log_ratio - history.mean()) / history.std()).to_numpy()
    log_changes = log_prices.diff()
    window = log_changes.rolling(parameters.gbm_lookback_sessions)
    drifts = ((window.mean() + window.var() / 2) * SESSIONS_PER_YEAR).to_numpy()
    log_ratio_var = log_ratio.diff().rolling(parameters.gbm_lookback_sessions).var()
    half_variances = (log_ratio_var * (SESSIONS_PER_YEAR / 2)).to_numpy()
    return entry_scores, drifts, half_variances


def run_strategy(market, pair, start, end, parameters):
    long_symbol, short_symbol = pair
    long_prices = market[long_symbol].loc[:end]
    short_prices = market[short_symbol].loc[:end]
    dates = long_prices.index
    first = dates.searchsorted(start)
    if first == len(dates) or first < max(parameters.entry_lookback_sessions, parameters.gbm_lookback_sessions):
        raise ValueError("Insufficient warmup or no dates in the backtest interval")

    closes = np.column_stack((long_prices["Close"], short_prices["Close"]))
    opens = np.column_stack((long_prices["Open"], short_prices["Open"]))
    payouts = np.column_stack((long_prices["Distribution"], short_prices["Distribution"]))
    scores, drifts, half_variances = entry_statistics(
        pd.DataFrame(np.log(closes), index=dates), parameters,
    )
    allowed = permission_chain(len(dates) - first, parameters)
    cash = previous_equity = 1.0
    positions = np.zeros(2)
    entered_at = None
    threshold = None
    risk_exit = None
    pending = None
    rows = []
    buy_factor, sell_factor = parameters.buy_factor, parameters.sell_factor

    for index in range(first, len(dates)):
        permitted = allowed[index - first]
        days = (dates[index] - dates[index - 1]).days
        cash += float(positions @ payouts[index])
        cash -= abs(positions[1]) * closes[index - 1, 1] * parameters.borrow_bps / 10000 * days / 365
        open_prices = opens[index]
        open_equity = cash + float(positions @ open_prices)
        if cash < 0 or open_equity <= 0:
            raise RuntimeError(f"Cash or equity exhausted before open on {dates[index].date()}")
        legs, turnover, fill, denied = 0, 0.0, "", False

        if pending is not None and pending.fill_index == index:
            if permitted:
                if pending.reason == "entry":
                    leg_value = open_equity * parameters.leg_fraction
                    if leg_value * buy_factor > cash:
                        raise RuntimeError("Insufficient cash for the long leg")
                    positions = np.array([leg_value, -leg_value]) / open_prices
                    cash += leg_value * (sell_factor - buy_factor)
                    entered_at = index
                    threshold = pending.threshold
                    turnover = 2 * leg_value / open_equity
                else:
                    long_value, short_value = positions * open_prices
                    cash += long_value * sell_factor + short_value * buy_factor
                    positions[:] = 0
                    entered_at = threshold = risk_exit = None
                    turnover = (long_value - short_value) / open_equity
                legs, fill = 2, pending.reason
            else:
                denied = True
            pending = None

        close_values = positions * closes[index]
        equity = cash + float(close_values.sum())
        if cash < 0 or equity <= 0:
            raise RuntimeError(f"Cash or equity exhausted on {dates[index].date()}")
        rows.append((equity / previous_equity - 1, turnover, legs, fill, denied, cash))
        previous_equity = equity

        if entered_at is not None:
            value_ratio = -close_values[1] / close_values[0]
            if risk_exit is None:
                if value_ratio >= parameters.loss_ratio:
                    risk_exit = "loss_limit"
                elif index - entered_at >= parameters.max_age_sessions:
                    risk_exit = "age_limit"
            if permitted and pending is None:
                reason = risk_exit
                if reason is None and value_ratio <= threshold:
                    reason = "paper_threshold"
                if reason is not None:
                    pending = Signal(index + parameters.signal_lag_sessions, reason)
        elif permitted and pending is None and np.isfinite(scores[index]) and scores[index] >= parameters.entry_z:
            boundary = liquidation_threshold(
                *drifts[index], half_variances[index], parameters.discount_rate,
                parameters.reopen_rate, parameters.suspension_rate, sell_factor / buy_factor,
            )
            if boundary is not None:
                pending = Signal(index + parameters.signal_lag_sessions, "entry", boundary)

    return pd.DataFrame(
        rows, index=dates[first:],
        columns=["return", "turnover", "legs", "fill", "denied", "cash"],
    )


def run_benchmark(prices, evaluation_index, parameters):
    prices = prices.loc[evaluation_index]
    units = 1 / (prices["Open"].iloc[0] * parameters.buy_factor)
    distributions = prices["Distribution"].copy()
    distributions.iloc[0] = 0.0
    equity = units * (prices["Close"] + distributions.cumsum())
    returns = equity.pct_change()
    returns.iloc[0] = equity.iloc[0] - 1
    benchmark = pd.DataFrame({"return": returns, "turnover": 0.0, "legs": 0})
    benchmark.iloc[0, benchmark.columns.get_loc("turnover")] = 1 / parameters.buy_factor
    benchmark.iloc[0, benchmark.columns.get_loc("legs")] = 1
    return benchmark


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    curve = (1 + returns).cumprod()
    peak = curve.cummax().clip(lower=1.0)
    annualizer = math.sqrt(SESSIONS_PER_YEAR)
    volatility = float(returns.std())
    excess_volatility = float(excess.std())
    return {
        "cagr": float(curve.iloc[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": volatility * annualizer,
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float((curve / peak - 1).min()),
        "total_return": float(curve.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["legs"].sum()),
    }


def summarize(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def print_period(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def execution_info(daily_results):
    executed = daily_results.loc[daily_results["legs"] > 0, "fill"].value_counts()
    return {
        "entries": int(executed.get("entry", 0)),
        "paper_exits": int(executed.get("paper_threshold", 0)),
        "risk_exits": int(executed.get("loss_limit", 0) + executed.get("age_limit", 0)),
        "denied_fills": int(daily_results["denied"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates, universe = config["dates"], config["universe"]
    symbols = tuple(universe[key] for key in ("long", "short", "benchmark", "risk_free"))
    start, is_end, end = map(pd.Timestamp, (dates["backtest_start"], dates["is_end"], dates["backtest_end"]))
    if len(set(symbols)) != 4 or not pd.Timestamp(dates["download_start"]) < start < is_end < end:
        raise ValueError("Use distinct symbols and increasing study dates")
    parameters = Parameters(**config["parameters"])
    raw, timestamps = fetch_raw_prices(symbols, dates["download_start"], dates["backtest_end"])
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat(timespec='seconds')}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    market = prepare_prices(raw, symbols, dates)
    bil = market[universe["risk_free"]]
    risk_free = (bil["Close"] + bil["Distribution"]) / bil["Close"].shift(1) - 1
    required_dates = market[universe["benchmark"]].loc[start:end].index
    if not np.isfinite(risk_free.reindex(required_dates)).all():
        raise ValueError("BIL returns must cover the complete evaluation interval")
    if min((required_dates <= is_end).sum(), (required_dates > is_end).sum()) < 2:
        raise ValueError("Each evaluation period needs at least two complete daily bars")

    robustness = config["robustness"]
    cost_scale = robustness["execution_cost_multiplier"]
    variants = [
        (f"entry_z={level}", replace(parameters, entry_z=level))
        for level in robustness["entry_z"]
    ]
    variants.extend([
        (f"execution_cost_x{cost_scale}", replace(
            parameters, commission_bps=parameters.commission_bps * cost_scale,
            slippage_bps=parameters.slippage_bps * cost_scale,
        )),
        (f"permission_seed={robustness['permission_seed']}", replace(
            parameters, permission_seed=robustness["permission_seed"],
        )),
    ])
    print("ROBUSTNESS (IS ONLY)")
    trials = 0
    for label, alternative in variants:
        sensitivity = run_strategy(market, symbols[:2], start, is_end, alternative)
        trials += 1
        print_period(label, {**metrics(sensitivity, risk_free.loc[:is_end]), **execution_info(sensitivity)})

    daily_results = run_strategy(market, symbols[:2], start, end, parameters)
    trials += 1
    if not daily_results["legs"].any():
        raise RuntimeError("The official parameter set produced no executions")
    evaluations = summarize(daily_results, risk_free, is_end)
    benchmark = run_benchmark(market[universe["benchmark"]], daily_results.index, parameters)
    comparison = {"ticker": universe["benchmark"], **summarize(benchmark, risk_free, is_end)}
    for label, values in evaluations.items():
        print_period(label.upper(), values)
    print_period("BENCHMARK", comparison)
    print_period("EXECUTIONS", execution_info(daily_results))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **evaluations,
        "benchmark": comparison,
    }
    print_period("RESULTS_JSON", results)


if __name__ == "__main__":
    main()

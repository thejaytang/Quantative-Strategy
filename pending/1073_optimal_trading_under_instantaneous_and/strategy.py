"""Daily SPY adaptation of Chan, Sircar and Zimbidis (2025).

Paper: https://arxiv.org/abs/2507.17162 (arXiv non-exclusive distribution).
Full text: https://arxiv.org/html/2507.17162v1 (same arXiv license).
Author revision: https://sircar.princeton.edu/sites/g/files/toruqf5981/files/documents/optimal_trading_revised.pdf
(public manuscript, no separate reuse license stated).
Research references, independently implemented:
  https://github.com/cvxgrp/cvxportfolio (GPL-3.0-or-later)
  https://github.com/cvxgrp/cvxportfolio/blob/master/examples/case_shiller.py (GPL-3.0-or-later)
  https://pypi.org/project/cvxportfolio/ (GPLv3)
  https://github.com/dynamic-trading-RL/dynamic-trading (no explicit license found)
  https://github.com/dynamic-trading-RL/dynamic-trading/blob/main/dynamic_trading/benchmark_agents/agents.py
    (no explicit license found)
  https://github.com/Mrinal-g/dynamic-trading-predictable-returns (MIT)
Data source: https://finance.yahoo.com/ via https://github.com/ranaroussi/yfinance (Apache-2.0).
"""

import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
BPS = 10_000


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    temporary_impact_bps: float
    transient_impact_bps: float
    impact_half_life: float

    @property
    def linear_rate(self):
        return (self.cost_bps + self.slippage_bps) / BPS

    @property
    def temporary_rate(self):
        return self.temporary_impact_bps / BPS

    @property
    def transient_rate(self):
        return self.transient_impact_bps / BPS

    @property
    def retention(self):
        return 0.5 ** (1 / self.impact_half_life)


@dataclass(frozen=True)
class Model:
    fast_vol_window: int
    slow_vol_window: int
    fast_variance_half_life: float
    fast_variance_weight: float
    annual_vol_floor: float
    momentum_windows: list[int]
    momentum_skip: int
    alpha_half_lives: list[float]
    annual_alpha_scale: float
    risk_aversion: float
    planning_sessions: int


# --- DATA FETCH (network) ---
def download_history(symbol, start, end):
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    endpoint = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
    with new_session() as session:
        class PublicChart:
            def get(self, url, params=None, timeout=12):
                # Public chart data needs no cookie bootstrap, crumb, or login.
                if url != endpoint:
                    raise ValueError(f"Unexpected Yahoo chart URL {url!r}")
                response = session.get(url, params=params, timeout=timeout, allow_redirects=False)
                if response.status_code != 200:
                    raise RuntimeError(f"Yahoo chart returned HTTP {response.status_code} for {symbol}")
                return response

            cache_get = get

        history = PriceHistory(PublicChart(), symbol, "America/New_York", session=session)
        return history.history(
            start=start.date(), end=(end + pd.Timedelta(days=1)).date(), interval="1d",
            actions=True, auto_adjust=False, repair=False, timeout=12,
        )


def fetch_data(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tables = {}
    snapshot_times = []
    for symbol in symbols:
        if not re.fullmatch(r"[A-Z]{1,6}", symbol):
            raise ValueError(f"Expected a US ETF symbol, got {symbol!r}")
        path = cache / f"{symbol}_{start.date()}_{end.date()}.csv"
        if not path.exists():
            downloaded = download_history(symbol, start, end)
            if downloaded.empty:
                raise RuntimeError(f"Yahoo returned no daily bars for {symbol}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            header = f"# fetched_at={fetched_at}\n".encode("utf-8")
            # The API returns JSON. Preserve the complete yfinance table as CSV.
            csv_bytes = downloaded.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache, suffix=".tmp", delete=False) as staging:
                temp_path = Path(staging.name)
                try:
                    staging.write(header)
                    staging.write(csv_bytes)
                    staging.close()
                    temp_path.replace(path)
                finally:
                    temp_path.unlink(missing_ok=True)

        with path.open("rb") as source:
            header = source.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            snapshot_times.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[symbol] = pd.read_csv(source)
    return tables, max(snapshot_times).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def daily_prices(raw):
    dates = pd.to_datetime(raw["Date"].str[:10], format="%Y-%m-%d")
    bars = raw.set_index(dates)[["Open", "Close", "Dividends"]].sort_index()
    if "Capital Gains" in raw:
        bars["Dividends"] += raw.set_index(dates)["Capital Gains"]
    if bars.empty or bars.index.has_duplicates or not np.isfinite(bars.to_numpy()).all():
        raise ValueError("Incomplete, non-finite, or repeated daily bars")
    if (bars[["Open", "Close"]] <= 0).any().any() or (bars["Dividends"] < 0).any():
        raise ValueError("Nonpositive price or negative distribution")
    return bars


def total_returns(bars):
    return (bars["Close"] + bars["Dividends"]) / bars["Close"].shift(1) - 1


def open_signals(bars, model, lag_sessions):
    daily_log = np.log1p(total_returns(bars))
    log_total = daily_log.cumsum()
    variance_floor = model.annual_vol_floor ** 2 / SESSIONS_PER_YEAR
    fast = daily_log.rolling(model.fast_vol_window).var().clip(lower=variance_floor)
    slow = daily_log.rolling(model.slow_vol_window).var().clip(lower=variance_floor)
    skipped = log_total.shift(model.momentum_skip)
    drift_scale = model.annual_alpha_scale / (SESSIONS_PER_YEAR * len(model.momentum_windows))
    features = {"fast_variance": fast, "slow_variance": slow}
    for window in model.momentum_windows:
        momentum = skipped - skipped.shift(window)
        features[f"alpha_{window}"] = drift_scale * np.tanh(momentum / np.sqrt(window * slow))
    return pd.DataFrame(features, index=bars.index).shift(lag_sessions)


class MultiPeriodPolicy:
    def __init__(self, model, execution):
        steps = np.arange(model.planning_sessions)
        forecast_steps = steps + execution.lag_sessions - 1
        self.cumulative = np.tri(model.planning_sessions)
        self.alpha_decay = np.exp2(-forecast_steps[:, None] / np.asarray(model.alpha_half_lives))
        self.fast_decay = model.fast_variance_weight * np.exp2(
            -forecast_steps / model.fast_variance_half_life
        )
        self.impact_decay = execution.retention ** steps
        self.trade_penalty = (
            execution.temporary_rate * np.eye(model.planning_sessions)
            + execution.transient_rate * execution.retention ** np.abs(steps[:, None] - steps)
        )
        self.risk_aversion = model.risk_aversion
        self.linear_rate = execution.linear_rate

    def first_trade(self, weight, impact, fast_variance, slow_variance, alpha):
        risk = self.risk_aversion * (slow_variance + self.fast_decay * (fast_variance - slow_variance))
        drift = self.alpha_decay @ alpha
        # Future weights are the opening weight plus the cumulative signed trades.
        matrix = self.cumulative.T @ (risk[:, None] * self.cumulative) + self.trade_penalty
        vector = self.cumulative.T @ (risk * weight - drift) + impact * self.impact_decay

        # Minimize over the relaxed future trades, then apply today's proportional cost.
        future = np.linalg.solve(matrix[1:, 1:], np.column_stack((matrix[1:, 0], vector[1:])))
        curvature = matrix[0, 0] - matrix[0, 1:] @ future[:, 0]
        slope = vector[0] - matrix[0, 1:] @ future[:, 1]
        slope_after_cost = max(abs(slope) - self.linear_rate, 0.0)
        return -np.sign(slope) * slope_after_cost / curvature


def fill_at_open(cash, units, open_price, target_trade, impact, execution):
    opening_value = cash + units * open_price
    existing_weight = units * open_price / opening_value
    quadratic = (execution.temporary_rate + execution.transient_rate) / 2
    buy_linear = 1 + execution.linear_rate + impact
    available = cash / opening_value
    # Stable positive root of quadratic * trade**2 + buy_linear * trade = available.
    buy_limit = 2 * available / (buy_linear + np.sqrt(buy_linear**2 + 4 * quadratic * available))
    traded_weight = float(np.clip(target_trade, -existing_weight, buy_limit))
    if abs(traded_weight) < 1e-12:
        return cash, units, 0.0

    friction = (
        execution.linear_rate * abs(traded_weight) + impact * traded_weight + quadratic * traded_weight**2
    )
    new_cash = cash - opening_value * (traded_weight + friction)
    new_units = units + opening_value * traded_weight / open_price
    if min(new_cash / opening_value, new_units * open_price / opening_value) < -1e-12:
        raise ArithmeticError("Fill would breach the cash or long-only constraint")
    return max(new_cash, 0.0), max(new_units, 0.0), traded_weight


def simulate(bars, start, execution, model=None):
    days = bars.loc[start:]
    if days.empty:
        raise ValueError("No daily bars in the requested backtest range")
    if model is not None:
        policy = MultiPeriodPolicy(model, execution)
        features = open_signals(bars, model, execution.lag_sessions).loc[days.index].to_numpy()
        if not np.isfinite(features).all():
            raise ValueError("Insufficient warm-up for the first forecast or missing features")

    cash, units, previous_value, impact = 1.0, 0.0, 1.0, 0.0
    rows = []
    for step, bar in enumerate(days.itertuples()):
        carried_units = units
        impact *= execution.retention
        opening_weight = units * bar.Open / (cash + units * bar.Open)
        if model is None:
            proposed = 1.0 if step == 0 else 0.0
        else:
            fast, slow, *alpha = features[step]
            proposed = policy.first_trade(opening_weight, impact, fast, slow, alpha)
        cash, units, filled = fill_at_open(cash, units, bar.Open, proposed, impact, execution)
        impact += execution.transient_rate * filled

        # Ex-date distributions belong to units carried into the session.
        units += carried_units * bar.Dividends / bar.Close
        value = cash + units * bar.Close
        rows.append((value / previous_value - 1.0, abs(filled), int(filled != 0.0), filled, cash, units))
        previous_value = value

    return pd.DataFrame(
        rows, index=days.index, columns=["return", "turnover", "n_trades", "fill_weight", "cash", "units"],
    )


def metrics(results, risk_free):
    returns = results["return"]
    excess = returns - risk_free.reindex(results.index)
    if len(returns) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise ValueError("Insufficient returns or missing same-session BIL observations")
    path = (1 + returns).cumprod()
    vol = float(returns.std())
    excess_vol = float(excess.std())
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path.iloc[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": vol * annualizer,
        "sharpe": float(returns.mean() / vol * annualizer) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol else None,
        "max_drawdown": float((path / path.cummax().clip(lower=1.0) - 1).min()),
        "total_return": float(path.iloc[-1] - 1),
        "turnover": float(results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(results["n_trades"].sum()),
    }


def period_metrics(results, risk_free, is_end):
    return {
        "is": metrics(results.loc[:is_end], risk_free),
        "oos": metrics(results.loc[results.index > is_end], risk_free),
        "full": metrics(results, risk_free),
    }


def validate_parameters(model, execution):
    if execution.lag_sessions < 1 or execution.impact_half_life <= 0:
        raise ValueError("Signal lag must be at least one session and impact half-life must be positive")
    rates = (execution.cost_bps, execution.slippage_bps, execution.temporary_rate, execution.transient_rate)
    worst_cost = execution.linear_rate + execution.temporary_rate + execution.transient_rate / (1 - execution.retention)
    if min(rates) < 0 or not np.isfinite(worst_cost) or worst_cost >= 1:
        raise ValueError("Execution rates must be nonnegative and permit budgeted fills")
    if not 2 <= model.fast_vol_window < model.slow_vol_window or not 2 <= model.planning_sessions <= 60:
        raise ValueError("Invalid volatility windows or planning horizon")
    if not 0 <= model.fast_variance_weight <= 1 or model.momentum_skip < 0:
        raise ValueError("Invalid fast variance weight or momentum skip")
    if (not model.momentum_windows or len(set(model.momentum_windows)) != len(model.momentum_windows)
            or len(model.momentum_windows) != len(model.alpha_half_lives)):
        raise ValueError("Each distinct momentum window needs its own alpha half-life")
    if min(*model.momentum_windows, *model.alpha_half_lives, model.fast_variance_half_life,
           model.annual_vol_floor, model.risk_aversion, model.annual_alpha_scale) <= 0:
        raise ValueError("Forecast and risk parameters must be positive")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    risky = config["universe"]["risky_asset"]
    cash_proxy = config["universe"]["risk_free_proxy"]
    dates = config["dates"]
    fetch_start = pd.Timestamp(dates["fetch_start"])
    start = pd.Timestamp(dates["backtest_start"])
    is_end = pd.Timestamp(dates["is_end"])
    end = pd.Timestamp(dates["backtest_end"])
    if not fetch_start < start <= is_end < end or risky == cash_proxy:
        raise ValueError("Invalid date ranges or universe")

    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    checks = config["robustness"]
    cases = [
        (f"fast_vol_window={window}", replace(model, fast_vol_window=window), execution)
        for window in checks["fast_vol_windows"]
    ]
    scale = checks["cost_multiplier"]
    cases.extend([
        (f"cost_and_slippage_x{scale:g}", model,
         replace(execution, cost_bps=execution.cost_bps * scale, slippage_bps=execution.slippage_bps * scale)),
        ("slow_variance_only", replace(model, fast_variance_weight=0.0), execution),
    ])
    validate_parameters(model, execution)
    for _, case_model, case_execution in cases:
        validate_parameters(case_model, case_execution)

    raw, fetched_at = fetch_data((risky, cash_proxy), fetch_start, end)
    bars = daily_prices(raw[risky]).loc[fetch_start:end]
    risk_free = total_returns(daily_prices(raw[cash_proxy]).loc[fetch_start:end])
    if bars.empty or bars.index[-1] < end - pd.Timedelta(days=4):
        raise ValueError("Snapshot ends before the requested backtest end")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted open/close; ex-date reinvestment at close")
    print("ROBUSTNESS (IS ONLY)")
    in_sample_bars = bars.loc[:is_end]
    in_sample_rf = risk_free.loc[:is_end]
    for label, case_model, case_execution in cases:
        trial = simulate(in_sample_bars, start, case_execution, case_model)
        print(f"  {label}: {json.dumps(metrics(trial, in_sample_rf), allow_nan=False)}")

    daily_results = simulate(bars, start, execution, model)
    results = period_metrics(daily_results, risk_free, is_end)
    if any(period["n_trades"] == 0 for period in results.values()):
        raise RuntimeError("Official strategy produces no fills in a reported period")
    benchmark = period_metrics(simulate(bars, start, execution), risk_free, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} ({risky} buy and hold): {json.dumps(benchmark[period], allow_nan=False)}")
    indices = daily_results.index
    print(f"PARAM_COMBOS_TRIED: {len(cases) + 2}")
    print("已回测 | pending review")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": indices[0].date().isoformat(),
            "is_end": indices[indices <= is_end][-1].date().isoformat(),
            "oos_start": indices[indices > is_end][0].date().isoformat(),
            "end": indices[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": f"{risky} buy and hold", **benchmark["full"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

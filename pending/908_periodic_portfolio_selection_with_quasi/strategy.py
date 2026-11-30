"""908 Periodic portfolio selection with quasi-hyperbolic discounting.

Paper: Yushi Hamaguchi and Alex S.L. Tse (2024), CC BY 4.0.
https://arxiv.org/abs/2410.18240
https://arxiv.org/html/2410.18240v1

Method references, independently implemented:
cvxgrp/cptopt (Apache-2.0 in package metadata):
https://github.com/cvxgrp/cptopt
https://raw.githubusercontent.com/cvxgrp/cptopt/master/example.py
https://raw.githubusercontent.com/cvxgrp/cptopt/master/cptopt/utility.py
https://raw.githubusercontent.com/cvxgrp/cptopt/master/setup.cfg
VFI Toolkit for MATLAB (GPL-3.0):
https://github.com/vfitoolkit/VFIToolkit-matlab/blob/master/ValueFnIter/FHorz/ValueFnIter_Case1_FHorz.m
https://github.com/vfitoolkit/VFIToolkit-matlab

Data source: https://finance.yahoo.com/ daily prices and distributions.
Data client: yfinance (Apache-2.0), https://github.com/ranaroussi/yfinance.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (auto_adjust=False), "
    "cash distributions reinvested at the ex-date open"
)


# --- DATA FETCH (network) ---
def load_raw_bars(symbols, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    key = json.dumps(["yahoo_daily_actions_v1", symbols, str(start), str(end)])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE_DIR / f"daily_{digest}.csv"
    if path.exists():
        with path.open("rb") as source:
            prefix = "# fetched_at="
            header = source.readline().decode("ascii").strip()
            if not header.startswith(prefix):
                raise ValueError("Missing snapshot timestamp")
            fetched_at = header[len(prefix):]
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return raw, fetched_at

    with TemporaryDirectory(dir=CACHE_DIR) as client_cache:
        yf.set_tz_cache_location(client_cache)
        raw = yf.download(
            symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
            interval="1d", auto_adjust=False, actions=True, repair=False,
            threads=False, ignore_tz=True, progress=False, timeout=12,
        )
    if raw.empty or raw["Close"].reindex(columns=symbols).isna().all().any():
        raise RuntimeError("Yahoo Finance did not return daily prices for every symbol")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=CACHE_DIR, suffix=".csv", delete=False) as destination:
        staging = Path(destination.name)
        try:
            destination.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            destination.write(csv_bytes)
            destination.close()
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def market_arrays(raw, universe, proxy, dates):
    if not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Daily dates must be increasing and unique")
    if raw.index[0] > dates["data_start"] + pd.Timedelta(days=7) or raw.index[-1] != dates["end"]:
        raise ValueError(f"Incomplete date range from {raw.index[0]} to {raw.index[-1]}")
    first = raw.index.searchsorted(dates["start"])
    split = raw.index.searchsorted(dates["oos_start"])
    if first < 1 or split - first < 2 or len(raw) - split < 2:
        raise ValueError("Insufficient history, IS sessions or OOS sessions")

    symbols = [*universe, proxy]
    opens = raw["Open"][symbols]
    closes = raw["Close"][symbols]
    distributions = raw["Dividends"][symbols].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        capital_gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        distributions = distributions + capital_gains.fillna(0.0)
    exposures = (opens, closes, distributions)
    for field in exposures:
        if (not np.isfinite(field[universe].to_numpy()).all()
                or not np.isfinite(field[proxy].iloc[first - 1:].to_numpy()).all()):
            raise ValueError("Missing price or distribution on a required session")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Invalid price or distribution amount")

    overnight = (opens + distributions) / closes.shift(1)
    gross = overnight * (closes / opens)
    total_close = gross[universe].fillna(1.0).cumprod()
    total_open = total_close.shift(1) * overnight[universe]
    daily_market = np.stack([field[universe].to_numpy() for field in exposures], axis=1)
    return daily_market, total_open.to_numpy(), total_close.to_numpy(), gross[proxy] - 1, first, split


def prospect_utility(pnl, alpha, loss_aversion):
    gains = np.maximum(pnl, 0.0) ** alpha
    losses = np.maximum(-pnl, 0.0) ** alpha
    return gains - loss_aversion * losses


def estimate_weights(past_open, past_close, months_left, quarter_ratio, close_fractions,
                     weights, model, lag, friction):
    alpha = model["alpha"]
    utility_multiple = model["reference_multiple"]
    loss_aversion = model["loss_aversion"]
    quarter_sessions = 3 * model["sessions_per_month"]
    discount = np.exp(-model["annual_discount"] / 4)

    quarter_gross = (past_close[quarter_sessions:] / past_close[:-quarter_sessions]) @ weights.T
    discounted_growth = discount * (quarter_gross ** alpha).mean(axis=0)
    if np.any(discounted_growth >= 1):
        raise ValueError("The estimated exponential continuation does not converge")
    quarter_utility = prospect_utility(quarter_gross - utility_multiple, alpha, loss_aversion)
    continuation = np.max(discount * quarter_utility.mean(axis=0) / (1.0 - discounted_growth))

    horizon = months_left * model["sessions_per_month"]
    scenario_open = past_open[lag:len(past_open) - horizon + lag]
    before_fill = scenario_open / past_close[:-horizon]
    after_fill = past_close[horizon:] / scenario_open
    cash_fraction = max(0.0, 1.0 - close_fractions.sum())
    pre_trade_growth = before_fill @ close_fractions + cash_fraction
    estimated_cost = friction * np.abs(weights - close_fractions).sum(axis=1)
    terminal = (
        (quarter_ratio * pre_trade_growth[:, None])
        * (after_fill @ weights.T)
        * (1.0 - estimated_cost)
    )
    immediate = prospect_utility(terminal - utility_multiple, alpha, loss_aversion)
    score = immediate + model["beta"] * continuation * terminal ** alpha
    return weights[np.argmax(score.mean(axis=0))]


def fill_at_open(positions, cash, prices, weights, friction):
    opening_values = positions * prices
    available = opening_values.sum() + cash
    # Solve the post-cost invested amount under the opening-price budget.
    low, high = 0.0, available
    for _ in range(45):
        invested = (low + high) / 2
        gross_trade = np.abs(invested * weights - opening_values).sum()
        if invested + friction * gross_trade <= available:
            low = invested
        else:
            high = invested

    target_positions = low * weights / prices
    quantities = target_positions - positions
    trade_values = quantities * prices
    gross_trade = np.abs(trade_values).sum()
    cash_left = cash - trade_values.sum() - friction * gross_trade
    if cash_left < -1e-12 * available:
        raise ArithmeticError("Opening rebalance exceeded cash budget")
    trades = int(np.count_nonzero(np.abs(trade_values) > 1e-10 * available))
    return target_positions, max(0.0, cash_left), gross_trade / available, trades


def simulate(index, market, total_open, total_close, first, model, execution, fixed_weights=None):
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    lag = execution["lag_sessions"]
    equity_grid = np.linspace(0, 1, model["weight_steps"] + 1)
    weights = np.column_stack((equity_grid, 1 - equity_grid))
    months = index.to_period("M").asi8
    quarters = index.to_period("Q").asi8
    if quarters[first] == quarters[first - 1]:
        raise ValueError("Start must be the first session of a calendar quarter")

    positions = np.zeros(weights.shape[1])
    cash = previous_value = quarter_reference = 1.0
    scheduled = {}
    rows = []
    for day in range(first, len(index)):
        if quarters[day] != quarters[day - 1]:
            quarter_reference = previous_value
        if months[day] != months[day - 1]:
            # At the first open, form the plan solely from the preceding close.
            if fixed_weights is None:
                start = day - model["lookback_sessions"] - 1
                if start < 0:
                    raise ValueError("Insufficient warm-up for scenario estimation")
                months_left = 3 - (index[day].month - 1) % 3
                close_fractions = positions * market[day - 1, 1] / previous_value
                target = estimate_weights(
                    total_open[start:day], total_close[start:day], months_left,
                    previous_value / quarter_reference, close_fractions,
                    weights, model, lag, friction,
                )
            else:
                target = fixed_weights
            scheduled[day + lag - 1] = target

        opens, closes, distributions = market[day]
        positions = positions * (1.0 + distributions / opens)
        turnover, trades = 0.0, 0
        target = scheduled.pop(day, None)
        if target is not None:
            positions, cash, turnover, trades = fill_at_open(positions, cash, opens, target, friction)
        close_value = positions @ closes + cash
        rows.append((close_value / previous_value - 1.0, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(rows, index=index[first:], columns=["return", "turnover", "trades"])


def metrics(daily_results, proxy):
    daily_returns = daily_results["return"]
    excess = daily_returns - proxy.loc[daily_returns.index]
    growth = (1 + daily_returns).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    annualize = np.sqrt(SESSIONS_PER_YEAR)
    vol = daily_returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(growth)) - 1),
        "ann_vol": float(vol * annualize),
        "sharpe": float(daily_returns.mean() / vol * annualize) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualize) if excess_vol > 0 else None,
        "max_drawdown": float((growth / peak - 1).min()),
        "total_return": float(growth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def validate_settings(model, execution):
    if not 1 <= execution["lag_sessions"] <= model["sessions_per_month"]:
        raise ValueError("Fill lag must fit within the shortest scenario horizon")
    if any(not 0 <= execution[key] < 2_500 for key in ("cost_bps", "slippage_bps")):
        raise ValueError("Invalid execution friction in bps")
    if not (model["lookback_sessions"] > 3 * model["sessions_per_month"]
            and model["weight_steps"] >= 1 and 0 < model["alpha"] < 1
            and 0 <= model["beta"] <= 1 and model["annual_discount"] > 0
            and model["loss_aversion"] >= 0 and model["reference_multiple"] > 0):
        raise ValueError("Invalid scenario or preference parameters")


def encode(value):
    return json.dumps(value, allow_nan=False, separators=(",", ":"))


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe, proxy = config["universe"], config["risk_free_proxy"]
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    if len(universe) != 2 or len(set([*universe, proxy])) != 3 or proxy != "BIL":
        raise ValueError("Use two distinct portfolio assets and BIL as the risk-free proxy")
    if not dates["data_start"] < dates["start"] < dates["oos_start"] <= dates["end"]:
        raise ValueError("Dates must be ordered")
    model, execution = config["model"], config["execution"]
    validate_settings(model, execution)
    risky_weight = config["benchmark"]["risky_weight"]
    if not 0 <= risky_weight <= 1:
        raise ValueError("Benchmark weight must be between zero and one")

    raw, fetched_at = load_raw_bars([*universe, proxy], dates["data_start"], dates["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    market, total_open, total_close, risk_free, first, split = market_arrays(raw, universe, proxy, dates)

    tried = 0
    print("ROBUSTNESS (IS only)", flush=True)
    for case in config["robustness"]:
        case_model = model | case.get("model", {})
        case_execution = execution | case.get("execution", {})
        validate_settings(case_model, case_execution)
        case_results = simulate(
            raw.index[:split], market[:split], total_open[:split], total_close[:split],
            first, case_model, case_execution,
        )
        print(case["name"] + " " + encode(metrics(case_results, risk_free.iloc[:split])), flush=True)
        tried += 1

    official = simulate(raw.index, market, total_open, total_close, first, model, execution)
    tried += 1
    benchmark = simulate(
        raw.index, market, total_open, total_close, first, model, execution,
        fixed_weights=np.array([risky_weight, 1 - risky_weight]),
    )
    is_sessions = split - first
    periods = {"is": slice(None, is_sessions), "oos": slice(is_sessions, None), "full": slice(None)}
    official_metrics = {}
    benchmark_metrics = {"name": f"{risky_weight:.0%} {universe[0]} / {1-risky_weight:.0%} {universe[1]}"}
    for name, sessions in periods.items():
        official_metrics[name] = metrics(official.iloc[sessions], risk_free)
        benchmark_metrics[name] = metrics(benchmark.iloc[sessions], risk_free)
        print(name.upper() + " " + encode(official_metrics[name]))
        print("BENCHMARK " + name.upper() + " " + encode(benchmark_metrics[name]))

    if min(official_metrics["is"]["n_trades"], official_metrics["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The official path needs simulated fills in both periods")
    print(f"PARAM_COMBOS_TRIED: {tried}")
    print("RESULTS_JSON: " + encode({
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
        **official_metrics,
        "benchmark": benchmark_metrics,
    }))


def stop_after_deadline(_signum, _frame):
    raise TimeoutError("Research run exceeded the 14-minute deadline")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_after_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

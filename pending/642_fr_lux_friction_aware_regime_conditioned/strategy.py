"""FR-LUX-inspired ETF research backtest (C224).

Paper: https://arxiv.org/abs/2510.02986
Research references, with independently written code:
- Cvxportfolio (GPL-3.0-or-later): https://github.com/cvxgrp/cvxportfolio
  https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/rank_and_spo.py
  https://pypi.org/project/cvxportfolio/
- Regime-switching PPO comparison (no repository license located):
  https://github.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization
  https://raw.githubusercontent.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization/main/env_portfolio.py
  https://raw.githubusercontent.com/Arsh624/Regime-switching-RL-model-for-Portfolio-Optimization/main/generate_regimes.py
"""

import hashlib
import json
import signal
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import LinearConstraint, brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
MIN_TRADE_FRACTION = 1e-7
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False split-adjusted O/C; cash distributions "
    "reinvested at ex-date open for total return"
)


def validate_bars(bars, cfg):
    if (
        bars.empty
        or not bars.index.is_unique
        or not bars.index.is_monotonic_increasing
        or bars.index[0] != pd.Timestamp(cfg["data_start"])
        or bars.index[-1] != pd.Timestamp(cfg["end"])
    ):
        raise ValueError("Incomplete daily history or unexpected session dates")
    if not np.isfinite(bars.to_numpy()).all():
        raise ValueError("Missing or nonfinite bars or actions in the ETF panel")
    if (bars["Open"] <= 0).any().any() or (bars["Close"] <= 0).any().any():
        raise ValueError("Nonpositive ETF prices")
    market = cfg["market_proxy"]
    if (bars["Volume"][market] <= 0).any() or bars["Stock Splits"][market].ne(0).any():
        raise ValueError("The dollar-volume proxy requires positive volume and a split-free sample")


def load_bars(cfg):
    tickers = cfg["universe"]
    end_exclusive = (pd.Timestamp(cfg["end"]) + timedelta(days=1)).date().isoformat()
    key = json.dumps(["actions-v1", tickers, cfg["data_start"], end_exclusive])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"yfinance-{digest}.csv"
    if path.exists():
        with path.open() as cached:
            fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
            bars = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        validate_bars(bars, cfg)
        return bars, fetched_at

    fields = ["Open", "Close", "Volume", "Dividends", "Stock Splits"]
    required = pd.MultiIndex.from_product([fields, tickers])
    with TemporaryDirectory(dir=CACHE) as session_cache:
        yf.set_tz_cache_location(session_cache)
        for _ in range(2):
            raw = yf.download(
                tickers, start=cfg["data_start"], end=end_exclusive, actions=True,
                auto_adjust=False, repair=False, threads=False, progress=False, timeout=12,
            )
            if not required.isin(raw.columns).all():
                continue
            bars = raw.loc[:, required].copy()
            for ticker in tickers:
                gains = raw.get(("Capital Gains", ticker), pd.Series(0.0, index=raw.index))
                bars[("Capital Gains", ticker)] = gains.fillna(0.0)
            try:
                validate_bars(bars, cfg)
            except ValueError:
                continue
            break
        else:
            raise RuntimeError("Yahoo Finance did not supply a complete daily history for the configured panel")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as temporary:
        temporary.write(fetched_at + "\n")
        bars.to_csv(temporary)
    Path(temporary.name).replace(path)
    return bars, fetched_at


def return_inputs(bars, tickers):
    opens = bars["Open"][tickers]
    closes = bars["Close"][tickers]
    distributions = bars["Dividends"][tickers] + bars["Capital Gains"][tickers]
    # Yahoo uses the same split-normalized units within each series. Dividend
    # reinvestment affects only ETF units carried into the ex-date open.
    close_to_open = (opens + distributions) / closes.shift()
    open_to_close = closes / opens
    close_returns = close_to_open * open_to_close - 1.0
    return close_to_open, open_to_close, close_returns


def market_regimes(bars, close_returns, cfg):
    spec = cfg["policy"]
    market = cfg["market_proxy"]
    lookback = spec["feature_sessions"]
    market_returns = close_returns[market]
    dollar_volume = bars["Close"][market] * bars["Volume"][market]
    vol = market_returns.rolling(lookback).std()
    illiquidity = (market_returns.abs() / dollar_volume).rolling(lookback).mean()
    indicators = pd.DataFrame({"vol": vol, "illiq": illiquidity})
    cutoffs = (
        indicators.shift(1).rolling(spec["threshold_sessions"]).quantile(spec["threshold_quantile"])
    )
    regimes = pd.Series(index=bars.index, dtype="object")
    ready = cutoffs.notna().all(axis=1)
    for high_vol, high_illiq, name in (
        (False, False, "LL"), (False, True, "LH"), (True, False, "HL"), (True, True, "HH"),
    ):
        match = (
            ready
            & ((indicators["vol"] > cutoffs["vol"]) == high_vol)
            & ((indicators["illiq"] > cutoffs["illiq"]) == high_illiq)
        )
        regimes.loc[match] = name
    return regimes


def friction_terms(covariance, regime, cfg):
    spec = cfg["policy"]
    multiplier = spec["illiquid_multiplier"] if regime[1] == "H" else 1.0
    linear_fee = (cfg["commission_bps"] + multiplier * cfg["slippage_bps"]) / 1e4
    impact = (cfg["impact_bps"] * multiplier / 1e4) * covariance / np.diag(covariance).mean()
    return linear_fee, impact


def execution_cost(delta, linear_fee, impact):
    return linear_fee * np.abs(delta).sum() + 0.5 * delta @ impact @ delta


def choose_trades(current, cash_fraction, target, tracking, linear_fee, impact, penalty):
    size = len(current)
    identity = np.eye(size)
    absolute_trade_bounds = LinearConstraint(
        np.block([[identity, -identity], [-identity, -identity]]), -np.inf, 0.0,
    )

    def objective(candidate):
        delta, magnitude = np.split(candidate, 2)
        error = current + delta - target
        score = 0.5 * error @ tracking @ error + 0.5 * delta @ impact @ delta
        score += penalty * linear_fee * magnitude.sum()
        gradient = np.r_[tracking @ error + impact @ delta, np.full(size, penalty * linear_fee)]
        return 1000.0 * score, 1000.0 * gradient

    def budget(candidate):
        delta, magnitude = np.split(candidate, 2)
        return cash_fraction - delta.sum() - linear_fee * magnitude.sum() - 0.5 * delta @ impact @ delta

    def budget_gradient(candidate):
        return np.r_[-1.0 - impact @ candidate[:size], np.full(size, -linear_fee)]

    solution = minimize(
        objective, np.zeros(2 * size), jac=True, method="SLSQP",
        bounds=list(zip(np.r_[-current, np.zeros(size)], np.ones(2 * size))),
        constraints=[absolute_trade_bounds, {"type": "ineq", "fun": budget, "jac": budget_gradient}],
        options={"ftol": 1e-8, "maxiter": 100},
    )
    if not solution.success or budget(solution.x) < -1e-8:
        raise RuntimeError(f"Allocation optimization failed: {solution.message}")
    return solution.x[:size]


def fill_trades(proposed, current, cash_fraction, linear_fee, impact):
    """Fill dollar fractions of opening portfolio value, paying from available cash."""
    delta = np.maximum(proposed, -current)
    delta[np.abs(delta) < MIN_TRADE_FRACTION] = 0.0
    sells = np.minimum(delta, 0.0)
    buys = np.maximum(delta, 0.0)

    def remaining_cash(scale):
        filled = sells + scale * buys
        return cash_fraction - filled.sum() - execution_cost(filled, linear_fee, impact)

    cash_after = remaining_cash(1.0)
    if cash_after >= 0.0:
        return delta, cash_after
    if remaining_cash(0.0) < 0.0:
        raise RuntimeError("Sales cannot fund execution costs")
    scale = brentq(remaining_cash, 0.0, 1.0)
    # Keep enough cash to absorb root-solver and floating-point roundoff.
    scale = max(scale - 1e-10, 0.0)
    cash_after = remaining_cash(scale)
    if cash_after < 0.0:
        raise RuntimeError("Opening fills exceeded available cash")
    return sells + scale * buys, cash_after


def simulate(bars, cfg, benchmark=False):
    spec = cfg["policy"]
    tickers = cfg["universe"]
    overnight, intraday, close_returns = return_inputs(bars, tickers)
    regimes = market_regimes(bars, close_returns, cfg)
    sessions = bars.index
    months = sessions.to_period("M")
    month_start = ~months.duplicated()
    first = sessions.get_loc(pd.Timestamp(cfg["start"]))
    lag = cfg["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1 or first < lag:
        raise ValueError("A positive session lag and prior history are required")
    rate_proxy = cfg["risk_free_proxy"]
    historical_returns = close_returns.to_numpy()
    overnight_marks = overnight.to_numpy()
    intraday_marks = intraday.to_numpy()
    positions = np.zeros(len(tickers))
    cash = 1.0
    previous_value = 1.0
    records = []

    for i in range(first, len(sessions)):
        positions *= overnight_marks[i]
        turnover = 0.0
        trades = 0
        signal_date = pd.NaT
        regime = None
        if month_start[i]:
            sample = i - lag
            signal_date = sessions[sample]
            regime = regimes.iat[sample]
            if pd.isna(regime) or not signal_date < sessions[i]:
                raise ValueError(f"Missing lagged signal before {sessions[i].date()}")
            window = historical_returns[sample + 1 - spec["feature_sessions"]:sample + 1]
            sample_cov = np.cov(window, rowvar=False)
            shrinkage = spec["covariance_shrinkage"]
            diagonal = np.diag(np.diag(sample_cov))
            covariance = (1.0 - shrinkage) * sample_cov + shrinkage * diagonal
            linear_fee, impact = friction_terms(covariance, regime, cfg)
            opening_value = cash + positions.sum()
            current = positions / opening_value
            cash_fraction = cash / opening_value
            if benchmark:
                proposed = np.full(len(tickers), 1.0 / len(tickers)) - current
            else:
                target_name = "constant" if spec.get("constant_target", False) else regime
                target = np.asarray(spec["targets"][target_name], dtype=float)
                tracking = (
                    spec["risk_aversion"] * 21.0 * covariance
                    + spec["tracking_ridge"] * np.eye(len(tickers))
                )
                proposed = choose_trades(
                    current, cash_fraction, target, tracking, linear_fee,
                    impact, spec["turnover_penalty"],
                )
            delta, remaining = fill_trades(proposed, current, cash_fraction, linear_fee, impact)
            positions = (current + delta) * opening_value
            cash = remaining * opening_value
            turnover = np.abs(delta).sum()
            trades = np.count_nonzero(delta)

        # Only end-of-session valuation may use the fill day's close.
        positions *= intraday_marks[i]
        value = cash + positions.sum()
        if not np.isfinite(value) or value <= 0.0 or cash < 0.0 or (positions < 0.0).any():
            raise RuntimeError(f"Invalid cash or positions on {sessions[i].date()}")
        records.append((value / previous_value - 1.0, turnover, trades, signal_date, regime))
        previous_value = value

    daily_results = pd.DataFrame(
        records, index=sessions[first:], columns=["return", "turnover", "n_trades", "signal_date", "regime"],
    )
    daily_results["risk_free_return"] = close_returns[rate_proxy].loc[daily_results.index]
    return daily_results


def metrics(daily):
    returns = daily["return"]
    excess = returns - daily["risk_free_return"]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    years = len(returns) / SESSIONS_PER_YEAR
    deviation = returns.std()
    excess_deviation = excess.std()
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(deviation * annualizer),
        "sharpe": float(annualizer * returns.mean() / deviation) if deviation > 0.0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_deviation)
        if excess_deviation > 0.0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, is_end):
    in_sample = daily.loc[:is_end]
    out_of_sample = daily.loc[daily.index > pd.Timestamp(is_end)]
    return {"is": metrics(in_sample), "oos": metrics(out_of_sample), "full": metrics(daily)}


def run():
    with (ROOT / "config.yaml").open() as config_file:
        cfg = yaml.safe_load(config_file)
    if not cfg["data_start"] < cfg["start"] <= cfg["is_end"] < cfg["end"]:
        raise ValueError("Invalid sample or split dates")
    bars, fetched_at = load_bars(cfg)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    is_bars = bars.loc[:cfg["is_end"]]
    default_is = simulate(is_bars, cfg)
    print("ROBUSTNESS: IS only; configurations are fixed before OOS reporting")
    trials = 1
    print("ROBUSTNESS_DEFAULT:", json.dumps(metrics(default_is), allow_nan=False))
    for case in cfg["robustness"]:
        overrides = {key: value for key, value in case.items() if key not in {"name", "policy"}}
        variant = {**cfg, **overrides, "policy": {**cfg["policy"], **case.get("policy", {})}}
        trial_results = simulate(is_bars, variant)
        trials += 1
        print("ROBUSTNESS_IS:", case["name"], json.dumps(metrics(trial_results), allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")

    official = simulate(bars, cfg)
    pd.testing.assert_frame_equal(default_is, official.loc[:cfg["is_end"]], check_exact=True)
    strategy_periods = period_metrics(official, cfg["is_end"])
    if any(period["n_trades"] <= 0 for period in strategy_periods.values()):
        raise RuntimeError("The official simulation needs executed trades in each reporting period")
    reference = simulate(bars, cfg, benchmark=True)
    benchmark_name = "Monthly equal-weight: " + "/".join(cfg["universe"])
    benchmark_periods = period_metrics(reference, cfg["is_end"])
    scheduled = official.dropna(subset=["signal_date"])
    print(
        "LOOKAHEAD_CHECK: strictly earlier signal dates; daily close/volume released before "
        "the next open; split-normalized prices and ex-date distributions; exact IS prefix match"
    )
    print(
        f"EXECUTION: {len(scheduled)} scheduled opens, "
        f"{scheduled['n_trades'].eq(0).sum()} with no fills; long-only and cash checked daily"
    )
    for period in ("is", "oos", "full"):
        print(f"STRATEGY_{period.upper()}:", json.dumps(strategy_periods[period], allow_nan=False))
        print(f"BENCHMARK_{period.upper()}:", json.dumps(benchmark_periods[period], allow_nan=False))

    report = {
        "strategy": cfg["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        **strategy_periods,
        "benchmark": {"name": benchmark_name, **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


def stop_on_deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded its 14-minute runtime budget")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    run()
    signal.alarm(0)

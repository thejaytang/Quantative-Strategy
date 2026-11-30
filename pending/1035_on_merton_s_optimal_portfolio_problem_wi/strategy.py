"""Monthly bankruptcy-risk Merton allocation with a public ETF credit proxy.

Paper (CC BY-SA 4.0): https://arxiv.org/abs/2403.15923
Full text (CC BY-SA 4.0): https://arxiv.org/html/2403.15923v2
Author supplements (methods only, CC BY-NC-SA 4.0 per license text):
https://github.com/mpokojovy/MertonAbsorbing
https://github.com/mpokojovy/MertonAbsorbing/blob/main/license
https://github.com/mpokojovy/MertonAbsorbing/blob/main/merton.py
https://github.com/mpokojovy/MertonAbsorbing/blob/main/example.R
Econ-ARK HARK comparison (methods only, Apache-2.0):
https://github.com/econ-ark/HARK/blob/main/HARK/ConsumptionSaving/ConsPortfolioModel.py
https://docs.econ-ark.org/examples/ConsPortfolioModel/RiskyAssetConsumerType.html
https://pypi.org/project/econ-ark/
Candidate credit series background (ICE Data Indices license, reference only):
https://fred.stlouisfed.org/series/BAMLH0A0HYM2
Data source: Yahoo Finance via yfinance (SPY, BIL, HYG, IEI).
"""

import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True split- and distribution-adjusted total-return OHLC"


@dataclass(frozen=True)
class Model:
    gamma: float
    horizon_years: float
    equity_lookback_sessions: int
    bill_lookback_sessions: int
    credit_lookback_sessions: int
    treasury_hedge_weight: float
    credit_duration_years: float
    base_hazard: float


# --- DATA FETCH (network) ---
import yfinance as yf


def fetch_raw_prices(symbols, start, end):
    """Return the untouched yfinance table and the download timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    identity = f"yfinance-daily-adjusted-v1|{','.join(symbols)}|{start.date()}|{end.date()}"
    cache_key = hashlib.sha256(identity.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{cache_key}.csv"

    if not snapshot.exists():
        end_exclusive = end + pd.Timedelta(days=1)
        expected = [(symbol, field) for symbol in symbols for field in ("Open", "Close")]
        with TemporaryDirectory(prefix=".yfinance-", dir=cache_dir) as scratch:
            yf.set_tz_cache_location(scratch)
            for _ in range(3):
                raw = yf.download(
                    tickers=list(symbols), start=start.date().isoformat(),
                    end=end_exclusive.date().isoformat(), interval="1d", group_by="ticker",
                    auto_adjust=True, actions=True, keepna=True, repair=False, rounding=False,
                    ignore_tz=True, multi_level_index=True, threads=len(symbols),
                    progress=False, timeout=12,
                )
                if raw is not None and not raw.empty and all(key in raw for key in expected):
                    if raw.loc[:, expected].notna().all().all():
                        break
            else:
                raise RuntimeError("Yahoo Finance did not return complete daily prices after three attempts.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table, so store its entire CSV serialization before processing.
        with NamedTemporaryFile(mode="wb", dir=cache_dir, delete=False) as handle:
            temporary_path = Path(handle.name)
            try:
                handle.write(f"# fetched_at={fetched_at}\n".encode())
                handle.write(raw.to_csv(lineterminator="\n").encode())
                handle.close()
                temporary_path.replace(snapshot)
            finally:
                temporary_path.unlink(missing_ok=True)

    with snapshot.open("rb") as handle:
        header = handle.readline().decode().strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing download timestamp in {snapshot}.")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(handle, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


# --- END DATA FETCH ---


def validate_inputs(config, model, symbols, dates):
    if not all(left < right for left, right in zip(dates, dates[1:])):
        raise ValueError("Require data_start < start < is_end < end.")
    if len(set(symbols)) != 4 or not all(symbol.isascii() and symbol.isalpha() for symbol in symbols):
        raise ValueError("Require four distinct ETF ticker symbols.")
    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("signal_lag_sessions must be a positive integer.")
    windows = (model.equity_lookback_sessions, model.bill_lookback_sessions,
               model.credit_lookback_sessions)
    if not all(type(window) is int and window >= 2 for window in windows):
        raise ValueError("Estimation windows must contain at least two sessions.")
    gamma_values = [model.gamma, *config["robustness"]["gamma_values"]]
    positive_inputs = [*gamma_values, model.horizon_years, model.credit_duration_years]
    if not all(np.isfinite(value) and value > 0 for value in positive_inputs):
        raise ValueError("Risk aversion, horizon and credit duration must be positive and finite.")
    if not 0 <= model.treasury_hedge_weight <= 1 or not 0 < model.base_hazard < np.inf:
        raise ValueError("Require a 0–1 Treasury hedge weight and a finite positive base hazard.")
    multiplier = config["robustness"]["wider_cost_multiplier"]
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    if not (multiplier > 1 and cost >= 0 and slippage >= 0
            and 0 < multiplier * (cost + slippage) < 10_000):
        raise ValueError("Require positive combined friction and a larger stress cost below 10,000 bps.")


def extract_prices(raw, symbols, start, end):
    dates = raw.index
    if not isinstance(dates, pd.DatetimeIndex) or not len(dates):
        raise ValueError("The data snapshot contains no dated daily observations.")
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Daily observations must have unique, increasing dates.")
    if not (start <= dates[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("The data snapshot does not cover the requested dates.")
    opens = raw.xs("Open", axis=1, level=1).loc[:, list(symbols)]
    closes = raw.xs("Close", axis=1, level=1).loc[:, list(symbols)]
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0.0).any():
            raise ValueError("Incomplete or nonpositive daily prices in the data snapshot.")
    return opens, closes


def risky_fraction(premium, variance, hazard, model):
    """Solve the constrained version of paper equations (39) and (40)."""
    if premium <= hazard:
        return 0.0
    risk_penalty = model.gamma * variance
    upper = min(1.0, premium / risk_penalty)
    if hazard == 0.0:
        return upper

    def best_weight(log_coefficient):
        # Multiply the first-order condition by (1 - weight)**gamma to bracket it at 1.
        effective_hazard = hazard * np.exp(-log_coefficient)
        if premium <= effective_hazard:
            return 0.0

        def slope(weight):
            return (premium - risk_penalty * weight) * (1 - weight)**model.gamma - effective_hazard

        return brentq(slope, 0.0, upper, xtol=1e-12)

    if model.gamma == 1.0:
        return best_weight(0.0)

    def coefficient_change(_time_to_go, state):
        weight = best_weight(state[0])
        growth = weight * (premium - 0.5 * risk_penalty * weight)
        jump = hazard * np.expm1((1 - model.gamma) * np.log1p(-weight) - state[0])
        return [(1 - model.gamma) * growth + jump]

    # Integrate the log of the positive value coefficient from maturity back to the decision.
    solution = solve_ivp(coefficient_change, (0.0, model.horizon_years), [0.0],
                         rtol=1e-8, atol=1e-10)
    if not solution.success:
        raise RuntimeError(f"Merton value equation failed: {solution.message}")
    return best_weight(solution.y[0, -1])


def plan_rebalances(closes, model, lag, start, use_credit):
    # Symbol order is risky ETF, bills, high-yield credit, and intermediate Treasuries.
    risky, bills, high_yield, treasury = np.log(closes).to_numpy().T
    equity_log_returns = pd.Series(risky).diff()
    window = equity_log_returns.rolling(model.equity_lookback_sessions)
    variance = SESSIONS_PER_YEAR * window.var()
    equity_drift = SESSIONS_PER_YEAR * window.mean() + 0.5 * variance
    bill_drift = SESSIONS_PER_YEAR * pd.Series(bills).diff().rolling(model.bill_lookback_sessions).mean()
    credit_log_price = high_yield - model.treasury_hedge_weight * treasury
    credit_log_price -= (1 - model.treasury_hedge_weight) * bills
    credit_change = pd.Series(credit_log_price).diff(model.credit_lookback_sessions)

    dates = closes.index
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    plan = {}
    for month_start in month_starts:
        signal = month_start - 1
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < start:
            continue
        inputs = [equity_drift.iloc[signal] - bill_drift.iloc[signal], variance.iloc[signal],
                  credit_change.iloc[signal]]
        if not np.isfinite(inputs).all() or inputs[1] <= 0:
            raise ValueError(f"Insufficient history or zero equity variance at {dates[signal].date()}.")
        premium, equity_variance, relative_credit_return = inputs
        hazard = 0.0
        if use_credit:
            hazard = model.base_hazard + max(0.0, -relative_credit_return) / model.credit_duration_years
        plan[dates[fill]] = (dates[signal], risky_fraction(premium, equity_variance, hazard, model))
    return plan


def simulate(opens, closes, targets, friction):
    positions = np.zeros(2)
    cash = 1.0
    previous_total = 1.0
    rows = []
    for date, opening_prices, closing_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover, trades = 0.0, 0
        if date in targets:
            risky_weight = targets[date]
            weights = np.array([risky_weight, 1.0 - risky_weight])
            opening_values = positions * opening_prices
            available = cash + opening_values.sum()

            def funding_difference(invested):
                traded = np.abs(invested * weights - opening_values).sum()
                return invested + friction * traded - available

            invested = brentq(funding_difference, 0.0, available)
            invested_values = invested * weights
            changes = np.abs(invested_values - opening_values)
            turnover = changes.sum() / available
            trades = int(np.count_nonzero(changes > 1e-10 * available))
            # The funding equation budgets the entire opening value including friction.
            positions = invested_values / opening_prices
            cash = 0.0

        total = cash + positions @ closing_prices
        rows.append((total / previous_total - 1.0, turnover, trades))
        previous_total = total
    return pd.DataFrame(rows, index=opens.index, columns=["return", "turnover", "trades"])


def metrics(daily, bill_returns):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("A reporting period must contain at least two trading sessions.")
    growth = pd.concat([pd.Series([1.0]), (1.0 + returns).cumprod().reset_index(drop=True)],
                       ignore_index=True)
    vol = returns.std(ddof=1)
    excess = returns - bill_returns.loc[returns.index]
    excess_vol = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annual_scale),
        "sharpe": float(returns.mean() / vol * annual_scale) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_scale) if excess_vol > 0 else None,
        "max_drawdown": float((growth / growth.cummax() - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    model = Model(**config["model"])
    universe = config["universe"]
    symbols = tuple(universe[key] for key in ("risky", "defensive", "high_yield_signal", "treasury_signal"))
    dates = tuple(pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end"))
    validate_inputs(config, model, symbols, dates)
    data_start, start, is_end, end = dates
    raw, fetched_at = fetch_raw_prices(symbols, data_start, end)
    opens, closes = extract_prices(raw, symbols, data_start, end)
    lag = config["signal_lag_sessions"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000

    fill_opens = opens.loc[start:, list(symbols[:2])]
    mark_closes = closes.loc[start:, list(symbols[:2])]
    bill_prices = mark_closes[symbols[1]]
    bill_returns = bill_prices.pct_change()
    first_date = fill_opens.index[0]
    bill_returns.iloc[0] = bill_prices.iloc[0] / fill_opens[symbols[1]].iloc[0] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    trials = 0
    settings = config["robustness"]
    variants = {
        (replace(model, gamma=gamma), True, friction): f"gamma={gamma:g}"
        for gamma in settings["gamma_values"] if gamma != model.gamma
    }
    variants[model, False, friction] = "zero hazard"
    variants[model, True, friction * settings["wider_cost_multiplier"]] = "higher cost and slippage"
    for (variant, use_credit, variant_friction), label in variants.items():
        plan = plan_rebalances(closes.loc[:is_end], variant, lag, start, use_credit)
        targets = {fill: weight for fill, (_, weight) in plan.items()}
        daily = simulate(fill_opens.loc[:is_end], mark_closes.loc[:is_end], targets, variant_friction)
        trials += 1
        print_metrics(f"  {label}", metrics(daily, bill_returns))

    plan = plan_rebalances(closes, model, lag, start, use_credit=True)
    targets = {fill: weight for fill, (_, weight) in plan.items()}
    daily_results = simulate(fill_opens, mark_closes, targets, friction)
    trials += 1
    if daily_results["trades"].sum() == 0:
        raise RuntimeError("The official specification had no trades.")
    reference = simulate(fill_opens, mark_closes, {first_date: 1.0}, friction)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_date.date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        "is": metrics(daily_results.loc[:is_end], bill_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], bill_returns),
        "full": metrics(daily_results, bill_returns),
        "benchmark": {"name": f"{symbols[0]} buy and hold", **metrics(reference, bill_returns)},
    }
    for label in ("is", "oos", "full", "benchmark"):
        print_metrics(label.upper(), results[label])
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

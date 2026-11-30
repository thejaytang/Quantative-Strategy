"""Constrained scenario Kelly sizing for a focused portfolio (C403).

Paper: Vuko Vukcevic and Robert Keser (2024), Sizing the bets in a focused
portfolio, CC BY 4.0, https://arxiv.org/abs/2402.15588
Full text: https://arxiv.org/html/2402.15588v1
License: https://creativecommons.org/licenses/by/4.0/
Charlie 1.0.1 (MIT), authors' Rust solver and downside constraint,
https://gitlab.com/in-silico-public/charlie
https://crates.io/crates/charlie
https://docs.rs/charlie/latest/src/charlie/kelly_allocation.rs.html
Riskfolio-Lib (BSD-3-Clause), empirical exact-Kelly objective,
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
QuantConnect tutorial (example license unspecified), read-only comparison,
https://www.quantconnect.com/research/18312/kelly-criterion-applications-in-trading-systems/p1
Quantopian lecture (CC BY 4.0), single-asset approximation reference,
https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/drafts/kelly/kelly_mv
All strategy code is independently implemented.
Data source: Yahoo Finance (finance.yahoo.com) via yfinance.
"""

import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, brentq, minimize


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-adjusted open/close; "
    "explicit ex-date distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def check_raw_table(raw, tickers, start, end):
    if raw.empty or raw.columns.nlevels != 2 or raw.columns.has_duplicates:
        raise ValueError("Missing or invalid Yahoo Finance daily price table")
    dates = raw.index
    if not isinstance(dates, pd.DatetimeIndex) or dates.hasnans or dates.tz is not None:
        raise ValueError("Expected timezone-naive trading dates")
    if dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing trading dates")
    if not (start <= dates[0] <= start + pd.Timedelta(days=6)):
        raise ValueError("Yahoo Finance history does not cover the requested start")
    if not (end - pd.Timedelta(days=6) <= dates[-1] <= end):
        raise ValueError("Yahoo Finance history does not cover the requested end")
    for ticker in tickers:
        for field in ("Open", "Close", "Dividends", "Stock Splits"):
            if (ticker, field) not in raw or not np.isfinite(raw[ticker, field]).all():
                raise ValueError(f"Incomplete Yahoo Finance data for {ticker} {field}")


def fetch_data(tickers, start, end):
    """Return the raw yfinance table and its original fetch timestamp."""
    directory = Path("data_cache")
    directory.mkdir(exist_ok=True)
    symbols = "_".join(sorted(tickers))
    cache = directory / f"yahoo_daily_{start.date()}_{end.date()}_{symbols}.csv"
    stamp_prefix = b"# fetched_at="
    if cache.exists():
        header, separator, csv_bytes = cache.read_bytes().partition(b"\n")
        if not separator or not header.startswith(stamp_prefix):
            raise ValueError(f"Missing fetch timestamp in {cache}")
        fetched_at = datetime.fromisoformat(header[len(stamp_prefix):].decode("ascii"))
        if fetched_at.utcoffset() is None:
            raise ValueError(f"Expected a timestamp with UTC offset in {cache}")
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=directory, prefix="yf-") as transient_cache:
            yf.set_tz_cache_location(transient_cache)
            raw = yf.download(
                tickers,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                group_by="ticker",
                ignore_tz=True,
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                progress=False,
                threads=4,
                timeout=10,
            )
        fetched_at = datetime.now(timezone.utc)
        check_raw_table(raw, tickers, start, end)
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=directory, suffix=".tmp", delete=False) as snapshot:
            temporary = Path(snapshot.name)
            try:
                snapshot.write(stamp_prefix + fetched_at.isoformat().encode("ascii") + b"\n")
                snapshot.write(csv_bytes)
                snapshot.close()
                temporary.replace(cache)
            finally:
                temporary.unlink(missing_ok=True)

    raw = pd.read_csv(io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    check_raw_table(raw, tickers, start, end)
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, tickers):
    opens = raw.xs("Open", axis=1, level=1).loc[:, tickers]
    closes = raw.xs("Close", axis=1, level=1).loc[:, tickers]
    distributions = raw.xs("Dividends", axis=1, level=1).loc[:, tickers].copy()
    for ticker in tickers:
        if (ticker, "Capital Gains") in raw:
            distributions[ticker] += raw[ticker, "Capital Gains"]
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("Open and close prices must be positive")
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Invalid cash distributions")

    # Carry split-adjusted prices in fixed units and reinvest each ex-date amount
    # at the same day's open. The open scale uses no end-of-day data.
    scale = (1.0 + distributions / opens).cumprod()
    return opens * scale, closes * scale


def kelly_weights(historical, config, loss_probability):
    count = historical.shape[1]
    stress_probability = config["single_stock_loss_probability"]
    empirical_probability = 1.0 - count * stress_probability
    scenarios = np.vstack([historical, -np.eye(count)])
    probabilities = np.r_[
        np.full(len(historical), empirical_probability / len(historical)),
        np.full(count, stress_probability),
    ]

    # A negative-return bucket has probability times mean return equal to
    # the unconditional mean of negative returns with zeros for other rows.
    downside = np.maximum(
        -empirical_probability * np.minimum(historical, 0.0).mean(axis=0),
        stress_probability,
    )
    cap = config["max_position_weight"]
    limits = [LinearConstraint(np.ones(count), -np.inf, 1.0)]
    if loss_probability is not None:
        budget = loss_probability * config["loss_budget_severity"]
        limits.append(LinearConstraint(downside, -np.inf, budget))

    def objective(weights):
        gross = 1.0 + scenarios @ weights
        # Extend log linearly for infeasible line-search points near ruin.
        safe = np.maximum(gross, 1e-7)
        log_growth = np.log(safe) + (gross - safe) / safe
        value = -100.0 * (probabilities @ log_growth)
        gradient = -100.0 * (scenarios.T @ (probabilities / safe))
        return value, gradient

    solution = minimize(
        objective, np.zeros(count), method="SLSQP", jac=True,
        bounds=[(0.0, cap)] * count, constraints=limits,
        options={"maxiter": 150, "ftol": 1e-10},
    )
    weights = solution.x
    if not solution.success or not np.isfinite(weights).all():
        raise RuntimeError(f"Kelly optimizer failed: {solution.message}")
    tolerance = 1e-8
    if weights.min() < -tolerance or weights.max() > cap + tolerance:
        raise RuntimeError("Kelly weights exceed the individual bounds")
    if weights.sum() > 1.0 + tolerance:
        raise RuntimeError("Kelly weights exceed the total exposure limit")
    if loss_probability is not None and downside @ weights > budget + tolerance:
        raise RuntimeError("Kelly weights exceed the downside budget")
    weights = np.clip(weights, 0.0, cap)
    weights[weights < 1e-10] = 0.0
    weights /= max(1.0, weights.sum())
    if loss_probability is not None and downside @ weights > budget:
        weights *= budget / (downside @ weights)
    if np.min(1.0 + scenarios @ weights) <= 0.0:
        raise RuntimeError("Kelly solution has a non-positive gross return")
    return weights


def quarterly_targets(closes, start, config, loss_probability):
    dates = closes.index
    quarters = dates.to_period("Q")
    first = dates.searchsorted(start)
    lookback = config["lookback_sessions"]
    horizon = config["scenario_horizon_sessions"]
    lag = config["signal_lag_sessions"]
    targets = {}
    for session in range(first, len(dates)):
        if session != first and quarters[session] == quarters[session - 1]:
            continue
        signal = session - 1
        fill = signal + lag
        if fill >= len(dates):
            break
        if signal < lookback:
            raise ValueError(f"Insufficient history at the signal for {dates[session].date()}")
        window = closes.iloc[signal - lookback:signal + 1].to_numpy()
        historical = window[horizon:] / window[:-horizon] - 1.0
        if not np.isfinite(historical).all() or np.min(historical) <= -1.0:
            raise ValueError(f"Invalid return scenarios at {dates[signal].date()}")
        try:
            targets[dates[fill]] = kelly_weights(historical, config, loss_probability)
        except RuntimeError as error:
            raise RuntimeError(f"Signal {dates[signal].date()}: {error}") from error
    return targets


def rebalance(positions, cash, opening_prices, weights, friction):
    current_values = positions * opening_prices
    opening_value = cash + current_values.sum()
    exposure = weights.sum()

    def budget_error(post_fraction):
        # Post-cost value plus friction on both sides must equal opening value.
        trade_fraction = weights * post_fraction - current_values / opening_value
        return post_fraction + friction * np.abs(trade_fraction).sum() - 1.0

    post_fraction = brentq(budget_error, 0.0, 1.0, xtol=1e-14)
    post_value = post_fraction * opening_value
    target_values = weights * post_value
    changes = target_values - current_values
    gross_traded = np.abs(changes).sum()
    next_cash = post_value * max(0.0, 1.0 - exposure)
    cash_after_friction = cash - changes.sum() - friction * gross_traded
    if not np.isclose(next_cash, cash_after_friction, rtol=0.0, atol=1e-12 * opening_value):
        raise RuntimeError("Execution cash failed to reconcile")
    n_trades = int(np.count_nonzero(np.abs(changes) > 1e-10 * opening_value))
    return target_values / opening_prices, next_cash, gross_traded / opening_value, n_trades


def simulate(opens, closes, start, targets, cost_bps, slippage_bps):
    friction = (cost_bps + slippage_bps) / 10_000.0
    positions = np.zeros(len(closes.columns))
    cash = previous_value = 1.0
    dates = closes.loc[start:].index
    daily_rows = []
    for date, opening_prices, closing_prices in zip(
        dates, opens.loc[dates].to_numpy(), closes.loc[dates].to_numpy(), strict=True,
    ):
        turnover = 0.0
        n_trades = 0
        if date in targets:
            positions, cash, turnover, n_trades = rebalance(
                positions, cash, opening_prices, targets[date], friction,
            )
        close_value = cash + positions @ closing_prices
        if cash < 0 or close_value <= 0 or not np.isfinite(close_value):
            raise RuntimeError(f"Invalid daily state at {date.date()}")
        daily_rows.append((close_value / previous_value - 1.0, turnover, n_trades, cash))
        previous_value = close_value
    return pd.DataFrame(
        daily_rows, index=dates, columns=["return", "turnover", "n_trades", "cash"],
    )


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    vol = np.std(returns, ddof=1)
    excess_vol = np.std(excess, ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": growth[-1] ** (1.0 / years) - 1.0,
        "ann_vol": vol * annualizer,
        "sharpe": returns.mean() * annualizer / vol if vol > 0 else None,
        "sharpe_excess": excess.mean() * annualizer / excess_vol if excess_vol > 0 else None,
        "max_drawdown": np.min(growth / np.maximum.accumulate(growth) - 1.0),
        "total_return": growth[-1] - 1.0,
        "turnover": daily["turnover"].sum() / years,
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, risk_free, split):
    before = daily.index < split
    return {
        "is": metrics(daily.loc[before], risk_free),
        "oos": metrics(daily.loc[~before], risk_free),
        "full": metrics(daily, risk_free),
    }


def cash_proxy_returns(opens, closes, ticker, start):
    days = closes.loc[start:].index
    returns = (closes[ticker] / closes[ticker].shift(1) - 1.0).loc[days].copy()
    first_day = days[0]
    returns.at[first_day] = closes.at[first_day, ticker] / opens.at[first_day, ticker] - 1.0
    return returns


def config_inputs():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    tickers = [*universe, config["benchmark"], config["risk_free_proxy"]]
    if (
        not 5 <= len(universe) <= 10 or len(set(tickers)) != len(tickers)
        or not all(re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in tickers)
        or config["risk_free_proxy"] != "BIL"
    ):
        raise ValueError("Expected distinct US equity symbols and BIL as the cash proxy")
    dates = tuple(pd.Timestamp(config[key]) for key in (
        "data_start", "backtest_start", "oos_start", "end_date",
    ))
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Expected data start, backtest start, OOS start and end in order")
    lookback = config["lookback_sessions"]
    horizon = config["scenario_horizon_sessions"]
    lag = config["signal_lag_sessions"]
    if (
        not all(type(value) is int and value > 0 for value in (lookback, horizon, lag))
        or horizon >= lookback
    ):
        raise ValueError("Expected positive session counts, with horizon below lookback")
    if not (0 < config["max_position_weight"] <= 1
            and 0 < config["single_stock_loss_probability"] < 1 / len(universe)
            and 0 < config["loss_budget_severity"] <= 1):
        raise ValueError("Invalid scenario risk parameters")
    return config, tickers, dates


def main():
    config, tickers, dates = config_inputs()
    data_start, start, split, end = dates
    raw, fetched_at = fetch_data(tickers, data_start, end)
    universe = config["universe"]
    proxy = config["risk_free_proxy"]
    benchmark = config["benchmark"]
    cost = config["cost_bps"]
    slippage = config["slippage_bps"]
    default_budget_probability = config["loss_budget_probability"]
    robustness = config["robustness"]
    variants = [
        (f"loss_budget_probability={prob:g}", prob, cost, slippage)
        for prob in robustness["loss_budget_probabilities"]
    ]
    if robustness["include_no_loss_limit"]:
        variants.append(("without_eq14", None, cost, slippage))
    variants.append((
        "higher_cost_and_slippage", default_budget_probability,
        robustness["higher_cost_bps"], robustness["higher_slippage_bps"],
    ))
    specs = [(default_budget_probability, cost, slippage), *(variant[1:] for variant in variants)]
    if len(set(specs)) != len(specs):
        raise ValueError("Duplicate parameter combinations")
    for prob, fee, slip in specs:
        if (prob is not None and not 0 < prob <= 1) or not (
            0 <= fee and 0 <= slip and fee + slip < 10_000
        ):
            raise ValueError("Invalid risk or execution cost parameters")
    if sum(specs[-1][1:]) <= cost + slippage:
        raise ValueError("The higher-friction trial must increase total friction")
    if ((raw.index >= start) & (raw.index < split)).sum() < 2 or (raw.index >= split).sum() < 2:
        raise ValueError("Both IS and OOS need at least two sessions")

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS: IS only")
    is_opens, is_closes = total_return_prices(raw.loc[raw.index < split], tickers)
    is_risk_free = cash_proxy_returns(is_opens, is_closes, proxy, start)
    is_targets = quarterly_targets(is_closes[universe], start, config, default_budget_probability)
    is_base = simulate(is_opens[universe], is_closes[universe], start, is_targets, cost, slippage)
    print("IS default " + json.dumps(metrics(is_base, is_risk_free), allow_nan=False))
    for label, prob, fee, slip in variants:
        targets = is_targets
        if prob != default_budget_probability:
            targets = quarterly_targets(is_closes[universe], start, config, prob)
        trial = simulate(is_opens[universe], is_closes[universe], start, targets, fee, slip)
        print(f"IS {label} cost_bps={fee:g} slippage_bps={slip:g} "
              + json.dumps(metrics(trial, is_risk_free), allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(specs)}")

    opens, closes = total_return_prices(raw, tickers)
    risk_free = cash_proxy_returns(opens, closes, proxy, start)
    full_targets = quarterly_targets(closes[universe], start, config, default_budget_probability)
    full_daily = simulate(opens[universe], closes[universe], start, full_targets, cost, slippage)
    if tuple(is_targets) != tuple(date for date in full_targets if date < split):
        raise RuntimeError("Full and truncated IS fill schedules differ")
    for date, weights in is_targets.items():
        np.testing.assert_array_equal(weights, full_targets[date])
    pd.testing.assert_frame_equal(full_daily.loc[full_daily.index < split], is_base)
    if full_daily["n_trades"].sum() == 0:
        raise RuntimeError("Default backtest produced no simulated trades")
    strategy_periods = period_metrics(full_daily, risk_free, split)
    first_day = full_daily.index[0]
    benchmark_daily = simulate(
        opens[[benchmark]], closes[[benchmark]], start, {first_day: np.ones(1)}, cost, slippage,
    )
    benchmark_periods = period_metrics(benchmark_daily, risk_free, split)
    print("LOOK_AHEAD_CHECK: close-only trailing signals, later open sizing and fills, "
          "ex-date distributions and split-adjusted units, fixed defaults, exact IS prefix match")
    print("STATUS: 已回测，待审")
    for period, summary in strategy_periods.items():
        print(f"STRATEGY {period.upper()} " + json.dumps(summary, allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()} "
              + json.dumps(benchmark_periods[period], allow_nan=False))
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": first_day.date().isoformat(),
                       "end": full_daily.index[-1].date().isoformat()},
        **strategy_periods,
        "benchmark": {"ticker": benchmark, **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

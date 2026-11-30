"""C467 research backtest. Source paper and read-only code references.

Optimal investment with insurable background risk and nonlinear portfolio allocation frictions
Hugo E. Ramirez, Rafael Serrano (2023), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
https://arxiv.org/abs/2303.04236
PyPortfolioOpt, MIT, reference for the downside second moment, https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
highfrequency, GPL-2-or-later, reference for separating tails from diffusion, https://github.com/jonathancornelissen/highfrequency/blob/master/R/jumpTests.R
No reference code is incorporated.
Data source: Yahoo Finance via yfinance (https://finance.yahoo.com/).
"""

import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized Open/Close with ex-date cash distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def fetch_history(tickers, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    files = {ticker: cache / f"yahoo_{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in files.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        yf.set_tz_cache_location(str(cache))
        yf.config.debug.hide_exceptions = False
        for ticker in missing:
            raw = yf.Ticker(ticker).history(
                start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, timeout=10,
            )
            if raw.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance delivers a table. Preserve its unfiltered CSV serialization.
            payload = raw.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache, suffix=".csv.tmp", delete=False) as temporary:
                temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii") + payload)
            Path(temporary.name).replace(files[ticker])

    tables = {}
    timestamps = []
    for ticker, path in files.items():
        header, separator, payload = path.read_bytes().partition(b"\n")
        if not separator or not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamps.append(datetime.fromisoformat(header.split(b"=", 1)[1].decode("ascii")))
        tables[ticker] = pd.read_csv(io.BytesIO(payload), index_col=0)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def market_growth(tables):
    overnight = {}
    intraday = {}
    dates = None
    for ticker, table in tables.items():
        day = pd.to_datetime(table.index.astype(str).str[:10], format="%Y-%m-%d")
        if not day.is_unique or not day.is_monotonic_increasing:
            raise ValueError(f"Yahoo session dates are duplicated or out of order for {ticker}")
        if dates is not None and not day.equals(dates):
            raise ValueError(f"Yahoo session dates differ for {ticker}")
        dates = day

        bars = table.set_axis(day)
        prices = bars[["Open", "Close"]]
        distributions = bars["Dividends"] + bars.get("Capital Gains", 0.0)
        if not np.isfinite(prices).all().all() or (prices <= 0).any().any():
            raise ValueError(f"Missing or invalid OHLC marks for {ticker}")
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Missing or invalid cash distributions for {ticker}")

        # Cash distributions accrue to positions carried through the prior close.
        overnight[ticker] = (prices["Open"] + distributions) / prices["Close"].shift(1)
        intraday[ticker] = prices["Close"] / prices["Open"]
    return pd.DataFrame(overnight), pd.DataFrame(intraday)


def equity_weight(ordinary_semivariance, jump_losses, credit_pressure, model):
    eta = model["risk_aversion"]
    premium = model["annual_equity_premium"]
    kink = model["credit_kink_weight"]
    credit_slope = model["credit_multiplier"] * credit_pressure
    annualizer = SESSIONS_PER_YEAR / model["risk_window"]

    def marginal_utility(weight):
        # The fixed premium includes mean jump losses. Price their utility cost above the mean.
        jump_marginal = jump_losses * np.expm1(-eta * np.log1p(-weight * jump_losses))
        return premium - eta * ordinary_semivariance * weight - annualizer * jump_marginal.sum()

    at_kink = marginal_utility(kink)
    if at_kink < 0.0:
        return brentq(marginal_utility, 0.0, kink)
    if at_kink <= credit_slope:
        return kink
    if marginal_utility(1.0) >= credit_slope:
        return 1.0
    return brentq(lambda weight: marginal_utility(weight) - credit_slope, kink, 1.0)


def monthly_targets(total_growth, universe, model, start, lag):
    equity_returns = total_growth[universe["equity"]] - 1.0
    # Normal-consistent scale about zero, based only on sessions preceding each scored return.
    past_scale = 1.4826 * equity_returns.abs().rolling(model["jump_scale_window"]).median().shift(1)
    jump_losses = (-equity_returns).where(equity_returns < -model["jump_threshold"] * past_scale, 0.0)
    ordinary_loss = (-equity_returns).clip(lower=0.0).where(jump_losses == 0.0, 0.0)
    ordinary_semivariance = (
        ordinary_loss.pow(2).where(past_scale.notna()).rolling(model["risk_window"]).mean()
        * SESSIONS_PER_YEAR
    )

    relative_log_return = (
        np.log(total_growth[universe["corporate_signal"]])
        - np.log(total_growth[universe["treasury_signal"]])
    )
    credit_pressure = (-relative_log_return.rolling(model["credit_window"]).sum()).clip(lower=0.0)

    dates = total_growth.index
    month = dates.to_period("M")
    first_sessions = np.flatnonzero(month[1:] != month[:-1]) + 1
    targets = {}
    for first_session in first_sessions:
        signal = first_session - 1
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < start:
            continue
        if not np.isfinite([ordinary_semivariance.iat[signal], credit_pressure.iat[signal]]).all():
            raise ValueError(f"Insufficient warm-up on {dates[signal].date()}")
        window = jump_losses.iloc[signal + 1 - model["risk_window"]:signal + 1].to_numpy()
        weight = equity_weight(
            ordinary_semivariance.iat[signal], window[window > 0.0], credit_pressure.iat[signal], model,
        )
        targets[dates[fill]] = np.array([weight, 1.0 - weight])
    return targets


def rebalance_at_open(open_positions, cash, weights, charge):
    before = float(open_positions.sum()) + cash
    current = open_positions / before

    def funding_gap(scale):
        return scale + charge * np.abs(scale * weights - current).sum() - 1.0

    scale = brentq(funding_gap, 0.0, 1.0, xtol=1e-15)
    positions = before * scale * weights
    traded = np.abs(positions - open_positions)
    gross = float(traded.sum())
    remainder = before - float(positions.sum()) - charge * gross
    if remainder < -1e-12 * before:
        raise ArithmeticError("Opening fill exceeded available cash")
    return positions, max(0.0, remainder), gross / before, int((traded > 1e-12 * before).sum())


def simulate(overnight, intraday, targets, charge):
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    previous_total = 1.0
    records = []
    for day, open_growth, close_growth in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        positions = positions * open_growth
        turnover = 0.0
        trades = 0
        if day in targets:
            positions, cash, turnover, trades = rebalance_at_open(positions, cash, targets[day], charge)
        positions = positions * close_growth
        total = float(positions.sum()) + cash
        records.append((total / previous_total - 1.0, turnover, trades))
        previous_total = total
    return pd.DataFrame(records, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["return"]
    excess = returns - reference.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    root_year = np.sqrt(SESSIONS_PER_YEAR)
    daily_vol = float(returns.std())
    excess_vol = float(excess.std())
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": daily_vol * root_year,
        "sharpe": float(root_year * returns.mean() / daily_vol) if daily_vol > 0.0 else None,
        "sharpe_excess": float(root_year * excess.mean() / excess_vol) if excess_vol > 0.0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def report_periods(daily_results, reference, oos_start):
    in_sample = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def robustness_cases(model, charge, config):
    for key in ("risk_aversion", "jump_threshold"):
        for value in config[key]:
            yield f"{key}={value}", {**model, key: value}, charge
    multiplier = config["alternative_credit_multiplier"]
    yield f"credit_multiplier={multiplier}", {**model, "credit_multiplier": multiplier}, charge
    multiplier = config["cost_and_slippage_multiplier"]
    yield f"cost_and_slippage_x{multiplier}", model, charge * multiplier


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    tickers = tuple(universe.values())
    if len(set(tickers)) != 4 or not all(re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in tickers):
        raise ValueError("Configure four distinct U.S. ETF symbols")
    price_start, start, oos_start, end = (
        pd.Timestamp(config["dates"][key]) for key in ("price_start", "start", "oos_start", "end_exclusive")
    )
    if not price_start < start < oos_start < end:
        raise ValueError("Expected price_start < start < oos_start < end_exclusive")

    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    charge = (cost + slippage) / 10_000.0
    if not isinstance(lag, int) or lag < 1 or min(cost, slippage) < 0.0 or not 0.0 <= charge < 1.0:
        raise ValueError("Require a positive session lag and nonnegative costs below 100%")
    model = config["model"]
    if min(model["annual_equity_premium"], model["risk_aversion"], model["jump_threshold"]) <= 0:
        raise ValueError("The equity premium, risk aversion, and jump threshold must be positive")
    if not 0.0 < model["credit_kink_weight"] < 1.0 or model["credit_multiplier"] < 0.0:
        raise ValueError("Require an interior credit kink and a nonnegative credit multiplier")

    tables, fetched_at = fetch_history(tickers, str(price_start.date()), str(end.date()))
    overnight, intraday = market_growth(tables)
    if overnight.index[0] < price_start or overnight.index[-1] >= end:
        raise ValueError("Yahoo returned rows outside the requested price dates")
    total_growth = overnight * intraday
    equity, defensive = universe["equity"], universe["defensive"]
    trade_assets = [equity, defensive]
    open_marks = overnight.loc[start:, trade_assets]
    close_marks = intraday.loc[start:, trade_assets]
    is_dates = open_marks.index[open_marks.index < oos_start]
    if len(is_dates) < 2 or len(open_marks) - len(is_dates) < 2:
        raise ValueError("Both reporting periods require trading sessions")
    reference = (total_growth.loc[open_marks.index, defensive] - 1.0).copy()
    reference.iloc[0] = close_marks[defensive].iloc[0] - 1.0

    targets = monthly_targets(total_growth, universe, model, start, lag)
    official = simulate(open_marks, close_marks, targets, charge)
    scores = report_periods(official, reference, oos_start)
    if any(scores[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official run must execute trades in both periods")
    passive = simulate(open_marks, close_marks, {open_marks.index[0]: np.array([1.0, 0.0])}, charge)
    benchmark = report_periods(passive, reference, oos_start)

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("STATUS: 已回测 | 待审查")
    print(f"IS: {is_dates[0].date()} through {is_dates[-1].date()}")
    print(f"OOS: {open_marks.index[len(is_dates)].date()} through {open_marks.index[-1].date()}")
    for period in scores:
        print(f"OFFICIAL {period.upper()}: {json.dumps(scores[period], allow_nan=False)}")
        print(f"BENCHMARK {equity} {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")

    print("ROBUSTNESS (IS only, official settings fixed)")
    trials = 1
    is_growth = total_growth.loc[:is_dates[-1]]
    for label, variant_model, variant_charge in robustness_cases(model, charge, config["robustness"]):
        variant_targets = monthly_targets(is_growth, universe, variant_model, start, lag)
        variant = simulate(open_marks.loc[is_dates], close_marks.loc[is_dates], variant_targets, variant_charge)
        trials += 1
        print(f"{label}: {json.dumps(metrics(variant, reference), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        **scores,
        "benchmark": {"name": f"{equity}_buy_and_hold", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

"""C455 monthly equity and short Treasury allocation with distorted returns.

Paper: Counter-monotonic risk allocations and distortion risk measures,
Mario Ghossoub, Qinghua Ren, Ruodu Wang, 2024. https://arxiv.org/abs/2407.16099
Full text: https://arxiv.org/html/2407.16099
arXiv perpetual non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
yfinance price adjustment documentation (Apache-2.0 project):
https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt

Method references for empirical tail weights and walk-forward evaluation.
Riskfolio-Lib (BSD-3-Clause):
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/OwaWeights.py
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
skfolio (BSD-3-Clause):
https://raw.githubusercontent.com/skfolio/skfolio/main/src/skfolio/measures/_measures.py
https://skfolio.org/user_guide/backtesting_and_evaluation.html
https://raw.githubusercontent.com/skfolio/skfolio/main/LICENSE
https://pypi.org/project/skfolio/
Implementation written independently.
"""

import hashlib
import json
import signal
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


def check_market_table(raw, tickers, start, end):
    if raw is None or raw.empty:
        raise ValueError("Yahoo Finance returned no daily bars")
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing session dates")
    if raw.index[0] != start or raw.index[-1] != end:
        raise ValueError(f"Price table must span {start.date()} through {end.date()}")
    fields = pd.MultiIndex.from_product([("Open", "Close", "Dividends", "Stock Splits"), tickers])
    series = raw.reindex(columns=fields)
    if not np.isfinite(series.to_numpy()).all():
        missing = series.columns[~np.isfinite(series.to_numpy()).all(axis=0)].tolist()
        raise ValueError(f"Missing daily prices or actions in {missing}")
    if (series[["Open", "Close"]] <= 0).to_numpy().any():
        raise ValueError("Daily opens and closes must be positive")


# --- DATA FETCH (network) ---
def fetch_market_table(tickers, start, end):
    """Return the raw yfinance table and the original download timestamp."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    key = f"yahoo-daily-actions-v1:{','.join(tickers)}:{start.date()}:{end.date()}"
    snapshot = cache / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if snapshot.is_file():
        try:
            with snapshot.open(encoding="utf-8", newline="") as source:
                header = source.readline().strip()
                if not header.startswith("# fetched_at="):
                    raise ValueError("Missing original fetch timestamp")
                fetched_at = header.removeprefix("# fetched_at=")
                if datetime.fromisoformat(fetched_at).tzinfo is None:
                    raise ValueError("Fetch timestamp needs a time zone")
                raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
            check_market_table(raw, tickers, start, end)
            return raw, fetched_at
        except (ValueError, OSError) as error:
            print(f"Refreshing incomplete Yahoo cache ({error})", file=sys.stderr)

    import yfinance as yf

    with TemporaryDirectory(dir=cache) as temporary:
        yf.set_tz_cache_location(str(Path(temporary) / "yfinance"))
        for attempt in range(2):
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, back_adjust=False, actions=True,
                repair=False, keepna=True, ignore_tz=True, group_by="column",
                multi_level_index=True, threads=False, progress=False, timeout=10,
            )
            try:
                check_market_table(raw, tickers, start, end)
                break
            except ValueError as error:
                if attempt == 1:
                    raise
                print(f"Retrying incomplete Yahoo download ({error})", file=sys.stderr)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temporary_snapshot = Path(temporary) / snapshot.name
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        temporary_snapshot.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
        temporary_snapshot.replace(snapshot)
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, tickers):
    opening, closing = raw["Open"][tickers], raw["Close"][tickers]
    distributions = raw["Dividends"][tickers]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers, fill_value=0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).to_numpy().any():
        raise ValueError("Daily distributions must be finite and nonnegative")

    # Yahoo already adjusts quotes for splits. Reinvest distributions at the ex-date open.
    reinvested = (1.0 + distributions / opening).cumprod()
    return opening * reinvested, closing * reinvested


def monthly_sessions(dates):
    months = dates.to_period("M")
    return np.flatnonzero(months[1:] != months[:-1]) + 1


def equity_targets(returns, start, lag, model):
    """Score trailing equity excess returns and constrain joint portfolio tail loss."""
    lookback = model["lookback_sessions"]
    ranks = np.linspace(0.0, 1.0, lookback + 1)
    # Ascending returns correspond to descending survival probabilities.
    distorted_weights = np.diff(ranks ** model["distortion_power"])[::-1]
    tail_weights = np.diff(np.minimum(ranks / model["es_tail_probability"], 1.0))
    grid = np.linspace(0.0, 1.0, model["weight_grid_steps"] + 1)
    penalty = 0.5 * model["quadratic_penalty"] * (grid - model["neutral_equity_weight"]) ** 2
    values = returns.to_numpy()
    targets = {}

    for fill in monthly_sessions(returns.index):
        date = returns.index[fill]
        if date < start:
            continue
        stop = fill - lag + 1
        if stop < lookback:
            raise ValueError("The configured warmup does not cover the first signal window")
        equity, defensive = values[stop - lookback:stop].T
        spread = equity - defensive
        score = SESSIONS_PER_YEAR * (np.sort(spread) @ distorted_weights)
        scenario_returns = defensive[:, None] + spread[:, None] * grid
        expected_shortfall = -(tail_weights @ np.sort(scenario_returns, axis=0))
        feasible = expected_shortfall <= model["daily_es_limit"]
        if feasible.any():
            selected = np.argmax(np.where(feasible, grid * score - penalty, -np.inf))
        else:
            selected = np.argmin(expected_shortfall)
        targets[date] = grid[selected]
    return targets


def fill_at_open(positions, cash, opening, equity_weight, friction):
    """Size from opening marks, sell first, and cap buys by available cash."""
    current = positions * opening
    value = current.sum() + cash
    target = value * np.array([equity_weight, 1.0 - equity_weight])
    change = target - current
    change[np.abs(change) < value * 1e-12] = 0.0
    sells = np.maximum(-change, 0.0)
    cash += (1.0 - friction) * sells.sum()
    buys = np.maximum(change, 0.0)
    required = (1.0 + friction) * buys.sum()
    if required > cash:
        buys *= cash / required
        cash = 0.0
    else:
        cash -= required
    filled = sells + buys
    return (current - sells + buys) / opening, cash, filled.sum() / value, np.count_nonzero(filled)


def simulate(opening, closing, targets, friction):
    positions = np.zeros(2)
    cash = prior_value = 1.0
    rows = []
    for date, open_marks, close_marks in zip(closing.index, opening.to_numpy(), closing.to_numpy()):
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, open_marks, targets[date], friction
            )
        value = float(positions @ close_marks + cash)
        rows.append((value / prior_value - 1.0, turnover, trades))
        prior_value = value
    return pd.DataFrame(rows, index=closing.index, columns=["return", "turnover", "n_trades"])


def summarize(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol, excess_vol = np.std(returns, ddof=1), np.std(excess, ddof=1)
    scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(returns.mean() * scale / vol) if vol else None,
        "sharpe_excess": float(excess.mean() * scale / excess_vol) if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_summary(daily_results, risk_free, is_end):
    return {
        "is": summarize(daily_results.loc[:is_end], risk_free),
        "oos": summarize(daily_results[daily_results.index > is_end], risk_free),
        "full": summarize(daily_results, risk_free),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    data_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("data_start", "start", "is_end", "end"))
    assets = [config["universe"][key] for key in ("equity", "defensive")]
    risk_free_ticker = config["risk_free"]
    tickers = [*assets, risk_free_ticker]
    model, execution, robustness = (config[key] for key in ("model", "execution", "robustness"))
    lag = execution["signal_lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    friction = (cost + slippage) / 10_000
    multiplier = robustness["friction_multiplier"]
    benchmark_weight = config["benchmark_equity_weight"]

    if len(set(tickers)) != len(tickers) or not data_start < start < is_end < end:
        raise ValueError("Use three distinct ETFs and ordered dates")
    if type(lag) is not int or lag < 1:
        raise ValueError("Signal lag must be a positive integer of sessions")
    if not (0 <= cost and 0 <= slippage and 0 < friction < friction * multiplier < 1):
        raise ValueError("Invalid execution cost, slippage or stress multiplier")
    if not 0 < model["es_tail_probability"] < 1 or not model["quadratic_penalty"] > 0:
        raise ValueError("Invalid ES tail probability or quadratic penalty")
    if not (0 <= benchmark_weight <= 1 and 0 <= model["neutral_equity_weight"] <= 1):
        raise ValueError("Equity weights must be between zero and one")
    for key, minimum in (("lookback_sessions", 2), ("weight_grid_steps", 1)):
        if type(model[key]) is not int or model[key] < minimum:
            raise ValueError(f"{key} must be an integer of at least {minimum}")
    powers = robustness["distortion_powers"]
    es_limits = robustness["daily_es_limits"]
    for name, values in (("distortion_power", powers), ("daily_es_limit", es_limits)):
        all_values = [model[name], *values]
        if len(set(all_values)) != len(all_values) or not all(np.isfinite(x) and x > 0 for x in all_values):
            raise ValueError(f"Use distinct, finite, positive values for {name}")

    raw, fetched_at = fetch_market_table(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward total return with ex-date open reinvestment")
    opening, closing = total_return_prices(raw, tickers)
    returns = closing.pct_change().iloc[1:]
    risk_free = returns[risk_free_ticker].loc[start:end].copy()
    first_day = risk_free.index[0]
    risk_free.loc[first_day] = closing.loc[first_day, risk_free_ticker] / opening.loc[first_day, risk_free_ticker] - 1
    eval_open, eval_close = opening.loc[start:end, assets], closing.loc[start:end, assets]

    variants = [
        *((f"distortion_power={x}", {**model, "distortion_power": x}, friction) for x in powers),
        *((f"daily_es_limit={x}", {**model, "daily_es_limit": x}, friction) for x in es_limits),
        (f"cost_and_slippage_x{multiplier:g}", model, friction * multiplier),
    ]
    print("ROBUSTNESS: in-sample only", flush=True)
    trials = 0
    for label, variant, variant_friction in variants:
        targets = equity_targets(returns.loc[:is_end, assets], start, lag, variant)
        daily_results = simulate(eval_open.loc[:is_end], eval_close.loc[:is_end], targets, variant_friction)
        print(f"  {label} " + json.dumps(summarize(daily_results, risk_free.loc[:is_end]), allow_nan=False))
        trials += 1

    targets = equity_targets(returns[assets], start, lag, model)
    if first_day not in targets:
        raise ValueError("Set the evaluation start to the first trading session of a month")
    daily_results = simulate(eval_open, eval_close, targets, friction)
    trials += 1
    benchmark_results = simulate(eval_open, eval_close, dict.fromkeys(targets, benchmark_weight), friction)
    summary = period_summary(daily_results, risk_free, is_end)
    benchmark_summary = period_summary(benchmark_results, risk_free, is_end)
    if min(summary["is"]["n_trades"], summary["oos"]["n_trades"]) == 0:
        raise RuntimeError("Expected simulated trades in both evaluation periods")

    benchmark_name = f"{benchmark_weight:.0%} {assets[0]} / {1 - benchmark_weight:.0%} {assets[1]} monthly"
    print(f"BENCHMARK: {benchmark_name}")
    for period in summary:
        print(f"{period.upper()}: " + json.dumps(summary[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark_summary[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": first_day.date().isoformat(), "end": eval_close.index[-1].date().isoformat()},
        **summary,
        "benchmark": {"name": benchmark_name, **benchmark_summary},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

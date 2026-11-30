"""Green transition timing risk, strategy 1098.

Source: Optimal portfolio choice under green transition timing risk,
Emma Kroell, Mogens Steffensen (2026), CC BY 4.0.
https://arxiv.org/abs/2610.33597
Data source: Yahoo Finance public ETF daily prices and corporate actions via yfinance.

Research references (independent implementation):
Cvxportfolio simulator, GPL-3.0-or-later:
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py
https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/data/market_data.py
https://pypi.org/project/cvxportfolio/
Riskfolio-Lib worst-case optimization, BSD-3-Clause:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/
AI Quant Forge related experiment, no code license identified:
https://aiquantforge.com/articles/optimal-portfolio-choice-under-green-transition-timing-risk
QuantConnect Sortino research notebook, no code license identified:
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/p0
"""

import json
import re
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import LinearConstraint, minimize


SESSIONS_PER_YEAR = 252
CACHE_DIR = Path("data_cache")
SYMBOL_PATTERN = re.compile(r"[A-Z][A-Z.]{0,7}")
PRICE_BASIS = "Yahoo split-adjusted open/close (auto_adjust=False), ex-date distributions reinvested at open"


# --- DATA FETCH (network) ---
def fetch_market_tables(symbols, start, end):
    """Return the original yfinance tables and their snapshot timestamps."""
    CACHE_DIR.mkdir(exist_ok=True)
    paths = {
        symbol: CACHE_DIR / f"yahoo_{symbol}_{start}_{end}_daily_actions.csv"
        for symbol in symbols
    }
    missing = [symbol for symbol, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(prefix="yfinance_", dir=CACHE_DIR) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            for symbol in missing:
                raw = yf.download(
                    symbol, start=start, end=exclusive_end, interval="1d",
                    auto_adjust=False, actions=True, repair=False, keepna=True,
                    ignore_tz=True, multi_level_index=False, threads=False,
                    progress=False, timeout=12,
                )
                if raw.empty or not {"Open", "Close", "Dividends"}.issubset(raw.columns):
                    raise RuntimeError(f"Yahoo Finance did not return daily prices and actions for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # yfinance returns a table, so preserve its unmodified CSV serialization.
                raw_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=CACHE_DIR, suffix=".part", delete=False) as pending:
                    staged = Path(pending.name)
                    pending.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                    pending.write(raw_bytes)
                try:
                    staged.replace(paths[symbol])
                finally:
                    staged.unlink(missing_ok=True)

    tables, timestamps = {}, {}
    for symbol, path in paths.items():
        header, separator, raw_bytes = path.read_bytes().partition(b"\n")
        if not separator or not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamps[symbol] = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode("ascii"))
        tables[symbol] = pd.read_csv(BytesIO(raw_bytes), index_col=0, parse_dates=[0])
    return tables, timestamps
# --- END DATA FETCH ---


def market_returns(tables, required_end):
    """Use split-consistent OHLC and apply each distribution at its ex-date open."""
    dates = next(iter(tables.values())).index
    if len(dates) < 2 or not isinstance(dates, pd.DatetimeIndex):
        raise ValueError("Missing daily market history")
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Expected strictly increasing, unique market dates")
    if not 0 <= (required_end - dates[-1]).days <= 7:
        raise ValueError("Market history does not reach the configured end date")

    overnight, intraday = {}, {}
    for symbol, table in tables.items():
        if not table.index.equals(dates):
            raise ValueError(f"Missing or misaligned sessions for {symbol}")
        prices = table[["Open", "Close"]]
        distributions = table["Dividends"] + table.get("Capital Gains", 0.0)
        if (not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any()
                or not np.isfinite(distributions).all() or (distributions < 0).any()):
            raise ValueError(f"Invalid market inputs for {symbol}")
        overnight[symbol] = (prices["Open"] + distributions) / prices["Close"].shift(1)
        intraday[symbol] = prices["Close"] / prices["Open"]
    overnight = pd.DataFrame(overnight).iloc[1:]
    intraday = pd.DataFrame(intraday).iloc[1:]
    return overnight, intraday, overnight * intraday - 1.0


def transition_weights(window, model):
    """Solve the constrained log-utility HJB in time remaining (paper §4.1)."""
    excess = window[:, :2] - window[:, 2, None]
    drift = excess.mean(axis=0) * SESSIONS_PER_YEAR * model["drift_weight"]
    covariance = np.cov(excess, rowvar=False) * SESSIONS_PER_YEAR
    jumps = np.array([model["green_jump"], model["brown_jump"]])
    intensity = model["annual_intensity"]
    ambiguity = model["ambiguity"]
    budget = LinearConstraint(np.ones(2), -np.inf, 1.0)

    def maximize(continuation_gap, hazard, start):
        def objective(weights):
            covariance_times_weights = covariance @ weights
            growth = weights @ (drift - 0.5 * covariance_times_weights)
            gradient = drift - covariance_times_weights
            if hazard:
                multiplier = 1.0 + weights @ jumps
                value_jump = np.log(multiplier) + continuation_gap
                log_distortion = -ambiguity * value_jump
                growth -= hazard * np.expm1(log_distortion) / ambiguity
                gradient += hazard * np.exp(log_distortion) * jumps / multiplier
            return -growth, -gradient

        optimum = minimize(
            objective, start, method="SLSQP", jac=True,
            bounds=[(0.0, 1.0), (0.0, 1.0)], constraints=[budget],
            options={"ftol": 1e-12, "maxiter": 100},
        )
        if not optimum.success or not np.isfinite(optimum.fun) or optimum.x.sum() > 1.0 + 1e-8:
            raise ArithmeticError(f"Weight optimization failed: {optimum.message}")
        weights = optimum.x / max(1.0, optimum.x.sum())
        return weights, -objective(weights)[0]

    post_weights, post_growth = maximize(0.0, 0.0, np.zeros(2))
    if intensity == 0.0:
        risk_weights = post_weights
    else:
        # D = post-transition continuation value minus pre-transition value.
        # Moving forward in time remaining, D' = post growth minus pre growth.
        def gap_derivative(_time_remaining, gap):
            _, pre_growth = maximize(gap[0], intensity, post_weights)
            return [post_growth - pre_growth]

        duration = model["horizon_years"]
        solution = solve_ivp(
            gap_derivative, (0.0, duration), [0.0], t_eval=[duration],
            rtol=1e-6, atol=1e-8,
        )
        if not solution.success:
            raise ArithmeticError(f"Continuation value integration failed: {solution.message}")
        risk_weights, _ = maximize(solution.y[0, -1], intensity, post_weights)

    return np.append(risk_weights, max(0.0, 1.0 - risk_weights.sum()))


def signal_targets(returns, first_row, model, lag):
    dates = returns.index
    values = returns.to_numpy()
    lookback = model["lookback_sessions"]
    if first_row + 1 < lookback:
        raise ValueError("Insufficient trailing history before the first signal")

    targets = {}
    for signal_row in range(first_row, len(dates) - lag):
        # The start of a month can be recognized from the two observed dates.
        if dates[signal_row].month == dates[signal_row - 1].month:
            continue
        window = values[signal_row - lookback + 1 : signal_row + 1]
        targets[signal_row + lag] = (signal_row, transition_weights(window, model))
    return targets


def fill_at_open(positions, cash, weights, cost_rate):
    open_value = positions.sum() + cash
    changes = weights * open_value - positions
    sell_values = np.maximum(-changes, 0.0)
    buy_values = np.maximum(changes, 0.0)
    available_cash = cash + sell_values.sum() * (1.0 - cost_rate)
    requested_cash = buy_values.sum() * (1.0 + cost_rate)
    if requested_cash > available_cash:
        buy_values *= available_cash / requested_cash
    cash = max(0.0, available_cash - buy_values.sum() * (1.0 + cost_rate))
    trade_values = buy_values + sell_values
    n_trades = np.count_nonzero(trade_values > open_value * 1e-12)
    return positions - sell_values + buy_values, cash, trade_values.sum() / open_value, n_trades


def simulate(overnight, intraday, first_row, targets, cost_rate):
    overnight_values = overnight.to_numpy()
    intraday_values = intraday.to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash, prior_value = 1.0, 1.0
    rows = []
    for row in range(first_row, len(overnight)):
        positions = positions * overnight_values[row]
        turnover, n_trades = 0.0, 0
        if row in targets:
            _, weights = targets[row]
            positions, cash, turnover, n_trades = fill_at_open(positions, cash, weights, cost_rate)
        positions = positions * intraday_values[row]
        close_value = positions.sum() + cash
        rows.append((close_value / prior_value - 1.0, turnover, n_trades, cash))
        prior_value = close_value
    return pd.DataFrame(
        rows, index=overnight.index[first_row:], columns=["return", "turnover", "n_trades", "cash"]
    )


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth_index = np.r_[1.0, (1.0 + returns).cumprod()]
    daily_vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth_index[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(daily_vol * annualizer),
        "sharpe": float(returns.mean() / daily_vol * annualizer) if daily_vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol else None,
        "max_drawdown": float((growth_index / np.maximum.accumulate(growth_index) - 1.0).min()),
        "total_return": float(growth_index[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, cash_returns, is_end):
    inside = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[inside], cash_returns),
        "oos": metrics(daily_results.loc[~inside], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    dates = config["dates"]
    data_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("data_start", "start", "is_end", "end"))
    universe = config["universe"]
    cash_proxy = universe["cash_proxy"]
    symbols = [universe["green"], universe["brown"], cash_proxy]
    benchmark_symbol = config["benchmark"]
    all_symbols = symbols + [benchmark_symbol]
    model = config["model"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if (not data_start < start <= is_end < end or type(lag) is not int or lag < 1
            or execution["cost_bps"] < 0 or execution["slippage_bps"] < 0 or not 0 <= cost_rate < 1
            or len(set(all_symbols)) != len(all_symbols)
            or not all(SYMBOL_PATTERN.fullmatch(symbol) for symbol in all_symbols)):
        raise ValueError("Invalid date, universe, lag or execution cost settings")
    variants = [(key, value) for key in ("annual_intensity", "ambiguity") for value in config["robustness"][key]]
    variants = [(key, value) for key, value in dict.fromkeys(variants) if value != model[key]]
    if (type(model["lookback_sessions"]) is not int or model["lookback_sessions"] < 3
            or not 0 <= model["drift_weight"] <= 1 or not model["horizon_years"] > 0
            or not -1 < model["brown_jump"] < 0 < model["green_jump"]):
        raise ValueError("Invalid transition or estimation settings")
    for settings in [model, *(model | {key: value} for key, value in variants)]:
        if not (np.isfinite(list(settings.values())).all()
                and settings["annual_intensity"] >= 0 and settings["ambiguity"] > 0):
            raise ValueError("Invalid ambiguity or transition intensity")

    tables, timestamps = fetch_market_tables(all_symbols, data_start.date().isoformat(), end.date().isoformat())
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_BASIS}", flush=True)
    overnight, intraday, returns = market_returns(tables, end)
    first_row = returns.index.searchsorted(start)
    is_stop = returns.index.searchsorted(is_end, side="right")
    if is_stop - first_row < 2 or len(returns) - is_stop < 2:
        raise ValueError("Missing IS or OOS return observations")
    cash_returns = returns[cash_proxy]
    risk_returns = returns[symbols]
    risk_overnight, risk_intraday = overnight[symbols], intraday[symbols]

    print("ROBUSTNESS (IS only)", flush=True)
    trials = 0
    for key, value in variants:
        targets = signal_targets(risk_returns.iloc[:is_stop], first_row, model | {key: value}, lag)
        sample = simulate(risk_overnight.iloc[:is_stop], risk_intraday.iloc[:is_stop], first_row, targets, cost_rate)
        trials += 1
        print(f"{key}={value:g} " + json.dumps(metrics(sample, cash_returns), allow_nan=False), flush=True)

    targets = signal_targets(risk_returns, first_row, model, lag)
    if not targets or any(fill_row - signal_row != lag for fill_row, (signal_row, _) in targets.items()):
        raise ArithmeticError("Missing strategy targets or incorrect signal lag")
    daily_results = simulate(risk_overnight, risk_intraday, first_row, targets, cost_rate)
    trials += 1
    official = split_metrics(daily_results, cash_returns, is_end)
    if any(official[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise ArithmeticError("Expected actual simulated fills in each split")

    benchmark = simulate(
        overnight[[benchmark_symbol]], intraday[[benchmark_symbol]], first_row,
        {first_row: (None, np.ones(1))}, cost_rate,
    )
    benchmark_by_period = split_metrics(benchmark, cash_returns, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK {benchmark_symbol} {period.upper()}: "
              + json.dumps(benchmark_by_period[period], allow_nan=False))

    print(f"EXECUTION_CHECK: lag_sessions={lag}, min_cash={daily_results['cash'].min():.8f}")
    print("BACKTEST_STATUS: 已回测（待复核）")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": returns.index[is_stop - 1].date().isoformat(),
            "oos_start": returns.index[is_stop].date().isoformat(),
        },
        **official,
        "benchmark": benchmark_by_period["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

"""Two-stage historical scenario optimization with a terminal DCVaR constraint.

Paper: Multi periods mean-DCVaR optimization: a Recursive Neural Network resolution
Jérôme Lelong, Véronique Maume-Deschamps, William Thevenot (2026).
https://arxiv.org/abs/2604.14439 and https://arxiv.org/html/2604.14439v1
Paper license: arXiv non-exclusive distribution license, https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (finance.yahoo.com) via yfinance, public ETF daily bars.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance
References for the formulation, with independent implementation:
- PyPortfolioOpt EfficientCVaR (MIT):
  https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
  https://pypi.org/project/pyportfolioopt/
- Cvxportfolio multiperiod example (GPL-3.0-or-later):
  https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py
  https://pypi.org/project/cvxportfolio/
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, linprog


# --- DATA FETCH (network) ---
def fetch_raw_tables(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {ticker: cache_dir / f"{ticker}_{start}_{end}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            yf.config.network.retries = 0
            for ticker in missing:
                table = yf.Ticker(ticker).history(
                    start=start, end=end, interval="1d", actions=True,
                    auto_adjust=False, repair=False, keepna=True, timeout=12,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}.")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # Preserve the table exactly as returned by yfinance in CSV form.
                payload = table.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, suffix=".part", delete=False) as temp:
                    temp.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    temp.write(payload)
                Path(temp.name).replace(paths[ticker])

    raw_tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open(encoding="utf-8", newline="") as source:
            header = source.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing download timestamp in {path}.")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            raw_tables[ticker] = pd.read_csv(source, index_col="Date")
    return raw_tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    tickers = list(dict.fromkeys([*universe, config["benchmark_ticker"], config["risk_free_ticker"]]))
    if len(universe) != len(set(universe)) or any(not re.fullmatch(r"[A-Z]{1,8}", t) for t in tickers):
        raise ValueError("Use unique US ETF tickers in the universe.")
    if config["regime_ticker"] not in universe:
        raise ValueError("The regime ticker must be in the universe.")
    start, first, split, last = (pd.Timestamp(config[key]) for key in (
        "data_start", "backtest_start", "oos_start", "backtest_end",
    ))
    if not start < first < split <= last:
        raise ValueError("The data, backtest, and split dates are out of order.")
    horizon, lag, length = (config[key] for key in (
        "horizon_sessions", "signal_lag_sessions", "lookback_sessions",
    ))
    if not 1 <= lag <= horizon or length <= 2 * horizon:
        raise ValueError("The scenario window or execution lag is incompatible with the horizon.")
    if not 0 < config["confidence"] < 1 or not 0 < config["max_asset_weight"] <= 1:
        raise ValueError("The confidence and asset cap are out of range.")
    limits = [config["dcvar_limit"], *config["robustness"]["dcvar_limits"]]
    if any(not 0 < limit < 1 for limit in limits):
        raise ValueError("The DCVaR limits must be positive fractions.")
    multiplier = config["robustness"]["friction_multiplier"]
    fee, slippage = config["cost_bps"], config["slippage_bps"]
    if not (fee >= 0 and slippage >= 0 and multiplier > 1 and (fee + slippage) * multiplier < 10_000):
        raise ValueError("Costs or the friction stress multiplier are out of range.")
    return config, tickers, start, first, split, last


def total_return_prices(raw_tables, start, last):
    opens, closes = {}, {}
    calendar = None
    for ticker, raw in raw_tables.items():
        raw = raw.copy()
        raw.index = pd.to_datetime(raw.index.str[:10], format="%Y-%m-%d")
        if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
            raise ValueError(f"Invalid daily bar index for {ticker}.")
        if raw.index.min() > start + pd.Timedelta(days=7) or raw.index.max() < last - pd.Timedelta(days=7):
            raise ValueError(f"Incomplete date coverage for {ticker}.")
        raw = raw.loc[start:last]
        if calendar is not None and not raw.index.equals(calendar):
            raise ValueError(f"The US session calendar differs for {ticker}.")
        calendar = raw.index
        opening, closing = raw["Open"], raw["Close"]
        distributions = raw["Dividends"] + raw.get("Capital Gains", 0.0)
        if not (np.isfinite(raw[["Open", "Close"]]).all().all()
                and (raw[["Open", "Close"]] > 0).all().all()
                and np.isfinite(distributions).all() and (distributions >= 0).all()):
            raise ValueError(f"Invalid daily prices or distributions for {ticker}.")

        # Yahoo bars already reflect splits. Reinvest distributions for the prior
        # position at the ex-date open, before sizing any new positions.
        opening_factor = (opening + distributions) / closing.shift(1)
        opening_factor.iloc[0] = 1.0
        closing_factor = opening_factor * (closing / opening)
        prior_level = closing_factor.cumprod().shift(1, fill_value=1.0)
        opens[ticker] = prior_level * opening_factor
        closes[ticker] = opens[ticker] * (closing / opening)
    return pd.DataFrame(opens), pd.DataFrame(closes)


def scenario_paths(opening, closing, signal_day, config):
    horizon = config["horizon_sessions"]
    lag = config["signal_lag_sessions"]
    start = signal_day + 1 - config["lookback_sessions"]
    history = opening[start:signal_day + 1]
    initial = history[:-2 * horizon]
    middle = history[horizon:-horizon]
    first_gross = middle / initial
    second_gross = history[2 * horizon:] / middle

    # The regime is measurable at the decision close before the second fill.
    regime_col = config["universe"].index(config["regime_ticker"])
    decision_closes = closing[start + horizon - lag:signal_day + 1 - horizon - lag, regime_col]
    _, regimes = np.unique(decision_closes >= initial[:, regime_col], return_inverse=True)
    return first_gross, second_gross, regimes


def optimize_target(paths, previous_weights, rate, config, deadline):
    first_gross, second_gross, regimes = paths
    n_paths, n_assets = first_gross.shape
    n_regimes = int(regimes.max()) + 1
    risk_assets = slice(0, n_assets)
    cash_index = n_assets
    turnover = slice(cash_index + 1, 2 * n_assets + 1)
    eta_index = turnover.stop + n_regimes * n_assets
    shortfalls = slice(eta_index + 1, eta_index + 1 + n_paths)
    n_vars = shortfalls.stop

    # Controls are first-stage dollars, cash, gross turnover, then dollar
    # transfers from cash per regime. All are in units of initial value.
    terminal = np.zeros((n_paths, eta_index))
    terminal[:, risk_assets] = first_gross * second_gross
    terminal[:, cash_index] = 1.0
    constraints = np.zeros((3 * n_assets + n_regimes * (n_assets + 1) + n_paths + 1, n_vars))
    upper = np.zeros(len(constraints))
    identity = np.eye(n_assets)
    constraints[:n_assets, risk_assets] = identity
    constraints[n_assets:2 * n_assets, risk_assets] = -identity
    constraints[:n_assets, turnover] = -identity
    constraints[n_assets:2 * n_assets, turnover] = -identity
    upper[:n_assets] = previous_weights
    upper[n_assets:2 * n_assets] = -previous_weights

    # The asset cap is relative to investable value after modeled first-stage costs.
    row = 3 * n_assets
    constraints[2 * n_assets:row, :cash_index + 1] = -config["max_asset_weight"]
    constraints[2 * n_assets:row, risk_assets] += identity
    for regime in range(n_regimes):
        members = regimes == regime
        start = turnover.stop + regime * n_assets
        transfers = slice(start, start + n_assets)
        terminal[members, transfers] = second_gross[members] - 1.0
        # Common transfers must leave every member path long-only and funded.
        constraints[row:row + n_assets, risk_assets] = -np.diag(first_gross[members].min(axis=0))
        constraints[row:row + n_assets, transfers] = -identity
        row += n_assets
        constraints[row, cash_index] = -1.0
        constraints[row, transfers] = 1.0
        row += 1

    expected = terminal.mean(axis=0)
    centered_losses = expected - terminal
    constraints[row:-1, :eta_index] = centered_losses
    constraints[row:-1, eta_index] = -1.0
    np.fill_diagonal(constraints[row:-1, shortfalls], -1.0)
    tail_count = (1.0 - config["confidence"]) * n_paths
    constraints[-1, eta_index] = 1.0
    constraints[-1, shortfalls] = 1.0 / tail_count
    upper[-1] = config["dcvar_limit"]

    funding = np.zeros(n_vars)
    funding[:cash_index + 1] = 1.0
    funding[turnover] = rate
    objective = np.zeros(n_vars)
    objective[:eta_index] = -expected
    bounds = [(0.0, None)] * (2 * n_assets + 1)
    bounds += [(None, None)] * (n_regimes * n_assets + 1)
    bounds += [(0.0, None)] * n_paths

    remaining = deadline - monotonic()
    if remaining <= 0:
        raise TimeoutError("The backtest exceeded its time budget.")
    result = linprog(
        objective, A_ub=constraints, b_ub=upper, A_eq=funding[None, :], b_eq=[1.0],
        bounds=bounds, method="highs-ds", options={"time_limit": min(6.0, remaining)},
    )
    if not result.success:
        raise RuntimeError(f"DCVaR optimization failed: {result.message}")

    losses = np.sort(centered_losses @ result.x[:eta_index])[::-1]
    tail_weights = np.clip(tail_count - np.arange(n_paths), 0.0, 1.0)
    dcvar = float(losses @ tail_weights / tail_count)
    if dcvar > config["dcvar_limit"] + 1e-7:
        raise RuntimeError("The optimized allocation violates the empirical DCVaR cap.")
    first_stage = result.x[:cash_index + 1]
    weights = first_stage[risk_assets] / first_stage.sum()
    if (weights < 0.0).any() or (weights > config["max_asset_weight"] + 1e-7).any():
        raise RuntimeError("The first-stage weights violate the asset bounds.")
    return weights, dcvar


def fill_at_open(positions, cash, opening, weights, rate):
    current_values = positions * opening
    before = cash + current_values.sum()

    def funding_gap(after):
        return after + rate * np.abs(after * weights - current_values).sum() - before

    after = brentq(funding_gap, 0.0, before, xtol=1e-14)
    target_values = after * weights
    changes = target_values - current_values
    turnover = np.abs(changes).sum()
    target_cash = after - target_values.sum()
    if target_cash < -before * 1e-12 or not np.isclose(
        cash - changes.sum() - rate * turnover, target_cash, atol=before * 1e-12, rtol=0.0,
    ):
        raise RuntimeError("A fill violates the opening cash budget.")
    trades = int(np.count_nonzero(np.abs(changes) > before * 1e-9))
    return target_values / opening, max(0.0, target_cash), turnover / before, trades


def run_strategy(opens, closes, first, stop, config, deadline):
    opening = opens[config["universe"]].to_numpy()
    closing = closes[config["universe"]].to_numpy()
    rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    lag = config["signal_lag_sessions"]
    if first - lag + 1 < config["lookback_sessions"]:
        raise ValueError("Insufficient history for the first signal.")
    positions = np.zeros(opening.shape[1])
    cash, last_value = 1.0, 1.0
    next_fill = first
    target = None
    records, planned_risks = [], []

    for day in range(first - lag, stop):
        turnover, trades = 0.0, 0
        if day == next_fill:
            positions, cash, turnover, trades = fill_at_open(positions, cash, opening[day], target, rate)
            next_fill += config["horizon_sessions"]
        if day >= first:
            value = cash + positions @ closing[day]
            records.append((value / last_value - 1.0, turnover, trades))
            last_value = value
        if next_fill < stop and day == next_fill - lag:
            values = positions * closing[day]
            paths = scenario_paths(opening, closing, day, config)
            target, dcvar = optimize_target(paths, values / (cash + values.sum()), rate, config, deadline)
            planned_risks.append(dcvar)

    daily_results = pd.DataFrame(records, index=opens.index[first:stop], columns=["return", "turnover", "trades"])
    return daily_results, planned_risks


def run_benchmark(opens, closes, first, stop, config):
    ticker = config["benchmark_ticker"]
    rate = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    entry = np.array([opens[ticker].iloc[first]])
    positions, cash, turnover, trades = fill_at_open(np.zeros(1), 1.0, entry, np.ones(1), rate)
    values = cash + positions[0] * closes[ticker].iloc[first:stop]
    daily_results = pd.DataFrame({"return": values.pct_change(), "turnover": 0.0, "trades": 0})
    daily_results.iloc[0] = [values.iloc[0] - 1.0, turnover, trades]
    return daily_results


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Insufficient aligned daily returns for the reporting period.")
    value_path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    final = value_path[-1]
    observed_vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(final ** (252 / len(returns)) - 1.0),
        "ann_vol": float(observed_vol * np.sqrt(252)),
        "sharpe": float(returns.mean() * np.sqrt(252) / observed_vol) if observed_vol else None,
        "sharpe_excess": float(excess.mean() * np.sqrt(252) / excess_vol) if excess_vol else None,
        "max_drawdown": float((value_path / np.maximum.accumulate(value_path) - 1.0).min()),
        "total_return": float(final - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["trades"].sum()),
    }


def run_robustness(opens, closes, first, risk_free, config, deadline):
    print("ROBUSTNESS (IS only)", flush=True)
    alternatives = [(f"dcvar_limit={limit}", {**config, "dcvar_limit": limit})
                    for limit in config["robustness"]["dcvar_limits"]]
    multiplier = config["robustness"]["friction_multiplier"]
    alternatives.append((f"friction={multiplier:g}x", {
        **config, "cost_bps": config["cost_bps"] * multiplier,
        "slippage_bps": config["slippage_bps"] * multiplier,
    }))
    for label, variant in alternatives:
        daily_results, _ = run_strategy(opens, closes, first, len(opens), variant, deadline)
        print(f"  {label} {json.dumps(metrics(daily_results, risk_free), allow_nan=False)}", flush=True)
    return len(alternatives)


def main():
    deadline = monotonic() + 14 * 60
    config, tickers, start, first_date, split, last = read_config()
    end = last + pd.Timedelta(days=1)
    raw_tables, fetched_at = fetch_raw_tables(tickers, start.date().isoformat(), end.date().isoformat())
    opens, closes = total_return_prices(raw_tables, start, last)
    first, boundary = opens.index.searchsorted([first_date, split])
    if boundary - first < 2 or len(opens) - boundary < 2:
        raise ValueError("Insufficient price rows before or after the IS/OOS split.")
    risk_ticker = config["risk_free_ticker"]
    risk_free = closes[risk_ticker].pct_change().iloc[first:].copy()
    risk_free.iloc[0] = closes[risk_ticker].iloc[first] / opens[risk_ticker].iloc[first] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; cash distributions reinvested at the ex-date open", flush=True)
    n_trials = run_robustness(opens.iloc[:boundary], closes.iloc[:boundary], first,
                              risk_free.iloc[:boundary - first], config, deadline)
    daily_results, planned_risks = run_strategy(opens, closes, first, len(opens), config, deadline)
    benchmark = run_benchmark(opens, closes, first, len(opens), config)

    cut = boundary - first
    periods = {"is": slice(None, cut), "oos": slice(cut, None), "full": slice(None)}
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date()),
                       "oos_start": str(daily_results.index[cut].date())},
    }
    benchmark_by_period = {label: metrics(benchmark.iloc[rows], risk_free) for label, rows in periods.items()}
    for label, rows in periods.items():
        results[label] = metrics(daily_results.iloc[rows], risk_free)
        print(f"{label.upper()} {json.dumps(results[label], allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark_ticker']} {label.upper()} "
              f"{json.dumps(benchmark_by_period[label], allow_nan=False)}")
    results["benchmark"] = benchmark_by_period["full"]
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("The official strategy must record simulated fills in both periods.")
    print(f"PLANNED_DCVAR_MAX: {max(planned_risks):.8f}")
    print(f"PARAM_COMBOS_TRIED: {n_trials + 1}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

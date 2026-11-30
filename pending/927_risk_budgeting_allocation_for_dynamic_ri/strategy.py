"""Two-stage empirical risk budgeting for a monthly cross-asset ETF portfolio.

Paper: Risk Budgeting Allocation for Dynamic Risk Measures, Silvana M. Pesenti,
Sebastian Jaimungal, Yuri F. Saporito, Rodrigo S. Targino (2023).
https://arxiv.org/abs/2305.11319 (arXiv v5, CC BY-SA 4.0)
https://arxiv.org/html/2305.11319v5 (full text, CC BY-SA 4.0)
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt (Apache-2.0)

Research references, with independently written code:
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py
https://skfolio.org/auto_examples/risk_budgeting/plot_2_risk_budgeting_CVaR.html
https://pypi.org/project/skfolio/ (skfolio, BSD-3-Clause)
https://github.com/skfolio/skfolio/blob/main/LICENSE (BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/ (Riskfolio-Lib, BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt (BSD-3-Clause)
https://github.com/acoache/RL-ElicitableDynamicRisk (no license stated, conceptual reference)
"""

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


# --- DATA FETCH (network) ---
def fetch_raw_tables(tickers, start, end):
    """Cache the unmodified yfinance tables, serialized directly to CSV."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {
        ticker: cache / f"yahoo_{ticker}_{start.date()}_{end.date()}.csv"
        for ticker in tickers
    }
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            yf.config.network.retries = 0
            yf.config.debug.hide_exceptions = False
            for ticker in missing:
                raw = yf.Ticker(ticker).history(
                    start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=12,
                )
                if raw.empty:
                    raise ValueError(f"No daily bars returned for {ticker}.")
                fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
                with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as pending:
                    pending.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    pending.write(raw.to_csv(lineterminator="\n").encode("utf-8"))
                Path(pending.name).replace(paths[ticker])

    tables = {}
    timestamps = []
    for ticker, path in paths.items():
        with path.open(encoding="utf-8", newline="") as source:
            header = source.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing timestamp in {path}.")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[ticker] = pd.read_csv(source, index_col="Date")
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = config["universe"]
    risk_free = config["risk_free_ticker"]
    if (
        len(universe) < 2 or len(set(universe)) != len(universe)
        or config["state_ticker"] not in universe or risk_free in universe
        or any(not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in [*universe, risk_free])
    ):
        raise ValueError("Use unique US ETF tickers and a separate cash-rate proxy.")
    start, first, split, end = (
        pd.Timestamp(config[key]) for key in
        ("data_start", "backtest_start", "oos_start", "backtest_end")
    )
    if not start < first < split <= end:
        raise ValueError("Dates must be chronological with pre-start warmup.")
    robust = config["robustness"]
    stage = config["stage_sessions"]
    if (
        config["stages"] != 2 or robust["alternative_stages"] != 1 or stage < 1
        or min(config["lookback_sessions"], *robust["lookbacks"]) < 2 * stage + 40
        or not 1 <= config["signal_lag_sessions"] <= 10
        or config["distribution_cash_lag_sessions"] < 1
    ):
        raise ValueError("The window, scenario stages or lag settings are incompatible.")
    if (
        not 0 < config["es_confidence"] < 1
        or any(not 0 < weight <= 1 for weight in [config["es_weight"], *robust["es_weights"]])
        or not all(np.isfinite(config[key]) and config[key] >= 0 for key in ("cost_bps", "slippage_bps"))
        or not robust["friction_multiplier"] > 1
        or sum(config[key] for key in ("cost_bps", "slippage_bps"))
        * robust["friction_multiplier"] >= 10_000
    ):
        raise ValueError("Invalid spectral risk or transaction friction settings.")
    return config, start, first, split, end


def market_prices(raw_tables, start, end):
    """Validate a common session index and preserve Yahoo's split-adjusted units."""
    opens, closes, distributions = {}, {}, {}
    calendar = None
    for ticker, raw in raw_tables.items():
        dates = pd.to_datetime(raw.index.str[:10], format="%Y-%m-%d")
        if (
            not dates.is_unique or not dates.is_monotonic_increasing
            or dates[0] != start or dates[-1] != end
            or (calendar is not None and not dates.equals(calendar))
        ):
            raise ValueError(f"Unexpected session coverage for {ticker}.")
        calendar = dates
        opens[ticker] = raw["Open"].to_numpy()
        closes[ticker] = raw["Close"].to_numpy()
        cash = raw["Dividends"]
        if "Capital Gains" in raw:
            cash = cash + raw["Capital Gains"]
        distributions[ticker] = cash.to_numpy()

    opens = pd.DataFrame(opens, index=calendar, dtype=float)
    closes = pd.DataFrame(closes, index=calendar, dtype=float)
    distributions = pd.DataFrame(distributions, index=calendar, dtype=float)
    for quotes in (opens, closes):
        if not np.isfinite(quotes.to_numpy()).all() or (quotes.to_numpy() <= 0).any():
            raise ValueError("Daily bars must have finite positive open and close prices.")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions.to_numpy() < 0).any():
        raise ValueError("Cash distributions must be finite and nonnegative.")
    return opens, closes, distributions


def spectral_cut(losses, exposure, confidence, es_weight):
    """Support vector of the empirical mean/ES risk, including partial tail mass."""
    tail_mass = len(losses) * (1 - confidence)
    whole = int(tail_mass)
    worst = np.argsort(-(losses @ exposure), kind="stable")
    tail = losses[worst[:whole]].sum(axis=0)
    if whole < len(losses):
        tail += (tail_mass - whole) * losses[worst[whole]]
    return (1 - es_weight) * losses.mean(axis=0) + es_weight * tail / tail_mass


def solve_budget(losses, budget, confidence, es_weight):
    """Minimize spectral risk minus the budget-weighted log of positive exposures.

    Each tail ranking provides a supporting plane. The planes' dual mixture
    supplies a global lower bound and a subgradient for the risk contributions.
    """
    scale = float(spectral_cut(losses, budget, confidence, es_weight) @ budget)
    if scale <= 0 or not np.isfinite(scale):
        raise ValueError("Nonpositive risk scale for a scenario node.")
    losses = losses / scale
    size = len(budget)
    cuts = [
        spectral_cut(losses, exposure, confidence, es_weight)
        for exposure in np.vstack([budget, np.eye(size)])
    ]

    def objective(point):
        return point[-1] - budget @ np.log(point[:-1])

    def gradient(point):
        return np.r_[-budget / point[:-1], 1.0]

    for _ in range(120):
        planes = np.asarray(cuts)
        result = minimize(
            objective, np.r_[budget, (planes @ budget).max()],
            jac=gradient, method="SLSQP", bounds=[(1e-8, 1e3)] * size + [(None, None)],
            constraints=[{
                "type": "ineq", "fun": lambda point: point[-1] - planes @ point[:-1],
                "jac": lambda point: np.column_stack((-planes, np.ones(len(planes)))),
            }],
            options={"ftol": 1e-12, "maxiter": 100},
        )
        exposure = result.x[:-1]
        next_cut = spectral_cut(losses, exposure, confidence, es_weight)
        exact_risk = float(next_cut @ exposure)
        multipliers = np.maximum(result.multipliers, 0.0)
        if multipliers.sum() > 0 and exact_risk > 0:
            dual = (multipliers / multipliers.sum()) @ planes
            if (dual > 0).all():
                lower = 1 - budget @ np.log(budget / dual)
                upper = exact_risk - budget @ np.log(exposure)
                contributions = exposure * dual / exact_risk
                if upper - lower <= 1e-8 and np.max(np.abs(contributions - budget)) <= 1e-4:
                    return exposure / exposure.sum(), exact_risk * scale / exposure.sum()
        cuts.append(next_cut)
    raise RuntimeError("Risk-budget solver failed its objective and contribution checks.")


def nested_weights(log_window, budget, state_col, config):
    """Solve the child risk budgets first, then pass their risk per dollar to the root."""
    step = config["stage_sessions"]
    cumulative = np.vstack([np.zeros(log_window.shape[1]), np.cumsum(log_window, axis=0)])
    block_returns = np.expm1(cumulative[step:] - cumulative[:-step])
    confidence = config["es_confidence"]
    es_weight = config["es_weight"]
    if config["stages"] == 1:
        losses = block_returns.mean(axis=0) - block_returns
        return solve_budget(losses, budget, confidence, es_weight)[0]

    first_stage = block_returns[:-step]
    second_stage = block_returns[step:]
    # A rank split gives two populated states, with exact ties kept together.
    lower_state = first_stage[:, state_col] <= np.median(first_stage[:, state_col])
    if min(lower_state.sum(), (~lower_state).sum()) < 20:
        raise ValueError("Too few completed second-stage paths in a market state.")
    continuation = np.empty(len(first_stage))
    for state in (lower_state, ~lower_state):
        child = second_stage[state]
        child_losses = child.mean(axis=0) - child
        _, continuation[state] = solve_budget(child_losses, budget, confidence, es_weight)
    first_losses = first_stage.mean(axis=0) - first_stage
    root_losses = first_losses + (1 + first_stage) * continuation[:, None]
    return solve_budget(root_losses, budget, confidence, es_weight)[0]


def rebalance(positions, cash, prices, weights, cost, slippage):
    """Trade at current opening marks after reserving cash for both frictions."""
    values = positions * prices
    available = cash + values.sum()
    friction = cost + slippage

    def required(value):
        return value + friction * np.abs(value * weights - values).sum() - available

    # Solve in units of opening portfolio value for scale-independent tolerance.
    retained = available * brentq(lambda fraction: required(fraction * available), 0.0, 1.0)
    changes = retained * weights - values
    sales = np.maximum(-changes, 0.0)
    purchases = np.maximum(changes, 0.0)
    cash_after_sales = cash + sales.sum() * (1 - friction)
    required_cash = purchases.sum() * (1 + friction)
    if required_cash > cash_after_sales:
        purchases *= cash_after_sales / required_cash
    traded = purchases + sales
    gross = traded.sum()
    cash = cash_after_sales - purchases.sum() * (1 + friction)
    if (
        cash < -1e-12 * available
        or abs((values + purchases - sales).sum() + cash + gross * friction - available)
        > 1e-10 * available
    ):
        raise RuntimeError("Opening trades failed the funding and cost checks.")
    count = int(np.count_nonzero(traded > 1e-10 * available))
    return (values + purchases - sales) / prices, max(0.0, cash), gross / available, count


def monthly_targets(log_returns, first, config, equal_weight, deadline):
    dates = log_returns.index
    budget = np.full(len(config["universe"]), 1 / len(config["universe"]))
    state_col = config["universe"].index(config["state_ticker"])
    lag = config["signal_lag_sessions"]
    lookback = config["lookback_sessions"]
    months = dates.to_period("M")
    targets = {}
    for new_month in np.flatnonzero(months[1:] != months[:-1]) + 1:
        signal = new_month - 1
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < first:
            continue
        if signal - lookback + 1 < 1:
            raise ValueError("Insufficient pre-start history for a complete signal window.")
        if monotonic() >= deadline:
            raise TimeoutError("Strategy runtime budget exhausted.")
        window = log_returns.iloc[signal - lookback + 1:signal + 1].to_numpy()
        targets[fill] = budget if equal_weight else nested_weights(window, budget, state_col, config)
    return targets


def simulate(opens, closes, distributions, log_returns, first, config, deadline, equal_weight=False):
    targets = monthly_targets(log_returns, first, config, equal_weight, deadline)
    date_index = opens.index
    start = date_index.get_loc(first)
    open_values, close_values, distribution_values = (
        frame[config["universe"]].to_numpy() for frame in (opens, closes, distributions)
    )
    settlement_lag = config["distribution_cash_lag_sessions"]
    settlements = np.zeros(len(date_index) + settlement_lag)
    positions = np.zeros(open_values.shape[1])
    cash, unpaid, previous_value = 1.0, 0.0, 1.0
    cost, slippage = config["cost_bps"] / 10_000, config["slippage_bps"] / 10_000
    rows = []
    for i in range(start, len(date_index)):
        cash += settlements[i]
        unpaid -= settlements[i]
        prior_positions = positions
        turnover, count = 0.0, 0
        if i in targets:
            positions, cash, turnover, count = rebalance(
                positions, cash, open_values[i], targets[i], cost, slippage,
            )
        # Ex-date distributions accrue to the positions carried into the session.
        earned = float(prior_positions @ distribution_values[i])
        settlements[i + settlement_lag] += earned
        unpaid += earned
        value = positions @ close_values[i] + cash + unpaid
        if cash < 0 or (positions < 0).any() or not np.isfinite(value) or value <= 0:
            raise RuntimeError("Invalid portfolio after close marking.")
        rows.append((value / previous_value - 1, turnover, count))
        previous_value = value
    return pd.DataFrame(rows, index=date_index[start:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.reindex(returns.index)
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    std, excess_std = returns.std(ddof=1), excess.std(ddof=1)
    if len(returns) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise ValueError("Metrics require overlapping daily portfolio and BIL returns.")
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(std * np.sqrt(252)),
        "sharpe": float(np.sqrt(252) * returns.mean() / std) if std > 0 else None,
        "sharpe_excess": float(np.sqrt(252) * excess.mean() / excess_std) if excess_std > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(252 * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    deadline = monotonic() + 12 * 60
    config, start, first, split, end = read_config()
    tickers = [*config["universe"], config["risk_free_ticker"]]
    raw_tables, fetched_at = fetch_raw_tables(tickers, start, end)
    opens, closes, distributions = market_prices(raw_tables, start, end)
    daily_returns = (closes + distributions) / closes.shift(1) - 1
    log_returns = np.log1p(daily_returns[config["universe"]])
    cash_returns = daily_returns[config["risk_free_ticker"]]
    market = (opens, closes, distributions, log_returns)
    if first not in closes.index or split not in closes.index:
        raise ValueError("Backtest start and OOS boundary must be observed sessions.")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; cash distributions explicit; "
          "causal close-to-close total returns for signals and BIL", flush=True)
    print("ROBUSTNESS: IS only", flush=True)
    robust = config["robustness"]
    multiplier = robust["friction_multiplier"]
    variants = [
        *({"es_weight": weight} for weight in robust["es_weights"]),
        *({"lookback_sessions": lookback} for lookback in robust["lookbacks"]),
        {"stages": robust["alternative_stages"]},
        {"cost_bps": config["cost_bps"] * multiplier,
         "slippage_bps": config["slippage_bps"] * multiplier},
    ]
    is_market = tuple(frame.loc[frame.index < split] for frame in market)
    is_cash = cash_returns.loc[cash_returns.index < split]
    for changes in variants:
        sensitivity = simulate(*is_market, first, config | changes, deadline)
        print(f"  {json.dumps(changes)} {json.dumps(metrics(sensitivity, is_cash), allow_nan=False)}",
              flush=True)

    daily_results = simulate(*market, first, config, deadline)
    benchmark = simulate(*market, first, config, deadline, equal_weight=True)
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(first.date()), "end": str(end.date())},
        "is": metrics(daily_results.loc[daily_results.index < split], cash_returns),
        "oos": metrics(daily_results.loc[split:], cash_returns),
        "full": metrics(daily_results, cash_returns),
        "benchmark": metrics(benchmark, cash_returns),
    }
    if result["is"]["n_trades"] == 0 or result["oos"]["n_trades"] == 0:
        raise RuntimeError("Both backtest periods must contain simulated trades.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for name in ("is", "oos", "full", "benchmark"):
        print(f"{name.upper()}: {json.dumps(result[name], allow_nan=False)}")
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

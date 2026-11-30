"""C427. Factor-conditioned expected log growth with monthly ETF allocation.

Paper (arXiv perpetual non-exclusive distribution license):
https://arxiv.org/abs/2401.14672
https://arxiv.org/html/2401.14672
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: https://finance.yahoo.com/ daily ETF prices, distributions and index closes via yfinance.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance
Index descriptions and closing-time reference (public Cboe documentation):
https://www.cboe.com/us/indices/dashboard/tnx/
https://cdn.cboe.com/resources/indices/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf
Read-only methodology references. The strategy implementation is original.
Riskfolio-Lib (BSD-3-Clause): https://pypi.org/project/riskfolio-lib/
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
skfolio (BSD-3-Clause): https://pypi.org/project/skfolio/
https://github.com/skfolio/skfolio/blob/main/docs/user_guide/prior.rst
https://github.com/skfolio/skfolio/blob/main/LICENSE
Quantopian tutorial (CC BY 4.0):
https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/drafts/kelly/kelly_mv
QuantConnect walk-forward tutorial (page license not established):
https://www.quantconnect.com/docs/v2/writing-algorithms/optimization/walk-forward-optimization
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10


# --- DATA FETCH (network) ---
def fetch_raw_data(config):
    """Return the untouched Yahoo daily table and its UTC download time."""
    factors = config["factors"]
    symbols = [*config["universe"], factors["volatility"], factors["treasury_yield"]]
    start = config["dates"]["warmup_start"]
    end = (pd.Timestamp(config["dates"]["end"]) + pd.Timedelta(days=1)).date().isoformat()
    query = f"yfinance 1d unadjusted-for-distributions with actions|{symbols}|{start}|{end}"
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"yahoo_{sha256(query.encode()).hexdigest()[:16]}.csv"
    if cache_file.exists():
        header, _, payload = cache_file.read_bytes().partition(b"\n")
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing download timestamp in {cache_file}.")
        fetched_at = header.removeprefix(b"# fetched_at=").decode("ascii")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            downloaded = yf.download(
                symbols, start=start, end=end, interval="1d", group_by="ticker",
                actions=True, auto_adjust=False, repair=False, ignore_tz=True,
                threads=False, multi_level_index=True, progress=False, timeout=10,
            )
        for symbol in symbols:
            column = (symbol, "Close")
            if column not in downloaded or downloaded[column].dropna().empty:
                raise RuntimeError(f"Yahoo Finance returned no closing prices for {symbol}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table, so serialize it before any filtering or adjustment.
        payload = downloaded.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, prefix="yahoo_", delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            temporary.write(payload)
        Path(temporary.name).replace(cache_file)
    raw = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    overnight_gross: np.ndarray
    intraday_gross: np.ndarray
    state: np.ndarray
    open_log_growth: np.ndarray


def prepare_market(raw, config, end):
    symbols = config["universe"]
    raw_opens = raw.xs("Open", axis=1, level=1)[symbols]
    dates = raw_opens.dropna(how="all").index
    if not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Market dates must be unique, increasing daily timestamps.")
    warmup_start = pd.Timestamp(config["dates"]["warmup_start"])
    if dates.empty or dates[0] > warmup_start + pd.Timedelta(days=7) or dates[-1] < end - pd.Timedelta(days=5):
        raise ValueError("ETF prices do not cover the configured dates.")

    bars = raw.loc[dates]
    opens = raw_opens.loc[dates].to_numpy()
    closes = bars.xs("Close", axis=1, level=1)[symbols].to_numpy()
    distributions = bars.xs("Dividends", axis=1, level=1)[symbols].copy()
    for symbol in symbols:
        gains = (symbol, "Capital Gains")
        if gains in bars and bars[gains].notna().any():
            distributions[symbol] += bars[gains]
    distributions = distributions.to_numpy()
    if any(not np.isfinite(prices).all() or (prices <= 0).any() for prices in (opens, closes)):
        raise ValueError("Each ETF must have a positive open and close on each market date.")
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("ETF distributions must be finite and nonnegative.")

    overnight_gross = np.ones_like(opens)
    overnight_gross[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday_gross = closes / opens
    open_log_growth = np.zeros_like(opens)
    open_log_growth[1:] = np.cumsum(
        np.log(intraday_gross[:-1]) + np.log(overnight_gross[1:]), axis=0,
    )

    factors = config["factors"]
    max_age = pd.Timedelta(days=factors["maximum_quote_age_days"])
    volatility, yield_quote = (
        raw[(factors[name], "Close")].dropna().reindex(dates, method="ffill", tolerance=max_age)
        for name in ("volatility", "treasury_yield")
    )
    if (volatility <= 0).any():
        raise ValueError("Volatility quotes must be positive.")
    state = pd.DataFrame({"log_volatility": np.log(volatility), "yield_quote": yield_quote})
    state = state.shift(factors["publication_lag_sessions"])
    return Market(dates, overnight_gross, intraday_gross, state.to_numpy(), open_log_growth)


def terminal_scenarios(market, signal, lag, model, use_factors):
    """Build buy-and-hold scenarios from labels fully observed by the signal."""
    horizon = model["horizon_sessions"]
    latest = signal - lag - horizon
    earliest = latest - model["lookback_sessions"] + 1
    if earliest < 0:
        raise ValueError("Insufficient history for the configured lookback, horizon and lag.")
    training_opens = np.arange(earliest, latest + 1) + lag
    log_gross = market.open_log_growth[training_opens + horizon] - market.open_log_growth[training_opens]
    if not use_factors:
        return np.exp(log_gross)

    past_state = market.state[earliest:latest + 1]
    current_state = market.state[signal]
    if not np.isfinite(past_state).all() or not np.isfinite(current_state).all():
        raise ValueError("Missing or stale factor quote in a signal or its training window.")
    center = past_state.mean(axis=0)
    std = past_state.std(axis=0)
    scale = np.where(std > 0, std, 1.0)
    features = (past_state - center) / scale
    current = (current_state - center) / scale
    ridge = len(features) * model["ridge_penalty"] * np.eye(features.shape[1])
    slopes = np.linalg.solve(features.T @ features + ridge, features.T @ log_gross)
    # Adding fitted mean and joint residuals cancels the common intercept.
    return np.exp(log_gross + (current - features) @ slopes)


def utility_weights(gross, upper):
    """Maximize the mean log of terminal buy-and-hold portfolio ratios."""
    # Center on 1 so the equality-constrained gradient reflects only return differences.
    returns = gross - 1.0

    def objective(weights):
        ratios = 1.0 + returns @ weights
        return -np.log(ratios).mean(), -(returns / ratios[:, None]).mean(axis=0)

    start = upper / upper.sum()
    result = minimize(
        objective, start, jac=True, method="SLSQP",
        bounds=[(0.0, limit) for limit in upper],
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = result.x
    if (not result.success or not np.isfinite(weights).all() or
            abs(weights.sum() - 1.0) > TRADE_TOLERANCE or
            (weights < -TRADE_TOLERANCE).any() or (weights > upper + TRADE_TOLERANCE).any()):
        raise RuntimeError(f"Expected log utility optimization failed: {result.message}")
    return np.clip(weights, 0.0, upper)


def at_open(positions, cash, target, cost_rate):
    """Size self-financing trades in open dollars, reserving both cost components."""
    before = positions.sum() + cash
    low, high = 0.0, before
    for _ in range(48):
        size = (low + high) / 2
        proposed = size * target
        fees = cost_rate * np.abs(proposed - positions).sum()
        if proposed.sum() + fees <= before:
            low = size
        else:
            high = size
    revised = low * target
    traded = np.abs(revised - positions)
    n_trades = int(np.count_nonzero(traded > TRADE_TOLERANCE * before))
    if n_trades == 0:
        return positions, cash, 0.0, 0
    cash_left = before - (revised.sum() + cost_rate * traded.sum())
    if cash_left < 0:
        raise RuntimeError("Opening fills would leave negative cash.")
    return revised, cash_left, traded.sum() / before, n_trades


def simulate(market, start, cost_rate, targets):
    positions = np.zeros(market.intraday_gross.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for day in range(start, len(market.dates)):
        positions *= market.overnight_gross[day]
        turnover, n_trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, n_trades = at_open(positions, cash, targets[day], cost_rate)
        positions *= market.intraday_gross[day]
        value = positions.sum() + cash
        daily_results.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(
        daily_results, index=market.dates[start:], columns=["net_return", "turnover", "n_trades"],
    )


def strategy_targets(market, start, config, model, use_factors):
    symbols = config["universe"]
    upper = np.full(len(symbols), model["max_equity_weight"])
    upper[symbols.index(config["cash_proxy"])] = 1.0
    lag = config["execution"]["lag_sessions"]
    months = market.dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal in month_ends:
        fill_day = signal + lag
        if start <= fill_day < len(market.dates):
            gross = terminal_scenarios(market, signal, lag, model, use_factors)
            targets[fill_day] = utility_weights(gross, upper)
    return targets


def cost_rate(execution):
    fee, slippage = execution["cost_bps"], execution["slippage_bps"]
    if not (fee >= 0 and slippage >= 0 and fee + slippage < 10_000):
        raise ValueError("Opening fill costs must be nonnegative and total less than 100%.")
    return (fee + slippage) / 10_000


def risk_free_returns(market, config, start):
    column = config["universe"].index(config["cash_proxy"])
    gross = market.intraday_gross[start:, column] * market.overnight_gross[start:, column]
    gross[0] = market.intraday_gross[start, column]
    return pd.Series(gross - 1.0, index=market.dates[start:])


def report_metrics(daily_results, risk_free):
    returns = daily_results["net_return"]
    if len(returns) < 2:
        raise ValueError("At least two trading sessions are needed to compute statistics.")
    excess = returns - risk_free.loc[returns.index]
    growth = np.concatenate(([1.0], (1.0 + returns).cumprod().to_numpy()))
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_config(config):
    dates = config["dates"]
    warmup, start, split, end = (
        pd.Timestamp(dates[key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    if not warmup < start < split < end:
        raise ValueError("Expected warmup_start < start < is_end < end.")
    universe = config["universe"]
    if len(set(universe)) != len(universe) or config["benchmark"] not in universe or config["cash_proxy"] not in universe:
        raise ValueError("Use a unique universe containing the benchmark and cash proxy.")
    model = config["model"]
    execution = config["execution"]
    factors = config["factors"]
    if model["lookback_sessions"] < 2 or model["horizon_sessions"] < 1 or model["ridge_penalty"] <= 0:
        raise ValueError("The model requires a lookback, a positive horizon and a positive ridge penalty.")
    if not 0 < model["max_equity_weight"] <= 1:
        raise ValueError("max_equity_weight must be in (0, 1].")
    if execution["lag_sessions"] < 1 or factors["publication_lag_sessions"] < 1:
        raise ValueError("Both signal and factor lags must be at least one session.")
    return start, split, end


def run_sensitivity(market, start, config):
    model, execution = config["model"], config["execution"]
    robustness = config["robustness"]
    variants = [
        (f"lookback_{value}", {**model, "lookback_sessions": value}, execution, True)
        for value in robustness["lookback_sessions"]
    ]
    variants.append(("no_factors", model, execution, False))
    stressed = {**execution, "cost_bps": robustness["stressed_cost_bps"],
                "slippage_bps": robustness["stressed_slippage_bps"]}
    variants.append(("higher_costs", model, stressed, True))

    risk_free = risk_free_returns(market, config, start)
    print("ROBUSTNESS: IS only")
    for label, variant, variant_execution, use_factors in variants:
        targets = strategy_targets(market, start, config, variant, use_factors)
        metrics = report_metrics(simulate(market, start, cost_rate(variant_execution), targets), risk_free)
        print(f"  {label}: {json.dumps(metrics, allow_nan=False)}")
    return len(variants)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    start_date, split, end = validate_config(config)
    raw, fetched_at = fetch_raw_data(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close plus ex-date distributions reinvested at open")

    is_market = prepare_market(raw.loc[:split], config, split)
    is_start = is_market.dates.searchsorted(start_date)
    trials = 1 + run_sensitivity(is_market, is_start, config)

    market = prepare_market(raw.loc[:end], config, end)
    start = market.dates.searchsorted(start_date)
    buy_cost = cost_rate(config["execution"])
    targets = strategy_targets(market, start, config, config["model"], use_factors=True)
    daily_results = simulate(market, start, buy_cost, targets)
    risk_free = risk_free_returns(market, config, start)
    benchmark_target = np.zeros(len(config["universe"]))
    benchmark_target[config["universe"].index(config["benchmark"])] = 1.0
    benchmark = simulate(market, start, buy_cost, {start: benchmark_target})

    is_days = daily_results.index <= split
    periods = {"is": daily_results.loc[is_days], "oos": daily_results.loc[~is_days], "full": daily_results}
    metrics = {key: report_metrics(period, risk_free) for key, period in periods.items()}
    if any(metrics[key]["n_trades"] == 0 for key in ("is", "oos")):
        raise RuntimeError("The default specification needs actual fills in both reporting periods.")
    benchmark_metrics = report_metrics(benchmark, risk_free)
    for key, period in metrics.items():
        print(f"{key.upper()}: {json.dumps(period, allow_nan=False)}")
    print(f"BENCHMARK ({config['benchmark']} buy and hold): {json.dumps(benchmark_metrics, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": [day.date().isoformat() for day in daily_results.index[[0, -1]]],
        **metrics,
        "benchmark": benchmark_metrics,
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

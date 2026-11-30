"""Research backtest for C445.

Paper: Consumption-portfolio choice with preferences for liquid assets.
Guohui Guan, Jiaqi Hu, Zongxia Liang (2025), CC BY 4.0.
https://arxiv.org/abs/2503.02697

Reference implementations (ideas only):
Optimal Rebalancing Strategy using Dynamic Programming, BSD-3-Clause.
https://github.com/costantinontario/Optimal-Rebalancing-Strategy-using-Dynamic-Programming/blob/master/DP_Project.py
Cvxportfolio periodic rebalancing and cost simulation, GPL-3.0-or-later.
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/portfolio_simulation.py
https://pypi.org/project/cvxportfolio/

Data source: https://finance.yahoo.com via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
TREASURY, LIQUID, HIGHER_FRICTION = range(3)
WEIGHT_TOLERANCE = 1e-10


# --- DATA FETCH (network) ---
def fetch_yahoo(tickers, start, end):
    """Return the unadjusted yfinance table and the timestamp of its snapshot."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = "_".join(sorted(tickers))
    cache_path = cache_dir / f"yahoo_daily_actions_{key}_{start.date()}_{end.date()}.csv"
    if not cache_path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as session_cache:
            yf.set_tz_cache_location(session_cache)
            try:
                raw = yf.download(
                    list(tickers), start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, group_by="ticker",
                    keepna=True, ignore_tz=True, repair=False, rounding=False,
                    threads=False, progress=False, timeout=12,
                )
            finally:
                yf.set_tz_cache_location(str(cache_dir))
        if raw is None or raw.empty or any(
            (ticker, "Close") not in raw or raw[ticker]["Close"].isna().all()
            for ticker in tickers
        ):
            raise RuntimeError("Yahoo did not return daily bars for all requested symbols.")
        check_market_dates(raw.index, start, end)
        fetched_at = datetime.now(timezone.utc).isoformat()
        # The yfinance API yields a table, so preserve its complete CSV serialization.
        payload = f"# fetched_at={fetched_at}\n".encode("utf-8") + raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            temporary.write(payload)
        Path(temporary.name).replace(cache_path)

    with BytesIO(cache_path.read_bytes()) as source:
        first_line = source.readline().decode("utf-8").strip()
        if not first_line.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {cache_path}.")
        fetched_at = first_line.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0)
    raw.index = pd.DatetimeIndex(raw.index)
    return raw, fetched_at
# --- END DATA FETCH ---


def check_market_dates(dates, start, end):
    if dates.empty or dates[0] > start + pd.Timedelta(days=7) or dates[-1] < end - pd.Timedelta(days=7):
        raise RuntimeError("Yahoo history does not cover the requested dates.")


def prepare_market(raw, symbols, excess_symbol):
    """Select split-normalized quotes and cash distributions from the raw table."""
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be unique and ordered.")
    tickers = [*symbols, excess_symbol]
    opens = raw.loc[:, [(ticker, "Open") for ticker in tickers]].copy()
    closes = raw.loc[:, [(ticker, "Close") for ticker in tickers]].copy()
    opens.columns = closes.columns = tickers
    for prices in (opens, closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("A session has missing, nonfinite or nonpositive prices.")

    distributions = pd.DataFrame(index=raw.index, columns=tickers, dtype=float)
    for ticker in tickers:
        if (ticker, "Dividends") not in raw or (ticker, "Stock Splits") not in raw:
            raise ValueError(f"Yahoo corporate-action fields missing for {ticker}.")
        distributions[ticker] = raw[ticker]["Dividends"]
        if (ticker, "Capital Gains") in raw:
            distributions[ticker] += raw[ticker]["Capital Gains"]
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Unexpected Yahoo distribution values.")
    gross = (closes + distributions) / closes.shift(1)
    excess_reference = gross[excess_symbol] - 1.0
    relative_returns = gross[symbols[1:]].div(gross[symbols[0]], axis=0) - 1.0
    return opens[symbols], closes[symbols], distributions[symbols], relative_returns, excess_reference


def friction_fraction(before, after, rate):
    """Fraction of capital retained when trading to a post-cost weight."""
    delta = np.asarray(after) - np.asarray(before)
    return 1.0 - rate * np.abs(delta) / (1.0 + rate * np.sign(delta) * after)


@dataclass(frozen=True)
class Target:
    higher_friction_weight: float
    direction: int
    liquid_equity_share: float


class AllocationPolicy:
    """Finite-horizon control in the higher-friction asset weight."""

    def __init__(self, relative_returns, model, fees, symbols):
        self.power = float(model["utility_power"])
        self.horizon = int(model["horizon_sessions"])
        lookback = int(model["covariance_lookback"])
        self.cap = float(model["higher_friction_weight_cap"])
        intervals = int(model["weight_grid_intervals"])
        theta = float(model["consumption_exponent"])
        shrinkage = float(model["covariance_diagonal_weight"])
        if not (
            self.power < 1 and self.power != 0 and self.horizon >= 1 and lookback >= 2
            and 0 < theta <= 1 and 0 <= shrinkage <= 1 and 0 < self.cap < 1 and intervals >= 2
        ):
            raise ValueError("Invalid model parameters.")
        self.liquidity_yield = (1.0 - theta) * float(model["annual_liquidity_yield"])
        self.premia = np.array([model["annual_equity_premia"][ticker] for ticker in symbols[1:]])
        self.fee = fees[HIGHER_FRICTION]
        self.grid = np.unique(np.r_[np.linspace(0.0, 1.0, intervals + 1), self.cap])
        self.actions = self.grid[self.grid <= self.cap]
        self.cost_power = friction_fraction(self.grid[:, None], self.actions, self.fee) ** self.power

        liquid = relative_returns.iloc[:, 0].rolling(lookback)
        higher_friction = relative_returns.iloc[:, 1].rolling(lookback)
        self.liquid_variance = liquid.var().to_numpy()
        self.higher_friction_variance = higher_friction.var().to_numpy()
        self.cross_covariance = (1.0 - shrinkage) * liquid.cov(relative_returns.iloc[:, 1]).to_numpy()
        nodes = np.array([-np.sqrt(3.0), 0.0, np.sqrt(3.0)])
        self.shocks = np.array(np.meshgrid(nodes, nodes, indexing="ij")).reshape(2, -1).T
        probabilities = np.array([1.0, 4.0, 1.0]) / 6.0
        self.probabilities = np.outer(probabilities, probabilities).ravel()

    def choose(self, row, current):
        covariance = np.array([
            [self.liquid_variance[row], self.cross_covariance[row]],
            [self.cross_covariance[row], self.higher_friction_variance[row]],
        ])
        if not np.isfinite(covariance).all():
            raise ValueError("Insufficient past prices for the first allocation decision.")
        covariance += np.eye(2) * 1e-12
        chol = np.linalg.cholesky(covariance)
        daily_premia = self.premia / SESSIONS_PER_YEAR
        gross = np.exp(self.shocks @ chol.T)
        gross *= (1.0 + daily_premia) / (self.probabilities @ gross)

        def transition(weights):
            # Conditional mean-variance approximation for the two liquid sleeves.
            liquid_equity = np.clip(
                (daily_premia[0] / (1.0 - self.power) - covariance[0, 1] * weights)
                / covariance[0, 0], 0.0, 1.0 - weights,
            )
            growth = (
                1.0 + liquid_equity[:, None] * (gross[:, 0] - 1.0)
                + weights[:, None] * (gross[:, 1] - 1.0)
            )
            next_weight = weights[:, None] * gross[:, 1] / growth
            preference = np.exp(self.liquidity_yield * np.log1p(-weights) / SESSIONS_PER_YEAR)
            utility_growth = (growth * preference[:, None]) ** self.power
            return next_weight, utility_growth * self.probabilities, liquid_equity / (1.0 - weights)

        next_weight, transition_power, liquid_share = transition(self.actions)
        continuation = np.full(len(self.grid), 1.0 / self.power)
        for _ in range(self.horizon - 1):
            value = (transition_power * np.interp(next_weight, self.grid, continuation)).sum(axis=1)
            continuation = (self.cost_power * value).max(axis=1)

        value = (transition_power * np.interp(next_weight, self.grid, continuation)).sum(axis=1)
        choices = value * friction_fraction(current, self.actions, self.fee) ** self.power
        best = int(np.argmax(choices))
        # Keep the exact current weight as an action between grid points.
        if current <= self.cap:
            state, factor, share = transition(np.array([current]))
            no_trade = (factor * np.interp(state, self.grid, continuation)).sum()
            if no_trade >= choices[best] - 1e-12:
                return Target(current, 0, float(share[0]))
        weight = float(self.actions[best])
        direction = int(np.sign(weight - current))
        return Target(weight, direction, float(liquid_share[best]))


def fill_at_open(positions, cash, opens, target, fees):
    """Net sales at the open, then limit purchases to the available proceeds."""
    before = positions * opens
    deployable = float(before.sum() + cash)
    marked_value = deployable * target.higher_friction_weight
    if target.direction > 0:
        illiquid_value = max(before[HIGHER_FRICTION], marked_value)
    elif target.direction < 0:
        illiquid_value = min(before[HIGHER_FRICTION], marked_value)
    else:
        illiquid_value = before[HIGHER_FRICTION]
    liquid_value = deployable - illiquid_value
    wanted = np.array([
        liquid_value * (1.0 - target.liquid_equity_share),
        liquid_value * target.liquid_equity_share,
        illiquid_value,
    ])
    changes = wanted - before
    changes[np.abs(changes) <= deployable * WEIGHT_TOLERANCE] = 0.0
    sales = np.minimum(-changes.clip(max=0.0), before)
    available = float(cash + sales @ (1.0 - fees))
    purchases = changes.clip(min=0.0)
    required = float(purchases @ (1.0 + fees))
    spent = min(required, available)
    if required > 0:
        purchases *= spent / required
    remaining = available - spent
    new_positions = positions.copy()
    filled = (sales + purchases) > 0
    new_positions[filled] = ((before - sales + purchases) / opens)[filled]
    if remaining < 0 or (new_positions < 0).any():
        raise ArithmeticError("Execution violated the cash or long-only constraint.")
    return new_positions, remaining, sales, purchases


def simulate(market, relative_returns, config, fees, start, end, model=None):
    closes = market[1]
    dates = closes.index
    open_prices, close_prices, payouts = (table.to_numpy() for table in market)
    first = int(dates.searchsorted(start))
    stop = int(dates.searchsorted(end, side="right"))
    lag = int(config["execution"]["signal_lag_sessions"])
    delay = int(config["execution"]["distribution_cash_delay_sessions"])
    if lag < 1 or delay < 1 or first < lag or stop <= first:
        raise ValueError("Missing dates, warm-up sessions or positive execution/distribution lag.")
    if model is None:
        policy = None
    else:
        policy = AllocationPolicy(relative_returns, model, fees, list(closes.columns))
    cash = previous_value = float(config["execution"]["initial_capital"])
    if not cash > 0:
        raise ValueError("Initial capital must be positive.")
    positions = np.zeros(len(closes.columns))
    receivable = 0.0
    due = np.zeros(stop + delay)
    scheduled = {}
    rows = []
    for row in range(first - lag, stop):
        if row >= first:
            carried = positions
            cash += due[row]
            receivable = max(receivable - due[row], 0.0)
            opening_value = float(carried @ open_prices[row] + cash + receivable)
            turnover, fills, buy, sell, signal_age = 0.0, 0, 0, 0, 0
            if row in scheduled:
                signal_row, target = scheduled.pop(row)
                signal_age = row - signal_row
                positions, cash, sales, purchases = fill_at_open(
                    carried, cash, open_prices[row], target, fees,
                )
                turnover = float((purchases + sales).sum() / opening_value)
                fills = int(np.count_nonzero(purchases + sales))
                buy = int(purchases[HIGHER_FRICTION] > 0)
                sell = int(sales[HIGHER_FRICTION] > 0)
                if (buy and target.direction != 1) or (sell and target.direction != -1):
                    raise ArithmeticError("A fill changed the direction of a close signal.")
            # Ex-date entitlement belongs to positions carried into the session.
            # It is recorded at the close, after sizing the open fills.
            distribution = float(carried @ payouts[row])
            due[row + delay] = distribution
            receivable += distribution
            value = float(positions @ close_prices[row] + cash + receivable)
            rows.append((value / previous_value - 1.0, turnover, fills, cash, buy, sell, signal_age))
            previous_value = value

        fill_row = row + lag
        if first <= fill_row < stop:
            if policy is not None:
                marked = positions * close_prices[row]
                current = float(marked[HIGHER_FRICTION] / (marked.sum() + cash))
                scheduled[fill_row] = row, policy.choose(row, current)
            elif fill_row == first:
                share = float(config["benchmark"]["initial_liquid_equity_weight"])
                if not 0 <= share <= 1:
                    raise ValueError("Invalid benchmark weight.")
                scheduled[fill_row] = row, Target(0.0, 0, share)

    return pd.DataFrame(
        rows, index=dates[first:stop],
        columns=["return", "turnover", "n_trades", "cash", "higher_friction_buy",
                 "higher_friction_sell", "signal_age"],
    )


def metrics(daily_results, excess_reference):
    returns = daily_results["return"]
    excess = returns - excess_reference.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Missing returns or excess-return reference for the evaluation period.")
    path = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    vol = returns.std()
    excess_vol = excess.std()
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * SESSIONS_PER_YEAR / len(returns)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def fee_vector(execution, symbols):
    costs = np.array([execution["cost_bps"][ticker] for ticker in symbols], dtype=float)
    slippage = np.array([execution["slippage_bps"][ticker] for ticker in symbols], dtype=float)
    fees = (costs + slippage) / 10000.0
    if not np.isfinite(fees).all() or (costs < 0).any() or (slippage < 0).any() or (fees >= 1).any():
        raise ValueError("Invalid cost or slippage.")
    return fees


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    symbols = [universe["treasury"], universe["liquid_equity"], universe["higher_friction_equity"]]
    excess_symbol = universe["excess_return_reference"]
    if len(set([*symbols, excess_symbol])) != 4:
        raise ValueError("The three sleeves and excess-return reference need distinct symbols.")
    dates = config["dates"]
    download_start, start, split, end = (
        pd.Timestamp(dates[key]) for key in ("download_start", "backtest_start", "oos_start", "backtest_end")
    )
    if not download_start < start < split < end:
        raise ValueError("Invalid download or backtest dates.")
    raw, fetched_at = fetch_yahoo([*symbols, excess_symbol], download_start, end)
    check_market_dates(raw.index, download_start, end)
    opens, closes, distributions, relative_returns, excess = prepare_market(raw, symbols, excess_symbol)
    market = opens, closes, distributions
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-normalized Open and Close, separate ex-date cash distributions")

    fees = fee_vector(config["execution"], symbols)
    model = config["model"]
    last_is = closes.index[closes.index.searchsorted(split) - 1]
    is_market = tuple(table.loc[:last_is] for table in market)
    is_relative_returns = relative_returns.loc[:last_is]
    is_excess = excess.loc[:last_is]
    robust = config["robustness"]
    multiplier = float(robust["cost_and_slippage_multiplier"])
    if not 1 < multiplier or (fees * multiplier >= 1).any():
        raise ValueError("Invalid cost stress multiplier.")
    variants = [
        (f"theta={value}", model | {"consumption_exponent": value}, fees)
        for value in robust["consumption_exponents"]
    ] + [
        (f"covariance_lookback={value}", model | {"covariance_lookback": value}, fees)
        for value in robust["covariance_lookbacks"]
    ] + [(f"cost_and_slippage_x{multiplier:g}", model, fees * multiplier)]

    print("ROBUSTNESS (IS ONLY; predeclared sensitivity, no model selection)")
    trials = 0
    for label, variant, variant_fees in variants:
        results = simulate(is_market, is_relative_returns, config, variant_fees, start, last_is, variant)
        trials += 1
        print(f"{label}: {json.dumps(metrics(results, is_excess), allow_nan=False)}")

    daily_results = simulate(market, relative_returns, config, fees, start, end, model)
    trials += 1
    benchmark = simulate(market, relative_returns, config, fees, start, end)
    in_sample = daily_results.loc[daily_results.index < split]
    out_of_sample = daily_results.loc[daily_results.index >= split]
    fill_days = daily_results.loc[daily_results["n_trades"] > 0]
    if fill_days.empty or not fill_days["signal_age"].eq(config["execution"]["signal_lag_sessions"]).all():
        raise ArithmeticError("Missing trades or invalid signal lag.")
    print(
        f"EXECUTION_CHECK: minimum_cash={daily_results['cash'].min():.8f}, "
        f"{symbols[HIGHER_FRICTION]}_buy_fills={int(daily_results['higher_friction_buy'].sum())}, "
        f"{symbols[HIGHER_FRICTION]}_sell_fills={int(daily_results['higher_friction_sell'].sum())}"
    )
    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        "is": metrics(in_sample, excess),
        "oos": metrics(out_of_sample, excess),
        "full": metrics(daily_results, excess),
        "benchmark": metrics(benchmark, excess),
    }
    for key, label in [("is", "IS"), ("oos", "OOS"), ("full", "FULL"), ("benchmark", "BENCHMARK FULL")]:
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print(f"BENCHMARK IS: {json.dumps(metrics(benchmark.loc[in_sample.index], excess), allow_nan=False)}")
    print(f"BENCHMARK OOS: {json.dumps(metrics(benchmark.loc[out_of_sample.index], excess), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

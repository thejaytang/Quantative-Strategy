"""C203: finite-horizon portfolio allocation with fixed transaction costs.

Paper: Goal-based portfolio selection with fixed transaction costs
Erhan Bayraktar, Bingyan Han, Jingjie Zhang (2025), CC BY-SA 4.0.
https://arxiv.org/abs/2510.21650
https://arxiv.org/html/2510.21650v1

Read-only research references:
https://github.com/matimacazaga/goal_based_wealth_management (no license listed).
https://github.com/costantinontario/Optimal-Rebalancing-Strategy-using-Dynamic-Programming (BSD-3-Clause).
https://github.com/hanbingyan/goaldemo (MIT, related paper's visual demo).
https://pypi.org/project/goal-based-allocation/ (MIT, related model).
Implementation written independently.

Data source: Yahoo Finance (via yfinance), SPY, SHY and BIL daily prices and distributions.
"""

import sys

sys.dont_write_bytecode = True

from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import perf_counter

import numpy as np
import pandas as pd
import yaml


TRADING_DAYS = 252
EPSILON = 1e-12
PRICE_BASIS = "Yahoo split-adjusted OHLC; ex-date distributions credited to pre-open units at close"


# --- DATA FETCH (network) ---
def fetch_market_data(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start_date = pd.Timestamp(start).date().isoformat()
    end_date = pd.Timestamp(end).date().isoformat()
    paths = {}
    for symbol in symbols:
        if not symbol.isascii() or not symbol.isalpha() or not symbol.isupper():
            raise ValueError(f"Expected an uppercase ETF ticker, received {symbol!r}")
        paths[symbol] = cache_dir / f"{symbol}_{start_date}_{end_date}.csv"
    missing = {symbol: path for symbol, path in paths.items() if not path.exists()}
    if missing:
        download_missing(missing, start_date, end_date, cache_dir)
    tables = {}
    fetched_at = {}
    for symbol, path in paths.items():
        with path.open("rb") as cached:
            header = cached.readline().decode("ascii").strip().split("=", maxsplit=1)
            if len(header) != 2 or header[0] != "# fetched_at":
                raise ValueError(f"Missing fetch timestamp in {path}")
            fetched_at[symbol] = datetime.fromisoformat(header[1])
            tables[symbol] = pd.read_csv(cached)
    return tables, fetched_at


def download_missing(paths, start, end, cache_dir):
    import yfinance as yf

    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    with TemporaryDirectory(dir=cache_dir, prefix="yf_") as yf_dir:
        yf.set_tz_cache_location(yf_dir)
        for symbol, path in paths.items():
            table = yf.Ticker(symbol).history(
                start=start, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True, timeout=20,
            )
            if table.empty:
                raise RuntimeError(f"Yahoo returned no daily data for {symbol}")
            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            raw_csv = table.to_csv(lineterminator="\n").encode("utf-8")
            with NamedTemporaryFile(dir=cache_dir, prefix=f"{symbol}_", delete=False) as temp:
                temp.write(f"# fetched_at={timestamp}\n".encode("ascii"))
                temp.write(raw_csv)
            Path(temp.name).replace(path)
# --- END DATA FETCH ---


def prepare_market(raw_tables, symbols):
    columns = {}
    sessions = None
    for symbol in symbols:
        raw = raw_tables[symbol]
        dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str.slice(0, 10)))
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Duplicate or unordered trading dates for {symbol}")
        if sessions is None:
            sessions = dates
        elif not sessions.equals(dates):
            raise ValueError(f"Trading dates for {symbol} differ from {symbols[0]}")
        prices = raw[["Open", "Close"]].to_numpy(dtype=float)
        distributions = raw["Dividends"].to_numpy(dtype=float)
        if "Capital Gains" in raw:
            distributions = distributions + raw["Capital Gains"].to_numpy(dtype=float)
        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError(f"Missing or nonpositive OHLC for {symbol}")
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Invalid distributions for {symbol}")
        columns[symbol] = pd.DataFrame(
            {"open": prices[:, 0], "close": prices[:, 1], "distribution": distributions},
            index=dates,
        )
    return pd.concat(columns, axis=1)


def historical_inputs(market, symbols, settings):
    risky, defensive, cash_proxy = symbols
    close = market.xs("close", level=1, axis=1)
    distribution = market.xs("distribution", level=1, axis=1)
    market_returns = (close + distribution) / close.shift(1) - 1.0
    cash_proxy_returns = market_returns[cash_proxy]
    log_returns = np.log1p(market_returns[[risky, defensive]])
    window = settings["covariance_lookback"]
    variances = log_returns.rolling(window).var() * TRADING_DAYS
    covariance = log_returns[risky].rolling(window).cov(log_returns[defensive]) * TRADING_DAYS
    carry = cash_proxy_returns.rolling(settings["cash_yield_lookback"]).mean() * TRADING_DAYS
    return cash_proxy_returns, np.column_stack((carry, variances, covariance))


def post_trade_value(wealth, equity_value, bond_value, weight, payout, fee, rate):
    """Solve the self-financing target allocation including gross ETF turnover."""
    available = wealth - payout - fee
    invested = equity_value + bond_value
    position_difference = equity_value - bond_value
    weight_difference = 2.0 * weight - 1.0
    # The gross turnover is the maximum of the four signed sums of the two legs.
    upper_bounds = (
        (available - rate * invested) / (1.0 - rate),
        (available + rate * invested) / (1.0 + rate),
        (available + rate * position_difference) / (1.0 + rate * weight_difference),
        (available - rate * position_difference) / (1.0 - rate * weight_difference),
    )
    return np.maximum(np.minimum.reduce(list(np.broadcast_arrays(*upper_bounds))), 0.0)


def net_sale_value(equity_value, bond_value, fee, rate):
    return np.maximum((equity_value + bond_value) * (1.0 - rate) - fee, 0.0)


def grid_brackets(grid, values):
    scaled = np.clip(values * ((len(grid) - 1) / grid[-1]), 0.0, len(grid) - 1)
    low = np.minimum(scaled.astype(np.intp), len(grid) - 2)
    return low, scaled - low


def interpolate_wealth(values, brackets, weight_indices):
    low, fraction = brackets
    return values[low, weight_indices] * (1.0 - fraction) + values[low + 1, weight_indices] * fraction


class GoalPolicy:
    def __init__(self, settings, fee, rate):
        self.settings = settings
        self.fee = fee
        self.rate = rate
        self.wealth_grid = np.linspace(0.0, settings["wealth_grid_max"], settings["wealth_grid_points"])
        self.weight_grid = np.linspace(0.0, 1.0, settings["weight_grid_points"])
        stride = round(settings["target_weight_step"] * (len(self.weight_grid) - 1))
        if (stride < 1 or (len(self.weight_grid) - 1) % stride
                or not np.isclose(settings["target_weight_step"], self.weight_grid[stride])):
            raise ValueError("Target weights must be a regular subset of the state grid, including 0 and 1")
        self.target_indices = np.arange(0, len(self.weight_grid), stride)
        self.targets = self.weight_grid[self.target_indices]
        self.wealth, self.weights = np.meshgrid(self.wealth_grid, self.weight_grid, indexing="ij")
        self.goal_payouts = settings["first_goal"] * np.asarray(settings["funding_fractions"])
        nodes, mass = np.polynomial.hermite.hermgauss(settings["quadrature_nodes"])
        self.shocks = np.sqrt(2.0) * np.array(np.meshgrid(nodes, nodes)).reshape(2, -1).T
        self.probabilities = np.outer(mass, mass).ravel() / np.pi
        self.terminal = settings["final_goal_importance"] * np.maximum(
            settings["final_goal"] - net_sale_value(self.wealth, 0.0, fee, rate), 0.0,
        )
        equity = self.wealth * self.weights
        bonds = self.wealth - equity
        self.regular_trades = self.trade_states(equity, bonds, 0.0, np.array([0.0]))
        self.milestone_trades = self.trade_states(equity, bonds, 0.0, self.goal_payouts)

    def trade_states(self, equity, bonds, cash, proposed_payouts):
        wealth = equity + bonds + cash
        payout = np.minimum(
            proposed_payouts, (cash + net_sale_value(equity, bonds, self.fee, self.rate))[..., None],
        )
        after = post_trade_value(
            wealth[..., None, None], equity[..., None, None], bonds[..., None, None],
            self.targets, payout[..., None], self.fee, self.rate,
        )
        affordable = (wealth[..., None] - payout - self.fee
                      - self.rate * (equity + bonds)[..., None]) >= -EPSILON
        return grid_brackets(self.wealth_grid, after), payout, affordable

    def best_trade(self, continuation, trade_states, is_milestone):
        brackets, payout, affordable = trade_states
        losses = interpolate_wealth(continuation, brackets, self.target_indices)
        if is_milestone:
            penalty = self.settings["first_goal_importance"] * (self.settings["first_goal"] - payout)
            losses = losses + penalty[..., None]
        return np.where(affordable[..., None], losses, np.inf)

    def continuation_at(self, month, market_inputs):
        carry, equity_variance, bond_variance, cross_covariance = market_inputs
        if not np.isfinite(market_inputs).all():
            raise ValueError("Insufficient market history at signal date")
        covariance = np.array([[equity_variance, cross_covariance], [cross_covariance, bond_variance]])
        drift = np.array([carry + self.settings["equity_premium_annual"], carry])
        log_drift = (drift - 0.5 * np.diag(covariance)) / 12.0
        factor = np.linalg.cholesky((covariance + np.eye(2) * EPSILON) / 12.0)
        gross = np.exp(log_drift + self.shocks @ factor.T)
        equity = self.weights[..., None] * gross[:, 0]
        bonds = (1.0 - self.weights[..., None]) * gross[:, 1]
        growth = equity + bonds
        wi, fw = grid_brackets(self.wealth_grid, self.wealth[..., None] * growth)
        ri, fr = grid_brackets(self.weight_grid, equity / growth)
        probabilities = self.probabilities
        weights = [
            (1.0 - fw) * (1.0 - fr) * probabilities, fw * (1.0 - fr) * probabilities,
            (1.0 - fw) * fr * probabilities, fw * fr * probabilities,
        ]
        value = self.terminal
        for step in range(self.settings["final_goal_month"] - 1, month - 1, -1):
            waiting = (
                weights[0] * value[wi, ri] + weights[1] * value[wi + 1, ri]
                + weights[2] * value[wi, ri + 1] + weights[3] * value[wi + 1, ri + 1]
            ).sum(axis=-1)
            if step == month:
                return waiting
            if step == self.settings["first_goal_month"]:
                traded = self.best_trade(waiting, self.milestone_trades, True)
                waiting = waiting + self.settings["first_goal_importance"] * self.settings["first_goal"]
            else:
                traded = self.best_trade(waiting, self.regular_trades, False)
            value = np.minimum(waiting, traded.min(axis=(-1, -2)))
        raise ValueError("Policy month is outside the decision horizon")

    def decide(self, month, market_inputs, equity, bonds, cash):
        wealth = equity + bonds + cash
        if wealth <= EPSILON:
            return None, 0.0
        continuation = self.continuation_at(month, market_inputs)
        is_milestone = month == self.settings["first_goal_month"]
        payouts = self.goal_payouts if is_milestone else np.array([0.0])
        trade_states = self.trade_states(np.float64(equity), np.float64(bonds), cash, payouts)
        losses = self.best_trade(continuation, trade_states, is_milestone)
        payout_index, weight_index = np.unravel_index(np.argmin(losses), losses.shape)
        if month == 0 and np.isfinite(losses[payout_index, weight_index]):
            return float(self.targets[weight_index]), float(trade_states[1][payout_index])

        # The grid treats residual distribution cash as part of the defensive sleeve.
        cash_payout = min(cash, self.settings["first_goal"]) if is_milestone else 0.0
        after = wealth - cash_payout
        weight = equity / after if after > 0.0 else 0.0
        weight_index_low, fraction = grid_brackets(self.weight_grid, weight)
        bracket = grid_brackets(self.wealth_grid, after)
        wait = (
            (1.0 - fraction) * interpolate_wealth(continuation, bracket, weight_index_low)
            + fraction * interpolate_wealth(continuation, bracket, weight_index_low + 1)
        )
        if is_milestone:
            wait += self.settings["first_goal_importance"] * (self.settings["first_goal"] - cash_payout)
        if losses[payout_index, weight_index] + EPSILON < wait:
            return float(self.targets[weight_index]), float(trade_states[1][payout_index])
        return None, cash_payout


def execute_rebalance(marked, cash, weight, requested_payout, fee, rate):
    """Apply a close decision using current open marks and available sale proceeds."""
    wealth = float(marked.sum() + cash)
    if weight is None:
        payout = min(requested_payout, cash)
        return marked, cash - payout, payout, 0.0, 0
    if wealth <= EPSILON or wealth < fee + rate * marked.sum():
        return marked, cash, 0.0, 0.0, 0
    payout = min(requested_payout, cash + net_sale_value(*marked, fee, rate))
    if payout <= EPSILON and cash <= EPSILON and abs(weight * wealth - marked[0]) <= EPSILON:
        return marked, cash, 0.0, 0.0, 0
    remaining = post_trade_value(wealth, *marked, weight, payout, fee, rate)
    desired = np.array([weight, 1.0 - weight]) * remaining
    volume = float(np.abs(desired - marked).sum())
    residual = wealth - payout - fee - rate * volume - desired.sum()
    if abs(residual) > EPSILON:
        raise ArithmeticError(f"Rebalance is not self-financing: {residual}")
    return desired, 0.0, float(payout), volume, int(np.count_nonzero(np.abs(desired - marked) > EPSILON))


def simulate(market, symbols, config, end, benchmark=False):
    settings = config["model"]
    execution = config["execution"]
    fee = execution["fixed_fee_usd"] / execution["starting_capital_usd"]
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    lag = execution["signal_lag_sessions"]
    if not 1 <= lag <= 5 or not 0.0 < fee < 1.0 or not 0.0 <= rate < 0.1:
        raise ValueError("Unsupported execution parameters")
    if not 0 < settings["first_goal_month"] < settings["final_goal_month"]:
        raise ValueError("Goal deadlines must be strictly increasing")
    policy = None if benchmark else GoalPolicy(settings, fee, rate)
    proxy, inputs = historical_inputs(market, symbols, settings)
    open_prices = market.xs("open", level=1, axis=1)[symbols[:2]].to_numpy()
    close_prices = market.xs("close", level=1, axis=1)[symbols[:2]].to_numpy()
    distributions = market.xs("distribution", level=1, axis=1)[symbols[:2]].to_numpy()
    dates = market.index
    months = dates.to_period("M")
    month_starts = pd.Series(np.arange(len(dates))[~months.duplicated()], index=months.unique())
    start = pd.Timestamp(config["dates"]["start"])
    end = pd.Timestamp(end)
    horizon = settings["final_goal_month"]
    if start >= end or (end.to_period("M").ordinal - start.to_period("M").ordinal) % horizon:
        raise ValueError("The backtest requires an integer number of goal cycles")
    anchors = pd.period_range(start, end, freq="M")[::horizon]
    if dates[month_starts.loc[anchors[0]]] != start or dates[month_starts.loc[anchors[-1]]] != end:
        raise ValueError("Start and end must be the first session of their month")

    records = []
    goals = []
    for anchor in anchors[:-1]:
        opening_days = month_starts.loc[pd.period_range(anchor, periods=horizon + 1)].to_numpy(copy=True)
        start_day, final_day = int(opening_days[0]), int(opening_days[-1])
        opening_days[0] += lag  # Capital arrives at the first session's close.
        decisions = {day - lag: (month, day) for month, day in enumerate(opening_days[:-1])}
        if any(opening_days[month - 1] > day for day, (month, _) in decisions.items() if month):
            raise ValueError("A decision falls before the previous rebalance")
        positions = np.zeros(2)
        cash, prior_value, first_payout = 1.0, 1.0, 0.0
        pending = None
        for day in range(start_day, final_day + 1):
            payout = volume = 0.0
            trades = 0
            opening_value = prior_value
            if day > start_day:
                units_at_prior_close = positions
                marked = positions * open_prices[day]
                opening_value = float(marked.sum() + cash)
                if day == final_day:
                    sale = net_sale_value(*marked, fee, rate)
                    if sale > 0.0:
                        cash += sale
                        volume = float(marked.sum())
                        trades = int(np.count_nonzero(marked > EPSILON))
                    positions = np.zeros(2)
                elif pending is not None and day == pending[0]:
                    _, month, weight, requested_payout = pending
                    values, cash, payout, volume, trades = execute_rebalance(
                        marked, cash, weight, requested_payout, fee, rate,
                    )
                    positions = values / open_prices[day]
                    if month == settings["first_goal_month"]:
                        first_payout = payout
                    pending = None
                # Only units carried into the ex-date receive the distribution.
                cash += float(units_at_prior_close @ distributions[day])

            close_values = positions * close_prices[day]
            close_value = float(close_values.sum() + cash)
            if day > start_day:
                daily_return = 0.0
                if prior_value > 0.0 and opening_value > payout:
                    daily_return = opening_value / prior_value * close_value / (opening_value - payout) - 1.0
                turnover = volume / opening_value if opening_value > 0.0 else 0.0
                records.append((dates[day], daily_return, proxy.iloc[day], turnover, trades))
            if day in decisions:
                month, fill_day = decisions[day]
                if benchmark:
                    weight = config["benchmark_equity_weight"]
                    request = settings["first_goal"] if month == settings["first_goal_month"] else 0.0
                else:
                    weight, request = policy.decide(month, inputs[day], *close_values, cash)
                pending = (fill_day, month, weight, request)
            prior_value = close_value
        first_shortfall = max(settings["first_goal"] - first_payout, 0.0)
        final_shortfall = max(settings["final_goal"] - cash, 0.0)
        weighted = settings["first_goal_importance"] * first_shortfall + settings["final_goal_importance"] * final_shortfall
        goals.append((dates[final_day], weighted, first_shortfall <= EPSILON and final_shortfall <= EPSILON))

    daily = pd.DataFrame(records, columns=["date", "return", "proxy", "turnover", "trades"]).set_index("date")
    goal_results = pd.DataFrame(goals, columns=["date", "weighted_shortfall", "both_funded"]).set_index("date")
    return daily, goal_results


def metrics(daily):
    if daily.empty:
        raise ValueError("Empty performance period")
    returns = daily["return"].to_numpy()
    excess = returns - daily["proxy"].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / TRADING_DAYS
    scale = np.sqrt(TRADING_DAYS)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * scale),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 0.0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_volatility) if excess_volatility > 0.0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def show_goals(label, results):
    print(f"{label} GOALS: " + json.dumps({
        "completed_cycles": len(results),
        "both_funded": int(results["both_funded"].sum()),
        "mean_weighted_shortfall": float(results["weighted_shortfall"].mean()),
    }, allow_nan=False))


def robustness_cases(config):
    stress = config["robustness"]
    settings = config["model"]
    execution = config["execution"]
    yield "default", config
    for scale in stress["goal_scale"]:
        yield f"goal_scale_{scale:g}", {**config, "model": {
            **settings, "first_goal": settings["first_goal"] * scale, "final_goal": settings["final_goal"] * scale,
        }}
    for fee in stress["fixed_fee_usd"]:
        yield f"fixed_fee_usd_{fee:g}", {**config, "execution": {**execution, "fixed_fee_usd": fee}}
    multiple = stress["cost_multiplier"]
    yield f"costs_{multiple:g}x", {**config, "execution": {
        **execution, **{key: execution[key] * multiple for key in ("fixed_fee_usd", "cost_bps", "slippage_bps")},
    }}


def main():
    started = perf_counter()
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    universe = config["universe"]
    symbols = [universe[key] for key in ("risky", "defensive", "risk_free_proxy")]
    dates = config["dates"]
    if not pd.Timestamp(dates["start"]) < pd.Timestamp(dates["is_end"]) < pd.Timestamp(dates["end"]):
        raise ValueError("Dates must define distinct IS and OOS periods")
    if not 0.0 <= config["benchmark_equity_weight"] <= 1.0:
        raise ValueError("Benchmark equity weight must be in [0, 1]")
    raw, fetched_at = fetch_market_data(symbols, dates["warmup_start"], dates["end"])
    market = prepare_market(raw, symbols)
    print(f"DATA_FETCHED_AT: {max(fetched_at.values()).isoformat()}")
    print("DATA_FETCH_TIMES: " + json.dumps({symbol: value.isoformat() for symbol, value in fetched_at.items()}))
    print(f"PRICE_ADJUSTMENT: {PRICE_BASIS}")

    # Sensitivity sees IS rows only. The official rule always comes from config.yaml.
    split = dates["is_end"]
    is_market = market.loc[:split]
    tried = 0
    print("ROBUSTNESS (IS only)")
    for label, trial in robustness_cases(config):
        trial_daily, trial_goals = simulate(is_market, symbols, trial, split)
        summary = metrics(trial_daily)
        if label == "default":
            default_is = trial_daily
        print(f"{label}: " + json.dumps(summary, allow_nan=False))
        show_goals(label, trial_goals)
        tried += 1

    daily, goals = simulate(market, symbols, config, dates["end"])
    if not daily.loc[:split].equals(default_is):
        raise AssertionError("Appending OOS data changed the IS backtest")
    comparison, comparison_goals = simulate(market, symbols, config, dates["end"], benchmark=True)
    if not daily.index.equals(comparison.index):
        raise AssertionError("Benchmark dates differ from strategy dates")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": dates["start"], "is_end": split, "end": dates["end"]},
    }
    periods = {
        "is": daily.index <= pd.Timestamp(split),
        "oos": daily.index > pd.Timestamp(split),
        "full": np.ones(len(daily), dtype=bool),
    }
    for label, mask in periods.items():
        result[label] = metrics(daily.loc[mask])
        benchmark_metrics = metrics(comparison.loc[mask])
        if label == "full":
            result["benchmark"] = benchmark_metrics
        print(f"{label.upper()}: " + json.dumps(result[label], allow_nan=False))
        print(f"BENCHMARK {label.upper()}: " + json.dumps(benchmark_metrics, allow_nan=False))
        first, last = daily.index[mask][[0, -1]]
        show_goals(label.upper(), goals.loc[first:last])
        show_goals(f"BENCHMARK {label.upper()}", comparison_goals.loc[first:last])
    if not all(result[label]["n_trades"] > 0 for label in ("is", "oos", "full")):
        raise AssertionError("The official backtest needs actual ETF fills")
    print("LOOK_AHEAD_CHECK: prior-close decisions; open-only sizing; daily market data only; "
          "split-adjusted quotes and ex-date cash at close; IS prefix replay matches")
    print(f"PARAM_COMBOS_TRIED: {tried}")
    print(f"RUNTIME_SECONDS: {perf_counter() - started:.2f}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

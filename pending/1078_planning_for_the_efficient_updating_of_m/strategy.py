"""Monthly ETF momentum with a multi-session, cash-constrained trade plan.

Paper: Planning for the Efficient Updating of Mutual Fund Portfolios,
Tomás de la Rosa (2023), https://arxiv.org/abs/2311.16204
Full text: https://arxiv.org/html/2311.16204
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Open-source design references (ideas only, independent implementation):
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py (GPL-3.0-or-later)
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/multiperiod_tcost.py (GPL-3.0-or-later)
https://pypi.org/project/cvxportfolio/ (GPL-3.0-or-later, package discovery)
https://pypi.org/project/simpleai/ (MIT, paper dependency reviewed for context)

Data source: https://finance.yahoo.com/ via yfinance, daily ETF prices and distributions.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import linprog
import yaml


TRADING_DAYS = 252
MIN_TRADE_FRACTION = 1e-9


@dataclass(frozen=True)
class Settings:
    momentum_sessions: int
    selection_count: int
    planning_sessions: int
    daily_gross_limit: float
    turnover_penalty_bps: float
    signal_lag_sessions: int
    sale_release_sessions: int
    distribution_release_sessions: int
    commission_bps: float
    slippage_bps: float

    def __post_init__(self):
        counts = (self.momentum_sessions, self.selection_count, self.planning_sessions,
                  self.signal_lag_sessions, self.sale_release_sessions,
                  self.distribution_release_sessions)
        if any(type(value) is not int or value < 1 for value in counts):
            raise ValueError("Lookback, selection, planning and lag settings must be positive integers")
        if not 0 < self.daily_gross_limit <= 2:
            raise ValueError("daily_gross_limit must be in (0, 2]")
        fees = (self.commission_bps, self.slippage_bps, self.turnover_penalty_bps)
        if any(not np.isfinite(value) or value < 0 for value in fees) or self.friction >= 1:
            raise ValueError("Fees and penalties must be nonnegative and execution friction below 100%")

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    path = cache_dir / f"yahoo_actions_{'-'.join(tickers)}_{start.date()}_{end.date()}.csv"
    if not path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", ignore_tz=True, auto_adjust=False, actions=True,
                repair=False, keepna=True, progress=False, threads=True, timeout=12,
            )
        required = pd.MultiIndex.from_product([["Open", "Close", "Dividends", "Stock Splits"], tickers])
        if raw is None or raw.empty or not required.isin(raw.columns).all():
            raise RuntimeError("Yahoo Finance did not return all requested ticker fields")
        if not start <= raw.index[0] <= start + pd.Timedelta(days=7) or not (
            end - pd.Timedelta(days=7) <= raw.index[-1] <= end
        ) or raw[required].isna().any().any():
            raise RuntimeError("Yahoo Finance returned an incomplete daily panel")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a table. Cache its full, unmodified CSV serialization.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, mode="wb", delete=False) as output:
            pending_path = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                output.write(csv_bytes)
                output.close()
                pending_path.replace(path)
            finally:
                pending_path.unlink(missing_ok=True)

    with path.open("rb") as source:
        header = source.readline().decode("utf-8").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError("Cached Yahoo Finance CSV lacks fetch metadata")
        fetched_at = header.removeprefix("# fetched_at=")
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError("Cache timestamp is missing its timezone")
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])

    def close_return_factors(self):
        return (self.closes + self.distributions).div(self.closes.shift(1))


def prepare_market(raw, tickers):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.hasnans or (
        not raw.index.is_unique or not raw.index.is_monotonic_increasing
    ):
        raise ValueError("Expected increasing, unique Yahoo Finance session dates")
    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    distributions = raw["Dividends"].loc[:, tickers]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers, fill_value=0)
    prices = (opens.to_numpy(), closes.to_numpy())
    if any(not np.isfinite(panel).all() or (panel <= 0).any() for panel in prices):
        raise ValueError("Missing or nonpositive opening or closing prices")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions.to_numpy() < 0).any():
        raise ValueError("Missing or negative ETF distributions")
    return Market(opens, closes, distributions)


def monthly_targets(market, assets, settings):
    total_return = market.close_return_factors().loc[:, assets].fillna(1).cumprod()
    scores = total_return.div(total_return.shift(settings.momentum_sessions)) - 1
    months = scores.index.to_period("M")
    first_session = np.r_[False, months[1:] != months[:-1]]
    signals = {}
    for session in np.flatnonzero(first_session & scores.notna().all(axis=1).to_numpy()):
        ranked = np.argsort(-scores.iloc[session].to_numpy(), kind="stable")
        target = np.zeros(len(assets))
        target[ranked[:settings.selection_count]] = 1 / settings.selection_count
        signals[session] = target
    return signals


def plan_next_open(close_prices, units, settled_cash, proceeds, next_session, target, horizon, settings):
    """Solve a flat-price forward plan and return just the first step in ETF units."""
    position_value = close_prices * units
    portfolio_value = position_value.sum() + settled_cash + sum(proceeds.values())
    position_weights = position_value / portfolio_value
    n_assets = len(target)
    asset_var_count = 4 * horizon * n_assets
    # Each basis row is the coefficient vector for one normalized LP variable.
    basis = np.eye(asset_var_count + 2 * horizon)
    buy, sell, position, gap = basis[:asset_var_count].reshape(4, horizon, n_assets, -1)
    cash, value = basis[asset_var_count:].reshape(2, horizon, -1)
    gross = (buy + sell).sum(axis=1)
    friction = settings.friction
    objective = (friction + settings.turnover_penalty_bps / 10_000) * gross.sum(axis=0)
    objective += gap.sum(axis=(0, 1)) / horizon + gap[-1].sum(axis=0)

    equalities, equality_limits, inequalities, inequality_limits = [], [], [], []
    for step in range(horizon):
        previous_position = position[step - 1] if step else 0
        opening_position = np.zeros(n_assets) if step else position_weights
        equalities.extend(position[step] - previous_position - buy[step] + sell[step])
        equality_limits.extend(opening_position)

        previous_value = value[step - 1] if step else 0
        equalities.append(value[step] - previous_value + friction * gross[step])
        equality_limits.append(0 if step else 1)

        previous_cash = cash[step - 1] if step else 0
        # New sales increase spendable cash only on their release date.
        released_step = step - settings.sale_release_sessions
        released_sales = (1 - friction) * sell[released_step].sum(axis=0) if released_step >= 0 else 0
        equalities.append(cash[step] - previous_cash + (1 + friction) * buy[step].sum(axis=0)
                          - released_sales)
        released_amount = proceeds.get(next_session + step, 0.0)
        equality_limits.append((released_amount + (settled_cash if step == 0 else 0)) / portfolio_value)

        target_position = target[:, None] * value[step]
        inequalities.extend(position[step] - target_position - gap[step])
        inequalities.extend(target_position - position[step] - gap[step])
        inequality_limits.extend(np.zeros(2 * n_assets))
        inequalities.extend(sell[step] - previous_position)
        inequality_limits.extend(opening_position)
        inequalities.append(gross[step])
        inequality_limits.append(settings.daily_gross_limit)

    solution = linprog(objective, A_eq=equalities, b_eq=equality_limits,
                       A_ub=inequalities, b_ub=inequality_limits, bounds=(0, None),
                       method="highs-ds", options={"time_limit": 2.0})
    if not solution.success:
        raise RuntimeError(f"Trade planning failed for session {next_session}: {solution.message}")

    buy_weights = buy[0] @ solution.x
    sell_weights = sell[0] @ solution.x
    buy_weights[buy_weights < MIN_TRADE_FRACTION] = 0
    sell_weights[sell_weights < MIN_TRADE_FRACTION] = 0
    return buy_weights * portfolio_value / close_prices, sell_weights * portfolio_value / close_prices


def simulate(market, assets, start, settings):
    open_panel = market.opens.loc[:, assets].to_numpy()
    close_panel = market.closes.loc[:, assets].to_numpy()
    distribution_panel = market.distributions.loc[:, assets].to_numpy()
    dates = market.opens.index
    start_session = dates.searchsorted(start)
    signals = monthly_targets(market, assets, settings)
    friction = settings.friction
    units = np.zeros(len(assets))
    settled_cash = previous_value = 1.0
    proceeds = {}
    activations = {}
    active_target, plan, final_fill = None, None, -1
    daily_results = []

    for session in range(start_session, len(dates)):
        open_prices = open_panel[session]
        previous_units = units.copy()
        settled_cash += proceeds.pop(session, 0.0)
        gross, n_trades = 0.0, 0
        if plan is not None:
            proposed_buys, proposed_sales = plan
            open_value = (units * open_prices).sum() + settled_cash + sum(proceeds.values())
            limit = settings.daily_gross_limit * open_value
            sales = np.minimum(proposed_sales, units)
            proposed_gross = ((sales + proposed_buys) * open_prices).sum()
            cap_scale = min(1.0, limit / proposed_gross) if proposed_gross else 1.0
            sales *= cap_scale
            sale_value = sales @ open_prices
            sale_release = session + settings.sale_release_sessions
            if sale_value > 0:
                proceeds[sale_release] = proceeds.get(sale_release, 0.0) + sale_value * (1 - friction)

            buys = proposed_buys * cap_scale
            proposed_buy_cost = (buys @ open_prices) * (1 + friction)
            if proposed_buy_cost > settled_cash:
                buys *= settled_cash / proposed_buy_cost
            buy_value = buys @ open_prices
            settled_cash -= buy_value * (1 + friction)
            if settled_cash < -1e-12 * open_value:
                raise RuntimeError(f"Buy fills exceeded settled cash on {dates[session].date()}")
            settled_cash = max(0.0, settled_cash)
            units += buys - sales
            gross = sale_value + buy_value
            n_trades = int(np.count_nonzero(sales) + np.count_nonzero(buys))

        # Ex-date distributions belong to units carried into the session.
        distribution = previous_units @ distribution_panel[session]
        if distribution > 0:
            distribution_release = session + settings.distribution_release_sessions
            proceeds[distribution_release] = proceeds.get(distribution_release, 0.0) + distribution
        close_prices = close_panel[session]
        portfolio_value = units @ close_prices + settled_cash + sum(proceeds.values())
        daily_results.append((portfolio_value / previous_value - 1, gross / previous_value, n_trades,
                              gross * friction / previous_value))
        previous_value = portfolio_value

        if session in signals:
            activations[session + settings.signal_lag_sessions] = signals[session]
        next_session = session + 1
        if next_session in activations:
            active_target = activations.pop(next_session)
            final_fill = next_session + settings.planning_sessions - 1
        plan = None
        if next_session <= final_fill and next_session < len(dates):
            plan = plan_next_open(close_prices, units, settled_cash, proceeds, next_session,
                                  active_target, final_fill - session, settings)

    return pd.DataFrame(daily_results, index=dates[start_session:],
                        columns=["return", "turnover", "n_trades", "friction"])


def buy_and_hold(market, asset, start, first_fill, settings):
    dates = market.opens.index[market.opens.index >= start]
    closes = market.closes.loc[dates, asset]
    position_value = pd.Series(1.0, index=dates)
    open_price = market.opens.at[first_fill, asset]
    units = 1 / (open_price * (1 + settings.friction))
    held = dates > first_fill
    distributions = market.distributions.loc[dates, asset].where(held, 0).cumsum()
    position_value.loc[first_fill:] = ((closes + distributions) * units).loc[first_fill:]
    daily_results = pd.DataFrame({"return": position_value.div(position_value.shift(fill_value=1)) - 1,
                                  "turnover": 0.0, "n_trades": 0}, index=dates)
    daily_results.loc[first_fill, ["turnover", "n_trades"]] = (units * open_price, 1)
    return daily_results


def performance(daily_results, risk_free):
    returns = daily_results["return"]
    risk_free = risk_free.loc[returns.index]
    excess = returns - risk_free
    wealth = (1 + returns).cumprod()
    deviation = returns.std(ddof=1)
    excess_deviation = excess.std(ddof=1)
    return {
        "cagr": float(wealth.iloc[-1] ** (TRADING_DAYS / len(wealth)) - 1),
        "ann_vol": float(deviation * np.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() / deviation * np.sqrt(TRADING_DAYS)) if deviation > 0 else 0.0,
        "sharpe_excess": float(excess.mean() / excess_deviation * np.sqrt(TRADING_DAYS))
        if excess_deviation > 0 else 0.0,
        "max_drawdown": float((wealth / wealth.cummax().clip(lower=1) - 1).min()),
        "total_return": float(wealth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * TRADING_DAYS / len(wealth)),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    assets = config["universe"]["assets"]
    benchmark = config["universe"]["benchmark"]
    risk_free_proxy = config["universe"]["risk_free_proxy"]
    tickers = list(dict.fromkeys([*assets, benchmark, risk_free_proxy]))
    if not assets or len(assets) != len(set(assets)) or any(not re.fullmatch(r"[A-Z]{1,6}", ticker)
                                                           for ticker in tickers):
        raise ValueError("Configure distinct US ETF symbols for the asset universe")
    warmup, start, is_end, end = (pd.Timestamp(config["dates"][name])
                                   for name in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start < is_end < end:
        raise ValueError("Expected warmup_start < start < is_end < end")
    settings = Settings(**config["model"], **config["execution"])
    variants = [(case["label"], replace(settings, **{key: value for key, value in case.items()
                                                    if key != "label"}))
                for case in config["robustness"]]
    distinct = {settings, *(variant for _, variant in variants)}
    if len(distinct) != 1 + len(variants) or any(variant.selection_count > len(assets) for variant in distinct):
        raise ValueError("Each parameter combination must be distinct and select at most the universe size")

    raw, fetched_at = fetch_data(tickers, warmup, end)
    market = prepare_market(raw.loc[warmup:end], tickers)
    is_market = market.through(is_end)
    earlier_sessions = is_market.closes.index.searchsorted(start)
    if earlier_sessions < max(variant.momentum_sessions for variant in distinct):
        raise ValueError("Insufficient data for the configured momentum lookbacks")
    is_risk_free = is_market.close_return_factors()[risk_free_proxy] - 1
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); "
          "causal ex-date distributions form close total returns; fills use Open")

    print("ROBUSTNESS (IS only, fixed default and predeclared alternatives)")
    for label, variant in variants:
        daily_is = simulate(is_market, assets, start, variant)
        summary = performance(daily_is, is_risk_free)
        summary["friction_sum"] = float(daily_is["friction"].sum())
        print(f"ROBUSTNESS {label}: {json.dumps(summary, allow_nan=False)}")

    daily_results = simulate(market, assets, start, settings)
    first_fill_candidates = daily_results.index[daily_results["n_trades"] > 0]
    if first_fill_candidates.empty or daily_results.loc[:is_end, "n_trades"].sum() == 0 or (
        daily_results.loc[daily_results.index > is_end, "n_trades"].sum() == 0
    ):
        raise RuntimeError("Official backtest must have fills in both IS and OOS")
    first_fill = first_fill_candidates[0]
    benchmark_results = buy_and_hold(market, benchmark, start, first_fill, settings)
    risk_free = market.close_return_factors()[risk_free_proxy] - 1
    periods = {
        "is": performance(daily_results.loc[:is_end], risk_free),
        "oos": performance(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": performance(daily_results, risk_free),
        "benchmark": performance(benchmark_results, risk_free),
    }
    for period, summary in periods.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
    print(f"DEFAULT_IS_FRICTION_SUM: {daily_results.loc[:is_end, 'friction'].sum():.10f}")
    print(f"PARAM_COMBOS_TRIED: {len(distinct)}")
    report = {"strategy": config["strategy"],
              "data_range": [daily_results.index[0].date().isoformat(),
                             daily_results.index[-1].date().isoformat()], **periods}
    print("RESULTS_JSON: " + json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()

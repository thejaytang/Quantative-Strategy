"""Monthly state-dependent exponential-utility allocation across public ETFs.

Paper: On consistency of optimal portfolio choice for state-dependent exponential utilities,
Edoardo Berton, Marzia De Donno, Marco Maggis (2025 preprint).
https://arxiv.org/abs/2501.01748
https://arxiv.org/html/2501.01748v1
https://arxiv.org/html/2501.01748v2
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Research references, independently implemented:
Luxenberg and Boyd, exponential utility with Gaussian mixtures (no repository license found).
https://github.com/cvxgrp/exp_util_gm_portfolio_opt
PyPortfolioOpt, constrained quadratic utility (MIT).
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
kkg98, volatility-managed portfolio replication (no repository license found).
https://github.com/kkg98/volatility-managed-portfolios/blob/main/volatility_managed_portfolios.R

Data source: Yahoo Finance daily ETF prices and distributions, via yfinance (Apache-2.0).
https://finance.yahoo.com/
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
https://help.yahoo.com/kb/SLN28256.html
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from scipy.special import logsumexp
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_table(yahoo, symbol, start, end, path):
    raw = yahoo.Ticker(symbol).history(
        start=start.date().isoformat(),
        end=(end + pd.Timedelta(days=1)).date().isoformat(),
        interval="1d",
        auto_adjust=False,
        actions=True,
        repair=False,
        keepna=True,
        timeout=15,
    )
    if raw.empty:
        raise RuntimeError(f"Yahoo Finance returned no daily data for {symbol}")
    dates = raw.index.tz_localize(None).normalize()
    if dates[0] > start + pd.Timedelta(days=7) or dates[-1] < end - pd.Timedelta(days=7):
        raise RuntimeError(f"Yahoo Finance returned a truncated table for {symbol}")

    # yfinance exposes a DataFrame. Preserve its complete, untouched CSV bytes.
    fetched_at = datetime.now(timezone.utc).isoformat()
    csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, delete=False) as destination:
        temporary_path = Path(destination.name)
        try:
            destination.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            destination.write(csv_bytes)
            destination.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def load_table(path):
    with path.open("rb") as source:
        header = source.readline().decode("ascii").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Fetch timestamp must have a timezone in {path}")
        raw = pd.read_csv(source, index_col="Date")
    return raw, fetched_at


def fetch_market_data(symbols, start, end):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {
        symbol: cache / f"yahoo_{symbol}_{start.date()}_{end.date()}_daily.csv"
        for symbol in symbols
    }
    missing = [symbol for symbol, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yahoo

        with TemporaryDirectory(dir=cache, prefix=".yfinance-") as connection_cache:
            yahoo.set_tz_cache_location(connection_cache)
            for symbol in missing:
                download_table(yahoo, symbol, start, end, paths[symbol])

    tables = {}
    timestamps = []
    for symbol, path in paths.items():
        tables[symbol], fetched_at = load_table(path)
        timestamps.append(fetched_at)
    return tables, max(timestamps)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Parameters:
    volatility_sessions: int
    scenario_count: int
    horizon_sessions: int
    excess_mean_retention: float
    reference_volatility: float
    base_risk_aversion: float
    min_risk_aversion: float
    max_risk_aversion: float
    state_dependence: bool
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.volatility_sessions < 2 or self.scenario_count < 2 or self.horizon_sessions < 1:
            raise ValueError("Invalid rolling window or scenario horizon")
        if not 0 <= self.excess_mean_retention <= 1 or not self.reference_volatility > 0:
            raise ValueError("Invalid excess-return retention or reference volatility")
        if not 0 < self.min_risk_aversion <= self.base_risk_aversion <= self.max_risk_aversion:
            raise ValueError("Invalid risk-aversion bounds")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Invalid trading costs or slippage")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])

    def gross_returns(self):
        return (self.closes + self.distributions) / self.closes.shift(1)


def prepare_market(tables, symbols, start, end):
    opens, closes, distributions = {}, {}, {}
    calendar = None
    for symbol in symbols:
        raw = tables[symbol].copy()
        # Keep exchange-local dates when the CSV includes changing UTC offsets.
        raw.index = pd.DatetimeIndex(pd.to_datetime(raw.index.astype(str).str[:10]))
        if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
            raise ValueError(f"Unordered or duplicate dates for {symbol}")
        raw = raw.loc[start:end]
        if raw.empty:
            raise ValueError(f"No rows inside the configured date range for {symbol}")
        if calendar is not None and not raw.index.equals(calendar):
            raise ValueError(f"Inconsistent session dates for {symbol}")
        calendar = raw.index
        prices = raw[["Open", "Close"]].to_numpy(dtype=float)
        if not np.isfinite(prices).all() or np.any(prices <= 0):
            raise ValueError(f"Invalid daily opens or closes for {symbol}")
        payout = raw["Dividends"] + raw.get("Capital Gains", 0.0)
        if not np.isfinite(payout).all() or (payout < 0).any():
            raise ValueError(f"Invalid cash distributions for {symbol}")
        # Yahoo prices and payouts already share a split-adjusted basis.
        opens[symbol], closes[symbol], distributions[symbol] = raw["Open"], raw["Close"], payout
    return Market(pd.DataFrame(opens), pd.DataFrame(closes), pd.DataFrame(distributions))


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    first = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    signals = first[(dates[first] >= start) & (first + lag < len(dates))]
    return pd.Series(dates[signals], index=dates[signals + lag], name="signal_date")


def utility_weights(scenarios, risk_aversion):
    """Minimize negative certainty equivalent over a fully invested long-only simplex."""
    asset_count = scenarios.shape[1]

    def objective(weights):
        scaled_losses = -risk_aversion * (scenarios @ weights)
        log_total = logsumexp(scaled_losses)
        loss_weights = np.exp(scaled_losses - log_total)
        value = (log_total - np.log(len(scenarios))) / risk_aversion
        gradient = -(loss_weights @ scenarios)
        return value, gradient

    result = minimize(
        objective,
        np.full(asset_count, 1 / asset_count),
        jac=True,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * asset_count,
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones(asset_count),
        },
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Utility optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, 1.0)
    return weights / weights.sum()


def strategy_targets(market, schedule, params):
    gross = market.gross_returns()
    # The first and last columns are the equity ETF and the short-bill ETF.
    equity_volatility = (gross.iloc[:, 0] - 1.0).rolling(params.volatility_sessions).std()
    equity_volatility *= np.sqrt(SESSIONS_PER_YEAR)
    monthly_gross = gross.rolling(params.horizon_sessions).agg(np.prod)
    discounted = monthly_gross.div(monthly_gross.iloc[:, -1], axis=0) - 1.0

    targets = []
    for signal_date in schedule:
        scenarios = discounted.loc[:signal_date].tail(params.scenario_count).to_numpy()
        volatility = equity_volatility.loc[signal_date]
        if len(scenarios) != params.scenario_count or not np.isfinite(scenarios).all():
            raise ValueError(f"Insufficient complete scenario history at {signal_date.date()}")
        if not np.isfinite(volatility):
            raise ValueError(f"Insufficient volatility history at {signal_date.date()}")
        # Keep joint tail observations and shrink the excess mean toward zero.
        centered = scenarios - (1.0 - params.excess_mean_retention) * scenarios.mean(axis=0)
        risk_aversion = params.base_risk_aversion
        if params.state_dependence:
            risk_aversion *= volatility / params.reference_volatility
        risk_aversion = np.clip(risk_aversion, params.min_risk_aversion, params.max_risk_aversion)
        targets.append(utility_weights(centered, risk_aversion))
    return pd.DataFrame(targets, index=schedule.index, columns=market.opens.columns, dtype=float)


def rebalance(positions, cash, open_prices, weights, friction):
    current_values = positions * open_prices
    opening_value = current_values.sum() + cash

    def required_value(invested_value):
        traded = np.abs(weights * invested_value - current_values).sum()
        return invested_value + friction * traded - opening_value

    # Solve the self-financing target at the opening mark, including both frictions.
    invested_value = brentq(required_value, 0.0, opening_value, xtol=1e-14)
    target_values = invested_value * weights
    traded_values = np.abs(target_values - current_values)
    cash = opening_value - target_values.sum() - friction * traded_values.sum()
    if cash < -1e-10 * opening_value:
        raise RuntimeError("Opening rebalance exceeded available cash")
    trades = np.count_nonzero(traded_values > 1e-10 * opening_value)
    return target_values / open_prices, max(0.0, cash), traded_values.sum() / opening_value, trades


def simulate(market, targets, start, friction):
    opens = market.opens.loc[start:]
    closes = market.closes.loc[start:].to_numpy()
    distributions = market.distributions.loc[start:].to_numpy()
    targets_by_date = dict(zip(targets.index, targets.to_numpy(), strict=True))
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row, (date, open_prices) in enumerate(zip(opens.index, opens.to_numpy(), strict=True)):
        payment = float(positions @ distributions[row])  # Prior close's positions earn it.
        turnover = trades = 0
        if date in targets_by_date:
            positions, cash, turnover, trades = rebalance(
                positions, cash, open_prices, targets_by_date[date], friction
            )
        cash += payment  # Credit at close, after opening trades have been sized and filled.
        value = float(positions @ closes[row]) + cash
        if cash < 0.0 or value <= 0.0:
            raise RuntimeError(f"Invalid cash or value on {date.date()}")
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

    results = pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "trades"])
    results["cash_proxy_return"] = market.gross_returns().iloc[:, -1].reindex(opens.index) - 1.0
    return results


def metrics(daily_results):
    returns = daily_results["return"]
    excess = returns - daily_results["cash_proxy_return"]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions with complete returns")
    years = len(returns) / SESSIONS_PER_YEAR
    growth = (1.0 + returns).cumprod()
    drawdown = growth / growth.cummax().clip(lower=1.0) - 1.0
    ann_factor = np.sqrt(SESSIONS_PER_YEAR)
    daily_vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(growth.iloc[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(daily_vol * ann_factor),
        "sharpe": float(returns.mean() / daily_vol * ann_factor) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * ann_factor) if excess_vol > 0 else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def print_json(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    symbols = tuple(config["universe"][role] for role in ("equity", "bond", "defensive"))
    if len(set(symbols)) != 3 or any(not re.fullmatch(r"[A-Z][A-Z0-9.]{0,9}", s) for s in symbols):
        raise ValueError("Expected three distinct Yahoo Finance ETF symbols")
    data_start, start, split, end = (
        pd.Timestamp(config[key])
        for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < split < end:
        raise ValueError("Invalid backtest date order")
    lag = config["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution lag must be a positive integer in sessions")
    equity_weight = config["benchmark_equity_weight"]
    if not 0 <= equity_weight <= 1:
        raise ValueError("Benchmark equity weight must lie in [0, 1]")
    params = Parameters(**config["parameters"])
    variants = {name: replace(params, **changes) for name, changes in config["robustness"].items()}
    trial_count = len({params, *variants.values()})

    tables, fetched_at = fetch_market_data(symbols, data_start, end)
    market = prepare_market(tables, symbols, data_start, end)

    # Each sensitivity receives only the history available through the IS cutoff.
    is_market = market.through(split)
    is_schedule = monthly_schedule(is_market.opens.index, start, lag)
    is_targets = strategy_targets(is_market, is_schedule, params)
    is_results = simulate(is_market, is_targets, start, params.friction)
    sensitivity = {}
    for name, variant in variants.items():
        targets = strategy_targets(is_market, is_schedule, variant)
        sensitivity[name] = metrics(simulate(is_market, targets, start, variant.friction))

    schedule = monthly_schedule(market.opens.index, start, lag)
    dates = market.opens.index
    if not np.all(dates.get_indexer(schedule.index) - dates.get_indexer(schedule) == lag):
        raise RuntimeError("Signal and opening fills have inconsistent session dates")
    targets = strategy_targets(market, schedule, params)
    daily_results = simulate(market, targets, start, params.friction)
    pd.testing.assert_frame_equal(is_targets, targets.loc[:split])
    pd.testing.assert_frame_equal(is_results, daily_results.loc[:split])

    benchmark_targets = pd.DataFrame(
        np.tile([equity_weight, 1.0 - equity_weight, 0.0], (len(schedule), 1)),
        index=schedule.index,
        columns=symbols,
    )
    benchmark = simulate(market, benchmark_targets, start, params.friction)
    oos = daily_results.loc[daily_results.index > split]
    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": is_results.index[-1].date().isoformat(),
            "oos_start": oos.index[0].date().isoformat(),
        },
        "is": metrics(is_results),
        "oos": metrics(oos),
        "full": metrics(daily_results),
        "benchmark": metrics(benchmark),
    }
    if result["full"]["n_trades"] == 0:
        raise RuntimeError("The default strategy generated no trades")

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized opens and closes, "
          "explicit ex-date distributions")
    print_json("IS", result["is"])
    print_json("OOS", result["oos"])
    print_json("FULL", result["full"])
    benchmark_name = f"{equity_weight:.0%} {symbols[0]} / {1 - equity_weight:.0%} {symbols[1]}"
    print_json(f"BENCHMARK {benchmark_name} IS", metrics(benchmark.loc[:split]))
    print_json(f"BENCHMARK {benchmark_name} OOS", metrics(benchmark.loc[benchmark.index > split]))
    print_json(f"BENCHMARK {benchmark_name} FULL", result["benchmark"])
    print("ROBUSTNESS (IS only)")
    print_json("default", result["is"])
    for name, scores in sensitivity.items():
        print_json(name, scores)
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("LOOK_AHEAD_SELF_CHECK: Close signals precede open fills by the configured lag. "
          "ETF-only inputs use split-normalized bars and credit ex-date distributions after open sizing. "
          "IS-only runs match the full path's IS prefix.")
    print_json("RESULTS_JSON", result)


if __name__ == "__main__":
    signal.alarm(13 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

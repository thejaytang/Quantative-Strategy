"""Monthly robust allocation based on the static subproblem in C507.

Hamilton-Jacobi-Bellman Equation Arising from Optimal Portfolio Selection Problem
Daniel Sevcovic and Cyril Izuchukwu Udeani, 2023, CC BY 4.0
https://arxiv.org/abs/2308.02627
https://arxiv.org/pdf/2308.02627

PyPortfolioOpt, MIT, quadratic utility reference (ideas only)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/

Cvxportfolio, GPL-3.0-or-later, return forecast error and backtest examples (ideas only)
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/returns.py
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py
https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE
https://pypi.org/project/cvxportfolio/

Data source: Yahoo Finance daily ETF prices and corporate actions via yfinance.
"""

import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10


@dataclass(frozen=True)
class Settings:
    lookback_sessions: int
    risk_aversion: float
    drift_uncertainty_se: float
    signal_lag_sessions: int
    commission_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two")
        if type(self.signal_lag_sessions) is not int or self.signal_lag_sessions < 1:
            raise ValueError("signal_lag_sessions must be a positive integer")
        if not np.isfinite(self.risk_aversion) or self.risk_aversion <= 0:
            raise ValueError("risk_aversion must be positive and finite")
        if not np.isfinite(self.drift_uncertainty_se) or self.drift_uncertainty_se < 0:
            raise ValueError("drift_uncertainty_se must be finite and nonnegative")
        if min(self.commission_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Commission and slippage must be nonnegative and total under 10000 bps")

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"yahoo_daily_actions_{'-'.join(tickers)}_{start.date()}_{end.date()}.csv"
    if not cache_file.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yf-") as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                list(tickers),
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                threads=False,
                progress=False,
                timeout=12,
            )
        required = pd.MultiIndex.from_product([["Open", "Close", "Dividends"], tickers])
        if raw.empty or not required.isin(raw.columns).all() or raw[required].isna().any().any():
            raise RuntimeError("Yahoo Finance returned an incomplete daily table")
        if not start <= raw.index[0] <= start + pd.Timedelta(days=7) or not (
            end - pd.Timedelta(days=7) <= raw.index[-1] <= end
        ):
            raise RuntimeError("Yahoo Finance did not cover the configured dates")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance exposes a DataFrame. Save its complete CSV serialization untouched.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, mode="wb", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                temporary.write(csv_bytes)
                temporary.close()
                temporary_path.replace(cache_file)
            finally:
                temporary_path.unlink(missing_ok=True)

    with cache_file.open("rb") as source:
        metadata = source.readline().decode("utf-8").strip()
        if not metadata.startswith("# fetched_at="):
            raise ValueError("Yahoo CSV is missing fetch metadata")
        fetched_at = metadata.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    overnight: pd.DataFrame
    intraday: pd.DataFrame
    distribution_yield: pd.DataFrame
    total_returns: pd.DataFrame


def prepare_market(raw, tickers):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.hasnans:
        raise ValueError("Expected daily session dates")
    if raw.index.has_duplicates or not raw.index.is_monotonic_increasing:
        raise ValueError("Session dates must be unique and sorted")
    opens = raw["Open"].loc[:, list(tickers)]
    closes = raw["Close"].loc[:, list(tickers)]
    distributions = raw["Dividends"].loc[:, list(tickers)]
    if "Capital Gains" in raw.columns.get_level_values(0):
        capital_gains = raw["Capital Gains"].reindex(columns=list(tickers), fill_value=0.0)
        distributions = distributions + capital_gains
    for prices in (opens, closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Opening and closing prices must be finite, positive and aligned")
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Cash distributions must be finite and nonnegative")

    prior_closes = closes.shift(1)
    return MarketData(
        overnight=(opens / prior_closes).iloc[1:],
        intraday=(closes / opens).iloc[1:],
        distribution_yield=(distributions / prior_closes).iloc[1:],
        total_returns=((closes + distributions) / prior_closes - 1).iloc[1:],
    )


def optimal_weights(excess_window, settings):
    covariance = SESSIONS_PER_YEAR * np.atleast_2d(np.cov(excess_window, rowvar=False, ddof=1))
    mean = SESSIONS_PER_YEAR * np.mean(excess_window, axis=0)
    standard_error = np.sqrt(SESSIONS_PER_YEAR * covariance.diagonal() / len(excess_window))
    worst_mean = mean - settings.drift_uncertainty_se * standard_error
    risk = settings.risk_aversion * covariance

    # Box uncertainty in the drift gives the lower endpoint for each long weight.
    result = minimize(
        lambda weights: 0.5 * weights @ risk @ weights - worst_mean @ weights,
        np.zeros(excess_window.shape[1]),
        jac=lambda weights: risk @ weights - worst_mean,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * excess_window.shape[1],
        constraints=[{"type": "ineq", "fun": lambda weights: 1.0 - weights.sum()}],
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or result.x.min() < -1e-8 or result.x.sum() > 1 + 1e-8:
        raise RuntimeError(f"Allocation could not be optimized: {result.message}")
    risky_weights = np.clip(result.x, 0.0, 1.0)
    risky_weights /= max(1.0, risky_weights.sum())
    return np.append(risky_weights, max(0.0, 1.0 - risky_weights.sum()))


def settle_rebalance(positions, cash, weights, friction):
    opening_value = float(positions.sum()) + cash
    if np.abs(opening_value * weights - positions).sum() <= TRADE_TOLERANCE * opening_value:
        return positions, cash, 0.0, 0

    # Find the largest feasible post-friction value. The budget grows monotonically
    # with this value because per-dollar friction is below one.
    lower, upper = 0.0, opening_value
    for _ in range(53):
        midpoint = (lower + upper) / 2.0
        proposal = midpoint * weights
        used = float(proposal.sum() + friction * np.abs(proposal - positions).sum())
        if used <= opening_value:
            lower = midpoint
        else:
            upper = midpoint

    updated = lower * weights
    dollars_traded = np.abs(updated - positions)
    cash = opening_value - float(updated.sum() + friction * dollars_traded.sum())
    if cash < 0:
        raise ValueError("Opening fill exceeded available funds")
    trades = int(np.count_nonzero(dollars_traded > TRADE_TOLERANCE * opening_value))
    return updated, cash, float(dollars_traded.sum() / opening_value), trades


def backtest(market, start, end, defensive, settings, benchmark=None):
    dates = market.total_returns.index
    first = dates.searchsorted(start)
    stop = dates.searchsorted(end, side="right")
    if first >= stop or first - settings.signal_lag_sessions + 1 < settings.lookback_sessions:
        raise ValueError("Insufficient history for the requested dates and signal lag")

    overnight = market.overnight.to_numpy()
    intraday = market.intraday.to_numpy()
    distributions = market.distribution_yield.to_numpy()
    reference = market.total_returns[defensive]
    excess = market.total_returns.drop(columns=defensive).sub(reference, axis=0).to_numpy()
    months = dates.to_period("M")
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    if benchmark is not None:
        weights = np.zeros_like(positions)
        weights[market.total_returns.columns.get_loc(benchmark)] = 1.0

    for row in range(first, stop):
        prior_positions = positions
        positions = positions * overnight[row]
        turnover, trades = 0.0, 0
        if row == first or months[row] != months[row - 1]:
            if benchmark is None:
                signal_stop = row - settings.signal_lag_sessions + 1
                window = excess[signal_stop - settings.lookback_sessions : signal_stop]
                weights = optimal_weights(window, settings)
            positions, cash, turnover, trades = settle_rebalance(positions, cash, weights, settings.friction)

        # Credit distributions to the previous close's positions after today's sizing.
        positions = positions * intraday[row]
        cash += float(prior_positions @ distributions[row])
        closing_value = float(positions.sum()) + cash
        daily_results.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value

    results = pd.DataFrame(daily_results, index=dates[first:stop], columns=["return", "turnover", "trades"])
    results["reference_return"] = reference.loc[results.index]
    return results


def annualized_sharpe(returns):
    volatility = returns.std(ddof=1)
    if not np.isfinite(volatility) or volatility == 0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility)


def metrics(daily_results):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reported period needs at least two daily returns")
    growth = np.r_[1.0, (1.0 + returns.to_numpy()).cumprod()]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(returns - daily_results["reference_return"]),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, is_end):
    return {
        "is": metrics(daily_results.loc[daily_results.index <= is_end]),
        "oos": metrics(daily_results.loc[daily_results.index > is_end]),
        "full": metrics(daily_results),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    history_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("history_start", "start", "is_end", "end"))
    if not history_start < start < is_end < end:
        raise ValueError("Expected history_start < start < is_end < end")
    universe = config["universe"]
    defensive, benchmark = universe["defensive"], universe["benchmark"]
    tickers = (*universe["risky"], defensive)
    if len(tickers) < 2 or len(set(tickers)) != len(tickers) or benchmark not in tickers:
        raise ValueError("Expected a distinct universe containing the benchmark")
    if not all(ticker.isascii() and ticker.isalpha() and ticker.isupper() for ticker in tickers):
        raise ValueError("Expected uppercase US ETF tickers")

    settings = Settings(**config["model"], **config["execution"])
    cases = [
        (entry["name"], replace(settings, **{key: value for key, value in entry.items() if key != "name"}))
        for entry in config["robustness"]
    ]
    raw, fetched_at = fetch_data(tickers, history_start, end)
    market = prepare_market(raw, tickers)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, ex-date cash distributions (yfinance auto_adjust=False)")

    print("ROBUSTNESS (IS ONLY)")
    in_sample_market = prepare_market(raw.loc[:is_end], tickers)
    for name, case in cases:
        case_metrics = metrics(backtest(in_sample_market, start, is_end, defensive, case))
        print(f"  {name}: {json.dumps(case_metrics, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")

    daily_results = backtest(market, start, end, defensive, settings)
    benchmark_results = backtest(market, start, end, defensive, settings, benchmark=benchmark)
    official = period_metrics(daily_results, is_end)
    benchmark_metrics = period_metrics(benchmark_results, is_end)
    if official["full"]["n_trades"] == 0:
        raise ValueError("The official strategy made no trades")
    print("已回测 | 研究用途 | 新策略待审查 | 确有交易")
    for period, values in official.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
    print(f"BENCHMARK {benchmark}: {json.dumps(benchmark_metrics, allow_nan=False)}")

    report = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    print(f"RESULTS_JSON: {json.dumps(report, allow_nan=False)}")


if __name__ == "__main__":
    main()

"""Long-only monthly robust log growth with turnover frictions (C460).

Paper: On Cost-Sensitive Distributionally Robust Log-Optimal Portfolio,
Chung-Han Hsieh and Xiao-Rou Yu (2024), https://arxiv.org/abs/2410.23536
Full text: https://arxiv.org/html/2410.23536v1
arXiv non-exclusive distribution: https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance via yfinance (Apache-2.0).
https://finance.yahoo.com/ | https://github.com/ranaroussi/yfinance
ETF launch history (public SEC record):
https://www.sec.gov/files/divisions/investment/noaction/1999/selectsectorspdr050699.pdf

Related implementations consulted for ideas. No source code was copied.
skfolio DistributionallyRobustCVaR (BSD-3-Clause):
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py
https://pypi.org/project/skfolio/
Cvxportfolio MarketSimulator (GPL-3.0-or-later):
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py
https://pypi.org/project/cvxportfolio/
"""

import hashlib
import json
import re
import signal
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import Bounds, LinearConstraint, minimize


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_market_data(tickers, start, end):
    """Return the untouched yfinance daily table and its capture timestamp."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    signature = json.dumps([sorted(tickers), start, end, "daily-actions-v1"])
    digest = hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
    snapshot = cache / f"yahoo_{digest}.csv"
    if snapshot.is_file():
        with snapshot.open("rb") as source:
            stamp = source.readline().decode("utf-8").strip()
            if not stamp.startswith("# fetched_at="):
                raise ValueError(f"Missing capture timestamp in {snapshot}")
            fetched_at = stamp.removeprefix("# fetched_at=")
            raw = pd.read_csv(source, header=[0, 1], index_col=0)
        return raw, fetched_at

    import yfinance as yf

    with TemporaryDirectory(dir=cache, prefix="fetch_") as scratch:
        yf.set_tz_cache_location(scratch)
        raw = yf.download(
            tickers=tickers,
            start=start,
            end=(pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            keepna=True,
            ignore_tz=True,
            group_by="column",
            multi_level_index=True,
            progress=False,
            threads=4,
            timeout=8,
        )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no data")
        required = [
            (field, ticker)
            for field in ("Open", "Close", "Dividends", "Capital Gains")
            for ticker in tickers
        ]
        missing = raw.reindex(columns=pd.MultiIndex.from_tuples(required)).isna().any()
        if missing.any():
            raise RuntimeError(f"Incomplete Yahoo Finance download for {list(missing[missing].index)}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Yahoo transmits JSON. Preserve the full returned table as raw CSV bytes.
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        staged = Path(scratch) / "snapshot.csv"
        staged.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + csv_bytes)
        staged.replace(snapshot)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    gross_daily: pd.DataFrame
    overnight: np.ndarray
    intraday: np.ndarray
    distribution_yields: np.ndarray
    scenarios: np.ndarray


def validate_parameters(parameters):
    if not 1 <= parameters["horizon_sessions"] < parameters["lookback_sessions"]:
        raise ValueError("The lookback must exceed the positive scenario horizon")
    if parameters["signal_lag_sessions"] < 1:
        raise ValueError("Execution requires at least one session of signal lag")
    if not 0 < parameters["max_risky_weight"] <= 1:
        raise ValueError("Invalid risky asset weight cap")
    if not np.isfinite(parameters["ambiguity_radius"]) or parameters["ambiguity_radius"] < 0:
        raise ValueError("Invalid ambiguity radius")
    for key in ("commission_bps", "slippage_bps"):
        if not 0 <= parameters[key] < 10000:
            raise ValueError(f"Invalid {key}")
    if parameters["commission_bps"] + parameters["slippage_bps"] >= 10000:
        raise ValueError("Combined fees must be less than the amount traded")
    if not 0 <= parameters["min_trade_weight"] < 1:
        raise ValueError("Invalid minimum trade weight")


def prepare_market(raw, tickers, horizon):
    data = raw.copy(deep=False)
    data.index = pd.to_datetime(data.index)
    if not data.index.is_monotonic_increasing or not data.index.is_unique:
        raise ValueError("Price dates must be unique and ordered")

    opens = data["Open"][tickers]
    closes = data["Close"][tickers]
    distributions = data["Dividends"][tickers] + data["Capital Gains"][tickers]
    for field in (opens, closes, distributions):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("A required daily market observation is missing or nonfinite")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Nonpositive price or negative cash distribution in market data")

    prior_closes = closes.shift(1)
    gross_daily = (closes + distributions) / prior_closes
    gross_daily.iloc[0] = 1.0
    total_return_index = gross_daily.cumprod()
    scenarios = total_return_index / total_return_index.shift(horizon) - 1.0
    return MarketData(
        gross_daily=gross_daily,
        overnight=(opens / prior_closes).to_numpy(),
        intraday=(closes / opens).to_numpy(),
        distribution_yields=(distributions / prior_closes).to_numpy(),
        scenarios=scenarios.to_numpy(),
    )


def target_weights(scenarios, current_weights, radius, max_risky_weight, rate):
    """Solve the scenario log objective for a covariance-shaped common shift."""
    count = len(current_weights)
    covariance = np.cov(scenarios[:, :-1], rowvar=False)
    covariance = np.atleast_2d(covariance)
    caps = np.r_[np.full(count - 1, max_risky_weight), 1.0]
    identity = np.eye(count)

    # The second half of the variables bounds the absolute weight changes.
    matrix = np.block([
        [np.ones((1, count)), np.zeros((1, count))],
        [identity, -identity],
        [-identity, -identity],
    ])
    constraints = LinearConstraint(matrix, -np.inf, np.r_[1.0, current_weights, -current_weights])
    feasible_weights = np.minimum(current_weights, caps)
    initial = np.r_[feasible_weights, np.abs(feasible_weights - current_weights)]

    def loss_and_gradient(candidate):
        weights, changes = candidate[:count], candidate[count:]
        risky_weights = weights[:-1]
        cov_times_weights = covariance @ risky_weights
        norm = np.sqrt(risky_weights @ cov_times_weights + 1e-16)
        discount = radius * (norm - 1e-8)
        scenario_returns = (scenarios * weights).sum(axis=1)
        gross = 1.0 + scenario_returns - discount - rate * changes.sum()
        if (gross <= 0).any():
            return np.inf, np.zeros_like(candidate)
        inverse = 1.0 / gross
        discount_gradient = np.r_[radius * cov_times_weights / norm, 0.0]
        weight_gradient = inverse.mean() * discount_gradient - (scenarios * inverse[:, None]).mean(axis=0)
        change_gradient = np.full(count, rate * inverse.mean())
        return -100.0 * np.log(gross).mean(), 100.0 * np.r_[weight_gradient, change_gradient]

    fit = minimize(
        loss_and_gradient,
        initial,
        jac=True,
        method="SLSQP",
        bounds=Bounds(0.0, np.r_[caps, np.ones(count)]),
        constraints=constraints,
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not fit.success or not np.isfinite(fit.fun) or np.max(matrix @ fit.x - constraints.ub) > 1e-7:
        raise RuntimeError(f"SLSQP failed to find a feasible target: {fit.message}")
    weights = np.clip(fit.x[:count], 0.0, caps)
    return weights / max(1.0, weights.sum())


def fill_at_open(positions, cash, target, rate, min_trade_weight):
    opening_value = positions.sum() + cash
    changes = target * opening_value - positions
    changes[np.abs(changes) < min_trade_weight * opening_value] = 0.0
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sales.sum() * (1.0 - rate)
    buy_cost = buys.sum() * (1.0 + rate)
    if buy_cost > available:
        buys *= available / buy_cost
    buys[buys < min_trade_weight * opening_value] = 0.0
    cash = available - buys.sum() * (1.0 + rate)
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Opening purchases exceed available cash")
    turnover = (sales.sum() + buys.sum()) / opening_value
    trades = np.count_nonzero(sales) + np.count_nonzero(buys)
    return positions - sales + buys, max(cash, 0.0), turnover, trades


def simulate(market, parameters):
    dates = market.gross_daily.index
    first_session = dates.searchsorted(pd.Timestamp(parameters["start"]))
    lag = parameters["signal_lag_sessions"]
    lookback = parameters["lookback_sessions"]
    horizon = parameters["horizon_sessions"]
    if not lookback + lag <= first_session < len(dates):
        raise ValueError("The evaluation period needs a prior signal date and enough history")

    # The last column belongs to the benchmark. BIL is the final strategy asset.
    count = market.gross_daily.shape[1] - 1
    rate = (parameters["commission_bps"] + parameters["slippage_bps"]) / 10000.0
    months = dates.to_period("M")
    monthly_opens = np.flatnonzero(months[1:] != months[:-1]) + 1
    fill_sessions = [first_session, *monthly_opens[monthly_opens > first_session]]
    signal_sessions = {int(fill) - lag: int(fill) for fill in fill_sessions}
    pending = {}
    positions = np.zeros(count)
    cash = previous_value = 1.0
    daily_results = []

    for session in range(first_session - lag, len(dates)):
        if session >= first_session:
            earned = positions @ market.distribution_yields[session, :count]
            positions *= market.overnight[session, :count]
            turnover = trades = 0
            if session in pending:
                positions, cash, turnover, trades = fill_at_open(
                    positions, cash, pending.pop(session), rate, parameters["min_trade_weight"],
                )
            positions *= market.intraday[session, :count]
            cash += earned
            close_value = positions.sum() + cash
            daily_results.append((close_value / previous_value - 1.0, turnover, trades))
            previous_value = close_value

        if session in signal_sessions:
            window = market.scenarios[session - lookback + horizon:session + 1, :count]
            try:
                pending[signal_sessions[session]] = target_weights(
                    window, positions / previous_value, parameters["ambiguity_radius"],
                    parameters["max_risky_weight"], rate,
                )
            except RuntimeError as error:
                raise RuntimeError(f"Signal on {dates[session]:%Y-%m-%d}: {error}") from error

    return pd.DataFrame(
        daily_results, index=dates[first_session:], columns=["net_return", "turnover", "n_trades"],
    )


def metrics(daily_results, reference_returns):
    returns = daily_results["net_return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reported period needs at least two daily observations")
    excess = returns - reference_returns.loc[daily_results.index].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility) if excess_volatility else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def simulate_benchmark(market, ticker, evaluation_dates):
    returns = market.gross_daily.loc[evaluation_dates, ticker] - 1.0
    result = pd.DataFrame({"net_return": returns, "turnover": 0.0, "n_trades": 0})
    first = evaluation_dates[0]
    first_session = market.gross_daily.index.get_loc(first)
    result.loc[first, ["net_return", "turnover", "n_trades"]] = [
        market.intraday[first_session, -1] - 1.0, 1.0, 1,
    ]
    return result


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    validate_parameters(config)
    risk_free = config["risk_free_ticker"]
    benchmark = config["benchmark"]
    tickers = [*config["risky_universe"], risk_free, benchmark]
    if (len(tickers) < 3 or len(set(tickers)) != len(tickers)
            or not all(re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in tickers)):
        raise ValueError("Use distinct US ETF tickers for the universe, BIL and benchmark")
    if risk_free != "BIL":
        raise ValueError("The short Treasury asset and excess-return reference must be BIL")
    dates = [pd.Timestamp(config[key]) for key in ("data_start", "start", "oos_start", "end")]
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Data, evaluation, and sample dates must be ordered")
    split = dates[2]
    raw, fetched_at = fetch_market_data(tickers, config["data_start"], config["end"])
    raw_dates = pd.to_datetime(raw.index)
    raw = raw.loc[(dates[0] <= raw_dates) & (raw_dates <= dates[3])]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit cash distributions")

    trials = 0
    print("ROBUSTNESS (IS only)", flush=True)
    raw_is = raw.loc[pd.to_datetime(raw.index) < split]
    for variant in config["robustness"]:
        parameters = {**config, **variant}
        validate_parameters(parameters)
        market_is = prepare_market(raw_is, tickers, parameters["horizon_sessions"])
        daily_is = simulate(market_is, parameters)
        trials += 1
        print(f"  {variant['name']}: {metrics(daily_is, market_is.gross_daily[risk_free] - 1.0)}")

    market = prepare_market(raw, tickers, config["horizon_sessions"])
    daily_results = simulate(market, config)
    trials += 1
    if not daily_results["n_trades"].sum():
        raise RuntimeError("The default strategy produced no fills")
    sample_is = daily_results.loc[daily_results.index < split]
    sample_oos = daily_results.loc[daily_results.index >= split]
    reference_returns = market.gross_daily[risk_free] - 1.0
    benchmark_results = simulate_benchmark(market, benchmark, daily_results.index)
    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(),
                       daily_results.index[-1].date().isoformat()],
        "is": metrics(sample_is, reference_returns),
        "oos": metrics(sample_oos, reference_returns),
        "full": metrics(daily_results, reference_returns),
        "benchmark": metrics(benchmark_results, reference_returns),
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"IS ({sample_is.index[0]:%Y-%m-%d} to {sample_is.index[-1]:%Y-%m-%d}): {results['is']}")
    print(f"OOS ({sample_oos.index[0]:%Y-%m-%d} to {sample_oos.index[-1]:%Y-%m-%d}): {results['oos']}")
    print(f"FULL: {results['full']}")
    print(f"BENCHMARK ({benchmark} buy and hold): {results['benchmark']}")
    print("确有交易 | 已回测 | pending review")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


def stop_on_timeout(_signum, _frame):
    raise TimeoutError("The backtest exceeded its 14-minute time budget")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

"""C205 research backtest. Source: https://arxiv.org/abs/2610.11822

Method references (ideas only, independently implemented):
PyPortfolioOpt (MIT):
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_semivariance.html
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
skfolio (BSD-3-Clause):
https://skfolio.org/auto_examples/entropy_pooling/plot_1_entropy_pooling.html
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_base.py
https://raw.githubusercontent.com/skfolio/skfolio/main/LICENSE
https://pypi.org/project/skfolio/
QuantConnect research example:
https://github.com/QuantConnect/Research/blob/master/Analysis/03%20Mean-Variance%20Portfolio%20Optimization%20.ipynb
"""

import gzip
import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.linalg import orth
from scipy.optimize import Bounds, LinearConstraint, minimize
from scipy.special import expit, softmax


HERE = Path(__file__).resolve().parent
CACHE = HERE / "data_cache"
SESSIONS_PER_YEAR = 252


def read_config():
    config = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    if not dates["warmup_start"] < dates["start"] < dates["is_end"] < dates["end"]:
        raise ValueError("Expected warmup_start < start < is_end < end")
    execution = config["execution"]
    if type(execution["signal_lag_sessions"]) is not int or execution["signal_lag_sessions"] < 1:
        raise ValueError("Execution lag must be a positive integer")
    if config["selection"]["yield_quote_lag_sessions"] < 1:
        raise ValueError("Yield quotes require at least one session of lag")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Costs and slippage must be nonnegative")
    config["dates"] = dates
    return config


def download_quotes(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256(f"{tickers}|{start.date()}|{end.date()}".encode()).hexdigest()[:16]
    snapshot = CACHE / f"yahoo_actions_{key}.csv.gz"
    if not snapshot.exists():
        fetch_snapshot(tickers, start, end, snapshot)
    with gzip.open(snapshot, "rt", encoding="utf-8") as source:
        fetched_at = source.readline().strip()
        data = pd.read_csv(source, header=[0, 1], index_col=0)
    data.index = pd.to_datetime(data.index)
    return data, fetched_at


def fetch_snapshot(tickers, start, end, snapshot):
    # Persist only public quotes and corporate actions from the download.
    with TemporaryDirectory(dir=CACHE, prefix="yfinance-") as session_cache:
        yf.set_tz_cache_location(session_cache)
        for _ in range(2):
            data = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                threads=4, progress=False, timeout=12,
            )
            if "Close" in data and data["Close"].reindex(columns=tickers).notna().any().all():
                break
        else:
            raise RuntimeError("Yahoo download is missing at least one requested price series")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fields = [field for field in ("Open", "Close", "Dividends", "Capital Gains") if field in data]
    data = data.loc[:, data.columns.get_level_values(0).isin(fields)].sort_index()
    with NamedTemporaryFile(dir=CACHE, suffix=".csv.gz", delete=False) as temp:
        temporary = Path(temp.name)
    try:
        with gzip.open(temporary, "wt", encoding="utf-8", newline="") as destination:
            destination.write(fetched_at + "\n")
            data.to_csv(destination)
        temporary.replace(snapshot)
    finally:
        temporary.unlink(missing_ok=True)


def prepare_prices(raw, funds, benchmark, dates):
    sessions = raw["Close"][benchmark].dropna().index
    if (not sessions.is_monotonic_increasing or not sessions.is_unique
            or sessions[0] > dates["warmup_start"] + pd.Timedelta(days=7)
            or sessions[-1] < dates["end"] - pd.Timedelta(days=7)):
        raise ValueError("Yahoo session dates do not cover the configured sample")

    opening = raw["Open"].reindex(index=sessions, columns=funds)
    closing = raw["Close"].reindex(index=sessions, columns=funds)
    for prices in (opening, closing):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("An ETF has missing or invalid prices on the benchmark calendar")
    distributions = raw["Dividends"].reindex(index=sessions, columns=funds).fillna(0.0)
    if "Capital Gains" in raw:
        distributions += raw["Capital Gains"].reindex(index=sessions, columns=funds).fillna(0.0)

    # Yahoo OHLC is split-normalized. Ex-date distributions and the prior close
    # determine today's scale before valuation at either the open or the close.
    if (distributions.iloc[0] != 0).any():
        raise ValueError("Start warmup before the first ex-date to obtain its prior close")
    ex_date_ratio = (distributions / closing.shift()).fillna(0.0)
    if not np.isfinite(ex_date_ratio.to_numpy()).all() or (ex_date_ratio >= 1).any().any():
        raise ValueError("Invalid ex-date adjustment")
    total_return_scale = (1.0 / (1.0 - ex_date_ratio)).cumprod()
    return opening * total_return_scale, closing * total_return_scale


def selection_states(closing, quotes, params):
    yields = quotes.reindex(closing.index).ffill(limit=params["yield_max_carry_sessions"])
    curve = (yields[params["long_yield"]] - yields[params["short_yield"]]).shift(
        params["yield_quote_lag_sessions"]
    )
    commodity = closing[params["commodity"]]
    momentum = commodity.pct_change(params["commodity_momentum_sessions"], fill_method=None)
    return pd.DataFrame({"curve": curve, "commodity_momentum": momentum})


def optimize_weights(excess_returns, states, current_state, params):
    center = states.mean(axis=0)
    scale = np.maximum(states.std(axis=0), 1e-8)
    standardized = (states - center) / scale
    distances = (standardized - (current_state - center) / scale) / params["kernel_bandwidth"]
    probabilities = softmax(-0.5 * np.sum(distances**2, axis=1))
    uniform_share = params["uniform_probability_share"]
    probabilities = (1.0 - uniform_share) * probabilities + uniform_share / len(states)

    centered_returns = excess_returns - excess_returns.mean(axis=0)
    loadings = np.linalg.lstsq(standardized, centered_returns, rcond=None)[0]
    predicted = standardized @ loadings
    residuals = centered_returns - predicted
    residual_cov = residuals.T @ residuals / len(states)
    shrinkage = params["covariance_diagonal_share"]
    scatter = (1.0 - shrinkage) * residual_cov + shrinkage * np.diag(np.diag(residual_cov))
    scatter += predicted.T @ predicted / len(states)
    scatter += np.eye(len(scatter)) * max(np.trace(scatter) * 1e-8, 1e-12)

    anchor = np.full(excess_returns.shape[1], 1.0 / excess_returns.shape[1])
    directions = np.linalg.solve(scatter, loadings.T)
    directions -= np.outer(anchor, directions.sum(axis=0))
    basis = np.column_stack([anchor, orth(directions)])
    scenarios = 100.0 * excess_returns @ basis  # Percentage points for solver scaling.
    expected = probabilities @ scenarios
    daily_limit = 100.0 * params["downside_deviation_limit"] / np.sqrt(SESSIONS_PER_YEAR)
    thresholds = 100.0 * np.asarray(params["tail_thresholds"])[:, None]
    smoothing = params["tail_smoothing_bps"] / 100.0

    def downside_slack(coefficients):
        losses = np.minimum(scenarios @ coefficients, 0.0)
        return daily_limit**2 - probabilities @ losses**2

    def downside_jacobian(coefficients):
        losses = np.minimum(scenarios @ coefficients, 0.0)
        return -2.0 * (probabilities * losses) @ scenarios

    def lower_partial(returns):
        return smoothing * (np.logaddexp(0.0, (thresholds - returns) / smoothing) @ probabilities)

    cash_returns = np.zeros(len(states))
    tail_limits = np.maximum(lower_partial(scenarios[:, 0]), lower_partial(cash_returns))

    def tail_slack(coefficients):
        return tail_limits - lower_partial(scenarios @ coefficients)

    def tail_jacobian(coefficients):
        return (expit((thresholds - scenarios @ coefficients) / smoothing) * probabilities) @ scenarios

    dimensions = basis.shape[1]
    bounds = Bounds([0.0] + [-np.inf] * (dimensions - 1), [1.0] + [np.inf] * (dimensions - 1))
    result = minimize(
        lambda coefficients: -expected @ coefficients,
        x0=np.zeros(dimensions), jac=lambda _: -expected,
        bounds=bounds, constraints=[
            LinearConstraint(basis, 0.0, params["max_asset_weight"]),
            {"type": "ineq", "fun": downside_slack, "jac": downside_jacobian},
            {"type": "ineq", "fun": tail_slack, "jac": tail_jacobian},
        ], method="SLSQP", options={"ftol": 1e-10, "maxiter": 150},
    )
    risky_weights = basis @ result.x
    if (not result.success or not np.isfinite(risky_weights).all() or risky_weights.min() < -1e-8
            or risky_weights.max() > params["max_asset_weight"] + 1e-8
            or downside_slack(result.x) < -1e-8 or np.min(tail_slack(result.x)) < -1e-8):
        raise RuntimeError(f"Allocation solver failed: {result.message}")
    weights = np.r_[np.maximum(risky_weights, 0.0), 1.0 - result.x[0]]
    return weights / weights.sum()


def build_targets(closing, quotes, start, config, params):
    states = selection_states(closing, quotes, params)
    historical_states = states.shift(1).to_numpy()
    realized = closing.pct_change(fill_method=None)
    excess = realized[config["universe"]].sub(realized[config["cash_proxy"]], axis=0).to_numpy()
    dates = closing.index
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    lookback = params["lookback_sessions"]
    lag = config["execution"]["signal_lag_sessions"]
    targets = {}
    for index in first_sessions:
        if dates[index] < start or index + lag >= len(dates):
            continue
        history_start = index + 1 - lookback
        state = states.iloc[index].to_numpy()
        old_states = historical_states[history_start:index + 1] if history_start >= 0 else []
        if len(old_states) != lookback or not np.isfinite(old_states).all() or not np.isfinite(state).all():
            raise ValueError(f"Insufficient known selection history at {dates[index].date()}")
        returns = excess[history_start:index + 1]
        if not np.isfinite(returns).all():
            raise ValueError(f"Insufficient known returns at {dates[index].date()}")
        try:
            targets[dates[index + lag]] = optimize_weights(returns, old_states, state, params)
        except RuntimeError as error:
            raise RuntimeError(f"{dates[index].date()}: {error}") from error
    return targets


def rebalance(positions, cash, opening_prices, target, friction):
    current_values = positions * opening_prices
    open_value = cash + current_values.sum()
    desired_change = target * open_value - current_values
    sell_values = np.minimum(desired_change, 0.0)
    buy_values = np.maximum(desired_change, 0.0)
    cash_after_sales = cash - sell_values.sum() * (1.0 - friction)
    buy_cost = buy_values.sum() * (1.0 + friction)
    if buy_cost > cash_after_sales:
        buy_values *= cash_after_sales / buy_cost

    remaining_cash = cash_after_sales - buy_values.sum() * (1.0 + friction)
    if remaining_cash < -1e-12 * open_value:
        raise RuntimeError("Rebalance requires negative cash")
    fill_values = sell_values + buy_values
    new_positions = (current_values + fill_values) / opening_prices
    turnover = np.abs(fill_values).sum() / open_value
    n_trades = np.count_nonzero(np.abs(fill_values) > 1e-9 * open_value)
    return new_positions, max(0.0, remaining_cash), turnover, n_trades


def simulate(opening, closing, targets, friction):
    if not 0.0 <= friction < 1.0:
        raise ValueError("Combined per-side friction must be below 100% and nonnegative")
    positions = np.zeros(opening.shape[1])
    cash = last_value = 1.0
    rows = []
    for date, open_prices, close_prices in zip(opening.index, opening.to_numpy(), closing.to_numpy()):
        turnover, n_trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, n_trades = rebalance(positions, cash, open_prices, targets[date], friction)
        value = cash + positions @ close_prices
        rows.append((value / last_value - 1.0, turnover, n_trades))
        last_value = value
    return pd.DataFrame(rows, index=opening.index, columns=["return", "turnover", "n_trades"])


def period_metrics(daily, cash_returns):
    returns = daily["return"]
    excess = returns - cash_returns.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    annualizer = SESSIONS_PER_YEAR / len(returns)
    volatility = float(returns.std())
    excess_volatility = float(excess.std())
    return {
        "cagr": float(growth[-1] ** annualizer - 1.0),
        "ann_vol": float(np.sqrt(SESSIONS_PER_YEAR) * volatility),
        "sharpe": float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": (float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_volatility)
                          if excess_volatility > 0 else None),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() * annualizer),
        "n_trades": int(daily["n_trades"].sum()),
    }


def split_metrics(daily, cash_returns, is_end):
    return {
        "is": period_metrics(daily.loc[:is_end], cash_returns),
        "oos": period_metrics(daily.loc[daily.index > is_end], cash_returns),
        "full": period_metrics(daily, cash_returns),
    }


def run_strategy(opening, closing, quotes, end, config, params, friction):
    start = config["dates"]["start"]
    targets = build_targets(closing.loc[:end], quotes.loc[:end], start, config, params)
    return simulate(opening.loc[start:end], closing.loc[start:end], targets, friction)


def main():
    config = read_config()
    dates, params, execution = config["dates"], config["selection"], config["execution"]
    funds = config["universe"] + [config["cash_proxy"]]
    price_tickers = list(dict.fromkeys(funds + [config["benchmark"]]))
    quote_tickers = [params["long_yield"], params["short_yield"]]
    raw, fetched_at = download_quotes(sorted(set(price_tickers + quote_tickers)), dates["warmup_start"], dates["end"])
    opening, closing = prepare_prices(raw, price_tickers, config["benchmark"], dates)
    quotes = raw["Close"].loc[:, quote_tickers]
    cash_returns = closing[config["cash_proxy"]].pct_change(fill_method=None)
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized OHLC with forward ex-date total-return scaling")

    robustness = config["robustness"]
    trials = [(f"{key}={value}", params | {key: value}, friction)
              for key in ("lookback_sessions", "kernel_bandwidth") for value in robustness[key]]
    multiplier = robustness["friction_multiplier"]
    trials.append((f"friction_x{multiplier}", params, friction * multiplier))
    for name, variant, variant_friction in trials:
        daily = run_strategy(opening[funds], closing[funds], quotes, dates["is_end"], config, variant, variant_friction)
        print(f"ROBUSTNESS IS {name} " + json.dumps(period_metrics(daily, cash_returns), allow_nan=False))

    daily = run_strategy(opening[funds], closing[funds], quotes, dates["end"], config, params, friction)
    benchmark = config["benchmark"]
    bench_targets = {daily.index[0]: np.array([1.0])}
    bench_daily = simulate(opening.loc[daily.index, [benchmark]], closing.loc[daily.index, [benchmark]],
                           bench_targets, friction)
    official = split_metrics(daily, cash_returns, dates["is_end"])
    bench_metrics = split_metrics(bench_daily, cash_returns, dates["is_end"])
    if official["is"]["n_trades"] == 0 or official["oos"]["n_trades"] == 0:
        raise RuntimeError("Expected simulated fills in both official sample periods")

    for label, result in (("STRATEGY", official), (f"BENCHMARK {benchmark}", bench_metrics)):
        for period, metrics in result.items():
            print(f"{label} {period.upper()}: " + json.dumps(metrics, allow_nan=False))
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": daily.index[0].date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **official,
        "benchmark": {"name": benchmark, **bench_metrics},
    }
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    print("RUN_STATUS: 已回测，确有交易")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

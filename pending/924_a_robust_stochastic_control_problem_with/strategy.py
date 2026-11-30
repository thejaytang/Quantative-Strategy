"""C352 research backtest for a cross-asset monotone mean-variance strategy.

Paper: A robust stochastic control problem with applications to monotone
mean-variance problems, Yuyang Chen, Tianjiao Hua, Peng Luo (2024).
https://arxiv.org/abs/2408.08595 (arXiv non-exclusive distribution license 1.0)
https://arxiv.org/html/2408.08595v1 (same paper and license)
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Data source: Yahoo Finance daily ETF prices and distributions via yfinance.
https://finance.yahoo.com/
yfinance (Apache-2.0), market data access:
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt

Research references, used for ideas only:
Riskfolio-Lib (BSD-3-Clause), mean and covariance ambiguity:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
Cvxportfolio (GPL-3.0-or-later), worst-case risk across models:
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/risks.py
https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE
"""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized Open/Close, explicit ex-date distributions"
)
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def read_raw_csv(stream):
    return pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])


def download_raw(tickers, start, end, cache_dir):
    with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as session_dir:
        yf.set_tz_cache_location(session_dir)
        for threaded in (True, False):
            raw = yf.download(
                tickers,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                threads=threaded,
                progress=False,
                timeout=12,
            )
            required = pd.MultiIndex.from_product([["Open", "Close", "Dividends"], tickers])
            if raw is not None and not raw.empty and not raw.reindex(columns=required).isna().any().any():
                return raw
            if threaded:
                print("DATA_FETCH_RETRY: Yahoo Finance returned missing ETF bars or actions", flush=True)
    raise RuntimeError("Yahoo Finance returned incomplete ETF history or actions.")


def fetch_raw(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = f"daily-actions-unadjusted:{start.date()}:{end.date()}:{','.join(tickers)}"
    cache_path = cache_dir / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    prefix = b"# fetched_at="
    if cache_path.is_file():
        with cache_path.open("rb") as stream:
            metadata = stream.readline().strip()
            if not metadata.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {cache_path}.")
            fetched_at = metadata[len(prefix):].decode("ascii")
            datetime.fromisoformat(fetched_at)
            return read_raw_csv(stream), fetched_at

    raw = download_raw(tickers, start, end, cache_dir)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # yfinance exposes a table. Store its original columns, rows and values as CSV.
    payload = raw.to_csv().encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(prefix + fetched_at.encode("ascii") + b"\n" + payload)
            stream.close()
            temporary_path.replace(cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return read_raw_csv(BytesIO(payload)), fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])


def prepare_market(raw, tickers, start, end):
    dates = raw.index
    if (
        not isinstance(dates, pd.DatetimeIndex)
        or dates.tz is not None
        or not dates.is_monotonic_increasing
        or dates.has_duplicates
        or dates.empty
        or not start <= dates[0] <= start + pd.Timedelta(days=5)
        or not end - pd.Timedelta(days=5) <= dates[-1] <= end
    ):
        raise ValueError("Yahoo Finance dates do not cover the requested period in session order.")

    opens = raw["Open"].reindex(columns=tickers)
    closes = raw["Close"].reindex(columns=tickers)
    dividends = raw["Dividends"].reindex(columns=tickers)
    gains = raw.get("Capital Gains", pd.DataFrame(index=dates)).reindex(columns=tickers, fill_value=0.0)
    for field, table in (("Open", opens), ("Close", closes), ("Dividends", dividends), ("Capital Gains", gains)):
        values = table.to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Incomplete or invalid Yahoo Finance {field} values.")
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("The Yahoo Finance history contains a non-positive price.")
    return Market(opens, closes, dividends + gains)


def gross_returns(market):
    return (market.closes + market.distributions).div(market.closes.shift(1))


def scenario_models(horizon_returns, signal_row, model):
    lookback = model["lookback_sessions"]
    horizon = model["horizon_sessions"]
    stress = model["stress_window_sessions"]
    base = horizon_returns[signal_row - lookback + horizon:signal_row + 1]
    drift = base.mean(axis=0)
    independent_windows = lookback // horizon
    drift -= model["drift_error_radius"] * base.std(axis=0, ddof=1) / np.sqrt(independent_windows)

    samples = [base]
    if model["covariance_stress"]:
        for window_end in (signal_row, signal_row - stress):
            samples.append(horizon_returns[window_end - stress + horizon:window_end + 1])

    # Percentage-point units keep solver constraints of comparable magnitude.
    return [100.0 * (sample - sample.mean(axis=0) + drift) for sample in samples]


def robust_weights(models, risk_aversion, caps, signal_date):
    """Maximize a common utility floor using one MMV cutoff per scenario model."""
    theta = risk_aversion / 100.0
    asset_count = len(caps)
    model_count = len(models)
    base_weights = caps / caps.sum()
    cutoffs = [np.mean(sample @ base_weights) + 1.0 / theta for sample in models]
    initial = np.r_[base_weights, cutoffs, 0.0]

    def utility_constraints(point):
        weights = point[:asset_count]
        floor = point[-1]
        values = np.empty(model_count)
        gradient = np.zeros((model_count, len(point)))
        for i, sample in enumerate(models):
            cutoff = point[asset_count + i]
            shortfall = np.maximum(cutoff - sample @ weights, 0.0)
            values[i] = cutoff - 0.5 / theta - 0.5 * theta * np.mean(shortfall ** 2) - floor
            gradient[i, :asset_count] = theta * (shortfall @ sample) / len(sample)
            gradient[i, asset_count + i] = 1.0 - theta * shortfall.mean()
            gradient[i, -1] = -1.0
        return values, gradient

    initial[-1] = utility_constraints(initial)[0].min()
    budget_gradient = np.r_[np.ones(asset_count), np.zeros(model_count + 1)]
    floor_gradient = np.r_[np.zeros(asset_count + model_count), -1.0]
    constraints = [
        {"type": "eq", "fun": lambda p: p[:asset_count].sum() - 1.0, "jac": lambda p: budget_gradient},
        {"type": "ineq", "fun": lambda p: utility_constraints(p)[0], "jac": lambda p: utility_constraints(p)[1]},
    ]
    solution = minimize(
        lambda point: -point[-1],
        initial,
        jac=lambda point: floor_gradient,
        method="SLSQP",
        bounds=[(0.0, cap) for cap in caps] + [(None, None)] * (model_count + 1),
        constraints=constraints,
        options={"ftol": 1e-10, "maxiter": 150},
    )
    weights = solution.x[:asset_count]
    if (
        not solution.success
        or not np.isfinite(solution.x).all()
        or abs(weights.sum() - 1.0) > 1e-8
        or utility_constraints(solution.x)[0].min() < -1e-7
    ):
        raise RuntimeError(f"Allocation failed after {signal_date.date()}: {solution.message}")
    return weights / weights.sum()


def rebalance_schedule(dates, first_row, lag):
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    signals = first_sessions - 1
    fills = signals + lag
    return [(int(signal), int(fill)) for signal, fill in zip(signals, fills) if first_row <= fill < len(dates)]


def scheduled_weights(market, schedule, model, risk_free):
    caps = np.full(len(market.closes.columns), model["risky_asset_cap"])
    caps[market.closes.columns.get_loc(risk_free)] = 1.0
    horizon = model["horizon_sessions"]
    log_returns = np.log(gross_returns(market))
    horizon_returns = np.expm1(log_returns.rolling(horizon).sum()).to_numpy()
    targets = {}
    for signal, fill in schedule:
        if signal < model["lookback_sessions"]:
            raise ValueError("Insufficient history before the first rebalance signal.")
        models = scenario_models(horizon_returns, signal, model)
        targets[fill] = robust_weights(models, model["risk_aversion"], caps, market.closes.index[signal])
    return targets


def execute_at_open(positions, cash, opening_prices, target, cost_rate, slippage_rate):
    prior_values = positions * opening_prices
    opening_value = prior_values.sum() + cash
    friction_rate = cost_rate + slippage_rate

    # Find the largest invested amount the existing positions and cash can fund after fees.
    lower, upper = 0.0, opening_value
    for _ in range(45):
        invested = (lower + upper) / 2.0
        traded_value = np.abs(invested * target - prior_values).sum()
        if invested + friction_rate * traded_value <= opening_value:
            lower = invested
        else:
            upper = invested

    next_values = lower * target
    trade_values = np.abs(next_values - prior_values)
    costs = trade_values.sum() * cost_rate
    slippage = trade_values.sum() * slippage_rate
    cash = opening_value - next_values.sum() - costs - slippage
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Opening rebalance would require negative cash.")
    n_trades = np.count_nonzero(trade_values > 1e-10 * opening_value)
    return next_values / opening_prices, max(cash, 0.0), trade_values.sum(), int(n_trades)


def simulate(market, first_row, targets, execution):
    opens = market.opens.to_numpy()
    closes = market.closes.to_numpy()
    distributions = market.distributions.to_numpy()
    lag = execution["distribution_cash_lag_sessions"]
    cost_rate = execution["cost_bps"] / 10_000.0
    slippage_rate = execution["slippage_bps"] / 10_000.0
    positions = np.zeros(opens.shape[1])
    cash, prior_close_value, pending = 1.0, 1.0, 0.0
    payments_due = np.zeros(len(opens) + lag)
    sessions = []
    for row in range(first_row, len(opens)):
        cash += payments_due[row]
        pending -= payments_due[row]
        previous_positions = positions
        traded_value, n_trades = 0.0, 0
        if row in targets:
            positions, cash, traded_value, n_trades = execute_at_open(
                positions, cash, opens[row], targets[row], cost_rate, slippage_rate
            )

        # Ex-date entitlements belong to positions carried from the previous close.
        due = previous_positions @ distributions[row]
        payments_due[row + lag] += due
        pending += due
        close_value = positions @ closes[row] + cash + pending
        sessions.append((close_value / prior_close_value - 1.0, traded_value / prior_close_value, n_trades))
        prior_close_value = close_value
    return pd.DataFrame(sessions, index=market.closes.index[first_row:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, bills):
    returns = daily_results["return"]
    excess = returns - bills.reindex(returns.index)
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions with finite benchmark returns.")
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    drawdowns = growth / np.maximum.accumulate(growth) - 1.0
    ann_scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * ann_scale),
        "sharpe": float(returns.mean() * ann_scale / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * ann_scale / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(drawdowns.min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bills, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], bills),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], bills),
        "full": metrics(daily_results, bills),
    }


def validate_config(config):
    dates = [pd.Timestamp(config[field]) for field in ("data_start", "start", "is_end", "end")]
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Require data_start < start < is_end < end.")
    tickers = config["universe"]
    if len(set(tickers)) != len(tickers) or config["risk_free"] not in tickers or len(tickers) < 2:
        raise ValueError("Use distinct ETF symbols including the bill ETF.")
    model, execution, sensitivity = (config[field] for field in ("model", "execution", "robustness"))
    horizon, stress, lookback = (model[field] for field in ("horizon_sessions", "stress_window_sessions", "lookback_sessions"))
    if not 1 <= horizon < stress or 2 * stress > lookback:
        raise ValueError("Require a positive horizon shorter than each of two history blocks.")
    if min(model["risk_aversion"], *sensitivity["risk_aversion"]) <= 0 or not 0 < model["risky_asset_cap"] <= 1:
        raise ValueError("Risk aversion and asset caps must be positive, with caps at most one.")
    if min(model["drift_error_radius"], *sensitivity["drift_error_radius"]) < 0:
        raise ValueError("Drift error radii must be non-negative.")
    cost, slippage, multiplier = execution["cost_bps"], execution["slippage_bps"], sensitivity["friction_multiplier"]
    if min(cost, slippage) < 0 or multiplier <= 1 or (cost + slippage) * multiplier >= 10_000:
        raise ValueError("Invalid costs, slippage or robustness multiplier.")
    if min(execution["lag_sessions"], execution["distribution_cash_lag_sessions"]) < 1:
        raise ValueError("Execution and distribution cash must each lag by at least one session.")
    return dates


def run_robustness(market, schedule, first_row, bills, config, official_targets, official_daily):
    model, execution, sensitivity = config["model"], config["execution"], config["robustness"]
    print("ROBUSTNESS (IS only)", flush=True)
    print(f"  official: {json.dumps(metrics(official_daily, bills), allow_nan=False)}")
    trials = 1
    seen = set()
    for field in ("risk_aversion", "drift_error_radius"):
        for value in sensitivity[field]:
            if value == model[field] or (field, value) in seen:
                continue
            seen.add((field, value))
            targets = scheduled_weights(market, schedule, {**model, field: value}, config["risk_free"])
            values = metrics(simulate(market, first_row, targets, execution), bills)
            print(f"  {field}={value:g}: {json.dumps(values, allow_nan=False)}")
            trials += 1

    multiplier = sensitivity["friction_multiplier"]
    stressed_execution = {
        **execution,
        "cost_bps": execution["cost_bps"] * multiplier,
        "slippage_bps": execution["slippage_bps"] * multiplier,
    }
    stressed_daily = simulate(market, first_row, official_targets, stressed_execution)
    print(f"  cost and slippage x{multiplier:g}: {json.dumps(metrics(stressed_daily, bills), allow_nan=False)}")
    trials += 1

    if model["covariance_stress"] or model["drift_error_radius"] != 0.0:
        nominal = {**model, "covariance_stress": False, "drift_error_radius": 0.0}
        targets = scheduled_weights(market, schedule, nominal, config["risk_free"])
        values = metrics(simulate(market, first_row, targets, execution), bills)
        print(f"  one reference model with point drift: {json.dumps(values, allow_nan=False)}", flush=True)
        trials += 1
    return trials


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = validate_config(config)
    model, execution = config["model"], config["execution"]
    raw, fetched_at = fetch_raw(config["universe"], data_start, end)
    market = prepare_market(raw, config["universe"], data_start, end)
    dates = market.closes.index
    first_row = dates.searchsorted(start)
    split_row = dates.searchsorted(is_end, side="right")
    if first_row == 0 or split_row - first_row < 2 or len(dates) - split_row < 2:
        raise ValueError("Both periods need scored sessions and the first session needs a prior close.")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    lag = execution["lag_sessions"]
    is_market = market.through(is_end)
    is_bills = gross_returns(is_market)[config["risk_free"]] - 1.0
    is_schedule = rebalance_schedule(is_market.closes.index, first_row, lag)
    is_targets = scheduled_weights(is_market, is_schedule, model, config["risk_free"])
    is_daily = simulate(is_market, first_row, is_targets, execution)
    trials = run_robustness(is_market, is_schedule, first_row, is_bills, config, is_targets, is_daily)

    schedule = rebalance_schedule(dates, first_row, lag)
    if any(fill - signal != lag or dates[signal] >= dates[fill] for signal, fill in schedule):
        raise RuntimeError("Invalid signal-to-fill timing.")
    targets = scheduled_weights(market, schedule, model, config["risk_free"])
    daily_results = simulate(market, first_row, targets, execution)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], is_daily, check_exact=True)
    bills = gross_returns(market)[config["risk_free"]] - 1.0
    equal_weights = np.full(len(config["universe"]), 1.0 / len(config["universe"]))
    benchmark_daily = simulate(market, first_row, {fill: equal_weights for _, fill in schedule}, execution)
    official = period_metrics(daily_results, bills, is_end)
    benchmark = period_metrics(benchmark_daily, bills, is_end)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The official run requires simulated fills in both periods.")

    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": dates[first_row].date().isoformat(),
            "end": dates[-1].date().isoformat(),
            "is_end": dates[split_row - 1].date().isoformat(),
            "oos_start": dates[split_row].date().isoformat(),
        },
        **official,
        "benchmark": {"name": "same ETFs, monthly equal weights", **benchmark},
    }
    print(f"LOOK_AHEAD_CHECK: close signal, open sizing after {lag} session(s); IS prefix matched")
    print("LOOK_AHEAD_CHECK: no external releases; ex-date cash delayed; split-normalized units; IS-only sensitivity")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(official[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()

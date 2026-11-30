"""C259 research backtest for squared-Hellinger deviation and drawdown betas.

Paper: Rui Ding (2023), https://arxiv.org/abs/2302.00452
Related implementations consulted for methodology:
  skfolio (BSD-3-Clause): https://pypi.org/project/skfolio/
  https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py
  https://skfolio.org/generated/skfolio.optimization.DistributionallyRobustCVaR.html
  https://github.com/skfolio/skfolio/blob/main/LICENSE
  QuantConnect: https://www.quantconnect.com/docs/v2/writing-algorithms/optimization/walk-forward-optimization
  Related DRRP-W replication: https://github.com/ipo-lab/drrp_w
"""

import gzip
import json
import signal
from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, linprog


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ("Open", "Close", "Distributions", "Stock Splits")


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    hellinger_radius: float
    max_weight: float
    lag_sessions: int
    cost_bps: float
    slippage_bps: float
    initial_capital: float
    distribution_cash_lag_days: int

    def check(self, asset_count):
        if not isinstance(self.lookback_sessions, int) or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two.")
        if not 0 < self.hellinger_radius < 1:
            raise ValueError("hellinger_radius must be in (0, 1).")
        if not 1 / asset_count <= self.max_weight <= 1:
            raise ValueError("max_weight must allow a fully invested long-only allocation.")
        if not isinstance(self.lag_sessions, int) or self.lag_sessions < 1:
            raise ValueError("lag_sessions must be a positive integer.")
        if not 0 <= self.cost_bps or not 0 <= self.slippage_bps or self.friction >= 1:
            raise ValueError("Friction must be nonnegative and less than 100% per side.")
        if not np.isfinite(self.initial_capital) or not self.initial_capital > 0:
            raise ValueError("initial_capital must be positive and finite.")
        if not isinstance(self.distribution_cash_lag_days, int) or self.distribution_cash_lag_days < 1:
            raise ValueError("Distributions must settle after a positive integer number of days.")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def check_prices(prices, symbols, warmup_start, start, end):
    dates = prices.index
    if (
        dates.empty or dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing
        or not dates.equals(dates.normalize()) or (dates.day_of_week >= 5).any()
    ):
        raise ValueError("Invalid session index in yfinance data.")
    if not (warmup_start <= dates[0] <= warmup_start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("yfinance data do not cover the requested date range.")
    if not prices.columns.equals(pd.MultiIndex.from_product([PRICE_FIELDS, symbols])):
        raise ValueError("Missing or unexpected yfinance fields or symbols.")

    first_scored = dates.searchsorted(start)
    if first_scored < 1 or first_scored >= len(dates):
        raise ValueError("Need a session before the evaluation start and data during evaluation.")
    for symbol in symbols:
        # BIL can begin after warm-up starts. Its first scored return needs a prior close.
        valid_from = first_scored - 1 if symbol == symbols[-1] else 0
        series = prices.xs(symbol, axis=1, level=1).iloc[valid_from:]
        if not np.isfinite(series.to_numpy()).all() or not (series[["Open", "Close"]] > 0).all().all():
            raise ValueError(f"Missing or invalid OHLC/action input for {symbol}.")
        if (series[["Distributions", "Stock Splits"]] < 0).any().any():
            raise ValueError(f"Negative distributions or split ratios for {symbol}.")


def load_prices(symbols, warmup_start, start, end):
    CACHE.mkdir(exist_ok=True)
    start_text, end_text = warmup_start.date().isoformat(), end.date().isoformat()
    cache_path = CACHE / f"yf_ohlc_actions_v1_{start_text}_{end_text}_{'-'.join(symbols)}.csv.gz"
    if cache_path.exists():
        with gzip.open(cache_path, "rt", encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            if datetime.fromisoformat(fetched_at).utcoffset() is None:
                raise ValueError("The cached fetch timestamp needs a timezone.")
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        check_prices(prices, symbols, warmup_start, start, end)
        return prices, fetched_at

    # yfinance's temporary service cookies and timezone metadata are removed after the fetch.
    with TemporaryDirectory(dir=CACHE, prefix=".yf-") as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        daily = yf.download(
            symbols,
            start=start_text,
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            ignore_tz=True,
            keepna=True,
            threads=True,
            progress=False,
            timeout=15,
        )
    if daily is None or daily.empty:
        raise RuntimeError("yfinance returned no daily data.")

    distributions = daily["Dividends"].loc[:, symbols].copy()
    if "Capital Gains" in daily.columns.get_level_values(0):
        capital_gains = daily["Capital Gains"].reindex(columns=symbols).fillna(0.0)
        distributions += capital_gains
    prices = pd.concat({
        "Open": daily["Open"].loc[:, symbols],
        "Close": daily["Close"].loc[:, symbols],
        "Distributions": distributions,
        "Stock Splits": daily["Stock Splits"].loc[:, symbols],
    }, axis=1)
    check_prices(prices, symbols, warmup_start, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with NamedTemporaryFile(dir=CACHE, prefix=".prices-", delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as stream:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream)
        temp_path.replace(cache_path)
    finally:
        temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def hellinger_probabilities(loss, radius):
    """Maximize weighted loss in the paper's squared-Hellinger ball."""
    gaps = loss.max() - loss
    worst = gaps == 0
    # The closest probability distribution supported only on maxima is uniform there.
    if radius >= 1 - np.sqrt(worst.mean()):
        return worst.astype(float) / worst.sum()

    gaps /= gaps.max()

    def scaled_inverse(distance):
        # The common scale cancels in q. This form stays finite at distance zero.
        return np.divide(distance, distance + gaps, out=np.ones_like(gaps), where=~worst)

    def radius_error(distance):
        ratios = scaled_inverse(distance)
        affinity = ratios.mean() / np.sqrt(np.mean(ratios ** 2))
        return 1 - affinity - radius

    # KKT gives q proportional to 1/(maximum loss + distance - loss)^2.
    distance = brentq(radius_error, 0.0, 1.0 / radius, xtol=1e-14)
    weights = scaled_inverse(distance) ** 2
    return weights / weights.sum()


def stress_betas(window, radius):
    """Last column is the market proxy. Other columns are the allocation universe."""
    deviations = window.mean(axis=0) - window
    cumulative = np.vstack((np.zeros(window.shape[1]), window.cumsum(axis=0)))
    market_path = cumulative[:, -1]
    is_peak = market_path == np.maximum.accumulate(market_path)
    peak_positions = np.maximum.accumulate(np.where(is_peak, np.arange(len(market_path)), 0))
    # Use the same last market peak for every asset. The return on the peak day is excluded.
    drawdowns = cumulative[peak_positions[1:]] - cumulative[1:]

    beta_rows = []
    for scenarios in (deviations, drawdowns):
        market_losses = scenarios[:, -1]
        probabilities = hellinger_probabilities(market_losses, radius)
        market_risk = probabilities @ market_losses
        if market_risk > 1e-12:
            beta_rows.append((probabilities @ scenarios[:, :-1]) / market_risk)
    return np.array(beta_rows)


def allocate(window, params):
    asset_count = window.shape[1] - 1
    betas = stress_betas(window, params.hellinger_radius)
    if not betas.size:
        return np.full(asset_count, 1 / asset_count)

    # Minimize z with one inequality beta @ weights <= z per stress definition.
    result = linprog(
        c=np.r_[np.zeros(asset_count), 1.0],
        A_ub=np.column_stack((betas, -np.ones(len(betas)))),
        b_ub=np.zeros(len(betas)),
        A_eq=np.array([np.r_[np.ones(asset_count), 0.0]]),
        b_eq=np.array([1.0]),
        bounds=[(0.0, params.max_weight)] * asset_count + [(None, None)],
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"Beta minimization failed ({result.message}).")
    weights = result.x[:-1]
    if (
        not np.isfinite(weights).all() or abs(weights.sum() - 1) > 1e-8
        or (weights < -1e-8).any() or (weights > params.max_weight + 1e-8).any()
    ):
        raise RuntimeError("Beta minimization returned infeasible weights.")
    weights = np.clip(weights, 0.0, params.max_weight)
    return weights / weights.sum()


def monthly_targets(total_returns, start, params):
    sessions = total_returns.index
    months = sessions.to_period("M")
    values = total_returns.to_numpy()
    targets = {}
    for signal_pos in np.flatnonzero(months[1:] != months[:-1]) + 1:
        fill_pos = signal_pos + params.lag_sessions
        if sessions[signal_pos] < start or fill_pos >= len(sessions):
            continue
        window = values[signal_pos - params.lookback_sessions + 1:signal_pos + 1]
        if len(window) != params.lookback_sessions or not np.isfinite(window).all():
            raise ValueError(f"Insufficient signal history on {sessions[signal_pos].date()}.")
        targets[sessions[fill_pos]] = (sessions[signal_pos], allocate(window, params))
    return targets


def rebalance(positions, cash, opening_prices, weights, friction):
    current_values = positions * opening_prices
    deployable = cash + current_values.sum()
    current_fractions = current_values / deployable

    def budget_error(invested_fraction):
        traded_fraction = np.abs(weights * invested_fraction - current_fractions).sum()
        return invested_fraction + friction * traded_fraction - (1 - 1e-9)

    # The small reserve covers numerical rounding. Solve using opening values only.
    invested_fraction = brentq(budget_error, 0.0, 1.0, xtol=1e-13)
    changes = weights * (invested_fraction * deployable) - current_values
    changes[np.abs(changes) < 1e-12 * deployable] = 0.0
    gross_traded = np.abs(changes).sum()
    remaining_cash = cash - changes.sum() - friction * gross_traded
    if remaining_cash < 0:
        raise RuntimeError("Rebalance would leave negative cash.")
    positions = (current_values + changes) / opening_prices
    return positions, remaining_cash, gross_traded, np.count_nonzero(changes)


def simulate(prices, symbols, targets, params):
    opens = prices["Open"].loc[:, symbols].to_numpy()
    closes = prices["Close"].loc[:, symbols].to_numpy()
    distributions = prices["Distributions"].loc[:, symbols].to_numpy()
    cash_delay = pd.Timedelta(days=params.distribution_cash_lag_days)
    positions = np.zeros(len(symbols))
    cash = previous_value = params.initial_capital
    pending_payments = deque()
    unpaid = 0.0
    rows = []

    for row, session in enumerate(prices.index):
        while pending_payments and pending_payments[0][0] <= session:
            _, payment = pending_payments.popleft()
            cash += payment
            unpaid -= payment

        # Ex-date distributions belong to the positions carried overnight.
        earned = positions @ distributions[row]
        if earned > 0:
            pending_payments.append((session + cash_delay, earned))
            unpaid += earned

        gross_turnover = 0.0
        n_trades = 0
        if session in targets:
            signal_date, weights = targets[session]
            if signal_date is not None and signal_date >= session:
                raise RuntimeError("A signal and its execution must be on different sessions.")
            opening_value = cash + unpaid + positions @ opens[row]
            positions, cash, gross_traded, n_trades = rebalance(
                positions, cash, opens[row], weights, params.friction,
            )
            gross_turnover = gross_traded / opening_value

        closing_value = cash + unpaid + positions @ closes[row]
        rows.append((closing_value / previous_value - 1, gross_turnover, n_trades, cash))
        previous_value = closing_value

    return pd.DataFrame(rows, index=prices.index, columns=["return", "turnover", "n_trades", "cash"])


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("A scoring period needs at least two sessions and aligned BIL returns.")
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(annualizer * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1)),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, oos_start):
    in_sample = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free_returns),
        "oos": metrics(daily_results.loc[~in_sample], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free_proxy]
    if not universe or len(set(symbols)) != len(symbols):
        raise ValueError("Provide unique universe, benchmark and risk-free symbols.")
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    warmup_start, start, is_end, oos_start, end = (
        dates[key] for key in ("warmup_start", "start", "is_end", "oos_start", "end")
    )
    if not (warmup_start < start < is_end < oos_start < end
            and oos_start == is_end + pd.Timedelta(days=1)):
        raise ValueError("Dates must define contiguous IS and OOS periods after warm-up.")

    official = Parameters(**config["model"], **config["execution"])
    official.check(len(universe))
    prices, fetched_at = load_prices(symbols, warmup_start, start, end)
    total_returns = (prices["Close"] + prices["Distributions"]) / prices["Close"].shift(1) - 1
    risk_free_returns = total_returns[risk_free_proxy]
    signal_returns = total_returns[[*universe, benchmark]]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; explicit ex-date distributions")

    print("ROBUSTNESS (IS only, fixed official parameters)")
    trials = 1
    seen = {official}
    for case in config["robustness"]:
        alternative = replace(official, **{key: value for key, value in case.items() if key != "label"})
        alternative.check(len(universe))
        if alternative in seen:
            raise ValueError(f"Duplicate parameter combination ({case['label']}).")
        seen.add(alternative)
        targets = monthly_targets(signal_returns.loc[:is_end], start, alternative)
        sensitivity = simulate(prices.loc[start:is_end], universe, targets, alternative)
        print(case["label"], json.dumps(metrics(sensitivity, risk_free_returns.loc[:is_end]), allow_nan=False))
        trials += 1

    targets = monthly_targets(signal_returns, start, official)
    if any(prices.index.get_loc(fill) - prices.index.get_loc(source) != official.lag_sessions
           for fill, (source, _) in targets.items()):
        raise RuntimeError("Signal lag differs from the configured session lag.")
    score_prices = prices.loc[start:end]
    daily_results = simulate(score_prices, universe, targets, official)
    benchmark_targets = {score_prices.index[0]: (None, np.ones(1))}
    benchmark_results = simulate(score_prices, [benchmark], benchmark_targets, official)
    strategy_periods = period_metrics(daily_results, risk_free_returns, oos_start)
    benchmark_periods = period_metrics(benchmark_results, risk_free_returns, oos_start)
    if strategy_periods["is"]["n_trades"] <= 0 or strategy_periods["oos"]["n_trades"] <= 0:
        raise RuntimeError("The official run must produce fills in both scoring periods.")

    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"EXECUTION_CHECK: {len(targets)} scheduled rebalances; minimum cash {daily_results['cash'].min():.10f}")
    print("LOOK_AHEAD_CHECK: trailing closes; lagged open sizing; ex-date actions; IS-only sensitivity")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "warmup_start": prices.index[0].date().isoformat(),
            "start": score_prices.index[0].date().isoformat(),
            "is_end": score_prices.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": score_prices.loc[oos_start:].index[0].date().isoformat(),
            "end": score_prices.index[-1].date().isoformat(),
        },
        **strategy_periods,
        "benchmark": {"name": f"{benchmark} buy and hold", **benchmark_periods},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

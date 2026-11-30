"""Rolling constrained worst-day portfolio optimization for public ETF data.

Paper: Albert Dorador (2024), Constrained Max Drawdown: a Fast and Robust
Portfolio Optimization Approach, https://arxiv.org/abs/2401.02601 (CC BY-NC-SA 4.0).
Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/.

References read for comparison; the implementation is independent:
Riskfolio-Lib (BSD-3-Clause), WR and MDD formulations:
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
NMOF (GPL-3.0-only), maxMinR:
https://github.com/cran/NMOF/blob/master/R/portfolio.R#L620
https://cloud.r-project.org/web/packages/NMOF/index.html
Author page and replication index (no public code license listed):
https://adc-trust-ai.github.io/publications/2024-01-05-MaxDrawdown
https://paperswithbacktest.com/strategies/constrained-max-drawdown-a-fast-and-robust-portfolio-optimization-approach
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
import yaml


ROOT = Path(__file__).parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    min_weight: float
    max_weight: float
    solver_seconds: float


@dataclass(frozen=True)
class Market:
    overnight: pd.DataFrame
    intraday: pd.DataFrame

    def through(self, cutoff):
        return Market(self.overnight.loc[:cutoff], self.intraday.loc[:cutoff])


# --- DATA FETCH (network) ---
def download_yahoo(tickers, start, end, cache_dir):
    import yfinance as yf
    from yfinance._http import new_session

    allowed_hosts = {"finance.yahoo.com", "query1.finance.yahoo.com", "query2.finance.yahoo.com"}
    request_deadline = monotonic() + 90.0
    with TemporaryDirectory(dir=cache_dir) as client_cache, new_session() as session:
        yf.set_tz_cache_location(client_cache)
        send = session.request

        def finance_only(method, url, *args, **kwargs):
            scheme, _, remainder = url.partition("://")
            if scheme != "https" or remainder.partition("/")[0] not in allowed_hosts:
                # yfinance can fetch the public chart without a separate cookie host.
                raise PermissionError("Only Yahoo Finance hosts are allowed")
            remaining = request_deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError("Yahoo Finance download deadline elapsed")
            kwargs["timeout"] = min(remaining, kwargs.get("timeout") or 8.0)
            kwargs["allow_redirects"] = False
            return send(method, url, *args, **kwargs)

        session.request = finance_only
        return yf.download(
            list(tickers), start=start, end=end + pd.Timedelta(days=1), interval="1d",
            actions=True, auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
            multi_level_index=True, progress=False, threads=False, timeout=8, session=session,
        )


def load_raw_data(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    signature = sha256(",".join(sorted(tickers)).encode()).hexdigest()[:12]
    snapshot = cache_dir / f"yahoo_daily_actions_{start.date()}_{end.date()}_{signature}.csv"
    marker = b"# fetched_at="
    if not snapshot.is_file():
        raw = download_yahoo(tickers, start, end, cache_dir)
        if raw is None or raw.empty or "Close" not in raw.columns.get_level_values(0):
            raise RuntimeError("Yahoo Finance returned no daily price table")
        if not raw["Close"].reindex(columns=tickers).notna().any().all():
            raise RuntimeError("Yahoo Finance did not return every requested ticker")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Preserve the CSV serialization of the raw yfinance table before any transformation.
        payload = marker + fetched_at.encode() + b"\n" + raw.to_csv().encode()
        with NamedTemporaryFile(dir=cache_dir, suffix=".part", delete=False) as pending:
            path = Path(pending.name)
            try:
                pending.write(payload)
                pending.close()
                path.replace(snapshot)
            finally:
                path.unlink(missing_ok=True)

    with snapshot.open("rb") as source:
        header = source.readline()
        if not header.startswith(marker):
            raise ValueError(f"Missing fetch timestamp in {snapshot.name}")
        fetched_at = header[len(marker):].decode().strip()
        if datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError("The data fetch timestamp must include a timezone")
        raw = pd.read_csv(
            BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=[0],
        )
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, tickers, benchmark, data_start, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique or raw.index.hasnans:
        raise ValueError("The Yahoo snapshot requires distinct trading dates")
    raw = raw.sort_index().loc[data_start:end]
    observed_opens = raw["Open"].loc[:, tickers].notna()
    if (observed_opens.any(axis=1) & ~observed_opens[benchmark]).any():
        raise ValueError("A Yahoo quote date is missing the benchmark open")
    dates = raw.index[observed_opens[benchmark]]
    calendar_margin = pd.Timedelta(days=7)
    if (dates.empty or dates[0] > data_start + calendar_margin
            or dates[-1] < end - calendar_margin):
        raise ValueError("The Yahoo snapshot does not cover the configured dates")

    opens = raw["Open"].loc[dates, tickers]
    closes = raw["Close"].loc[dates, tickers]
    for label, quotes in (("open", opens), ("close", closes)):
        prices = quotes.to_numpy()
        if not (np.isfinite(prices) & (prices > 0)).all():
            raise ValueError(f"Missing or nonpositive {label} on the benchmark calendar")

    payouts = raw["Dividends"].loc[dates, tickers].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        capital_gains = raw["Capital Gains"].reindex(index=dates, columns=tickers).fillna(0.0)
        payouts += capital_gains
    if not (np.isfinite(payouts.to_numpy()) & (payouts.to_numpy() >= 0)).all():
        raise ValueError("Missing or negative distribution amount on a quote date")

    # Yahoo normalizes opens, closes and distributions for splits on the same basis.
    # A distribution belongs to the position carried into its ex-date open.
    return Market((opens + payouts) / closes.shift(1), closes / opens)


def optimize_weights(returns, model, deadline):
    """Maximize the worst scenario subject to a trailing equal-weight return floor."""
    # Use percentage weights and a basis-point objective to keep solver tolerances small.
    scenarios = 100.0 * returns
    n_assets = scenarios.shape[1]
    means = scenarios.mean(axis=0)
    mean_floor = 100.0 * means.mean()
    worst_day_column = -np.ones(len(scenarios))
    scenario_rows = np.column_stack((scenarios, worst_day_column))
    budget_row = np.r_[np.ones(n_assets), 0.0]
    mean_row = np.r_[means, 0.0]
    bounds = Bounds(np.r_[np.full(n_assets, 100.0 * model.min_weight), -np.inf],
                    np.r_[np.full(n_assets, 100.0 * model.max_weight), np.inf])
    restrictions = LinearConstraint(
        np.vstack((scenario_rows, budget_row, mean_row)),
        np.r_[np.zeros(len(scenarios)), 100.0, mean_floor],
        np.r_[np.full(len(scenarios), np.inf), 100.0, np.inf],
    )
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise TimeoutError("Backtest time budget elapsed")
    result = milp(
        np.r_[np.zeros(n_assets), -1.0], integrality=np.r_[np.full(n_assets, 2), 0],
        bounds=bounds, constraints=restrictions,
        options={"time_limit": min(model.solver_seconds, remaining), "mip_rel_gap": 1e-7},
    )
    if not result.success:
        raise RuntimeError(result.message)

    weights = result.x[:n_assets] / 100.0
    weights[np.abs(weights) < 1e-8] = 0.0
    active = weights[weights != 0.0]
    if (not np.isfinite(weights).all() or abs(weights.sum() - 1.0) > 1e-7
            or (active < model.min_weight - 1e-7).any()
            or (active > model.max_weight + 1e-7).any()
            or 100.0 * (means @ weights) < mean_floor - 1e-6
            or 100.0 * (scenarios @ weights).min() < result.x[-1] - 1e-5):
        raise RuntimeError("Solver returned weights outside the portfolio constraints")
    return weights / weights.sum()


def fit_targets(returns, start, model, lag, deadline):
    dates = returns.index
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    targets = {}
    for fill_row in first_sessions:
        fill_date = dates[fill_row]
        if fill_date < start:
            continue
        signal_row = fill_row - lag
        first_row = signal_row + 1 - model.lookback_sessions
        # First usable return requires the previous close.
        if first_row < 1:
            raise ValueError(f"Insufficient history before {fill_date.date()}")
        window = returns.iloc[first_row:signal_row + 1]
        if window.index[-1] >= fill_date or not np.isfinite(window.to_numpy()).all():
            raise ValueError(f"Invalid signal window for {fill_date.date()}")
        try:
            targets[fill_date] = optimize_weights(window.to_numpy(), model, deadline)
        except RuntimeError as error:
            raise RuntimeError(f"Weight solve failed for {fill_date.date()}: {error}") from error
    return targets


def fill_at_open(positions, cash, target, fee_rate):
    """Fund target open notionals and costs from current open equity."""
    opening_value = positions.sum() + cash
    # Solve v + fee * sum(abs(v * target - positions)) = opening_value.
    # The left side is monotone for fee < 1 and unit-sum, long-only targets.
    lower, upper = 0.0, opening_value
    for _ in range(52):
        middle = (lower + upper) / 2.0
        gross_traded = np.abs(middle * target - positions).sum()
        if middle + fee_rate * gross_traded <= opening_value:
            lower = middle
        else:
            upper = middle

    filled = lower * target
    amounts = np.abs(filled - positions)
    gross_traded = amounts.sum()
    remaining_cash = opening_value - (filled.sum() + fee_rate * gross_traded)
    if remaining_cash < -1e-12 * opening_value:
        raise RuntimeError("A rebalance exceeds its opening funds")
    trades = int(np.count_nonzero(amounts > 1e-9 * opening_value))
    return filled, max(remaining_cash, 0.0), gross_traded / opening_value, trades


def simulate(market, start, targets, fee_rate):
    overnight = market.overnight.loc[start:]
    intraday = market.intraday.loc[start:].to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    rows = []
    for date, open_relative, close_relative in zip(overnight.index, overnight.to_numpy(), intraday):
        positions *= open_relative
        turnover = 0.0
        trades = 0
        target = targets.get(date)
        if target is not None:
            positions, cash, turnover, trades = fill_at_open(positions, cash, target, fee_rate)
        positions *= close_relative
        closing_value = positions.sum() + cash
        rows.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def sharpe(returns):
    daily_vol = returns.std(ddof=1)
    if not daily_vol > 0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / daily_vol)


def metrics(daily_results, bill_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reporting period needs at least two sessions")
    values = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - bill_returns.loc[returns.index]),
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1.0).min()),
        "total_return": float(values[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    deadline = monotonic() + 13.0 * 60.0
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    data_start, start, is_end, end = (pd.Timestamp(config[key])
                                      for key in ("data_start", "start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("The configuration needs ordered preload, start, IS end and end dates")

    universe = config["universe"]
    benchmark, bill = config["benchmark"], config["risk_free_proxy"]
    tickers = list(dict.fromkeys([*universe, benchmark, bill]))
    if (len(universe) < 2 or len(set(universe)) != len(universe) or bill in universe
            or bill == benchmark or not all(re.fullmatch(r"[A-Z]{1,5}", t) for t in tickers)):
        raise ValueError("Set distinct US ETF tickers and a separate BIL comparison series")
    model = Model(**config["model"])
    lag = config["execution"]["lag_sessions"]
    cost_bps = float(config["execution"]["cost_bps"])
    slippage_bps = float(config["execution"]["slippage_bps"])
    fee_rate = (cost_bps + slippage_bps) / 10_000.0
    sensitivity = config["robustness"]
    high_fee_rate = fee_rate * sensitivity["higher_cost_multiplier"]
    if (type(lag) is not int or lag < 1 or not (cost_bps >= 0 and slippage_bps >= 0)
            or not 0 <= fee_rate < high_fee_rate < 1):
        raise ValueError("Use a positive session lag and nonnegative, increasing execution frictions")

    variants = [
        (f"LOOKBACK_{length}", replace(model, lookback_sessions=length))
        for length in sensitivity["lookback_sessions"]
    ] + [
        (f"MIN_WEIGHT_{weight:g}", replace(model, min_weight=weight))
        for weight in sensitivity["min_weights"]
    ]
    all_models = [model, *(variant for _, variant in variants)]
    if len(set(all_models)) != len(all_models):
        raise ValueError("Sensitivity settings must differ from the base and each other")
    for spec in all_models:
        if (type(spec.lookback_sessions) is not int or spec.lookback_sessions < 2
                or not 0 <= spec.min_weight <= 1.0 / len(universe) <= spec.max_weight <= 1
                or not 0 < spec.solver_seconds <= 5):
            raise ValueError("Use a valid rolling window, weight bounds and solver time limit")

    raw, fetched_at = load_raw_data(tickers, data_start, end)
    market = prepare_market(raw, tickers, benchmark, data_start, end)
    total_returns = market.overnight * market.intraday - 1.0
    bill_returns = total_returns[bill]
    scenarios = total_returns.loc[:, universe]
    strategy_market = Market(market.overnight.loc[:, universe], market.intraday.loc[:, universe])
    is_scenarios = scenarios.loc[:is_end]
    is_market = strategy_market.through(is_end)
    is_bill_returns = bill_returns.loc[:is_end]
    is_targets = fit_targets(is_scenarios, start, model, lag, deadline)
    if not is_targets:
        raise ValueError("The in-sample period has no strategy entry")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized open/close, ex-date open reinvestment")
    print("ROBUSTNESS IS_ONLY")
    trials = 1
    for name, variant in variants:
        changed = fit_targets(is_scenarios, start, variant, lag, deadline)
        evaluated = simulate(is_market, start, changed, fee_rate)
        print(f"{name}: {json.dumps(metrics(evaluated, is_bill_returns), allow_nan=False)}")
        trials += 1
    stress = simulate(is_market, start, is_targets, high_fee_rate)
    print(f"HIGHER_COST: {json.dumps(metrics(stress, is_bill_returns), allow_nan=False)}")
    trials += 1

    oos_targets = fit_targets(scenarios, is_end + pd.Timedelta(days=1), model, lag, deadline)
    official_targets = is_targets | oos_targets
    official = simulate(strategy_market, start, official_targets, fee_rate)
    benchmark_market = Market(market.overnight.loc[:, [benchmark]], market.intraday.loc[:, [benchmark]])
    baseline = simulate(benchmark_market, start, {min(official_targets): np.ones(1)}, fee_rate)
    masks = {"is": official.index <= is_end, "oos": official.index > is_end, "full": slice(None)}
    official_metrics = {name: metrics(official.loc[mask], bill_returns) for name, mask in masks.items()}
    baseline_metrics = {name: metrics(baseline.loc[mask], bill_returns) for name, mask in masks.items()}
    if min(official_metrics["is"]["n_trades"], official_metrics["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Expected actual strategy trades in IS and OOS")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: prior-close windows, lagged fills, ex-date actions, and IS-only sensitivity")
    for name in masks:
        print(f"{name.upper()}: {json.dumps(official_metrics[name], allow_nan=False)}")
        print(f"BENCHMARK {name.upper()} ({benchmark}): {json.dumps(baseline_metrics[name], allow_nan=False)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(), "end": official.index[-1].date().isoformat()},
        **official_metrics,
        "benchmark": baseline_metrics["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

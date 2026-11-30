"""Weekly cross-asset momentum with a rolling common-mode penalty.

Paper and equations (CC BY 4.0): https://arxiv.org/abs/2611.03453
Full text: https://arxiv.org/html/2611.03453v1
Related research, consulted for ideas without copying code:
GTAA (MIT): https://github.com/patrickspencer/gtaa
https://raw.githubusercontent.com/patrickspencer/gtaa/main/gtaa/signals.py
https://raw.githubusercontent.com/patrickspencer/gtaa/main/gtaa/backtest.py
Tactical Asset Allocation (MIT per README): https://github.com/zulfayqar-khan/tactical-asset-allocation
https://raw.githubusercontent.com/zulfayqar-khan/tactical-asset-allocation/master/features/engineering.py
https://raw.githubusercontent.com/zulfayqar-khan/tactical-asset-allocation/master/backtesting/engine.py
QuantConnect tutorial: https://www.quantconnect.com/research/15338/asset-class-momentum/
skfolio (BSD-3-Clause): https://pypi.org/project/skfolio/
Related experiment: https://aiquantforge.com/articles/penalize-the-common-trade-a-collision-aware-layer-for-learned-portfolios
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and distribution-adjusted daily open and close"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    momentum_weeks: int
    covariance_weeks: int
    penalty: float
    top_n: int
    use_volatility: bool = False


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    request = json.dumps([PRICE_ADJUSTMENT, tickers, start.date().isoformat(),
                          end_exclusive.date().isoformat()])
    key = sha256(request.encode()).hexdigest()[:16]
    path = CACHE / f"yahoo_adjusted_{key}.csv"
    fields = pd.MultiIndex.from_product([["Open", "Close"], tickers])
    from_cache = path.exists()
    if from_cache:
        with path.open(encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=CACHE, prefix="request_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            bars = yf.download(
                tickers, start=start.date().isoformat(), end=end_exclusive.date().isoformat(),
                interval="1d", auto_adjust=True, repair=False, ignore_tz=True,
                progress=False, threads=4, timeout=12, multi_level_index=True,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if bars is None or bars.empty or not fields.isin(bars.columns).all():
        raise RuntimeError("Yahoo Finance did not supply all configured open and close series.")
    bars = bars.loc[:, fields].sort_index()
    if (not isinstance(bars.index, pd.DatetimeIndex) or bars.index.has_duplicates
            or bars.index.hasnans or not start <= bars.index[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=4) <= bars.index[-1] <= end):
        raise RuntimeError("Yahoo Finance dates do not cover the requested range.")
    values = bars.to_numpy()
    invalid = ~np.isfinite(values) | (values <= 0.0)
    if invalid.any():
        row, col = np.argwhere(invalid)[0]
        raise RuntimeError(f"Invalid {fields[col]} price on {bars.index[row].date()}.")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise RuntimeError("The price cache requires a download timestamp with a timezone.")

    if not from_cache:
        with NamedTemporaryFile(dir=CACHE, mode="w", encoding="utf-8", delete=False) as target:
            temporary_path = Path(target.name)
        try:
            with temporary_path.open("w", encoding="utf-8") as target:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(target, index_label="Date")
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return bars, fetched_at, sha256(path.read_bytes()).hexdigest()


def cross_section_z(values):
    spread = values.std()
    return (values - values.mean()) / spread if spread > 1e-12 else np.zeros_like(values)


def make_targets(closes, start, model, lag_sessions):
    sessions = closes.index
    # W-FRI uses the actual last session's close. A Friday holiday leaves
    # the signal at the Friday boundary and the fill in the following week.
    weekly_closes = closes.resample("W-FRI").last().loc[:sessions[-1]]
    if weekly_closes.isna().any().any():
        raise RuntimeError("The price panel contains an empty completed week.")
    warmup = max(model.covariance_weeks, model.momentum_weeks)
    if (weekly_closes.index < start).sum() <= warmup:
        raise RuntimeError("Insufficient completed weeks before the strategy start.")
    prices = weekly_closes.to_numpy()
    weekly_returns = prices[1:] / prices[:-1] - 1.0
    fill_rows = sessions.searchsorted(weekly_closes.index, side="right") + lag_sessions - 1
    start_row = sessions.searchsorted(start)

    targets = {}
    for week in range(warmup, len(weekly_closes)):
        fill_row = fill_rows[week]
        if not start_row <= fill_row < len(sessions):
            continue
        momentum = prices[week] / prices[week - model.momentum_weeks] - 1.0
        scores = cross_section_z(momentum)
        if model.penalty:
            trailing = weekly_returns[week - model.covariance_weeks:week]
            if model.use_volatility:
                exposure = trailing.std(axis=0, ddof=1)
            else:
                covariance = np.cov(trailing, rowvar=False)
                _, eigenvectors = np.linalg.eigh(covariance)
                exposure = np.abs(eigenvectors[:, -1])
            scores -= model.penalty * cross_section_z(exposure)
        selected = np.argsort(-scores, kind="stable")[:model.top_n]
        weights = np.zeros(closes.shape[1])
        weights[selected] = 1.0 / model.top_n
        targets[sessions[fill_row]] = weights
    return targets


def fund_rebalance(open_positions, cash, target, cost_rate, slippage_rate):
    pre_trade_value = open_positions.sum() + cash
    low, high = 0.0, pre_trade_value
    total_rate = cost_rate + slippage_rate
    # Solve deployed + costs = pre-trade value from the affordable side.
    # Buys are financed by available cash and sales marked at this open.
    for _ in range(48):
        deployed = (low + high) / 2.0
        proposed = deployed * target
        traded = np.abs(proposed - open_positions).sum()
        if proposed.sum() - pre_trade_value + total_rate * traded <= 0.0:
            low = deployed
        else:
            high = deployed
    new_positions = low * target
    changes = np.abs(new_positions - open_positions)
    traded = changes.sum()
    fees = cost_rate * traded
    slippage = slippage_rate * traded
    cash = (pre_trade_value - new_positions.sum()) - (fees + slippage)
    if cash < -1e-12 * pre_trade_value:
        raise RuntimeError("Rebalance exceeded available funds.")
    trade_count = np.count_nonzero(changes > 1e-12 * pre_trade_value)
    return new_positions, max(cash, 0.0), traded / pre_trade_value, trade_count


def simulate(opens, closes, targets, start, cost_rate, slippage_rate):
    sessions = closes.index
    first = sessions.searchsorted(start)
    if not 0 < first < len(sessions):
        raise ValueError("Simulation requires both a prior close and sessions to evaluate.")
    open_values, close_values = opens.to_numpy(), closes.to_numpy()
    positions = np.zeros(closes.shape[1])
    cash, previous_value = 1.0, 1.0
    daily_rows = []
    for row in range(first, len(sessions)):
        # Existing positions earn the overnight return before any rebalance.
        positions = positions * (open_values[row] / close_values[row - 1])
        traded, trade_count = 0.0, 0
        target = targets.get(sessions[row])
        if target is not None:
            positions, cash, traded, trade_count = fund_rebalance(
                positions, cash, target, cost_rate, slippage_rate,
            )
        # The fill-day close enters here, after the sizing decision.
        positions = positions * (close_values[row] / open_values[row])
        value = positions.sum() + cash
        daily_rows.append((value / previous_value - 1.0, traded, trade_count))
        previous_value = value
    return pd.DataFrame(daily_rows, index=sessions[first:],
                        columns=["return", "traded_fraction", "n_trades"])


def run_model(bars, universe, start, model, execution):
    lag_sessions = execution["lag_sessions"]
    cost_rate = execution["cost_bps"] / 10_000.0
    slippage_rate = execution["slippage_bps"] / 10_000.0
    if (not isinstance(lag_sessions, int) or lag_sessions < 1
            or not (0 <= cost_rate and 0 <= slippage_rate and cost_rate + slippage_rate < 1)):
        raise ValueError("Use a positive session lag and nonnegative proportional trading costs below 100%.")
    if (min(model.momentum_weeks, model.covariance_weeks) < 2
            or not 1 <= model.top_n <= len(universe) or not 0 <= model.penalty < np.inf):
        raise ValueError("Invalid lookback, portfolio breadth, or penalty.")
    closes = bars["Close"][universe]
    opens = bars["Open"][universe]
    targets = make_targets(closes, start, model, lag_sessions)
    return simulate(opens, closes, targets, start, cost_rate, slippage_rate)


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each metrics period needs at least two sessions.")
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    annualizer = SESSIONS_PER_YEAR ** 0.5
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0.0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0.0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["traded_fraction"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def summarize(daily_results, cash_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], cash_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    risk_free = config["risk_free_proxy"]
    if len(set(universe)) < 2 or len(universe) != len(set(universe)) or risk_free in universe:
        raise ValueError("Use a unique risky universe and a separate cash proxy.")
    dates = {name: pd.Timestamp(date) for name, date in config["dates"].items()}
    price_start, start, is_end, end = (dates[k] for k in ("price_start", "start", "is_end", "end"))
    if not price_start < start <= is_end < end:
        raise ValueError("Dates must provide ordered warmup, IS and OOS periods.")
    model = Model(**config["model"])
    execution = config["execution"]
    bars, fetched_at, price_hash = load_prices(universe + [risk_free], price_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"DATA_SHA256: {price_hash}")

    cash_close = bars["Close"][risk_free]
    cash_returns = cash_close.pct_change().loc[start:].copy()
    first_date = cash_returns.index[0]
    cash_returns.iloc[0] = cash_close.loc[first_date] / bars.loc[first_date, ("Open", risk_free)] - 1.0

    # Sensitivities can access only the IS price and cash-return slices.
    robustness = config["robustness"]
    cases = [(f"penalty={x:g}", replace(model, penalty=x), execution)
             for x in robustness["penalties"]]
    cases += [(f"covariance_weeks={x}", replace(model, covariance_weeks=x), execution)
              for x in robustness["covariance_weeks"]]
    higher_cost = robustness["higher_cost_bps"]
    cases += [
        (f"cost_bps={higher_cost:g}", model, {**execution, "cost_bps": higher_cost}),
        ("trailing_volatility_penalty", replace(model, use_volatility=True), execution),
    ]
    print("ROBUSTNESS (IS ONLY)")
    trial_count = 0
    for label, case_model, case_execution in cases:
        case_results = run_model(bars.loc[:is_end], universe, start, case_model, case_execution)
        trial_count += 1
        print(f"  {label}: {json.dumps(metrics(case_results, cash_returns.loc[:is_end]), allow_nan=False)}")

    daily_results = run_model(bars, universe, start, model, execution)
    benchmark = run_model(bars, universe, start, replace(model, penalty=0.0), execution)
    trial_count += 2
    results = summarize(daily_results, cash_returns, is_end)
    baseline = summarize(benchmark, cash_returns, is_end)
    if any(period["n_trades"] == 0 for period in results.values()):
        raise RuntimeError("The strategy must generate simulated trades in each reported period.")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()} (unpenalized momentum): {json.dumps(baseline[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测 | pending review")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": first_date.date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": "unpenalized_momentum", **baseline["full"], **baseline},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()
    signal.alarm(0)

"""Rolling cross-asset allocation using the paper's CRRA information projection.

Bo-Yu Yang and Michael Gastpar (2026), Sections III–V and Appendix B
https://arxiv.org/abs/2605.03184
https://arxiv.org/html/2605.03184v2
Author publication list checked for replication code
https://yang-bo-yu.github.io/publications/pub.html

Related implementations consulted for their ideas. This code is original.
Marigold/universal-portfolios, BCRP (Feedback MIT License)
https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/bcrp.py
https://github.com/Marigold/universal-portfolios/blob/master/universal/tools.py
https://pypi.org/project/universal-portfolios/
azapy, KellyEngine (GPL-3.0)
https://github.com/Mircea-MMXXI/azapy/blob/main/azapy/Engines/KellyEngine.py
https://pypi.org/project/azapy/
"""

from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
REQUIRED_FIELDS = ["Open", "Close", "Dividends", "Stock Splits"]
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized quotes and forward total-return "
    "units with ex-date distributions reinvested at the open"
)


def load_bars(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    request = (tickers, start_text, end_exclusive, "daily_splits_and_distributions_v1")
    digest = sha256(json.dumps(request).encode()).hexdigest()[:16]
    snapshot = CACHE / f"yfinance_{digest}.csv.gz"
    is_cached = snapshot.exists()
    if is_cached:
        with gzip.open(snapshot, "rt", encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    else:
        with TemporaryDirectory(dir=CACHE, prefix="quote_request_") as scratch:
            yf.set_tz_cache_location(scratch)
            bars = yf.download(
                tickers, start=start_text, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                threads=False, timeout=12, ignore_tz=True, multi_level_index=True,
                progress=False,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, tickers])
    if bars.empty or not required.isin(bars.columns).all():
        raise RuntimeError(f"Incomplete yfinance response for {', '.join(tickers)}.")
    fields = REQUIRED_FIELDS + ["Capital Gains"]
    bars = bars.reindex(columns=pd.MultiIndex.from_product([fields, tickers])).sort_index()
    bars["Capital Gains"] = bars["Capital Gains"].fillna(0.0)
    dates = bars.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates or dates.hasnans
            or not start <= dates[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise RuntimeError("yfinance dates do not cover the requested range.")
    for field in fields:
        values = bars[field].to_numpy()
        invalid = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            invalid |= values == 0
        if invalid.any():
            session, symbol = np.argwhere(invalid)[0]
            raise RuntimeError(f"Invalid {field} for {tickers[symbol]} on {dates[session].date()}.")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise RuntimeError("Missing time zone in the yfinance snapshot timestamp.")

    if not is_cached:
        with TemporaryDirectory(dir=CACHE, prefix="snapshot_") as scratch:
            pending = Path(scratch) / snapshot.name
            with gzip.open(pending, "wt", encoding="utf-8") as target:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(target, index_label="Date")
            pending.replace(snapshot)
    return bars, fetched_at


def price_indices(bars):
    """Build synthetic fractional units whose opening marks use opening-time inputs."""
    opens = bars["Open"].to_numpy()
    closes = bars["Close"].to_numpy()
    distributions = (bars["Dividends"] + bars["Capital Gains"]).to_numpy()
    splits = bars["Stock Splits"].to_numpy()[1:]
    # Yahoo quotes already have a common split basis. A large split-like gap merits review.
    split_scale = np.abs(np.log(np.where(splits > 0.0, splits, 1.0)))
    opening_gap = np.abs(np.log(opens[1:] / closes[:-1]))
    if np.any((split_scale >= np.log(1.25)) & (opening_gap > 0.5 * split_scale)):
        raise RuntimeError("A split-date opening gap is inconsistent with split-normalized data.")

    overnight = np.ones_like(opens)
    overnight[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    gross = overnight * (closes / opens)
    close_index = np.cumprod(gross, axis=0)
    open_index = np.ones_like(opens)
    open_index[1:] = close_index[:-1] * overnight[1:]
    gross[0] = np.nan  # The preceding close is unavailable on the first warm-up bar.
    return open_index, close_index, gross - 1.0


def information_projection(scenarios, risk_aversion):
    """Alternate the auxiliary-law update and simplex weighted-log minimization."""
    n_assets = scenarios.shape[1]
    weights = np.full(n_assets, 1.0 / n_assets)

    def probabilities(portfolio_returns):
        # Equally likely empirical rows make the constant p_j cancel in normalization.
        tilted = np.exp((1.0 - risk_aversion) * np.log1p(portfolio_returns))
        return tilted / tilted.sum()

    for _ in range(40):
        state_weights = probabilities(scenarios @ weights)

        def weighted_log(candidate):
            payoff = scenarios @ candidate
            # Use basis-point scaling to resolve small differences in daily utilities.
            return (-10_000.0 * (state_weights @ np.log1p(payoff)),
                    -10_000.0 * (scenarios.T @ (state_weights / (1.0 + payoff))))

        solution = minimize(
            weighted_log, weights, method="SLSQP", jac=True,
            bounds=[(0.0, 1.0)] * n_assets,
            constraints={"type": "eq", "fun": lambda candidate: candidate.sum() - 1.0,
                         "jac": lambda candidate: np.ones_like(candidate)},
            options={"maxiter": 100, "ftol": 1e-12},
        )
        if not solution.success:
            raise RuntimeError(f"Weighted-log simplex solve failed: {solution.message}")
        weights = np.maximum(solution.x, 0.0)
        weights[weights < 1e-12] = 0.0
        weights /= weights.sum()
        payoff = scenarios @ weights
        marginal = scenarios.T @ (probabilities(payoff) / (1.0 + payoff))
        # Simplex first-order gap for the original CRRA certainty equivalent.
        if marginal.max() - marginal @ weights <= 1e-8:
            return weights
    raise RuntimeError("Information projection did not meet the first-order tolerance.")


def estimate_targets(close_returns, dates, schedule, lookback, risk_aversion):
    targets = {}
    for fill, signal in schedule.items():
        first_return = signal - lookback + 1
        if first_return < 1:
            raise RuntimeError(f"Insufficient lookback at {dates[signal].date()}.")
        window = close_returns[first_return:signal + 1]
        try:
            targets[fill] = information_projection(window, risk_aversion)
        except RuntimeError as error:
            raise RuntimeError(f"Signal {dates[signal].date()}, rho={risk_aversion}: {error}") from error
    return targets


def opening_fill(positions, cash, prices, weights, rate):
    current_value = positions * prices
    available = current_value.sum() + cash
    current_fraction = current_value / available

    def funding_gap(invested_fraction):
        traded_fraction = np.abs(invested_fraction * weights - current_fraction).sum()
        return (invested_fraction - 1.0) + rate * traded_fraction

    invested_fraction = brentq(funding_gap, 0.0, 1.0, xtol=1e-14)
    target_value = available * invested_fraction * weights
    trades = np.abs(target_value - current_value)
    turnover = trades.sum() / available
    remaining = available - target_value.sum() - rate * trades.sum()
    if remaining < -1e-12 * available:
        raise RuntimeError("Opening fill is underfunded.")
    # Remove only roundoff below the funding tolerance.
    n_trades = np.count_nonzero(trades > 1e-10 * available)
    return target_value / prices, max(remaining, 0.0), turnover, n_trades


def simulate(dates, open_index, close_index, targets, first, stop, rate):
    positions = np.zeros(open_index.shape[1])
    cash = last_value = 1.0
    daily_results = []
    for session in range(first, stop):
        turnover = n_trades = 0
        if session in targets:
            positions, cash, turnover, n_trades = opening_fill(
                positions, cash, open_index[session], targets[session], rate,
            )
        value = positions @ close_index[session] + cash
        daily_results.append((value / last_value - 1.0, turnover, n_trades))
        last_value = value
    return pd.DataFrame(daily_results, index=dates[first:stop],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily, reference):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    levels = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(levels[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * annual_scale),
        "sharpe": float(returns.mean() / vol * annual_scale) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_scale) if excess_vol > 0 else None,
        "max_drawdown": float((levels / np.maximum.accumulate(levels) - 1.0).min()),
        "total_return": float(levels[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    assets = config["universe"]
    tickers = [*assets, config["risk_free"]]
    start_data = pd.Timestamp(config["data_start"])
    start = pd.Timestamp(config["backtest_start"])
    is_end = pd.Timestamp(config["is_end"])
    end = pd.Timestamp(config["backtest_end"])
    lag = config["lag_sessions"]
    lookback = config["lookback_sessions"]
    risk_aversion = config["risk_aversion"]
    robust = config["robustness"]
    sensitivity = robust["is_risk_aversion"]
    cost_multiplier = robust["is_cost_multiplier"]
    cost_bps, slippage_bps = config["cost_bps"], config["slippage_bps"]
    rate = (cost_bps + slippage_bps) / 10_000.0
    if (len(assets) < 2 or len(set(tickers)) != len(tickers)
            or not start_data < start < is_end < end
            or not isinstance(lag, int) or lag < 1
            or not isinstance(lookback, int) or lookback < 2
            or not all(0 < rho <= 1 for rho in [risk_aversion, *sensitivity])
            or len(set([risk_aversion, *sensitivity])) != len(sensitivity) + 1
            or not 0 <= cost_bps or not 0 <= slippage_bps
            or not cost_multiplier > 1 or not 0 < rate * cost_multiplier < 1):
        raise ValueError("Invalid universe, dates, solver range, execution settings or robustness cases.")

    bars, fetched_at = load_bars(tickers, start_data, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    dates = bars.index
    open_index, close_index, returns = price_indices(bars)
    risk_free = pd.Series(returns[:, -1], index=dates)
    opens, closes, close_returns = open_index[:, :-1], close_index[:, :-1], returns[:, :-1]
    first = dates.searchsorted(start)
    split = dates.searchsorted(is_end, side="right")
    stop = dates.searchsorted(end, side="right")
    if not (1 <= first < split - 1 and split + 1 < stop):
        raise RuntimeError("The sample needs warm-up bars and two nonempty measurement periods.")

    month = dates.to_period("M").asi8
    # At the next month's first opening, the preceding session is the completed month-end.
    signals = np.flatnonzero(month[1:] != month[:-1])
    schedule = {int(signal + lag): int(signal) for signal in signals if first <= signal + lag < stop}
    is_schedule = {fill: signal for fill, signal in schedule.items() if fill < split}
    oos_schedule = {fill: signal for fill, signal in schedule.items() if fill >= split}
    if not is_schedule or not oos_schedule or any(fill - signal != lag for fill, signal in schedule.items()):
        raise RuntimeError("Invalid monthly signal and fill chronology.")

    is_targets = estimate_targets(close_returns[:split], dates, is_schedule, lookback, risk_aversion)
    print("ROBUSTNESS (IS only, default settings fixed before the run)", flush=True)
    trials = 1
    for rho in sensitivity:
        targets = estimate_targets(close_returns[:split], dates, is_schedule, lookback, rho)
        daily = simulate(dates, opens, closes, targets, first, split, rate)
        print(f"IS rho={rho:.2f}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}", flush=True)
        trials += 1
    stressed = simulate(dates, opens, closes, is_targets, first, split, rate * cost_multiplier)
    print(f"IS cost and slippage x{cost_multiplier:g}: "
          + json.dumps(metrics(stressed, risk_free), allow_nan=False), flush=True)
    trials += 1

    oos_targets = estimate_targets(close_returns, dates, oos_schedule, lookback, risk_aversion)
    official_daily = simulate(dates, opens, closes, {**is_targets, **oos_targets}, first, stop, rate)
    equal_weights = np.full(len(assets), 1.0 / len(assets))
    baseline_daily = simulate(dates, opens, closes, dict.fromkeys(schedule, equal_weights), first, stop, rate)
    periods = {"is": slice(0, split - first), "oos": slice(split - first, None), "full": slice(None)}
    official = {name: metrics(official_daily.iloc[rows], risk_free) for name, rows in periods.items()}
    baseline = {name: metrics(baseline_daily.iloc[rows], risk_free) for name, rows in periods.items()}
    if not official["is"]["n_trades"] or not official["oos"]["n_trades"]:
        raise RuntimeError("The default backtest requires simulated fills in both periods.")

    print(f"LOOK_AHEAD_CHECK: Close-only trailing inputs, fill at +{lag} session open. "
          "ETF prices and ex-date distributions only. Split-normalized quotes and forward links. "
          "Robustness ends in IS, and OOS uses unchanged default parameters.")
    for name in periods:
        print(f"DEFAULT {name.upper()}: {json.dumps(official[name], allow_nan=False)}")
        print(f"BENCHMARK {name.upper()}: {json.dumps(baseline[name], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("BACKTEST_STATUS: 已回测")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {"data_start": dates[0].date().isoformat(),
                       "start": dates[first].date().isoformat(),
                       "is_end": dates[split - 1].date().isoformat(),
                       "oos_start": dates[split].date().isoformat(),
                       "end": dates[stop - 1].date().isoformat()},
        **official,
        "benchmark": {"name": "monthly_equal_weight", **baseline["full"], **baseline},
    }, allow_nan=False))


if __name__ == "__main__":
    main()

"""Cross-asset momentum with the paper's common-mode penalty.

Paper (CC BY 4.0): https://arxiv.org/abs/2611.03453
Research references, used for ideas only:
- QuantConnect Research (Apache-2.0):
  https://github.com/QuantConnect/Research/blob/master/Research2Production/Python/06%20Principle%20Compenent%20Analysis.ipynb
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/pca-and-pairs-trading
- Cvxportfolio (GPL-3.0-or-later):
  https://github.com/cvxgrp/cvxportfolio/blob/master/examples/market_neutral.py
  https://pypi.org/project/cvxportfolio/
"""

import hashlib
import json
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def validate_prices(prices, tickers, start, end):
    if prices.empty or not prices.index.is_monotonic_increasing or not prices.index.is_unique:
        raise RuntimeError("Missing, unordered or duplicate Yahoo sessions")
    if not (start <= prices.index[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= prices.index[-1] <= end):
        raise RuntimeError("Yahoo returned history outside the requested coverage")
    for field in ("Open", "Close", "Distribution"):
        values = prices[field].reindex(columns=tickers)
        valid = np.isfinite(values) & (values.ge(0) if field == "Distribution" else values.gt(0))
        if not valid.to_numpy().all():
            date, ticker = (~valid).stack().loc[lambda invalid: invalid].index[0]
            raise RuntimeError(f"Invalid {field} for {ticker} on {date.date()}")


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    cache_key = json.dumps([tickers, str(start.date()), str(end.date())]).encode()
    path = CACHE / f"yfinance_daily_v1_{hashlib.sha256(cache_key).hexdigest()[:16]}.csv"
    if path.exists():
        fetched_at, payload = path.read_text(encoding="utf-8").split("\n", 1)
        datetime.fromisoformat(fetched_at)
        prices = pd.read_csv(StringIO(payload), header=[0, 1], index_col=0,
                             parse_dates=[0], float_precision="round_trip")
        validate_prices(prices, tickers, start, end)
        return prices, fetched_at, hashlib.sha256(payload.encode()).hexdigest()

    with TemporaryDirectory(dir=CACHE) as state:
        yf.set_tz_cache_location(state)
        raw = yf.download(
            tickers, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(), interval="1d",
            actions=True, auto_adjust=False, repair=False, ignore_tz=True,
            group_by="column", progress=False, threads=6, timeout=12,
        )
    if raw.empty:
        raise RuntimeError("yfinance returned no market data")
    dividends = raw["Dividends"].reindex(columns=tickers)
    if not np.isfinite(dividends).to_numpy().all():
        raise RuntimeError("Yahoo dividend data do not cover the complete panel")
    fields = raw.columns.get_level_values(0)
    capital_gains = (raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
                     if "Capital Gains" in fields else 0.0)
    prices = pd.concat({
        "Open": raw["Open"].reindex(columns=tickers),
        "Close": raw["Close"].reindex(columns=tickers),
        "Distribution": dividends + capital_gains,
    }, axis=1)
    prices.index.name = "session"
    validate_prices(prices, tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = prices.to_csv()
    with NamedTemporaryFile("w", encoding="utf-8", dir=CACHE, delete=False) as handle:
        temporary_path = Path(handle.name)
        handle.write(f"{fetched_at}\n{payload}")
    temporary_path.replace(path)
    return prices, fetched_at, hashlib.sha256(payload.encode()).hexdigest()


def gross_returns(prices):
    """Express a prior close position at the open, then carry it to the close."""
    opens, closes = prices["Open"], prices["Close"]
    overnight = (opens + prices["Distribution"]) / closes.shift(1)
    intraday = closes / opens
    close_to_close = overnight * intraday
    close_to_close.iloc[0] = 1.0  # Anchor each total-return price at the first close.
    return overnight, intraday, close_to_close


def market_inputs(prices, universe, cash_ticker):
    overnight, intraday, close_to_close = gross_returns(prices)
    market = (overnight[universe], intraday[universe], close_to_close[universe].cumprod())
    return market, close_to_close[cash_ticker] - 1.0


def cross_section_z(values):
    scale = values.std()
    return (values - values.mean()) / scale if scale > 0 else np.zeros_like(values)


def weekly_targets(indexed_close, start, model, lag):
    weeks = indexed_close.index.to_period("W-FRI")
    week_ends = np.r_[np.flatnonzero(weeks[1:] != weeks[:-1]), len(weeks) - 1]
    weekly_prices = indexed_close.to_numpy()[week_ends]
    weekly_returns = weekly_prices[1:] / weekly_prices[:-1] - 1.0
    momentum_weeks = model["momentum_weeks"]
    covariance_weeks = model["covariance_weeks"]
    targets = {}
    for week in range(max(momentum_weeks, covariance_weeks), len(week_ends) - 1):
        signal_row = week_ends[week]
        fill_row = signal_row + lag
        if fill_row >= len(weeks) or indexed_close.index[fill_row] < start:
            continue
        momentum = weekly_prices[week] / weekly_prices[week - momentum_weeks] - 1.0
        score = cross_section_z(momentum)
        if model["penalty"]:
            trailing = weekly_returns[week - covariance_weeks:week]
            _, directions = np.linalg.eigh(np.cov(trailing, rowvar=False))
            loadings = np.abs(directions[:, -model["component"]])
            score -= model["penalty"] * cross_section_z(loadings)
        selected = np.argsort(-score, kind="stable")[:model["top_n"]]
        weights = np.zeros(weekly_prices.shape[1])
        weights[selected] = 1.0 / model["top_n"]
        targets[fill_row] = weights
    return targets


def rebalance(open_positions, cash, weights, friction):
    """Solve for the largest feasible post-cost position value at the open."""
    open_value = open_positions.sum() + cash
    lower, upper = 0.0, open_value
    for _ in range(44):
        trial = (lower + upper) / 2.0
        notional = np.abs(trial * weights - open_positions).sum()
        if trial + friction * notional <= open_value:
            lower = trial
        else:
            upper = trial
    positions = lower * weights
    traded_by_asset = np.abs(positions - open_positions)
    notional = traded_by_asset.sum()
    cash = open_value - (positions.sum() + friction * notional)
    if cash < -1e-12 * open_value or (positions < 0).any():
        raise RuntimeError("Rebalance violated the cash or long-only constraint")
    fills = np.count_nonzero(traded_by_asset > 1e-10 * open_value)
    return positions, max(cash, 0.0), notional / open_value, fills


def backtest(overnight, intraday, indexed_close, start, model, execution):
    targets = weekly_targets(indexed_close, start, model, execution["lag_sessions"])
    if not targets:
        raise RuntimeError("No rebalance dates after warmup")
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    first = overnight.index.searchsorted(start)
    if first < 1:
        raise RuntimeError("The sample needs at least one prior session")
    open_growth, close_growth = overnight.to_numpy(), intraday.to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = prior_value = 1.0
    rows = []
    for row in range(first, len(overnight)):
        positions = positions * open_growth[row]
        turnover = fills = 0
        if row in targets:
            positions, cash, turnover, fills = rebalance(positions, cash, targets[row], friction)
        positions *= close_growth[row]
        value = positions.sum() + cash
        rows.append((value / prior_value - 1.0, turnover, fills))
        prior_value = value
    return pd.DataFrame(rows, index=overnight.index[first:],
                        columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    if len(daily_results) < 2:
        raise ValueError("Each performance segment needs at least two returns")
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() * annualizer / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, is_end):
    is_rows = daily_results.index <= is_end
    return {
        label: metrics(rows, cash_returns)
        for label, rows in (("is", daily_results.loc[is_rows]),
                            ("oos", daily_results.loc[~is_rows]), ("full", daily_results))
    }


def validate_settings(model, execution, n_assets):
    if not (model["momentum_weeks"] >= 1 and model["covariance_weeks"] >= 2
            and 1 <= model["top_n"] <= n_assets and 0 <= model["penalty"] < np.inf
            and 1 <= model["component"] <= n_assets):
        raise ValueError("Invalid signal windows, breadth or component penalty")
    lag = execution["lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    if not (type(lag) is int and lag >= 1 and cost >= 0 and slippage >= 0
            and cost + slippage < 10_000):
        raise ValueError("Invalid fill lag or friction")


def run():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    cash_ticker = config["risk_free_ticker"]
    tickers = universe + [cash_ticker]
    if not (len(universe) >= 2 and len(set(tickers)) == len(tickers) and cash_ticker == "BIL"):
        raise ValueError("Use a unique multi-asset universe and BIL as the cash proxy")
    warmup, start, is_end, end = (pd.Timestamp(config["dates"][name])
                                  for name in ("warmup_start", "start", "is_end", "end"))
    if not warmup < start <= is_end < end:
        raise ValueError("Invalid warmup, sample or IS/OOS dates")
    model, execution = config["model"], config["execution"]
    validate_settings(model, execution, len(universe))

    prices, fetched_at, fingerprint = load_prices(tickers, warmup, end)
    is_market, is_cash_returns = market_inputs(prices.loc[:is_end], universe, cash_ticker)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"DATA_SHA256: {fingerprint}")
    print("PRICE_ADJUSTMENT: yfinance split-normalized Open/Close, ex-date open distribution reinvestment")

    print("ROBUSTNESS (IS only)")
    trials = 0
    for variant in config["robustness_is"]:
        alternative = model | {key: variant[key] for key in model if key in variant}
        multiplier = variant.get("cost_multiplier", 1.0)
        friction = execution | {key: execution[key] * multiplier for key in ("cost_bps", "slippage_bps")}
        validate_settings(alternative, friction, len(universe))
        daily_results = backtest(*is_market, start, alternative, friction)
        trials += 1
        print(f"  {variant['name']}: {json.dumps(metrics(daily_results, is_cash_returns), allow_nan=False)}")

    market, cash_returns = market_inputs(prices, universe, cash_ticker)
    daily_results = backtest(*market, start, model, execution)
    benchmark_results = backtest(*market, start, model | {"penalty": 0.0}, execution)
    trials += 2
    truncated_results = backtest(*is_market, start, model, execution)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], truncated_results, check_exact=True)
    official = period_metrics(daily_results, cash_returns, is_end)
    benchmark = {"name": "Unpenalized top-three cross-asset momentum",
                 **period_metrics(benchmark_results, cash_returns, is_end)}
    if min(official[key]["n_trades"] for key in ("is", "oos")) <= 0:
        raise RuntimeError("The official strategy needs actual fills in both segments")

    dates = daily_results.index
    data_range = {
        "warmup_start": prices.index[0].date().isoformat(),
        "start": dates[0].date().isoformat(),
        "is_end": dates[dates <= is_end][-1].date().isoformat(),
        "oos_start": dates[dates > is_end][0].date().isoformat(),
        "end": dates[-1].date().isoformat(),
    }
    print("LOOK_AHEAD_CHECK: completed-week close signal, lagged open sizing, "
          "session-timed prices and ex-date actions, split-normalized returns, exact IS prefix match")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(official[label], allow_nan=False)}")
        print(f"{label.upper()} BENCHMARK: {json.dumps(benchmark[label], allow_nan=False)}")
    result = {"strategy": config["strategy"], "data_range": data_range,
              **official, "benchmark": benchmark}
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    run()

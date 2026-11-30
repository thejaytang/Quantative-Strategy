from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_COLUMNS = ["Close", "Adj Close", "Volume"]


@dataclass(frozen=True)
class Parameters:
    rebalance_months: Sequence[int]
    signal_lag_days: int
    min_history_days: int
    dollar_volume_days: int
    min_dollar_volume: float
    volatility_days: int
    max_annual_vol: float
    min_eligible: int
    momentum_lookback_days: int
    momentum_skip_days: int
    momentum_weight: float
    tilt_strength: float
    min_weight_multiple: float
    max_weight_multiple: float
    cost_bps: float
    slippage_bps: float

    @property
    def cost_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, universe_size):
        if not self.rebalance_months or set(self.rebalance_months) - set(range(1, 13)):
            raise ValueError("rebalance_months must specify months from 1 to 12")
        if self.signal_lag_days < 1 or self.min_history_days < 1:
            raise ValueError("The signal lag and minimum history must be positive")
        if self.dollar_volume_days < 1 or self.volatility_days < 2:
            raise ValueError("The liquidity and volatility windows are too short")
        if not 1 <= self.momentum_skip_days < self.momentum_lookback_days:
            raise ValueError("The momentum skip must be shorter than its lookback")
        if not 1 <= self.min_eligible <= universe_size:
            raise ValueError("min_eligible must be between one and the universe size")
        if not (self.min_dollar_volume >= 0 and self.max_annual_vol > 0):
            raise ValueError("Invalid eligibility thresholds")
        if not (0 <= self.momentum_weight <= 1 and self.tilt_strength >= 0):
            raise ValueError("Invalid factor weight or tilt strength")
        if not 0 < self.min_weight_multiple <= 1 <= self.max_weight_multiple:
            raise ValueError("Weight multiples must be positive and bracket one")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.cost_rate < 1):
            raise ValueError("Invalid cost or slippage")


def read_prices(ticker, start, end):
    cache_path = CACHE_DIR / f"{ticker}_{start.date()}_{end.date()}.csv"
    if cache_path.exists():
        try:
            with cache_path.open(encoding="utf-8") as cache_file:
                fetched_at = datetime.fromisoformat(cache_file.readline().strip())
                data = pd.read_csv(cache_file, index_col="Date", parse_dates=["Date"])
            if fetched_at.tzinfo is None or list(data.columns) != PRICE_COLUMNS:
                raise ValueError("Invalid cache metadata")
            return clean_prices(data), fetched_at
        except (ValueError, OSError) as error:
            print(f"Refreshing invalid cache for {ticker} ({error})")

    for _ in range(2):
        try:
            data = yf.Ticker(ticker).history(
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=False,
                keepna=True,
                timeout=10,
            )
            data = clean_prices(data.loc[:, PRICE_COLUMNS])
            break
        except Exception as error:
            last_error = error
    else:
        raise RuntimeError(f"Unable to download Yahoo Finance history for {ticker}") from last_error

    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE_DIR, delete=False) as cache_file:
        temp_path = Path(cache_file.name)
        print(fetched_at.isoformat(timespec="seconds"), file=cache_file)
        data.to_csv(cache_file, index_label="Date")
    temp_path.replace(cache_path)
    return data, fetched_at


def clean_prices(data):
    data = data.set_axis(pd.DatetimeIndex(data.index).tz_localize(None).normalize()).sort_index()
    if data.empty or data.index.hasnans or not data.index.is_unique:
        raise ValueError("Empty history or invalid session dates")
    data = data.astype(float).replace([np.inf, -np.inf], np.nan)
    data = data.where(data > 0)
    if not data["Adj Close"].notna().any():
        raise ValueError("No usable adjusted closes")
    return data


def load_market(universe, calendar_ticker, risk_free_ticker, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    yf.config.debug.hide_exceptions = False
    prices = {}
    fetch_times = []
    with TemporaryDirectory(prefix="yfinance-", dir=CACHE_DIR) as request_cache:
        yf.set_tz_cache_location(request_cache)
        for ticker in dict.fromkeys([calendar_ticker, risk_free_ticker, *universe]):
            prices[ticker], fetched_at = read_prices(ticker, start, end)
            fetch_times.append(fetched_at)

    sessions = prices[calendar_ticker].loc[start:end].index
    if (
        sessions.empty
        or sessions[0] - start > pd.Timedelta(days=7)
        or end - sessions[-1] > pd.Timedelta(days=7)
        or prices[calendar_ticker].loc[sessions, "Adj Close"].isna().any()
    ):
        raise ValueError(f"Incomplete session calendar from {calendar_ticker}")
    adjusted = pd.DataFrame({ticker: prices[ticker]["Adj Close"] for ticker in universe})
    dollar_volume = pd.DataFrame(
        {ticker: prices[ticker]["Close"] * prices[ticker]["Volume"] for ticker in universe}
    )
    risk_free = prices[risk_free_ticker]["Adj Close"].reindex(sessions).pct_change(fill_method=None)
    return adjusted.reindex(sessions), dollar_volume.reindex(sessions), risk_free, max(fetch_times)


def centered_ranks(values):
    if len(values) == 1:
        return np.zeros(1)
    ranks = values.rank(method="average").to_numpy()
    return 2 * (ranks - 1) / (len(values) - 1) - 1


def bounded_weights(scores, params):
    lower = params.min_weight_multiple
    upper = params.max_weight_multiple
    multiples = np.clip(1 + params.tilt_strength * scores, lower, upper)
    normalized = multiples / multiples.mean()
    if normalized.min() >= lower and normalized.max() <= upper:
        return normalized / len(scores)

    # Rescale after clipping while keeping the final multiples inside the same bounds.
    low, high = lower / multiples.max(), upper / multiples.min()
    for _ in range(48):
        scale = (low + high) / 2
        if np.clip(scale * multiples, lower, upper).mean() > 1:
            high = scale
        else:
            low = scale
    return np.clip((low + high) / 2 * multiples, lower, upper) / len(scores)


def rebalance_targets(adjusted, dollar_volume, start, params):
    sessions = adjusted.index
    months = sessions.to_period("M")
    first_of_month = ~months.duplicated()
    schedule = np.flatnonzero(first_of_month & sessions.month.isin(params.rebalance_months) & (sessions >= start))
    history = max(params.min_history_days, params.momentum_lookback_days + 1)
    if len(schedule) == 0 or schedule[0] - params.signal_lag_days < max(
        history - 1, params.dollar_volume_days - 1, params.volatility_days
    ):
        raise ValueError("The sample needs a rebalance and enough warm-up before its first signal")

    prices_ready = adjusted.rolling(history).count().eq(history)
    adv = dollar_volume.rolling(params.dollar_volume_days).mean()
    annual_vol = adjusted.pct_change(fill_method=None).rolling(params.volatility_days).std()
    annual_vol *= np.sqrt(SESSIONS_PER_YEAR)
    momentum = adjusted.shift(params.momentum_skip_days) / adjusted.shift(params.momentum_lookback_days) - 1
    eligible = prices_ready & adv.ge(params.min_dollar_volume) & annual_vol.le(params.max_annual_vol)

    targets = {}
    for execution in schedule:
        observation = execution - params.signal_lag_days
        include = eligible.iloc[observation]
        weights = np.zeros(len(adjusted.columns))
        if include.sum() >= params.min_eligible:
            trend = centered_ranks(momentum.iloc[observation][include])
            low_vol = centered_ranks(-annual_vol.iloc[observation][include])
            scores = params.momentum_weight * trend + (1 - params.momentum_weight) * low_vol
            weights[include.to_numpy()] = bounded_weights(scores, params)
        targets[sessions[execution]] = weights
    return targets


def execute_rebalance(current_weights, target_weights, cost_rate):
    # Solve for the value left after costs on both sides of the rebalance.
    if cost_rate == 0:
        return 1.0, target_weights - current_weights
    low, high = 0.0, 1.0
    for _ in range(48):
        fraction = (low + high) / 2
        signed_trade = fraction * target_weights - current_weights
        if fraction + cost_rate * np.abs(signed_trade).sum() > 1:
            high = fraction
        else:
            low = fraction
    fraction = (low + high) / 2
    signed_trade = fraction * target_weights - current_weights
    return 1 - cost_rate * np.abs(signed_trade).sum(), signed_trade


def simulate(adjusted, dollar_volume, start, params):
    targets = rebalance_targets(adjusted, dollar_volume, start, params)
    daily_returns = adjusted.pct_change(fill_method=None).loc[start:]
    marks = adjusted.loc[daily_returns.index].to_numpy()
    weights = np.zeros(len(adjusted.columns))
    daily_results = []
    for day, returns, close in zip(daily_returns.index, daily_returns.to_numpy(), marks, strict=True):
        missing_held = (weights > 0) & ~np.isfinite(returns)
        if missing_held.any():
            missing = ", ".join(adjusted.columns[missing_held])
            raise ValueError(f"Missing return for {missing} on {day.date()}")
        contributions = weights * np.where(np.isfinite(returns), returns, 0.0)
        gross_factor = 1 + contributions.sum()
        weights = (weights + contributions) / gross_factor

        turnover, trades = 0.0, 0
        if day in targets:
            target = targets[day]
            missing_target = (target > 0) & ~np.isfinite(close)
            if missing_target.any():
                missing = ", ".join(adjusted.columns[missing_target])
                raise ValueError(f"Missing execution close for {missing} on {day.date()}")
            fraction, signed_trade = execute_rebalance(weights, target, params.cost_rate)
            gross_factor *= fraction
            turnover = (np.abs(signed_trade).sum() + abs(signed_trade.sum())) / 2
            trades = int(np.count_nonzero(np.abs(signed_trade) > 1e-10))
            weights = target
        daily_results.append((gross_factor - 1, turnover, trades))

    return pd.DataFrame(daily_results, index=daily_returns.index, columns=["return", "turnover", "n_trades"])


def period_metrics(daily_results, risk_free):
    returns = daily_results["return"]
    reference = risk_free.reindex(returns.index)
    if len(returns) < 2 or not np.isfinite(reference).all():
        raise ValueError("The evaluation period requires at least two sessions and complete reference data")

    def sharpe(series):
        volatility = series.std()
        return float(np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility) if volatility > 0 else None

    growth = np.cumprod(np.r_[1.0, 1 + returns.to_numpy()])
    annualize = SESSIONS_PER_YEAR / len(returns)
    return {
        "cagr": float(growth[-1] ** annualize - 1),
        "ann_vol": float(returns.std() * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - reference),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * annualize),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def split_metrics(daily_results, risk_free, is_end):
    return {
        "is": period_metrics(daily_results.loc[:is_end], risk_free),
        "oos": period_metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": period_metrics(daily_results, risk_free),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = (pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end"))
    today_us = pd.Timestamp(datetime.now(ZoneInfo("America/New_York")).date())
    if not data_start < start <= is_end < end < today_us:
        raise ValueError("Expected warm-up, sample start, IS cutoff, and a completed sample end")
    universe = config["universe"]
    calendar_ticker, risk_free_ticker = config["calendar_ticker"], config["risk_free_ticker"]
    if len(set(universe)) != len(universe) or not all(
        re.fullmatch(r"[A-Z]{1,5}", ticker) for ticker in [*universe, calendar_ticker, risk_free_ticker]
    ):
        raise ValueError("Use unique US ETF tickers for the universe and valid US symbols for references")

    params = Parameters(**config["parameters"])
    alternative_cases = {name: replace(params, **changes) for name, changes in config["robustness"].items()}
    benchmark_params = replace(params, tilt_strength=0.0)
    for case in (params, benchmark_params, *alternative_cases.values()):
        case.validate(len(universe))

    adjusted, dollar_volume, risk_free, fetched_at = load_market(
        universe, calendar_ticker, risk_free_ticker, data_start, end
    )
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}")
    print("PRICE_ADJUSTMENT: yfinance Adj Close total-return proxy (auto_adjust=False); Close x Volume for liquidity")

    daily_results = simulate(adjusted, dollar_volume, start, params)
    print("ROBUSTNESS (IS only; official parameters fixed before evaluation)")
    official_is = period_metrics(daily_results.loc[:is_end], risk_free)
    print(f"  official: {json.dumps(official_is, allow_nan=False)}")
    adjusted_is, dollar_volume_is = adjusted.loc[:is_end], dollar_volume.loc[:is_end]
    for name, case in alternative_cases.items():
        alternative_daily = simulate(adjusted_is, dollar_volume_is, start, case)
        metrics = period_metrics(alternative_daily, risk_free.loc[:is_end])
        changes = json.dumps(config["robustness"][name], allow_nan=False)
        print(f"  {name} {changes}: {json.dumps(metrics, allow_nan=False)}")

    benchmark_daily = simulate(adjusted, dollar_volume, start, benchmark_params)
    results = split_metrics(daily_results, risk_free, is_end)
    benchmark = {"name": "Equal weight, same dynamic eligibility", **split_metrics(benchmark_daily, risk_free, is_end)}
    for key in ("is", "oos", "full"):
        print(f"{key.upper()}: {json.dumps(results[key], allow_nan=False)}")
        print(f"BENCHMARK {key.upper()}: {json.dumps(benchmark[key], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {2 + len(alternative_cases)}")

    final = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": benchmark,
    }
    print(f"RESULTS_JSON: {json.dumps(final, allow_nan=False)}")


def stop_on_deadline(signum, frame):
    raise SystemExit("Backtest exceeded the 14-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

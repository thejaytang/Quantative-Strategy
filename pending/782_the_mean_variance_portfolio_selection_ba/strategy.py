"""Research backtest for Li, Wu and Zhang (2024), https://arxiv.org/abs/2408.07969.

Research references (ideas only, independently implemented):
MIT: https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb
MIT: https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
https://www.quantconnect.com/forum/discussion/7330
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FIELDS = ("Open", "Close", "Distribution", "Stock Splits")


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    risk_aversion: float
    regime_volatility: float | None
    commission_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10000


def load_market(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{'_'.join(symbols)}_{start.date()}_{end.date()}_daily_v1.csv"
    if path.exists():
        with path.open() as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            bars = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    else:
        frames = {}
        with TemporaryDirectory(dir=CACHE) as scratch:
            yf.set_tz_cache_location(scratch)
            yf.config.debug.hide_exceptions = False
            for symbol in symbols:
                history = yf.Ticker(symbol).history(
                    start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=15,
                )
                if history.empty:
                    raise ValueError(f"No Yahoo Finance data for {symbol}")
                history.index = history.index.tz_localize(None).normalize()
                history["Distribution"] = history["Dividends"] + history.get("Capital Gains", 0.0)
                frames[symbol] = history.loc[:, list(FIELDS)]
            bars = pd.concat(frames, axis=1)
            fetched_at = datetime.now(timezone.utc)
            validate_market(bars, symbols, start, end)
            staging = Path(scratch) / "market.csv"
            with staging.open("w") as stream:
                print(fetched_at.isoformat(), file=stream)
                bars.to_csv(stream, index_label="Date")
            staging.replace(path)
    validate_market(bars, symbols, start, end)
    return bars, fetched_at


def validate_market(bars, symbols, start, end):
    dates = bars.index
    if (len(dates) < 2 or not dates.is_unique or not dates.is_monotonic_increasing
            or dates[0] < start or dates[0] > start + pd.Timedelta(days=4)
            or dates[-1] > end or dates[-1] < end - pd.Timedelta(days=4)):
        raise ValueError("Invalid or incomplete market date coverage")
    for symbol in symbols:
        daily = bars[symbol]
        if (not np.isfinite(daily[list(FIELDS)].to_numpy()).all()
                or (daily[["Open", "Close"]] <= 0).any().any()
                or (daily[["Distribution", "Stock Splits"]] < 0).any().any()):
            raise ValueError(f"Invalid prices or actions, or misaligned sessions for {symbol}")


def total_return_factors(bars):
    closes = bars.xs("Close", axis=1, level=1)
    distributions = bars.xs("Distribution", axis=1, level=1)
    return (closes + distributions) / closes.shift(1)


def signal_inputs(factors, risky, defensive, settings, model):
    discounted_change = factors[risky] / factors[defensive] - 1
    year = settings["annualization_sessions"]
    rolling = np.log1p(discounted_change).rolling(model.lookback_sessions)
    variance = rolling.var(ddof=0) * year
    stable_variance = variance.clip(lower=settings["volatility_floor"] ** 2)
    drift = rolling.mean() * year + 0.5 * variance
    auxiliary = drift / stable_variance
    # A previously estimated coefficient produces the increment ending at this close.
    increments_squared = (auxiliary.shift(1) * discounted_change) ** 2
    return (
        increments_squared.fillna(0.0).cumsum().to_numpy(),
        np.sqrt(stable_variance).to_numpy(),
        factors[defensive].fillna(1.0).cumprod().to_numpy(),
    )


def funded_trade(open_values, available_cash, risky_weight, friction):
    """Solve V_after + friction * gross_traded(V_after) = V_before."""
    before = float(open_values.sum() + available_cash)
    weights = np.array([risky_weight, 1.0 - risky_weight])
    tolerance = before * 1e-10
    if np.abs(weights * before - open_values).sum() <= tolerance:
        return open_values, available_cash, 0.0, np.zeros(2, dtype=bool)

    low, high = 0.0, before
    for _ in range(48):
        mid = (low + high) / 2
        target_values = weights * mid
        required = target_values.sum() + friction * np.abs(target_values - open_values).sum()
        if required <= before:
            low = mid
        else:
            high = mid
    target_values = weights * low
    traded = np.abs(target_values - open_values)
    gross_traded = float(traded.sum())
    cash_after = before - float(target_values.sum() + friction * gross_traded)
    if cash_after < 0:
        raise ArithmeticError("Unfunded opening fill")
    return target_values, cash_after, gross_traded / before, traded > tolerance


def simulate(bars, factors, settings, model, *, benchmark=False):
    dates = bars.index
    universe = settings["universe"]
    risky, defensive = universe["risky"], universe["defensive"]
    traded_bars = bars.loc[:, [risky, defensive]]
    opens = traded_bars.xs("Open", axis=1, level=1).to_numpy()
    closes = traded_bars.xs("Close", axis=1, level=1).to_numpy()
    distributions = traded_bars.xs("Distribution", axis=1, level=1).to_numpy()
    weeks = dates.to_period("W-SUN")
    first_fill = int(dates.searchsorted(pd.Timestamp(settings["backtest_start"])))
    lag = settings["signal_lag_sessions"]
    first_signal = first_fill - lag
    horizon = settings["planning_sessions"]
    years = horizon / settings["annualization_sessions"]
    if first_signal < model.lookback_sessions + horizon or first_fill >= len(dates):
        raise ValueError("Insufficient history for the first signal or fill")
    if not benchmark:
        qv, volatility, defensive_growth = signal_inputs(factors, risky, defensive, settings, model)

    delay = pd.Timedelta(days=settings["distribution_cash_delay_days"])
    receivables = deque()
    pending_distributions = 0.0
    queued_targets = {}
    cash = previous_value = 1.0
    positions = np.zeros(2)
    daily_results = []

    for i in range(first_signal, len(dates)):
        date = dates[i]
        released = 0.0
        while receivables and receivables[0][0] <= date:
            _, amount = receivables.popleft()
            released += amount
        cash += released
        pending_distributions = max(0.0, pending_distributions - released)

        # Only overnight owners earn the ex-date distribution. It is booked after the open.
        distribution = float(positions @ distributions[i])
        target = queued_targets.pop(i, None)
        if benchmark and (i == first_fill or released > 0):
            target = 1.0
        turnover, trades, defensive_fill = 0.0, 0, False
        if target is not None:
            values, cash, turnover, filled_legs = funded_trade(
                positions * opens[i], cash, target, model.friction
            )
            positions = values / opens[i]
            trades = int(filled_legs.sum())
            defensive_fill = bool(filled_legs[1])

        if distribution:
            receivables.append((date + delay, distribution))
            pending_distributions += distribution
        value = float(positions @ closes[i] + cash + pending_distributions)
        if i >= first_fill:
            daily_results.append((value / previous_value - 1, turnover, trades, defensive_fill))
        previous_value = value

        if benchmark:
            continue
        new_plan = (i - first_signal) % horizon == 0
        if new_plan:
            plan_start = i
            plan_value = value
        if new_plan or weeks[i] != weeks[i - 1]:
            elapsed = i - plan_start
            mirror_start = i - (horizon - elapsed)
            average_profitability = max(0.0, (2 * qv[i] - qv[plan_start] - qv[mirror_start]) / years)
            if model.regime_volatility is not None and volatility[i] >= model.regime_volatility:
                weight = 1.0
            else:
                discounted_value = value / plan_value * defensive_growth[plan_start] / defensive_growth[i]
                # Equations (9), (14) and the daily CP = AP convention in (16).
                gap = 1 - discounted_value + np.exp(average_profitability * years) / (2 * model.risk_aversion)
                load = np.sqrt(average_profitability) / volatility[i]
                weight = float(np.clip(gap * load / discounted_value, 0.0, 1.0))
            queued_targets[i + lag] = weight

    return pd.DataFrame(daily_results, index=dates[first_fill:],
                        columns=["return", "turnover", "n_trades", "defensive_fill"])


def summarize(daily, reference, year):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    return {
        "cagr": float(growth[-1] ** (year / len(returns)) - 1),
        "ann_vol": vol * np.sqrt(year),
        "sharpe": float(returns.mean() / vol * np.sqrt(year)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(year)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].mean() * year),
        "n_trades": int(daily["n_trades"].sum()),
    }


def main():
    settings = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    symbols = list(settings["universe"].values())
    warmup, start, split, end = (
        pd.Timestamp(settings[key]) for key in ("warmup_start", "backtest_start", "is_end", "backtest_end")
    )
    year = settings["annualization_sessions"]
    if (not warmup < start < split < end or len(set(symbols)) != 3
            or min(year, settings["planning_sessions"], settings["signal_lag_sessions"],
                   settings["distribution_cash_delay_days"]) < 1
            or not np.isfinite(settings["volatility_floor"]) or settings["volatility_floor"] <= 0):
        raise ValueError("Invalid data window, universe, or timing settings")

    base = Model(**{field: settings[field] for field in Model.__dataclass_fields__})
    checks = settings["robustness"]
    variants = [(f"lookback_sessions={n}", replace(base, lookback_sessions=n))
                for n in checks["lookback_sessions"]]
    variants += [(f"regime_volatility={v:g}", replace(base, regime_volatility=v))
                 for v in checks["regime_volatility"]]
    if checks["include_a_without_switch"]:
        variants.append(("A_without_N", replace(base, regime_volatility=None)))
    multiplier = checks["higher_cost_multiplier"]
    variants.append((f"cost_multiplier={multiplier:g}", replace(
        base, commission_bps=base.commission_bps * multiplier, slippage_bps=base.slippage_bps * multiplier
    )))
    for model in {base, *(model for _, model in variants)}:
        if (model.lookback_sessions < 2 or not np.isfinite(model.risk_aversion) or model.risk_aversion <= 0
                or min(model.commission_bps, model.slippage_bps) < 0 or not 0 <= model.friction < 1
                or (model.regime_volatility is not None and not 0 < model.regime_volatility < np.inf)):
            raise ValueError(f"Invalid model settings: {model}")

    bars, fetched_at = load_market(symbols, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC; explicit ex-date distributions")
    is_bars = bars.loc[:split]
    is_factors = total_return_factors(is_bars)
    reference_symbol = settings["universe"]["excess_sharpe_reference"]
    print("ROBUSTNESS (IS ONLY)")
    tried = {base}
    for label, model in variants:
        if model not in tried:
            daily = simulate(is_bars, is_factors, settings, model)
            print(label, json.dumps(summarize(daily, is_factors[reference_symbol] - 1, year), allow_nan=False))
            tried.add(model)

    factors = total_return_factors(bars)
    reference = factors[reference_symbol] - 1
    official = simulate(bars, factors, settings, base)
    passive = simulate(bars, factors, settings, base, benchmark=True)

    def by_period(daily):
        return {
            "is": summarize(daily.loc[:split], reference, year),
            "oos": summarize(daily.loc[daily.index > split], reference, year),
            "full": summarize(daily, reference, year),
        }

    if min((official.index <= split).sum(), (official.index > split).sum()) < 2:
        raise ValueError("Insufficient IS or OOS observations")
    metrics = by_period(official)
    if min(metrics[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("No official fills in one or more periods")
    benchmark = {"name": f'{settings["universe"]["risky"]} buy and hold with reinvestment', **by_period(passive)}
    for period, values in metrics.items():
        print(period.upper(), json.dumps(values, allow_nan=False))
    print("BENCHMARK", json.dumps(benchmark, allow_nan=False))
    print(f"DEFENSIVE_ASSET_FILLS: {int(official['defensive_fill'].sum())}")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": settings["strategy"],
        "data_range": {
            "start": str(official.index[0].date()), "end": str(official.index[-1].date()),
            "is_end": str(official.loc[:split].index[-1].date()),
            "oos_start": str(official.index[official.index > split][0].date()),
            "warmup_start": str(bars.index[0].date()),
        },
        **metrics,
        "benchmark": benchmark,
    }, allow_nan=False))


if __name__ == "__main__":
    main()

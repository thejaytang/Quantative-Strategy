"""Rolling, regularized SGLD for cross-asset ETF CVaR.

Paper (equations 6–9 and Section 4.3): https://arxiv.org/abs/2611.00578
Implementation references, used for comparison with no code copied:
PyPortfolioOpt EfficientCVaR (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
TensorFlow Probability preconditioned SGLD (Apache-2.0):
https://github.com/tensorflow/probability/blob/main/tensorflow_probability/python/optimizer/sgld.py
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from numba import njit
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
LOSS_SCALE = 100.0  # Daily losses in percentage points, common to the whole universe.
PRICE_ADJUSTMENT = "yfinance split-adjusted Open/Close; ex-date distributions reinvested"


def price_frames(values, dates, symbols):
    index = pd.DatetimeIndex(dates, name="Date")
    if index.empty or index.hasnans or not index.is_monotonic_increasing or not index.is_unique:
        raise ValueError("Expected a nonempty, ordered set of unique daily bars")
    if values.shape != (3, len(index), len(symbols)):
        raise ValueError("Expected open, close and distribution panels for the configured universe")
    bad = (~np.isfinite(values)).any(axis=0) | (values[:2] <= 0).any(axis=0) | (values[2] < 0)
    if bad.any():
        day, asset = np.argwhere(bad)[0]
        raise ValueError(f"Missing or invalid price data for {symbols[asset]} on {index[day].date()}")
    return tuple(pd.DataFrame(panel, index=index, columns=symbols) for panel in values)


def load_prices(symbols, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = sha256(repr((symbols, str(start.date()), str(end.date()))).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yf_daily_cash_actions_v1_{key}.npz"
    if cache_path.exists():
        with np.load(cache_path, allow_pickle=False) as cached:
            frames = price_frames(cached["panels"], cached["dates"], symbols)
            fetched_at = cached["fetched_at"].item()
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError("Cache timestamp must include its time zone")
        return (*frames, fetched_at)

    with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as session_cache:
        yf.set_tz_cache_location(session_cache)
        history = yf.download(
            symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
            interval="1d", auto_adjust=False, actions=True, progress=False, timeout=12,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if history is None or history.empty:
        raise RuntimeError("Yahoo Finance returned no daily bars")

    opens = history["Open"].reindex(columns=symbols)
    closes = history["Close"].reindex(columns=symbols)
    dividends = history["Dividends"].reindex(columns=symbols)
    if dividends.isna().any().any():
        raise ValueError("Missing Yahoo Finance dividend event data")
    distributions = dividends
    if "Capital Gains" in history.columns.get_level_values(0):
        gains = history["Capital Gains"].reindex(columns=symbols).fillna(0.0)
        distributions = dividends + gains
    dates = opens.index.to_numpy(dtype="datetime64[D]")
    values = np.stack([opens.to_numpy(), closes.to_numpy(), distributions.to_numpy()])
    frames = price_frames(values, dates, symbols)
    if frames[0].index[0] != start or frames[0].index[-1] != end:
        raise ValueError("Yahoo Finance history must cover the configured first and last data sessions")

    with NamedTemporaryFile(dir=cache_dir, prefix="prices-", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            np.savez_compressed(temp, panels=values, dates=dates, fetched_at=fetched_at)
            temp.flush()
            temp_path.replace(cache_path)
        finally:
            temp_path.unlink(missing_ok=True)
    return (*frames, fetched_at)


def gross_returns(opens, closes, distributions):
    # Yahoo OHLC and cash amounts are already in the same split-adjusted units.
    # This ex-date basis uses only the previous close and the cash action at this open.
    prior_basis = closes.shift(1) - distributions
    if (prior_basis.iloc[1:] <= 0).any().any():
        raise ValueError("Cash distributions must be smaller than the previous close")
    return opens / prior_basis, closes / opens


@njit
def sgld_weights(losses, draws, noise, step_size, confidence, regularization, average_last):
    asset_count = losses.shape[1]
    steps, batch_size = draws.shape
    theta = np.zeros(asset_count + 1)
    averaged = np.zeros(asset_count)
    tail_scale = 1.0 / ((1.0 - confidence) * batch_size)

    for step in range(steps + 1):
        logits = theta[1:]
        weights = np.exp(logits - np.max(logits))
        weights /= weights.sum()
        if step > steps - average_last:
            averaged += weights
        if step == steps:
            break

        gradient = 2.0 * regularization * theta
        gradient[0] += 1.0
        for scenario_idx in draws[step]:
            scenario = losses[scenario_idx]
            portfolio_loss = np.dot(scenario, weights)
            if portfolio_loss >= theta[0]:
                gradient[0] -= tail_scale
                # The softmax Jacobian times the scenario loss vector.
                for asset in range(asset_count):
                    gradient[asset + 1] += tail_scale * weights[asset] * (scenario[asset] - portfolio_loss)

        theta += noise[step] - step_size * gradient

    return averaged / averaged.sum()


def monthly_targets(returns, model, lag, fill_start):
    index = returns.index
    months = index.to_period("M")
    # A change in session month identifies the last close of the preceding month.
    signal_rows = np.flatnonzero(months[1:] != months[:-1])
    targets = {}
    lookback = model["lookback"]
    steps = model["steps"]
    step_size = model["step_size"]
    noise_scale = np.sqrt(2.0 * step_size / model["inverse_temperature"])
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        # Row zero has no preceding close to form its daily return.
        if signal_row < lookback or fill_row >= len(index) or index[fill_row] < fill_start:
            continue
        signal_date = index[signal_row]
        fill_date = index[fill_row]
        window = returns.iloc[signal_row + 1 - lookback:signal_row + 1]
        if window.index[-1] != signal_date or signal_date >= fill_date:
            raise RuntimeError("A signal must end at a close strictly before its fill")
        losses = np.ascontiguousarray(-LOSS_SCALE * window.to_numpy())
        seed = np.random.SeedSequence([model["seed"], int(signal_date.strftime("%Y%m%d"))])
        rng = np.random.default_rng(seed)
        draws = rng.integers(lookback, size=(steps, model["batch_size"]), dtype=np.int32)
        noise = rng.normal(0.0, noise_scale, size=(steps, losses.shape[1] + 1))
        weights = sgld_weights(
            losses, draws, noise, step_size, model["confidence"], model["regularization"], model["average_last"],
        )
        if not np.isfinite(weights).all() or (weights < 0).any() or not np.isclose(weights.sum(), 1.0):
            raise RuntimeError(f"Invalid SGLD weights at the close of {signal_date.date()}")
        targets[fill_date] = weights
    return targets


def rebalance(open_values, open_prices, cash, weights, friction):
    opening_value = open_values.sum() + cash
    low, high = 0.0, opening_value
    # Solve for the largest investment whose purchases and sales fund their own costs.
    for _ in range(54):
        proposed = (low + high) / 2.0
        changes = proposed * weights - open_values
        used = proposed + friction * np.abs(changes).sum()
        if used <= opening_value:
            low = proposed
        else:
            high = proposed

    target_values = low * weights
    fill_quantities = (target_values - open_values) / open_prices
    fill_values = fill_quantities * open_prices
    traded = np.abs(fill_values)
    remaining_cash = opening_value - target_values.sum() - friction * traded.sum()
    if remaining_cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance could not fund its purchases and transaction friction")
    return target_values, max(remaining_cash, 0.0), traded.sum() / opening_value, int(
        (traded > 1e-10 * opening_value).sum()
    )


def simulate(opens, overnight, intraday, dates, targets, friction):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for date, open_prices, prior_moves, session_moves in zip(
        dates, opens.loc[dates].to_numpy(), overnight.loc[dates].to_numpy(), intraday.loc[dates].to_numpy(), strict=True
    ):
        open_values = positions * prior_moves
        turnover, trade_count = 0.0, 0
        if date in targets:
            open_values, cash, turnover, trade_count = rebalance(open_values, open_prices, cash, targets[date], friction)
        positions = open_values * session_moves
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, trade_count))
        previous_value = value
    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "n_trades"])


def metrics(daily, bill_returns):
    daily_returns = daily["return"].to_numpy()
    excess = daily_returns - bill_returns.loc[daily.index].to_numpy()
    daily_vol = daily_returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    values = np.cumprod(np.r_[1.0, 1.0 + daily_returns])
    return {
        "cagr": float(values[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(daily_vol * annual_scale),
        "sharpe": float(daily_returns.mean() * annual_scale / daily_vol) if daily_vol > 0 else 0.0,
        "sharpe_excess": float(excess.mean() * annual_scale / excess_vol) if excess_vol > 0 else 0.0,
        "max_drawdown": float((values / np.maximum.accumulate(values) - 1.0).min()),
        "total_return": float(values[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def validate_inputs(dates, symbols, model, robustness, lag, friction, high_friction):
    data_start, start, split, end = dates
    if not data_start < start < split < end or len(symbols) < 3 or len(set(symbols)) != len(symbols):
        raise ValueError("Expected ordered dates and distinct symbols for at least two assets plus BIL")
    integers = [lag, model["lookback"], model["batch_size"], model["steps"], model["average_last"]]
    if any(type(value) is not int or value < 1 for value in (*integers, *robustness["lookbacks"])):
        raise ValueError("Lag, lookbacks, batch size and iteration counts must be positive integers")
    confidences = [model["confidence"], *robustness["confidences"]]
    if any(not 0.0 < conf < 1.0 for conf in confidences) or model["average_last"] > model["steps"]:
        raise ValueError("Invalid confidence level or averaging length")
    positive = [model["regularization"], model["step_size"], model["inverse_temperature"]]
    if any(not np.isfinite(value) or value <= 0 for value in positive):
        raise ValueError("Invalid SGLD regularization, step size or inverse temperature")
    if not 0 <= friction <= high_friction < 1:
        raise ValueError("Invalid all-in transaction friction")


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)

    universe = config["universe"]
    risk_free = config["risk_free"]
    symbols = [*universe, risk_free]
    dates = tuple(pd.Timestamp(config["dates"][key]) for key in ("data_start", "start", "is_end", "end"))
    data_start, start, split, end = dates
    model = config["model"]
    robustness = config["robustness"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    if min(cost, slippage) < 0:
        raise ValueError("Cost and slippage must both be nonnegative")
    friction = (cost + slippage) / 10000.0
    high_friction = friction * robustness["friction_multiplier"]
    validate_inputs(dates, symbols, model, robustness, lag, friction, high_friction)

    opens, closes, distributions, fetched_at = load_prices(symbols, data_start, end)
    overnight, intraday = gross_returns(opens, closes, distributions)
    close_returns = overnight * intraday - 1.0
    asset_opens = opens[universe]
    asset_overnight = overnight[universe]
    asset_intraday = intraday[universe]
    asset_returns = close_returns[universe]

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    is_returns = asset_returns.loc[:split]
    is_targets = monthly_targets(is_returns, model, lag, start)
    if not is_targets:
        raise ValueError("No in-sample trades. Check start date, warm-up and lag")
    first_fill = min(is_targets)
    is_dates = is_returns.loc[first_fill:].index
    bill_returns = close_returns[risk_free].copy()
    bill_returns.loc[first_fill] = intraday.at[first_fill, risk_free] - 1.0

    cases = [("lookback", value) for value in robustness["lookbacks"]]
    cases.extend(("confidence", value) for value in robustness["confidences"])
    print("ROBUSTNESS IS ONLY", flush=True)
    for parameter, value in cases:
        variant_targets = monthly_targets(is_returns, {**model, parameter: value}, lag, start)
        if variant_targets.keys() != is_targets.keys():
            raise ValueError("Provide enough warm-up for all in-sample sensitivity cases")
        variant_daily = simulate(asset_opens, asset_overnight, asset_intraday, is_dates, variant_targets, friction)
        print(f"ROBUSTNESS {parameter}={value}: {json.dumps(metrics(variant_daily, bill_returns), allow_nan=False)}")
    higher_cost_daily = simulate(asset_opens, asset_overnight, asset_intraday, is_dates, is_targets, high_friction)
    print(f"ROBUSTNESS friction={high_friction * 10000:g}bps: "
          f"{json.dumps(metrics(higher_cost_daily, bill_returns), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(cases) + 2}", flush=True)

    oos_targets = monthly_targets(asset_returns, model, lag, split + pd.Timedelta(days=1))
    targets = is_targets | oos_targets
    full_dates = asset_returns.loc[first_fill:].index
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(targets, equal_weights)
    strategy_daily = simulate(asset_opens, asset_overnight, asset_intraday, full_dates, targets, friction)
    benchmark_daily = simulate(asset_opens, asset_overnight, asset_intraday, full_dates, benchmark_targets, friction)
    if not oos_targets or strategy_daily.loc[full_dates > split, "n_trades"].sum() == 0:
        raise ValueError("No out-of-sample trades. Check the configured sample split and end date")

    masks = {"is": full_dates <= split, "oos": full_dates > split, "full": slice(None)}
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_fill.date().isoformat(), "end": full_dates[-1].date().isoformat()},
    }
    print(f"EXECUTION: {lag}-session signal lag; first fill {first_fill.date()} open; {cost:g}bps cost + {slippage:g}bps slippage")
    print("BENCHMARK: monthly equal weight, identical universe, fill dates and friction")
    print(f"RISK_FREE: {risk_free} total return over the same daily measurement interval")
    for period, mask in masks.items():
        results[period] = metrics(strategy_daily.loc[mask], bill_returns)
        benchmark = metrics(benchmark_daily.loc[mask], bill_returns)
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
        print(f"BENCHMARK_{period.upper()}: {json.dumps(benchmark, allow_nan=False)}")
    results["benchmark"] = benchmark
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

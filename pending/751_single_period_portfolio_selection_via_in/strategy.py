"""Rolling cross-asset CRRA information projection for candidate C301.

Paper (Yang and Gastpar, 2026): https://arxiv.org/abs/2605.03184
Algorithm and numerical appendix: https://arxiv.org/html/2605.03184v2
Related implementations reviewed for ideas only, with no copied source:
  Universal Portfolios (Feedback MIT License): https://github.com/Marigold/universal-portfolios
  https://pypi.org/project/universal-portfolios/
  https://raw.githubusercontent.com/Marigold/universal-portfolios/master/universal/algos/bcrp.py
  https://raw.githubusercontent.com/Marigold/universal-portfolios/master/universal/algos/eg.py
  BA_class (MIT): https://github.com/sgttwld/BA_class
  https://raw.githubusercontent.com/sgttwld/BA_class/master/BA_class.py
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
QUOTE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-normalized OHLC, distributions reinvested at the ex-date open"
)
SESSIONS_PER_YEAR = 252
OPTIMALITY_TOL = 1e-9


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    rho: float

    def __post_init__(self):
        if not isinstance(self.lookback_sessions, int) or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two.")
        if not 0 < self.rho < 1:
            raise ValueError("This implementation uses the paper's descent regime 0 < rho < 1.")


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if not isinstance(self.signal_lag_sessions, int) or self.signal_lag_sessions < 1:
            raise ValueError("signal_lag_sessions must be a positive integer.")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.friction_rate < 1):
            raise ValueError("Costs and slippage must be nonnegative and sum to less than 10,000 bps.")

    @property
    def friction_rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def validate_quotes(quotes, start, end):
    if not isinstance(quotes.index, pd.DatetimeIndex) or len(quotes) < 2:
        raise ValueError("Yahoo daily history is empty or has an invalid index.")
    if not quotes.index.is_unique or not quotes.index.is_monotonic_increasing:
        raise ValueError("Yahoo daily history must be sorted with one row per session.")
    if not (start <= quotes.index[0] <= start + pd.Timedelta(days=7)) or not (
        end - pd.Timedelta(days=7) <= quotes.index[-1] <= end
    ):
        raise ValueError("Yahoo daily history does not cover the requested date range.")
    values = quotes.to_numpy()
    if not np.isfinite(values).all() or not (quotes[["Open", "Close"]] > 0).all().all():
        raise ValueError("Missing or invalid daily quotes or corporate actions in Yahoo history.")
    if (quotes[["Dividends", "Capital Gains", "Stock Splits"]] < 0).any().any():
        raise ValueError("Negative corporate action in Yahoo daily history.")


def load_quotes(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    request = json.dumps([tickers, start.date().isoformat(), end.date().isoformat()])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    snapshot = CACHE / f"yahoo_ohlc_actions_v1_{key}.csv"
    columns = pd.MultiIndex.from_product([QUOTE_FIELDS, tickers])
    if snapshot.exists():
        with snapshot.open(encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip()).isoformat()
            quotes = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
        quotes = quotes.reindex(columns=columns)
        validate_quotes(quotes, start, end)
        return quotes, fetched_at

    with TemporaryDirectory(prefix="yfinance_", dir=CACHE) as transient:
        yf.set_tz_cache_location(transient)
        raw = yf.download(
            tickers,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            progress=False,
            threads=False,
            timeout=12,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if raw is None or raw.empty:
        raise RuntimeError("No Yahoo Finance data received. Retry with network access.")
    for ticker in tickers:
        if ("Capital Gains", ticker) not in raw.columns:
            raw[("Capital Gains", ticker)] = 0.0
    quotes = raw.reindex(columns=columns).sort_index()
    validate_quotes(quotes, start, end)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as target:
        target.write(fetched_at + "\n")
        quotes.to_csv(target)
    Path(target.name).replace(snapshot)
    return quotes, fetched_at


def price_relatives(quotes):
    opens = quotes["Open"]
    closes = quotes["Close"]
    distributions = quotes["Dividends"] + quotes["Capital Gains"]
    # Yahoo OHLC is split-normalized. An existing position receives each
    # distribution on its ex-date and reinvests at that morning's quote.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def information_projection(net_payoffs, rho):
    """Alternate the empirical state tilt and the fixed-law KL portfolio step."""
    asset_count = net_payoffs.shape[1]
    weights = np.full(asset_count, 1.0 / asset_count)
    simplex = {
        "type": "eq",
        "fun": lambda candidate: candidate.sum() - 1,
        "jac": lambda candidate: np.ones_like(candidate),
    }
    bounds = [(0.0, 1.0)] * asset_count
    for _ in range(100):
        payoff_return = net_payoffs @ weights
        tilt = np.exp((1 - rho) * np.log1p(payoff_return))
        state_mass = tilt / tilt.sum()  # The empirical prior is uniform over rows.
        gradient = (state_mass / (1 + payoff_return)) @ net_payoffs
        # The simplex linearization gap bounds the loss in concave log CE.
        if gradient.max() - gradient @ weights <= OPTIMALITY_TOL:
            return weights

        def kl_loss(candidate):
            net = net_payoffs @ candidate
            # Scale both the loss and gradient for daily-payoff conditioning.
            return (
                -10_000 * (state_mass @ np.log1p(net)),
                -10_000 * ((state_mass / (1 + net)) @ net_payoffs),
            )

        step = minimize(
            kl_loss, weights, jac=True, bounds=bounds, constraints=simplex,
            method="SLSQP", options={"ftol": 1e-12, "maxiter": 100},
        )
        if not step.success:
            raise RuntimeError(f"KL portfolio step failed: {step.message}")
        weights = np.where(step.x > 1e-10, step.x, 0.0)
        weights /= weights.sum()
    raise RuntimeError("Information projection did not reach the simplex optimality tolerance.")


def build_targets(net_payoffs, evaluation_start, model, lag):
    index = net_payoffs.index
    scenarios = net_payoffs.to_numpy()
    months = index.to_period("M")
    first_sessions = np.flatnonzero(months[1:] != months[:-1]) + 1
    targets = {}
    for first in first_sessions:
        signal = first - 1
        fill = signal + lag
        if fill >= len(index) or index[fill] < evaluation_start:
            continue
        if signal < model.lookback_sessions:
            raise ValueError(f"Insufficient warm-up returns for signal at {index[signal].date()}.")
        sample = scenarios[signal - model.lookback_sessions + 1:signal + 1]
        try:
            weights = information_projection(sample, model.rho)
        except RuntimeError as error:
            raise RuntimeError(f"Signal at {index[signal].date()}: {error}") from error
        targets[index[fill]] = weights
    return targets


def rebalance(open_positions, cash, weights, rate):
    open_value = cash + open_positions.sum()

    def cash_after(traded):
        sells = -np.minimum(traded, 0).sum()
        buys = np.maximum(traded, 0).sum()
        return cash + sells * (1 - rate) - buys * (1 + rate)

    # Find the largest affordable portfolio value. Sells finance buys at the
    # same opening marks. Keep the feasible bracket endpoint to preserve cash.
    low, high = 0.0, open_value
    for _ in range(52):
        middle = (low + high) / 2
        if cash_after(middle * weights - open_positions) >= 0:
            low = middle
        else:
            high = middle
    positions = low * weights
    traded = positions - open_positions
    cash = cash_after(traded)
    if cash < 0:
        raise RuntimeError("Opening rebalance overran the available cash.")
    turnover = np.abs(traded).sum() / open_value
    fills = int(np.count_nonzero(np.abs(traded) > 1e-10 * open_value))
    return positions, cash, turnover, fills


def simulate(overnight, intraday, targets, execution):
    positions = np.zeros(len(overnight.columns))
    cash = previous_value = 1.0
    records = []
    for date, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        positions *= gap
        turnover, fills = 0.0, 0
        if date in targets:
            positions, cash, turnover, fills = rebalance(
                positions, cash, targets[date], execution.friction_rate
            )
        positions *= session
        close_value = cash + positions.sum()
        records.append((close_value / previous_value - 1.0, turnover, fills))
        previous_value = close_value
    return pd.DataFrame(records, index=overnight.index, columns=["return", "turnover", "n_trades"])


def run_model(overnight, intraday, universe, start, model, execution):
    overnight = overnight[universe]
    intraday = intraday[universe]
    net_payoffs = overnight * intraday - 1.0
    targets = build_targets(net_payoffs, start, model, execution.signal_lag_sessions)
    return simulate(overnight.loc[start:], intraday.loc[start:], targets, execution), targets


def metrics(daily, risk_free):
    returns = daily["return"]
    excess = returns - risk_free.loc[daily.index]
    growth = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(SESSIONS_PER_YEAR)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(SESSIONS_PER_YEAR))
        if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, risk_free, oos_start):
    return {
        "is": metrics(daily.loc[daily.index < oos_start], risk_free),
        "oos": metrics(daily.loc[oos_start:], risk_free),
        "full": metrics(daily, risk_free),
    }


def robustness_cases(model, execution, settings):
    for rho in settings["rho"]:
        yield f"rho={rho:g}", replace(model, rho=rho), execution
    for lookback in settings["lookback_sessions"]:
        yield f"lookback_sessions={lookback}", replace(model, lookback_sessions=lookback), execution
    multiplier = settings["friction_multiplier"]
    if not multiplier > 1:
        raise ValueError("The robustness friction multiplier must exceed one.")
    yield f"frictions={multiplier:g}x", model, replace(
        execution,
        cost_bps=execution.cost_bps * multiplier,
        slippage_bps=execution.slippage_bps * multiplier,
    )


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    start_data, start, oos_start, end = (
        pd.Timestamp(config["dates"][key]) for key in ("download_start", "start", "oos_start", "end")
    )
    if not start_data < start < oos_start < end:
        raise ValueError("Require download_start < start < oos_start < end.")
    universe = config["universe"]
    proxy = config["risk_free_proxy"]
    tickers = [*universe, proxy]
    if len(universe) < 2 or len(tickers) != len(set(tickers)):
        raise ValueError("Provide at least two distinct assets and a separate risk-free proxy.")
    if any(not (ticker.isascii() and ticker.isalpha() and ticker.isupper()) for ticker in tickers):
        raise ValueError("Use uppercase US ETF tickers.")
    model = Model(**config["model"])
    execution = Execution(**config["execution"])

    quotes, fetched_at = load_quotes(tickers, start_data, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    overnight, intraday = price_relatives(quotes)
    evaluation_index = quotes.loc[start:].index
    is_index = evaluation_index[evaluation_index < oos_start]
    oos_index = evaluation_index[evaluation_index >= oos_start]
    if len(is_index) < 2 or len(oos_index) < 2:
        raise ValueError("Both evaluation periods require at least two sessions.")
    risk_free = overnight[proxy] * intraday[proxy] - 1.0
    risk_free.loc[evaluation_index[0]] = intraday.at[evaluation_index[0], proxy] - 1.0

    is_overnight = overnight.loc[overnight.index < oos_start]
    is_intraday = intraday.loc[intraday.index < oos_start]
    official_is, _ = run_model(is_overnight, is_intraday, universe, start, model, execution)
    print("ROBUSTNESS (IS only, official specification fixed in config.yaml)", flush=True)
    is_risk_free = risk_free.loc[is_index]
    print(f"  official rho={model.rho:g} lookback={model.lookback_sessions} "
          + json.dumps(metrics(official_is, is_risk_free), allow_nan=False), flush=True)
    tried = {(model, execution)}
    for label, trial_model, trial_execution in robustness_cases(model, execution, config["robustness"]):
        combination = (trial_model, trial_execution)
        if combination in tried:
            continue
        trial, _ = run_model(is_overnight, is_intraday, universe, start, trial_model, trial_execution)
        tried.add(combination)
        print(f"  {label} " + json.dumps(metrics(trial, is_risk_free), allow_nan=False), flush=True)

    daily_results, targets = run_model(overnight, intraday, universe, start, model, execution)
    pd.testing.assert_frame_equal(daily_results.loc[is_index], official_is, check_exact=True)
    official = period_metrics(daily_results, risk_free, oos_start)
    if not official["is"]["n_trades"] or not official["oos"]["n_trades"]:
        raise RuntimeError("The official strategy requires fills in both evaluation periods.")
    equal = np.full(len(universe), 1.0 / len(universe))
    benchmark_daily = simulate(
        overnight.loc[start:, universe], intraday.loc[start:, universe],
        dict.fromkeys(targets, equal), execution,
    )
    benchmark = period_metrics(benchmark_daily, risk_free, oos_start)
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": is_index[0].date().isoformat(),
            "end": oos_index[-1].date().isoformat(),
            "is_end": is_index[-1].date().isoformat(),
            "oos_start": oos_index[0].date().isoformat(),
        },
        **official,
        "benchmark": {"name": "monthly equal weight, same universe", **benchmark["full"], **benchmark},
    }
    for period in ("is", "oos", "full"):
        print(f"{period.upper()} strategy " + json.dumps(official[period], allow_nan=False))
        print(f"{period.upper()} benchmark " + json.dumps(benchmark[period], allow_nan=False))
    print("BACKTEST_STATUS: 已回测（待审阅）")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

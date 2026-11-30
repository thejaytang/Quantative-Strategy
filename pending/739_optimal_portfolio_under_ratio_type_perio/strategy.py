"""Factor-conditioned ratio utility at monthly ETF rebalances.

Paper: Wenyuan Wang, Kaixin Yan, Xiang Yu (2024), https://arxiv.org/abs/2411.13579
Numerical setup: https://arxiv.org/html/2411.13579v2

Related methods and examples (independent implementation):
CORN (Feedback MIT License):
https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/corn.py
https://github.com/Marigold/universal-portfolios/blob/master/LICENSE
https://pypi.org/project/universal-portfolios/
Finite-outcome Kelly (GPL-3.0):
https://github.com/cvxgrp/kelly_code/blob/master/finite_outcome.ipynb
QuantConnect rolling Sortino research:
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
Cvxportfolio (GPL-3.0):
https://www.cvxportfolio.com/en/stable/examples/paper_examples/single_period_opt.html
https://pypi.org/project/cvxportfolio/
"""

import gzip
import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize
from scipy.special import expit, softmax


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]
TRADE_TOLERANCE = 1e-10


@dataclass(frozen=True)
class Settings:
    alpha: float
    gamma: float
    risky_cap: float
    factor_sessions: int
    scenario_sessions: int
    lookback_sessions: int
    kernel_bandwidth: float
    kernel_mix: float
    use_factor: bool
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if not (0 < self.alpha < 1 and self.gamma == 1 and 0 < self.risky_cap <= 1):
            raise ValueError("Require 0 < alpha < 1, gamma = 1 and 0 < risky cap <= 1")
        if not (self.factor_sessions >= 2 and self.lookback_sessions > self.scenario_sessions >= 1
                and self.signal_lag_sessions >= 1):
            raise ValueError("Invalid lookback, scenario horizon, factor window or signal lag")
        if not (self.kernel_bandwidth > 0 and 0 <= self.kernel_mix <= 1):
            raise ValueError("Invalid kernel bandwidth or mixture")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.friction < 1):
            raise ValueError("Invalid fee or slippage")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    total_return_opens: np.ndarray
    state: np.ndarray
    cash_proxy_returns: pd.Series


def load_quotes(symbols, start, end):
    """Download split-restated Yahoo bars and actions, or reuse the same snapshot."""
    CACHE.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(repr((symbols, start, end)).encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_daily_{cache_key}.csv.gz"
    from_cache = path.exists()
    if from_cache:
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            fetched_at = datetime.fromisoformat(stream.readline().strip())
            quotes = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True,
                                 dtype=str).astype(float)
    else:
        histories = {}
        with TemporaryDirectory(dir=CACHE) as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            for symbol in symbols:
                history = yf.Ticker(symbol).history(
                    start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=15,
                )
                if "Capital Gains" not in history:
                    history["Capital Gains"] = 0.0
                if not set(FIELDS).issubset(history):
                    raise RuntimeError(f"Missing Yahoo Finance prices or actions for {symbol}")
                history.index = history.index.tz_localize(None)
                histories[symbol] = history[FIELDS]
        fetched_at = datetime.now(timezone.utc)
        # The outer join exposes dates missing for any individual symbol.
        quotes = pd.concat(histories, axis=1)

    dates = quotes.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.empty or dates.hasnans
            or not dates.is_unique or not dates.is_monotonic_increasing):
        raise ValueError("Invalid shared session dates")
    if not (start <= dates[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("Yahoo Finance history does not cover the requested dates")
    for symbol in symbols:
        bars = quotes[symbol][FIELDS].to_numpy(dtype=float)
        if not np.isfinite(bars).all() or (bars[:, :2] <= 0).any() or (bars[:, 2:] < 0).any():
            raise ValueError(f"Missing or invalid daily prices or distributions for {symbol}")

    if not from_cache:
        with NamedTemporaryFile(dir=CACHE, delete=False) as stream:
            temporary_path = Path(stream.name)
        try:
            with gzip.open(temporary_path, "wt", encoding="utf-8") as stream:
                stream.write(fetched_at.isoformat() + "\n")
                quotes.to_csv(stream)
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return quotes, fetched_at


def prepare_market(quotes, instruments, factor, settings):
    opens = quotes.xs("Open", axis=1, level=1)
    closes = quotes.xs("Close", axis=1, level=1)
    distributions = (quotes.xs("Dividends", axis=1, level=1)
                     + quotes.xs("Capital Gains", axis=1, level=1))
    # Forward accumulation credits the distribution only from its ex-date open.
    reinvestment = (1 + distributions / opens).cumprod()
    total_close = closes * reinvestment
    relative = np.log(total_close[factor["equity"]] / total_close[factor["bonds"]])
    window = settings.factor_sessions
    scale = relative.diff().rolling(window).std(ddof=0) * np.sqrt(window)
    state = relative.diff(window) / scale.where(scale > 0)
    return Market(
        quotes.index, opens[instruments].to_numpy(), closes[instruments].to_numpy(),
        distributions[instruments].to_numpy(), (opens * reinvestment)[instruments].to_numpy(),
        state.to_numpy(), total_close[instruments[-1]].pct_change(),
    )


def scenario_sample(market, signal_day, settings):
    """Pair completed returns with the states observable at both decision times."""
    lag = settings.signal_lag_sessions
    first_exit = signal_day - settings.lookback_sessions + 1
    if first_exit - settings.scenario_sessions - lag < settings.factor_sessions:
        raise ValueError(f"Insufficient warm-up before {market.dates[signal_day].date()}")
    exits = np.arange(first_exit, signal_day + 1)
    entries = exits - settings.scenario_sessions
    gross = market.total_return_opens[exits] / market.total_return_opens[entries]
    if not settings.use_factor:
        return gross, np.full(len(exits), 1 / len(exits))

    entry_states = market.state[entries - lag]
    exit_states = market.state[exits - lag]
    distance = (entry_states - market.state[signal_day]) / settings.kernel_bandwidth
    if not np.isfinite(distance).all() or not np.isfinite(exit_states).all():
        raise ValueError(f"Undefined factor state by {market.dates[signal_day].date()}")
    probabilities = settings.kernel_mix * softmax(-0.5 * distance**2)
    probabilities += (1 - settings.kernel_mix) / len(exits)
    tilted = probabilities * (0.75 + 0.25 * expit(exit_states))
    return gross, tilted / tilted.sum()


def select_weights(market, signal_day, settings):
    gross, probability = scenario_sample(market, signal_day, settings)
    defensive_gross = gross[:, -1]
    excess = gross[:, :-1] - defensive_gross[:, None]
    risky_count = excess.shape[1]
    cap = settings.risky_cap
    alpha = settings.alpha

    def loss(risky_weights):
        portfolio_gross = defensive_gross + excess @ risky_weights
        utility = np.expm1(alpha * np.log(portfolio_gross)) / alpha
        marginal = probability * portfolio_gross ** (alpha - 1)
        return -(probability @ utility), -(marginal @ excess)

    cap_constraint = {"type": "ineq", "fun": lambda weights: cap - weights.sum(),
                      "jac": lambda weights: -np.ones_like(weights)}
    solution = minimize(
        loss, np.full(risky_count, cap / risky_count), jac=True, method="SLSQP",
        bounds=[(0, cap)] * risky_count, constraints=cap_constraint,
        options={"ftol": 1e-12, "maxiter": 150},
    )
    risky_weights = solution.x
    if (not solution.success or not np.isfinite(risky_weights).all()
            or risky_weights.min() < -1e-9 or risky_weights.sum() > cap + 1e-9):
        day = market.dates[signal_day].date()
        raise RuntimeError(f"Utility optimization failed on {day}: {solution.message}")
    risky_weights = np.maximum(risky_weights, 0)
    if risky_weights.sum() > cap:
        risky_weights *= cap / risky_weights.sum()
    return np.r_[risky_weights, max(0.0, 1 - risky_weights.sum())]


def execute_at_open(positions, open_prices, cash, weights, friction):
    """Size from the open and find a post-cost budget backed by cash and sales."""
    current_values = positions * open_prices
    opening_value = current_values.sum() + cash
    current_weights = current_values / opening_value
    if friction == 0:
        invested_fraction = 1.0
    else:
        lower, upper = 0.0, 1.0
        # The residual is increasing in the fraction because friction is below one.
        for _ in range(48):
            midpoint = (lower + upper) / 2
            traded = np.abs(midpoint * weights - current_weights).sum()
            if midpoint + friction * traded <= 1:
                lower = midpoint
            else:
                upper = midpoint
        invested_fraction = lower

    target_values = opening_value * invested_fraction * weights
    trades = target_values - current_values
    turnover = np.abs(trades).sum() / opening_value
    # Sales and buys are included in the same open rebalance, each charged per side.
    cash_after = cash - trades.sum() - opening_value * turnover * friction
    if cash_after < -opening_value * 1e-12:
        raise RuntimeError("Opening fills exceeded available cash")
    trade_count = np.count_nonzero(np.abs(trades) > opening_value * TRADE_TOLERANCE)
    return target_values / open_prices, max(0.0, cash_after), turnover, trade_count


def simulate(market, start, settings, fixed_weights=None):
    dates = market.dates
    first = dates.searchsorted(start)
    monthly_open = ~dates.to_period("M").duplicated()
    if first >= len(dates) or not monthly_open[first]:
        raise ValueError("Backtest start must resolve to the first trading session of a month")

    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, len(dates)):
        open_prices = market.opens[day]
        positions *= 1 + market.distributions[day] / open_prices
        turnover = trades = 0
        if monthly_open[day]:
            signal_day = day - settings.signal_lag_sessions
            if signal_day < 0:
                raise ValueError(f"No earlier signal date for {dates[day].date()}")
            weights = (select_weights(market, signal_day, settings)
                       if fixed_weights is None else fixed_weights)
            positions, cash, turnover, trades = execute_at_open(
                positions, open_prices, cash, weights, settings.friction,
            )
        closing_value = positions @ market.closes[day] + cash
        rows.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=dates[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_proxy_returns):
    daily_return = daily_results["return"].to_numpy()
    excess = daily_return - cash_proxy_returns.loc[daily_results.index].to_numpy()
    if len(daily_return) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two days with finite portfolio and cash-proxy returns")
    years = len(daily_return) / SESSIONS_PER_YEAR
    scale = np.sqrt(SESSIONS_PER_YEAR)
    growth = np.r_[1.0, np.cumprod(1 + daily_return)]
    volatility = daily_return.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(daily_return.mean() / volatility * scale) if volatility else 0.0,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else 0.0,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    settings = Settings(**config["model"], **config["execution"])
    instruments = [*config["universe"], config["cash_proxy"]]
    if len(instruments) < 2 or len(set(instruments)) != len(instruments):
        raise ValueError("Require distinct risky instruments and a separate defensive ETF")
    factor = config["factor"]
    if factor["equity"] == factor["bonds"]:
        raise ValueError("The state requires two distinct factor ETFs")
    symbols = list(dict.fromkeys([*instruments, factor["equity"], factor["bonds"]]))
    data_start, start, is_end, end = (pd.Timestamp(config["dates"][key])
                                       for key in ("data_start", "start", "is_end", "end"))
    if not data_start < start <= is_end < end:
        raise ValueError("Invalid date ordering")
    quotes, fetched_at = load_quotes(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-restated prices; forward ex-date open reinvestment")

    in_sample_quotes = quotes.loc[:is_end]
    market_is = prepare_market(in_sample_quotes, instruments, factor, settings)
    daily_is = simulate(market_is, start, settings)
    trials = {settings}
    print("ROBUSTNESS (IS only)")
    print(f"  default: {json.dumps(metrics(daily_is, market_is.cash_proxy_returns), allow_nan=False)}")
    for name, overrides in config["robustness"].items():
        variant = replace(settings, **overrides)
        if variant in trials:
            continue
        variant_market = prepare_market(in_sample_quotes, instruments, factor, variant)
        variant_daily = simulate(variant_market, start, variant)
        score = metrics(variant_daily, variant_market.cash_proxy_returns)
        trials.add(variant)
        print(f"  {name}: {json.dumps(score, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")

    market = prepare_market(quotes, instruments, factor, settings)
    daily_results = simulate(market, start, settings)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], daily_is, check_exact=True)
    print("IS_PREFIX_CHECK: matched the run on truncated raw quotes")
    daily_oos = daily_results.loc[daily_results.index > is_end]
    static_weights = np.r_[np.full(len(instruments) - 1, settings.risky_cap / (len(instruments) - 1)),
                           1 - settings.risky_cap]
    benchmark = simulate(market, start, settings, fixed_weights=static_weights)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        "is": metrics(daily_is, market_is.cash_proxy_returns),
        "oos": metrics(daily_oos, market.cash_proxy_returns),
        "full": metrics(daily_results, market.cash_proxy_returns),
        "benchmark": {"name": "Monthly equal-risky-ETF weights and fixed BIL allocation",
                      **metrics(benchmark, market.cash_proxy_returns)},
    }
    if results["full"]["n_trades"] == 0:
        raise RuntimeError("The default backtest produced no ETF fills")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

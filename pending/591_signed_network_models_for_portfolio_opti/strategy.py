"""Monthly signed-network selection and long-only minimum variance.

Paper: Bibhas Adhikari (2025), https://arxiv.org/abs/2510.05377
Related implementations consulted; all strategy code is independently written:
- je-suis-tm/graph-theory (Apache-2.0):
  https://github.com/je-suis-tm/graph-theory/blob/master/Portfolio%20Optimization%20project/portfolio%20optimiziation.ipynb
  https://github.com/je-suis-tm/graph-theory/blob/master/LICENSE
- QuantConnect Documentation (Apache-2.0):
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/uncorrelated-assets
  https://github.com/QuantConnect/Documentation
- Millington and Niranjan replication (no license listed):
  https://github.com/shazzzm/partial_correlation_financial_networks
- Riskfolio-Lib (BSD-3-Clause): https://github.com/dcajasn/Riskfolio-Lib
  https://pypi.org/project/riskfolio-lib/
"""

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
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TIME_LIMIT_SECONDS = 12 * 60
PRICE_FIELDS = ("Open", "Close", "Dividends", "Capital Gains")
FILL_TOLERANCE = 1e-10


@dataclass(frozen=True)
class Specification:
    lookback: int
    subset_size: int
    lag: int
    commission_bps: float
    slippage_bps: float
    rank_by: str = "hedge_score_times_mean"

    @property
    def friction(self):
        return (self.commission_bps + self.slippage_bps) / 10_000

    def validate(self, universe_size):
        if type(self.lookback) is not int or self.lookback < 2:
            raise ValueError("Lookback must be an integer of at least two sessions.")
        if type(self.lag) is not int or self.lag < 1:
            raise ValueError("Signal lag must be at least one trading session.")
        if type(self.subset_size) is not int or not 2 <= self.subset_size <= universe_size:
            raise ValueError("Subset size must be between two and the size of the universe.")
        if not (0 <= self.commission_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Costs and slippage must be nonnegative and total less than 100%.")


def load_prices(symbols, start, end):
    start, end = start.date().isoformat(), end.date().isoformat()
    request = (symbols, start, end, PRICE_FIELDS)
    cache_id = hashlib.sha256(repr(request).encode()).hexdigest()[:16]
    cache_path = CACHE / f"yfinance_daily_actions_{cache_id}.csv"
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, symbols], names=["Field", "Ticker"])
    CACHE.mkdir(exist_ok=True)
    cached = cache_path.is_file()
    if cached:
        with cache_path.open() as source:
            fetched_at = source.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip")
    else:
        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=CACHE) as client_cache:
            yf.set_tz_cache_location(client_cache)
            prices = yf.download(
                symbols, start=start, end=end_exclusive, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, ignore_tz=True, progress=False,
                threads=False, timeout=12,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    prices = prices.reindex(columns=columns).sort_index().loc[start:end]
    if (prices.empty or prices.index.has_duplicates or prices.index[0] != pd.Timestamp(start)
            or prices.index[-1] != pd.Timestamp(end)):
        raise RuntimeError(f"Expected unique sessions including {start} and {end} from yfinance.")
    if (not np.isfinite(prices.to_numpy()).all() or (prices[["Open", "Close"]] <= 0).any().any()
            or (prices[["Dividends", "Capital Gains"]] < 0).any().any()):
        raise RuntimeError("Incomplete or invalid yfinance panel. Every ETF must cover the same sessions.")
    if not cached:
        with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as target:
            temporary_path = Path(target.name)
            try:
                target.write(f"{fetched_at}\n")
                prices.to_csv(target, index_label="Date")
                target.close()
                temporary_path.replace(cache_path)
            finally:
                temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def close_returns(open_prices, close_prices, distributions):
    """Total return with ex-date distributions reinvested at that day's open."""
    return close_prices.mul(1 + distributions / open_prices).div(close_prices.shift(1)) - 1


def hedge_scores(window, means):
    # Eq. (4): every above-mean vertex links negatively to every below-mean vertex.
    # Count those links by day without materializing the adjacency matrices.
    above = window > means
    below = window < means
    negative_degrees = above * below.sum(axis=1, keepdims=True) + below * above.sum(axis=1, keepdims=True)
    return negative_degrees.mean(axis=0) / (window.shape[1] - 1)


def minimum_variance(window):
    dimension = window.shape[1]
    covariance = np.cov(window, rowvar=False)
    scale = float(np.trace(covariance) / dimension)
    if scale <= 0:
        raise RuntimeError("The signal window has zero variance across all selected assets.")
    covariance /= scale  # Positive scalar normalization leaves the minimizer unchanged.
    ones = np.ones(dimension)
    solution = minimize(
        lambda weights: weights @ covariance @ weights,
        ones / dimension,
        jac=lambda weights: 2 * covariance @ weights,
        bounds=[(0.0, 1.0)] * dimension,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1, "jac": lambda weights: ones},
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = solution.x
    if not solution.success or weights.min() < -1e-9 or abs(weights.sum() - 1) > 1e-9:
        raise RuntimeError(f"Long-only minimum variance failed for a signal: {solution.message}")
    weights = np.where(weights > FILL_TOLERANCE, weights, 0.0)
    return weights / weights.sum()


def target_weights(window, spec):
    if spec.subset_size == window.shape[1]:
        return minimum_variance(window)
    means = window.mean(axis=0)
    rank = means if spec.rank_by == "mean" else hedge_scores(window, means) * means
    # The input columns are sorted by ticker, which breaks exact score ties.
    selected = np.argsort(-rank, kind="stable")[:spec.subset_size]
    weights = np.zeros(window.shape[1])
    weights[selected] = minimum_variance(window[:, selected])
    return weights


def monthly_schedule(dates, spec, start, end):
    month = dates.to_period("M")
    signals = np.flatnonzero(month[:-1] != month[1:])
    fills = signals + spec.lag
    first, stop = dates.searchsorted(start), dates.searchsorted(end, side="right")
    schedule = {fill: past for past, fill in zip(signals, fills) if first <= fill < stop}
    if not schedule or min(schedule.values()) < spec.lookback:
        raise RuntimeError("Evaluation needs a monthly fill and enough preceding data for every signal.")
    return schedule


def rebalance(positions, cash, opening, weights, friction):
    """Size and simulate fractional fills entirely at the observed opening prices."""
    prior_values = positions * opening
    opening_value = float(cash + prior_values.sum())
    # Solve for the value left after paying friction on actual buy/sell notionals.
    target_value = brentq(
        lambda value: value + friction * np.abs(value * weights - prior_values).sum() - opening_value,
        0.0, opening_value, xtol=opening_value * 1e-13,
    )
    changes = target_value * weights - prior_values
    changes[np.abs(changes) <= opening_value * FILL_TOLERANCE] = 0.0
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sales.sum() * (1 - friction)
    purchase_cost = buys.sum() * (1 + friction)
    if purchase_cost > available:
        buys *= available / purchase_cost
        purchase_cost = available
    cash = float(available - purchase_cost)
    positions = (prior_values - sales + buys) / opening
    traded = buys + sales
    turnover = float(traded.sum() / opening_value)
    fills = int(np.count_nonzero(traded))
    if cash < 0 or (positions < 0).any():
        raise RuntimeError("Rebalance breached the long-only, self-financing constraints.")
    return positions, cash, turnover, fills


def simulate(open_prices, close_prices, distributions, returns, spec, start, end):
    dates = close_prices.index
    schedule = monthly_schedule(dates, spec, start, end)
    opening_values = open_prices.to_numpy()
    closing_values = close_prices.to_numpy()
    actions = distributions.to_numpy()
    history = returns.to_numpy()
    first, stop = dates.searchsorted(start), dates.searchsorted(end, side="right")
    positions = np.zeros(close_prices.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, stop):
        opening = opening_values[day]
        # An ex-date distribution belongs to the positions carried from yesterday.
        positions *= 1 + actions[day] / opening
        turnover, fills = 0.0, 0
        if day in schedule:
            signal_day = schedule[day]
            if day - signal_day != spec.lag or dates[signal_day] >= dates[day]:
                raise RuntimeError("Signal does not precede its fill by the configured session lag.")
            window = history[signal_day - spec.lookback + 1:signal_day + 1]
            weights = target_weights(window, spec)
            positions, cash, turnover, fills = rebalance(positions, cash, opening, weights, spec.friction)
        end_value = float(cash + positions @ closing_values[day])
        rows.append((end_value / previous_value - 1, turnover, fills, cash))
        previous_value = end_value
    return pd.DataFrame(rows, index=dates[first:stop], columns=["return", "turnover", "fills", "cash"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.loc[daily.index].to_numpy()
    equity = np.insert(np.cumprod(1 + returns), 0, 1.0)
    root_sessions = np.sqrt(SESSIONS_PER_YEAR)
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(equity[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * root_sessions),
        "sharpe": float(root_sessions * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(root_sessions * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(equity / np.maximum.accumulate(equity) - 1)),
        "total_return": float(equity[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["fills"].sum()),
    }


def robustness_specs(spec, config):
    variants = {
        f"lookback={lookback}": replace(spec, lookback=lookback)
        for lookback in config["lookback_sessions"]
    }
    variants.update({f"subset_size={size}": replace(spec, subset_size=size) for size in config["subset_sizes"]})
    multiplier = config["friction_multiplier"]
    variants[f"friction={multiplier}x"] = replace(
        spec, commission_bps=spec.commission_bps * multiplier, slippage_bps=spec.slippage_bps * multiplier,
    )
    if config["trailing_mean_only"]:
        variants["trailing_mean_only"] = replace(spec, rank_by="mean")
    if len(set(variants.values()) | {spec}) != len(variants) + 1:
        raise ValueError("The robustness comparisons must be distinct from the default and each other.")
    return variants


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    universe = sorted(config["universe"])
    risk_free_symbol = config["risk_free"]
    if len(set(universe)) != len(universe) or risk_free_symbol != "BIL" or risk_free_symbol in universe:
        raise ValueError("Expected distinct universe tickers and BIL as a separate risk-free reference.")
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    start, end, split = dates["start"], dates["end"], dates["oos_start"]
    if not dates["warmup_start"] < start < split < end:
        raise ValueError("Expected warm-up, evaluation start, OOS start, and end in order.")
    spec = Specification(
        config["lookback_sessions"], config["subset_size"], config["signal_lag_sessions"],
        config["commission_bps"], config["slippage_bps"],
    )
    variants = robustness_specs(spec, config["robustness"])
    for variant in (spec, *variants.values()):
        variant.validate(len(universe))

    prices, fetched_at = load_prices(universe + [risk_free_symbol], dates["warmup_start"], end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distributions reinvested at open")
    distributions = prices["Dividends"] + prices["Capital Gains"]
    returns = close_returns(prices["Open"], prices["Close"], distributions)
    risk_free = returns[risk_free_symbol]
    inputs = (prices["Open"][universe], prices["Close"][universe], distributions[universe], returns[universe])
    is_end = split - pd.Timedelta(days=1)

    print("ROBUSTNESS | IS only | fixed specification for OOS and RESULTS_JSON")
    trials = 0
    # Truncate the inputs as well as the simulation so variants cannot observe OOS prices.
    is_inputs = tuple(frame.loc[:is_end] for frame in inputs)
    for label, variant in variants.items():
        report = metrics(simulate(*is_inputs, variant, start, is_end), risk_free.loc[:is_end])
        trials += 1
        print(f"  {label} {json.dumps(report, allow_nan=False)}")

    daily = simulate(*inputs, spec, start, end)
    trials += 1
    control = replace(spec, subset_size=len(universe))
    benchmark = simulate(*inputs, control, start, end)
    trials += 1
    periods = {"is": daily.loc[:is_end], "oos": daily.loc[split:], "full": daily}
    if any(len(period) < 2 or not period["fills"].sum() for period in periods.values()):
        raise RuntimeError("Each official period must have at least two sessions and actual fills.")
    reports = {key: metrics(period, risk_free) for key, period in periods.items()}
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": daily.index[0].date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **reports,
        "benchmark": metrics(benchmark, risk_free),
    }
    for key, report in reports.items():
        print(f"{key.upper()} {periods[key].index[0].date()} to {periods[key].index[-1].date()} "
              f"{json.dumps(report, allow_nan=False)}")
    print("BENCHMARK full-universe long-only minimum variance")
    for key, period in periods.items():
        print(f"  {key.upper()} {json.dumps(metrics(benchmark.loc[period.index], risk_free), allow_nan=False)}")
    print(f"LOOK_AHEAD_CHECK: trailing inputs through signal close, lag {spec.lag} session(s), opening size and fill; "
          "daily prices and ex-date actions, BIL for reporting only; split-normalized prices; "
          "fixed official parameters and IS-only variants")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


def time_limit(_signum, _frame):
    raise TimeoutError("Backtest reached its 12-minute runtime limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(TIME_LIMIT_SECONDS)
    try:
        main()
    finally:
        signal.alarm(0)

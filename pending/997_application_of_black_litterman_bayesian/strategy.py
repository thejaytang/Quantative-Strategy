"""Rolling sector pairs with Black–Litterman allocation.

Data source: Yahoo Finance daily history via yfinance (public prices and actions).
Paper: Application of Black-Litterman Bayesian in Statistical Arbitrage,
Qiqin Zhou, 2024, CC BY 4.0, https://arxiv.org/abs/2406.06706
Full text (CC BY 4.0): https://arxiv.org/html/2406.06706v1

Research references (ideas only, independent implementation):
- PyPortfolioOpt Black–Litterman source, MIT:
  https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
  https://pypi.org/project/pyportfolioopt/
- alvin-zhang-hub/pairs-trading OU implementation, license unspecified:
  https://github.com/alvin-zhang-hub/pairs-trading/blob/main/src/signals/ou_process.py
- Quantopian pairs lecture, license unspecified:
  https://github.com/quantopian/research_public/blob/master/notebooks/lectures/Introduction_to_Pairs_Trading/notebook.ipynb
- QuantConnect pairs tutorial, Apache-2.0 documentation, comparison only:
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb
- Author link in the paper, public code and license unavailable:
  https://github.coecis.cornell.edu/qz247
"""

import sys

sys.dont_write_bytecode = True

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from statsmodels.tsa.stattools import adfuller
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo Finance split-adjusted Open/Close (auto_adjust=False); "
    "cash distributions credited/debited on ex-date"
)


# --- DATA FETCH (network) ---
def download_bars(symbols, start, end, cache_dir):
    import logging

    from curl_cffi import Session
    import yfinance as yf

    class FinanceChartSession(Session):
        def request(self, method, url, **kwargs):
            chart_prefixes = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            if method.upper() != "GET" or not url.startswith(chart_prefixes):
                raise ConnectionError("Only public Yahoo Finance chart requests are allowed")
            kwargs["allow_redirects"] = False
            kwargs["timeout"] = min(kwargs.get("timeout", 8), 8)
            return super().request(method, url, **kwargs)

    # The public chart endpoint supports anonymous reads without cookie bootstrap.
    logging.getLogger("yfinance").setLevel(logging.ERROR)
    with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as runtime_cache:
        yf.set_tz_cache_location(runtime_cache)
        with FinanceChartSession(impersonate="chrome") as session:
            return yf.download(
                list(symbols), start=str(start.date()),
                end=str((end + pd.Timedelta(days=1)).date()), interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, progress=False, threads=False, timeout=8,
                session=session,
            )


def load_raw_bars(symbols, start, end):
    cache_dir = Path("data_cache")
    request = json.dumps(["yfinance-daily-split-only-actions", symbols, str(start), str(end)])
    key = sha256(request.encode("utf-8")).hexdigest()[:16]
    path = cache_dir / f"yahoo_daily_{key}.csv"
    header_prefix = b"# fetched_at="
    if not path.is_file():
        cache_dir.mkdir(exist_ok=True)
        raw = download_bars(symbols, start, end, cache_dir)
        if raw.empty or "Close" not in raw.columns.get_level_values(0):
            raise RuntimeError("Yahoo Finance did not return daily prices")
        missing = [symbol for symbol in symbols if symbol not in raw["Close"]
                   or not raw["Close"][symbol].notna().any()]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no daily prices for: {', '.join(missing)}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Preserve the yfinance table exactly as serialized, before any transformations.
        raw_csv = raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(header_prefix + fetched_at.encode("ascii") + b"\n")
                stream.write(raw_csv)
                stream.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)

    with path.open("rb") as stream:
        header = stream.readline()
        if not header.startswith(header_prefix):
            raise ValueError(f"Missing data timestamp in {path}")
        fetched_at = header[len(header_prefix):].strip().decode("ascii")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray

    def through(self, date):
        end = self.dates.searchsorted(date, side="right")
        return Market(self.dates[:end], self.opens[:end], self.closes[:end],
                      self.distributions[:end], self.returns[:end])


def prepare_market(raw, symbols, start, end):
    dates = raw.index
    if not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Yahoo Finance sessions must be unique and in chronological order")
    if dates.empty or dates[0] < start or dates[-1] > end:
        raise ValueError("Yahoo Finance returned sessions outside the download range")
    if dates[0] - start > pd.Timedelta(days=7) or end - dates[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance did not cover the requested date range")

    opens = raw["Open"].loc[:, list(symbols)].to_numpy(dtype=float)
    closes = raw["Close"].loc[:, list(symbols)].to_numpy(dtype=float)
    for prices in (opens, closes):
        invalid = np.argwhere(~np.isfinite(prices) | (prices <= 0))
        if len(invalid):
            day, symbol = invalid[0]
            raise ValueError(f"Missing or invalid bar for {symbols[symbol]} on {dates[day].date()}")

    distributions = raw["Dividends"].reindex(columns=symbols).fillna(0).to_numpy(copy=True)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=symbols).fillna(0).to_numpy()
    returns = np.full_like(closes, np.nan)
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1.0
    return Market(dates, opens, closes, distributions, returns)


@dataclass(frozen=True)
class PairFit:
    beta: float
    spread: np.ndarray
    persistence: float
    equilibrium: float
    variance: float

    @property
    def time_to_decay(self):
        return -1.0 / np.log(self.persistence)

    @property
    def score(self):
        return (self.spread[-1] - self.equilibrium) / np.sqrt(self.variance)

    @property
    def next_spread_change(self):
        return (1.0 - self.persistence) * (self.equilibrium - self.spread[-1])


def fit_pair(returns, pair):
    first, second = returns[:, pair].T
    centered_second = second - second.mean()
    second_variance = centered_second @ centered_second
    if second_variance <= 1e-12:
        return None
    beta = float(centered_second @ (first - first.mean()) / second_variance)
    if beta <= 0:
        return None
    spread = np.cumsum(first - first.mean() - beta * centered_second)

    previous, current = spread[:-1], spread[1:]
    centered_previous = previous - previous.mean()
    lag_variance = centered_previous @ centered_previous
    if lag_variance <= 1e-12:
        return None
    persistence = float(centered_previous @ (current - current.mean()) / lag_variance)
    if not 0 < persistence < 1:
        return None
    intercept = current.mean() - persistence * previous.mean()
    innovations = current - (intercept + persistence * previous)
    variance = float(innovations.var(ddof=2) / (1.0 - persistence**2))
    if variance <= 1e-12:
        return None
    return PairFit(beta, spread, persistence, float(intercept / (1.0 - persistence)), variance)


def select_pairs(recent, sector_pairs, model):
    selected = []
    for choices in sector_pairs:
        best_speed = model["selection_interval"]
        best_pair = None
        for pair in choices:
            fit = fit_pair(recent, pair)
            if fit is None or not model["min_reversion_days"] <= fit.time_to_decay < best_speed:
                continue
            stationarity = adfuller(fit.spread, maxlag=model["adf_max_lag"], regression="c",
                                    autolag=None, result_object=True)
            p_value = stationarity.pvalue
            if p_value <= model["adf_p_value"]:
                best_pair, best_speed = pair, fit.time_to_decay
        if best_pair is not None:
            selected.append(best_pair)
    return selected


def next_direction(score, previous, model):
    if previous == 1 and score < -model["exit_long_score"]:
        return 1
    if previous == -1 and score > model["exit_short_score"]:
        return -1
    if score < -model["entry_score"]:
        return 1
    if score > model["entry_score"]:
        return -1
    return 0


def allocate_weights(recent, active, benchmark_index, sector_count, model):
    gross = model["gross_budget"]
    weights = np.zeros(recent.shape[1])
    weights[benchmark_index] = gross
    if not active:
        return weights

    indices = [benchmark_index, *(index for pair, _, _ in active for index in pair)]
    sample = recent[:, indices]
    covariance = np.cov(sample, rowvar=False)
    shrinkage = model["covariance_shrinkage"]
    covariance = (1.0 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    prior_mean = sample.mean(axis=0)
    prior_covariance = model["prior_covariance_scale"] * covariance

    picking = np.zeros((len(active), len(indices)))
    views = np.empty(len(active))
    uncertainty = np.empty(len(active))
    directions = np.empty(len(active))
    for row, (_, fit, direction) in enumerate(active):
        picking[row, 1 + 2 * row:3 + 2 * row] = (1.0, -fit.beta)
        views[row] = model["view_conviction"] * fit.next_spread_change
        uncertainty[row] = fit.variance
        directions[row] = direction

    cross_covariance = prior_covariance @ picking.T
    view_covariance = picking @ cross_covariance + np.diag(uncertainty)
    posterior = prior_mean + cross_covariance @ np.linalg.solve(view_covariance, views - picking @ prior_mean)

    # Every unit allocated to a pair replaces the same gross exposure in SPY.
    mix = (picking * (directions / np.abs(picking).sum(axis=1))[:, None]).T
    mix[0] = -1.0
    baseline = weights[indices]
    risk_aversion = model["risk_aversion"]
    curvature = SESSIONS_PER_YEAR * risk_aversion * (mix.T @ covariance @ mix)
    slope = SESSIONS_PER_YEAR * mix.T @ (posterior - risk_aversion * covariance @ baseline)

    def loss(allocation):
        gradient_term = curvature @ allocation
        return float(allocation @ (0.5 * gradient_term - slope)), gradient_term - slope

    result = minimize(loss, np.zeros(len(active)), jac=True, method="L-BFGS-B",
                      bounds=[(0.0, gross / sector_count)] * len(active))
    if not result.success:
        raise RuntimeError(f"Mean-variance optimizer failed: {result.message}")
    weights[indices] = baseline + mix @ result.x
    return weights


def signal_weights(market, first, sector_pairs, benchmark_index, model):
    pair_window = model["pair_window"]
    covariance_window = model["covariance_window"]
    if first < max(pair_window, covariance_window):
        raise ValueError("Insufficient price history before the first signal")
    targets = np.full(market.closes.shape, np.nan)
    selected, directions = [], {}
    for day in range(first, len(market.dates)):
        recent = market.returns[day + 1 - pair_window:day + 1]
        if (day - first) % model["selection_interval"] == 0:
            selected = select_pairs(recent, sector_pairs, model)
        active = []
        next_directions = {}
        for pair in selected:
            fit = fit_pair(recent, pair)
            if fit is None:
                continue
            direction = next_direction(fit.score, directions.get(pair, 0), model)
            if direction != 0:
                next_directions[pair] = direction
                active.append((pair, fit, direction))
        directions = next_directions
        risk_sample = market.returns[day + 1 - covariance_window:day + 1]
        targets[day] = allocate_weights(risk_sample, active, benchmark_index, len(sector_pairs), model)
    return targets


def opening_fill(target, positions, prices, cash, friction, minimum_weight):
    current_dollars = positions * prices
    opening_value = cash + current_dollars.sum()
    if opening_value <= 0:
        raise RuntimeError("Portfolio value is nonpositive before opening fills")
    changes = target * opening_value - current_dollars
    small = (target != 0) & (np.abs(changes) < minimum_weight * opening_value)
    changes[small] = 0.0

    sales = np.maximum(-changes, 0.0)
    purchases = np.maximum(changes, 0.0)
    spendable = cash + sales.sum() * (1.0 - friction)
    buy_cost = purchases.sum() * (1.0 + friction)
    if buy_cost > spendable:
        purchases *= spendable / buy_cost
    cash_after = spendable - purchases.sum() * (1.0 + friction)
    if cash_after < -1e-12 * opening_value:
        raise RuntimeError("Insufficient cash after opening fills")
    filled_dollars = purchases - sales
    filled = filled_dollars != 0
    positions_after = positions.copy()
    positions_after[filled] = (current_dollars[filled] + filled_dollars[filled]) / prices[filled]
    return positions_after, max(0.0, cash_after), filled_dollars, opening_value


def simulate(market, first, targets, pair_indices, execution):
    cash, previous_value = 1.0, 1.0
    positions = np.zeros(market.closes.shape[1])
    lag = execution["signal_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Signal lag must be at least one session")
    cost, slippage = execution["cost_bps"], execution["slippage_bps"]
    borrow_rate = execution["short_borrow_annual_bps"] / 10_000
    friction = (cost + slippage) / 10_000
    if min(cost, slippage, borrow_rate) < 0 or friction >= 1:
        raise ValueError("Execution and short borrow costs must be nonnegative, with fills costing less than 100%")
    rows = []
    for day in range(first, len(market.dates)):
        prior_positions = positions
        elapsed_days = (market.dates[day] - market.dates[day - 1]).days
        prior_short = np.maximum(-prior_positions * market.closes[day - 1], 0.0).sum()
        cash -= prior_short * borrow_rate * elapsed_days / 365.0
        if cash < 0:
            raise RuntimeError(f"Borrow fee exhausted cash on {market.dates[day].date()}")
        changes = np.zeros_like(positions)
        turnover = 0.0
        signal_day = day - lag
        if signal_day >= first and np.isfinite(targets[signal_day]).all():
            positions, cash, changes, opening_value = opening_fill(
                targets[signal_day], positions, market.opens[day], cash,
                friction, execution["min_trade_weight"],
            )
            turnover = np.abs(changes).sum() / opening_value

        # Entitlement belongs to the positions carried into the ex-date.
        cash += prior_positions @ market.distributions[day]
        closing_value = cash + positions @ market.closes[day]
        if cash < 0 or closing_value <= 0:
            raise RuntimeError(f"Invalid cash or portfolio value on {market.dates[day].date()}")
        trades = int(np.count_nonzero(changes))
        pair_trades = int(np.count_nonzero(changes[pair_indices]))
        rows.append((closing_value / previous_value - 1.0, turnover, trades, pair_trades))
        previous_value = closing_value
    return pd.DataFrame(rows, index=market.dates[first:],
                        columns=["daily_return", "turnover", "n_trades", "pair_fills"])


def metrics(daily_results, risk_free):
    daily = daily_results["daily_return"]
    wealth = np.r_[1.0, (1.0 + daily).cumprod().to_numpy()]
    excess = daily - risk_free.reindex(daily.index)
    volatility, excess_volatility = daily.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(np.sqrt(SESSIONS_PER_YEAR) * daily.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": (float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_volatility)
                          if excess_volatility > 0 else None),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_json(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}", flush=True)


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    dates = {name: pd.Timestamp(date) for name, date in config["dates"].items()}
    if not dates["download_start"] < dates["sample_start"] < dates["is_end"] < dates["sample_end"]:
        raise ValueError("Expected download start, sample start, IS end and sample end in order")

    sectors = list(config["universe"].values())
    benchmark = config["benchmark"]
    stocks = [symbol for sector in sectors for symbol in sector]
    symbols = (benchmark, *stocks, config["risk_free_proxy"])
    if len(set(symbols)) != len(symbols) or not sectors or any(len(group) < 2 for group in sectors):
        raise ValueError("Each sector needs distinct symbols, separate from both benchmarks")
    sector_pairs = [list(combinations((symbols.index(symbol) for symbol in group), 2)) for group in sectors]
    pair_indices = list(range(1, len(stocks) + 1))
    benchmark_index = symbols.index(benchmark)

    model, execution = config["model"], config["execution"]
    if not 0 < model["gross_budget"] < 1:
        raise ValueError("Gross exposure budget must leave a cash buffer")
    raw, fetched_at = load_raw_bars(symbols, dates["download_start"], dates["sample_end"])
    market = prepare_market(raw, symbols, dates["download_start"], dates["sample_end"])
    first = market.dates.searchsorted(dates["sample_start"])
    is_market = market.through(dates["is_end"])
    if first + 1 >= len(is_market.dates) or len(is_market.dates) >= len(market.dates):
        raise ValueError("Both periods must contain backtest sessions")

    risk_free = pd.Series(market.returns[:, -1], index=market.dates)
    is_risk_free = risk_free.loc[is_market.dates]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    is_targets = signal_weights(is_market, first, sector_pairs, benchmark_index, model)
    is_results = simulate(is_market, first, is_targets, pair_indices, execution)
    trials = 1
    print("ROBUSTNESS (IS only, official parameters fixed)", flush=True)
    print_json("IS official parameters", metrics(is_results, is_risk_free))
    for case in config["robustness"]:
        case_model = model | case.get("model", {})
        case_execution = execution | case.get("execution", {})
        targets = (signal_weights(is_market, first, sector_pairs, benchmark_index, case_model)
                   if case_model != model else is_targets)
        checks = simulate(is_market, first, targets, pair_indices, case_execution)
        print_json(case["name"], metrics(checks, is_risk_free))
        trials += 1

    targets = signal_weights(market, first, sector_pairs, benchmark_index, model)
    np.testing.assert_array_equal(is_targets, targets[:len(is_market.dates)])
    official = simulate(market, first, targets, pair_indices, execution)
    pd.testing.assert_frame_equal(is_results, official.loc[is_results.index], check_exact=True)
    print("LOOK_AHEAD_PREFIX_CHECK: identical IS weights and fills with OOS removed", flush=True)
    print(f"PARAM_COMBOS_TRIED: {trials}", flush=True)

    passive_targets = np.full_like(targets, np.nan)
    reinvestment_signal = market.distributions[:, benchmark_index] > 0
    reinvestment_signal[first] = True
    passive_targets[reinvestment_signal] = 0.0
    passive_targets[reinvestment_signal, benchmark_index] = 1.0
    passive = simulate(market, first, passive_targets, pair_indices, execution)
    in_sample = official.index <= dates["is_end"]
    periods = {"is": official.loc[in_sample], "oos": official.loc[~in_sample], "full": official}
    pair_fills = {name: int(period["pair_fills"].sum()) for name, period in periods.items()}
    if min(pair_fills.values()) == 0:
        raise RuntimeError("The official strategy must generate genuine pair fills in both periods")
    print_json("PAIR_LEG_FILLS", pair_fills)
    results = {
        "strategy": config["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        **{name: metrics(period, risk_free) for name, period in periods.items()},
        "benchmark": {"name": benchmark, **metrics(passive, risk_free)},
    }
    for name in periods:
        print_json(name, results[name])
        print_json(f"{benchmark} {name}", metrics(passive.loc[periods[name].index], risk_free))
    print_json("RESULTS_JSON", results)


if __name__ == "__main__":
    main()

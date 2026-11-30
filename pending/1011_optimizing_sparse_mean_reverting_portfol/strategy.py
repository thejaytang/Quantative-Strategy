"""Sparse mean-reverting US equity baskets with delayed open execution.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), adjusted daily bars.
https://help.yahoo.com/kb/SLN28256.html
Paper: Optimizing Sparse Mean-Reverting Portfolio, Sung Min Yoon (2024).
https://arxiv.org/abs/2406.17155
https://arxiv.org/html/2406.17155v1
arXiv non-exclusive distribution license 1.0:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Method references, independently implemented:
ArbitrageLab (BSD-3-Clause):
https://github.com/hudson-and-thames/arbitragelab/blob/master/arbitragelab/cointegration_approach/sparse_mr_portfolio.py
https://hudson-and-thames-arbitragelab.readthedocs-hosted.com/en/latest/cointegration_approach/sparse_mr_portfolio.html
https://pypi.org/project/arbitragelab/
https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt
Maurits Brinkman's quant-stuff (MIT):
https://github.com/MauritsBrinkman/quant-stuff/blob/main/greedy_search.py
https://github.com/MauritsBrinkman/quant-stuff/blob/main/LICENSE
"""

import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import helmert


PRICE_ADJUSTMENT = "yfinance auto_adjust=True, split- and dividend-adjusted open and close"


# --- DATA FETCH (network) ---
def load_raw_prices(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbol_key = hashlib.sha256(",".join(sorted(symbols)).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_adjusted_{start.date()}_{end.date()}_{symbol_key}.csv"

    if not cache_path.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            raw = yf.download(
                symbols,
                start=str(start.date()),
                end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d",
                auto_adjust=True,
                ignore_tz=True,
                multi_level_index=True,
                repair=False,
                progress=False,
                threads=4,
                timeout=15,
            )

        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no history for the configured dates.")
        price_columns = [(field, symbol) for field in ("Open", "Close") for symbol in symbols]
        if not set(price_columns).issubset(raw.columns):
            raise RuntimeError("Yahoo Finance omitted requested open or close columns.")
        required = raw.loc[:, price_columns]
        missing = required.columns[required.isna().any()].tolist()
        if missing or raw.index[0] > start + pd.Timedelta(days=7) or raw.index[-1] < end - pd.Timedelta(days=7):
            raise RuntimeError(f"Incomplete Yahoo history for the requested snapshot. Missing bars: {missing}")

        fetched_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        raw_csv = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            try:
                temp_file.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                temp_file.write(raw_csv)
                temp_file.close()
                temp_path.replace(cache_path)
            finally:
                temp_path.unlink(missing_ok=True)

    with cache_path.open(encoding="utf-8", newline="") as snapshot:
        marker = snapshot.readline().strip()
        if not marker.startswith("# fetched_at="):
            raise ValueError(f"Missing snapshot timestamp in {cache_path}")
        fetched_at = datetime.fromisoformat(marker.removeprefix("# fetched_at="))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Snapshot timestamp has no timezone in {cache_path}")
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at.isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class ModelSettings:
    lookback: int
    basket_size: int
    min_spread_std: float
    min_half_life_sessions: float
    max_half_life_sessions: float
    covariance_ridge_fraction: float
    entry_z: float
    max_position_sessions: int
    gross_weight: float


@dataclass(frozen=True)
class Costs:
    transaction_bps: float
    slippage_bps: float
    annual_short_borrow_bps: float

    @property
    def execution_rate(self):
        return (self.transaction_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class Basket:
    weights: np.ndarray
    anchor: np.ndarray
    mean: float
    std: float

    def score(self, log_close):
        return float(((log_close - self.anchor) @ self.weights - self.mean) / self.std)


@dataclass(frozen=True)
class Target:
    fill_session: int
    basket: Basket | None
    direction: int


def read_bars(raw, symbols, start, end):
    columns = [(field, symbol) for field in ("Open", "Close") for symbol in symbols]
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Expected an ordered daily price index with unique sessions.")
    bars = raw.loc[start:end, columns]
    values = bars.to_numpy(dtype=float)
    if bars.empty or not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Expected finite positive open and close prices for all symbols on every bar.")
    tolerance = pd.Timedelta(days=7)
    if bars.index[0] - start > tolerance or end - bars.index[-1] > tolerance:
        raise ValueError("The price snapshot does not cover the configured sample boundaries.")
    return bars


def support_bases(n_assets, basket_size):
    supports = np.array(list(combinations(range(n_assets), basket_size)))
    bases = np.zeros((len(supports), n_assets, basket_size - 1))
    bases[np.arange(len(supports))[:, None], supports] = helmert(basket_size).T
    return bases


def fit_basket(log_history, bases, settings):
    # Rebasing is invariant to later per-symbol multiplicative price adjustments.
    anchor = log_history[-1]
    levels = log_history - anchor
    means = levels.mean(axis=0)
    centered = levels - means
    n = len(levels)
    covariance = centered.T @ centered / (n - 1)
    cross = centered[1:].T @ centered[:-1] / (n - 2)
    ridge = settings.covariance_ridge_fraction * np.diag(covariance).mean()
    regularized = covariance + ridge * np.eye(len(means))
    forecast_covariance = cross @ np.linalg.solve(regularized, cross.T)

    # Each basis spans the dollar-neutral directions on one fixed-size support.
    transpose = bases.swapaxes(-1, -2)
    projected_covariance = transpose @ regularized @ bases
    variances, vectors = np.linalg.eigh(projected_covariance)
    whitening = vectors / np.sqrt(variances[:, None, :])
    forecast = transpose @ forecast_covariance @ bases
    whitened_forecast = whitening.swapaxes(-1, -2) @ forecast @ whitening
    predictability, directions = np.linalg.eigh(whitened_forecast)
    weights = (bases @ whitening @ directions[..., :1])[..., 0]
    weights /= np.abs(weights).sum(axis=1, keepdims=True)

    spread_variance = np.sum((weights @ covariance) * weights, axis=1)
    lagged = levels[:-1] - levels[:-1].mean(axis=0)
    current = levels[1:] - levels[1:].mean(axis=0)
    numerator = np.sum((weights @ (lagged.T @ current)) * weights, axis=1)
    denominator = np.sum((weights @ (lagged.T @ lagged)) * weights, axis=1)
    phi = np.divide(numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0)
    min_phi = 0.5 ** (1 / settings.min_half_life_sessions)
    max_phi = 0.5 ** (1 / settings.max_half_life_sessions)
    eligible = (spread_variance >= settings.min_spread_std**2) & (phi >= min_phi) & (phi <= max_phi)
    if not eligible.any():
        return None

    selected = int(np.argmin(np.where(eligible, predictability[:, 0], np.inf)))
    weights = weights[selected]
    if weights[np.argmax(np.abs(weights))] < 0:
        weights = -weights
    return Basket(weights, anchor, float(means @ weights), float(np.sqrt(spread_variance[selected])))


def short_value(marked_positions):
    return float(-np.minimum(marked_positions, 0).sum())


def trade_at_open(positions, cash, open_prices, target_weights, execution_rate):
    marked_positions = positions * open_prices
    opening_value = cash + marked_positions.sum()
    if opening_value <= 0:
        raise ValueError("The simulated portfolio lost its equity before an opening fill.")

    desired_dollars = opening_value * target_weights
    changes = desired_dollars - marked_positions
    traded_dollars = float(np.abs(changes).sum())
    new_cash = opening_value - desired_dollars.sum() - execution_rate * traded_dollars
    if new_cash + opening_value * 1e-12 < 2 * short_value(desired_dollars):
        raise ValueError("The opening fill cannot be financed from cash and short collateral.")
    count = int(np.count_nonzero(np.abs(changes) > opening_value * 1e-12))
    return desired_dollars / open_prices, max(0.0, float(new_cash)), traded_dollars / opening_value, count


def simulate(bars, universe, settings, costs, lag, first):
    opens = bars["Open"][universe].to_numpy()
    closes = bars["Close"][universe].to_numpy()
    log_closes = np.log(closes)
    dates = bars.index
    bases = support_bases(len(universe), settings.basket_size)
    flat = np.zeros(len(universe))
    positions = flat.copy()
    cash = previous_value = 1.0
    basket = pending = active = None
    entry_session = first
    daily_results = []
    annual_borrow = costs.annual_short_borrow_bps / 10_000
    execution_rate = costs.execution_rate

    for session in range(first, len(dates)):
        date, prior_date = dates[session], dates[session - 1]
        opening_prices = opens[session]
        cash -= short_value(positions * closes[session - 1]) * annual_borrow * (date - prior_date).days / 365

        turnover, trade_count = 0.0, 0
        if cash < 2 * short_value(positions * opening_prices):
            positions, cash, turnover, trade_count = trade_at_open(
                positions, cash, opening_prices, flat, execution_rate
            )
            pending = active = None
        elif pending is not None and session == pending.fill_session:
            weights = flat if pending.basket is None else pending.basket.weights * (pending.direction * settings.gross_weight)
            positions, cash, turnover, trade_count = trade_at_open(
                positions, cash, opening_prices, weights, execution_rate
            )
            active = pending if pending.basket is not None else None
            entry_session = session
            pending = None

        closing_value = cash + positions @ closes[session]
        if cash < 0 or not np.isfinite(closing_value) or closing_value <= 0:
            raise ValueError(f"Invalid simulated cash or equity on {date.date()}.")
        daily_results.append((closing_value / previous_value - 1, turnover, trade_count))
        previous_value = closing_value

        if session == first or date.month != prior_date.month:
            basket = fit_basket(log_closes[session - settings.lookback:session], bases, settings)
        if pending is not None:
            continue
        if active is not None:
            reverted = active.direction * active.basket.score(log_closes[session]) >= 0
            if reverted or session - entry_session + 1 >= settings.max_position_sessions:
                pending = Target(session + lag, None, 0)
        elif basket is not None:
            score = basket.score(log_closes[session])
            if abs(score) >= settings.entry_z:
                direction = -1 if score > 0 else 1
                pending = Target(session + lag, basket, direction)

    return pd.DataFrame(daily_results, index=dates[first:], columns=["return", "turnover", "n_trades"])


def benchmark_path(bars, ticker, costs):
    open_price = float(bars["Open"][ticker].iloc[0])
    opening_weight = 1 / (1 + costs.execution_rate)
    positions, cash, turnover, trades = trade_at_open(
        np.zeros(1), 1.0, np.array([open_price]), np.array([opening_weight]), costs.execution_rate
    )
    values = cash + positions[0] * bars["Close"][ticker]
    daily_returns = values.pct_change()
    daily_returns.iloc[0] = values.iloc[0] - 1
    daily_results = pd.DataFrame({"return": daily_returns, "turnover": 0.0, "n_trades": 0})
    daily_results.iloc[0, 1:] = turnover, trades
    return daily_results


def cash_proxy_returns(bars, ticker):
    closes = bars["Close"][ticker]
    returns = closes.pct_change()
    returns.iloc[0] = closes.iloc[0] / bars["Open"][ticker].iloc[0] - 1
    return returns


def metrics(daily_results, risk_free, annual_sessions):
    daily_returns = daily_results["return"].to_numpy()
    if not len(daily_returns):
        raise ValueError("The requested metrics period is empty.")
    excess = daily_returns - risk_free.loc[daily_results.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1 + daily_returns)]
    annual_scale = np.sqrt(annual_sessions)

    def sharpe(series):
        stdev = series.std(ddof=1) if len(series) > 1 else 0.0
        return float(annual_scale * series.mean() / stdev) if stdev > 0 else None

    return {
        "cagr": float(values[-1] ** (annual_sessions / len(daily_returns)) - 1),
        "ann_vol": float(daily_returns.std(ddof=1) * annual_scale) if len(daily_returns) > 1 else 0.0,
        "sharpe": sharpe(daily_returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_settings(universe, settings, costs, lag, annual_sessions):
    if not 2 <= settings.basket_size <= len(universe) or settings.lookback <= len(universe) + 1:
        raise ValueError("Basket size or lookback is incompatible with the universe.")
    if not 0 < settings.min_half_life_sessions <= settings.max_half_life_sessions:
        raise ValueError("Use positive ordered half-life bounds.")
    if min(settings.entry_z, settings.min_spread_std, settings.covariance_ridge_fraction) <= 0:
        raise ValueError("Entry, variance and ridge settings must be positive.")
    if min(lag, annual_sessions, settings.max_position_sessions) < 1:
        raise ValueError("Execution lag, annual sessions and maximum position length must be positive.")
    if min(costs.transaction_bps, costs.slippage_bps, costs.annual_short_borrow_bps) < 0:
        raise ValueError("Cost rates must be nonnegative.")
    if not 0 < settings.gross_weight * (1 + costs.execution_rate) < 1:
        raise ValueError("Gross weight must leave cash for execution costs and short collateral.")


def variants(robustness, settings, costs):
    for size in robustness["basket_sizes"]:
        yield f"basket_size={size}", replace(settings, basket_size=size), costs
    for z in robustness["entry_z_values"]:
        yield f"entry_z={z}", replace(settings, entry_z=z), costs
    multiplier = robustness["friction_multiplier"]
    stressed_costs = replace(
        costs,
        transaction_bps=costs.transaction_bps * multiplier,
        slippage_bps=costs.slippage_bps * multiplier,
    )
    yield f"commission_and_slippage_x{multiplier}", settings, stressed_costs


def main():
    with Path("config.yaml").open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    universe = config["universe"]
    benchmark, risk_free_ticker = config["benchmark"], config["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free_ticker]
    if len(symbols) != len(set(symbols)):
        raise ValueError("The stocks, benchmark and cash proxy must be distinct symbols.")
    settings = ModelSettings(**config["model"])
    costs = Costs(**config["costs"])
    lag, annual_sessions = config["execution_lag_sessions"], config["trading_days_per_year"]
    data_start, is_start, oos_start, end = (pd.Timestamp(config[key]) for key in ("data_start", "is_start", "oos_start", "end"))
    if not data_start < is_start < oos_start <= end:
        raise ValueError("Expected ordered, non-overlapping evaluation dates and earlier warm-up data.")
    trials = list(variants(config["robustness"], settings, costs))
    validate_settings(universe, settings, costs, lag, annual_sessions)
    for _, trial_settings, trial_costs in trials:
        validate_settings(universe, trial_settings, trial_costs, lag, annual_sessions)

    raw, fetched_at = load_raw_prices(symbols, data_start, end)
    bars = read_bars(raw, symbols, data_start, end)
    first = bars.index.searchsorted(is_start)
    split = bars.index.searchsorted(oos_start)
    if first < max([settings.lookback, *(trial.lookback for _, trial, _ in trials)]):
        raise ValueError("Insufficient warm-up history before the first evaluation session.")
    if not first < split < len(bars):
        raise ValueError("Both IS and OOS must contain trading sessions.")
    evaluated_bars = bars.iloc[first:]
    in_sample_bars = bars.iloc[:split]
    in_sample_risk_free = cash_proxy_returns(in_sample_bars.iloc[first:], risk_free_ticker)
    is_first, is_last = in_sample_bars.index[first], in_sample_bars.index[-1]
    data_range = f"{evaluated_bars.index[0].date()} to {evaluated_bars.index[-1].date()}"
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"PRICE_DATA_RANGE: {bars.index[0].date()} to {bars.index[-1].date()}")
    print(f"ROBUSTNESS (IS only, {is_first.date()} to {is_last.date()})")
    for label, trial_settings, trial_costs in trials:
        trial_path = simulate(in_sample_bars, universe, trial_settings, trial_costs, lag, first)
        trial_metrics = metrics(trial_path, in_sample_risk_free, annual_sessions)
        print(f"  {label} {json.dumps(trial_metrics, allow_nan=False)}")

    official = simulate(bars, universe, settings, costs, lag, first)
    comparison = benchmark_path(evaluated_bars, benchmark, costs)
    risk_free = cash_proxy_returns(evaluated_bars, risk_free_ticker)

    def period_metrics(path):
        return {
            "is": metrics(path.loc[path.index < oos_start], risk_free, annual_sessions),
            "oos": metrics(path.loc[path.index >= oos_start], risk_free, annual_sessions),
            "full": metrics(path, risk_free, annual_sessions),
        }

    primary_metrics = period_metrics(official)
    if primary_metrics["full"]["n_trades"] == 0:
        raise RuntimeError("The configured strategy produced zero fills.")
    benchmark_metrics = period_metrics(comparison)
    results = {
        "strategy": config["strategy"],
        "data_range": data_range,
        **primary_metrics,
        "benchmark": {"ticker": benchmark, **benchmark_metrics},
    }
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    print(f"Evaluation {data_range} | OOS starts {oos_start.date()} | Excess Sharpe vs {risk_free_ticker}")
    for label, summaries in (("Strategy", primary_metrics), (benchmark, benchmark_metrics)):
        for period, summary in summaries.items():
            print(f"{label} {period.upper()} {json.dumps(summary, allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

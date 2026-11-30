"""Rolling global minimum-variance spanning on US-listed equity ETFs.

Paper: High-Dimensional Mean-Variance Spanning Tests, David Ardia,
Sébastien Laurent, Rosnel Sessinou (2024), CC BY-NC-ND 4.0.
https://arxiv.org/abs/2403.17127
References consulted for comparison. The implementation is independent.
spantest (GPL-3): https://github.com/ArdiaD/spantest
https://raw.githubusercontent.com/ArdiaD/spantest/master/R/span_as.R
https://ardiad.r-universe.dev/spantest/doc/manual.html
EAP (MIT): https://github.com/whyecofiliter/EAP
https://raw.githubusercontent.com/whyecofiliter/EAP/main/portfolio_analysis.py
https://pypi.org/project/EAP/1.1.9/
Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
Price field definitions: https://finance.yahoo.com/quote/SPY/history/
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import cauchy, t as student_t
import yaml


ANNUAL_SESSIONS = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized Open/Close (auto_adjust=False), "
    "ex-date distributions in signal/BIL returns and delayed strategy cash"
)


# --- DATA FETCH (network) ---
def download_history(symbol, start, stop):
    import yfinance as yf

    return yf.Ticker(symbol).history(
        start=start, end=stop, interval="1d", auto_adjust=False, actions=True,
        repair=False, keepna=True, timeout=12, raise_errors=True,
    )


def fetch_raw_tables(symbols, start, stop):
    """Return the original yfinance tables and the latest UTC cache timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {symbol: cache_dir / f"{symbol}_{start}_{stop}.csv" for symbol in symbols}
    missing = [symbol for symbol, path in paths.items() if not path.exists()]
    if missing:
        import yfinance as yf

        # Keep the client's transient timezone/cookie cache inside the data directory.
        with TemporaryDirectory(dir=cache_dir) as client_cache:
            yf.set_tz_cache_location(client_cache)
            for symbol in missing:
                raw = download_history(symbol, start, stop)
                if raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no rows for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # Yahoo sends JSON to yfinance. Preserve the returned table as CSV
                # before any filtering, rescaling or field selection.
                csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as snapshot:
                    snapshot.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                    snapshot.write(csv_bytes)
                Path(snapshot.name).replace(paths[symbol])

    tables = {}
    timestamps = []
    for symbol, path in paths.items():
        with path.open(encoding="utf-8", newline="") as snapshot:
            header = snapshot.readline().rstrip("\n")
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path.name}")
            timestamps.append(datetime.fromisoformat(header.split("=", 1)[1]))
            tables[symbol] = pd.read_csv(snapshot, index_col=0)
    return tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    block_exponent: float
    multipliers: int
    seed: int
    significance: float
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    distribution_delay_days: int

    @property
    def blocks(self):
        return int(self.lookback_sessions ** self.block_exponent + 1e-12)

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def __post_init__(self):
        if not 0 < self.block_exponent < 1 or not 2 <= self.blocks <= self.lookback_sessions // 2:
            raise ValueError("The lookback must support at least two batches of at least two rows")
        if not 0 < self.significance < 1 or self.multipliers < 0 or self.seed < 0:
            raise ValueError("Invalid spanning-test parameters")
        if self.signal_lag_sessions < 1 or self.distribution_delay_days < 1:
            raise ValueError("Signal lag and distribution delay must be positive")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Invalid execution friction")


@dataclass(frozen=True)
class MarketData:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    risk_free: np.ndarray

    def through(self, last_date):
        stop = self.dates.searchsorted(last_date, side="right")
        return MarketData(
            self.dates[:stop], self.opens[:stop], self.closes[:stop],
            self.distributions[:stop], self.returns[:stop], self.risk_free[:stop],
        )


def prepare_market(tables, symbols, risk_free_symbol):
    opens, closes, distributions = [], [], []
    dates = None
    for symbol in [*symbols, risk_free_symbol]:
        raw = tables[symbol]
        local_dates = (
            pd.to_datetime(raw.index, utc=True).tz_convert("America/New_York")
            .tz_localize(None).normalize()
        )
        if local_dates.has_duplicates or not local_dates.is_monotonic_increasing:
            raise ValueError(f"Unexpected session index for {symbol}")
        if dates is None:
            dates = local_dates
        if not local_dates.equals(dates):
            raise ValueError(f"Session dates for {symbol} differ from {symbols[0]}")

        open_values = raw["Open"].to_numpy(dtype=float)
        close_values = raw["Close"].to_numpy(dtype=float)
        gains = raw["Capital Gains"] if "Capital Gains" in raw else 0.0
        distribution = (raw["Dividends"] + gains).to_numpy(dtype=float)
        if (not np.isfinite([open_values, close_values, distribution]).all()
                or min(open_values.min(), close_values.min()) <= 0 or distribution.min() < 0):
            raise ValueError(f"Missing or invalid prices or distributions for {symbol}")
        opens.append(open_values)
        closes.append(close_values)
        distributions.append(distribution)

    all_closes = np.column_stack(closes)
    all_distributions = np.column_stack(distributions)
    # Yahoo Open, Close and cash distributions use the same split-normalized unit.
    returns = np.full_like(all_closes, np.nan)
    returns[1:] = (all_closes[1:] + all_distributions[1:]) / all_closes[:-1] - 1
    return MarketData(
        dates, np.column_stack(opens[:-1]), all_closes[:, :-1],
        all_distributions[:, :-1], returns[:, :-1], returns[:, -1],
    )


def regression_residuals(y, predictors):
    """OLS with intercept, for either a vector or a matrix of responses."""
    design = np.column_stack((np.ones(len(y)), predictors))
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Rank-deficient regression in the spanning test")
    return y - design @ coefficients


def variance_spanning_pvalue(window, signal_date, params):
    """The BCS delta test in Ardia, Laurent and Sessinou (2024), Sections 2.2–2.4."""
    batch_size = len(window) // params.blocks
    window = window[-params.blocks * batch_size:]
    domestic = window[:, 0]
    spreads = window[:, 1:] - domestic[:, None]
    spread_residuals = regression_residuals(spreads, domestic)
    domestic_residuals = np.column_stack([
        regression_residuals(domestic, spread) for spread in spreads.T
    ])
    moments = spread_residuals * domestic_residuals
    if params.multipliers:
        rng = np.random.default_rng(np.random.SeedSequence([params.seed, signal_date.toordinal()]))
        multipliers = rng.normal(1, 1, (params.multipliers, len(window))).prod(axis=0)
        moments *= multipliers[:, None]

    batches = moments.reshape(params.blocks, batch_size, -1).mean(axis=1)
    means = batches.mean(axis=0)
    std = batches.std(axis=0, ddof=1)
    statistic = np.divide(np.sqrt(params.blocks) * means, std, out=np.zeros_like(means), where=std > 0)
    statistic[(std == 0) & (means != 0)] = np.inf
    component_pvalues = 2 * student_t.sf(np.abs(statistic), df=params.blocks - 1)
    # Keep the Cauchy quantile finite at the endpoints of floating-point p-values.
    component_pvalues = np.clip(component_pvalues, 1e-15, 1 - 1e-15)
    return float(cauchy.sf(cauchy.isf(component_pvalues).mean()))


def min_variance_weights(window):
    """Fully invested minimum-variance allocation on the long-only simplex."""
    covariance = np.cov(window, rowvar=False)
    covariance /= covariance.diagonal().mean()
    n_assets = covariance.shape[0]
    result = minimize(
        lambda w: 0.5 * w @ covariance @ w,
        x0=np.full(n_assets, 1.0 / n_assets),
        jac=lambda w: covariance @ w,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n_assets,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success:
        raise RuntimeError(f"Minimum-variance solver failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    weights[weights < 1e-10] = 0.0
    return weights / weights.sum()


def monthly_targets(market, start_index, params):
    domestic_weights = np.zeros(market.opens.shape[1])
    domestic_weights[0] = 1.0
    targets, pvalues = {}, {}
    months = market.dates.to_period("M")
    month_end_indices = np.flatnonzero(months[:-1] != months[1:])
    for signal_index in month_end_indices:
        fill_index = signal_index + params.signal_lag_sessions
        window_start = signal_index + 1 - params.lookback_sessions
        if not start_index <= fill_index < len(market.dates) or window_start < 1:
            continue
        # Only returns whose close is on or before signal_index enter either fit.
        window = market.returns[window_start:signal_index + 1]
        pvalue = variance_spanning_pvalue(window, market.dates[signal_index], params)
        pvalues[fill_index] = pvalue
        targets[fill_index] = (
            min_variance_weights(window) if pvalue < params.significance else domestic_weights
        )
    targets.setdefault(start_index, domestic_weights)
    return targets, pvalues, domestic_weights


def fill_at_open(positions, cash, opening_prices, target, friction, receivable):
    position_values = positions * opening_prices
    spendable_value = cash + position_values.sum()
    total_opening_value = spendable_value + receivable
    desired_change = target * spendable_value - position_values
    desired_change[np.abs(desired_change) < 1e-10 * spendable_value] = 0.0

    sells = np.maximum(-desired_change, 0.0)
    buys = np.maximum(desired_change, 0.0)
    cash += sells.sum() * (1 - friction)
    if buys.sum() > 0:
        buys *= min(1.0, cash / ((1 + friction) * buys.sum()))
    cash -= buys.sum() * (1 + friction)
    if cash < -1e-12 * spendable_value:
        raise RuntimeError("Open fills exceed available cash")

    # Clip only numerical round-off. No sale can exceed the existing units.
    positions = np.maximum((position_values + (buys - sells)) / opening_prices, 0.0)
    turnover = float((buys + sells).sum() / total_opening_value)
    traded = (buys + sells) > 0
    return positions, max(cash, 0.0), turnover, traded


def backtest(market, start_index, targets, params):
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    pending_distributions = deque()
    delay = pd.Timedelta(days=params.distribution_delay_days)
    receivable = 0.0
    rows = []
    for i in range(start_index, len(market.dates)):
        date = market.dates[i]
        while pending_distributions and pending_distributions[0][0] <= date:
            _, amount = pending_distributions.popleft()
            cash += amount
            receivable -= amount
        prior_positions = positions

        turnover = 0.0
        fills = foreign_fills = 0
        if i in targets:
            positions, cash, turnover, traded = fill_at_open(
                positions, cash, market.opens[i], targets[i], params.friction, receivable,
            )
            fills = np.count_nonzero(traded)
            foreign_fills = np.count_nonzero(traded[1:])

        # Ex-date entitlement belongs to positions carried through the prior close.
        cash_distribution = prior_positions @ market.distributions[i]
        if cash_distribution:
            pending_distributions.append((date + delay, cash_distribution))
            receivable += cash_distribution
        value = positions @ market.closes[i] + cash + receivable
        rows.append((value / previous_value - 1, turnover, fills, foreign_fills, cash))
        previous_value = value

    return pd.DataFrame(
        rows, index=market.dates[start_index:],
        columns=["return", "turnover", "fills", "foreign_fills", "cash"],
    )


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.reindex(returns.index)
    value = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(ANNUAL_SESSIONS)
    return {
        "cagr": float(value[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1),
        "ann_vol": float(vol * annualizer),
        "sharpe": float(returns.mean() / vol * annualizer) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * ANNUAL_SESSIONS),
        "n_trades": int(daily_results["fills"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results[in_sample], risk_free),
        "oos": metrics(daily_results[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def run(config):
    universe = config["universe"]
    symbols = [universe["domestic"], *universe["international"]]
    risk_free_symbol = universe["risk_free_proxy"]
    download_symbols = [*symbols, risk_free_symbol]
    if len(symbols) < 2 or len(set(download_symbols)) != len(download_symbols):
        raise ValueError("Use distinct domestic, international and risk-free symbols")
    if not all(symbol.isascii() and symbol.isalpha() and symbol.isupper() for symbol in download_symbols):
        raise ValueError("Use uppercase US ETF symbols")

    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    start, is_end, end = dates["backtest_start"], dates["is_end"], dates["end"]
    if not dates["download_start"] < start <= is_end < end:
        raise ValueError("Date order must be download_start < backtest_start <= is_end < end")
    params = Parameters(**config["model"], **config["execution"])
    alternatives = []
    for variant in config["robustness"]:
        changes = {key: value for key, value in variant.items() if key != "name"}
        alternatives.append((variant["name"], replace(params, **changes)))

    raw_tables, fetched_at = fetch_raw_tables(
        download_symbols, dates["download_start"].date().isoformat(),
        (end + pd.Timedelta(days=1)).date().isoformat(),
    )
    market = prepare_market(raw_tables, symbols, risk_free_symbol).through(end)
    start_index = market.dates.searchsorted(start)
    is_stop = market.dates.searchsorted(is_end, side="right")
    longest_lookback = max([params.lookback_sessions, *(p.lookback_sessions for _, p in alternatives)])
    if start_index < longest_lookback or is_stop - start_index < 2 or len(market.dates) - is_stop < 2:
        raise ValueError("Insufficient warm-up, IS or OOS price history")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    # The robustness runs receive a physically truncated IS price and return panel.
    is_market = market.through(is_end)
    is_risk_free = pd.Series(is_market.risk_free, index=is_market.dates)
    print("ROBUSTNESS (IS only, one change at a time)")
    for name, alternative in alternatives:
        targets, _, _ = monthly_targets(is_market, start_index, alternative)
        daily = backtest(is_market, start_index, targets, alternative)
        print(f"  {name}: {json.dumps(metrics(daily, is_risk_free), allow_nan=False)}")
    targets, pvalues, domestic_weights = monthly_targets(market, start_index, params)
    daily_results = backtest(market, start_index, targets, params)
    benchmark_targets = dict.fromkeys(targets, domestic_weights)
    benchmark_results = backtest(market, start_index, benchmark_targets, params)
    risk_free = pd.Series(market.risk_free, index=market.dates)

    for label, mask in (("IS", daily_results.index <= is_end), ("OOS", daily_results.index > is_end)):
        period = daily_results[mask]
        test_values = [p for i, p in pvalues.items() if market.dates[i] in period.index]
        rejections = sum(p < params.significance for p in test_values)
        foreign_fills = int(period["foreign_fills"].sum())
        print(f"{label} spanning tests: {len(test_values)}, rejections: {rejections}, "
              f"international asset fills: {foreign_fills}")

    strategy_metrics = period_metrics(daily_results, risk_free, is_end)
    benchmark_metrics = period_metrics(benchmark_results, risk_free, is_end)
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    print(f"IS: {json.dumps(strategy_metrics['is'], allow_nan=False)}")
    print(f"OOS: {json.dumps(strategy_metrics['oos'], allow_nan=False)}")
    print(f"FULL: {json.dumps(strategy_metrics['full'], allow_nan=False)}")
    benchmark = {"symbol": symbols[0], **benchmark_metrics["full"]}
    print(f"BENCHMARK {symbols[0]}: {json.dumps(benchmark_metrics, allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": [date.date().isoformat() for date in daily_results.index[[0, -1]]],
        **strategy_metrics,
        "benchmark": benchmark,
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    with Path("config.yaml").open(encoding="utf-8") as file:
        run(yaml.safe_load(file))

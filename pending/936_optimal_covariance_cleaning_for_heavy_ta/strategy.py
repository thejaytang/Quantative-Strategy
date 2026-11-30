"""Monthly minimum-variance allocation with Student-t scatter and spectral cleaning.

Data source: Yahoo Finance via yfinance (https://finance.yahoo.com/).
Paper: Christian Bongiorno and Marco Berritta (2023),
Optimal Covariance Cleaning for Heavy-Tailed Distributions: Insights from Information Theory.
https://arxiv.org/abs/2304.14098 (arXiv non-exclusive distribution license).
Author reference: https://gitlab-research.centralesupelec.fr/2019bongiornc/kl-studentst
(no license located; public documentation only).
Cleaning references: https://github.com/GGiecold/pyRMT and https://pypi.org/project/pyRMT/
(MIT); https://github.com/jeandelhaye/rmt-covariance-cleaning (no license located).
Student-t likelihood reference: https://doi.org/10.1080/01621459.1989.10478852
(JASA copyright). The implementation uses the published methods and includes no copied code.
"""

import hashlib
import json
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

TRADING_DAYS = 252


# --- DATA FETCH (network) ---
def fetch_raw_table(tickers, start, end):
    """Return the untouched yfinance table and the snapshot time."""
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = f"yahoo-daily-actions-v1|{start}|{end}|{','.join(sorted(tickers))}"
    cache_name = hashlib.sha256(cache_key.encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{cache_name}.csv"
    if snapshot.exists():
        with snapshot.open("rb") as source:
            prefix, fetched_at = source.readline().decode("utf-8").strip().split("=", 1)
            if prefix != "# fetched_at":
                raise ValueError(f"Missing fetch timestamp in {snapshot}")
            raw = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
        return raw, fetched_at

    yf.set_tz_cache_location(str(cache_dir / "yfinance"))
    raw = yf.download(
        list(tickers), start=start, end=end, interval="1d", group_by="column",
        auto_adjust=False, actions=True, repair=False, keepna=True, ignore_tz=True,
        threads=6, progress=False, timeout=12,
    )
    if raw is None or raw.empty or "Open" not in raw.columns.get_level_values(0):
        raise RuntimeError("Yahoo Finance returned no daily prices")
    opens = raw["Open"].reindex(columns=tickers)
    missing = opens.columns[opens.isna().all()].tolist()
    if missing:
        raise RuntimeError(f"Yahoo Finance returned no opening prices for {missing}")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
        temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
        temporary.write(payload)
    Path(temporary.name).replace(snapshot)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Specification:
    estimator: str
    lookback_sessions: int
    degrees_of_freedom: float
    commission_bps: float
    slippage_bps: float

    def check(self, asset_count):
        if self.estimator not in {"student_t_mp", "sample"}:
            raise ValueError(f"Unknown estimator {self.estimator}")
        if self.lookback_sessions <= asset_count + 1 or self.degrees_of_freedom <= 2:
            raise ValueError("The estimation window must exceed dimension and df must exceed two")
        if (min(self.commission_bps, self.slippage_bps) < 0
                or self.commission_bps + self.slippage_bps >= 10_000):
            raise ValueError("Combined costs must be smaller than the traded amount")


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    risk_free_returns: np.ndarray

    def before(self, cutoff):
        stop = self.dates.searchsorted(cutoff)
        return Market(
            self.dates[:stop], self.opens[:stop], self.closes[:stop],
            self.distributions[:stop], self.returns[:stop], self.risk_free_returns[:stop],
        )


def prepare_market(raw, tickers, risk_free_ticker):
    raw = raw.copy(deep=False)
    raw.index = pd.DatetimeIndex(raw.index, name="Date")
    if raw.index.has_duplicates or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected unique chronological Yahoo Finance session dates")
    symbols = [*tickers, risk_free_ticker]
    opens = raw["Open"].reindex(columns=symbols)
    closes = raw["Close"].reindex(columns=symbols)
    if not (np.isfinite(opens).all().all() and np.isfinite(closes).all().all()
            and (opens > 0).all().all() and (closes > 0).all().all()):
        missing = (opens.isna() | closes.isna()).sum()
        raise ValueError(f"Expected complete, positive daily prices; missing sessions: {missing[missing > 0].to_dict()}")
    distributions = raw["Dividends"].reindex(columns=symbols)
    if not np.isfinite(distributions).all().all():
        raise ValueError("Yahoo Finance dividend actions are missing")
    if "Capital Gains" in raw.columns.get_level_values(0):
        capital_gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0)
        distributions = distributions + capital_gains
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Invalid ex-date distributions")

    returns = (closes + distributions) / closes.shift(1) - 1.0
    return Market(
        closes.index, opens[tickers].to_numpy(), closes[tickers].to_numpy(),
        distributions[tickers].to_numpy(), returns[tickers].to_numpy(),
        returns[risk_free_ticker].to_numpy(),
    )


def student_t_covariance(returns, degrees_of_freedom):
    """Fit a fixed-df multivariate t location and scatter by EM."""
    n_days, n_assets = returns.shape
    location = returns.mean(axis=0)
    centered = returns - location
    scatter = centered.T @ centered / n_days
    ridge = np.eye(n_assets) * (np.trace(scatter) / n_assets) * 1e-8
    scatter += ridge
    for _ in range(150):
        whitened = solve_triangular(cholesky(scatter, lower=True), centered.T, lower=True)
        radius_squared = np.sum(whitened**2, axis=0)
        precision = (degrees_of_freedom + n_assets) / (degrees_of_freedom + radius_squared)
        new_location = np.average(returns, axis=0, weights=precision)
        new_centered = returns - new_location
        new_scatter = (new_centered.T * precision) @ new_centered / n_days + ridge
        scatter_change = np.linalg.norm(new_scatter - scatter) / np.linalg.norm(scatter)
        location_change = np.linalg.norm(new_location - location) / np.sqrt(np.trace(scatter))
        location, centered, scatter = new_location, new_centered, new_scatter
        if max(scatter_change, location_change) < 1e-6:
            return scatter * (degrees_of_freedom / (degrees_of_freedom - 2.0))
    raise RuntimeError("Student-t scatter fit did not converge")


def clean_covariance(covariance, n_days):
    """Pool the lower spectrum in correlation space, then restore marginal variances."""
    volatility = np.sqrt(np.diag(covariance))
    scales = np.outer(volatility, volatility)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance / scales)
    upper_edge = (1.0 + np.sqrt(len(eigenvalues) / (n_days - 1))) ** 2
    bulk = eigenvalues <= upper_edge
    eigenvalues[bulk] = eigenvalues[bulk].mean()
    cleaned = (eigenvectors * eigenvalues) @ eigenvectors.T
    cleaned /= np.sqrt(np.outer(cleaned.diagonal(), cleaned.diagonal()))
    return cleaned * scales


def minimum_variance(covariance, max_weight):
    covariance = covariance / np.diag(covariance).mean()
    n_assets = covariance.shape[0]
    ones = np.ones(n_assets)
    solution = minimize(
        lambda weights: 0.5 * weights @ covariance @ weights,
        ones / n_assets,
        jac=lambda weights: covariance @ weights,
        bounds=[(0.0, max_weight)] * n_assets,
        constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1,
                      "jac": lambda weights: ones}],
        method="SLSQP",
        options={"ftol": 1e-11, "maxiter": 250},
    )
    weights = solution.x
    if (not solution.success or abs(weights.sum() - 1) > 1e-8
            or weights.min() < -1e-8 or weights.max() > max_weight + 1e-8):
        raise RuntimeError(f"Minimum-variance solve failed: {solution.message}")
    weights = np.clip(weights, 0.0, max_weight)
    return weights / weights.sum()


def monthly_targets(market, start, lag, specification, max_weight, equal_weight=False):
    dates = market.dates
    n_assets = market.returns.shape[1]
    month_end_indices = np.flatnonzero(dates.month[:-1] != dates.month[1:])
    targets = {}
    for signal_index in month_end_indices:
        fill_index = signal_index + lag
        if fill_index >= len(dates) or dates[fill_index] < start:
            continue
        if equal_weight:
            targets[fill_index] = np.full(n_assets, 1.0 / n_assets)
            continue
        first_return = signal_index + 1 - specification.lookback_sessions
        if first_return < 1:
            raise ValueError(f"Insufficient warm-up for the signal on {dates[signal_index].date()}")
        sample = market.returns[first_return:signal_index + 1]
        if specification.estimator == "sample":
            covariance = np.cov(sample, rowvar=False)
        else:
            covariance = student_t_covariance(sample, specification.degrees_of_freedom)
            covariance = clean_covariance(covariance, len(sample))
        targets[fill_index] = minimum_variance(covariance, max_weight)
    return targets


def rebalance(open_prices, positions, cash, weights, specification):
    current_dollars = positions * open_prices
    open_value = cash + current_dollars.sum()
    commission = specification.commission_bps / 1e4
    slippage = specification.slippage_bps / 1e4
    friction = commission + slippage
    # Solve for the positive capital left after both costs, using open marks only.
    lower, upper = 0.0, open_value
    for _ in range(50):
        middle = (lower + upper) / 2
        dollars_traded = np.abs(middle * weights - current_dollars).sum()
        if middle + friction * dollars_traded <= open_value:
            lower = middle
        else:
            upper = middle
    target_dollars = lower * (1.0 - 1e-13) * weights
    changes = target_dollars - current_dollars
    dollars_traded = np.abs(changes).sum()
    cash = open_value - target_dollars.sum() - commission * dollars_traded - slippage * dollars_traded
    if cash < 0.0:
        raise RuntimeError("Rebalance requires negative cash")
    n_fills = np.count_nonzero(np.abs(changes) > 1e-10 * open_value)
    return target_dollars / open_prices, cash, dollars_traded / open_value, n_fills


def simulate(market, start, targets, specification):
    first = market.dates.searchsorted(start)
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    daily = []
    for day in range(first, len(market.dates)):
        # Distributions accrue to the previous close's positions and are credited at close.
        distribution = positions @ market.distributions[day]
        turnover, n_fills = 0.0, 0
        if day in targets:
            positions, cash, turnover, n_fills = rebalance(
                market.opens[day], positions, cash, targets[day], specification,
            )
        cash += distribution
        value = positions @ market.closes[day] + cash
        daily.append((value / previous_value - 1, market.risk_free_returns[day], turnover, n_fills))
        previous_value = value
    return pd.DataFrame(
        daily, index=market.dates[first:], columns=["return", "risk_free", "turnover", "n_trades"],
    )


def sharpe(returns):
    volatility = returns.std(ddof=1)
    return float(np.sqrt(TRADING_DAYS) * returns.mean() / volatility) if volatility > 0 else None


def metrics(daily):
    if len(daily) < 2:
        raise ValueError("Each reported period needs at least two trading sessions")
    returns = daily["return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(daily) / TRADING_DAYS
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - daily["risk_free"].to_numpy()),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["n_trades"].sum()),
    }


def period_metrics(daily, cutoff):
    return {
        "is": metrics(daily.loc[daily.index < cutoff]),
        "oos": metrics(daily.loc[daily.index >= cutoff]),
        "full": metrics(daily),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    tickers = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    start, cutoff = (pd.Timestamp(config[key]) for key in ("backtest_start", "oos_start"))
    download_start, end = (config[key] for key in ("download_start", "end_exclusive"))
    lag, max_weight = config["signal_lag_sessions"], config["max_weight"]
    if len(tickers) < 2 or len(set([*tickers, risk_free_ticker])) != len(tickers) + 1:
        raise ValueError("Use distinct risk assets and a separate risk-free proxy")
    if not pd.Timestamp(download_start) < start < cutoff < pd.Timestamp(end):
        raise ValueError("Expected ordered download, backtest, split, and exclusive end dates")
    if not isinstance(lag, int) or lag < 1 or not 1 / len(tickers) <= max_weight <= 1:
        raise ValueError("Invalid lag or long-only weight cap")
    official = Specification(
        **config["model"], commission_bps=config["commission_bps"],
        slippage_bps=config["slippage_bps"],
    )
    variants = [replace(official, **changes) for changes in config["robustness"]]
    if len(set([official, *variants])) != 1 + len(variants):
        raise ValueError("Duplicate parameter combinations")
    for specification in [official, *variants]:
        specification.check(len(tickers))

    raw, fetched_at = fetch_raw_table([*tickers, risk_free_ticker], download_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit ex-date distributions")
    market = prepare_market(raw, tickers, risk_free_ticker)

    with threadpool_limits(limits=1, user_api="blas"):
        in_sample = market.before(cutoff)
        for changes, specification in zip(config["robustness"], variants):
            targets = monthly_targets(in_sample, start, lag, specification, max_weight)
            result = metrics(simulate(in_sample, start, targets, specification))
            print(f"ROBUSTNESS IS {json.dumps(changes)}: {json.dumps(result, allow_nan=False)}")

        targets = monthly_targets(market, start, lag, official, max_weight)
        daily_results = simulate(market, start, targets, official)
        periods = period_metrics(daily_results, cutoff)
        benchmark_targets = monthly_targets(market, start, lag, official, max_weight, equal_weight=True)
        benchmark = period_metrics(simulate(market, start, benchmark_targets, official), cutoff)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("Official strategy requires fills in both periods")

    print(f"OFFICIAL_PARAMETERS: {json.dumps(asdict(official))}")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    print("已回测 | 研究用途 | 待审查")
    result = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **periods,
        "benchmark": {"name": config["benchmark"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

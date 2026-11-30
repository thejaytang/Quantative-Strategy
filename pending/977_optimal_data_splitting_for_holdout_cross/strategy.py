"""Minimum-variance ETF allocation using a chronological covariance holdout.

Data source: Yahoo Finance via yfinance (https://finance.yahoo.com/).
Paper: Optimal Data Splitting for Holdout Cross-Validation in Large Covariance Matrix Estimation,
Lamia Lamrani, Christian Bongiorno, Marc Potters (2025).
https://arxiv.org/abs/2503.15186 and https://arxiv.org/html/2503.15186v2
(arXiv perpetual non-exclusive distribution license).
Method references, with no copied code:
hfhd NERCOME (MIT): https://github.com/jpwoeltjen/hfhd, https://pypi.org/project/hfhd/,
https://hfhd.readthedocs.io/en/latest/_modules/hd.html#nercome.
scikit-learn covariance example (BSD-3-Clause):
https://github.com/scikit-learn/scikit-learn/blob/main/examples/covariance/plot_covariance_estimation.py.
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
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_raw_table(tickers, start, end):
    """Return the unmodified yfinance table and its snapshot time."""
    import yfinance as yf
    from curl_cffi import Session

    class YahooFinanceSession(Session):
        # Daily charts can be read anonymously without Yahoo's separate consent hosts.
        def request(self, method, url, *args, **kwargs):
            allowed = (
                "https://finance.yahoo.com/",
                "https://query1.finance.yahoo.com/",
                "https://query2.finance.yahoo.com/",
            )
            if not url.startswith(allowed):
                raise ConnectionError("Only Yahoo Finance hosts are permitted")
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = json.dumps(["yahoo-daily-actions-v1", start, end, tickers])
    snapshot = cache_dir / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if snapshot.is_file():
        with snapshot.open("rb") as source:
            prefix, fetched_at = source.readline().decode("utf-8").strip().split("=", 1)
            if prefix != "# fetched_at":
                raise ValueError(f"Missing fetch timestamp in {snapshot}")
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(source, header=[0, 1], index_col=0)
        return raw, fetched_at

    yf.set_tz_cache_location(str(cache_dir / "yfinance"))
    with YahooFinanceSession(impersonate="chrome") as session:
        raw = yf.download(
            tickers, start=start, end=end, interval="1d", group_by="column",
            auto_adjust=False, actions=True, repair=False, keepna=True, ignore_tz=True,
            threads=6, progress=False, timeout=10, session=session,
        )
    if raw is None or raw.empty or "Open" not in raw.columns.get_level_values(0):
        raise RuntimeError("Yahoo Finance returned no daily prices")
    for field in ("Open", "Close", "Dividends"):
        panel = raw[field].reindex(columns=tickers)
        missing = panel.columns[panel.isna().any()].tolist()
        if missing:
            raise RuntimeError(f"Incomplete Yahoo Finance {field} data for {missing}")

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
    estimation_sessions: int
    calibration_sessions: int
    split_multiplier: float
    fixed_holdout_fraction: float | None
    min_holdout_sessions: int
    relative_variance_floor: float
    commission_bps: float
    slippage_bps: float

    def check(self, assets):
        if (self.calibration_sessions < 4 or self.min_holdout_sessions < 2
                or self.min_holdout_sessions > min(self.estimation_sessions // 2,
                                                   self.estimation_sessions - assets - 1)):
            raise ValueError("Rolling windows are too short for the requested split")
        if not (self.split_multiplier > 0 and 0 < self.relative_variance_floor < 1):
            raise ValueError("Invalid split multiplier or variance floor")
        if self.fixed_holdout_fraction is not None and not 0 < self.fixed_holdout_fraction <= 0.5:
            raise ValueError("The fixed holdout fraction must be in (0, 0.5]")
        if (not 0 <= self.commission_bps or not 0 <= self.slippage_bps
                or self.commission_bps + self.slippage_bps >= 10_000):
            raise ValueError("Invalid transaction costs")


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    bill_returns: np.ndarray

    def before(self, cutoff):
        stop = self.dates.searchsorted(cutoff)
        return Market(self.dates[:stop], self.opens[:stop], self.closes[:stop],
                      self.distributions[:stop], self.returns[:stop], self.bill_returns[:stop])


def prepare_market(raw, tickers, bill_ticker):
    symbols = [*tickers, bill_ticker]
    dates = pd.DatetimeIndex(raw.index, name="Date")
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Expected unique daily sessions in chronological order")
    opens = raw["Open"].reindex(columns=symbols).to_numpy()
    closes = raw["Close"].reindex(columns=symbols).to_numpy()
    distributions = raw["Dividends"].reindex(columns=symbols).to_numpy().copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=symbols, fill_value=0).to_numpy()
    if not (np.all(np.isfinite(opens) & (opens > 0))
            and np.all(np.isfinite(closes) & (closes > 0))
            and np.all(np.isfinite(distributions) & (distributions >= 0))):
        raise ValueError("Expected complete positive prices and nonnegative distributions")

    returns = np.full(closes.shape, np.nan)
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1.0
    return Market(dates, opens[:, :-1], closes[:, :-1], distributions[:, :-1],
                  returns[:, :-1], returns[:, -1])


def sample_covariance(returns):
    centered = returns - returns.mean(axis=0)
    return centered.T @ centered / (len(centered) - 1)


def holdout_size(calibration, specification):
    n = calibration.shape[1]
    t = specification.estimation_sessions
    maximum = min(t // 2, t - n - 1)
    if specification.fixed_holdout_fraction is not None:
        count = t * specification.fixed_holdout_fraction
    else:
        # Estimate normalized spectral dispersion before the estimation window.
        midpoint = len(calibration) // 2
        first = sample_covariance(calibration[:midpoint])
        second = sample_covariance(calibration[midpoint:])
        dispersion = n * np.sum(first * second) / (np.trace(first) * np.trace(second)) - 1.0
        p = max(float(dispersion), 0.0)
        q = n / t
        # Equation (56), whose leading term in equation (57) scales as sqrt(n).
        product = (p + q) * (p + p * p + q)
        k = p * (2 * q + p * (2 + 2 * p + q) + np.sqrt((p * q) ** 2 + 2 * n * product))
        k /= 2 * product
        count = t / max(2.0, k * specification.split_multiplier)
    return min(maximum, max(specification.min_holdout_sessions, round(count)))


def holdout_covariance(window, test_size, relative_floor):
    older, recent = window[:-test_size], window[-test_size:]
    _, directions = np.linalg.eigh(sample_covariance(older))
    # Project the recent covariance onto the older eigenbasis (equation 26).
    variances = np.var(recent @ directions, axis=0, ddof=1)
    variances = np.maximum(variances, relative_floor * variances.mean())
    return (directions * variances) @ directions.T


def minimum_variance(covariance, max_weight):
    scaled = covariance / np.diag(covariance).mean()
    ones = np.ones(len(scaled))
    optimum = minimize(
        lambda weights: 0.5 * weights @ scaled @ weights,
        ones / len(ones), jac=lambda weights: scaled @ weights, method="SLSQP",
        bounds=[(0.0, max_weight)] * len(ones),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: ones},
        options={"ftol": 1e-12, "maxiter": 250},
    )
    weights = optimum.x
    if (not optimum.success or abs(weights.sum() - 1.0) > 1e-9
            or weights.min() < -1e-9 or weights.max() > max_weight + 1e-9):
        raise RuntimeError(f"Minimum-variance solve failed: {optimum.message}")
    weights = np.clip(weights, 0.0, max_weight)
    return weights / weights.sum()


def monthly_schedule(dates, start, lag):
    # At the first session of a new month, use the preceding session's close.
    first_sessions = np.flatnonzero(dates.month[1:] != dates.month[:-1]) + 1
    for first in first_sessions:
        fill = first + lag - 1
        if fill < len(dates) and dates[fill] >= start:
            yield first - 1, fill


@threadpool_limits.wrap(limits=1, user_api="blas")
def model_targets(market, schedule, specification, max_weight):
    targets = {}
    test_sizes = []
    for signal, fill in schedule:
        stop = signal + 1
        estimation_start = stop - specification.estimation_sessions
        calibration_start = estimation_start - specification.calibration_sessions
        if calibration_start < 1:
            raise ValueError(f"Insufficient warm-up before {market.dates[signal].date()}")
        size = holdout_size(market.returns[calibration_start:estimation_start], specification)
        covariance = holdout_covariance(market.returns[estimation_start:stop], size,
                                        specification.relative_variance_floor)
        targets[fill] = minimum_variance(covariance, max_weight)
        test_sizes.append(size)
    return targets, test_sizes


def rebalance(open_prices, positions, cash, weights, friction):
    open_positions = positions * open_prices
    open_value = open_positions.sum() + cash
    open_weights = open_positions / open_value

    def budget(invested):
        return invested + friction * np.abs(invested * weights - open_weights).sum() - 1.0

    # Solve the self-financing budget in fractions of the equity at the open.
    invested = brentq(budget, 0.0, 1.0, xtol=1e-14) * (1.0 - 1e-12)
    target_values = open_value * invested * weights
    amounts = np.abs(target_values - open_positions)
    gross = amounts.sum()
    cash = open_value - target_values.sum() - gross * friction
    if cash < 0:
        raise RuntimeError("Open rebalance exceeds available funds")
    return target_values / open_prices, cash, gross / open_value, int(np.sum(amounts > 1e-10 * open_value))


def simulate(market, start, targets, specification):
    friction = (specification.commission_bps + specification.slippage_bps) / 10_000
    first = market.dates.searchsorted(start)
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    records = []
    for day in range(first, len(market.dates)):
        distribution = positions @ market.distributions[day]
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = rebalance(
                market.opens[day], positions, cash, targets[day], friction,
            )
        # The ex-date distribution belongs to the prior position and cannot fund today's fill.
        cash += distribution
        close_value = cash + positions @ market.closes[day]
        records.append((close_value / previous_value - 1.0, turnover, trades))
        previous_value = close_value
    daily_results = pd.DataFrame(records, index=market.dates[first:],
                                 columns=["return", "turnover", "trades"])
    daily_results["bill_return"] = market.bill_returns[first:]
    return daily_results


def sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / deviation) if deviation > 0 else None


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("Each evaluation period requires at least two sessions")
    returns = daily_results["return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - daily_results["bill_return"].to_numpy()),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, cutoff):
    earlier = daily_results.index < cutoff
    return {"is": metrics(daily_results[earlier]), "oos": metrics(daily_results[~earlier]),
            "full": metrics(daily_results)}


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    tickers, bill_ticker = config["universe"], config["risk_free_ticker"]
    symbols = [*tickers, bill_ticker]
    start, cutoff = map(pd.Timestamp, (config["backtest_start"], config["oos_start"]))
    download_start, end = config["download_start"], config["end_exclusive"]
    lag, max_weight = config["signal_lag_sessions"], config["max_weight"]
    if len(tickers) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Use distinct portfolio symbols and a separate risk-free proxy")
    if not pd.Timestamp(download_start) < start < cutoff < pd.Timestamp(end):
        raise ValueError("Download, start, split and end dates must be in order")
    if not isinstance(lag, int) or lag < 1 or not 1 / len(tickers) <= max_weight <= 1:
        raise ValueError("Invalid lag or weight cap")
    official = Specification(**config["model"])
    variants = {name: replace(official, **changes) for name, changes in config["robustness"].items()}
    trials = [official, *variants.values()]
    if len(set(trials)) != len(trials):
        raise ValueError("Duplicate parameter combinations")
    for specification in trials:
        specification.check(len(tickers))

    raw, fetched_at = fetch_raw_table(symbols, download_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit ex-date distributions")
    market = prepare_market(raw, tickers, bill_ticker)
    if not market.dates[0] < start < cutoff <= market.dates[-1]:
        raise ValueError("Returned data do not cover the evaluation periods")

    in_sample = market.before(cutoff)
    earlier_schedule = list(monthly_schedule(in_sample.dates, start, lag))
    for name, specification in variants.items():
        targets, sizes = model_targets(in_sample, earlier_schedule, specification, max_weight)
        summary = metrics(simulate(in_sample, start, targets, specification))
        print(f"ROBUSTNESS IS {name} holdout_sessions={min(sizes)}..{max(sizes)} "
              f"{json.dumps(summary, allow_nan=False)}", flush=True)

    schedule = list(monthly_schedule(market.dates, start, lag))
    official_targets, sizes = model_targets(market, schedule, official, max_weight)
    daily_results = simulate(market, start, official_targets, official)
    periods = period_metrics(daily_results, cutoff)
    equal_weights = np.full(len(tickers), 1.0 / len(tickers))
    benchmark_targets = {fill: equal_weights for _, fill in schedule}
    benchmark = period_metrics(simulate(market, start, benchmark_targets, official), cutoff)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("Official strategy requires fills in both periods")

    print(f"OFFICIAL_PARAMETERS: {json.dumps(asdict(official), allow_nan=False)}")
    print(f"OFFICIAL_HOLDOUT_SESSIONS: {min(sizes)}..{max(sizes)}")
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: {json.dumps(periods[period], allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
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

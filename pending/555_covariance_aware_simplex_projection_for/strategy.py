"""Rolling, long-only CASP-Basic research backtest."""

import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TIME_LIMIT_SECONDS = 840


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    cardinality: int
    min_weight: float
    max_weight: float
    shrinkage: float
    projection: str
    costs_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.lookback_sessions < 2 or self.cardinality < 1:
            raise ValueError("Lookback and cardinality must be positive session/name counts.")
        if not 0 < self.min_weight <= self.max_weight <= 1:
            raise ValueError("Weight bounds must be positive and ordered.")
        if not self.min_weight * self.cardinality <= 1 <= self.max_weight * self.cardinality:
            raise ValueError("The weight bounds and cardinality must permit full investment.")
        if not 0 <= self.shrinkage <= 1 or self.projection not in {"covariance", "euclidean"}:
            raise ValueError("Invalid covariance shrinkage or projection.")
        if min(self.costs_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Costs and slippage must be nonnegative and sum to under 10,000 bps.")

    @property
    def friction(self):
        return (self.costs_bps + self.slippage_bps) / 10_000


def download_close(tickers, start, end):
    yf.set_tz_cache_location(str(CACHE / "py-yfinance"))
    batches = []
    for offset in range(0, len(tickers), 10):
        batch = tickers[offset:offset + 10]
        pending = batch
        for threads in (4, False):
            daily = yf.download(
                pending, start=start, end=end, interval="1d", auto_adjust=True,
                threads=threads, progress=False, timeout=10,
            )
            if daily is None or daily.empty or "Close" not in daily:
                continue
            close = daily["Close"].reindex(columns=pending)
            close = close.where(np.isfinite(close) & close.gt(0))
            usable = close.dropna(axis=1, how="all")
            if not usable.empty:
                batches.append(usable)
            pending = [ticker for ticker in pending if ticker not in usable.columns]
            if not pending:
                break
        if pending:
            raise RuntimeError(f"Yahoo Finance returned no adjusted close data for {pending}.")
    prices = pd.concat(batches, axis=1).reindex(columns=tickers).sort_index()
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    prices.index.name = "date"
    return prices


def load_close(tickers, price_start, end, benchmark, risk_free):
    end_exclusive = str((end + pd.Timedelta(days=1)).date())
    key = json.dumps([tickers, str(price_start.date()), end_exclusive])
    cache_id = hashlib.sha256(key.encode()).hexdigest()[:16]
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"yfinance_auto_adjust_close_{cache_id}.csv"
    cache_exists = path.exists()
    if cache_exists:
        with path.open(encoding="utf-8") as handle:
            fetched_at = handle.readline().strip().removeprefix("# ")
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(handle, index_col="date", parse_dates=["date"])
    else:
        prices = download_close(tickers, str(price_start.date()), end_exclusive)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if list(prices) != tickers or prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise RuntimeError("Adjusted close data has unexpected columns or session dates.")
    if prices.index.empty or prices.index[-1] != end:
        raise RuntimeError(f"Adjusted close data must cover the configured end session {end.date()}.")
    if prices[[benchmark, risk_free]].isna().any().any():
        raise RuntimeError("The benchmark and cash proxy must cover every observed session.")

    if not cache_exists:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as handle:
            staged = Path(handle.name)
            handle.write(f"# {fetched_at}\n")
            prices.to_csv(handle)
        staged.replace(path)
    return prices, fetched_at


def project(candidate, covariance, spec):
    # Common scaling keeps numerical tolerances meaningful for daily covariances.
    metric = covariance / np.diag(covariance).mean()
    if spec.projection == "euclidean":
        metric = np.eye(len(candidate))

    def objective(weights):
        difference = weights - candidate
        gradient = metric @ difference
        return float(0.5 * difference @ gradient), gradient

    ones = np.ones(len(candidate))
    result = minimize(
        objective, ones / len(candidate), jac=True, method="SLSQP",
        bounds=[(spec.min_weight, spec.max_weight)] * len(candidate),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1, "jac": lambda weights: ones},
        options={"ftol": 1e-12, "maxiter": 150},
    )
    weights = result.x
    tolerance = 1e-8
    if (not result.success or not np.isfinite(weights).all()
            or abs(weights.sum() - 1) > tolerance
            or weights.min() < spec.min_weight - tolerance
            or weights.max() > spec.max_weight + tolerance):
        raise RuntimeError(f"CASP projection failed: {result.message}")
    return weights / weights.sum()


def monthly_targets(stock_prices, start, lag, spec):
    returns = stock_prices.pct_change(fill_method=None)
    dates = returns.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        window_start = signal_row + 1 - spec.lookback_sessions
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        if window_start < 1:
            raise ValueError(f"Insufficient warmup data for the signal on {dates[signal_row].date()}.")

        window = returns.iloc[window_start:signal_row + 1].to_numpy()
        eligible = np.flatnonzero(np.isfinite(window).all(axis=0))
        window = window[:, eligible]
        moving = window.std(axis=0, ddof=1) > 0
        eligible, window = eligible[moving], window[:, moving]
        size = len(eligible)
        if size < spec.cardinality:
            raise RuntimeError(f"Too few eligible stocks on {dates[signal_row].date()} ({size}).")

        sample = np.atleast_2d(np.cov(window, rowvar=False, ddof=1))
        identity_target = np.eye(size) * np.trace(sample) / size
        covariance = (1 - spec.shrinkage) * sample + spec.shrinkage * identity_target
        candidate = np.full(size, 1 / size)
        scores = np.abs(candidate) / np.sqrt(np.diag(covariance))
        # The config order breaks exact score ties.
        selected = np.argsort(-scores, kind="stable")[:spec.cardinality]
        weights = np.zeros(len(stock_prices.columns))
        weights[eligible[selected]] = project(
            candidate[selected], covariance[np.ix_(selected, selected)], spec,
        )
        targets[dates[fill_row]] = weights
    if not targets:
        raise ValueError("No monthly signals can execute inside the simulation window.")
    return targets


def simulate(prices, targets, start, friction):
    returns = prices.pct_change(fill_method=None).loc[start:]
    closes = prices.loc[returns.index]
    weights = np.zeros(len(prices.columns))
    rows = []
    for day, moves, close in zip(returns.index, returns.to_numpy(), closes.to_numpy(), strict=True):
        invested = weights > 0
        if not np.isfinite(moves[invested]).all():
            missing = list(prices.columns[invested & ~np.isfinite(moves)])
            raise RuntimeError(f"Missing price change for open positions on {day.date()}: {missing}")

        position_values = weights.copy()
        position_values[invested] *= 1 + moves[invested]
        gross = 1 + (position_values - weights).sum()
        if gross <= 0:
            raise RuntimeError(f"Simulated portfolio lost its entire value on {day.date()}.")
        weights = position_values / gross

        turnover, n_trades = 0.0, 0
        target = targets.get(day)
        # At this close, cancel the proposed rebalance if an entry quote is absent.
        if target is not None and np.isfinite(close[target > 0]).all():
            difference = target - weights
            buys = difference.clip(min=0).sum()
            sells = -difference.clip(max=0).sum()
            turnover = float(max(buys, sells))
            n_trades = int(np.count_nonzero(np.abs(difference) > 1e-8))
            weights = target
        rows.append((gross * (1 - turnover * friction) - 1, turnover, n_trades))
    return pd.DataFrame(rows, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    aligned_cash = cash_returns.reindex(returns.index)
    if len(returns) < 2 or aligned_cash.isna().any():
        raise ValueError("Metrics require at least two sessions and aligned BIL returns.")
    excess = returns - aligned_cash
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    wealth = np.concatenate(([1.0], (1 + returns).cumprod().to_numpy()))
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def summarize(daily_results, cash_returns, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], cash_returns),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def report(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}", flush=True)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    spec = Specification(**config["default"])
    cases = {name: replace(spec, **overrides) for name, overrides in config["robustness"].items()}
    if len(set(cases.values()) | {spec}) != len(cases) + 1:
        raise ValueError("Each robustness case must define a distinct specification.")

    benchmark, risk_free = config["benchmark"], config["risk_free"]
    universe = config["universe"]
    tickers = [*universe, benchmark, risk_free]
    if len(tickers) != len(set(tickers)):
        raise ValueError("Universe, benchmark, and cash proxy tickers must be unique.")
    price_start, start, is_end, end = (pd.Timestamp(config[key]) for key in ("price_start", "start", "is_end", "end"))
    lag = config["execution_lag_sessions"]
    if not price_start < start < is_end < end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Check the date ordering and positive execution lag in config.yaml.")

    prices, fetched_at = load_close(tickers, price_start, end, benchmark, risk_free)
    if start not in prices.index or is_end not in prices.index:
        raise RuntimeError("The sample start and IS end must be present in the session data.")
    cash_returns = prices[risk_free].pct_change(fill_method=None)
    stock_prices = prices[universe]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return adjusted close", flush=True)
    print(f"SHARPE_EXCESS_PROXY: {risk_free} daily adjusted-close return", flush=True)

    is_prices = stock_prices.loc[:is_end]
    is_cash_returns = cash_returns.loc[:is_end]
    robustness = {}
    for name, case in cases.items():
        targets = monthly_targets(is_prices, start, lag, case)
        robustness[name] = metrics(simulate(is_prices, targets, start, case.friction), is_cash_returns)

    official_targets = monthly_targets(stock_prices, start, lag, spec)
    daily_results = simulate(stock_prices, official_targets, start, spec.friction)
    official = summarize(daily_results, cash_returns, is_end)
    benchmark_results = simulate(prices[[benchmark]], {start: np.ones(1)}, start, spec.friction)
    benchmark_metrics = summarize(benchmark_results, cash_returns, is_end)

    for period, values in official.items():
        report(period.upper(), values)
    for period, values in benchmark_metrics.items():
        report(f"BENCHMARK {benchmark} {period.upper()}", values)
    print("ROBUSTNESS (IS only, official specification fixed)", flush=True)
    report("  default", official["is"])
    for name, values in robustness.items():
        report(f"  {name}", values)
    print(f"PARAM_COMBOS_TRIED: {1 + len(robustness)}", flush=True)
    report("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": {"name": benchmark, **benchmark_metrics["full"], **benchmark_metrics},
    })


if __name__ == "__main__":
    signal.alarm(TIME_LIMIT_SECONDS)
    main()

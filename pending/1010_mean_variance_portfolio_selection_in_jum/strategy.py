"""Monthly long-only allocation with cross-asset jump-diffusion moments.

Paper: Xiaomin Shi and Zuo Quan Xu (2024), arXiv non-exclusive distribution.
https://arxiv.org/abs/2406.03709
https://arxiv.org/html/2406.03709v1
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Method references (independent implementation):
Yanick Annema's threshold calibration, MIT.
https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py
https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/LICENSE
PyPortfolioOpt's constrained quadratic utility, MIT.
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE

Data source: Yahoo Finance daily ETF bars and actions, via yfinance (Apache-2.0).
https://finance.yahoo.com/
https://github.com/ranaroussi/yfinance
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def read_cached_table(path):
    with path.open("rb") as source:
        header = source.readline().decode("ascii").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Fetch timestamp must have a timezone in {path}")
        raw = pd.read_csv(source, index_col=0)
    return raw, fetched_at


def download_yahoo_table(yahoo, symbol, start, end, path):
    raw = yahoo.Ticker(symbol).history(
        start=start.date().isoformat(),
        end=(end + pd.Timedelta(days=1)).date().isoformat(),
        interval="1d",
        auto_adjust=False,
        actions=True,
        repair=False,
        timeout=12,
    )
    if raw.empty:
        raise RuntimeError(f"Yahoo Finance returned no daily table for {symbol}")
    dates = raw.index.tz_localize(None).normalize()
    tolerance = pd.Timedelta(days=7)
    if dates[0] > start + tolerance or dates[-1] < end - tolerance:
        raise RuntimeError(f"Yahoo Finance returned a truncated daily table for {symbol}")

    fetched_at = datetime.now(timezone.utc)
    payload = raw.to_csv(lineterminator="\n").encode("utf-8")
    # yfinance exposes a table. Preserve its complete CSV serialization.
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as output:
        temporary_path = Path(output.name)
        try:
            output.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii"))
            output.write(payload)
            output.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def fetch_market_data(symbols, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {
        symbol: cache_dir / f"yahoo_{symbol}_{start.date()}_{end.date()}_actions.csv"
        for symbol in symbols
    }
    missing = [symbol for symbol, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yahoo

        # The library's transient connection cache stays local to this download.
        with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as connection_cache:
            yahoo.set_tz_cache_location(connection_cache)
            for symbol in missing:
                download_yahoo_table(yahoo, symbol, start, end, paths[symbol])

    tables = {}
    timestamps = []
    for symbol, path in paths.items():
        tables[symbol], fetched_at = read_cached_table(path)
        timestamps.append(fetched_at)
    return tables, max(timestamps)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    horizon_sessions: int
    jump_threshold: float | None
    diffusion_covariance_shrinkage: float
    expected_excess_retention: float
    risk_aversion: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if self.lookback_sessions < 2 or self.horizon_sessions < 1:
            raise ValueError("The estimation window and forecast horizon are too short")
        if self.jump_threshold is not None and self.jump_threshold <= 0:
            raise ValueError("Jump threshold must be positive, or null for diffusion only")
        if not 0 <= self.diffusion_covariance_shrinkage <= 1:
            raise ValueError("Covariance shrinkage must lie in [0, 1]")
        if not 0 < self.expected_excess_retention <= 1 or self.risk_aversion <= 0:
            raise ValueError("Expected return retention and risk aversion must be positive")
        if min(self.cost_bps, self.slippage_bps) < 0 or not 0 <= self.friction < 1:
            raise ValueError("Invalid transaction costs")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def total_return_bars(tables, benchmark):
    open_by_symbol = {}
    close_by_symbol = {}
    for symbol, table in tables.items():
        raw = table.copy()
        # Preserve exchange-local dates across daylight saving changes.
        raw.index = pd.DatetimeIndex(pd.to_datetime(raw.index.astype(str).str[:10]))
        if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
            raise ValueError(f"Nonunique or unordered Yahoo daily rows for {symbol}")
        prices = raw[["Open", "Close"]].to_numpy(dtype=float)
        distributions = raw["Dividends"] + raw.get("Capital Gains", 0.0)
        if not np.isfinite(prices).all() or np.any(prices <= 0):
            raise ValueError(f"Missing or invalid daily open/close for {symbol}")
        payout_ratio = distributions / raw["Open"]
        if not np.isfinite(payout_ratio).all() or (payout_ratio <= -1).any():
            raise ValueError(f"Invalid distribution for {symbol}")

        # Yahoo Open, Close and distributions share the split-adjusted scale.
        # Reinvest ex-date distributions at the open, using data available then.
        factor = (1 + payout_ratio).cumprod() / raw["Open"].iloc[0]
        open_by_symbol[symbol] = raw["Open"] * factor
        close_by_symbol[symbol] = raw["Close"] * factor

    calendar = open_by_symbol[benchmark].index
    for symbol, series in open_by_symbol.items():
        if not series.index.equals(calendar):
            raise ValueError(f"Daily dates for {symbol} disagree with {benchmark}")
    return pd.DataFrame(open_by_symbol), pd.DataFrame(close_by_symbol)


def horizon_moments(log_returns, parameters):
    diffusion = log_returns
    if parameters.jump_threshold is not None:
        center = np.median(log_returns, axis=0)
        robust_scale = 1.4826 * np.median(np.abs(log_returns - center), axis=0)
        half_width = parameters.jump_threshold * robust_scale
        diffusion = np.clip(log_returns, center - half_width, center + half_width)
    relative_jumps = np.expm1(log_returns - diffusion)

    diffusion_covariance = np.cov(diffusion, rowvar=False, ddof=1)
    diagonal = np.diag(diffusion_covariance)
    shrinkage = parameters.diffusion_covariance_shrinkage
    diffusion_covariance = (
        (1 - shrinkage) * diffusion_covariance + shrinkage * np.diag(diagonal)
    )

    # Zero-mark days contribute zero. Averages are jump intensity times mark moments.
    jump_mean = relative_jumps.mean(axis=0)
    jump_cross_moment = relative_jumps.T @ relative_jumps / len(log_returns)
    horizon = parameters.horizon_sessions
    log_expected_gross = horizon * (diffusion.mean(axis=0) + 0.5 * diagonal + jump_mean)
    expected_gross = np.exp(log_expected_gross)
    # The joint log MGF minus the two marginal log MGFs is a cross cumulant.
    cross_cumulant = horizon * (diffusion_covariance + jump_cross_moment)
    covariance = np.outer(expected_gross, expected_gross) * np.expm1(cross_cumulant)
    return np.expm1(log_expected_gross), covariance


def target_weights(log_returns, cash_index, parameters):
    expected_returns, covariance = horizon_moments(log_returns, parameters)
    excess = parameters.expected_excess_retention * (expected_returns - expected_returns[cash_index])
    scale = SESSIONS_PER_YEAR / parameters.horizon_sessions
    risk = scale * parameters.risk_aversion * covariance
    reward = scale * excess

    def objective(weights):
        marginal_risk = risk @ weights
        return weights @ (0.5 * marginal_risk - reward), marginal_risk - reward

    count = len(reward)
    result = minimize(
        objective,
        np.full(count, 1 / count),
        method="SLSQP",
        jac=True,
        bounds=[(0.0, 1.0)] * count,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    weights = result.x
    if not result.success or not np.isfinite(weights).all():
        raise RuntimeError(f"Could not optimize allocation: {result.message}")
    if np.any(weights < -1e-8) or abs(weights.sum() - 1) > 1e-8:
        raise RuntimeError("Optimizer produced infeasible weights")
    weights = np.maximum(weights, 0.0)
    return weights / weights.sum()


def monthly_targets(closes, first, lag, cash_index, parameters):
    dates = closes.index
    months = dates.to_period("M")
    signal_rows = np.flatnonzero(months[1:] != months[:-1])
    log_returns = np.log(closes).diff().to_numpy()
    targets = {}
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        if fill_row < first or fill_row >= len(dates):
            continue
        window_start = signal_row - parameters.lookback_sessions + 1
        if window_start < 1:
            raise ValueError(f"Insufficient warm-up data for signal on {dates[signal_row].date()}")
        window = log_returns[window_start:signal_row + 1]
        targets[fill_row] = target_weights(window, cash_index, parameters)
    return targets


def rebalance_at_open(positions, cash, prices, target, friction):
    values = positions * prices
    before = cash + values.sum()
    differences = before * target - values
    differences[np.abs(differences) < 1e-12 * before] = 0.0
    sells = np.maximum(-differences, 0.0)
    buys = np.maximum(differences, 0.0)
    available = cash + sells.sum() * (1 - friction)
    requested_buys = buys.sum()
    if requested_buys > 0:
        buy_budget = min(requested_buys, available / (1 + friction))
        buys *= buy_budget / requested_buys
        cash = max(0.0, available - buy_budget * (1 + friction))
    else:
        cash = available
    positions = (values - sells + buys) / prices
    turnover = (buys.sum() + sells.sum()) / before
    n_trades = int(np.count_nonzero(buys) + np.count_nonzero(sells))
    return positions, cash, turnover, n_trades


def simulate(opens, closes, first, targets, friction, cash_index):
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    cash = previous_value = 1.0
    positions = np.zeros(opens.shape[1])
    daily_rows = []
    for row in range(first, len(opens)):
        turnover = 0.0
        n_trades = 0
        if row in targets:
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, open_prices[row], targets[row], friction
            )
        close_value = cash + positions @ close_prices[row]
        previous_proxy = open_prices[row, cash_index] if row == first else close_prices[row - 1, cash_index]
        cash_proxy_return = close_prices[row, cash_index] / previous_proxy - 1
        daily_rows.append((close_value / previous_value - 1, cash_proxy_return, turnover, n_trades))
        previous_value = close_value
    return pd.DataFrame(
        daily_rows, index=opens.index[first:], columns=["return", "cash_proxy_return", "turnover", "n_trades"]
    )


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("Each reported period needs at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["cash_proxy_return"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    ann_factor = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * ann_factor),
        "sharpe": float(returns.mean() * ann_factor / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * ann_factor / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    symbols = config["universe"]
    benchmark = config["benchmark"]
    if len(set(symbols)) != len(symbols) or len(symbols) < 2:
        raise ValueError("The universe needs at least two distinct ETF symbols")
    if any(re.fullmatch(r"[A-Z]{1,8}", symbol) is None for symbol in symbols):
        raise ValueError("Use uppercase US ETF symbols")
    benchmark_index = symbols.index(benchmark)
    cash_index = symbols.index(config["cash_proxy"])
    data_start, backtest_start, split, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    lag = config["signal_lag_sessions"]
    if not data_start < backtest_start <= split < end or type(lag) is not int or lag < 1:
        raise ValueError("Use chronological dates and at least one session of signal lag")
    parameters = Parameters(**config["parameters"])
    variants = {
        label: replace(parameters, **overrides) for label, overrides in config["robustness"].items()
    }

    tables, fetched_at = fetch_market_data(symbols, data_start, end)
    opens, closes = total_return_bars(tables, benchmark)
    opens, closes = opens.loc[data_start:end], closes.loc[data_start:end]
    if opens.empty or opens.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Price history does not cover the requested evaluation period")
    first = opens.index.searchsorted(backtest_start)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted bars (auto_adjust=False), forward ex-date total return at the open")

    # Every variant receives only bars dated within the warm-up and IS interval.
    is_opens, is_closes = opens.loc[:split], closes.loc[:split]
    print("ROBUSTNESS (IS only)")
    trials = 0
    for label, variant in variants.items():
        targets = monthly_targets(is_closes, first, lag, cash_index, variant)
        daily = simulate(is_opens, is_closes, first, targets, variant.friction, cash_index)
        trials += 1
        print_metrics(label, metrics(daily))

    targets = monthly_targets(closes, first, lag, cash_index, parameters)
    daily = simulate(opens, closes, first, targets, parameters.friction, cash_index)
    trials += 1
    passive_target = np.zeros(len(symbols))
    passive_target[benchmark_index] = 1.0
    passive = simulate(opens, closes, first, {first: passive_target}, parameters.friction, cash_index)
    result = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(daily.loc[:split]),
        "oos": metrics(daily.loc[daily.index > split]),
        "full": metrics(daily),
        "benchmark": metrics(passive),
    }
    if min(result["is"]["n_trades"], result["oos"]["n_trades"]) == 0:
        raise RuntimeError("The default allocation must have simulated fills in both periods")
    for period in ("is", "oos", "full"):
        print_metrics(period.upper(), result[period])
    print_metrics(f"BENCHMARK {benchmark} IS", metrics(passive.loc[:split]))
    print_metrics(f"BENCHMARK {benchmark} OOS", metrics(passive.loc[passive.index > split]))
    print_metrics(f"BENCHMARK {benchmark} FULL", result["benchmark"])
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测 · 待审查")
    print_metrics("RESULTS_JSON", result)


def stop_on_deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded 13 minutes")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(13 * 60)
    main()

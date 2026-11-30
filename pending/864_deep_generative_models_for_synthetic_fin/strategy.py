"""Filtered moving-block bootstrap for sector ETF allocation (C532).

Paper: Christophe D. Hounwanou and Yaé Ulrich Gaba (2025), Deep Generative
Models for Synthetic Financial Data: Applications to Portfolio and Risk Modeling.
https://arxiv.org/abs/2512.21798 (v2, CC BY-SA 4.0)
https://arxiv.org/html/2512.21798v2 (CC BY-SA 4.0)

Research references (ideas only):
https://github.com/jsyoon0823/TimeGAN (Apache-2.0, original TimeGAN and tutorial)
https://github.com/bashtage/arch (NCSA)
https://bashtage.github.io/arch/bootstrap/generated/arch.bootstrap.MovingBlockBootstrap.html (NCSA)
https://pypi.org/project/arch/ (NCSA)
https://pypi.org/project/ydata-synthetic/1.4.0/ (conflicting MIT and GPL-3.0-or-later notices)

Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF prices and actions.
"""

from collections import deque
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    """Return the raw yfinance table and the UTC timestamp of its snapshot."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    names = "_".join(sorted(tickers))
    snapshot = cache / f"yahoo_daily_actions_{names}_{start.date()}_{end.date()}.csv"
    if not snapshot.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache) as session_cache:
            yf.set_tz_cache_location(session_cache)
            raw = yf.download(
                list(tickers), start=start, end=end + pd.Timedelta(days=1),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                threads=False, ignore_tz=True, progress=False, timeout=8,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily prices.")
        available = raw["Close"].notna().any()
        missing = [ticker for ticker in tickers if not available.get(ticker, False)]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no closes for {', '.join(missing)}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
        with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as file:
            pending = Path(file.name)
            try:
                file.write(payload)
                file.close()
                pending.replace(snapshot)
            finally:
                pending.unlink(missing_ok=True)

    with snapshot.open("rb") as file:
        marker = b"# fetched_at="
        header = file.readline()
        if not header.startswith(marker):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = header[len(marker):].decode().strip()
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(
            BytesIO(file.read()), header=[0, 1], index_col=0, parse_dates=[0],
        )
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, universe, benchmark, risk_free_proxy):
    tickers = [*universe, benchmark, risk_free_proxy]
    opens = raw["Open"].loc[:, tickers].sort_index()
    closes = raw["Close"].reindex_like(opens)
    if not opens.index.is_unique:
        raise ValueError("Duplicate dates in the Yahoo Finance snapshot.")
    if closes[benchmark].isna().any() or opens[benchmark].isna().any():
        raise ValueError("Missing price on the SPY session calendar.")
    for label, prices in (("open", opens), ("close", closes)):
        asset_prices = prices.drop(columns=risk_free_proxy).to_numpy()
        if not np.isfinite(asset_prices).all() or (asset_prices <= 0).any():
            raise ValueError(f"Missing or invalid {label} price on the SPY session calendar.")

    distributions = raw["Dividends"].reindex_like(opens)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex_like(opens).fillna(0)
    observed = closes.notna().to_numpy()
    if not np.isfinite(distributions.to_numpy()[observed]).all():
        raise ValueError("Missing distribution field for an observed close.")
    if (distributions < 0).any().any():
        raise ValueError("Negative distribution in the Yahoo Finance snapshot.")

    # Yahoo normalizes prices and distributions for splits on the same basis.
    # Relative returns cancel any common scaling from splits after the return date.
    gross_returns = (closes + distributions) / closes.shift(1)
    return opens, closes, distributions, gross_returns


def simulate_innovations(window, next_variance, date, model):
    """Resample consecutive vectors of shocks and propagate EWMA within each path."""
    count = model["scenarios"]
    block = model["block_sessions"]
    horizon = model["horizon_sessions"]
    n_blocks = (horizon + block - 1) // block
    rng = np.random.default_rng([model["seed"], date.toordinal()])
    starts = rng.integers(len(window) - block + 1, size=(count, n_blocks))
    indices = (starts[:, :, None] + np.arange(block)).reshape(count, -1)[:, :horizon]
    residuals = window - window.mean(axis=0)
    residuals /= np.maximum(residuals.std(axis=0), 1e-12)

    variance = np.broadcast_to(next_variance, (count, window.shape[1])).copy()
    cumulative = np.zeros_like(variance)
    decay = model["ewma_decay"]
    for step_indices in indices.T:
        innovation = residuals[step_indices] * np.sqrt(variance)
        cumulative += innovation
        variance = decay * variance + (1.0 - decay) * innovation**2
    return cumulative


def optimize_weights(paths, model):
    mean = paths.mean(axis=0)
    mean -= model["mean_shrinkage"] * (mean - mean.mean())
    covariance = np.cov(paths, rowvar=False)
    shrinkage = model["covariance_shrinkage"]
    covariance = (1.0 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    penalized = model["risk_aversion"] * covariance
    scale = max(np.mean(np.diag(covariance)), 1e-12)

    def objective(weights):
        return (0.5 * weights @ penalized @ weights - weights @ mean) / scale

    result = minimize(
        objective, np.full(len(mean), 1.0 / len(mean)),
        jac=lambda weights: (penalized @ weights - mean) / scale,
        method="SLSQP", bounds=[(0.0, model["maximum_weight"])] * len(mean),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, model["maximum_weight"])
    return weights / weights.sum()


def build_schedule(gross_returns, start, lag, model):
    if not 1 <= model["block_sessions"] <= model["lookback_sessions"]:
        raise ValueError("The bootstrap block must fit the lookback window.")
    if not (0.0 < model["maximum_weight"] <= 1.0
            and model["maximum_weight"] * gross_returns.shape[1] >= 1.0):
        raise ValueError("The sector cap must allow full allocation.")
    if lag < 1:
        raise ValueError("Execution lag must be at least one session.")

    log_returns = np.log(gross_returns)
    variance = log_returns.pow(2).ewm(
        alpha=1.0 - model["ewma_decay"], adjust=False, min_periods=model["ewma_min_sessions"],
    ).mean().clip(lower=1e-12)
    shocks = log_returns / np.sqrt(variance.shift(1))
    dates = log_returns.index
    months = dates.to_period("M")
    signal_rows = np.flatnonzero(months[:-1] != months[1:])
    schedule = {}
    for signal in signal_rows:
        fill = signal + lag
        if fill >= len(dates) or dates[fill] < start:
            continue
        left = max(0, signal + 1 - model["lookback_sessions"])
        history = log_returns.iloc[left:signal + 1].to_numpy()
        window = shocks.iloc[left:signal + 1].to_numpy()
        if len(window) < model["lookback_sessions"] or not np.isfinite(window).all():
            raise ValueError(f"Insufficient warmup before signal on {dates[signal].date()}.")
        innovations = simulate_innovations(window, variance.iloc[signal].to_numpy(), dates[signal], model)
        drift = model["horizon_sessions"] * history.mean(axis=0)
        paths = np.expm1(innovations + drift)
        schedule[dates[fill]] = optimize_weights(paths, model)
    return schedule


def rebalance(positions, cash, open_prices, weights, friction):
    """Find the target dollar value that can be paid for from opening proceeds."""
    marked = positions * open_prices
    available = cash + marked.sum()
    lower, upper = 0.0, available
    for _ in range(44):
        midpoint = (lower + upper) / 2.0
        required = midpoint + friction * np.abs(midpoint * weights - marked).sum()
        if required <= available:
            lower = midpoint
        else:
            upper = midpoint

    target = lower * weights
    orders = target - marked
    gross = np.abs(orders).sum()
    cash_after = cash - orders.sum() - friction * gross
    if cash_after < -1e-12 * available:
        raise RuntimeError("Opening rebalance exceeds available cash.")
    return target / open_prices, max(0.0, cash_after), gross, int((np.abs(orders) > 1e-10 * available).sum())


def simulate(opens, closes, distributions, schedule, execution, reinvest_distributions=False):
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    delay = pd.Timedelta(days=execution["distribution_cash_delay_days"])
    if (min(execution["cost_bps"], execution["slippage_bps"]) < 0
            or not 0 <= friction < 1 or delay <= pd.Timedelta(0)):
        raise ValueError("Expected a sub-100% trading charge and positive distribution delay.")
    positions = np.zeros(opens.shape[1])
    pending_cash = deque()
    cash, unpaid_distributions, previous_value = 1.0, 0.0, 1.0
    results = []
    for date, open_prices, close_prices, payouts in zip(
        opens.index, opens.to_numpy(), closes.to_numpy(), distributions.to_numpy(), strict=True,
    ):
        released = 0.0
        while pending_cash and pending_cash[0][0] <= date:
            _, received = pending_cash.popleft()
            released += received
        cash += released
        unpaid_distributions -= released

        earned = positions @ payouts
        if earned > 0:
            # Only positions already in place at the previous close earn the payout.
            pending_cash.append((date + delay, earned))
            unpaid_distributions += earned

        turnover, n_trades = 0.0, 0
        weights = schedule.get(date)
        if reinvest_distributions and released > 0:
            weights = np.ones(1)
        if weights is not None:
            opening_value = cash + positions @ open_prices + unpaid_distributions
            positions, cash, gross, n_trades = rebalance(
                positions, cash, open_prices, weights, friction,
            )
            turnover = gross / opening_value
        value = cash + positions @ close_prices + unpaid_distributions
        results.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value

    return pd.DataFrame(results, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_proxy):
    returns = daily_results["return"]
    excess = returns - cash_proxy.reindex(returns.index)
    if len(returns) < 2 or not np.isfinite(excess.to_numpy()).all():
        raise ValueError("Each reporting period needs at least two sessions and complete BIL data.")
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    std = returns.std()
    excess_std = excess.std()
    return {
        "cagr": float(wealth[-1] ** (252.0 / len(returns)) - 1.0),
        "ann_vol": float(std * np.sqrt(252.0)),
        "sharpe": float(np.sqrt(252.0) * returns.mean() / std) if std else 0.0,
        "sharpe_excess": float(np.sqrt(252.0) * excess.mean() / excess_std) if excess_std else 0.0,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252.0),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run_strategy(market, universe, start, end, model, execution):
    opens, closes, dividends, gross_returns = market
    lag = execution["signal_lag_sessions"]
    schedule = build_schedule(gross_returns.loc[:end, universe], start, lag, model)
    return simulate(
        opens.loc[start:end, universe], closes.loc[start:end, universe],
        dividends.loc[start:end, universe], schedule, execution,
    )


def run_robustness(market, universe, start, is_end, cash_proxy, settings, baseline):
    model, execution = settings["model"], settings["execution"]
    print("ROBUSTNESS (IS ONLY)")
    print("official: " + json.dumps(baseline, allow_nan=False))
    for variant in settings["robustness"]:
        name = variant["name"]
        multiplier = variant.get("friction_multiplier", 1.0)
        variant_model = model | {key: variant[key] for key in model.keys() & variant.keys()}
        variant_execution = execution | {
            "cost_bps": execution["cost_bps"] * multiplier,
            "slippage_bps": execution["slippage_bps"] * multiplier,
        }
        daily_results = run_strategy(market, universe, start, is_end, variant_model, variant_execution)
        print(f"{name}: " + json.dumps(metrics(daily_results, cash_proxy), allow_nan=False))
    return 1 + len(settings["robustness"])


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    start, split, end = (pd.Timestamp(settings[name]) for name in ("backtest_start", "oos_start", "data_end"))
    data_start = pd.Timestamp(settings["data_start"])
    if not data_start < start < split <= end:
        raise ValueError("Expected a warmup followed by consecutive IS and OOS periods.")
    is_end = split - pd.Timedelta(days=1)
    universe = settings["universe"]
    benchmark, risk_free_proxy = settings["benchmark"], settings["risk_free_proxy"]
    model, execution = settings["model"], settings["execution"]
    raw, fetched_at = fetch_data([*universe, benchmark, risk_free_proxy], data_start, end)
    market = prepare_market(raw, universe, benchmark, risk_free_proxy)
    opens, closes, dividends, gross_returns = market
    cash_proxy = gross_returns[risk_free_proxy] - 1.0
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit ex-date cash distributions")

    daily_results = run_strategy(market, universe, start, end, model, execution)
    dates = daily_results.index
    if not len(dates) or dates[-1] < end - pd.Timedelta(days=4):
        raise ValueError("The Yahoo Finance snapshot does not cover the requested backtest end.")
    by_period = {
        "is": metrics(daily_results.loc[:is_end], cash_proxy),
        "oos": metrics(daily_results.loc[split:], cash_proxy),
        "full": metrics(daily_results, cash_proxy),
    }
    if not by_period["is"]["n_trades"] or not by_period["oos"]["n_trades"]:
        raise RuntimeError("The configured strategy generated no fills in at least one period.")

    benchmark_results = simulate(
        opens.loc[dates, [benchmark]], closes.loc[dates, [benchmark]], dividends.loc[dates, [benchmark]],
        {dates[0]: np.ones(1)}, execution, reinvest_distributions=True,
    )
    benchmark_periods = {
        "is": metrics(benchmark_results.loc[:is_end], cash_proxy),
        "oos": metrics(benchmark_results.loc[split:], cash_proxy),
        "full": metrics(benchmark_results, cash_proxy),
    }

    count = run_robustness(market, universe, start, is_end, cash_proxy, settings, by_period["is"])
    print(f"PARAM_COMBOS_TRIED: {count}")
    for period, summary in by_period.items():
        print(f"{period.upper()}: " + json.dumps(summary, allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: " + json.dumps(benchmark_periods[period], allow_nan=False))
    results = {
        "strategy": settings["strategy"],
        "data_range": [dates[0].date().isoformat(), dates[-1].date().isoformat()],
        **by_period,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

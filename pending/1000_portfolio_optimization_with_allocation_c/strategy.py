"""C416. Constrained CRRA allocation with stochastic variance and short rates.

Paper (CC BY 4.0): https://arxiv.org/abs/2303.09835
Data source: Yahoo Finance daily SPY, IEF and ^IRX via yfinance.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance
Open-source references (ideas only, independently written implementation):
hestonpy (MIT): https://pypi.org/project/hestonpy/
https://github.com/SarcasticMatrix/hestonpy/blob/6889f6e0b211bd654ba5494bebf3920de2368703/example/asset_allocation/asset_allocation.py
https://github.com/SarcasticMatrix/hestonpy/blob/6889f6e0b211bd654ba5494bebf3920de2368703/src/hestonpy/portfolio/strategies.py
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
"""

import json
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, minimize


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_raw_data(config):
    """Return the untouched Yahoo table and the time it was fetched."""
    symbols = [*config["universe"], config["short_rate_ticker"]]
    start = config["data_start"]
    end = (pd.Timestamp(config["end"]) + pd.Timedelta(days=1)).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    query = f"1d split-adjusted OHLC with actions|{symbols}|{start}|{end}"
    cache_path = cache_dir / f"yahoo_{sha256(query.encode()).hexdigest()[:16]}.csv"
    if cache_path.exists():
        header, _, csv_bytes = cache_path.read_bytes().partition(b"\n")
        fetched_at = header.decode().removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        # Keep the library's ephemeral anonymous cookie and timezone cache local.
        with TemporaryDirectory(dir=cache_dir) as local_cache:
            yf.set_tz_cache_location(local_cache)
            download = yf.download(
                symbols, start=start, end=end, interval="1d", group_by="ticker",
                auto_adjust=False, actions=True, repair=False, threads=False,
                ignore_tz=True, multi_level_index=True, progress=False, timeout=12,
            )
        if download is None or download.empty:
            raise RuntimeError("Yahoo Finance returned no daily history.")
        for symbol in symbols:
            if (symbol, "Close") not in download or download[(symbol, "Close")].dropna().empty:
                raise RuntimeError(f"Yahoo Finance returned no close history for {symbol}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a DataFrame. Cache its CSV bytes before any transformations.
        csv_bytes = download.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, prefix="yahoo_", suffix=".tmp", delete=False) as temp:
            temp.write(f"# fetched_at={fetched_at}\n".encode())
            temp.write(csv_bytes)
        Path(temp.name).replace(cache_path)

    table = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, config):
    symbols = config["universe"]
    index = raw[(symbols[0], "Close")].dropna().index
    if not isinstance(index, pd.DatetimeIndex) or not index.is_unique or not index.is_monotonic_increasing:
        raise ValueError("Yahoo trading dates must be unique and increasing.")
    if (index[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7)
            or index[-1] < pd.Timestamp(config["end"]) - pd.Timedelta(days=5)):
        raise ValueError("Yahoo prices do not cover the requested range.")
    opens = raw.xs("Open", axis=1, level=1).loc[index, symbols]
    closes = raw.xs("Close", axis=1, level=1).loc[index, symbols]
    distributions = pd.DataFrame(index=index)
    for symbol in symbols:
        bars = raw[symbol].loc[index]
        dividends = bars["Dividends"]
        capital_gains = bars.get("Capital Gains", 0.0)
        distributions[symbol] = dividends + capital_gains
    if not np.isfinite(opens).all().all() or not np.isfinite(closes).all().all():
        raise ValueError("Missing ETF prices on an equity session.")
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("ETF prices must be positive.")
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("ETF distributions must be finite and nonnegative.")

    quotes = raw[(config["short_rate_ticker"], "Close")].dropna()
    discount_rate = quotes.reindex(index, method="ffill", tolerance=pd.Timedelta(days=7)) / 100
    # Continuous annual rate implied by a 91-day bill at the quoted bank discount.
    short_rate = -np.log1p(-discount_rate * 91 / 360) * 365 / 91
    rate_lag = config["execution"]["rate_quote_lag_sessions"]
    days_elapsed = index.to_series().diff().dt.days
    risk_free = np.expm1(short_rate.shift(rate_lag + 1) * days_elapsed / 365)
    log_returns = np.log((closes + distributions) / closes.shift())
    return {
        "opens": opens, "closes": closes, "distributions": distributions,
        "log_returns": log_returns, "short_rate": short_rate, "risk_free": risk_free,
    }


def mean_reversion(history, annual_bounds):
    """Constrained autoregression in changes around the trailing state mean."""
    state = history[:-1]
    changes = np.diff(history, axis=0)
    mean = state.mean(axis=0)
    centered = state - mean
    denominator = np.sum(centered ** 2, axis=0)
    speed = -np.sum(centered * changes, axis=0) / np.maximum(denominator, 1e-20)
    lower, upper = np.array(annual_bounds) / SESSIONS_PER_YEAR
    speed = np.clip(speed, lower, upper)
    residuals = changes - speed * (mean - state)
    return mean, speed, residuals


def simulate_terminal_gross(returns, variance, short_rate, signal, fit_end, model, normals):
    """Estimate a joint physical-measure model and simulate one holding period."""
    first = fit_end - model["lookback_sessions"]
    if first < 0:
        raise ValueError("Insufficient warm-up history before the first signal.")
    rate_history = short_rate[first:fit_end + 1]
    variance_history = variance[first:fit_end + 1]
    returns_history = returns[first + 1:fit_end + 1]
    if any(not np.isfinite(values).all() for values in (rate_history, variance_history, returns_history)):
        raise ValueError("Missing or stale market observations within a calibration window.")

    bounds = model["annual_reversion_bounds"]
    rate_mean, rate_speed, rate_residual = mean_reversion(rate_history, bounds)
    var_mean, var_speed, var_residual = mean_reversion(variance_history, bounds)
    variance_scale = np.sqrt(variance_history[:-1] / SESSIONS_PER_YEAR)
    var_shocks = var_residual / variance_scale

    excess = returns_history - rate_history[:-1, None] / SESSIONS_PER_YEAR
    centered_rate = rate_residual - rate_residual.mean()
    rate_exposure = (centered_rate @ excess) / max(centered_rate @ centered_rate, 1e-20)
    predictable_rate_change = rate_speed * (rate_mean - rate_history[:-1])
    excess_less_carry = excess - predictable_rate_change[:, None] * rate_exposure
    drift = model["drift_weight"] * excess_less_carry.mean(axis=0)
    asset_shocks = (excess_less_carry - drift) / variance_scale

    innovations = np.column_stack((asset_shocks, var_shocks, rate_residual))
    std = innovations.std(axis=0, ddof=1)
    standardized = (innovations - innovations.mean(axis=0)) / np.maximum(std, 1e-20)
    correlation = standardized.T @ standardized / (len(standardized) - 1)
    np.fill_diagonal(correlation, 1.0)
    shrinkage = model["correlation_shrinkage"]
    root = np.linalg.cholesky((1 - shrinkage) * correlation + shrinkage * np.eye(len(std)))
    shocks = normals @ root.T

    n_paths = normals.shape[1]
    current_rate = np.full(n_paths, short_rate[fit_end])
    current_variance = np.broadcast_to(variance[signal], (n_paths, len(drift))).copy()
    log_cash = np.zeros(n_paths)
    log_assets = np.zeros_like(current_variance)
    floor = model["min_annual_volatility"] ** 2
    n_assets = len(drift)
    for step in shocks:
        carry = current_rate / SESSIONS_PER_YEAR
        rate_change = rate_speed * (rate_mean - current_rate)
        scale = np.sqrt(current_variance / SESSIONS_PER_YEAR)
        log_cash += carry
        log_assets += (
            carry[:, None] + drift + rate_change[:, None] * rate_exposure
            + scale * step[:, :n_assets]
        )
        current_variance = np.maximum(
            current_variance + var_speed * (var_mean - current_variance)
            + scale * std[n_assets:-1] * step[:, n_assets:-1], floor,
        )
        current_rate += rate_change + std[-1] * step[:, -1]

    return np.exp(log_assets), np.exp(log_cash)


def optimize_weights(asset_gross, cash_gross, gamma):
    """Maximize expected terminal CRRA utility over a long-only simplex."""
    excess_gross = asset_gross - cash_gross[:, None]

    def objective(weights):
        terminal = cash_gross + (excess_gross * weights).sum(axis=1)
        if gamma == 1:
            value = -np.log(terminal)
        else:
            value = np.expm1((1 - gamma) * np.log(terminal)) / (gamma - 1)
        gradient = -(excess_gross * terminal[:, None] ** (-gamma)).mean(axis=0)
        return value.mean(), gradient

    n_assets = asset_gross.shape[1]
    result = minimize(
        objective, np.zeros(n_assets), method="SLSQP", jac=True,
        bounds=[(0.0, 1.0)] * n_assets,
        constraints=[{
            "type": "ineq", "fun": lambda w: 1 - w.sum(),
            "jac": lambda w: -np.ones_like(w),
        }],
        options={"ftol": 1e-11, "maxiter": 100},
    )
    weights = np.clip(result.x, 0, 1)
    if not result.success or not np.isfinite(weights).all() or weights.sum() > 1 + 1e-9:
        raise RuntimeError(f"CRRA weight optimization failed: {result.message}")
    return weights / max(weights.sum(), 1.0)


def monthly_schedule(index, start, end, lag):
    months = index.to_period("M")
    first_opens = np.flatnonzero(months[1:] != months[:-1]) + 1
    fill_locs = first_opens + lag - 1
    within_data = fill_locs < len(index)
    dates = index[fill_locs[within_data]]
    in_period = (dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))
    return pd.Series(first_opens[within_data][in_period] - 1, index=dates[in_period])


def model_targets(market, schedule, model, rate_lag):
    # Truncation makes the IS-only sensitivity runs independent of later prices.
    last_signal = int(schedule.max())
    returns = market["log_returns"].iloc[:last_signal + 1]
    rates = market["short_rate"].iloc[:last_signal + 1].to_numpy()
    span = model["variance_span_sessions"]
    variance = returns.ewm(span=span, min_periods=span, adjust=False).var()
    variance = (variance * SESSIONS_PER_YEAR).clip(lower=model["min_annual_volatility"] ** 2)
    return_values = returns.to_numpy()
    variance_values = variance.to_numpy()
    n_assets = returns.shape[1]
    rng = np.random.default_rng(model["seed"])
    normals = rng.standard_normal((model["horizon_sessions"], model["paths"] // 2, 2 * n_assets + 1))
    normals = np.concatenate((normals, -normals), axis=1)
    weights = []
    for signal in schedule:
        asset_gross, cash_gross = simulate_terminal_gross(
            return_values, variance_values, rates,
            signal, signal - rate_lag, model, normals,
        )
        weights.append(optimize_weights(asset_gross, cash_gross, model["risk_aversion"]))
    return pd.DataFrame(weights, index=schedule.index, columns=returns.columns)


def execute_rebalance(open_positions, cash, weights, friction):
    """Pay both costs on actual turnover and size from the available open value."""
    open_value = open_positions.sum() + cash

    def budget(value):
        return value + friction * np.abs(value * weights - open_positions).sum() - open_value

    investable = brentq(budget, 0.0, open_value, xtol=1e-14)
    target_positions = investable * weights
    trades = target_positions - open_positions
    traded_value = np.abs(trades).sum()
    cash = open_value - target_positions.sum() - friction * traded_value
    if cash < -1e-11 * open_value:
        raise RuntimeError("Rebalance exceeded the available cash.")
    trade_count = np.count_nonzero(np.abs(trades) > 1e-10 * open_value)
    return target_positions, max(float(cash), 0.0), traded_value / open_value, trade_count


def run_backtest(market, targets, start, end, execution):
    opens = market["opens"].loc[start:end]
    closes = market["closes"].loc[start:end]
    previous_closes = market["closes"].shift().loc[start:end]
    distributions = market["distributions"].loc[start:end]
    risk_free = market["risk_free"].loc[start:end]
    if not np.isfinite(risk_free).all() or previous_closes.isna().any().any():
        raise ValueError("Missing information for the daily cash or opening return.")
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    fills = targets.reindex(opens.index).to_numpy()
    daily_results = []
    for open_marks, close_marks, prior_marks, payments, rf, weights in zip(
        opens.to_numpy(), closes.to_numpy(), previous_closes.to_numpy(),
        distributions.to_numpy(), risk_free.to_numpy(), fills, strict=True,
    ):
        # Distributions belong to the positions carried into the ex-date.
        distribution_cash = (positions / prior_marks) @ payments
        positions = positions * (open_marks / prior_marks)
        cash *= 1 + rf
        turnover = n_trades = 0
        if np.isfinite(weights).all():
            positions, cash, turnover, n_trades = execute_rebalance(positions, cash, weights, friction)
        positions *= close_marks / open_marks
        cash += distribution_cash
        value = positions.sum() + cash
        daily_results.append((value / previous_value - 1, rf, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "rf", "turnover", "n_trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["rf"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(vol * annualization),
        "sharpe": float(returns.mean() / vol * annualization) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualization) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_config(config):
    execution = config["execution"]
    dates = [pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")]
    if not all(left < right for left, right in zip(dates, dates[1:])):
        raise ValueError("Configuration dates must be strictly increasing.")
    if execution["signal_lag_sessions"] < 1 or execution["rate_quote_lag_sessions"] < 1:
        raise ValueError("Signal and rate quote lags require at least one session.")
    tickers = [*config["universe"], config["short_rate_ticker"]]
    if len(set(tickers)) != len(tickers) or any(not ticker for ticker in tickers):
        raise ValueError("Asset and rate tickers must be distinct and nonempty.")
    weights = np.array(config["benchmark_weights"])
    if len(weights) != len(config["universe"]) or min(weights) < 0 or weights.sum() > 1:
        raise ValueError("Benchmark weights must fit the long-only budget.")

    for variant in [{}, *config["robustness"]]:
        model = config["model"] | variant.get("model", {})
        costs = execution | variant.get("execution", {})
        if min(costs["cost_bps"], costs["slippage_bps"]) < 0 or sum(
            costs[key] for key in ("cost_bps", "slippage_bps")
        ) >= 10_000:
            raise ValueError("Friction must be nonnegative and less than open trade value.")
        if model["paths"] < 2 or model["paths"] % 2 or min(
            model["risk_aversion"], model["lookback_sessions"] - 1, model["horizon_sessions"],
            model["variance_span_sessions"] - 1, model["min_annual_volatility"],
        ) <= 0:
            raise ValueError("Invalid model parameters or antithetic path count.")
        if not 0 < model["correlation_shrinkage"] <= 1 or not 0 <= model["drift_weight"] <= 1:
            raise ValueError("Invalid regularization parameter.")
        if variant.get("execution", {}).keys() - {"cost_bps", "slippage_bps"}:
            raise ValueError("Execution sensitivities can vary only cost and slippage.")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text())
    validate_config(config)
    raw, fetched_at = fetch_raw_data(config)
    market = prepare_market(raw, config)
    start, is_end, end = (config[key] for key in ("start", "is_end", "end"))
    index = market["closes"].index
    execution = config["execution"]
    rate_lag = execution["rate_quote_lag_sessions"]
    schedule = monthly_schedule(index, start, end, execution["signal_lag_sessions"])
    is_schedule = schedule.loc[:is_end]
    if is_schedule.empty or len(is_schedule) == len(schedule):
        raise ValueError("Both samples require monthly rebalances.")

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, explicit ex-date cash distributions")
    print("ROBUSTNESS (IS only)")
    trials = 0
    is_target_cache = {}
    for variant in config["robustness"]:
        model = config["model"] | variant.get("model", {})
        key = json.dumps(model, sort_keys=True)
        if key not in is_target_cache:
            is_target_cache[key] = model_targets(market, is_schedule, model, rate_lag)
        execution_variant = execution | variant.get("execution", {})
        sensitivity = run_backtest(market, is_target_cache[key], start, is_end, execution_variant)
        trials += 1
        print(f"  {variant['label']}: {json.dumps(metrics(sensitivity), allow_nan=False)}")

    targets = model_targets(market, schedule, config["model"], rate_lag)
    daily_results = run_backtest(market, targets, start, end, execution)
    trials += 1
    benchmark_targets = pd.DataFrame(
        [config["benchmark_weights"]] * len(schedule),
        index=schedule.index, columns=config["universe"],
    )
    benchmark = run_backtest(market, benchmark_targets, start, end, execution)
    periods = {
        "is": metrics(daily_results.loc[:is_end]),
        "oos": metrics(daily_results.loc[daily_results.index > pd.Timestamp(is_end)]),
        "full": metrics(daily_results),
        "benchmark": metrics(benchmark),
    }
    if periods["is"]["n_trades"] == 0 or periods["oos"]["n_trades"] == 0:
        raise RuntimeError("Official backtest requires fills in both samples.")
    for period, stats in periods.items():
        print(f"{period.upper()}: {json.dumps(stats, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **periods,
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

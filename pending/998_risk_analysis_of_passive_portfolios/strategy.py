"""C414 research backtest. Data source: Yahoo Finance daily bars via yfinance.

Risk Analysis of Passive Portfolios, Sourish Das, 2024 (CC BY 4.0).
https://arxiv.org/abs/2407.08332
https://arxiv.org/html/2407.08332v1
https://creativecommons.org/licenses/by/4.0/
Author's R walkthrough (AGPL-3.0), read for methods only:
https://github.com/sourish-cmi/quant/tree/main/Chap_Risk_Anal_of_Passive_Portfolio
https://github.com/sourish-cmi/quant/blob/main/LICENSE
Walk-forward Indian equities implementation (MIT), read for timing comparison:
https://github.com/ishaanseth/nifty50-portfolio-construction/blob/master/walkforward.py
https://github.com/ishaanseth/nifty50-portfolio-construction/blob/master/LICENSE
bt equal-weight example (MIT), read for comparison:
https://github.com/pmorissette/bt
https://pypi.org/project/bt/
https://pmorissette.github.io/bt/_modules/bt/algos.html
https://github.com/pmorissette/bt/blob/master/LICENSE
QuantConnect documentation, read only; the LEAN implementation is Apache-2.0:
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://github.com/QuantConnect/Lean/blob/master/LICENSE
yfinance dependency (Apache-2.0): https://github.com/ranaroussi/yfinance
No reference code, returns, or data were imported.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    from datetime import datetime, timezone
    from hashlib import sha256
    from tempfile import TemporaryDirectory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = sha256(repr((sorted(tickers), start, end)).encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_daily_{key}.csv"
    if not snapshot.exists():
        import yfinance as yf

        exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=cache_dir) as yahoo_cache:
            yf.set_tz_cache_location(yahoo_cache)
            raw = yf.download(
                list(tickers), start=start, end=exclusive_end, interval="1d",
                group_by="ticker", ignore_tz=True, auto_adjust=False, actions=True,
                repair=False, keepna=True, progress=False, threads=4, timeout=12,
            )
        if raw is None or raw.empty or any(
            ticker not in raw.columns.get_level_values(0) or raw[ticker]["Close"].dropna().empty
            for ticker in tickers
        ):
            raise RuntimeError("Yahoo download incomplete. No snapshot was saved.")
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with TemporaryDirectory(dir=cache_dir) as staging:
            pending = Path(staging) / snapshot.name
            with pending.open("wb") as stream:
                stream.write(f"# fetched_at={stamp}\n".encode("ascii"))
                stream.write(raw.to_csv().encode("utf-8"))
            pending.replace(snapshot)

    with snapshot.open("r", encoding="utf-8") as stream:
        header = stream.readline()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing acquisition time in {snapshot}")
        fetched_at = header.removeprefix("# fetched_at=").strip()
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0)
    raw.index = pd.DatetimeIndex(pd.to_datetime(raw.index))
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, config):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected unique and increasing daily dates")
    stocks = config["universe"]
    benchmark = config["benchmark"]
    tickers = [*stocks, benchmark]
    local_opens = raw.loc[:, [*tickers, config["session_index"]]].xs("Open", axis=1, level=1)
    sessions = local_opens.dropna(how="all").index
    if sessions.empty or sessions[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7):
        raise ValueError("Missing the beginning of the NSE sample")
    if sessions[-1] < pd.Timestamp(config["end"]) - pd.Timedelta(days=7):
        raise ValueError("Missing the end of the NSE sample")
    prices = raw.reindex(sessions).loc[:, tickers]
    opens = prices.xs("Open", axis=1, level=1)
    closes = prices.xs("Close", axis=1, level=1).copy()
    stale_benchmark = closes.index[closes[benchmark].isna()]
    closes[benchmark] = closes[benchmark].ffill(limit=1)
    for quotes in (opens[stocks], closes):
        invalid = ~np.isfinite(quotes) | (quotes <= 0)
        if invalid.any().any():
            raise ValueError(f"Invalid or missing NSE quotes: {invalid.stack().loc[lambda x: x].index.tolist()[:10]}")

    distributions = prices.xs("Dividends", axis=1, level=1).fillna(0.0)
    if "Capital Gains" in prices.columns.get_level_values(1):
        capital_gains = prices.xs("Capital Gains", axis=1, level=1)
        distributions += capital_gains.reindex(columns=tickers).fillna(0.0)
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Invalid distributions")
    return (opens, closes, distributions), stale_benchmark


def prior_close(raw, ticker, field, sessions):
    quotes = raw[ticker][field].dropna()
    if not np.isfinite(quotes).all() or (quotes <= 0).any():
        raise ValueError(f"Invalid reference quotes for {ticker}")
    # A US or FX daily close dated on the NSE session may occur later than the NSE close.
    return quotes.reindex(sessions - pd.Timedelta(days=1), method="ffill").set_axis(sessions)


def rebalance(positions, cash, opens, weights, friction):
    current = positions * opens
    before = float(current.sum() + cash)
    # Solve target value plus both sides' friction = value before the rebalance.
    affordable, upper = 0.0, before
    for _ in range(48):
        proposed = (affordable + upper) / 2
        fee = friction * np.abs(proposed * weights - current).sum()
        if proposed + fee <= before:
            affordable = proposed
        else:
            upper = proposed

    target = affordable * weights
    changes = target - current
    sales = float(-np.minimum(changes, 0.0).sum())
    buys = float(np.maximum(changes, 0.0).sum())
    cash_after = cash + sales * (1 - friction) - buys * (1 + friction)
    if cash_after < -1e-12 * before:
        raise RuntimeError("The rebalance exceeds available cash")
    trades = int(np.count_nonzero(np.abs(changes) > 1e-12 * before))
    return target / opens, max(0.0, cash_after), (sales + buys) / before, trades


def regularized_covariance(window, prior_c):
    n, p = window.shape
    if n < 2 or not np.isfinite(window).all():
        raise ValueError("Insufficient past returns for covariance")
    sample = np.atleast_2d(np.cov(window, rowvar=False, ddof=1))
    prior_df = max(p - n, 0) + prior_c
    shrinkage = (prior_df + p + 1) / (prior_df + n + p)
    prior = np.eye(p) * np.trace(sample) / p
    return (1 - shrinkage) * sample + shrinkage * prior


def min_variance(covariance, equal):
    scaled = covariance / covariance.diagonal().mean()
    result = minimize(
        lambda w: float(w @ scaled @ w), equal, jac=lambda w: 2 * scaled @ w,
        method="SLSQP", bounds=[(0.0, 1.0)] * len(equal),
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0},
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success or np.min(result.x) < -1e-9 or not np.isclose(result.x.sum(), 1.0):
        raise RuntimeError(f"Minimum-variance solve failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    return weights / weights.sum()


def simulate(prices, config, end, months, friction, allocation="equal"):
    opens, closes, distributions = (table.loc[:end] for table in prices)
    historical_returns = (closes + distributions).div(closes.shift()) - 1.0
    dates = opens.index[opens.index >= pd.Timestamp(config["start"])]
    equal = np.repeat(1.0 / opens.shape[1], opens.shape[1])
    day_opens = opens.loc[dates].to_numpy()
    day_closes = closes.loc[dates].to_numpy()
    day_distributions = distributions.loc[dates].to_numpy()
    cash = last_value = 1.0
    positions = np.zeros_like(equal)
    previous_period = None
    pending = None
    daily_results = []
    fills = []
    for i, day in enumerate(dates):
        cash += float(positions @ day_distributions[i])
        turnover = 0.0
        trades = 0
        if pending is not None and i == pending[0]:
            if not np.isfinite(day_opens[i]).all() or (day_opens[i] <= 0).any():
                raise ValueError(f"No valid opening price for the scheduled fill on {day.date()}")
            _, signal_day, weights = pending
            positions, cash, turnover, trades = rebalance(positions, cash, day_opens[i], weights, friction)
            fills.append((signal_day, day))
            pending = None

        value = float(positions @ day_closes[i] + cash)
        daily_results.append((value / last_value - 1.0, turnover, trades, cash))
        last_value = value

        month = day.year * 12 + day.month - 1
        period = month // months if allocation != "buy_and_hold" else 0
        if period != previous_period:
            if pending is not None:
                raise ValueError("The configured signal lag overlaps rebalance periods")
            weights = equal
            if allocation == "min_variance":
                window = historical_returns.loc[:day].tail(config["risk_window_sessions"])
                if len(window) != config["risk_window_sessions"]:
                    raise ValueError("Not enough warm-up for minimum variance")
                weights = min_variance(regularized_covariance(window.to_numpy(), config["shrinkage_prior_c"]), equal)
            pending = (i + config["lag_sessions"], day, weights)
        previous_period = period

    daily = pd.DataFrame(daily_results, index=dates, columns=["return_inr", "turnover", "n_trades", "cash"])
    return daily, fills


def measure(daily, fx_growth, risk_free_returns, annual):
    returns = (1.0 + daily["return_inr"]) * fx_growth.reindex(daily.index) - 1.0
    excess = returns - risk_free_returns.reindex(daily.index)
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Missing returns for this evaluation period")
    growth = (1.0 + returns).cumprod()
    drawdown = growth / growth.cummax().clip(lower=1.0) - 1.0
    return {
        "cagr": float(growth.iloc[-1] ** (annual / len(returns)) - 1.0),
        "ann_vol": float(returns.std() * np.sqrt(annual)),
        "sharpe": float(np.sqrt(annual) * returns.mean() / returns.std()),
        "sharpe_excess": float(np.sqrt(annual) * excess.mean() / excess.std()),
        "max_drawdown": float(drawdown.min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * annual),
        "n_trades": int(daily["n_trades"].sum()),
    }


def tail_risk(returns, probability, annual):
    tail_count = int(np.ceil(probability * len(returns)))
    if tail_count < 2:
        raise ValueError("Stress window too short for empirical expected shortfall")
    losses = np.sort(-returns.to_numpy())[-tail_count:]
    return {
        "ann_vol": float(returns.std() * np.sqrt(annual)),
        "daily_var": float(losses[0]),
        "daily_es": float(losses.mean()),
        "sessions": len(returns),
        "tail_sessions": tail_count,
    }


def stress_report(prices, official, benchmark, config):
    _, closes, distributions = prices
    daily_asset_returns = (closes + distributions).div(closes.shift()) - 1.0
    stocks = config["universe"]
    weights = np.repeat(1.0 / len(stocks), len(stocks))
    annual = config["sessions_per_year"]
    first_oos = (pd.Timestamp(config["is_end"]) + pd.Timedelta(days=1)).date().isoformat()
    intervals = {
        "pre_invasion": (config["stress_start"], config["is_end"]),
        "early_invasion": (first_oos, config["stress_end"]),
    }
    report = {}
    for regime, (start, end) in intervals.items():
        window = daily_asset_returns.loc[:end].tail(config["risk_window_sessions"])
        covariance = annual * regularized_covariance(window[stocks].to_numpy(), config["shrinkage_prior_c"])
        market = window[config["benchmark"]].to_numpy()
        target_returns = window[stocks].to_numpy() @ weights
        design = np.column_stack((np.ones(len(market)), market))
        regression = np.linalg.lstsq(design, target_returns, rcond=None)[0]
        residuals = target_returns - design @ regression
        estimated_vol = float(np.sqrt(weights @ covariance @ weights))
        marginal = covariance @ weights / estimated_vol
        contributions = weights * marginal
        np.testing.assert_allclose(contributions.sum(), estimated_vol, rtol=1e-12)
        report[regime] = {
            "start": start,
            "end": end,
            "equal_weight_inr": tail_risk(official.loc[start:end, "return_inr"], config["tail_probability"], annual),
            "benchmark_inr": tail_risk(benchmark.loc[start:end, "return_inr"], config["tail_probability"], annual),
            "equal_target_at_window_end": {
                "regularized_ann_vol": estimated_vol,
                "market_beta": float(regression[1]),
                "residual_variance_share": float(residuals.var() / target_returns.var()),
                "mctr": dict(zip(stocks, marginal.tolist())),
                "cctr": dict(zip(stocks, contributions.tolist())),
            },
        }
    return report


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    tickers = [*config["universe"], *(config[key] for key in ("benchmark", "session_index", "fx", "risk_free"))]
    lag = config["lag_sessions"]
    months = config["rebalance_months"]
    cost = config["cost_bps"]
    slippage = config["slippage_bps"]
    split = config["is_end"]
    end = config["end"]
    annual = config["sessions_per_year"]
    robustness = config["robustness"]
    multiplier = robustness["cost_multiplier"]
    if len(set(tickers)) != len(tickers) or len(config["universe"]) < 2:
        raise ValueError("Expected distinct symbols and at least two stocks")
    if not config["data_start"] < config["start"] <= config["stress_start"] < split < config["stress_end"] <= end:
        raise ValueError("Invalid sample or stress dates")
    intervals = [lag, months, *robustness["rebalance_months"]]
    if any(type(interval) is not int or interval < 1 for interval in intervals):
        raise ValueError("Rebalance intervals and signal lag must be positive")
    if min(cost, slippage) < 0 or multiplier <= 1 or (cost + slippage) * multiplier >= 10_000:
        raise ValueError("Invalid costs or slippage")
    if annual <= 0 or config["risk_window_sessions"] < 2 or config["shrinkage_prior_c"] <= 0:
        raise ValueError("Invalid risk estimation settings")
    if not 0.0 < config["tail_probability"] < 0.5:
        raise ValueError("Invalid left-tail probability")

    raw, fetched_at = fetch_data(tickers, config["data_start"], end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted INR OHLC plus ex-date distributions; BIL Adj Close")
    prices, stale_benchmark = prepare_prices(raw, config)
    print("BENCHMARK_STALE_CLOSE_DATES: " + json.dumps([str(day.date()) for day in stale_benchmark]))
    sessions = prices[0].index
    fx = prior_close(raw, config["fx"], "Close", sessions)
    fx_growth = fx.shift() / fx
    risk_free_returns = prior_close(raw, config["risk_free"], "Adj Close", sessions).pct_change(fill_method=None)
    friction = (cost + slippage) / 10_000
    stocks = tuple(table.loc[:, config["universe"]] for table in prices)

    official_is, _ = simulate(stocks, config, split, months, friction)
    sensitivity = [("equal", step, friction) for step in robustness["rebalance_months"]]
    sensitivity += [("equal", months, friction * multiplier), ("min_variance", months, friction)]
    specifications = list(dict.fromkeys([("equal", months, friction), *sensitivity]))
    print("ROBUSTNESS (IS only; metrics in USD):")
    for allocation, step, rate in specifications:
        if (allocation, step, rate) == specifications[0]:
            trial = official_is
        else:
            trial, _ = simulate(stocks, config, split, step, rate, allocation=allocation)
        metrics = measure(trial, fx_growth.loc[:split], risk_free_returns.loc[:split], annual)
        print(f"  {allocation}, every {step} month(s), {rate * 10_000:g} bps/side: {json.dumps(metrics, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(specifications)}")

    daily, fills = simulate(stocks, config, end, months, friction)
    pd.testing.assert_frame_equal(daily.loc[:split], official_is)
    if not fills or any(sessions.get_loc(fill) - sessions.get_loc(signal) != lag for signal, fill in fills):
        raise RuntimeError("Missing fills or incorrect signal lag")
    benchmark_prices = tuple(table.loc[:, [config["benchmark"]]] for table in prices)
    benchmark_daily, _ = simulate(benchmark_prices, config, end, months, friction, allocation="buy_and_hold")
    after_split = daily.index > pd.Timestamp(split)
    periods = {"is": daily.loc[:split], "oos": daily.loc[after_split], "full": daily}
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
    }
    for name, period in periods.items():
        results[name] = measure(period, fx_growth, risk_free_returns, annual)
        print(f"{name.upper()} (USD): {json.dumps(results[name], allow_nan=False)}")
    benchmark_metrics = {}
    for name, period in periods.items():
        benchmark_metrics[name] = measure(benchmark_daily.loc[period.index], fx_growth, risk_free_returns, annual)
        print(f"BENCHMARK {config['benchmark']} {name.upper()} (USD): {json.dumps(benchmark_metrics[name], allow_nan=False)}")
    results["benchmark"] = benchmark_metrics["full"]
    print("RISK_JSON: " + json.dumps(stress_report(prices, daily, benchmark_daily, config), allow_nan=False))
    print("FIRST_FILL: " + str(fills[0][1].date()) + " | 已回测 | 待审查")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

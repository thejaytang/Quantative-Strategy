"""Monthly cross-asset factor hedge research for candidate C563.

Paper: Implementing portfolio risk management and hedging in practice
Paul Alexander Bilokon (2023), https://arxiv.org/abs/2309.15767
arXiv non-exclusive distribution license, version 1.0. No paper code copied.
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.

Open-source references consulted for design only:
- Cvxportfolio cross-asset ETF example (GPL-3.0-or-later):
  https://www.cvxportfolio.com/en/1.3.1/examples/etfs.html
  https://github.com/cvxgrp/cvxportfolio/blob/master/examples/hello_world.py
  https://pypi.org/project/cvxportfolio/
- PyPortfolioOpt tracking error and linear transaction costs (MIT):
  https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/objective_functions.html
  https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py
  https://pypi.org/project/pyportfolioopt/
- Search leads only: QuantConnect Research (Apache-2.0),
  https://github.com/QuantConnect/Research, and Quantopian Factor Risk Exposure
  (no clear reuse license), https://notebook.community/quantopian/research_public/notebooks/lectures/Factor_Risk_Exposure/notebook
"""

import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, brentq, minimize


FACTOR_NAMES = ("equity", "treasury", "credit", "gold")
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end):
    """Load a raw yfinance table and its original acquisition timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_id = sha256(f"{','.join(tickers)}|{start}|{end}|daily-actions".encode())
    cache_file = cache_dir / f"yahoo_{request_id.hexdigest()[:16]}.csv"
    if not cache_file.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as runtime_cache:
            yf.set_tz_cache_location(runtime_cache)
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", actions=True, auto_adjust=False, repair=False,
                keepna=True, ignore_tz=True, multi_level_index=True, progress=False,
                threads=False, timeout=12,
            )
        if raw is None or raw.empty or not set(tickers) <= set(raw.columns.get_level_values(1)):
            raise RuntimeError("Yahoo Finance did not return the requested symbols.")
        if raw[["Open", "Close"]].isna().any(axis=None):
            raise RuntimeError("Yahoo Finance returned missing opening or closing prices.")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, mode="wb", delete=False) as output:
            temporary_path = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                output.write(raw.to_csv(lineterminator="\n").encode("utf-8"))
                output.close()
                temporary_path.replace(cache_file)
            finally:
                temporary_path.unlink(missing_ok=True)

    with cache_file.open("rb") as source:
        marker = source.readline().decode("utf-8").strip()
        if not marker.startswith("# fetched_at="):
            raise ValueError(f"Missing acquisition timestamp in {cache_file}.")
        fetched_at = marker.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(source, header=[0, 1], index_col=0)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, start, end):
    raw = raw.copy()
    raw.index = pd.to_datetime(raw.index, format="%Y-%m-%d")
    raw = raw.sort_index().loc[start:end]
    if (
        raw.empty or raw.index.has_duplicates
        or raw.index[0] > start + pd.Timedelta(days=4)
        or raw.index[-1] < end - pd.Timedelta(days=4)
    ):
        raise ValueError("Price history does not cover the configured dates.")

    opens = raw["Open"][tickers]
    closes = raw["Close"][tickers]
    distributions = raw["Dividends"][tickers].fillna(0.0)
    if "Capital Gains" in raw.columns:
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    for field, values in (("Open", opens), ("Close", closes)):
        if not np.isfinite(values).all(axis=None) or (values <= 0).any(axis=None):
            raise ValueError(f"{field} must be finite and positive for every symbol and date.")
    if not np.isfinite(distributions).all(axis=None) or (distributions < 0).any(axis=None):
        raise ValueError("Invalid distributions in Yahoo Finance history.")

    total_returns = (closes + distributions).div(closes.shift(1)) - 1.0
    return opens, closes, distributions, total_returns


def factor_returns(returns):
    return pd.DataFrame({
        "equity": returns["SPY"],
        "treasury": returns["IEF"],
        "credit": returns["HYG"] - returns["IEF"],
        "gold": returns["GLD"],
    }, index=returns.index)


def fit_risk(asset_returns, factors, horizon):
    centered_assets = asset_returns - asset_returns.mean(axis=0)
    centered_factors = factors - factors.mean(axis=0)
    loadings, _, rank, _ = np.linalg.lstsq(centered_factors, centered_assets, rcond=None)
    if rank != len(FACTOR_NAMES):
        raise ValueError("Factor returns are rank deficient in this estimation window.")
    residuals = centered_assets - centered_factors @ loadings
    factor_covariance = np.cov(centered_factors, rowvar=False)
    idiosyncratic_variance = np.sum(residuals ** 2, axis=0) / (len(factors) - rank - 1)
    covariance = loadings.T @ factor_covariance @ loadings + np.diag(idiosyncratic_variance)
    return loadings, horizon * covariance


def hedge_weights(asset_returns, factors, previous_weights, benchmark, model, fee_rate):
    loadings, covariance = fit_risk(asset_returns, factors, model["risk_horizon_sessions"])
    size = len(benchmark)
    identity, zeros = np.eye(size), np.zeros(size)
    lower, upper = np.asarray([model["factor_bounds"][key] for key in FACTOR_NAMES]).T
    tracking = model["tracking_penalty"]
    penalty = model["turnover_penalty_multiplier"] * fee_rate

    # The second half of the decision vector bounds the absolute trade in each ETF.
    constraints = (
        LinearConstraint(np.r_[np.ones(size), zeros], 1.0, 1.0),
        LinearConstraint(np.c_[loadings, np.zeros_like(loadings)], lower, upper),
        LinearConstraint(np.c_[identity, -identity], -np.inf, previous_weights),
        LinearConstraint(np.c_[-identity, -identity], -np.inf, -previous_weights),
    )

    def objective(decision):
        weights, trade_sizes = decision[:size], decision[size:]
        active = weights - benchmark
        variance = weights @ covariance @ weights
        tracking_variance = active @ covariance @ active
        return 1000.0 * (variance + tracking * tracking_variance + penalty * trade_sizes.sum())

    def gradient(decision):
        weights = decision[:size]
        risk_gradient = 2.0 * covariance @ (weights + tracking * (weights - benchmark))
        return 1000.0 * np.r_[risk_gradient, np.full(size, penalty)]

    result = minimize(
        objective, np.r_[benchmark, abs(benchmark - previous_weights)],
        jac=gradient, method="SLSQP", constraints=constraints,
        bounds=[(0.0, model["max_weight"])] * size + [(0.0, None)] * size,
        options={"maxiter": 120, "ftol": 1e-10},
    )
    weights = result.x[:size]
    exposures = loadings @ weights
    tolerance = 1e-7
    if (
        not result.success or not np.isfinite(weights).all()
        or not np.isclose(weights.sum(), 1.0, rtol=0, atol=tolerance)
        or (weights < -tolerance).any() or (weights > model["max_weight"] + tolerance).any()
        or (exposures < lower - tolerance).any() or (exposures > upper + tolerance).any()
    ):
        raise RuntimeError(f"Hedge optimization failed: {result.message}")
    weights = np.maximum(weights, 0.0)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, prices, target, fee_rate):
    opening_values = positions * prices
    opening_total = opening_values.sum() + cash
    if fee_rate == 0.0:
        investable = opening_total
    else:
        def budget_gap(invested):
            return invested + fee_rate * abs(target * invested - opening_values).sum() - opening_total

        investable = brentq(budget_gap, 0.0, opening_total, xtol=opening_total * 1e-13)

    trade_values = target * investable - opening_values
    trade_values[abs(trade_values) < opening_total * 1e-10] = 0.0
    sales = np.maximum(-trade_values, 0.0)
    purchases = np.maximum(trade_values, 0.0)
    available = cash + sales.sum() * (1.0 - fee_rate)
    outlay = purchases.sum() * (1.0 + fee_rate)
    spent = min(available, outlay)
    if outlay > 0.0:
        purchases *= spent / outlay
    positions = (opening_values - sales + purchases) / prices
    turnover = (sales.sum() + purchases.sum()) / opening_total
    trades = np.count_nonzero(sales + purchases)
    return positions, available - spent, turnover, trades


def simulate(prices, config, end, benchmark, model, fee_rate):
    universe = config["universe"]
    start = pd.Timestamp(config["dates"]["backtest_start"])
    opens, closes, distributions, returns = (
        table.loc[:end, universe] for table in prices
    )
    dates = closes.index
    first = dates.searchsorted(start)
    lag = config["lag_sessions"]
    if first == len(dates) or first < lag + (model["lookback_sessions"] if model else 0):
        raise ValueError("Insufficient price history before the first fill.")
    asset_returns = returns.to_numpy()
    factors = factor_returns(returns).to_numpy() if model else None
    open_prices, close_prices, payouts = (table.to_numpy() for table in (opens, closes, distributions))
    close_weights = np.zeros_like(close_prices)
    positions = np.zeros(len(universe))
    cash = previous_total = 1.0
    daily_results = []

    for day in range(first, len(dates)):
        turnover = trades = 0
        prior_positions = positions
        if day == first or dates[day].month != dates[day - 1].month:
            target = benchmark
            if model:
                signal = day - lag
                window = slice(signal - model["lookback_sessions"] + 1, signal + 1)
                target = hedge_weights(
                    asset_returns[window], factors[window], close_weights[signal],
                    benchmark, model, fee_rate,
                )
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, open_prices[day], target, fee_rate,
            )
        cash += prior_positions @ payouts[day]
        close_values = positions * close_prices[day]
        total = close_values.sum() + cash
        close_weights[day] = close_values / total
        daily_results.append((total / previous_total - 1.0, turnover, trades, cash))
        previous_total = total

    return pd.DataFrame(
        daily_results, index=dates[first:], columns=["return", "turnover", "trades", "cash"],
    )


def metrics(daily_results, risk_free):
    daily = daily_results["return"]
    if len(daily) < 2:
        raise ValueError("Each reporting period needs at least two backtest sessions.")
    growth = (1.0 + daily).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    excess = daily - risk_free.loc[daily.index]
    volatility = daily.std()
    excess_volatility = excess.std()
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(daily.mean() * annual_scale / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * annual_scale / excess_volatility)
        if excess_volatility else None,
        "max_drawdown": float((growth / peak - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def periods(daily_results, risk_free, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free),
        "oos": metrics(daily_results.loc[~in_sample], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def run_robustness(prices, config, is_end, benchmark, fee_rate):
    model = config["model"]
    checks = config["robustness"]
    trials = [
        (f"lookback={window}", {**model, "lookback_sessions": window}, fee_rate)
        for window in checks["lookback_sessions"]
    ]
    for cap in checks["equity_beta_caps"]:
        bounds = {**model["factor_bounds"], "equity": [model["factor_bounds"]["equity"][0], cap]}
        trials.append((f"equity_beta_cap={cap}", {**model, "factor_bounds": bounds}, fee_rate))
    cost_multiplier = checks["cost_multiplier"]
    trials.append((f"cost_and_slippage_multiplier={cost_multiplier}", model, fee_rate * cost_multiplier))
    in_sample_prices = tuple(table.loc[:is_end] for table in prices)
    risk_free = in_sample_prices[-1][config["risk_free_ticker"]]
    print("ROBUSTNESS (IS ONLY)")
    for label, trial_model, trial_fee in trials:
        path = simulate(in_sample_prices, config, is_end, benchmark, trial_model, trial_fee)
        print(f"  {label} {json.dumps(metrics(path, risk_free), allow_nan=False)}")
    return len(trials)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    tickers = [*universe, config["risk_free_ticker"]]
    dates = {key: pd.Timestamp(value) for key, value in config["dates"].items()}
    data_start, start, is_end, end = (dates[key] for key in (
        "data_start", "backtest_start", "is_end", "backtest_end",
    ))
    if not data_start < start < is_end < end or config["lag_sessions"] < 1:
        raise ValueError("Check the date ordering and use a lag of at least one session.")
    fee_rate = (config["cost_bps"] + config["slippage_bps"]) / 10000.0
    if min(config["cost_bps"], config["slippage_bps"]) < 0.0:
        raise ValueError("Cost and slippage cannot be negative.")
    if not 0 <= fee_rate * config["robustness"]["cost_multiplier"] < 1 or fee_rate >= 1:
        raise ValueError("Execution costs must be less than the entire traded amount.")
    benchmark = pd.Series(config["benchmark_weights"]).reindex(universe, fill_value=0.0).to_numpy()
    if (benchmark < 0).any() or not np.isclose(benchmark.sum(), 1.0):
        raise ValueError("Benchmark weights must be nonnegative and sum to one.")

    raw, fetched_at = fetch_data(tickers, data_start, end)
    prices = prepare_prices(raw, tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus explicit ex-date cash distributions")

    extra_trials = run_robustness(prices, config, is_end, benchmark, fee_rate)
    official = simulate(prices, config, end, benchmark, config["model"], fee_rate)
    baseline = simulate(prices, config, end, benchmark, None, fee_rate)
    risk_free = prices[-1][config["risk_free_ticker"]]
    results, benchmark_results = (
        periods(path, risk_free, is_end) for path in (official, baseline)
    )
    if any(report["n_trades"] == 0 for report in results.values()):
        raise RuntimeError("No executed trades in at least one reporting period.")

    benchmark_name = "monthly rebalanced " + "/".join(
        f"{weight:.0%} {ticker}" for ticker, weight in config["benchmark_weights"].items()
    )
    print(f"BENCHMARK: {benchmark_name}")
    for label in ("is", "oos", "full"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        print(f"BENCHMARK_{label.upper()}: {json.dumps(benchmark_results[label], allow_nan=False)}")
    print("状态：已回测，待审查")
    print(f"PARAM_COMBOS_TRIED: {1 + extra_trials}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "is_end": official.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": official.loc[official.index > is_end].index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": benchmark_name, **benchmark_results["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

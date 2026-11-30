"""C432 monthly robust cross-asset allocation for research.

Paper: Robust optimal investment and consumption strategies with portfolio
constraints and stochastic environment, Len Patrick Dominic M. Garces and
Yang Shen, 2024. arXiv non-exclusive distribution license 1.0.
https://arxiv.org/abs/2407.02831
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html
Journal version: https://doi.org/10.1016/j.ejor.2024.12.010

Research references (ideas only, independent implementation):
skfolio (BSD-3-Clause): https://github.com/skfolio/skfolio
https://pypi.org/project/skfolio/
https://skfolio.org/_modules/skfolio/uncertainty_set/_empirical.html
https://skfolio.org/auto_examples/mean_risk/plot_9_uncertainty_set.html
PyRPO (MIT): https://github.com/datstat-consulting/PyRPO
https://github.com/datstat-consulting/PyRPO/blob/main/PyRPO.py
MOSEK Portfolio Optimization Cookbook and examples (reuse license unclear):
https://docs.mosek.com/portfolio-cookbook/robustopt.html
https://github.com/MOSEK/PortfolioOptimization

Data source: Yahoo Finance via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def cached_csv(path, download):
    if not path.exists():
        body = download()
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=path.parent, delete=False) as output:
            temp_path = Path(output.name)
            try:
                output.write(f"# fetched_at={stamp}\n".encode("ascii"))
                output.write(body)
                output.flush()
                temp_path.replace(path)
            finally:
                temp_path.unlink(missing_ok=True)

    with path.open("rb") as source:
        prefix = b"# fetched_at="
        stamp = source.readline().strip()
        if not stamp.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamp = datetime.fromisoformat(stamp[len(prefix):].decode("ascii"))
        body = source.read()

    table = pd.read_csv(BytesIO(body), header=[0, 1], index_col=0, parse_dates=True)
    return table, timestamp


def fetch_data(tickers, start, end):
    from curl_cffi import requests
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)

    class PublicChartSession(requests.Session):
        def request(self, method, url, **kwargs):
            chart_endpoints = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
            )
            # Historical Chart is public. Exclude cookie and consent endpoints.
            if method.upper() != "GET" or not url.startswith(chart_endpoints):
                raise OSError("Only public Yahoo Finance Chart requests are allowed")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    def yahoo_csv():
        yf.set_tz_cache_location(str(cache / "yfinance"))
        with PublicChartSession(impersonate="chrome") as session:
            table = yf.download(
                tickers, start=start, end=end, session=session, threads=False,
                auto_adjust=False, repair=False, actions=True, keepna=True,
                progress=False, timeout=10, multi_level_index=True,
            )
        if table is None or table.empty:
            raise RuntimeError("Yahoo Finance returned no prices")
        for ticker in tickers:
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                key = (field, ticker)
                if key not in table or table[key].isna().any():
                    raise RuntimeError(f"Incomplete Yahoo Finance history for {ticker} {field}")
        # The Chart response is JSON. Serialize the complete yfinance table
        # directly to CSV before selecting columns or making transformations.
        return table.to_csv(lineterminator="\n").encode("utf-8")

    yahoo_path = cache / f"yahoo_{'-'.join(tickers)}_{start}_{end}.csv"
    return cached_csv(yahoo_path, yahoo_csv)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    total_returns: pd.DataFrame


def prepare_data(quotes, tickers):
    opens = quotes["Open"].loc[:, tickers]
    closes = quotes["Close"].loc[:, tickers]
    dates = closes.index
    if dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Yahoo sessions must be unique and in chronological order")
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Missing or invalid Yahoo price")

    dividends = quotes["Dividends"].loc[:, tickers]
    splits = quotes["Stock Splits"].loc[:, tickers]
    if not np.isfinite(splits.to_numpy()).all() or (splits < 0).any().any():
        raise ValueError("Invalid Yahoo split field")
    distributions = dividends.copy()
    if "Capital Gains" in quotes.columns.get_level_values(0):
        capital_gains = quotes["Capital Gains"].reindex(columns=tickers).fillna(0)
        distributions += capital_gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid Yahoo distributions")
    # Yahoo Open and Close are already split adjusted. Use only the
    # distribution on the current ex-date for each close-to-close return.
    total_returns = (closes + distributions).div(closes.shift(1)) - 1

    return MarketData(opens, closes, distributions, total_returns)


def robust_weights(window, model):
    n_obs, n_assets = window.shape
    excess_mean = window.mean(axis=0) * SESSIONS_PER_YEAR
    sample_cov = np.atleast_2d(np.cov(window, rowvar=False)) * SESSIONS_PER_YEAR
    shrinkage = model["covariance_shrinkage"]
    covariance = (1 - shrinkage) * sample_cov + shrinkage * np.diag(np.diag(sample_cov))
    shock_loading = np.linalg.cholesky(covariance)
    ambiguity = np.asarray(model["shock_ambiguity"])
    risk_penalty = model["risk_aversion"] * covariance + (shock_loading * ambiguity) @ shock_loading.T
    mean_cov = covariance * SESSIONS_PER_YEAR / n_obs
    radius = model["mean_uncertainty_radius"]
    # A tiny smoothing term gives a finite gradient at the all-cash solution.
    smoothing = 1e-10

    def objective(weights):
        mean_product = mean_cov @ weights
        error = np.sqrt(weights @ mean_product + smoothing**2)
        risk_product = risk_penalty @ weights
        loss = -excess_mean @ weights + radius * (error - smoothing) + 0.5 * weights @ risk_product
        gradient = -excess_mean + radius * mean_product / error + risk_product
        return loss, gradient

    cap = model["max_asset_weight"]
    solution = minimize(
        objective, np.full(n_assets, min(0.5 / n_assets, cap)), jac=True,
        method="SLSQP", bounds=[(0, cap)] * n_assets,
        constraints={
            "type": "ineq", "fun": lambda w: 1 - w.sum(), "jac": lambda w: -np.ones_like(w),
        },
        options={"ftol": 1e-12, "maxiter": 200},
    )
    weights = solution.x
    if (
        not solution.success or not np.isfinite(weights).all()
        or (weights < -1e-9).any() or (weights > cap + 1e-9).any() or weights.sum() > 1 + 1e-9
    ):
        raise RuntimeError(f"Allocation solve failed: {solution.message}")
    weights = np.clip(weights, 0, cap)
    weights[weights < 1e-8] = 0
    return weights / max(1.0, weights.sum())


def rebalance_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    for first_session in month_starts:
        signal = first_session - 1
        fill = first_session + lag - 1
        if start <= fill < len(dates):
            yield signal, fill


def fit_targets(market, universe, bill_etf, start, stop, lag, model):
    past_returns = market.total_returns.iloc[:stop]
    excess_returns = past_returns[universe].sub(past_returns[bill_etf], axis=0).to_numpy()
    window_size = model["lookback_sessions"]
    targets = {}
    for signal, fill in rebalance_schedule(market.closes.index[:stop], start, lag):
        window = excess_returns[max(0, signal - window_size + 1):signal + 1]
        if len(window) != window_size or not np.isfinite(window).all():
            raise ValueError("Insufficient historical prices before the first allocation")
        risky = robust_weights(window, model)
        targets[fill] = np.r_[risky, max(0.0, 1.0 - risky.sum())]
    return targets


def trade_at_open(positions, cash, prices, weights, fee_rate):
    current = positions * prices
    before = current.sum() + cash
    current_weights = current / before

    def funding_gap(remaining):
        return remaining + fee_rate * np.abs(remaining * weights - current_weights).sum() - 1

    remaining = brentq(funding_gap, 0, 1)
    new_values = weights * (before * remaining)
    changes = np.abs(new_values - current) / before
    residual = before * remaining * max(0.0, 1.0 - weights.sum())
    return new_values / prices, residual, float(changes.sum()), int((changes > 1e-10).sum())


def simulate(market, tickers, start, stop, targets, execution):
    dates = market.closes.index[:stop]
    opens = market.opens.iloc[:stop].loc[:, tickers].to_numpy()
    closes = market.closes.iloc[:stop].loc[:, tickers].to_numpy()
    distributions = market.distributions.iloc[:stop].loc[:, tickers].to_numpy()
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10000
    distribution_delay = pd.Timedelta(days=execution["distribution_delay_days"])
    positions = np.zeros(len(tickers))
    cash = previous_value = 1.0
    pending_value = 0.0
    payments = deque()
    results = []

    for session in range(start, stop):
        today = dates[session]
        while payments and payments[0][0] <= today:
            _, paid = payments.popleft()
            cash += paid
            pending_value -= paid

        carried_positions = positions
        turnover = trades = 0
        if session in targets:
            positions, cash, turnover, trades = trade_at_open(
                positions, cash, opens[session], targets[session], fee_rate,
            )
        # Only positions carried through the preceding close earn the distribution.
        distribution = float(carried_positions @ distributions[session])
        if distribution:
            payments.append((today + distribution_delay, distribution))
            pending_value += distribution

        value = float(positions @ closes[session] + cash + pending_value)
        if not np.isfinite(value) or value <= 0 or cash < 0 or (positions < 0).any():
            raise RuntimeError(f"Invalid simulated value on {today.date()}")
        results.append((value / previous_value - 1, turnover, trades))
        previous_value = value

    return pd.DataFrame(results, index=dates[start:stop], columns=["return", "turnover", "n_trades"])


def metrics(daily, risk_free):
    returns = daily["return"]
    excess = returns - risk_free.reindex(daily.index)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum()),
        "n_trades": int(daily["n_trades"].sum()),
    }


def report_periods(label, daily, risk_free, split_date):
    periods = {
        "is": daily[daily.index < split_date],
        "oos": daily[daily.index >= split_date],
        "full": daily,
    }
    results = {}
    for name, section in periods.items():
        results[name] = metrics(section, risk_free)
        print(f"{label} {name.upper()} {section.index[0].date()}..{section.index[-1].date()} "
              f"{json.dumps(results[name], allow_nan=False)}")
    return results


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    model = config["model"]
    execution = config["execution"]
    stress = config["robustness"]
    universe = config["universe"]
    bill_etf = config["bill_etf"]
    tickers = [*universe, bill_etf]
    if (
        bill_etf != "BIL" or not universe or len(set(tickers)) != len(tickers)
        or not all(re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in tickers)
    ):
        raise ValueError("Use unique US ETF symbols and the BIL excess return reference")
    dates = config["dates"]
    first_date, last_date, split_date = (
        pd.Timestamp(dates[key]) for key in ("first_session", "last_session", "oos_start")
    )
    download_start = pd.Timestamp(dates["download_start"])
    download_end = last_date + pd.Timedelta(days=1)
    lag = execution["lag_sessions"]
    stress_cost = {
        **execution,
        "cost_bps": execution["cost_bps"] * stress["higher_cost_multiplier"],
        "slippage_bps": execution["slippage_bps"] * stress["higher_cost_multiplier"],
    }
    if (
        not download_start < first_date < split_date <= last_date
        or not isinstance(lag, int) or not 1 <= lag <= 15
        or execution["distribution_delay_days"] < 1
        or min(execution["cost_bps"], execution["slippage_bps"]) < 0
        or stress["higher_cost_multiplier"] <= 1
        or stress_cost["cost_bps"] + stress_cost["slippage_bps"] >= 10000
        or len(model["shock_ambiguity"]) != len(universe) or min(model["shock_ambiguity"]) < 0
        or model["lookback_sessions"] <= len(universe) or model["risk_aversion"] <= 0
        or not 0 < model["covariance_shrinkage"] <= 1 or not 0 < model["max_asset_weight"] <= 1
        or min(model["mean_uncertainty_radius"], *stress["mean_uncertainty_radii"]) < 0
        or min(stress["shock_ambiguity_scales"]) < 0
    ):
        raise ValueError("Invalid sample, execution settings or model parameters")

    quotes, fetched_at = fetch_data(
        tickers, download_start.date(), download_end.date(),
    )
    market = prepare_data(quotes, tickers)
    sessions = market.closes.index
    first = sessions.get_loc(first_date)
    is_stop = sessions.searchsorted(split_date)
    stop = sessions.get_loc(last_date) + 1
    risk_free = market.total_returns[bill_etf]
    if min(is_stop - first, stop - is_stop) < 2 or not np.isfinite(risk_free.iloc[first:stop]).all():
        raise ValueError("IS, OOS or BIL data coverage is insufficient")
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, ex-date distributions applied separately")

    # Fix the official specification from config. Sensitivities stop before OOS.
    targets = fit_targets(market, universe, bill_etf, first, stop, lag, model)
    daily_results = simulate(market, tickers, first, stop, targets, execution)
    if not daily_results["n_trades"].sum():
        raise RuntimeError("The official sample has no trades")
    benchmark_weights = np.r_[np.full(len(universe), 1.0 / len(universe)), 0.0]
    same_schedule = dict.fromkeys(targets, benchmark_weights)
    baseline = simulate(market, tickers, first, stop, same_schedule, execution)
    results = report_periods("STRATEGY", daily_results, risk_free, split_date)
    benchmark = report_periods("BENCHMARK", baseline, risk_free, split_date)

    print("ROBUSTNESS IS ONLY")
    cases = [
        (f"mean_uncertainty_radius={radius}", {**model, "mean_uncertainty_radius": radius})
        for radius in stress["mean_uncertainty_radii"]
    ]
    for scale in stress["shock_ambiguity_scales"]:
        ambiguity = [scale * coefficient for coefficient in model["shock_ambiguity"]]
        cases.append((f"shock_ambiguity_scale={scale}", {**model, "shock_ambiguity": ambiguity}))
    for label, variant in cases:
        variant_targets = fit_targets(market, universe, bill_etf, first, is_stop, lag, variant)
        variant_daily = simulate(market, tickers, first, is_stop, variant_targets, execution)
        print(f"{label} {json.dumps(metrics(variant_daily, risk_free), allow_nan=False)}")
    is_targets = {day: weights for day, weights in targets.items() if day < is_stop}
    costly_daily = simulate(market, tickers, first, is_stop, is_targets, stress_cost)
    print(f"cost_and_slippage_multiplier={stress['higher_cost_multiplier']} "
          f"{json.dumps(metrics(costly_daily, risk_free), allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {2 + len(cases)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {"start": str(first_date.date()), "end": str(last_date.date())},
        **results,
        "benchmark": {"name": "Equal-weight risk ETFs, same monthly execution", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

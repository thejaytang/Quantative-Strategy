"""Rolling conditional mean-variance allocation based on the 20/60/20 rule.

Paper (CC BY 4.0): Pączek, Jelito, Pitera and Wyłomańska (2025),
Statistical applications of the 20/60/20 rule in risk management and portfolio optimization.
https://arxiv.org/abs/2504.02840
https://arxiv.org/html/2504.02840v1

Research references (ideas only, independent implementation):
PyPortfolioOpt (MIT), bounded efficient-return optimization and feasibility.
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_frontier.py
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Riskfolio-Lib (BSD-3-Clause), Gerber covariance as an example of robust moments.
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/GerberStatistic.py
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
Quantopian algorithm-component-library (license unspecified), unconstrained frontier.
https://raw.githubusercontent.com/quantopian/algorithm-component-library/master/portfolio_allocation.py
https://github.com/quantopian/algorithm-component-library

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

import hashlib
import io
import json
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, minimize
from scipy.stats import norm


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Return the unchanged yfinance daily table and the snapshot time."""
    cache_dir = Path("data_cache")
    query = "|".join([start.isoformat(), end.isoformat(), *sorted(symbols)])
    cache_key = hashlib.sha256(query.encode("utf-8")).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{cache_key}.csv"
    if snapshot.is_file():
        with snapshot.open("rb") as stream:
            header = stream.readline().decode("ascii").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing snapshot timestamp in {snapshot}")
            fetched_at = header.removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            return read_yahoo_csv(stream), fetched_at

    import yfinance as yf

    cache_dir.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=cache_dir) as client_cache:
        yf.set_tz_cache_location(client_cache)
        downloaded = yf.download(
            symbols, start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
            interval="1d", auto_adjust=False, actions=True, repair=False,
            keepna=True, progress=False, threads=False, timeout=10,
            ignore_tz=True, multi_level_index=True,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if downloaded.empty or "Close" not in downloaded.columns.get_level_values(0):
        raise RuntimeError("Yahoo Finance returned no daily prices")
    closes = downloaded["Close"].reindex(columns=symbols)
    if closes.isna().all().any() or closes.index[-1] != pd.Timestamp(end):
        raise RuntimeError("Yahoo Finance snapshot has a missing symbol or end date")

    # The client returns a table. Persist its complete CSV bytes before transforming it.
    csv_bytes = downloaded.to_csv().encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as stream:
        stream.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
        stream.write(csv_bytes)
        temporary_path = Path(stream.name)
    temporary_path.replace(snapshot)
    return read_yahoo_csv(io.BytesIO(csv_bytes)), fetched_at


def read_yahoo_csv(stream):
    return pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    rebalance_sessions: int
    tail_fraction: float
    market_return_multiplier: float
    daily_return_floor: float
    max_weight: float


@dataclass(frozen=True)
class Market:
    overnight_gross: pd.DataFrame
    intraday_gross: pd.DataFrame
    close_returns: pd.DataFrame


def prepare_market(raw, symbols):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Daily prices must have unique dates in chronological order")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    has_quotes = (opens.notna() | closes.notna()).any(axis=1)
    opens, closes = opens.loc[has_quotes], closes.loc[has_quotes]
    sessions = closes.index
    for quotes in (opens, closes):
        if not np.isfinite(quotes.to_numpy()).all() or (quotes <= 0).any().any():
            raise ValueError("A required ETF has invalid or missing session prices")
    distributions = raw["Dividends"].loc[sessions, symbols]
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(index=sessions, columns=symbols).fillna(0.0)
        distributions = distributions + gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid ETF distribution records")

    # Yahoo Open and Close already share a split-adjusted basis. Ex-date distributions
    # and the preceding close define the adjustment before the current day's close.
    ex_reference = closes.shift(1) - distributions
    if (ex_reference.iloc[1:] <= 0).any().any():
        raise ValueError("An ex-date distribution exceeds the preceding close")
    return Market(
        overnight_gross=opens / ex_reference,
        intraday_gross=closes / opens,
        close_returns=closes / ex_reference - 1.0,
    )


def estimate_moments(assets, market, tail):
    if tail:
        # Equation (16). Use calendar order to break exact benchmark-return ties.
        low = int(len(market) * tail)
        high = int(len(market) * (1.0 - tail))
        central = np.argsort(market, kind="stable")[low:high]
        assets, market = assets[central], market[central]
    if len(assets) < 2:
        raise ValueError("Insufficient central observations for covariance estimation")

    means = assets.mean(axis=0)
    residuals = assets - means
    covariance = residuals.T @ residuals / len(assets)
    if tail:
        # Equations (5) and (25), simplified for symmetric quantiles.
        bound = norm.ppf(1.0 - tail)
        normal_variance = 1.0 - 2.0 * bound * norm.pdf(bound) / (1.0 - 2.0 * tail)
        market_residuals = market - market.mean()
        market_variance = market_residuals @ market_residuals / len(market)
        if market_variance <= 0.0:
            raise ValueError("The central benchmark returns have zero variance")
        cross_covariance = residuals.T @ market_residuals / len(market)
        covariance += (1.0 / normal_variance - 1.0) * (
            np.outer(cross_covariance, cross_covariance) / market_variance
        )
    return means, covariance


def optimize_weights(means, covariance, desired_return, cap):
    # For a bounded simplex the feasible return ceiling is obtained greedily.
    ranked = np.argsort(-means, kind="stable")
    max_return_weights = np.zeros(len(means))
    max_return_weights[ranked] = np.clip(1.0 - cap * np.arange(len(means)), 0.0, cap)
    max_return_weights /= max_return_weights.sum()
    max_return = means @ max_return_weights
    capped = desired_return > max_return
    if desired_return >= max_return:
        # The upper boundary is the maximum-mean portfolio, with ties in universe order.
        return max_return_weights, capped

    # Scale the constraint to basis points and normalize the objective for SLSQP.
    means_bps = means * 1e4
    average_variance = np.trace(covariance) / len(means)
    if average_variance <= 0.0:
        raise ValueError("The rolling asset returns have zero variance")
    variance = covariance / average_variance
    constraints = (
        LinearConstraint(np.ones(len(means)), 1.0, 1.0),
        LinearConstraint(means_bps, desired_return * 1e4, np.inf),
    )
    result = minimize(
        lambda weights: 0.5 * weights @ variance @ weights,
        max_return_weights,
        jac=lambda weights: variance @ weights,
        method="SLSQP",
        bounds=[(0.0, cap)] * len(means),
        constraints=constraints,
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not result.success:
        raise RuntimeError(f"Constrained optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, cap)
    weights[weights < 1e-12] = 0.0
    weights /= weights.sum()
    if weights.max() > cap + 1e-9 or means @ weights < desired_return - 1e-10:
        raise RuntimeError("Constrained optimization returned infeasible weights")
    return weights, capped


def build_targets(returns, assets, benchmark, first, end, lag, model):
    dates = returns.index
    target_by_date = {}
    capped = 0
    for fill_index in range(dates.get_loc(first), dates.get_loc(end) + 1, model.rebalance_sessions):
        # Slice excludes fill-day data even when lag is larger than one session.
        stop = fill_index - lag + 1
        start = stop - model.lookback_sessions
        if start < 1:
            raise ValueError("Insufficient price history for the first signal")
        window = returns.iloc[start:stop]
        market_returns = window[benchmark].to_numpy()
        means, covariance = estimate_moments(window[assets].to_numpy(), market_returns, model.tail_fraction)
        desired = max(model.daily_return_floor, model.market_return_multiplier * market_returns.mean())
        weights, is_capped = optimize_weights(means, covariance, desired, model.max_weight)
        target_by_date[dates[fill_index]] = weights
        capped += is_capped
    return target_by_date, capped


def fill_at_open(positions, cash, weights, fee_rate):
    """Size fractional positions from opening values and reserve both trading charges."""
    open_value = positions.sum() + cash
    low, high = 0.0, open_value
    # Find the largest post-cost allocation whose notional plus fees fits at the open.
    for _ in range(54):
        budget = (low + high) / 2.0
        target = budget * weights
        gross_traded = np.abs(target - positions).sum()
        if target.sum() + fee_rate * gross_traded <= open_value:
            low = budget
        else:
            high = budget
    target = low * weights
    traded = np.abs(target - positions)
    cash = open_value - (target.sum() + fee_rate * traded.sum())
    if cash < 0.0:
        raise RuntimeError("Opening rebalance spent more than the available budget")
    return target, cash, traded.sum() / open_value, int(np.count_nonzero(traded > 1e-10 * open_value))


def simulate(market, assets, targets, first, end, fee_rate):
    overnight = market.overnight_gross.loc[first:end, assets]
    intraday = market.intraday_gross.loc[first:end, assets]
    positions = np.zeros(len(assets))
    cash = previous_value = 1.0
    daily_results = []
    for date, gap, day in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True):
        positions *= gap
        turnover = trade_count = 0
        if date in targets:
            positions, cash, turnover, trade_count = fill_at_open(positions, cash, targets[date], fee_rate)
        positions *= day
        value = positions.sum() + cash
        daily_results.append((value / previous_value - 1.0, turnover, trade_count))
        previous_value = value
    return pd.DataFrame(daily_results, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily, cash_returns):
    returns = daily["return"].to_numpy()
    excess = returns - cash_returns.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    annualize = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * annualize),
        "sharpe": float(returns.mean() / vol * annualize) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualize) if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    assets = config["universe"]
    benchmark, reference = config["benchmark"], config["cash_reference"]
    symbols = [*assets, benchmark, reference]
    if len(set(symbols)) != len(symbols):
        raise ValueError("Universe, benchmark and cash reference must be distinct")
    dates = config["dates"]
    first, split, end = map(pd.Timestamp, (dates["start"], dates["oos_start"], dates["end"]))
    execution = config["execution"]
    lag = execution["lag_sessions"]
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 1e4
    model = Model(**config["model"])
    if not (
        pd.Timestamp(dates["fetch_start"]) < first < split < end
        and isinstance(lag, int) and lag >= 1
        and min(execution["cost_bps"], execution["slippage_bps"]) >= 0.0
        and 0.0 <= rate < 1.0
        and 0.0 < model.tail_fraction < 0.5
        and model.lookback_sessions > 1 and model.rebalance_sessions >= 1
        and 1.0 / len(assets) <= model.max_weight <= 1.0
    ):
        raise ValueError("Invalid dates, execution or model settings")

    sensitivity = config["robustness"]
    high_rate = rate * sensitivity["cost_multiplier"]
    if not 0.0 <= rate < high_rate < 1.0:
        raise ValueError("The high-cost case must increase the one-way cost")
    variants = [
        (f"lookback_{window}", replace(model, lookback_sessions=window), rate)
        for window in sensitivity["lookback_sessions"]
    ] + [
        (f"tail_{tail:.0%}", replace(model, tail_fraction=tail), rate)
        for tail in sensitivity["tail_fractions"]
    ] + [
        ("unconditional_moments", replace(model, tail_fraction=0.0), rate),
        ("higher_cost", model, high_rate),
    ]

    raw, fetched_at = fetch_prices(symbols, dates["fetch_start"], dates["end"])
    market = prepare_market(raw, symbols)
    index = market.close_returns.index
    if first not in index or split not in index or end not in index:
        raise ValueError("A configured sample boundary is missing in the Yahoo session calendar")
    last_is = index[index.get_loc(split) - 1]
    cash_returns = market.close_returns[reference].copy()
    cash_returns.loc[first] = market.intraday_gross.at[first, reference] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with causal ex-date total-return adjustment")
    print(f"ROBUSTNESS: IS only, {first.date()} to {last_is.date()}")
    for name, variant, variant_rate in variants:
        targets, capped = build_targets(
            market.close_returns.loc[:last_is], assets, benchmark, first, last_is, lag, variant,
        )
        daily = simulate(market, assets, targets, first, last_is, variant_rate)
        print(f"ROBUSTNESS {name} (target capped {capped}/{len(targets)}): "
              f"{json.dumps(metrics(daily, cash_returns), allow_nan=False)}")

    targets, capped = build_targets(market.close_returns, assets, benchmark, first, end, lag, model)
    daily = simulate(market, assets, targets, first, end, rate)
    benchmark_daily = simulate(
        market, [benchmark], {first: np.ones(1)}, first, end, rate,
    )
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first.date().isoformat(), "end": end.date().isoformat()},
        "is": metrics(daily.loc[:last_is], cash_returns),
        "oos": metrics(daily.loc[split:], cash_returns),
        "full": metrics(daily, cash_returns),
        "benchmark": metrics(benchmark_daily, cash_returns),
    }
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) == 0:
        raise RuntimeError("The default path must have fills in both sample periods")
    print(f"TARGET_CAPPED: {capped}/{len(targets)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for label, result in (("IS", "is"), ("OOS", "oos"), ("FULL", "full"), (f"BENCHMARK {benchmark}", "benchmark")):
        print(f"{label}: {json.dumps(results[result], allow_nan=False)}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

"""Monthly sector allocation from a scenario-based finite-agent CARA game.

Paper: Gechun Liang, Moris S. Strub, Yuwei Wang (2023), Predictable Relative
Forward Performance Processes: Multi-Agent and Mean Field Games for Portfolio
Management, https://arxiv.org/abs/2311.04841
Original PDF (CC BY 4.0): https://arxiv.org/pdf/2311.04841v1
https://creativecommons.org/licenses/by/4.0/
Revised PDF (arXiv non-exclusive distribution license): https://arxiv.org/pdf/2311.04841
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Research references, with no borrowed code or data:
OptimalPortfolios CARA solver (MIT):
https://github.com/ArturSepp/OptimalPortfolios/blob/main/src/optimalportfolios/optimization/general/carra_mixture.py
https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt
https://pypi.org/project/optimalportfolios/
CVX Group exponential utility example (no stated code license):
https://github.com/cvxgrp/exp_util_gm_portfolio_opt

Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/
VIX history: https://finance.yahoo.com/quote/%5EVIX/
"""

import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq


# --- DATA FETCH (network) ---
def fetch_raw(tickers, start, end):
    """Return the unfiltered yfinance table and its cache timestamp."""
    folder = Path("data_cache")
    folder.mkdir(exist_ok=True)
    request = ",".join([*tickers, str(start.date()), str(end.date()), "adjusted-actions"])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    cache_file = folder / f"yahoo-{key}.csv"
    if cache_file.exists():
        cached = cache_file.read_bytes()
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=folder) as yahoo_cache:
            yf.set_tz_cache_location(yahoo_cache)
            for _ in range(2):
                raw = yf.download(
                    tickers, start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    auto_adjust=True, actions=True, repair=False, keepna=True,
                    group_by="column", multi_level_index=True, ignore_tz=True,
                    threads=False, progress=False, timeout=10,
                )
                if all(
                    (field, ticker) in raw and raw[field, ticker].notna().any()
                    for ticker in tickers for field in ("Open", "Close")
                ):
                    break
            else:
                raise RuntimeError("Yahoo Finance returned missing price histories")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cached = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
        with NamedTemporaryFile(dir=folder, suffix=".csv", delete=False) as temporary:
            temporary.write(cached)
        Path(temporary.name).replace(cache_file)

    header, csv = cached.split(b"\n", maxsplit=1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError("Missing fetch timestamp in Yahoo CSV")
    fetched_at = header[len(prefix):].decode()
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(io.BytesIO(csv), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, regime_index, start, end):
    dates = raw.index
    if (not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique
            or not dates.is_monotonic_increasing):
        raise ValueError("Expected unique, chronological Yahoo trading dates")
    funds = [ticker for ticker in tickers if ticker != regime_index]
    any_fund_price = raw["Close"][funds].notna().any(axis=1)
    calendar = dates[any_fund_price & (dates >= start) & (dates <= end)]
    if (len(calendar) == 0 or calendar[0] > start + pd.Timedelta(days=7)
            or calendar[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance history does not cover the requested dates")
    opened = raw["Open"].loc[calendar, tickers]
    closed = raw["Close"].loc[calendar, tickers]
    for frame in (opened, closed):
        values = frame.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Missing or invalid price on an ETF trading session")
    return opened, closed


def scenario_probabilities(bull, matching, prior):
    """Estimate the next common state, then distribute its mass over scenarios."""
    if bull.all() or not bull.any():
        return np.full(len(bull), 1 / len(bull))
    bull_probability = (bull[matching].sum() + prior * bull.mean()) / (matching.sum() + prior)
    return np.where(bull, bull_probability / bull.sum(), (1 - bull_probability) / (~bull).sum())


def best_response(asset, peers, log_probability, own_scale, peer_scale):
    # The sign of this weighted return is the sign of the utility derivative.
    def marginal_utility(fraction):
        exponent = log_probability + peer_scale * peers - own_scale * fraction * asset
        return np.exp(exponent - exponent.max()) @ asset

    if marginal_utility(0.0) <= 0:
        return 0.0
    if marginal_utility(1.0) >= 0:
        return 1.0
    return brentq(marginal_utility, 0.0, 1.0, xtol=1e-11)


def equilibrium(scenarios, probability, risk_aversion, competition_weight):
    """Solve for bounded sector fractions by iterating simultaneous best responses."""
    n_agents = scenarios.shape[1]
    peer_scale = risk_aversion * competition_weight / n_agents
    own_scale = risk_aversion - peer_scale
    log_probability = np.log(probability)
    fractions = np.zeros(n_agents)
    for _ in range(100):
        combined_payoff = scenarios @ fractions
        responses = np.array([
            best_response(asset, combined_payoff - fraction * asset,
                          log_probability, own_scale, peer_scale)
            for asset, fraction in zip(scenarios.T, fractions)
        ])
        if np.max(np.abs(responses - fractions)) < 1e-9:
            return fractions
        fractions = responses
    raise RuntimeError("Finite-agent best responses did not converge")


def monthly_targets(closed, settings, first_day):
    sectors = settings["universe"]
    defensive = settings["defensive"]
    benchmark = settings["benchmark"]
    horizon = settings["scenario_horizon_sessions"]
    lookback = settings["lookback_sessions"]
    lag = settings["signal_lag_sessions"]
    regime_lag = settings["regime_lag_sessions"]
    threshold = settings["vix_threshold"]
    vix = closed[settings["regime_index"]].shift(regime_lag)
    start_vix = vix.shift(horizon)
    prices = closed[[*sectors, defensive, benchmark]]
    gross = prices / prices.shift(horizon)
    relative = (gross[sectors].div(gross[defensive], axis=0) - 1).to_numpy()
    bull = (gross[benchmark] > 1).to_numpy()

    dates = closed.index
    months = dates.to_period("M")
    first_sessions = np.flatnonzero(np.r_[True, months[1:] != months[:-1]])
    targets = {}
    for fill in first_sessions:
        if dates[fill] < first_day:
            continue
        signal = fill - lag
        first_end = signal - lookback + 1
        rows = slice(first_end, signal + 1)
        if first_end < horizon + regime_lag:
            raise ValueError(f"Insufficient history before {dates[fill].date()}")
        matching = (start_vix.iloc[rows].to_numpy() > threshold) == (vix.iloc[signal] > threshold)
        probability = scenario_probabilities(bull[rows], matching, settings["regime_prior_observations"])
        sector_weights = equilibrium(
            relative[rows], probability, settings["risk_aversion"], settings["competition_weight"],
        ) / len(sectors)
        targets[dates[fill]] = np.r_[sector_weights, max(0.0, 1 - sector_weights.sum())]
    return targets


def rebalance(positions, open_value, weights, friction):
    """Fund the target from opening proceeds, including costs and slippage."""
    if np.any(weights < 0) or weights.sum() > 1 + 1e-12:
        raise ValueError("Target is outside the long-only cash budget")

    def cash_left(target_value):
        new_positions = weights * target_value
        fees = friction * np.abs(new_positions - positions).sum()
        return open_value - fees - new_positions.sum()

    # Use the feasible side of the root, including for fully invested targets.
    lower, upper = 0.0, open_value
    for _ in range(48):
        midpoint = (lower + upper) / 2
        if cash_left(midpoint) >= 0:
            lower = midpoint
        else:
            upper = midpoint
    new_positions = weights * lower
    traded = np.abs(new_positions - positions)
    return new_positions, cash_left(lower), traded


def simulate(opened, closed, targets, friction):
    opening = opened.to_numpy()
    closing = closed.to_numpy()
    positions = np.zeros(opening.shape[1])
    cash, previous_value = 1.0, 1.0
    rows = []
    for day, date in enumerate(opened.index):
        if day:
            positions *= opening[day] / closing[day - 1]
        open_value = cash + positions.sum()
        turnover, n_trades = 0.0, 0
        if date in targets:
            positions, cash, traded = rebalance(positions, open_value, targets[date], friction)
            turnover = traded.sum() / open_value
            n_trades = int(np.count_nonzero(traded > open_value * 1e-9))
        positions *= closing[day] / opening[day]
        value = cash + positions.sum()
        rows.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=opened.index, columns=["return", "turnover", "n_trades"])


def friction_rate(settings):
    cost, slippage = settings["cost_bps"], settings["slippage_bps"]
    rate = (cost + slippage) / 10_000
    if cost < 0 or slippage < 0 or not 0 <= rate < 1:
        raise ValueError("Invalid transaction cost or slippage")
    return rate


def backtest(opened, closed, settings, first_day):
    if (min(settings["signal_lag_sessions"], settings["regime_lag_sessions"],
            settings["lookback_sessions"], settings["scenario_horizon_sessions"],
            settings["regime_prior_observations"], settings["risk_aversion"]) <= 0
            or not 0 <= settings["competition_weight"] <= 1):
        raise ValueError("Invalid signal, scenario or game parameters")
    tickers = [*settings["universe"], settings["defensive"]]
    targets = monthly_targets(closed, settings, first_day)
    return simulate(
        opened.loc[first_day:, tickers], closed.loc[first_day:, tickers], targets, friction_rate(settings),
    )


def metrics(daily_results, baseline):
    returns = daily_results["return"].to_numpy()
    count = len(returns)
    if count < 2:
        raise ValueError("A reporting period needs at least two sessions")
    if not daily_results.index.equals(baseline.index):
        raise ValueError("Mismatched performance and BIL dates")
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    daily_vol = returns.std(ddof=1)
    excess = returns - baseline.to_numpy()
    excess_vol = excess.std(ddof=1)
    annual_factor = np.sqrt(252)
    return {
        "cagr": float(growth[-1] ** (252 / count) - 1),
        "ann_vol": float(daily_vol * annual_factor),
        "sharpe": float(returns.mean() / daily_vol * annual_factor) if daily_vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annual_factor) if excess_vol else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start, first_day, split, last_day = (
        pd.Timestamp(settings[key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < first_day < split < last_day:
        raise ValueError("Expected warm-up, start, IS end and final date in order")
    defensive, benchmark = settings["defensive"], settings["benchmark"]
    tickers = [*settings["universe"], defensive, benchmark, settings["regime_index"]]
    if len(tickers) < 5 or len(set(tickers)) != len(tickers):
        raise ValueError("Expected distinct assets, with at least two sectors")
    raw, fetched_at = fetch_raw(tickers, data_start, last_day)
    opened, closed = prepare_prices(raw, tickers, settings["regime_index"], data_start, last_day)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return Open and Close")
    bil = closed[defensive].pct_change().loc[first_day:]
    first_session = bil.index[0]
    bil.iloc[0] = closed.loc[first_session, defensive] / opened.loc[first_session, defensive] - 1

    official_is = backtest(opened.loc[:split], closed.loc[:split], settings, first_day)
    in_sample = metrics(official_is, bil.loc[:split])
    print("ROBUSTNESS (IS only)")
    trials = 1
    for variant in settings["robustness"]:
        alternative = backtest(opened.loc[:split], closed.loc[:split], settings | variant, first_day)
        print(variant["name"], json.dumps(metrics(alternative, bil.loc[:split]), allow_nan=False))
        trials += 1

    official = backtest(opened, closed, settings, first_day)
    pd.testing.assert_frame_equal(official.loc[:split], official_is, check_exact=True)
    spy = simulate(
        opened.loc[first_day:, [benchmark]], closed.loc[first_day:, [benchmark]],
        {first_session: np.ones(1)}, friction_rate(settings),
    )
    results = {
        "strategy": settings["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        "is": in_sample,
        "oos": metrics(official.loc[official.index > split], bil.loc[bil.index > split]),
        "full": metrics(official, bil),
        "benchmark": metrics(spy, bil),
    }
    if min(results[period]["n_trades"] for period in ("is", "oos")) == 0:
        raise RuntimeError("The official specification did not generate trades in both periods")
    for key in ("is", "oos", "full", "benchmark"):
        print(f"{key.upper()}: {json.dumps(results[key], allow_nan=False)}")
    print("BENCHMARK_SYMBOL:", benchmark)
    print("LOOK_AHEAD_SELF_CHECK: close-to-open lag, lagged VIX, adjusted price ratios, exact IS prefix")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测 · 待审查")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

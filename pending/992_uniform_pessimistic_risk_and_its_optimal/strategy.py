"""Rolling empirical uniform pessimistic risk on US sector ETFs.

Paper: Uniform Pessimistic Risk and its Optimal Portfolio, Sungchul Hong and
Jong-June Jeon (2023; v3 revised 2024), https://arxiv.org/abs/2303.07158
(CC BY-NC-SA 4.0). The first version, https://arxiv.org/abs/2303.07158v1
(CC BY-NC-SA 4.0), links https://github.com/chulhongsung/UPR (HTTP 404,
license unknown). Implemented independently from the mathematical definition.
Open-source references, consulted for ideas:
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py (MIT)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/OwaWeights.py (BSD-3-Clause)
Data source: https://finance.yahoo.com/ via yfinance, daily ETF prices and distributions.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
import yaml


# --- DATA FETCH (network) ---
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from tempfile import NamedTemporaryFile, TemporaryDirectory

import yfinance as yf


def load_raw_prices(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request = ",".join(sorted(tickers)) + f"|{start}|{end}"
    cache_path = cache_dir / f"yahoo_daily_{sha256(request.encode()).hexdigest()[:16]}.csv"
    if not cache_path.exists():
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as library_cache:
            yf.set_tz_cache_location(library_cache)
            downloaded = yf.download(
                tickers,
                start=start,
                end=end,
                interval="1d",
                auto_adjust=False,
                actions=True,
                ignore_tz=True,
                multi_level_index=True,
                threads=False,
                progress=False,
                timeout=10,
            )
        if downloaded is None or downloaded.empty or downloaded["Close"].isna().any().any():
            raise RuntimeError("Yahoo did not return a complete set of daily ETF bars")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = downloaded.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            temporary.write(csv_bytes)
        Path(temporary.name).replace(cache_path)

    stamp, csv_bytes = cache_path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not stamp.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_path}")
    fetched_at = stamp[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, start, end):
    if not isinstance(raw.index, pd.DatetimeIndex):
        raise ValueError("Expected daily dates in the Yahoo data")
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected uniquely dated bars in chronological order")
    if raw.index.empty or (raw.index[0] - pd.Timestamp(start)).days > 7:
        raise ValueError("Yahoo data do not cover the requested warm-up start")
    if raw.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=7):
        raise ValueError("Yahoo data do not cover the requested backtest end")

    opening = raw["Open"].loc[:, tickers]
    closing = raw["Close"].loc[:, tickers]
    distributions = raw["Dividends"].loc[:, tickers]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers, fill_value=0)
    for field in (opening, closing, distributions):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("Incomplete Yahoo bars or distributions")
    if (opening <= 0).any().any() or (closing <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Invalid prices or distributions")
    gross_returns = (closing + distributions) / closing.shift(1)
    return opening, closing, distributions, gross_returns


def spectral_weights(observations, eta):
    """Integrate -log(max(u, eta)) over the bins of the empirical quantile."""
    edges = np.linspace(0.0, 1.0, observations + 1)
    distortion = (
        edges * (1 - np.log(np.maximum(edges, eta))) - np.minimum(edges, eta)
    ) / (1 - eta)
    return np.diff(distortion)


def minimize_upr(history, rank_weights, equal_weights):
    # Use basis points for the LP. The return target is the trailing equal-weight mean.
    scenarios = history * 10_000
    mean_returns = scenarios.mean(axis=0)
    equalities = np.vstack([np.r_[np.ones_like(equal_weights), 0], np.r_[mean_returns, 0]])
    targets = [1.0, mean_returns @ equal_weights]
    objective = np.r_[np.zeros_like(equal_weights), 1]
    bounds = [(0, 1)] * len(equal_weights) + [(None, None)]

    # Descending rank weights pair with the worst returns first. By rearrangement,
    # the resulting loss is the maximum over permutations, a convex function of weights.
    # Each cut adds the worst permutation at the current solution to the risk epigraph.
    weights = equal_weights
    lower_bound = -np.inf
    cuts = []
    for _ in range(200):
        order = np.argsort(scenarios @ weights, kind="stable")
        loss_coefficients = -rank_weights @ scenarios[order]
        if loss_coefficients @ weights - lower_bound <= 0.0001:
            return weights
        cuts.append(np.r_[loss_coefficients, -1])
        result = linprog(
            objective,
            A_ub=cuts,
            b_ub=np.zeros(len(cuts)),
            A_eq=equalities,
            b_eq=targets,
            bounds=bounds,
            method="highs",
            options={"time_limit": 2.0},
        )
        if not result.success:
            raise RuntimeError(f"UPR fit failed: {result.message}")
        weights = result.x[:-1]
        lower_bound = result.fun
    raise RuntimeError("UPR fit exceeded its cut limit")


def rebalance(positions, cash, opening, target_weights, friction):
    open_values = positions * opening
    opening_value = open_values.sum() + cash
    desired_change = opening_value * target_weights - open_values
    desired_change[np.abs(desired_change) < opening_value * 1e-10] = 0.0
    sales = np.maximum(-desired_change, 0)
    cash += sales.sum() * (1 - friction)

    purchases = np.maximum(desired_change, 0)
    requested_cash = purchases.sum() * (1 + friction)
    if requested_cash > cash:
        purchases *= cash / requested_cash
    cash -= purchases.sum() * (1 + friction)
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance exceeded the available cash")
    positions = (open_values - sales + purchases) / opening
    gross_turnover = (sales.sum() + purchases.sum()) / opening_value
    trades = np.count_nonzero(sales + purchases)
    return positions, max(cash, 0.0), gross_turnover, trades


def backtest(opening, closing, distributions, log_returns, settings, end, *, equal_weight=False):
    first = opening.index.searchsorted(settings["backtest_start"])
    last = opening.index.searchsorted(end, side="right")
    lookback = settings["lookback_sessions"]
    lag = settings["signal_lag_sessions"]
    if first < lookback + lag or last <= first:
        raise ValueError("Insufficient warm-up or backtest sessions")

    opens = opening.to_numpy()
    closes = closing.to_numpy()
    payments = distributions.to_numpy()
    scenarios = log_returns.to_numpy()
    asset_count = opening.shape[1]
    equal_weights = np.full(asset_count, 1 / asset_count)
    rank_weights = spectral_weights(lookback, settings["tail_cutoff"])
    friction = (settings["cost_bps"] + settings["slippage_bps"]) / 10_000
    interval = settings["rebalance_sessions"]
    positions = np.zeros(asset_count)
    cash = previous_value = 1.0
    rows = []
    for day in range(first, last):
        # Only shares held before the ex-date open earn this distribution.
        distribution_cash = positions @ payments[day]
        turnover = 0.0
        trades = 0
        if (day - first) % interval == 0:
            signal = day - lag
            history = scenarios[signal - lookback + 1:signal + 1]
            weights = equal_weights if equal_weight else minimize_upr(history, rank_weights, equal_weights)
            positions, cash, turnover, trades = rebalance(positions, cash, opens[day], weights, friction)
        cash += distribution_cash
        value = cash + positions @ closes[day]
        rows.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=opening.index[first:last], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if returns.size < 2:
        raise ValueError("A metrics period needs at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualization = 252
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (annualization / returns.size) - 1),
        "ann_vol": float(vol * np.sqrt(annualization)),
        "sharpe": float(np.sqrt(annualization) * returns.mean() / vol) if vol > 0 else None,
        "sharpe_excess": float(np.sqrt(annualization) * excess.mean() / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annualization),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, oos_start):
    is_session = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_session], risk_free),
        "oos": metrics(daily_results.loc[~is_session], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = settings["universe"]
    risk_free_ticker = settings["risk_free_ticker"]
    tickers = [*universe, risk_free_ticker]
    start = settings["data_start"]
    end = settings["backtest_end"]
    split = pd.Timestamp(settings["oos_start"])
    window = settings["lookback_sessions"]
    alternative_windows = settings["robustness"]["lookback_sessions"]
    multiplier = settings["robustness"]["friction_multiplier"]
    dates = [pd.Timestamp(date) for date in [start, settings["backtest_start"], split, end]]
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Expected ordered warm-up, backtest, OOS and end dates")
    if len(universe) < 2 or len(set(tickers)) != len(tickers):
        raise ValueError("Expected distinct tickers for the universe and risk-free series")
    if min([window, *alternative_windows]) < 2 or settings["signal_lag_sessions"] < 1:
        raise ValueError("Expected lookbacks of at least two sessions and a positive signal lag")
    if settings["rebalance_sessions"] < 1 or not 0 < settings["tail_cutoff"] < 1:
        raise ValueError("Expected a positive rebalance interval and a tail cutoff in (0, 1)")
    if (min(settings["cost_bps"], settings["slippage_bps"]) < 0
            or not 1 < multiplier
            or multiplier * (settings["cost_bps"] + settings["slippage_bps"]) >= 10_000):
        raise ValueError("Invalid cost, slippage or robustness multiplier")

    raw, fetched_at = load_raw_prices(tickers, start, (dates[3] + pd.Timedelta(days=1)).date().isoformat())
    opening, closing, distributions, gross_returns = prepare_prices(raw, tickers, start, end)
    risk_free = gross_returns[risk_free_ticker] - 1
    prices = (opening[universe], closing[universe], distributions[universe], np.log(gross_returns[universe]))
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC, explicit ex-date cash distributions")

    print("ROBUSTNESS (IS only)")
    variants = [
        (f"lookback_sessions={lookback}", {**settings, "lookback_sessions": lookback})
        for lookback in alternative_windows
    ]
    variants.append((f"friction_multiplier={multiplier:g}", {
        **settings,
        "cost_bps": settings["cost_bps"] * multiplier,
        "slippage_bps": settings["slippage_bps"] * multiplier,
    }))
    is_prices = tuple(series.loc[series.index < split] for series in prices)
    is_risk_free = risk_free.loc[risk_free.index < split]
    is_end = is_risk_free.index[-1]
    for label, variant in variants:
        sensitivity = backtest(*is_prices, variant, is_end)
        print(f"  {label} {json.dumps(metrics(sensitivity, is_risk_free), allow_nan=False)}")

    official = backtest(*prices, settings, end)
    reference = backtest(*prices, settings, end, equal_weight=True)
    periods = period_metrics(official, risk_free, split)
    benchmark = period_metrics(reference, risk_free, split)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("Expected fills in both evaluation periods")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for name in periods:
        print(f"{name.upper()} {json.dumps(periods[name], allow_nan=False)}")
        print(f"BENCHMARK {name.upper()} {json.dumps(benchmark[name], allow_nan=False)}")
    results = {
        "strategy": settings["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        **periods,
        "benchmark": {"name": "equal_weight_sector_etfs", **benchmark["full"]},
    }
    print("STATUS: 已回测（待审）")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

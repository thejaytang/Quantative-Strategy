"""Cross-asset historical VaR overlay on an SPY core.

Data source: Yahoo Finance (finance.yahoo.com, via yfinance).
Paper: Risk-aware Trading Portfolio Optimization (2025), CC BY 4.0.
https://arxiv.org/abs/2503.04662
References (ideas only, independent implementation):
PyPortfolioOpt EfficientCVaR, MIT.
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
Cvxportfolio transaction costs, GPL-3.0-or-later.
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
from itertools import islice, product
import json
import math
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml


ANNUAL_SESSIONS = 252
RUN_BUDGET_SECONDS = 12 * 60


# --- DATA FETCH (network) ---
def fetch_data(symbols, history_start, end, deadline):
    cache_dir = Path("data_cache")
    cache_path = cache_dir / f"yahoo_{history_start:%Y%m%d}_{end:%Y%m%d}_{'-'.join(symbols)}.csv"
    required = pd.MultiIndex.from_product([("Open", "Close", "Dividends", "Stock Splits"), symbols])

    if not cache_path.exists():
        from curl_cffi.requests import Session
        import yfinance as yf

        class FinanceSession(Session):
            def request(self, method, url, **kwargs):
                allowed = (
                    "https://finance.yahoo.com/",
                    "https://query1.finance.yahoo.com/",
                    "https://query2.finance.yahoo.com/",
                )
                if not url.startswith(allowed):
                    raise PermissionError("Use only Yahoo Finance data hosts")
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError("Yahoo Finance fetch budget exceeded")
                kwargs["timeout"] = min(kwargs.get("timeout") or 8.0, remaining, 8.0)
                kwargs["allow_redirects"] = False
                return super().request(method, url, **kwargs)

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as yf_cache, FinanceSession(impersonate="chrome") as session:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                list(symbols),
                start=history_start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                group_by="column",
                auto_adjust=False,
                actions=True,
                keepna=True,
                repair=False,
                ignore_tz=True,
                threads=False,
                progress=False,
                timeout=8.0,
                session=session,
            )
        if raw is None or raw.empty or raw.reindex(columns=required).isna().any().any():
            raise RuntimeError("Yahoo Finance returned incomplete daily price or action data")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
            temp.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            temp.write(csv_bytes)
        Path(temp.name).replace(cache_path)

    with cache_path.open("rb") as source:
        prefix = b"# fetched_at="
        header = source.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_path}")
        fetched_at = header[len(prefix):].decode("ascii")
        datetime.fromisoformat(fetched_at)
        raw_bytes = source.read()
    raw = pd.read_csv(BytesIO(raw_bytes), header=[0, 1], index_col=0)
    raw.index = pd.to_datetime(raw.index, errors="raise")
    if raw.empty or raw.reindex(columns=required).isna().any().any():
        raise ValueError(f"Incomplete cached price or action data in {cache_path}")
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    var_tail_probability: float
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class PriceData:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray


def prepare_prices(raw, symbols):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo dates must be unique and increasing")
    opens = raw["Open"].loc[:, list(symbols)].to_numpy(dtype=float)
    closes = raw["Close"].loc[:, list(symbols)].to_numpy(dtype=float)
    distributions = raw["Dividends"].loc[:, list(symbols)].to_numpy(dtype=float, copy=True)
    if "Capital Gains" in raw.columns:
        distributions += raw["Capital Gains"].reindex(columns=symbols, fill_value=0).to_numpy(dtype=float)
    if not (np.isfinite(opens).all() and np.isfinite(closes).all() and np.isfinite(distributions).all()):
        raise ValueError("Nonfinite price or distribution")
    if (opens <= 0).any() or (closes <= 0).any() or (distributions < 0).any():
        raise ValueError("Prices must be positive and distributions nonnegative")

    # Yahoo historical Open and Close already reflect splits. No future split schedule
    # or same-day Adj Close factor is used for fills. Units have that same split basis.
    returns = np.full_like(closes, np.nan)
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1
    return PriceData(raw.index, opens, closes, distributions, returns)


def build_candidates(model, n_overlays):
    step = model["weight_step_pct"]
    total = model["max_overlay_pct"]
    single = model["max_single_overlay_pct"]
    if not 1 <= step <= single <= total < 100 or total % step or single % step:
        raise ValueError("Overlay percentage caps must be exact multiples of a positive step")
    grid = range(single // step + 1)
    if len(grid) ** n_overlays > 100_000:
        raise ValueError("Overlay grid is too large for the configured run budget")
    budget = total // step
    feasible = (units for units in product(grid, repeat=n_overlays) if sum(units) <= budget)
    overlays = np.array(list(islice(feasible, 10_001)), dtype=float) * (step / 100)
    if len(overlays) > 10_000:
        raise ValueError("Too many eligible overlays for the configured run budget")
    return np.column_stack((1 - overlays.sum(axis=1), overlays))


def choose_target(window, prev_weights, candidates, factor_indices, beta_limits, amortization, spec):
    # The last column is BIL, which is used as a cash return proxy only.
    asset_returns = window[:, :-1]
    excess = asset_returns - window[:, -1:]
    factors = excess[:, factor_indices]
    centered_factors = factors - factors.mean(axis=0)
    centered_excess = excess - excess.mean(axis=0)
    betas = np.linalg.lstsq(centered_factors, centered_excess, rcond=None)[0].T
    beta_changes = (candidates - candidates[0]) @ betas
    allowed = np.all(np.abs(beta_changes) <= beta_limits + 1e-12, axis=1)
    eligible = candidates[allowed]

    # Contract the small asset dimension without starting a BLAS worker pool.
    scenarios = np.einsum("ca,sa->cs", eligible, asset_returns)
    kth = math.ceil(spec.var_tail_probability * len(window)) - 1
    losses = np.maximum(0.0, -np.partition(scenarios, kth, axis=1)[:, kth])
    # The zero overlay remains feasible by construction.
    acceptable = losses <= losses[0] + 1e-12
    eligible = eligible[acceptable]
    daily_cost = spec.friction * np.abs(eligible - prev_weights).sum(axis=1) / amortization
    expected_excess = eligible @ excess.mean(axis=0) - daily_cost
    net_tail_loss = losses[acceptable] + daily_cost

    # The ratio ranks negative premia perversely. If the whole feasible set has
    # nonpositive net premia, minimize the tail loss including estimated costs.
    if expected_excess.max() <= 0:
        return eligible[np.argmin(net_tail_loss)]
    score = expected_excess / np.maximum(net_tail_loss, 1e-12)
    return eligible[np.argmax(score)]


def fill_at_open(positions, cash, open_prices, target, friction):
    before = positions * open_prices
    available = cash + before.sum()

    # Solve for the largest affordable post-cost investment. Both sales and
    # purchases pay friction on their open-price notionals.
    low, high = 0.0, available
    for _ in range(48):
        trial = (low + high) / 2
        desired = trial * target
        fee = friction * np.abs(desired - before).sum()
        if desired.sum() + fee <= available:
            low = trial
        else:
            high = trial
    after = low * target
    trade_values = np.abs(after - before)
    gross = trade_values.sum()
    cash = available - (after.sum() + friction * gross)
    if cash < 0:
        raise RuntimeError("Opening fills exceeded available cash")
    n_trades = int(np.count_nonzero(trade_values > 1e-10 * available))
    return after / open_prices, cash, gross / available, n_trades


def backtest(prices, start, end, candidates, factor_indices, beta_limits, model, execution, spec, deadline,
             *, benchmark=False):
    first = prices.dates.searchsorted(start)
    stop = prices.dates.searchsorted(end, side="right")
    if first < spec.lookback_sessions or stop <= first:
        raise ValueError("Insufficient warm-up or evaluation observations")

    core = candidates[0]
    positions = np.zeros_like(core)
    cash = 1.0
    receivables = deque()
    receivable_value = 0.0
    prev_value = cash
    pending = {}
    daily_results = []
    lag = execution["signal_lag_sessions"]
    cash_delay = pd.Timedelta(days=execution["distribution_cash_delay_days"])

    for i in range(first, stop):
        if monotonic() >= deadline:
            raise TimeoutError("Backtest run budget exceeded")
        date = prices.dates[i]
        while receivables and receivables[0][0] <= date:
            _, payment = receivables.popleft()
            cash += payment
            receivable_value -= payment

        overnight_positions = positions
        target = core if i == first else pending.pop(i, None)
        turnover, n_trades = 0.0, 0
        if target is not None:
            positions, cash, turnover, n_trades = fill_at_open(
                positions, cash, prices.opens[i, :-1], target, spec.friction,
            )

        # The ex-date entitlement belongs to the positions carried into the
        # session. It is marked after the close and unavailable for open fills.
        distribution = float(overnight_positions @ prices.distributions[i, :-1])
        if distribution:
            receivables.append((date + cash_delay, distribution))
            receivable_value += distribution
        marked_positions = positions * prices.closes[i, :-1]
        investable = cash + marked_positions.sum()
        value = investable + receivable_value
        bil_return = prices.returns[i, -1]
        if i == first:
            bil_return = prices.closes[i, -1] / prices.opens[i, -1] - 1
        daily_results.append((value / prev_value - 1, bil_return, turnover, n_trades))
        prev_value = value

        first_session = date.month != prices.dates[i - 1].month
        if first_session:
            target = core
            if not benchmark:
                target = choose_target(
                    prices.returns[i + 1 - spec.lookback_sessions:i + 1],
                    marked_positions / investable,
                    candidates,
                    factor_indices,
                    beta_limits,
                    model["cost_amortization_sessions"],
                    spec,
                )
            pending[i + lag] = target

    return pd.DataFrame(
        daily_results,
        index=prices.dates[first:stop],
        columns=["return", "bil_return", "turnover", "n_trades"],
    )


def metrics(daily_results):
    if len(daily_results) < 2:
        raise ValueError("Each reported period must contain at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["bil_return"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    root_year = math.sqrt(ANNUAL_SESSIONS)
    return {
        "cagr": float(growth[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1),
        "ann_vol": float(vol * root_year),
        "sharpe": float(root_year * returns.mean() / vol) if vol else 0.0,
        "sharpe_excess": float(root_year * excess.mean() / excess_vol) if excess_vol else 0.0,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    deadline = monotonic() + RUN_BUDGET_SECONDS
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    assets = (universe["core"], *universe["overlay"])
    symbols = (*assets, universe["risk_free"])
    if len(set(symbols)) != len(symbols) or not all(re.fullmatch(r"[A-Z][A-Z0-9]{0,5}", s) for s in symbols):
        raise ValueError("Use distinct U.S. ETF symbols for assets and the BIL return proxy")
    if symbols[-1] != "BIL" or not universe["overlay"]:
        raise ValueError("BIL and at least one overlay asset are required")
    factor_limits = universe["factor_beta_limits"]
    factor_indices = [assets.index(symbol) for symbol in factor_limits]
    beta_limits = np.array(list(factor_limits.values()), dtype=float)
    if not len(beta_limits) or not np.isfinite(beta_limits).all() or (beta_limits < 0).any():
        raise ValueError("Specify finite, nonnegative limits on factor beta changes")

    dates = config["dates"]
    history_start, start, is_end, end = (pd.Timestamp(dates[k]) for k in ("history_start", "start", "is_end", "end"))
    if not history_start < start < is_end < end < pd.Timestamp.now(tz="America/New_York").normalize().tz_localize(None):
        raise ValueError("Use ordered dates and an end date before the current U.S. session")
    model = config["model"]
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1 or execution["distribution_cash_delay_days"] < 1:
        raise ValueError("Require at least one session of signal lag and positive distribution cash delay")
    if model["cost_amortization_sessions"] <= 0:
        raise ValueError("Cost amortization sessions must be positive")

    official = Specification(model["lookback_sessions"], model["var_tail_probability"], execution["cost_bps"], execution["slippage_bps"])
    settings = config["robustness"]
    variants = {
        f"lookback_{days}": replace(official, lookback_sessions=days)
        for days in settings["lookback_sessions"]
    }
    variants["alternative_var_tail"] = replace(official, var_tail_probability=settings["var_tail_probability"])
    variants["higher_friction"] = replace(
        official, cost_bps=settings["stressed_cost_bps"], slippage_bps=settings["stressed_slippage_bps"],
    )
    for spec in (official, *variants.values()):
        if not isinstance(spec.lookback_sessions, int) or spec.lookback_sessions < 2:
            raise ValueError("Specify a lookback of at least two sessions")
        if not 0 < spec.var_tail_probability < 0.5:
            raise ValueError("Specify a VaR tail probability between 0 and 0.5")
        if min(spec.cost_bps, spec.slippage_bps) < 0 or not 0 <= spec.friction < 1:
            raise ValueError("Execution friction must be nonnegative and below 100%")

    candidates = build_candidates(model, len(assets) - 1)
    raw, fetched_at = fetch_data(symbols, history_start, end, min(deadline, monotonic() + 180))
    prices = prepare_prices(raw, symbols)
    if prices.dates[-1] < end - pd.Timedelta(days=4):
        raise ValueError("The Yahoo Finance snapshot ends before the requested sample")
    args = (candidates, factor_indices, beta_limits, model, execution)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-normalized OHLC, yfinance auto_adjust=False, explicit cash distributions")
    print(f"ELIGIBLE_WEIGHT_VECTORS: {len(candidates)}")

    # Variants only receive a pre-OOS slice and never replace the official specification.
    stop_is = prices.dates.searchsorted(is_end, side="right")
    in_sample_prices = PriceData(
        prices.dates[:stop_is], prices.opens[:stop_is], prices.closes[:stop_is],
        prices.distributions[:stop_is], prices.returns[:stop_is],
    )
    print("ROBUSTNESS (IS only)")
    tried = {official}
    for name, spec in variants.items():
        if spec in tried:
            continue
        variant = backtest(in_sample_prices, start, is_end, *args, spec, deadline)
        tried.add(spec)
        print(f"{name}: {json.dumps(metrics(variant), allow_nan=False)}")

    official_daily = backtest(prices, start, end, *args, official, deadline)
    benchmark_daily = backtest(prices, start, end, *args, official, deadline, benchmark=True)
    in_sample = official_daily.loc[:is_end]
    out_of_sample = official_daily.loc[official_daily.index > is_end]
    if int(out_of_sample["n_trades"].sum()) == 0 or not (official_daily["n_trades"] > 1).any():
        raise RuntimeError("The official run did not generate overlay trades and OOS fills")

    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official_daily.index[0].date().isoformat(),
            "end": official_daily.index[-1].date().isoformat(),
            "is_end": in_sample.index[-1].date().isoformat(),
            "oos_start": out_of_sample.index[0].date().isoformat(),
        },
        "is": metrics(in_sample),
        "oos": metrics(out_of_sample),
        "full": metrics(official_daily),
        "benchmark": metrics(benchmark_daily),
    }
    benchmark_label = f"BENCHMARK {assets[0]}"
    for label, key in (("IS", "is"), ("OOS", "oos"), ("FULL", "full"), (benchmark_label, "benchmark")):
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print(f"{benchmark_label} IS: {json.dumps(metrics(benchmark_daily.loc[:is_end]), allow_nan=False)}")
    print(f"{benchmark_label} OOS: {json.dumps(metrics(benchmark_daily.loc[benchmark_daily.index > is_end]), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(tried)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

"""Cash-constrained myopic allocation with scalar BEKK risk forecasts.

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
Paper: Papanicolaou, Fu, Krishnamurthy and Khorrami (2023).
arXiv non-exclusive distribution license: https://arxiv.org/abs/2301.10869
Full text: https://arxiv.org/pdf/2301.10869

Read-only references. The strategy implementation was written independently.
mgarch: MIT in LICENSE, conflicting AFL-3.0 in README.
https://github.com/srivastavaprashant/mgarch
https://raw.githubusercontent.com/srivastavaprashant/mgarch/master/mgarch/mgarch.py
https://pypi.org/project/mgarch/
Cvxportfolio: GPL-3.0-or-later in source, GPLv3 on PyPI.
https://github.com/cvxgrp/cvxportfolio
https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/simulator.py
https://pypi.org/project/cvxportfolio/
Public rolling DCC tutorial (license unspecified):
https://github.com/ramith001/portfolio_optimization
https://raw.githubusercontent.com/ramith001/portfolio_optimization/main/portfolio_utils.py
Quantopian Markowitz research notebook (license unspecified):
https://github.com/quantopian/research_public/blob/master/research/Markowitz-Quantopian-Research.ipynb
QuantConnect tutorial (post license unspecified):
https://www.quantconnect.com/forum/discussion/3216/classical-asset-allocation-with-mean-variance-optimization/p1
yfinance cache API documentation (Apache-2.0):
https://github.com/ranaroussi/yfinance/blob/main/doc/source/advanced/caching.rst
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
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
WEIGHT_TOLERANCE = 1e-10


# --- DATA FETCH (network) ---
def fetch_raw_prices(config):
    symbols = list(dict.fromkeys([
        *config["universe"], config["benchmark"], config["risk_free_proxy"]
    ]))
    start = config["data_start"]
    end = (pd.Timestamp(config["end"]) + pd.Timedelta(days=1)).date().isoformat()
    key = json.dumps([symbols, start, end]).encode("utf-8")
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_path = cache_dir / f"yahoo_daily_{hashlib.sha256(key).hexdigest()[:16]}.csv"

    if not cache_path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as temporary_cache:
            yf.set_tz_cache_location(temporary_cache)
            raw = yf.download(
                symbols, start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, progress=False, threads=4, timeout=15,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily data")
        for symbol in symbols:
            if ("Open", symbol) not in raw or not raw["Open", symbol].notna().any():
                raise RuntimeError(f"Yahoo Finance did not supply daily data for {symbol}")
        calendar = raw["Close", config["benchmark"]].dropna().index
        if len(calendar) == 0 or calendar[-1] < pd.Timestamp(end) - pd.Timedelta(days=7):
            raise RuntimeError("Yahoo Finance returned an incomplete date range")
        for field in ("Open", "Close"):
            if raw[field].loc[calendar, symbols].isna().any().any():
                raise RuntimeError(f"Yahoo Finance prices are incomplete in {field}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary_file:
            temporary_file.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary_file.write(raw.to_csv().encode("utf-8"))
        Path(temporary_file.name).replace(cache_path)

    with cache_path.open("rb") as snapshot:
        header = snapshot.readline().decode("utf-8").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {cache_path}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(
            io.BytesIO(snapshot.read()), header=[0, 1], index_col=0,
            parse_dates=[0],
        )
    return raw, fetched_at
# --- END DATA FETCH ---


def prices_and_distributions(raw, symbols, benchmark):
    calendar = raw["Close", benchmark].dropna().index
    if not calendar.is_unique or not calendar.is_monotonic_increasing:
        raise ValueError("Daily observations must be ordered and unique")

    opens = raw["Open"].loc[calendar, symbols]
    closes = raw["Close"].loc[calendar, symbols]
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Invalid or missing Yahoo Finance opening or closing prices")

    fields = raw.columns.get_level_values(0)
    distributions = raw["Dividends"].loc[calendar, symbols].fillna(0.0)
    if "Capital Gains" in fields:
        gains = raw["Capital Gains"].reindex(index=calendar, columns=symbols).fillna(0.0)
        distributions = distributions + gains
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid Yahoo Finance cash distributions")
    return opens, closes, distributions


def forecast(window, model, shock_weights):
    mean = window.mean(axis=0)
    innovations = window - mean
    sample_covariance = innovations.T @ innovations / (len(window) - 1)
    shrinkage = model["covariance_shrinkage"]
    anchor = (1 - shrinkage) * sample_covariance + shrinkage * np.diag(np.diag(sample_covariance))

    # Unroll H_next = (1-a-b) * anchor + a * z*z' + b * H, starting at anchor.
    covariance = (1 - shock_weights.sum()) * anchor + innovations.T @ (shock_weights[:, None] * innovations)
    stress = np.clip(np.linalg.cond(covariance) / np.linalg.cond(anchor), 1.0, model["stress_cap"])
    mean += model["mean_shrinkage"] * (mean.mean() - mean)
    return mean * SESSIONS_PER_YEAR, covariance * SESSIONS_PER_YEAR, float(stress)


def choose_weights(before, mean, covariance, stress, model):
    penalty = model["turnover_penalty"] * stress
    risk = model["risk_aversion"] * covariance

    def objective(weights):
        change = weights - before
        return 0.5 * (weights @ risk @ weights + penalty * (change @ change)) - mean @ weights

    def gradient(weights):
        return risk @ weights + penalty * (weights - before) - mean

    cap = model["max_weight"]
    result = minimize(
        objective, np.minimum(before, cap), jac=gradient, method="SLSQP",
        bounds=[(0.0, cap)] * len(before),
        constraints=[{
            "type": "ineq", "fun": lambda weights: 1.0 - weights.sum(),
            "jac": lambda weights: -np.ones_like(weights),
        }],
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Allocation solver failed: {result.message}")
    weights = np.clip(result.x, 0.0, cap)
    return weights / max(1.0, weights.sum())


def fill_at_open(positions, cash, weights, charge):
    value = positions.sum() + cash
    change = value * weights - positions
    change[np.abs(change) < WEIGHT_TOLERANCE * value] = 0.0
    sales = np.maximum(-change, 0.0)
    cash += sales.sum() * (1.0 - charge)
    buys = np.maximum(change, 0.0)
    buy_cost = buys.sum() * (1.0 + charge)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash -= buys.sum() * (1.0 + charge)
    if cash < -WEIGHT_TOLERANCE * value:
        raise RuntimeError("Opening purchases exceeded available cash")

    traded = sales + buys
    return positions - sales + buys, max(0.0, cash), traded.sum() / value, int(np.count_nonzero(traded))


def simulate(opens, closes, distributions, config, passive=False):
    dates = closes.index
    start = dates.searchsorted(config["start"])
    if not 0 < start < len(dates):
        raise ValueError("The evaluation dates require a previous close and at least one session")

    charge = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    if not (0 <= config["cost_bps"] and 0 <= config["slippage_bps"] and charge < 1):
        raise ValueError("Invalid simulated costs")

    lag = config["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("The close-to-open signal lag must be at least one session")

    model = config["model"]
    lookback = model["lookback"]
    if not passive and not 2 <= lookback <= start:
        raise ValueError("The rolling window does not fit in the warm-up data")
    a, b = model["shock_weight"], model["persistence"]
    if not 0 <= a < 1 or not 0 <= b < 1 - a:
        raise ValueError("Scalar BEKK requires a nonnegative shock and persistence with a + b < 1")

    weeks = dates.to_period("W-FRI")
    previous_close = closes.shift(1)
    open_gap = (opens / previous_close).to_numpy()
    intraday = (closes / opens).to_numpy()
    distributions_per_dollar = (distributions / previous_close).to_numpy()
    total_returns = ((closes + distributions) / previous_close - 1.0).to_numpy()
    shock_weights = a * b ** np.arange(lookback - 1, -1, -1)

    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    pending = {start: np.ones(1)} if passive else {}
    rows = []
    for day in range(start, len(dates)):
        previous_positions = positions
        positions = previous_positions * open_gap[day]
        turnover, trades = 0.0, 0
        if day in pending:
            positions, cash, turnover, trades = fill_at_open(positions, cash, pending.pop(day), charge)

        positions *= intraday[day]
        cash += previous_positions @ distributions_per_dollar[day]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

        if not passive and weeks[day] != weeks[day - 1]:
            window = total_returns[day - lookback + 1:day + 1]
            mean, covariance, stress = forecast(window, model, shock_weights)
            pending[day + lag] = choose_weights(positions / value, mean, covariance, stress, model)

    return pd.DataFrame(rows, index=dates[start:], columns=["return", "turnover", "n_trades"])


def sharpe(returns):
    volatility = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility) if volatility > 0 else None


def metrics(daily_results, cash_proxy_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each reported period needs at least two sessions")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - cash_proxy_returns.loc[returns.index]),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    if not config["data_start"] < config["start"] < config["oos_start"] <= config["end"]:
        raise ValueError("Expected warm-up dates, then IS, then OOS")

    raw, fetched_at = fetch_raw_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False), cash distributions at ex-date close")

    universe = config["universe"]
    benchmark = config["benchmark"]
    proxy = config["risk_free_proxy"]
    market = prices_and_distributions(raw, [*universe, benchmark, proxy], benchmark)
    market = tuple(table.loc[config["data_start"]:config["end"]] for table in market)
    opens, closes, distributions = market
    proxy_returns = (closes[proxy] + distributions[proxy]) / closes[proxy].shift(1) - 1.0
    split = pd.Timestamp(config["oos_start"])

    in_sample = tuple(table.loc[table.index < split, universe] for table in market)
    print("ROBUSTNESS (IS only)")
    combinations = 0
    for variant in config["robustness"]:
        settings = {**config, **variant, "model": {**config["model"], **variant.get("model", {})}}
        results = simulate(*in_sample, settings)
        combinations += 1
        print(f"{variant['name']}: {json.dumps(metrics(results, proxy_returns), allow_nan=False)}")

    strategy_results = simulate(*(table[universe] for table in market), config)
    combinations += 1
    benchmark_results = simulate(*(table[[benchmark]] for table in market), config, passive=True)
    print(f"PARAM_COMBOS_TRIED: {combinations}")

    result = {
        "strategy": config["strategy"],
        "data_range": {
            "start": strategy_results.index[0].date().isoformat(),
            "end": strategy_results.index[-1].date().isoformat(),
            "oos_start": config["oos_start"],
        },
    }
    periods = {
        "is": strategy_results.index < split,
        "oos": strategy_results.index >= split,
        "full": slice(None),
    }
    for name, period in periods.items():
        result[name] = metrics(strategy_results.loc[period], proxy_returns)
        reference = metrics(benchmark_results.loc[period], proxy_returns)
        print(f"{name.upper()} strategy: {json.dumps(result[name], allow_nan=False)}")
        print(f"{name.upper()} {benchmark} buy-and-hold: {json.dumps(reference, allow_nan=False)}")
        if name == "full":
            result["benchmark"] = reference
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

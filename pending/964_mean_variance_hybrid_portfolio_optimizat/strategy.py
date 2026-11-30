"""Rolling exponential spectral-risk and mean-variance allocation for C380.

Paper: Mean-variance hybrid portfolio optimization with quantile-based risk measure.
Weiping Wu, Yu Lin, Jianjun Gao, Ke Zhou (2023).
https://arxiv.org/abs/2303.15830 (arXiv non-exclusive distribution license)
https://arxiv.org/pdf/2303.15830 (same license)
Data source: Yahoo Finance via yfinance, daily ETF prices and distributions.

Open-source references for methodology. No source code was copied.
Riskfolio-Lib ordered return statistics, BSD-3-Clause.
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
PyPortfolioOpt scenario-based EfficientCVaR, MIT.
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE
https://pypi.org/project/pyportfolioopt/
QuantConnect Mean CVaR forum example, no independent code license identified.
https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/
Quantopian plain mean-variance example, no repository code license identified.
https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py
"""

import json
import re
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
from datetime import datetime, timezone
from tempfile import NamedTemporaryFile, TemporaryDirectory

import yfinance as yf


def fetch_prices(tickers, start, end):
    """Return a raw Yahoo Finance table and the UTC timestamp of its download."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    names = "_".join(sorted(tickers))
    snapshot = cache_dir / f"yahoo_daily_{names}_{start}_{end}.csv"
    if not snapshot.exists():
        with TemporaryDirectory(prefix="yfinance-", dir=cache_dir) as provider_cache:
            yf.set_tz_cache_location(provider_cache)
            raw = yf.download(
                list(tickers),
                start=str(start),
                end=str(end),
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                rounding=False,
                ignore_tz=True,
                keepna=True,
                threads=False,
                progress=False,
                timeout=12,
            )
        if raw is None or raw.empty or raw["Close"].reindex(columns=tickers).isna().all().any():
            raise RuntimeError("Yahoo Finance returned no prices for at least one ETF")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance exposes a DataFrame. Preserve all of its original rows and columns.
        raw_csv = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".csv", delete=False) as staged:
            staged.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            staged.write(raw_csv)
        Path(staged.name).replace(snapshot)

    with snapshot.open("rb") as cached:
        stamp = cached.readline().decode("utf-8").strip()
        if not stamp.startswith("# fetched_at="):
            raise ValueError(f"Missing download timestamp in {snapshot.name}")
        fetched_at = stamp.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at


# --- END DATA FETCH ---


def price_inputs(raw, tickers):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be unique and sorted")
    opening = raw["Open"].loc[:, tickers]
    closing = raw["Close"].loc[:, tickers]
    if not np.isfinite(opening).all().all() or not np.isfinite(closing).all().all():
        raise ValueError("Missing or invalid opening or closing prices in the ETF panel")
    if (opening <= 0).any().any() or (closing <= 0).any().any():
        raise ValueError("Opening and closing prices must be positive")

    distributions = raw["Dividends"].loc[:, tickers].fillna(0.0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    if not np.isfinite(distributions).all().all() or (distributions < 0).any().any():
        raise ValueError("Invalid cash distribution in the ETF panel")

    # Yahoo Open, Close and distributions share the same split basis. The signal
    # adds the ex-date distribution to Close, without using Yahoo's Adj Close.
    total_returns = (closing + distributions) / closing.shift(1) - 1.0
    return opening, closing, distributions, total_returns


def allocation_grid(steps):
    """Enumerate three equity sleeves and a residual bill ETF sleeve."""
    weights = []
    for risky in product(range(steps + 1), repeat=3):
        remaining = steps - sum(risky)
        if remaining >= 0:
            weights.append((*risky, remaining))
    return np.asarray(weights, dtype=float) / steps


def target_weights(excess_returns, fill_sessions, model, lag, tail_measure="srm"):
    """Build monthly open targets from windows ending at the lagged close."""
    if lag < 1 or model["lookback_sessions"] < 2:
        raise ValueError("At least one session of lag and two returns are required")
    if not 1 <= model["grid_steps"] <= 30:
        raise ValueError("grid_steps must be between 1 and 30")
    if not 0 <= model["mean_shrinkage"] <= 1:
        raise ValueError("mean_shrinkage must be between zero and one")
    if min(model["variance_aversion"], model["tail_penalty"]) < 0:
        raise ValueError("Risk penalties must be nonnegative")

    lookback = model["lookback_sessions"]
    candidates = allocation_grid(model["grid_steps"])
    if tail_measure == "srm":
        decay = model["exponential_decay"]
        if decay <= 0:
            raise ValueError("exponential_decay must be positive")
        boundaries = np.linspace(0.0, 1.0, lookback + 1)
        spectrum_mass = -np.diff(np.exp(-decay * boundaries)) / -np.expm1(-decay)
    elif tail_measure == "var":
        tail_probability = model["var_tail_probability"]
        if not 0 < tail_probability < 1:
            raise ValueError("var_tail_probability must be between zero and one")
        # The right-continuous empirical quantile in paper eq. (2.2).
        quantile_row = min(int(tail_probability * lookback), lookback - 1)
        spectrum_mass = np.zeros(lookback)
        spectrum_mass[quantile_row] = 1.0
    else:
        raise ValueError(f"Unknown tail measure {tail_measure}")

    targets = {}
    returns = excess_returns.to_numpy()
    monthly_fills = fill_sessions[~fill_sessions.to_period("M").duplicated()]
    for fill_date, fill_row in zip(monthly_fills, excess_returns.index.get_indexer(monthly_fills)):
        signal_row = fill_row - lag
        first_row = signal_row - lookback + 1
        if first_row < 1:
            raise ValueError(f"Insufficient signal warmup before {fill_date.date()}")
        scenarios = returns[first_row:signal_row + 1]
        projected = np.einsum("da,wa->wd", scenarios, candidates)
        mean = projected.mean(axis=1) * (1.0 - model["mean_shrinkage"])
        variance = projected.var(axis=1, ddof=1)
        projected.sort(axis=1)
        downside = -(projected * spectrum_mass).sum(axis=1)
        utility = mean - 0.5 * model["variance_aversion"] * variance - model["tail_penalty"] * downside
        targets[fill_date] = candidates[utility.argmax()]
    return targets


def rebalance(units, cash, open_prices, weights, friction):
    """Compute quantities from the current open and cap purchases at proceeds plus cash."""
    open_values = units * open_prices
    open_value = float(open_values.sum()) + cash
    differences = weights * open_value - open_values
    tolerance = open_value * 1e-12
    sells = np.where(differences < -tolerance, -differences, 0.0)
    buys = np.where(differences > tolerance, differences, 0.0)

    cash += float(sells.sum()) * (1.0 - friction)
    buy_cost = float(buys.sum()) * (1.0 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
        cash = 0.0
    else:
        cash -= buy_cost

    units = (open_values - sells + buys) / open_prices
    turnover = float((buys + sells).sum()) / open_value
    trades = int(np.count_nonzero(buys + sells))
    return units, cash, turnover, trades


def simulate(opening, closing, distributions, sessions, targets, execution):
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or friction >= 1:
        raise ValueError("Invalid cost or slippage")

    units = np.zeros(len(opening.columns))
    cash = value = 1.0
    daily_results = []
    for date, open_prices, close_prices, payments in zip(
        sessions,
        opening.loc[sessions].to_numpy(),
        closing.loc[sessions].to_numpy(),
        distributions.loc[sessions].to_numpy(),
        strict=True,
    ):
        overnight_units = units
        turnover = 0.0
        trades = 0
        if date in targets:
            units, cash, turnover, trades = rebalance(units, cash, open_prices, targets[date], friction)

        # Ex-date entitlements belong to the previous close's positions. Credit
        # the cash after the opening trades, so today's payment cannot fund them.
        cash += float(overnight_units @ payments)
        if cash < 0 or (units < 0).any():
            raise RuntimeError(f"Negative cash or position on {date.date()}")
        close_value = cash + float(units @ close_prices)
        daily_results.append((close_value / value - 1.0, turnover, trades))
        value = close_value

    return pd.DataFrame(daily_results, index=sessions, columns=["return", "turnover", "trades"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"]
    excess = returns - bill_returns.loc[returns.index]
    growth = (1.0 + returns).cumprod()
    total_growth = float(growth.iloc[-1])
    annualizer = SESSIONS_PER_YEAR**0.5
    volatility = float(returns.std(ddof=1))
    excess_volatility = float(excess.std(ddof=1))
    peak = growth.cummax().clip(lower=1.0)
    return {
        "cagr": total_growth ** (SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": volatility * annualizer,
        "sharpe": float(returns.mean()) / volatility * annualizer if volatility > 0 else None,
        "sharpe_excess": float(excess.mean()) / excess_volatility * annualizer if excess_volatility > 0 else None,
        "max_drawdown": float((growth / peak - 1.0).min()),
        "total_return": total_growth - 1.0,
        "turnover": float(daily_results["turnover"].sum()) * SESSIONS_PER_YEAR / len(returns),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    tickers = [*universe["risky"], universe["defensive"]]
    if (
        len(tickers) != 4
        or not all(isinstance(ticker, str) and re.fullmatch(r"[A-Z]{1,8}", ticker) for ticker in tickers)
        or len(set(tickers)) != 4
        or universe["benchmark"] not in universe["risky"]
    ):
        raise ValueError("Specify three distinct equity ETFs, one bill ETF, and an equity benchmark")
    dates = config["dates"]
    if not dates["data_start"] < dates["start"] < dates["oos_start"] <= dates["end"]:
        raise ValueError("Check data start, sample start, OOS start and sample end")

    end_exclusive = (pd.Timestamp(dates["end"]) + pd.Timedelta(days=1)).date()
    raw, fetched_at = fetch_prices(tickers, dates["data_start"], end_exclusive)
    opening, closing, distributions, total_returns = price_inputs(raw, tickers)
    start, split, end = (pd.Timestamp(dates[key]) for key in ("start", "oos_start", "end"))
    sessions = closing.loc[start:end].index
    is_sessions = sessions[sessions < split]
    oos_sessions = sessions[sessions >= split]
    if len(is_sessions) < 2 or len(oos_sessions) < 2 or (end - sessions[-1]).days > 7:
        raise ValueError("Historical prices do not cover the intended IS and OOS periods")

    bill_returns = total_returns[universe["defensive"]]
    excess_returns = total_returns.sub(bill_returns, axis=0)
    execution = config["execution"]
    model = config["model"]

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, ex-date distributions added explicitly", flush=True)

    is_history = excess_returns.loc[:is_sessions[-1]]
    print("ROBUSTNESS (IS only)", flush=True)
    trials = 0
    for variant in config["robustness_is_only"]:
        variant_execution = execution | variant.get("execution", {})
        variant_model = model | variant.get("model", {})
        targets = target_weights(
            is_history, is_sessions, variant_model, variant_execution["signal_lag_sessions"],
            variant.get("tail_measure", "srm"),
        )
        daily = simulate(opening, closing, distributions, is_sessions, targets, variant_execution)
        stats = metrics(daily, bill_returns)
        print(f"  {variant['name']}: {json.dumps(stats, allow_nan=False)}", flush=True)
        trials += 1

    targets = target_weights(excess_returns, sessions, model, execution["signal_lag_sessions"])
    daily = simulate(opening, closing, distributions, sessions, targets, execution)
    trials += 1
    benchmark_weights = np.zeros(len(tickers))
    benchmark_weights[tickers.index(universe["benchmark"])] = 1.0
    benchmark = simulate(
        opening, closing, distributions, sessions, {sessions[0]: benchmark_weights}, execution,
    )

    periods = {"is": is_sessions, "oos": oos_sessions, "full": sessions}
    official = {name: metrics(daily.loc[period], bill_returns) for name, period in periods.items()}
    benchmark_stats = {
        name: metrics(benchmark.loc[period], bill_returns) for name, period in periods.items()
    }
    if official["full"]["n_trades"] == 0:
        raise RuntimeError("The default strategy recorded no trades")

    print("RUN_STATUS: 已回测")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for name, period in periods.items():
        print(f"{name.upper()} ({period[0].date()} to {period[-1].date()}): {json.dumps(official[name])}")
        print(f"BENCHMARK {universe['benchmark']} {name.upper()}: {json.dumps(benchmark_stats[name])}")

    results = {
        "strategy": config["strategy"],
        "data_range": [str(sessions[0].date()), str(sessions[-1].date())],
        **official,
        "benchmark": benchmark_stats["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

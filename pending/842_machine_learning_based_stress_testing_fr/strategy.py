"""Monthly Indian sector allocation using rolling PCA stress and expected shortfall.

Machine Learning Based Stress Testing Framework for Indian Financial Market Portfolios
Vidya Sagar G, Shifat Ali, Siddhartha P. Chakrabarty (2025), CC BY 4.0
https://arxiv.org/abs/2507.02011
https://arxiv.org/html/2507.02011v1

Open-source research references, methods only, no copied code:
skfolio (BSD-3-Clause)
https://github.com/skfolio/skfolio
https://skfolio.org/auto_examples/entropy_pooling/plot_1_entropy_pooling.html
https://github.com/skfolio/skfolio/blob/main/docs/user_guide/portfolio.rst
https://pypi.org/project/skfolio/
Indian Equity Portfolio — VaR / CVaR Risk Engine (MIT)
https://github.com/VihanS9750/indian-portfolio-risk-model
https://github.com/VihanS9750/indian-portfolio-risk-model/blob/main/06_fhs.py
https://github.com/VihanS9750/indian-portfolio-risk-model/blob/main/07_risk_decomposition.py
Notebook search references (individual example licenses unclear, no code or data used):
https://github.com/quantopian/research_public/blob/master/notebooks/lectures/PCA/notebook.ipynb
https://www.quantconnect.com/docs/v2/research-environment/applying-research/pca-and-pairs-trading
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0)
https://github.com/ranaroussi/yfinance
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
import yaml


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    marked_closes: np.ndarray
    distributions: np.ndarray
    factor_returns: pd.DataFrame
    cash_reference_returns: pd.Series


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    """Return the vendor's untransformed daily table and the fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_key = "|".join(["yahoo_daily_actions_v1", *symbols, start, end])
    digest = sha256(request_key.encode("utf-8")).hexdigest()[:20]
    snapshot = cache_dir / f"yahoo_{digest}.csv"
    marker = b"# fetched_at="
    if not snapshot.exists():
        import yfinance as yf

        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=cache_dir, prefix="yf_") as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            raw = yf.download(
                symbols, start=start, end=end_exclusive, interval="1d",
                group_by="ticker", actions=True, auto_adjust=False, repair=False,
                keepna=True, ignore_tz=True, progress=False, threads=False, timeout=10,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned an empty table.")
        for symbol in symbols:
            if (symbol, "Close") not in raw or not raw[symbol]["Close"].notna().any():
                raise RuntimeError(f"Yahoo Finance returned no prices for {symbol}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
            pending.write(marker + fetched_at.encode("ascii") + b"\n" + csv_bytes)
        Path(pending.name).replace(snapshot)

    header, separator, csv_bytes = snapshot.read_bytes().partition(b"\n")
    if not separator or not header.startswith(marker):
        raise ValueError(f"Missing fetch timestamp in {snapshot}.")
    fetched_at = header[len(marker):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def sector_matrix(sectors):
    """Map one unit of each sector sleeve to equal weights in its assets."""
    symbols = [symbol for members in sectors.values() for symbol in members]
    if len(set(symbols)) != len(symbols) or not all(sectors.values()):
        raise ValueError("Sector sleeves require distinct assets and at least one member each.")
    allocation = np.zeros((len(symbols), len(sectors)))
    offset = 0
    for column, members in enumerate(sectors.values()):
        allocation[offset:offset + len(members), column] = 1.0 / len(members)
        offset += len(members)
    return symbols, allocation


def prepare_market(raw, symbols, config):
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Yahoo Finance dates must be unique timestamps.")
    raw = raw.sort_index()
    calendar_close = raw[(config["calendar"], "Close")]
    dates = calendar_close.index[calendar_close.gt(0)]

    def price_field(name):
        values = raw.loc[dates, [(symbol, name) for symbol in symbols]].copy()
        values.columns = symbols
        return values.where(np.isfinite(values) & values.gt(0))

    opens = price_field("Open")
    closes = price_field("Close")
    adjusted_closes = price_field("Adj Close")
    distributions = raw.loc[dates, [(symbol, "Dividends") for symbol in symbols]].fillna(0)
    distributions.columns = symbols
    for symbol in symbols:
        if (symbol, "Capital Gains") in raw:
            distributions[symbol] += raw.loc[dates, (symbol, "Capital Gains")].fillna(0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid Yahoo Finance cash distributions.")

    # A missing adjacent close leaves the corresponding factor return unknown.
    factor_returns = np.log(adjusted_closes).diff()
    bil = raw[(config["cash_reference"], "Adj Close")]
    inr_per_dollar = raw[(config["usd_inr"], "Close")]
    # Use strictly earlier source dates even when the calendar dates coincide.
    prior_dates = dates - pd.Timedelta(days=1)
    bil_known = bil[bil.gt(0)].reindex(prior_dates, method="ffill", tolerance="10D").to_numpy()
    fx_known = inr_per_dollar[inr_per_dollar.gt(0)].reindex(
        prior_dates, method="ffill", tolerance="10D",
    ).to_numpy()
    reference_marks = pd.Series(bil_known * fx_known, index=dates)
    return Market(
        dates, opens.to_numpy(), closes.ffill().to_numpy(), distributions.to_numpy(),
        factor_returns, reference_marks.pct_change(fill_method=None),
    )


def stress_weights(window, sleeves, model, signal_date):
    pca = PCA(n_components=model["n_components"], svd_solver="full")
    scores = pca.fit_transform(window)
    rng = np.random.default_rng([model["seed"], signal_date.toordinal()])
    rows = rng.integers(len(scores), size=model["n_scenarios"])
    stressed_scores = scores[rows]
    equal_sectors = np.full(sleeves.shape[1], 1.0 / sleeves.shape[1])
    first_exposure = pca.components_[0] @ (sleeves @ equal_sectors)
    direction = -1 if first_exposure >= 0 else 1
    stressed_scores[:, 0] += direction * model["stress_sigma"] * np.sqrt(pca.explained_variance_[0])
    sector_scenarios = np.expm1(pca.inverse_transform(stressed_scores)) @ sleeves
    reference_returns = sector_scenarios @ equal_sectors
    tail_size = int(np.ceil(model["tail_probability"] * len(reference_returns)))
    tail_rows = np.argsort(reference_returns, kind="stable")[:tail_size]
    contributions = -sector_scenarios[tail_rows].mean(axis=0) * equal_sectors
    contribution_floor = contributions.mean() * model["contribution_floor_fraction"]
    if contribution_floor <= 0:
        return sleeves @ equal_sectors
    inverse_risk = 1.0 / np.maximum(contributions, contribution_floor)
    return sleeves @ (inverse_risk / inverse_risk.sum())


def rebalance(positions, cash, open_prices, weights, friction):
    opening_positions = positions * open_prices
    opening_value = cash + opening_positions.sum()
    lower, upper = 0.0, opening_value
    # Solve for an allocation that pays both sides of the trade from opening value.
    for _ in range(50):
        invested = (lower + upper) / 2.0
        desired = weights * invested
        fees = friction * np.abs(desired - opening_positions).sum()
        if desired.sum() + fees <= opening_value:
            lower = invested
        else:
            upper = invested

    desired = weights * lower
    exchanged = np.abs(desired - opening_positions)
    gross_notional = exchanged.sum()
    cash_after = opening_value - (desired.sum() + friction * gross_notional)
    trade_count = np.count_nonzero(exchanged > opening_value * 1e-10)
    if cash_after < 0:
        raise RuntimeError("Opening rebalance exceeded available cash.")
    return desired / open_prices, cash_after, gross_notional / opening_value, trade_count


def simulate(market, sleeves, config, model, execution, equal_sector=False):
    dates = market.dates
    first = dates.searchsorted(config["dates"]["backtest_start"])
    if first == 0 or first >= len(dates):
        raise ValueError("Insufficient data to start the backtest after warm-up.")
    if not np.isfinite(market.marked_closes[first:]).all():
        raise ValueError("A security has no known close at the start of evaluation.")
    lookback = model["lookback_sessions"]
    lag = execution["signal_lag_sessions"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    if lag < 1 or min(execution["cost_bps"], execution["slippage_bps"]) < 0 or friction >= 1:
        raise ValueError("Execution requires at least one session of lag and valid costs.")
    if not 1 <= model["n_components"] < sleeves.shape[0] or lookback <= model["n_components"]:
        raise ValueError("The rolling PCA needs more observations and assets than components.")
    if not 0 < model["tail_probability"] < 1 or not 0 < model["minimum_coverage"] <= 1:
        raise ValueError("Tail probability and return coverage must be positive fractions.")
    if not 0 < model["contribution_floor_fraction"] <= 1 or model["n_scenarios"] < 2:
        raise ValueError("Stress estimation requires a contribution floor and multiple scenarios.")

    periods = dates.to_period("M")
    equal_weights = sleeves.mean(axis=1)
    positions = np.zeros(sleeves.shape[0])
    cash = execution["initial_capital_inr"]
    previous_value = cash
    daily_results = []
    for today in range(first, len(dates)):
        carried_positions = positions
        turnover, n_trades = 0.0, 0
        skipped = False
        signal_date = pd.NaT
        if periods[today] != periods[today - 1]:
            cutoff = today - lag
            start = cutoff + 1 - lookback
            if start < 0:
                raise ValueError("Configured lookback exceeds the available pre-evaluation history.")
            window = market.factor_returns.iloc[start:cutoff + 1].dropna()
            open_prices = market.opens[today]
            needed = max(model["n_components"] + 1, np.ceil(lookback * model["minimum_coverage"]))
            skipped = len(window) < needed or not np.isfinite(open_prices).all()
            if not skipped:
                signal_date = dates[cutoff]
                if signal_date >= dates[today] or window.index[-1] > signal_date:
                    raise RuntimeError("A signal uses observations beyond its close cutoff.")
                weights = equal_weights if equal_sector else stress_weights(
                    window, sleeves, model, signal_date,
                )
                positions, cash, turnover, n_trades = rebalance(
                    positions, cash, open_prices, weights, friction,
                )

        # Previous-close positions earn the ex-date cash. It cannot fund this open's buys.
        cash += carried_positions @ market.distributions[today]
        closing_value = cash + positions @ market.marked_closes[today]
        if cash < 0 or not np.isfinite(closing_value) or closing_value <= 0:
            raise RuntimeError(f"Invalid portfolio value on {dates[today].date()}.")
        daily_results.append((closing_value / previous_value - 1.0, turnover,
                              n_trades, cash / closing_value, signal_date, skipped))
        previous_value = closing_value

    return pd.DataFrame(
        daily_results, index=dates[first:],
        columns=["return", "turnover", "n_trades", "cash_fraction", "signal_date", "skipped"],
    )


def metrics(daily, cash_reference_returns, annual_sessions):
    returns = daily["return"].to_numpy()
    excess = returns - cash_reference_returns.reindex(daily.index).to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Insufficient daily returns or missing BIL/FX reference observations.")
    compounded = np.concatenate(([1.0], np.cumprod(1.0 + returns)))
    elapsed = len(returns) / annual_sessions
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annual_scale = np.sqrt(annual_sessions)
    return {
        "cagr": float(compounded[-1] ** (1.0 / elapsed) - 1.0),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(returns.mean() / volatility * annual_scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annual_scale) if excess_volatility else None,
        "max_drawdown": float((compounded / np.maximum.accumulate(compounded) - 1.0).min()),
        "total_return": float(compounded[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / elapsed),
        "n_trades": int(daily["n_trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    if not dates["data_start"] < dates["backtest_start"] < dates["is_end"] < dates["backtest_end"]:
        raise ValueError("Data start, evaluation start, IS end, and evaluation end must be ordered.")
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness_is"]
    symbols, sleeves = sector_matrix(config["sectors"])
    requested = [*symbols, config["calendar"], config["cash_reference"], config["usd_inr"]]
    raw, fetched_at = fetch_raw_prices(requested, dates["data_start"], dates["backtest_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance yfinance auto_adjust=False; split-normalized OHLC, "
          "prior-position cash distributions, and vendor Adj Close signal ratios.", flush=True)

    in_sample = prepare_market(raw.loc[:dates["is_end"]], symbols, config)
    base_is = simulate(in_sample, sleeves, config, model, execution)
    annual_sessions = execution["sessions_per_year"]
    print("ROBUSTNESS (IS ONLY)")
    print("  official: " + json.dumps(
        metrics(base_is, in_sample.cash_reference_returns, annual_sessions), allow_nan=False,
    ))
    trials = 1
    for field, values in (("lookback_sessions", robustness["lookbacks"]),
                          ("n_components", robustness["components"])):
        for value in values:
            variant = {**model, field: value}
            daily = simulate(in_sample, sleeves, config, variant, execution)
            print(f"  {field}={value}: " + json.dumps(
                metrics(daily, in_sample.cash_reference_returns, annual_sessions), allow_nan=False,
            ))
            trials += 1
    higher_friction = {**execution, **robustness["higher_friction"]}
    daily = simulate(in_sample, sleeves, config, model, higher_friction)
    print("  higher_friction: " + json.dumps(
        metrics(daily, in_sample.cash_reference_returns, annual_sessions), allow_nan=False,
    ))
    trials += 1

    market = prepare_market(raw.loc[:dates["backtest_end"]], symbols, config)
    if not 0 <= (pd.Timestamp(dates["backtest_end"]) - market.dates[-1]).days <= 7:
        raise ValueError("Yahoo Finance history ends before the requested evaluation period.")
    official = simulate(market, sleeves, config, model, execution)
    pd.testing.assert_frame_equal(official.loc[:dates["is_end"]], base_is)
    benchmark = simulate(market, sleeves, config, model, execution, equal_sector=True)
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
    }
    is_mask = official.index <= pd.Timestamp(dates["is_end"])
    periods = {"is": official.index[is_mask], "oos": official.index[~is_mask], "full": official.index}
    benchmark_metrics = {}
    for period, period_dates in periods.items():
        result[period] = metrics(official.loc[period_dates], market.cash_reference_returns, annual_sessions)
        if result[period]["n_trades"] == 0:
            raise RuntimeError(f"The official backtest has no executions in {period}.")
        benchmark_metrics[period] = metrics(
            benchmark.loc[period_dates], market.cash_reference_returns, annual_sessions,
        )
        print(f"{period.upper()}: " + json.dumps(result[period], allow_nan=False))
        print(f"BENCHMARK_{period.upper()} ({config['benchmark']}): " + json.dumps(
            benchmark_metrics[period], allow_nan=False,
        ))
    result["benchmark"] = benchmark_metrics["full"]
    print("LOOK_AHEAD_CHECK: prior-session-close fit, open-only sizing, prior-date BIL/FX, "
          "split-normalized prices, ex-date cash after open, IS prefix equality.")
    print(f"MIN_CASH_FRACTION: {official['cash_fraction'].min():.12g}")
    print(f"SKIPPED_MONTHLY_REBALANCES: {int(official['skipped'].sum())}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

"""USD/TRY Brown smoothing as a cross-asset signal for UUP.

Paper: Mostafa R. Sarkandiz (2023), CC BY 4.0,
https://arxiv.org/abs/2302.08897
Forecasting the Turkish Lira Exchange Rates through Univariate Techniques:
Can the Simple Models Outperform the Sophisticated Ones?
Study data reference (public, reuse license unspecified in the paper):
https://www.exchangerates.org.uk/USD-TRY-exchange-rate-history.html

Reference implementations, consulted for method only:
statsmodels (BSD-3-Clause)
https://www.statsmodels.org/stable/examples/notebooks/generated/exponential_smoothing.html
https://github.com/statsmodels/statsmodels/blob/main/examples/python/exponential_smoothing.py
https://pypi.org/project/statsmodels/
R forecast (GPL-3)
https://github.com/robjhyndman/forecast/blob/master/R/HoltWintersNew.R
https://github.com/robjhyndman/forecast/blob/master/DESCRIPTION

Data source: Yahoo Finance via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance
https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html
UUP fund exposure reference (public SEC filing, reuse license unspecified):
https://www.sec.gov/Archives/edgar/data/1371571/000156459022036650/uup-10q_20220930.htm
"""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
import yfinance as yf


def fetch_raw_tables(symbols, start, end):
    """Cache each unchanged yfinance table as CSV and read it back verbatim."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    files = {}
    for symbol in symbols:
        if not re.fullmatch(r"[A-Z0-9.=^]+", symbol):
            raise ValueError(f"Unsupported Yahoo symbol: {symbol}")
        files[symbol] = cache / f"{symbol}_{start:%Y%m%d}_{end:%Y%m%d}.csv"

    missing = [symbol for symbol, path in files.items() if not path.is_file()]
    if missing:
        with TemporaryDirectory(dir=cache) as session_cache:
            yf.set_tz_cache_location(session_cache)
            for symbol in missing:
                table = yf.Ticker(symbol).history(
                    start=start.date().isoformat(), end=(end + timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    keepna=True, timeout=10,
                )
                if table.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily rows for {symbol}.")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                csv_bytes = table.to_csv(index_label="Date").encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    try:
                        temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                        temporary.write(csv_bytes)
                        temporary.close()
                        temporary_path.replace(files[symbol])
                    finally:
                        temporary_path.unlink(missing_ok=True)

    raw_tables = {}
    fetched_at_by_symbol = {}
    for symbol, path in files.items():
        with path.open("rb") as snapshot:
            header = snapshot.readline().decode("utf-8").rstrip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch time in {path}.")
            fetched_at_by_symbol[symbol] = header.removeprefix("# fetched_at=")
            raw_tables[symbol] = pd.read_csv(snapshot)
    return raw_tables, fetched_at_by_symbol
# --- END DATA FETCH ---


PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False; UUP split-adjusted OHLC and ex-date cash "
    "distributions; native FX Close; BIL adjusted-close total returns"
)


def dated_bars(table):
    bars = table.set_index("Date")
    # Preserve the vendor's local date label across changes in UTC offset.
    bars.index = pd.DatetimeIndex(bars.index.map(lambda value: pd.Timestamp(value).date()))
    if bars.index.hasnans or not bars.index.is_unique or not bars.index.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing daily bar dates.")
    return bars


def require_positive(prices, symbol):
    values = prices.to_numpy()
    if prices.empty or not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError(f"Missing or invalid price for {symbol}.")


def prepare_market_data(raw_tables, universe):
    fx_symbol = universe["signal"]
    position_symbol = universe["position"]
    reference_symbol = universe["risk_free_reference"]
    fx_bars = dated_bars(raw_tables[fx_symbol])
    fx_closes = fx_bars.loc[fx_bars.index.day_of_week < 5, "Close"].dropna()
    require_positive(fx_closes, fx_symbol)

    bars = dated_bars(raw_tables[position_symbol])
    distribution = bars["Dividends"] + bars.get("Capital Gains", 0.0)
    if not np.isfinite(distribution.to_numpy()).all() or (distribution < 0).any():
        raise ValueError(f"Missing or invalid distribution for {position_symbol}.")
    if not bars["Stock Splits"].eq(0).all():
        raise ValueError(f"Split event for {position_symbol}; check prices and distribution units.")
    execution = bars.loc[:, ["Open", "Close"]].assign(Distribution=distribution)
    require_positive(execution[["Open", "Close"]], position_symbol)

    reference = dated_bars(raw_tables[reference_symbol])["Adj Close"]
    require_positive(reference, reference_symbol)
    if not execution.index.equals(reference.index):
        raise ValueError(f"Session dates differ for {position_symbol} and {reference_symbol}.")
    return fx_closes, execution, reference.pct_change()


def order_targets(fx_closes, sessions, alpha, publication_lag, execution_lag):
    """Forecast in FX observation time, then align by availability to US sessions."""
    fx_returns = fx_closes.pct_change().dropna()
    forecast = fx_returns.ewm(alpha=alpha, adjust=False).mean()
    forecast.index += pd.Timedelta(days=publication_lag)
    known_forecast = forecast.reindex(sessions, method="ffill")
    decision = known_forecast.gt(0)
    return decision.shift(execution_lag, fill_value=False)


def simulate(execution, targets, fee_bps, slippage_bps):
    """Apply binary opening targets, keeping unused proceeds in dollar cash."""
    fee = fee_bps / 10_000
    slippage = slippage_bps / 10_000
    cash = 1.0
    units = 0.0
    previous_value = 1.0
    records = []

    for (opening, closing, distribution), target in zip(
        execution.itertuples(index=False, name=None), targets.loc[execution.index], strict=True,
    ):
        # The position from the previous session earns today's ex-date cash.
        cash += units * distribution
        opening_value = cash + units * opening
        traded_value = 0.0
        if target and units == 0.0:
            fill = opening * (1 + slippage)
            units = cash / (fill * (1 + fee))
            traded_value = units * opening
            cash = 0.0
        elif not target and units > 0.0:
            fill = opening * (1 - slippage)
            traded_value = units * opening
            cash += units * fill * (1 - fee)
            units = 0.0

        current_value = cash + units * closing
        records.append((current_value / previous_value - 1, traded_value / opening_value, traded_value > 0))
        previous_value = current_value
    return pd.DataFrame(records, index=execution.index, columns=["return", "turnover", "traded"])


def metrics(daily_results, reference_returns, sessions_per_year):
    returns = daily_results["return"]
    reference = reference_returns.reindex(returns.index)
    if len(returns) < 2 or reference.isna().any():
        raise ValueError("Each reporting period requires paired portfolio and BIL returns.")
    excess = returns - reference
    scale = np.sqrt(sessions_per_year)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    value = (1 + returns).cumprod()
    ending_value = value.iloc[-1]
    peak = value.cummax().clip(lower=1.0)
    return {
        "cagr": float(ending_value ** (sessions_per_year / len(returns)) - 1),
        "ann_vol": float(vol * scale),
        "sharpe": float(returns.mean() / vol * scale) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * scale) if excess_vol > 0 else None,
        "max_drawdown": float((value / peak - 1).min()),
        "total_return": float(ending_value - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["traded"].sum()),
    }


def print_metrics(label, report):
    fields = (
        ("cagr", ".2%"), ("ann_vol", ".2%"), ("sharpe", ".3f"),
        ("sharpe_excess", ".3f"), ("max_drawdown", ".2%"),
        ("total_return", ".2%"), ("turnover", ".3f"), ("n_trades", "d"),
    )
    columns = [
        f"{field}={format(report[field], style) if report[field] is not None else 'n/a'}"
        for field, style in fields
    ]
    print(f"{label} | {' '.join(columns)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    start, first, split, last = (
        pd.Timestamp(config[key])
        for key in ("data_start", "sample_start", "out_of_sample_start", "sample_end")
    )
    if not start < first < split <= last:
        raise ValueError("Expected warm-up before the sample and a chronological IS/OOS split.")
    is_end = split - timedelta(days=1)
    universe = config["universe"]
    alpha = config["ses_alpha"]
    publication_lag = config["fx_publication_lag_calendar_days"]
    execution_lag = config["execution_lag_sessions"]
    fee = config["transaction_cost_bps"]
    slippage = config["slippage_bps"]
    annual_sessions = config["sessions_per_year"]
    robustness = config["robustness"]
    variants = [(nearby, fee, slippage) for nearby in robustness["ses_alphas"]]
    variants.append((alpha, robustness["transaction_cost_bps"], robustness["slippage_bps"]))
    if publication_lag < 1 or execution_lag < 1 or annual_sessions < 1:
        raise ValueError("Use positive publication lag, execution lag, and annual sessions.")
    for trial_alpha, trial_fee, trial_slippage in [(alpha, fee, slippage), *variants]:
        if not 0 < trial_alpha <= 1 or not (0 <= trial_fee < 10_000 and 0 <= trial_slippage < 10_000):
            raise ValueError("Invalid smoothing coefficient or per-side bps.")

    raw, fetched_at = fetch_raw_tables(universe.values(), start, last)
    fx_closes, execution, reference_returns = prepare_market_data(raw, universe)
    minimum_end = last - pd.Timedelta(days=4)
    if fx_closes.index[0] >= first or fx_closes.index[-1] < minimum_end:
        raise ValueError("FX rows do not cover the requested sample and pre-sample warm-up.")
    if execution.index[0] >= first or execution.index[-1] < minimum_end:
        raise ValueError("ETF rows do not cover the requested sample and pre-sample BIL close.")

    sample = execution.loc[first:last]
    targets = order_targets(fx_closes, execution.index, alpha, publication_lag, execution_lag)
    daily_results = simulate(sample, targets, fee, slippage)
    if not daily_results["traded"].any():
        raise RuntimeError("The official specification produced no fills.")
    benchmark_targets = pd.Series(True, index=sample.index)
    benchmark = simulate(sample, benchmark_targets, fee, slippage)

    periods = {"is": slice(first, is_end), "oos": slice(split, last), "full": slice(first, last)}
    reports = {
        name: metrics(daily_results.loc[period], reference_returns, annual_sessions)
        for name, period in periods.items()
    }
    benchmark_reports = {
        name: metrics(benchmark.loc[period], reference_returns, annual_sessions)
        for name, period in periods.items()
    }

    data_range = f"{sample.index[0].date()} to {sample.index[-1].date()}"
    print(f"{config['strategy']} | {data_range} | 已回测")
    print(f"DATA_FETCHED_AT: {max(fetched_at.values())}")
    print("DATA_FETCHED_AT_BY_SYMBOL: " + json.dumps(fetched_at))
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    for period in periods:
        print_metrics(f"Strategy {period.upper()}", reports[period])
        print_metrics(f"{universe['position']} buy and hold {period.upper()}", benchmark_reports[period])

    print("ROBUSTNESS (IS only)")
    trials = 1
    is_sessions = execution.loc[:is_end].index
    for trial_alpha, trial_fee, trial_slippage in variants:
        trial_targets = order_targets(
            fx_closes.loc[:is_end], is_sessions, trial_alpha, publication_lag, execution_lag,
        )
        trial_results = simulate(sample.loc[:is_end], trial_targets, trial_fee, trial_slippage)
        label = f"alpha={trial_alpha:g}, fee={trial_fee:g} bps, slippage={trial_slippage:g} bps"
        print_metrics(label, metrics(trial_results, reference_returns.loc[:is_end], annual_sessions))
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")

    results = {
        "strategy": config["strategy"],
        "data_range": data_range,
        **reports,
        "benchmark": {
            "name": f"{universe['position']} buy and hold",
            **benchmark_reports["full"],
            **benchmark_reports,
        },
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

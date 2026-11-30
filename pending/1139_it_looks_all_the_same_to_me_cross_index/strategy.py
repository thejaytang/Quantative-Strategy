"""Research backtest for single-market model transfer to other equity markets.

Paper: Stanislav Selitskiy (2025), "It Looks All the Same to Me": Cross-index
Training for Long-term Financial Series Prediction, CC BY 4.0.
https://arxiv.org/abs/2511.08658
Reference: Selitskiy/LTTS, GPL-3.0, https://github.com/Selitskiy/LTTS
Reference: QuantLab Arena, MIT, https://github.com/cminuttim/quantlab-arena
The references informed the experiment design. Implementation written independently.
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0,
https://github.com/ranaroussi/yfinance).
"""

from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Return the unmodified yfinance table and its snapshot timestamp."""
    if not all(re.fullmatch(r"[A-Z0-9.-]+", symbol) for symbol in symbols):
        raise ValueError("Invalid Yahoo Finance ticker")
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"yahoo_{'_'.join(symbols)}_{start}_{end}.csv"
    if not cache_file.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as session_cache:
            yf.set_tz_cache_location(session_cache)
            raw = yf.download(
                list(symbols), start=start, end=end, interval="1d", actions=True,
                auto_adjust=False, back_adjust=False, repair=False, keepna=True,
                group_by="ticker", multi_level_index=True, ignore_tz=True,
                progress=False, threads=True, timeout=10,
            )
        missing = [
            symbol for symbol in symbols
            if (symbol, "Open") not in raw or raw[symbol]["Open"].dropna().empty
        ]
        if raw.empty or missing:
            raise RuntimeError(f"Yahoo Finance returned missing history: {', '.join(missing)}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
        with TemporaryDirectory(dir=cache_dir) as staging:
            pending = Path(staging) / cache_file.name
            pending.write_bytes(payload)
            pending.replace(cache_file)

    header, csv = cache_file.read_bytes().decode().split("\n", 1)
    prefix = "# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_file}")
    fetched_at = header.removeprefix(prefix)
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(StringIO(csv), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def total_return_prices(raw, symbols, risk_free, end):
    if not isinstance(raw.index, pd.DatetimeIndex):
        raise ValueError("Yahoo Finance history has invalid dates")
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Daily data must be ordered and have unique session dates")
    if not 0 < (end - raw.index[-1]).days <= 7:
        raise ValueError("Yahoo Finance history does not reach the configured end")

    adjusted_open = pd.DataFrame(index=raw.index)
    adjusted_close = pd.DataFrame(index=raw.index)
    for symbol in symbols:
        bars = raw[symbol]
        opening = bars["Open"].dropna()
        if opening.empty or (symbol != risk_free and opening.index[0] != raw.index[0]):
            raise ValueError(f"Missing starting price history for {symbol}")
        bars = bars.loc[opening.index[0]:]
        opening = bars["Open"]
        closing = bars["Close"]
        quotes = bars[["Open", "Close"]].to_numpy()
        if not np.isfinite(quotes).all() or (quotes <= 0).any():
            raise ValueError(f"Missing or nonpositive session price for {symbol}")

        distributions = bars["Dividends"].copy()
        if "Capital Gains" in bars:
            distributions += bars["Capital Gains"]
        if not np.isfinite(distributions).all() or (distributions < 0).any():
            raise ValueError(f"Missing or negative distributions for {symbol}")

        # Yahoo's OHLC is split-adjusted. Reinvest distributions at the ex-date open.
        overnight_growth = (opening + distributions) / closing.shift()
        overnight_growth.iloc[0] = 1.0
        adjusted_close[symbol] = (overnight_growth * closing / opening).cumprod()
        adjusted_open[symbol] = adjusted_close[symbol].shift() * overnight_growth
        adjusted_open.loc[opening.index[0], symbol] = 1.0
    return adjusted_open, adjusted_close


def predict_weights(opening, closing, fill_rows, config, lookback, own_market=False):
    model = config["model"]
    source = config["universe"]["training"]
    targets = config["universe"]["targets"]
    lag = config["execution"]["lag_sessions"]
    label_offset = lag + model["horizon_sessions"]
    freeze_row = opening.index.searchsorted(pd.Timestamp(config["dates"]["oos_start"])) - 1
    if lag < 1 or model["horizon_sessions"] < 1 or model["ridge_penalty"] <= 0:
        raise ValueError("The lag, forecast horizon and ridge penalty must be positive")

    log_close = np.log(closing)
    daily_move = log_close.diff()
    path_edges = np.linspace(0, lookback, model["path_blocks"] + 1, dtype=int)
    if model["path_blocks"] < 2 or np.diff(path_edges).min() < 2:
        raise ValueError("The lookback must support at least two multi-session blocks")
    block_moves = [
        log_close.shift(left) - log_close.shift(right)
        for left, right in zip(path_edges[:-1], path_edges[1:])
    ]
    volatility = daily_move.rolling(lookback).std()
    recent_volatility = daily_move.rolling(path_edges[1]).std()
    volatility_ratio = (recent_volatility + 1e-8) / (volatility + 1e-8)
    features = np.stack(
        [*block_moves, volatility, volatility_ratio, block_moves[0] * volatility_ratio],
        axis=2,
    )
    log_open = np.log(opening)
    labels = (log_open.shift(-label_offset) - log_open.shift(-lag)).to_numpy()
    source_column = opening.columns.get_loc(source)
    target_columns = opening.columns.get_indexer(targets)
    training_columns = target_columns if own_market else [source_column]
    penalty = model["ridge_penalty"] * np.eye(features.shape[2])
    model_cutoff = None
    results = []
    for fill_row in fill_rows:
        signal_row = fill_row - lag
        cutoff = min(signal_row, freeze_row)
        # A training label ends at the open label_offset sessions after its feature row.
        last_feature = cutoff - label_offset
        if last_feature - lookback + 1 < model["min_training_rows"]:
            raise ValueError("Insufficient completed training rows before a scheduled signal")
        if cutoff != model_cutoff:
            training = slice(lookback, last_feature + 1)
            means, scales, intercepts, slopes = [], [], [], []
            for column in training_columns:
                inputs = features[training, column]
                outcomes = labels[training, column]
                mean = inputs.mean(axis=0)
                scale = np.maximum(inputs.std(axis=0), 1e-8)
                standardized = (inputs - mean) / scale
                intercept = outcomes.mean()
                covariance = standardized.T @ standardized / len(inputs)
                cross_product = standardized.T @ (outcomes - intercept) / len(inputs)
                slopes.append(np.linalg.solve(covariance + penalty, cross_product))
                means.append(mean)
                scales.append(scale)
                intercepts.append(intercept)
            model_cutoff = cutoff

        inputs = features[signal_row, target_columns]
        forecasts = np.sum((inputs - means) / scales * slopes, axis=1) + intercepts
        if not np.isfinite(forecasts).all():
            raise ValueError("Nonfinite transferred return forecast")
        results.append((forecasts > 0) / len(targets))
    return dict(zip(fill_rows, results))


def simulate(opening, closing, first_row, end_row, schedule, commission_bps, slippage_bps):
    if not 0 <= commission_bps < 10_000 or not 0 <= slippage_bps < 10_000:
        raise ValueError("Commission and slippage must be nonnegative and below 10,000 bps")
    commission, slippage = commission_bps / 10_000, slippage_bps / 10_000
    sell_multiplier = (1 - slippage) * (1 - commission)
    buy_multiplier = (1 + slippage) * (1 + commission)
    opens, closes = opening.to_numpy(), closing.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = last_value = 1.0
    records = []

    for row in range(first_row, end_row):
        turnover, trades = 0.0, 0
        if row in schedule:
            prices = opens[row]
            open_value = cash + positions @ prices
            desired = schedule[row] * open_value / prices
            delta = desired - positions
            delta[np.abs(delta * prices) <= open_value * 1e-12] = 0.0
            sales = np.maximum(-delta, 0)
            positions -= sales
            cash += sales @ prices * sell_multiplier

            purchases = np.maximum(delta, 0)
            purchase_cost = purchases @ prices * buy_multiplier
            if purchase_cost > cash:
                purchases *= np.nextafter(cash / purchase_cost, 0.0)
                purchase_cost = purchases @ prices * buy_multiplier
            cash -= purchase_cost
            if cash < -open_value * 1e-12:
                raise ArithmeticError("Rebalance exceeded cash available at the open")
            cash = max(cash, 0.0)
            positions += purchases
            turnover = (sales + purchases) @ prices / open_value
            trades = np.count_nonzero(sales) + np.count_nonzero(purchases)

        close_value = cash + positions @ closes[row]
        records.append((close_value / last_value - 1, turnover, trades))
        last_value = close_value

    return pd.DataFrame.from_records(
        records, index=closing.index[first_row:end_row],
        columns=["return", "turnover", "n_trades"],
    )


def performance(daily_results, risk_free_returns):
    returns = daily_results["return"]
    risk_free_returns = risk_free_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(risk_free_returns).all():
        raise ValueError("Insufficient observations for portfolio or BIL metrics")
    wealth = (1 + returns).cumprod()
    years = len(returns) / SESSIONS_PER_YEAR
    vol = returns.std()
    excess = returns - risk_free_returns
    excess_vol = excess.std()
    drawdown = wealth / wealth.cummax().clip(lower=1) - 1
    return {
        "cagr": float(wealth.iloc[-1] ** (1 / years) - 1),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR))
        if excess_vol else None,
        "max_drawdown": float(drawdown.min()),
        "total_return": float(wealth.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    targets = universe["targets"]
    risk_free = universe["risk_free"]
    symbols = [universe["training"], *targets, risk_free]
    if not targets or len(set(symbols)) != len(symbols):
        raise ValueError("Training, target and BIL symbols must be distinct")
    dates = config["dates"]
    date_fields = ["data_start", "evaluation_start", "oos_start", "end_exclusive"]
    start, evaluation_start, oos_start, end = [pd.Timestamp(dates[key]) for key in date_fields]
    if not start < evaluation_start < oos_start < end:
        raise ValueError("Configured data, evaluation, split and end dates must be ordered")

    raw, fetched_at = fetch_prices(symbols, start.date().isoformat(), end.date().isoformat())
    opening, closing = total_return_prices(raw, symbols, risk_free, end)
    first_row, split_row = opening.index.searchsorted([evaluation_start, oos_start])
    if first_row >= split_row or split_row >= len(opening):
        raise ValueError("The requested sample must include IS and OOS sessions")
    bill_returns = closing[risk_free].pct_change(fill_method=None)
    bill_returns.iloc[first_row] = closing[risk_free].iloc[first_row] / opening[risk_free].iloc[first_row] - 1
    trade_open, trade_close = opening[targets], closing[targets]
    signal_open, signal_close = opening[symbols[:-1]], closing[symbols[:-1]]
    months = opening.index.to_period("M")
    fill_rows = [first_row, *(
        row for row in range(first_row + 1, len(months)) if months[row] != months[row - 1]
    )]
    is_fills = [row for row in fill_rows if row < split_row]

    execution = config["execution"]
    commission, slippage = execution["commission_bps"], execution["slippage_bps"]
    lookback = config["model"]["lookback_sessions"]
    schedule = predict_weights(signal_open, signal_close, fill_rows, config, lookback)
    official = simulate(trade_open, trade_close, first_row, len(opening), schedule, commission, slippage)
    benchmark_schedule = dict.fromkeys(fill_rows, np.full(len(targets), 1.0 / len(targets)))
    benchmark = simulate(
        trade_open, trade_close, first_row, len(opening), benchmark_schedule, commission, slippage,
    )
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        "is": performance(official.loc[official.index < oos_start], bill_returns),
        "oos": performance(official.loc[official.index >= oos_start], bill_returns),
        "full": performance(official, bill_returns),
        "benchmark": performance(benchmark, bill_returns),
    }
    if min(result["is"]["n_trades"], result["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The configured strategy generated no fills in IS or OOS")
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC; distributions reinvested at ex-date open")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(result[period], allow_nan=False)}")
    print(f"BENCHMARK equal-weight targets, full: {json.dumps(result['benchmark'], allow_nan=False)}")

    print("ROBUSTNESS (IS only, fixed alternatives)")
    trials = 1
    is_open, is_close = signal_open.iloc[:split_row], signal_close.iloc[:split_row]
    multiplier = config["robustness"]["cost_multiplier"]
    cases = [(f"lookback_{n}", n, False, 1.0) for n in config["robustness"]["lookback_sessions"]]
    cases.extend([("same_market", lookback, True, 1.0), ("higher_cost", lookback, False, multiplier)])
    for name, window, own_market, cost_factor in cases:
        variant = predict_weights(is_open, is_close, is_fills, config, window, own_market)
        daily_results = simulate(
            trade_open, trade_close, first_row, split_row, variant,
            commission * cost_factor, slippage * cost_factor,
        )
        trials += 1
        print(f"{name}: {json.dumps(performance(daily_results, bill_returns), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_SELF_CHECK: prior-close inputs; fills sized at open; ex-date distributions; "
          "completed labels only and fitting frozen before OOS; BIL used for scoring only")
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

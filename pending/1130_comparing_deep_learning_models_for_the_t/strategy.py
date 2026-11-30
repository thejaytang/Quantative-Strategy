"""C590: cross-asset volatility forecasts and inverse-volatility ETF weights.

Paper: Wenbo Ge, Pooia Lalbakhsh, Leigh Isai, Artem Lensky, and Hanna Suominen
(2023), Comparing Deep Learning Models for the Task of Volatility Prediction
Using Multivariate Data, https://arxiv.org/abs/2306.12446 (CC BY 4.0).

Open-source and read-only research references (no reference code copied):
https://github.com/AlexLong152/realized-vol-forecast (MIT)
https://github.com/hemanthreddyllm/vol-decomposition-har (license unspecified)
https://www.quantconnect.com/research/20371/volatility-targeted-qqq-tlt-rotation-with-a-multi-scale-cnn-lstm-forecast/p1
(license unspecified, read-only; no code, data, or weights used)
https://pypi.org/project/scikit-learn/ (BSD-3-Clause)
https://github.com/ranaroussi/yfinance (Apache-2.0)

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance.
Yahoo adjustment reference: https://help.yahoo.com/kb/SLN28256.html
"""

import json
import signal
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


# --- DATA FETCH (network) ---
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from tempfile import NamedTemporaryFile, TemporaryDirectory

import yfinance as yf


def fetch_prices(settings):
    symbols = [*settings["universe"], settings["risk_free"]]
    start = pd.Timestamp(settings["data_start"])
    end = pd.Timestamp(settings["end"])
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    request = json.dumps([symbols, str(start.date()), end_exclusive, "daily-actions-v1"])
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_path = cache_dir / f"yahoo_{sha256(request.encode()).hexdigest()[:16]}.csv"

    if not cache_path.exists():
        with TemporaryDirectory(dir=cache_dir) as client_cache:
            yf.set_tz_cache_location(client_cache)
            quotes = yf.download(
                symbols, start=str(start.date()), end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, threads=False, progress=False, timeout=12,
            )
        if quotes is None or quotes.empty:
            raise RuntimeError("Yahoo Finance returned no quotes")
        fields = pd.MultiIndex.from_product(
            [["Open", "High", "Low", "Close", "Dividends", "Stock Splits"], symbols]
        )
        missing = quotes.reindex(columns=fields).isna().sum()
        if missing.any():
            raise RuntimeError(f"Yahoo Finance returned missing fields or rows: {missing[missing > 0].to_dict()}")
        if (quotes.index[0] > start + pd.Timedelta(days=7)
                or quotes.index[-1] < end - pd.Timedelta(days=7)):
            raise RuntimeError("Yahoo Finance returned a truncated quote history")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # The client returns a table. Persist its unmodified CSV serialization.
        payload = quotes.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as output:
            output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            output.write(payload)
        Path(output.name).replace(cache_path)

    header, payload = cache_path.read_bytes().split(b"\n", maxsplit=1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing fetch time in {cache_path}")
    fetched_at = header[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    quotes = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True)
    return quotes, fetched_at
# --- END DATA FETCH ---


SESSIONS_PER_YEAR = 252
MIN_ANNUAL_VOL = 0.01


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    highs: pd.DataFrame
    lows: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    bill_returns: pd.Series


def prepare_market(quotes, settings):
    universe = settings["universe"]
    symbols = [*universe, settings["risk_free"]]
    dates = quotes.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.empty
            or not dates.is_monotonic_increasing or not dates.is_unique):
        raise ValueError("Expected unique Yahoo session dates in ascending order")

    opens, highs, lows, closes = (quotes[field][symbols] for field in (
        "Open", "High", "Low", "Close",
    ))
    for prices in (opens, highs, lows, closes):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Missing or non-positive daily prices")
    if (highs < lows).any().any():
        raise ValueError("Daily high below the daily low")

    distributions = quotes["Dividends"][symbols].copy()
    if "Capital Gains" in quotes.columns.get_level_values(0):
        for symbol in symbols:
            if ("Capital Gains", symbol) in quotes:
                distributions[symbol] += quotes["Capital Gains", symbol]
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Missing or negative distributions")
    bill = settings["risk_free"]
    bill_returns = (closes[bill] + distributions[bill]) / closes[bill].shift() - 1.0
    return Market(
        opens[universe], highs[universe], lows[universe], closes[universe],
        distributions[universe], bill_returns,
    )


def build_features(market, windows, horizon):
    log_returns = np.log((market.closes + market.distributions) / market.closes.shift())
    parkinson_var = np.log(market.highs / market.lows) ** 2 / (4.0 * np.log(2.0))
    predictors = {}
    for window in windows:
        range_vol = np.sqrt(SESSIONS_PER_YEAR * parkinson_var.rolling(window).mean())
        predictors[f"log_range_vol_{window}"] = np.log(range_vol.clip(lower=MIN_ANNUAL_VOL))
        predictors[f"log_return_{window}"] = log_returns.rolling(window).sum()
    trailing_vol = log_returns.rolling(horizon).std(ddof=0) * np.sqrt(SESSIONS_PER_YEAR)
    return pd.concat(predictors, axis=1), np.log(trailing_vol.clip(lower=MIN_ANNUAL_VOL))


def rebalance_sessions(dates, start, end, lag):
    # A new week can be identified from the current and earlier sessions.
    week_starts = ~dates.to_period("W-SUN").duplicated()
    fills = np.flatnonzero(week_starts & (dates >= start) & (dates <= end))
    signals = fills - lag
    if len(fills) == 0 or signals[0] < 0 or lag < 1:
        raise ValueError("Expected a positive signal lag and sufficient history before the first fill")
    return fills, signals


def predict_log_vol(features, trailing, signals, last_is, settings, alpha):
    if alpha is None:
        return trailing.iloc[signals].to_numpy()

    horizon = settings["forecast_horizon"]
    train_sessions = settings["train_sessions"]
    is_trailing = trailing.iloc[:last_is + 1]
    # Trailing volatility at row t+h uses exactly the returns t+1 through t+h.
    target = (is_trailing.shift(-horizon) - is_trailing).to_numpy()
    values = features.to_numpy()
    trailing_values = trailing.to_numpy()
    months = trailing.index.to_period("M")
    predictions = []
    model_key = None
    for at in signals:
        fit_at = min(at, last_is)
        key = (fit_at == last_is, months[fit_at])
        if key != model_key:
            last_label = fit_at - horizon
            first_label = last_label - train_sessions + 1
            if first_label < 0:
                raise ValueError("Insufficient warm-up for the rolling fit")
            train_x = values[first_label:last_label + 1]
            train_y = target[first_label:last_label + 1]
            if (not np.isfinite(train_x).all() or not np.isfinite(train_y).all()
                    or last_label + horizon > at or last_label + horizon > last_is):
                raise ValueError("A training label is incomplete at the fitting cutoff")
            model = make_pipeline(StandardScaler(), Ridge(alpha=alpha, solver="cholesky"))
            model.fit(train_x, train_y)
            model_key = key
        correction = model.predict(values[at:at + 1])[0]
        predictions.append(np.maximum(trailing_values[at] + correction, np.log(MIN_ANNUAL_VOL)))
    return np.asarray(predictions)


def inverse_vol_weights(log_vol):
    # Scaling by the smallest log volatility leaves normalized weights unchanged.
    inverse = np.exp(log_vol.min(axis=1, keepdims=True) - log_vol)
    return inverse / inverse.sum(axis=1, keepdims=True)


def rebalance(positions, cash, opens, weights, fee_rate):
    previous_values = positions * opens
    available = previous_values.sum() + cash

    # Solve for post-cost invested value. Sales and buys settle at the same open.
    lower, upper = 0.0, available
    for _ in range(48):
        invested = (lower + upper) / 2.0
        proposed_values = weights * invested
        gross = np.abs(proposed_values - previous_values).sum()
        if proposed_values.sum() + fee_rate * gross <= available:
            lower = invested
        else:
            upper = invested
    target_values = weights * lower
    traded_values = np.abs(target_values - previous_values)
    gross = traded_values.sum()
    cash = available - (target_values.sum() + fee_rate * gross)
    if cash < 0.0:
        raise ArithmeticError("Rebalance exceeded available cash")
    return (
        target_values / opens, cash, gross / available,
        np.count_nonzero(traded_values > 1e-10 * available),
    )


def backtest(market, dates, fills, weights, fee_rate):
    if (not np.isfinite(weights).all() or (weights < 0).any()
            or not np.allclose(weights.sum(axis=1), 1.0)):
        raise ValueError("Target weights must be finite, long-only, and sum to one")
    positions = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    prices_at_open = market.opens.loc[dates].to_numpy()
    prices_at_close = market.closes.loc[dates].to_numpy()
    payouts = market.distributions.loc[dates].to_numpy()
    date_weights = dict(zip(fills, weights, strict=True))
    daily_results = []
    for i, day in enumerate(dates):
        opening_positions = positions
        turnover, trades = 0.0, 0
        if day in date_weights:
            positions, cash, turnover, trades = rebalance(
                positions, cash, prices_at_open[i], date_weights[day], fee_rate,
            )
        # Today's ex-date cash belongs to the position carried through the prior close.
        cash += opening_positions @ payouts[i]
        value = positions @ prices_at_close[i] + cash
        daily_results.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "trades"])


def metrics(daily_results, bill_returns):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("A performance period requires at least two sessions")
    excess = returns - bill_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    ann_vol = returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)
    ann_excess_vol = excess.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(ann_vol),
        "sharpe": float(SESSIONS_PER_YEAR * returns.mean() / ann_vol) if ann_vol else None,
        "sharpe_excess": (
            float(SESSIONS_PER_YEAR * excess.mean() / ann_excess_vol) if ann_excess_vol else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = (pd.Timestamp(settings[k]) for k in (
        "data_start", "start", "is_end", "end",
    ))
    if not data_start < start < is_end < end:
        raise ValueError("Configure increasing data start, backtest start, IS end, and end dates")
    universe = settings["universe"]
    if len(universe) < 2 or len(set(universe)) != len(universe) or settings["risk_free"] in universe:
        raise ValueError("Use distinct risk assets and a separate risk-free proxy")
    cost_bps, slippage_bps = settings["transaction_cost_bps"], settings["slippage_bps"]
    if not 0 <= cost_bps + slippage_bps < 10_000 or min(cost_bps, slippage_bps) < 0:
        raise ValueError("Invalid cost or slippage")
    fee_rate = (cost_bps + slippage_bps) / 10_000.0
    lag, horizon = settings["signal_lag_sessions"], settings["forecast_horizon"]
    alpha = settings["ridge_alpha"]
    sensitivity = settings["robustness_alphas"]
    penalties = [alpha, *sensitivity]
    if not 0 < min(penalties) or len(set(penalties)) != len(penalties):
        raise ValueError("Ridge penalties must be positive and distinct")

    raw, fetched_at = fetch_prices(settings)
    market = prepare_market(raw.loc[data_start:end], settings)
    dates = market.closes.index
    trade_dates = dates[(dates >= start) & (dates <= end)]
    last_is = dates.searchsorted(is_end, side="right") - 1
    is_dates = trade_dates[trade_dates <= is_end]
    oos_dates = trade_dates[trade_dates > is_end]
    if min(len(is_dates), len(oos_dates)) <= horizon:
        raise ValueError("In-sample and out-of-sample periods must exceed the forecast horizon")

    # Every alternative sees only the part of the table dated through the IS cutoff.
    is_market = prepare_market(raw.loc[data_start:is_end], settings)
    is_features, is_trailing = build_features(is_market, settings["feature_windows"], horizon)
    is_fills, is_signals = rebalance_sessions(is_market.closes.index, start, is_end, lag)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); "
          "cash distributions explicitly credited on ex-date")
    print("ROBUSTNESS (IS only)")
    trials = 0
    for penalty in [*penalties, None]:
        forecasts = predict_log_vol(is_features, is_trailing, is_signals, last_is, settings, penalty)
        weights = inverse_vol_weights(forecasts)
        daily = backtest(is_market, is_dates, dates[is_fills], weights, fee_rate)
        label = "trailing_volatility" if penalty is None else f"ridge_alpha={penalty:g}"
        print(label, json.dumps(metrics(daily, is_market.bill_returns), allow_nan=False))
        trials += 1
        if penalty == alpha:
            official_is = daily

    # Only the configured specification runs on the complete history.
    features, trailing = build_features(market, settings["feature_windows"], horizon)
    fills, signals = rebalance_sessions(dates, start, end, lag)
    forecasts = predict_log_vol(features, trailing, signals, last_is, settings, alpha)
    official = backtest(market, trade_dates, dates[fills], inverse_vol_weights(forecasts), fee_rate)
    pd.testing.assert_frame_equal(official.loc[is_dates], official_is)

    equal_weights = np.full((len(fills), len(universe)), 1.0 / len(universe))
    equal_weight_daily = backtest(market, trade_dates, dates[fills], equal_weights, fee_rate)
    results = {
        "strategy": settings["strategy"],
        "data_range": {"start": str(trade_dates[0].date()), "end": str(trade_dates[-1].date())},
        "is": metrics(official.loc[is_dates], market.bill_returns),
        "oos": metrics(official.loc[oos_dates], market.bill_returns),
        "full": metrics(official, market.bill_returns),
        "benchmark": metrics(equal_weight_daily, market.bill_returns),
    }
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("The configured strategy must produce fills in IS and OOS")

    target_end = signals + horizon
    for label, mask in (
        ("IS", (signals + 1 >= dates.get_loc(is_dates[0])) & (target_end <= last_is)),
        ("OOS", (signals + 1 > last_is) & (target_end < len(dates))),
    ):
        realized = trailing.iloc[target_end[mask]].to_numpy()
        log_vol_rmse = np.sqrt(np.mean((forecasts[mask] - realized) ** 2))
        print(f"FORECAST_LOG_VOL_RMSE {label}: {log_vol_rmse:.6f}")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOKAHEAD CHECK: lagged closes; only published session bars; split-adjusted OHLC "
          "with dated payouts; complete IS labels, frozen OOS model, and IS prefix reproduced")
    for key in ("is", "oos", "full", "benchmark"):
        print(key.upper(), json.dumps(results[key], allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False, ensure_ascii=False))


def stop_on_timeout(_signum, _frame):
    raise SystemExit("Time limit reached before the backtest completed")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

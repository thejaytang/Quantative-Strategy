"""C570 conditional DRAGAN research backtest, implemented independently.

Paper: Stock market forecasting using DRAGAN and feature matching
Fateme Shahabi Nejad, Mohammad Mehdi Ebadzadeh (2023, CC BY-NC-SA 4.0)
https://arxiv.org/abs/2301.05693
https://arxiv.org/pdf/2301.05693
Journal edition (2024, all rights reserved): https://doi.org/10.1016/j.eswa.2023.122952
Authors' reference (no public license): https://github.com/fashahabi/DRAGAN-Feature-Matching
https://github.com/fashahabi/DRAGAN-Feature-Matching/blob/main/DRAGAN_Stock.py
DRAGAN reference notebook (MIT): https://github.com/kodalinaveen3/DRAGAN/blob/master/DRAGAN.ipynb
PyPI survey (MIT): https://pypi.org/project/torchgan/
TorchGAN loss documentation (MIT project): https://torchgan.readthedocs.io/en/latest/modules/losses.html
Improved GAN repository (no repository-wide license): https://github.com/openai/improved-gan
Data source: Yahoo Finance public daily bars and distributions via yfinance.
"""

from datetime import datetime, timezone
from io import BytesIO
import json
from math import ceil
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


CACHE_DIR = Path("data_cache")
PRICE_BASIS = "Yahoo split-adjusted OHLC, distributions reinvested forward at the ex-date open"
ANNUAL_SESSIONS = 252


# --- DATA FETCH (network) ---
def fetch_market_tables(symbols, start, end):
    """Keep the yfinance output unchanged apart from CSV serialization and its timestamp."""
    paths = {symbol: CACHE_DIR / f"yahoo_{symbol}_{start}_{end}_daily_actions.csv" for symbol in symbols}
    missing = [symbol for symbol, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf

        CACHE_DIR.mkdir(exist_ok=True)
        exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(prefix="yfinance_", dir=CACHE_DIR) as client_cache:
            yf.set_tz_cache_location(client_cache)
            for symbol in missing:
                raw = yf.download(
                    symbol, start=start, end=exclusive_end, interval="1d", auto_adjust=False,
                    actions=True, repair=False, keepna=True, ignore_tz=True,
                    multi_level_index=False, threads=False, progress=False, timeout=12,
                )
                if raw.empty or not {"Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"}.issubset(raw.columns):
                    raise RuntimeError(f"Yahoo Finance did not return complete daily bars and actions for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                raw_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=CACHE_DIR, suffix=".part", delete=False) as pending:
                    staged = Path(pending.name)
                    pending.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                    pending.write(raw_bytes)
                try:
                    staged.replace(paths[symbol])
                finally:
                    staged.unlink(missing_ok=True)

    tables, timestamps = {}, {}
    for symbol, path in paths.items():
        header, separator, raw_bytes = path.read_bytes().partition(b"\n")
        if not separator or not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        timestamps[symbol] = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode("ascii"))
        tables[symbol] = pd.read_csv(BytesIO(raw_bytes), index_col="Date", parse_dates=["Date"])
    return tables, timestamps
# --- END DATA FETCH ---


def prepare_market(tables, symbols, benchmark, start, end):
    """Build forward total-return prices on a common exchange-session calendar."""
    dates = tables[benchmark].index
    if (not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique
            or not dates.is_monotonic_increasing or len(dates) < 2):
        raise ValueError("Expected unique, chronological Yahoo Finance sessions")
    if not (0 <= (dates[0] - start).days <= 7 and 0 <= (end - dates[-1]).days <= 7):
        raise ValueError("The market snapshot does not cover the configured dates")

    prices, dollar_volume = {}, {}
    for symbol in symbols:
        table = tables[symbol]
        if not table.index.equals(dates):
            raise ValueError(f"Unaligned market sessions for {symbol}")
        bars = table[["Open", "High", "Low", "Close"]]
        distributions = table["Dividends"] + table.get("Capital Gains", 0.0)
        volume = table["Volume"]
        if (not np.isfinite(bars.to_numpy()).all() or (bars <= 0).any().any()
                or not np.isfinite(distributions).all() or (distributions < 0).any()
                or not np.isfinite(table["Stock Splits"]).all()
                or not np.isfinite(volume).all() or (volume < 0).any()):
            raise ValueError(f"Invalid market observations for {symbol}")

        # Split-adjusted Yahoo prices and cash events use the same share basis.
        previous_close = bars["Close"].shift(1)
        overnight = (bars["Open"] + distributions) / previous_close
        intraday = bars["Close"] / bars["Open"]
        daily_growth = overnight * intraday
        daily_growth.iloc[0] = 1.0
        total_close = daily_growth.cumprod()
        prices[symbol] = bars.mul(total_close / bars["Close"], axis=0)
        dollar_volume[symbol] = bars["Close"] * volume

    adjusted = pd.concat(prices, axis=1).swaplevel(axis=1)
    return adjusted, pd.DataFrame(dollar_volume, index=dates)


def feature_panel(prices, dollar_volume):
    close = prices["Close"]
    opening = prices["Open"]
    log_close = np.log(close)
    daily_return = log_close.diff()
    change = close.diff()
    gains = change.clip(lower=0).rolling(14).sum()
    losses = (-change.clip(upper=0)).rolling(14).sum()
    rsi = gains.div((gains + losses).replace(0, np.nan))
    ema_fast = close.ewm(span=12, adjust=False, min_periods=12).mean()
    ema_slow = close.ewm(span=26, adjust=False, min_periods=26).mean()
    monthly_price = close.rolling(20)
    volume_reference = dollar_volume.rolling(21).mean()

    features = (
        daily_return,
        np.log(opening / close.shift(1)),
        np.log(close / opening),
        np.log(prices["High"] / prices["Low"]),
        log_close.diff(5),
        log_close.diff(10),
        log_close.diff(21),
        close / close.rolling(7).mean() - 1.0,
        close / close.rolling(21).mean() - 1.0,
        (ema_fast - ema_slow) / close,
        (close - monthly_price.mean()) / monthly_price.std(ddof=0).replace(0, np.nan),
        rsi,
        np.log(dollar_volume.where(dollar_volume > 0) / volume_reference.where(volume_reference > 0)),
        daily_return.rolling(21).std(ddof=0),
    )
    return np.stack([feature.to_numpy() for feature in features], axis=-1)


class Adam:
    def __init__(self, parameters, rate):
        self.parameters = parameters
        self.rate = rate
        self.moments = [np.zeros_like(p) for p in parameters]
        self.squares = [np.zeros_like(p) for p in parameters]
        self.step = 0

    def update(self, gradients):
        self.step += 1
        for p, m, v, grad in zip(self.parameters, self.moments, self.squares, gradients):
            m[:] = 0.5 * m + 0.5 * grad
            v[:] = 0.9 * v + 0.1 * grad**2
            mean = m / (1.0 - 0.5**self.step)
            variance = v / (1.0 - 0.9**self.step)
            p -= self.rate * mean / (np.sqrt(variance) + 1e-8)


def generate(inputs, parameters):
    first_weights, first_bias, second_weights, second_bias, output_weights, output_bias = parameters
    first = np.tanh(inputs @ first_weights + first_bias)
    second = np.tanh(first @ second_weights + second_bias)
    return first, second, second @ output_weights + output_bias[0]


def critic_gradient(real, fake, perturbed, parameters, penalty_weight):
    weights, bias, output = parameters
    real_features = np.tanh(real @ weights + bias)
    fake_features = np.tanh(fake @ weights + bias)
    batch_size = len(real)
    real_gradient = -(1.0 - real_features**2) * output / batch_size
    fake_gradient = (1.0 - fake_features**2) * output / batch_size

    # Differentiate the critic's input-gradient norm near each perturbed real pair.
    nearby_features = np.tanh(perturbed @ weights + bias)
    slopes = 1.0 - nearby_features**2
    weighted_slopes = slopes * output
    input_gradient = weighted_slopes @ weights.T
    norm = np.sqrt(np.sum(input_gradient**2, axis=1, keepdims=True) + 1e-12)
    penalty_gradient = (2.0 * penalty_weight / batch_size) * (norm - 1.0) * input_gradient / norm
    slope_gradient = penalty_gradient @ weights
    nearby_gradient = slope_gradient * output * (-2.0 * nearby_features * slopes)
    return (
        real.T @ real_gradient + fake.T @ fake_gradient
        + penalty_gradient.T @ weighted_slopes + perturbed.T @ nearby_gradient,
        (real_gradient + fake_gradient + nearby_gradient).sum(axis=0),
        (fake_features - real_features).mean(axis=0) + (slope_gradient * slopes).sum(axis=0),
    )


def train_generator(windows, labels, settings):
    """Fit a conditional DRAGAN using only the supplied complete training examples."""
    samples, window, feature_count = windows.shape
    raw_inputs = windows.reshape(samples, -1)
    center = raw_inputs.mean(axis=0)
    scale = np.maximum(raw_inputs.std(axis=0), 1e-8)
    label_scale = float(labels.std())
    label_center = float(labels.mean())
    if not np.isfinite(label_scale) or label_scale <= 0:
        raise ValueError("Training labels must have positive finite dispersion")

    inputs = (raw_inputs - center) / scale
    labels = (labels - label_center) / label_scale
    condition = inputs.reshape(samples, window, feature_count)[:, :, 0]
    rng = np.random.default_rng(settings["seed"])
    width = settings["width"]
    generator = (
        rng.normal(size=(inputs.shape[1], width)) / np.sqrt(inputs.shape[1]), np.zeros(width),
        rng.normal(size=(width, width)) / np.sqrt(width), np.zeros(width),
        rng.normal(size=width) / np.sqrt(width), np.zeros(1),
    )
    critic = (
        rng.normal(size=(window + 1, width)) / np.sqrt(window + 1), np.zeros(width),
        rng.normal(size=width) / np.sqrt(width),
    )
    gen_optimizer = Adam(generator, settings["learning_rate"])
    critic_optimizer = Adam(critic, settings["learning_rate"])
    batch_size = settings["batch_size"]

    for _ in range(settings["updates"]):
        batch = rng.integers(samples, size=batch_size)
        x, y, history = inputs[batch], labels[batch], condition[batch]
        first, second, forecast = generate(x, generator)
        real = np.column_stack((history, y))
        fake = np.column_stack((history, forecast))
        perturbed = real + rng.normal(scale=settings["penalty_noise_sd"], size=real.shape)
        critic_optimizer.update(critic_gradient(real, fake, perturbed, critic, settings["penalty_weight"]))

        weights, bias, output = critic
        real_features = np.tanh(real @ weights + bias)
        fake_features = np.tanh(fake @ weights + bias)
        feature_gap = (fake_features - real_features).mean(axis=0)
        feature_gradient = -output + 2.0 * settings["match_weight"] * feature_gap
        forecast_gradient = (feature_gradient * (1.0 - fake_features**2)) @ weights[-1]
        forecast_gradient += settings["supervised_weight"] * np.clip(forecast - y, -1.0, 1.0)
        forecast_gradient /= batch_size

        second_gradient = forecast_gradient[:, None] * generator[4] * (1.0 - second**2)
        first_gradient = (second_gradient @ generator[2].T) * (1.0 - first**2)
        gen_optimizer.update((
            x.T @ first_gradient, first_gradient.sum(axis=0),
            first.T @ second_gradient, second_gradient.sum(axis=0),
            second.T @ forecast_gradient, np.array([forecast_gradient.sum()]),
        ))

    return generator, center, scale, label_center, label_scale


def monthly_targets(features, openings, start, oos_start, execution, model):
    """Map prior month-end signals to later fills on the observed session calendar."""
    dates = openings.index
    lag = execution["lag_sessions"]
    window = model["window"]
    horizon = model["horizon_sessions"]
    maturity = lag + horizon
    labels = np.log(openings.shift(-maturity) / openings.shift(-lag)).to_numpy()
    padded = np.pad(features, ((window - 1, 0), (0, 0), (0, 0)), constant_values=np.nan)
    windows = np.stack([padded[i:i + len(dates)] for i in range(window)], axis=2)
    month = dates.to_period("M")
    signal_rows = np.flatnonzero(month[1:] != month[:-1])
    last_is_row = dates.searchsorted(oos_start) - 1
    eligible_count = ceil(execution["top_fraction"] * openings.shape[1])
    targets = {}
    previous_fit_row = None
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        if fill_row >= len(dates) or dates[fill_row] < start:
            continue
        fit_row = min(signal_row, last_is_row)
        if fit_row != previous_fit_row:
            last_sample = fit_row - maturity
            first_sample = last_sample - model["training_sessions"] + 1
            if first_sample < window - 1:
                raise ValueError("The first signal has insufficient training history")
            train_x = windows[first_sample:last_sample + 1].reshape(-1, window, features.shape[-1])
            train_y = labels[first_sample:last_sample + 1].ravel()
            complete = np.isfinite(train_x).all(axis=(1, 2)) & np.isfinite(train_y)
            if complete.sum() < model["batch_size"]:
                raise ValueError("Insufficient complete, mature training examples")
            fitted = train_generator(train_x[complete], train_y[complete], model)
            previous_fit_row = fit_row

        generator, center, scale, label_center, label_scale = fitted
        current = windows[signal_row]
        eligible = np.flatnonzero(np.isfinite(current).all(axis=(1, 2)))
        if len(eligible) < eligible_count:
            raise ValueError(f"Insufficient signal coverage for {dates[signal_row].date()}")
        values = current[eligible].reshape(len(eligible), -1)
        _, _, forecast = generate((values - center) / scale, generator)
        scores = label_center + label_scale * forecast
        if not np.isfinite(scores).all():
            raise ValueError(f"Nonfinite model output for {dates[signal_row].date()}")
        chosen = eligible[np.argsort(-scores, kind="stable")[:eligible_count]]
        weights = np.zeros(openings.shape[1])
        weights[chosen] = 1.0 / eligible_count
        targets[dates[fill_row]] = weights
    return targets


def backtest(openings, closes, targets, execution, start):
    """Size at the open, execute sales first, then scale buys to available cash."""
    openings, closes = openings.loc[start:], closes.loc[start:]
    commission = execution["cost_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    sell_multiplier = (1.0 - slippage) * (1.0 - commission)
    buy_multiplier = (1.0 + slippage) * (1.0 + commission)
    units = np.zeros(openings.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for date, opening, close in zip(openings.index, openings.to_numpy(), closes.to_numpy()):
        traded_fraction = 0.0
        trades = 0
        if date in targets:
            marked_positions = units * opening
            opening_value = cash + marked_positions.sum()
            difference = opening_value * targets[date] - marked_positions
            difference[np.abs(difference) < opening_value * 1e-12] = 0.0
            sold = np.maximum(-difference, 0.0)
            bought = np.maximum(difference, 0.0)
            cash += sold.sum() * sell_multiplier
            required_cash = bought.sum() * buy_multiplier
            if required_cash > cash:
                bought *= cash / required_cash
            cash -= bought.sum() * buy_multiplier
            units += (bought - sold) / opening
            if cash < -opening_value * 1e-12 or (units < -1e-12).any():
                raise ArithmeticError(f"Trade exceeded available resources on {date.date()}")
            cash = max(cash, 0.0)  # Remove floating-point roundoff after cash scaling.
            units = np.maximum(units, 0.0)
            traded_fraction = (sold.sum() + bought.sum()) / opening_value
            trades = np.count_nonzero(sold) + np.count_nonzero(bought)

        value = cash + units @ close
        daily_results.append((value / previous_value - 1.0, traded_fraction, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=openings.index, columns=["return", "traded_fraction", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("A metric period has missing returns or fewer than two sessions")
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    annual_scale = np.sqrt(ANNUAL_SESSIONS)
    return {
        "cagr": float(growth[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1.0),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(annual_scale * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annual_scale * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["traded_fraction"].mean() * ANNUAL_SESSIONS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, oos_start):
    is_mask = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_mask], cash_returns),
        "oos": metrics(daily_results.loc[~is_mask], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data, execution, model = (config[key] for key in ("data", "execution", "model"))
    universe, benchmark, cash_proxy = (data[key] for key in ("universe", "benchmark", "cash_proxy"))
    symbols = [*universe, benchmark, cash_proxy]
    warmup_start, start, oos_start, end = (
        pd.Timestamp(data[key]) for key in ("warmup_start", "backtest_start", "oos_start", "end")
    )
    if (not warmup_start < start < oos_start < end or len(set(symbols)) != len(symbols)
            or not all(symbol.isascii() and symbol.isupper() and symbol.isalpha() for symbol in symbols)
            or not universe or type(execution["lag_sessions"]) is not int or execution["lag_sessions"] < 1
            or not 0 < execution["top_fraction"] <= 1
            or not all(0 <= execution[key] < 10_000 for key in ("cost_bps", "slippage_bps"))):
        raise ValueError("Invalid universe, periods, execution lag or friction")
    for key in ("window", "training_sessions", "horizon_sessions", "width", "updates", "batch_size"):
        if type(model[key]) is not int or model[key] <= 0:
            raise ValueError(f"Expected a positive integer for model.{key}")
    if (not 0 < model["learning_rate"] <= 1
            or not all(np.isfinite(model[key]) and model[key] > 0 for key in (
                "penalty_weight", "penalty_noise_sd", "match_weight", "supervised_weight"
            ))):
        raise ValueError("Expected positive finite model coefficients")

    tables, timestamps = fetch_market_tables(symbols, warmup_start.date(), end.date())
    prices, dollar_volume = prepare_market(tables, symbols, benchmark, warmup_start, end)
    opening, close = prices["Open"][universe], prices["Close"][universe]
    stock_prices = prices.loc[:, prices.columns.get_level_values(1).isin(universe)]
    features = feature_panel(stock_prices, dollar_volume[universe])
    first = opening.loc[start:].index[0]
    cash_returns = prices["Close"][cash_proxy].pct_change(fill_method=None)
    cash_returns.loc[first] = prices["Close"].at[first, cash_proxy] / prices["Open"].at[first, cash_proxy] - 1.0
    is_tables = {symbol: table.loc[table.index < oos_start] for symbol, table in tables.items()}
    is_prices, is_volume = prepare_market(
        is_tables, symbols, benchmark, warmup_start, oos_start - pd.Timedelta(days=1)
    )
    is_opening, is_close = is_prices["Open"][universe], is_prices["Close"][universe]
    is_features = feature_panel(is_prices.loc[:, stock_prices.columns], is_volume[universe])
    is_cash_returns = cash_returns.loc[cash_returns.index < oos_start]

    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_BASIS}", flush=True)
    print("ROBUSTNESS (IS ONLY)", flush=True)
    reference_targets = monthly_targets(is_features, is_opening, start, oos_start, execution, model)
    reference = backtest(is_opening, is_close, reference_targets, execution, start)
    print("DEFAULT | " + json.dumps(metrics(reference, is_cash_returns), allow_nan=False), flush=True)
    windows = config["robustness"]["windows"]
    multiplier = config["robustness"]["friction_multiplier"]
    stressed = {**execution, **{key: execution[key] * multiplier for key in ("cost_bps", "slippage_bps")}}
    if (len(set(windows)) != len(windows) or model["window"] in windows
            or any(type(window) is not int or window <= 0 for window in windows)
            or not multiplier > 1 or stressed == execution
            or not all(stressed[key] < 10_000 for key in ("cost_bps", "slippage_bps"))):
        raise ValueError("Invalid or duplicate robustness specifications")
    for window in windows:
        alternative = {**model, "window": window}
        targets = monthly_targets(is_features, is_opening, start, oos_start, execution, alternative)
        daily = backtest(is_opening, is_close, targets, execution, start)
        print(f"WINDOW {window} | " + json.dumps(metrics(daily, is_cash_returns), allow_nan=False), flush=True)
    daily = backtest(is_opening, is_close, reference_targets, stressed, start)
    print(f"FRICTION {multiplier:g}x | " + json.dumps(metrics(daily, is_cash_returns), allow_nan=False), flush=True)

    targets = monthly_targets(features, opening, start, oos_start, execution, model)
    official = backtest(opening, close, targets, execution, start)
    pd.testing.assert_frame_equal(official.loc[official.index < oos_start], reference, check_exact=True)
    if official["n_trades"].sum() <= 0:
        raise RuntimeError("The default backtest recorded no trades")
    baseline = backtest(prices["Open"][[benchmark]], prices["Close"][[benchmark]],
                        {first: np.ones(1)}, execution, start)
    results = {
        "strategy": config["strategy"],
        "data_range": f"{official.index[0].date()} to {official.index[-1].date()}",
        **period_metrics(official, cash_returns, oos_start),
        "benchmark": {"name": f"{benchmark} buy and hold", **period_metrics(baseline, cash_returns, oos_start)},
    }
    print("LOOKAHEAD_SELF_CHECK: month-end close signals fill at a later open; sizing and fees use that open.")
    print("LOOKAHEAD_SELF_CHECK: close and volume features use completed bars. Ex-date events enter on their dates. BIL enters metrics only.")
    print("LOOKAHEAD_SELF_CHECK: Yahoo bars and distributions are split-consistent; reinvestment is forward from ex-date opens.")
    print("LOOKAHEAD_SELF_CHECK: mature labels and fit-local scaling; OOS fit freezes at the IS cutoff; isolated IS matches the official prefix.")
    print(f"已回测 | {results['data_range']}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()} strategy | " + json.dumps(results[period], allow_nan=False))
        print(f"{period.upper()} benchmark | " + json.dumps(results["benchmark"][period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(windows) + 2}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

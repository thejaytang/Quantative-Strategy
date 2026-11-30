"""VP-MACD research backtest for U.S. index ETFs.

Paper (CC BY 4.0): Lin, Lin, Zhang, Zheng and Wang (2026),
A Volume-Price-Adjusted MACD Trading Strategy with Sensitivity Calibration for U.S. Equity Indices
https://arxiv.org/abs/2604.26063
https://arxiv.org/html/2604.26063v1

Read-only comparisons (no external strategy code copied):
Finta VW_MACD (LGPL-3.0-or-later)
https://github.com/peerchemist/finta/blob/master/finta/finta.py
https://github.com/peerchemist/finta/blob/master/LICENSE
https://pypi.org/project/finta/
Pandas TA Classic vwmacd (MIT)
https://github.com/xgboosted/pandas-ta-classic/blob/main/pandas_ta_classic/momentum/vwmacd.py
https://github.com/xgboosted/pandas-ta-classic/blob/main/LICENSE
https://pypi.org/project/pandas-ta-classic/
QuantConnect public example (no example license identified)
https://www.quantconnect.com/terminal/cache/embedded_backtest_55c1e55e4b2fcdf83a29360f7408018a.html
Limex replication announcement (no code or license identified in public material)
https://www.linkedin.com/posts/limexcom_qca-the-gappdf-activity-7496204782232248320-v1pG
https://quantspace.limex.pro/qca

Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF bars and cash distributions.
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def fetch_data(config):
    """Return the untransformed yfinance table and the snapshot timestamp."""
    symbols = [*config["universe"], config["risk_free"]]
    start = config["warmup_start"]
    end = (pd.Timestamp(config["end"]) + pd.Timedelta(days=1)).date().isoformat()
    identity = json.dumps([sorted(symbols), start, end])
    cache_dir = Path("data_cache")
    cache_file = cache_dir / f"yahoo_daily_raw_{sha256(identity.encode()).hexdigest()[:16]}.csv"

    if not cache_file.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw = yf.download(
                symbols, start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, rounding=False,
                group_by="ticker", multi_level_index=True, ignore_tz=True,
                threads=True, progress=False, timeout=12,
            )
        if raw is None or raw.empty or any(
            (symbol, "Close") not in raw or raw[symbol]["Close"].isna().all()
            for symbol in symbols
        ):
            raise RuntimeError("Yahoo Finance did not return daily bars for every requested ETF")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a DataFrame, so serialize it without rounding or column selection.
        payload = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode()
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(payload)
                temporary.close()
                temporary_path.replace(cache_file)
            finally:
                temporary_path.unlink(missing_ok=True)

    with cache_file.open(encoding="utf-8", newline="") as cached:
        header = cached.readline().rstrip("\n")
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing data timestamp in {cache_file}")
        fetched_at = header.removeprefix("# fetched_at=")
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError(f"Data timestamp needs a UTC offset in {cache_file}")
        raw = pd.read_csv(cached, header=[0, 1], index_col=0)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class SignalSpec:
    fast_span: int
    slow_span: int
    signal_span: int
    volume_window: int
    range_std_window: int
    sensitivity: dict[str, float]


def prepare_data(raw, config):
    dates = pd.DatetimeIndex(pd.to_datetime(raw.index, errors="raise"), name="Date")
    if dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Daily bars must have ascending and unique session dates")
    if not raw.columns.is_unique:
        raise ValueError("Duplicate fields in the Yahoo Finance table")

    prices = raw.set_axis(dates).loc[config["warmup_start"]:config["end"]]
    universe = config["universe"]
    required = ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
    market = prices.loc[:, pd.IndexSlice[universe, required]].copy()
    if not np.isfinite(market.to_numpy(dtype=float)).all():
        raise ValueError("Missing or nonfinite data on the shared equity ETF sessions")
    for symbol in universe:
        bars = market[symbol]
        if (bars[["Open", "High", "Low", "Close"]] <= 0).any().any():
            raise ValueError(f"Nonpositive OHLC for {symbol}")
        if (bars["High"] < bars["Low"]).any() or (bars[["Volume", "Dividends"]] < 0).any().any():
            raise ValueError(f"Invalid daily range, volume or dividend for {symbol}")
        if bars["Stock Splits"].ne(0).any():
            raise ValueError(f"{symbol} split in the sample or warmup. Volume continuity needs review.")
        # ETF capital gains, when present, are separate cash distributions in this feed.
        capital_gains = prices[symbol].get("Capital Gains")
        if capital_gains is not None:
            if not np.isfinite(capital_gains).all() or capital_gains.lt(0).any():
                raise ValueError(f"Invalid capital gains distributions for {symbol}")
            market[(symbol, "Dividends")] = bars["Dividends"] + capital_gains

    reference = prices[(config["risk_free"], "Adj Close")]
    if not np.isfinite(reference).all() or reference.le(0).any():
        raise ValueError("Missing or invalid BIL adjusted closes on the common session dates")
    return market, reference.pct_change(fill_method=None)


def make_specs(config, official):
    trials = config["robustness"]
    variants = []
    for step in trials["sensitivity_steps"]:
        sensitivities = {
            symbol: round(sensitivity + step, 6)
            for symbol, sensitivity in official.sensitivity.items()
        }
        variants.append((f"lambda_shift_{step:+g}", replace(official, sensitivity=sensitivities), 1.0, True))
    for window in trials["joint_windows"]:
        spec = replace(official, volume_window=window, range_std_window=window)
        variants.append((f"both_windows_{window}", spec, 1.0, True))
    friction_multiplier = float(trials["friction_multiplier"])
    variants.append((f"friction_x{friction_multiplier:g}", official, friction_multiplier, True))
    plain = replace(official, sensitivity=dict.fromkeys(official.sensitivity, 1.0))
    variants.append(("plain_close_macd", plain, 1.0, False))
    return variants


def validate_settings(config, official, variants):
    start = pd.Timestamp(config["start"])
    split = pd.Timestamp(config["oos_start"])
    end = pd.Timestamp(config["end"])
    if not pd.Timestamp(config["warmup_start"]) < start < split <= end:
        raise ValueError("Warmup, sample and OOS dates are out of order")
    universe = config["universe"]
    if not universe or len(set(universe)) != len(universe) or set(universe) != set(official.sensitivity):
        raise ValueError("Each equity ETF needs exactly one sensitivity setting")
    if not set(universe) <= {"SPY", "QQQ", "DIA"} or config["risk_free"] != "BIL":
        raise ValueError("This study supports SPY, QQQ and DIA with BIL as the cash reference")
    lag = config["signal_lag_sessions"]
    if not isinstance(lag, int) or isinstance(lag, bool) or lag < 1:
        raise ValueError("The signal-to-fill lag must be at least one trading session")
    if not all(np.isfinite(config[k]) and config[k] > 0 for k in ("initial_capital", "annualization_sessions")):
        raise ValueError("Initial capital and the annualization factor must be finite and positive")
    if not 0 < official.fast_span < official.slow_span or official.signal_span < 2:
        raise ValueError("EMA spans must satisfy 0 < fast < slow and signal >= 2")
    for _, spec, multiplier, _ in [("default", official, 1.0, True), *variants]:
        if min(spec.volume_window, spec.range_std_window) < 2:
            raise ValueError("The volume and range windows need at least two sessions")
        if not all(0.8 <= value <= 1.0 for value in spec.sensitivity.values()):
            raise ValueError("Sensitivity is outside the paper's calibration grid [0.8, 1.0]")
        if not multiplier > 0 or not all(
            0 <= multiplier * config[k] < 10000 for k in ("cost_bps", "slippage_bps")
        ):
            raise ValueError("Costs and slippage must be nonnegative and below 100% per side")
    return start, split, end


def adjusted_price(bars, spec):
    daily_range = bars["High"] - bars["Low"]
    range_deviation = daily_range.rolling(spec.range_std_window).std(ddof=1)
    candle_body = (bars["Close"] - bars["Open"]).abs()
    body_share = candle_body.div(daily_range.where(daily_range > 0)).where(daily_range > 0, 0.0)
    volume = bars["Volume"]
    # The close in the numerator of Eq. (8) cancels the close in Eq. (9).
    weighted_sum = (volume * range_deviation * body_share).rolling(spec.volume_window).sum()
    volume_sum = volume.rolling(spec.volume_window).sum()
    return weighted_sum.div(volume_sum.where(volume_sum > 0)).shift(1)


def open_events(market, spec, lag, use_adjusted_price=True):
    events = pd.DataFrame(index=market.index)
    for symbol, sensitivity in spec.sensitivity.items():
        bars = market[symbol]
        price = adjusted_price(bars, spec) if use_adjusted_price else bars["Close"]
        fast = price.ewm(span=spec.fast_span, adjust=False).mean()
        slow = price.ewm(span=spec.slow_span, adjust=False, min_periods=spec.slow_span).mean()
        line = fast - slow
        signal = line.ewm(span=spec.signal_span, adjust=False, min_periods=spec.signal_span).mean()
        entry_gap = (line - sensitivity * signal).where(price.notna())
        exit_gap = (line - signal).where(price.notna())
        enter = entry_gap.gt(0) & entry_gap.shift(1).le(0)
        exit_ = exit_gap.lt(0) & exit_gap.shift(1).ge(0)
        # For an ambiguous bar give the exit event priority.
        events[symbol] = np.select([exit_, enter], [-1, 1], default=0)
    return events.shift(lag, fill_value=0)


def simulate(market, events, config, friction_multiplier=1.0):
    symbols = events.columns
    opens = market.xs("Open", level=1, axis=1)[symbols].to_numpy(dtype=float)
    closes = market.xs("Close", level=1, axis=1)[symbols].to_numpy(dtype=float)
    payouts = market.xs("Dividends", level=1, axis=1)[symbols].to_numpy(dtype=float)
    initial = config["initial_capital"]
    fee = config["cost_bps"] * friction_multiplier / 10000.0
    slippage = config["slippage_bps"] * friction_multiplier / 10000.0
    cash = np.full(len(symbols), initial / len(symbols), dtype=float)
    positions = np.zeros(len(symbols), dtype=float)
    daily_values = np.empty(len(events), dtype=float)
    daily_turnover = np.empty(len(events), dtype=float)
    fills = np.empty(len(events), dtype=int)

    for date_index, event in enumerate(events.to_numpy()):
        opening = opens[date_index]
        cash += positions * payouts[date_index]
        pretrade_value = cash.sum() + positions @ opening

        sell = (event == -1) & (positions > 0)
        buy = (event == 1) & (positions == 0) & (cash > 0)
        sell_notional = positions[sell] * opening[sell]
        cash[sell] += sell_notional * (1.0 - slippage) * (1.0 - fee)
        positions[sell] = 0.0
        positions[buy] = cash[buy] / (opening[buy] * (1.0 + slippage) * (1.0 + fee))
        cash[buy] = 0.0  # The purchase uses exactly this sleeve's available cash, including friction.

        if (cash < 0).any() or (positions < 0).any():
            raise RuntimeError("The simulation produced a negative cash balance or position")
        traded = sell_notional.sum() + positions[buy] @ opening[buy]
        daily_turnover[date_index] = traded / pretrade_value
        fills[date_index] = np.count_nonzero(sell | buy)
        daily_values[date_index] = cash.sum() + positions @ closes[date_index]

    previous = np.r_[initial, daily_values[:-1]]
    return pd.DataFrame(
        {"return": daily_values / previous - 1.0, "turnover": daily_turnover, "fills": fills},
        index=events.index,
    )


def summarize(daily, reference_returns, annualization):
    if len(daily) < 2:
        raise ValueError("A reported period needs at least two sessions")
    returns = daily["return"]
    excess = returns - reference_returns.loc[daily.index]
    if not np.isfinite(excess).all():
        raise ValueError("Missing return or cash reference in the reported period")
    deviation = returns.std(ddof=1)
    excess_deviation = excess.std(ddof=1)
    scale = np.sqrt(annualization)
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    drawdown = (growth / np.maximum.accumulate(growth) - 1.0).min()
    return {
        "cagr": float(growth[-1] ** (annualization / len(daily)) - 1.0),
        "ann_vol": float(deviation * scale),
        "sharpe": float(returns.mean() / deviation * scale) if deviation > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_deviation * scale) if excess_deviation > 0 else None,
        "max_drawdown": float(drawdown),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * annualization),
        "n_trades": int(daily["fills"].sum()),
    }


def period_reports(daily, sample_split, reference_returns, annualization):
    return {
        "is": summarize(daily.loc[daily.index < sample_split], reference_returns, annualization),
        "oos": summarize(daily.loc[daily.index >= sample_split], reference_returns, annualization),
        "full": summarize(daily, reference_returns, annualization),
    }


def print_json(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False, ensure_ascii=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    official = SignalSpec(**config["signal"])
    variants = make_specs(config, official)
    start, split, end = validate_settings(config, official, variants)
    lag = config["signal_lag_sessions"]
    annualization = config["annualization_sessions"]

    raw, fetched_at = fetch_data(config)
    market, reference = prepare_data(raw, config)
    trading_market = market.loc[start:end]
    if (trading_market.empty or trading_market.index[0] - start > pd.Timedelta(days=7)
            or end - trading_market.index[-1] > pd.Timedelta(days=7)):
        raise ValueError("Market data do not cover the requested sample")
    longest_input = max(
        spec.volume_window + spec.range_std_window for spec in [official, *(trial[1] for trial in variants)]
    )
    warmup_minimum = longest_input + 5 * official.slow_span + official.signal_span + lag + 2
    if (market.index < start).sum() < warmup_minimum:
        raise ValueError("Too few warmup sessions for the indicator and its nearby variants")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False; equity ETF split-adjusted OHLC with "
          "explicit ex-date cash distributions; BIL split/dividend-adjusted close")
    print(f"SESSIONS: IS {int((trading_market.index < split).sum())}; "
          f"OOS {int((trading_market.index >= split).sum())}")

    # Delimit the input itself before running sensitivity checks.
    is_market = market.loc[market.index < split]
    is_trading = trading_market.loc[trading_market.index < split]
    is_reference = reference.loc[reference.index < split]
    is_events = open_events(is_market, official, lag).loc[is_trading.index]
    is_daily = simulate(is_trading, is_events, config)
    trials = 1
    print("ROBUSTNESS (IS ONLY)")
    print_json("default", summarize(is_daily, is_reference, annualization))
    for label, spec, friction, use_adjusted_price in variants:
        events = open_events(is_market, spec, lag, use_adjusted_price).loc[is_trading.index]
        variant_daily = simulate(is_trading, events, config, friction)
        trials += 1
        print_json(label, summarize(variant_daily, is_reference, annualization))

    official_events = open_events(market, official, lag).loc[trading_market.index]
    daily = simulate(trading_market, official_events, config)
    # The complete input must not change any in-sample events, fills or returns.
    pd.testing.assert_frame_equal(official_events.loc[is_events.index], is_events, check_exact=True)
    pd.testing.assert_frame_equal(daily.loc[is_daily.index], is_daily, check_exact=True)
    report = period_reports(daily, split, reference, annualization)
    if report["is"]["n_trades"] == 0 or report["oos"]["n_trades"] == 0:
        raise RuntimeError("No simulated fills in an official evaluation period")

    passive_events = pd.DataFrame(0, index=trading_market.index, columns=official_events.columns)
    passive_events.iloc[0] = 1
    passive_daily = simulate(trading_market, passive_events, config)
    benchmark = period_reports(passive_daily, split, reference, annualization)
    for period in ("is", "oos", "full"):
        print_json(period.upper(), report[period])
        print_json(f"BENCHMARK EQUAL-WEIGHT BUY AND HOLD {period.upper()}", benchmark[period])
    print("LOOK_AHEAD_CHECK: Prior-session feature window, lagged open fills and open-only sizing; "
          "market bars known by the execution day; split events checked and dividends credited ex-date; "
          "fixed parameters, IS-only variants and identical IS prefix with or without OOS input.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        **report,
        "benchmark": benchmark["full"],
    })


if __name__ == "__main__":
    main()

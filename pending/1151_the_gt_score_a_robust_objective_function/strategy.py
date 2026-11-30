"""Portfolio GT-Score with walk-forward MACD selection.

Paper: Alexander Sheppert, The GT-Score: A Robust Objective Function for
Reducing Overfitting in Data-Driven Trading Strategies (2026), CC BY 4.0.
https://arxiv.org/abs/2602.00080
https://www.mdpi.com/1911-8074/19/1/60
Paper supplement link: https://www.mdpi.com/article/10.3390/jrfm19010060/s1
Code references, consulted without copying:
- Author implementation (MIT): https://github.com/shep-analytics/gt_score
- Boutquin.Numerics (Apache-2.0): https://github.com/boutquin/Boutquin.Numerics
  Package documentation: https://www.nuget.org/packages/Boutquin.Numerics/2.0.0
Data source: Yahoo Finance via yfinance (Apache-2.0),
https://pypi.org/project/yfinance/
"""

import json
import signal
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def load_bars(tickers, start, end):
    from hashlib import sha256
    from io import BytesIO
    from tempfile import TemporaryDirectory

    import yfinance as yf
    from curl_cffi.requests import Session, exceptions

    class YahooFinanceSession(Session):
        def request(self, method, url, **options):
            allowed = (
                "https://query1.finance.yahoo.com/",
                "https://query2.finance.yahoo.com/",
                "https://finance.yahoo.com/",
            )
            if not url.startswith(allowed):
                # yfinance can fetch public charts without a Yahoo consent cookie.
                raise exceptions.ChunkedEncodingError("Only Yahoo Finance hosts are allowed")
            options["allow_redirects"] = False
            return super().request(method, url, **options)

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    request_key = f"{start:%Y-%m-%d}|{end:%Y-%m-%d}|{','.join(tickers)}|1d|adjusted"
    cache_file = cache / f"yahoo_{sha256(request_key.encode()).hexdigest()[:16]}.csv"
    if cache_file.exists():
        header, csv_bytes = cache_file.read_bytes().split(b"\n", 1)
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch time in {cache_file}")
        fetched_at = header[len(b"# fetched_at="):].decode("ascii")
        datetime.fromisoformat(fetched_at)
    else:
        with TemporaryDirectory(prefix="yfinance_", dir=cache) as scratch:
            yf.set_tz_cache_location(scratch)
            with YahooFinanceSession(impersonate="chrome") as session:
                bars = yf.download(
                    tickers, start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"),
                    interval="1d", auto_adjust=True, repair=False, keepna=True,
                    progress=False, threads=4, timeout=12, session=session,
                )
            if bars is None or bars.empty:
                raise RuntimeError("Yahoo Finance returned no price bars")
            validate_bars(bars, tickers, start, end)
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance returns a table. Preserve its untouched CSV serialization.
            csv_bytes = bars.to_csv(lineterminator="\n").encode("utf-8")
            temporary = Path(scratch) / "download.csv"
            temporary.write_bytes(f"# fetched_at={fetched_at}\n".encode("ascii") + csv_bytes)
            temporary.replace(cache_file)

    raw_bars = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw_bars, fetched_at
# --- END DATA FETCH ---


def validate_bars(bars, tickers, start, end):
    if not isinstance(bars.index, pd.DatetimeIndex):
        raise ValueError("The daily bars need a date index")
    if not bars.index.is_monotonic_increasing or not bars.index.is_unique:
        raise ValueError("The daily bars need unique, increasing dates")
    if not start <= bars.index[0] < start + pd.Timedelta(days=8):
        raise ValueError("Missing bars near the configured start")
    if not end - pd.Timedelta(days=8) <= bars.index[-1] < end:
        raise ValueError("Missing bars near the configured end")
    required = pd.MultiIndex.from_product([["Open", "Close"], tickers])
    values = bars.reindex(columns=required).to_numpy()
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Missing, nonpositive, or invalid opens/closes in the Yahoo panel")


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    close_table: pd.DataFrame
    benchmark: pd.DataFrame
    risk_free: pd.Series


def prepare_market(bars, config):
    assets = config["universe"]
    closes = bars["Close"][assets]
    benchmark = bars.loc[:, [("Open", config["benchmark"]), ("Close", config["benchmark"])]]
    risk_free = bars["Close"][config["risk_free"]].pct_change()
    return Market(
        bars.index, bars["Open"][assets].to_numpy(), closes.to_numpy(), closes,
        benchmark.droplevel(1, axis=1), risk_free,
    )


def rebalance(positions, cash, target_weights, rate):
    opening_value = cash + positions.sum()
    desired = target_weights * opening_value
    sales = np.maximum(positions - desired, 0)
    buys = np.maximum(desired - positions, 0)
    available = cash + sales.sum() * (1 - rate)
    buy_cost = buys.sum() * (1 + rate)
    if buy_cost > available:
        buys *= available / buy_cost
    remaining = available - buys.sum() * (1 + rate)
    if remaining < -1e-12 * opening_value:
        raise ArithmeticError("Rebalance exceeded available cash")
    exits = np.count_nonzero((sales > 0) & (desired == 0))
    fills = np.count_nonzero(sales) + np.count_nonzero(buys)
    turnover = (sales.sum() + buys.sum()) / opening_value
    positions += buys - sales
    return max(0.0, remaining), turnover, fills, exits


def simulate(dates, opens, closes, targets, rate):
    # At each step positions start at the previous close's dollar values.
    positions = np.zeros(opens.shape[1])
    cash = 1.0
    previous_value = cash
    previous_close = opens[0]
    daily = np.empty((len(dates), 4))
    for day, (opening, closing, target) in enumerate(zip(opens, closes, targets)):
        positions *= opening / previous_close
        turnover = fills = exits = 0
        if np.isfinite(target[0]):
            cash, turnover, fills, exits = rebalance(positions, cash, target, rate)
        positions *= closing / opening
        value = cash + positions.sum()
        daily[day] = value / previous_value - 1, turnover, fills, exits
        previous_close = closing
        previous_value = value
    return pd.DataFrame(daily, index=dates, columns=["return", "turnover", "fills", "exits"])


def benchmark_path(market, rows, rate):
    window = market.benchmark.iloc[rows]
    targets = np.full((len(window), 1), np.nan)
    targets[0] = 1.0
    return simulate(
        window.index, window[["Open"]].to_numpy(), window[["Close"]].to_numpy(),
        targets, rate,
    )


def make_targets(close_table, pairs, signal_span, lag, max_sectors):
    months = pd.Series(close_table.index.to_period("M"), index=close_table.index)
    first_session = months.ne(months.shift())
    first_session.iloc[0] = False
    fill_days = first_session.shift(lag - 1, fill_value=False)
    averages = {
        span: close_table.ewm(span=span, adjust=False, min_periods=span).mean()
        for span in sorted({span for pair in pairs for span in pair})
    }
    targets = {}
    for fast, slow in pairs:
        macd = averages[fast] - averages[slow]
        signal_line = macd.ewm(span=signal_span, adjust=False, min_periods=signal_span).mean()
        scores = ((macd - signal_line) / close_table).shift(lag).loc[fill_days]
        rank = scores.rank(axis=1, ascending=False, method="first")
        weights = (scores.gt(0) & rank.le(max_sectors)).astype(float) / max_sectors
        targets[fast, slow] = weights.reindex(close_table.index).to_numpy()
    return targets


def gt_loss(results, benchmark_returns, min_exits, epsilon):
    exits = int(results["exits"].sum())
    if exits < min_exits:
        return 200.0 + (min_exits - exits)

    returns = results["return"].to_numpy()
    mean = returns.mean()
    deviation = returns.std()
    z = (mean - benchmark_returns.mean()) * np.sqrt(len(returns)) / max(deviation, epsilon)
    if z <= 1:
        penalty = 100 * -np.expm1(z - 1)
        return penalty + 100 * (z <= 0)
    log_growth = np.cumsum(np.log1p(returns))
    consistency = np.corrcoef(np.arange(len(returns)), log_growth)[0, 1] ** 2
    downside = np.sqrt(np.mean(np.minimum(returns, 0) ** 2))
    return -mean * np.log(z) * consistency / (downside + epsilon)


def fit_window(market, targets, anchor, model, rate):
    train_end = anchor - pd.Timedelta(days=model["embargo_days"])
    train_start = train_end - pd.DateOffset(years=model["training_years"])
    first, stop = market.dates.searchsorted([train_start, train_end])
    if first < 3 * max(model["slow_spans"]) or stop - first < 252:
        raise ValueError("Insufficient warm-up or training bars before the selection date")
    rows = slice(first, stop)
    benchmark_returns = benchmark_path(market, rows, rate)["return"].to_numpy()
    ranking = []
    for pair, weights in targets.items():
        result = simulate(
            market.dates[rows], market.opens[rows], market.closes[rows], weights[rows], rate,
        )
        loss = gt_loss(result, benchmark_returns, model["min_exits"], model["downside_epsilon"])
        if not np.isfinite(loss):
            raise ArithmeticError("Nonfinite GT loss")
        ranking.append((loss, pair, int(result["exits"].sum())))
    loss, winner, exits = min(ranking)
    print(
        f"FIT {anchor.date()} | training {market.dates[first].date()}.."
        f"{market.dates[stop - 1].date()} | fast={winner[0]} slow={winner[1]} "
        f"loss={loss:.6f} exits={exits}"
    )
    return winner, len(ranking)


def run_path(market, config, signal_span, rate, include_oos):
    dates = config["dates"]
    start = pd.Timestamp(dates["evaluation_start"])
    oos = pd.Timestamp(dates["oos_start"])
    model = config["model"]
    pairs = list(product(model["fast_spans"], model["slow_spans"]))
    targets = make_targets(
        market.close_table, pairs, signal_span,
        config["execution"]["signal_lag_sessions"], model["max_sectors"],
    )
    anchors = list(pd.date_range(start, oos, freq="YS", inclusive="left"))
    if include_oos:
        anchors.append(oos)
    chosen_weights = np.full(market.opens.shape, np.nan)
    evaluations = 0
    for anchor, next_anchor in zip(anchors, anchors[1:] + [market.dates[-1] + pd.Timedelta(days=1)]):
        winner, tried = fit_window(market, targets, anchor, model, rate)
        first, stop = market.dates.searchsorted([anchor, next_anchor])
        chosen_weights[first:stop] = targets[winner][first:stop]
        evaluations += tried

    rows = slice(market.dates.searchsorted(start), None)
    path = simulate(
        market.dates[rows], market.opens[rows], market.closes[rows], chosen_weights[rows], rate,
    )
    return path, evaluations


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.reindex(daily_results.index).to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    sessions = len(returns)
    if sessions < 2 or not np.isfinite(excess).all():
        raise ValueError("Missing daily returns or insufficient observations for this period")

    def sharpe(values):
        std = values.std(ddof=1)
        return float(np.sqrt(252) * values.mean() / std) if std > 0 else 0.0

    return {
        "cagr": float(growth[-1] ** (252 / sessions) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(252)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() * 252 / sessions),
        "n_trades": int(daily_results["fills"].sum()),
    }


def read_config():
    with Path("config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    dates = config["dates"]
    start = pd.Timestamp(dates["evaluation_start"])
    split = pd.Timestamp(dates["oos_start"])
    if not pd.Timestamp(dates["data_start"]) < start < split < pd.Timestamp(dates["end_exclusive"]):
        raise ValueError("Data and evaluation dates must increase")
    if any((date.month, date.day) != (1, 1) for date in (start, split)):
        raise ValueError("Evaluation and holdout must start on January 1")
    model = config["model"]
    pairs = list(product(model["fast_spans"], model["slow_spans"]))
    if not pairs or len(set(pairs)) != len(pairs) or any(not 1 < a < b for a, b in pairs):
        raise ValueError("Expected unique MACD span pairs with 1 < fast < slow")
    if not 1 <= model["max_sectors"] <= len(config["universe"]):
        raise ValueError("Maximum sectors must be within the universe")
    lag = config["execution"]["signal_lag_sessions"]
    if not isinstance(lag, int) or not 1 <= lag <= 10 or model["embargo_days"] < 30:
        raise ValueError("Require a positive signal lag of up to ten sessions and a 30-day embargo")
    if model["min_exits"] < 1 or model["downside_epsilon"] <= 0 or model["training_years"] < 1:
        raise ValueError("Invalid GT loss or training parameters")
    return config


def main():
    config = read_config()
    dates = config["dates"]
    start = pd.Timestamp(dates["data_start"])
    end = pd.Timestamp(dates["end_exclusive"])
    split = pd.Timestamp(dates["oos_start"])
    tickers = sorted(set(config["universe"]) | {config["benchmark"], config["risk_free"]})
    raw_bars, fetched_at = load_bars(tickers, start, end)
    validate_bars(raw_bars, tickers, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust total-return OHLC")

    commission = config["execution"]["commission_bps"]
    slippage = config["execution"]["slippage_bps"]
    rate = (commission + slippage) / 10_000
    robustness = config["robustness"]
    multiplier = robustness["cost_multiplier"]
    if min(commission, slippage) < 0 or multiplier <= 1 or not rate * multiplier < 1:
        raise ValueError("Invalid execution costs")
    span = config["model"]["signal_span"]
    other_spans = robustness["signal_spans"]
    if len(set([span, *other_spans])) != len(other_spans) + 1 or min([span, *other_spans]) < 2:
        raise ValueError("Signal spans must be distinct integers greater than one")

    print("ROBUSTNESS (IS only)")
    is_market = prepare_market(raw_bars.loc[raw_bars.index < split], config)
    cases = [(f"signal_span={s}", s, rate) for s in other_spans]
    cases.append((f"cost_multiplier={multiplier}", span, rate * multiplier))
    trials = 0
    for label, trial_span, trial_rate in cases:
        print(f"CASE {label}")
        path, tried = run_path(is_market, config, trial_span, trial_rate, include_oos=False)
        trials += tried
        print(f"ROBUSTNESS {label} {json.dumps(metrics(path, is_market.risk_free), allow_nan=False)}")

    print(f"OFFICIAL signal_span={span} commission_bps={commission} slippage_bps={slippage}")
    market = prepare_market(raw_bars, config)
    official, tried = run_path(market, config, span, rate, include_oos=True)
    trials += tried
    first = market.dates.get_loc(official.index[0])
    benchmark = benchmark_path(market, slice(first, None), rate)
    is_rows = official.index < split
    oos_rows = ~is_rows
    periods = {
        "is": metrics(official.loc[is_rows], market.risk_free),
        "oos": metrics(official.loc[oos_rows], market.risk_free),
        "full": metrics(official, market.risk_free),
        "benchmark": metrics(benchmark, market.risk_free),
    }
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) == 0:
        raise RuntimeError("Official path must execute trades in both periods")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for name, stats in periods.items():
        print(f"{name.upper()}: {json.dumps(stats, allow_nan=False)}")
    print(f"BENCHMARK_IS: {json.dumps(metrics(benchmark.loc[is_rows], market.risk_free), allow_nan=False)}")
    print(f"BENCHMARK_OOS: {json.dumps(metrics(benchmark.loc[oos_rows], market.risk_free), allow_nan=False)}")
    data_range = [str(official.index[0].date()), str(official.index[-1].date())]
    print(f"DATA_RANGE: {' to '.join(data_range)}")
    print("已回测")
    result = {"strategy": config["strategy"], "data_range": data_range, **periods}
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


def stop_on_timeout(_signum, _frame):
    raise SystemExit("Backtest stopped at the 13-minute runtime limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.alarm(13 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

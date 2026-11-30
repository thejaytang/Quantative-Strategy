"""Monthly ETF allocation with turnover-aware SPO+.

Paper: Smart Predict--then--Optimize Paradigm for Portfolio Optimization in
Real Markets, Wang Yi and Takashi Hasuike (2026), CC BY 4.0.
https://arxiv.org/abs/2601.04062
Method: Elmachtoub and Grigas, arXiv perpetual non-exclusive license.
https://arxiv.org/html/1710.08005
Implementation references (MIT):
https://github.com/paulgrigas/SmartPredictThenOptimize
https://raw.githubusercontent.com/paulgrigas/SmartPredictThenOptimize/master/solver/sgd.jl
https://github.com/khalil-research/PyEPO
https://khalil-research.github.io/PyEPO/
https://pypi.org/project/pyepo/
The strategy uses the oracle-based subgradient idea and independently written code.
Data source: https://finance.yahoo.com/ via yfinance.
"""

import io
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def fetch_prices(tickers, start, end):
    """Return the unmodified yfinance table and its original UTC fetch time."""
    cache = Path("data_cache")
    key = "_".join([start, end, *tickers])
    path = cache / f"yahoo_adjusted_daily_{key}.csv"
    if path.exists():
        header, body = path.read_bytes().split(b"\n", 1)
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = header.removeprefix(b"# fetched_at=").decode("ascii")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        cache.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            table = yf.download(
                tickers, start=start, end=end, interval="1d", auto_adjust=True,
                actions=True, keepna=True, ignore_tz=True, repair=False,
                progress=False, threads=True, timeout=10, multi_level_index=True,
            )
        if table is None or table.empty:
            raise RuntimeError("Yahoo Finance did not return daily prices.")
        required = [(field, ticker) for field in ("Open", "Close") for ticker in tickers]
        if any(column not in table or table[column].isna().any() for column in required):
            raise RuntimeError("Yahoo Finance returned incomplete prices for the requested ETFs.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        body = table.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache, suffix=".csv.tmp", delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            temporary.write(body)
        Path(temporary.name).replace(path)

    table = pd.read_csv(io.BytesIO(body), header=[0, 1], index_col=0, parse_dates=[0])
    return table, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame

    @property
    def dates(self):
        return self.closes.index


def read_settings():
    with Path("config.yaml").open(encoding="utf-8") as source:
        settings = yaml.safe_load(source)
    assets = settings["universe"]
    tickers = [*assets, settings["benchmark"], settings["risk_free"]]
    if not all(re.fullmatch(r"[A-Z][A-Z0-9.-]*", ticker) for ticker in tickers):
        raise ValueError("Expected US ETF tickers.")
    if len(set(assets)) != len(assets) or len(assets) < 2:
        raise ValueError("The universe must contain distinct ETFs.")
    date_keys = ("data_start", "backtest_start", "oos_start", "data_end_exclusive")
    dates = tuple(pd.Timestamp(settings[key]) for key in date_keys)
    if not dates[0] < dates[1] < dates[2] < dates[3]:
        raise ValueError("Expected strictly increasing sample and split dates.")
    for key in date_keys:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", settings[key]):
            raise ValueError(f"{key} must be a YYYY-MM-DD string.")
    model = settings["model"]
    if not 1 / len(assets) <= model["max_weight"] <= 1:
        raise ValueError("The weight cap must permit a fully invested allocation.")
    if not isinstance(settings["lag_sessions"], int) or settings["lag_sessions"] < 1:
        raise ValueError("Execution lag must be at least one session.")
    if not all(isinstance(model[key], int) and model[key] > 0 for key in (
        "training_sessions", "label_sessions", "batch_size", "epochs",
    )) or not model["learning_rate"] > 0:
        raise ValueError("Model windows and optimizer settings must be positive.")
    for bps in (settings["cost_bps"], settings["robustness"]["higher_cost_bps"]):
        if not 0 <= bps or not 0 <= settings["slippage_bps"] or bps + settings["slippage_bps"] >= 10000:
            raise ValueError("Costs must be nonnegative and less than the fill value.")
    return settings, list(dict.fromkeys(tickers))


def market_from_snapshot(raw, tickers, start, end):
    dates = raw.index
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if (
        not isinstance(dates, pd.DatetimeIndex) or dates.empty or dates.hasnans
        or not dates.is_unique or not dates.is_monotonic_increasing
        or not start <= dates[0] <= start + pd.Timedelta(days=4)
        or not end - pd.Timedelta(days=4) <= dates[-1] < end
    ):
        raise ValueError("Unexpected Yahoo Finance session dates or incomplete date range.")
    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    for prices in (opens, closes):
        values = prices.to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("All ETFs must have positive open and close prices on each session.")
    return Market(opens, closes)


def features_from_closes(closes):
    log_close = np.log(closes)
    daily = log_close.diff()
    gain = daily.clip(lower=0).rolling(14).mean()
    loss = (-daily.clip(upper=0)).rolling(14).mean()
    rsi = gain.div((gain + loss).replace(0, np.nan))
    rsi = rsi.mask((gain + loss) == 0, 0.5) - 0.5
    macd = log_close.ewm(span=12, adjust=False).mean() - log_close.ewm(span=26, adjust=False).mean()
    mean_20 = closes.rolling(20).mean()
    features = [
        daily,
        log_close.diff(21),
        log_close.diff(63),
        closes / mean_20 - 1,
        rsi,
        macd - macd.ewm(span=9, adjust=False).mean(),
        4 * closes.rolling(20).std() / mean_20,
    ]
    return np.stack([feature.to_numpy() for feature in features], axis=-1)


def optimal_weights(scores, previous, fee, cap):
    """Solve max scores·w - fee·|w-previous| over the capped simplex."""
    # Below the old weight each unit avoids a sale; above it each unit incurs a buy.
    kept = np.minimum(previous, cap)
    capacity = np.concatenate((kept, cap - kept), axis=-1)
    slope = np.concatenate((scores + fee, scores - fee), axis=-1)
    order = np.argsort(-slope, axis=-1, kind="stable")
    ordered_capacity = np.take_along_axis(capacity, order, axis=-1)
    used_before = np.cumsum(ordered_capacity, axis=-1) - ordered_capacity
    allocated = np.minimum(ordered_capacity, np.maximum(0, 1 - used_before))
    fragments = np.empty_like(allocated)
    np.put_along_axis(fragments, order, allocated, axis=-1)
    keep, add = np.split(fragments, 2, axis=-1)
    weights = keep + add
    return weights / weights.sum(axis=-1, keepdims=True)


def spo_coefficients(features, labels, previous, model, fee):
    cap = model["max_weight"]
    oracle = optimal_weights(labels, previous, fee, cap)
    coefficients = np.zeros(features.shape[-1])
    first_moment = np.zeros_like(coefficients)
    second_moment = np.zeros_like(coefficients)
    rng = np.random.default_rng(model["seed"])
    batch_size = model["batch_size"]
    step = 0
    for _ in range(model["epochs"]):
        indices = rng.permutation(len(labels))
        for start in range(0, len(labels), batch_size):
            batch = indices[start:start + batch_size]
            x = features[batch]
            # Convert the canonical cost-minimizing SPO+ to reward maximization.
            # The known fee coordinate is unchanged in the perturbed objective.
            adversary = optimal_weights(2 * (x @ coefficients) - labels[batch], previous[batch], fee, cap)
            difference = 2 * (adversary - oracle[batch])
            gradient = np.einsum("ij,ijk->k", difference, x) / len(batch)
            step += 1
            first_moment = 0.9 * first_moment + 0.1 * gradient
            second_moment = 0.999 * second_moment + 0.001 * gradient**2
            mean = first_moment / (1 - 0.9**step)
            variance = second_moment / (1 - 0.999**step)
            coefficients -= model["learning_rate"] * mean / (np.sqrt(variance) + 1e-8)
    return coefficients


def predict(features, opens, closes, signal, settings, method):
    model = settings["model"]
    horizon = model["label_sessions"]
    lag = settings["lag_sessions"]
    # At the signal close, today's open may be the latest observable label endpoint.
    train_end = signal - lag - horizon + 1
    train_start = train_end - model["training_sessions"]
    if train_start < horizon:
        raise ValueError("Insufficient warm-up before the first signal.")
    rows = np.arange(train_start, train_end)
    label_ends = rows + lag + horizon
    if label_ends[-1] > signal:
        raise RuntimeError("A training label has not matured at the signal.")

    x = features[rows]
    current = features[signal]
    if not np.isfinite(x).all() or not np.isfinite(current).all():
        raise ValueError("Insufficient feature history before the first signal.")
    mean = x.mean(axis=(0, 1))
    scale = x.std(axis=(0, 1))
    scale = np.where(scale > 1e-12, scale, 1)
    identity = np.eye(current.shape[0])
    intercepts = np.broadcast_to(identity, (len(rows), *identity.shape))
    x = np.concatenate(((x - mean) / scale, intercepts), axis=-1)
    current = np.concatenate(((current - mean) / scale, identity), axis=-1)

    labels = opens[label_ends] / opens[rows + lag] - 1
    if method == "least_squares":
        coefficients = np.linalg.lstsq(x.reshape(-1, x.shape[-1]), labels.ravel(), rcond=None)[0]
    else:
        # Historical fee references are observable, equal-weight portfolios drifted
        # since the close one label horizon earlier, independent of future outcomes.
        reference = closes[rows] / closes[rows - horizon]
        reference /= reference.sum(axis=1, keepdims=True)
        coefficients = spo_coefficients(x, labels, reference, model, settings["cost_bps"] / 10000)
    return current @ coefficients


def execute_at_open(positions, cash, prices, target, fill_rate):
    """Size from open prices and fund both costs and new units with available cash."""
    existing = positions * prices
    opening_value = cash + existing.sum()
    # Solve V + rate·|V·target - existing|_1 = opening_value for post-fee V.
    low, high = 0.0, opening_value
    for _ in range(52):
        middle = (low + high) / 2
        traded = np.abs(middle * target - existing).sum()
        if middle + fill_rate * traded <= opening_value:
            low = middle
        else:
            high = middle
    desired = low * target
    traded = np.abs(desired - existing)
    cash = opening_value - (desired.sum() + fill_rate * traded.sum())
    if cash < -1e-12 * opening_value:
        raise RuntimeError("Simulated fill exceeds available cash.")
    return (
        desired / prices, max(0.0, cash), traded.sum() / opening_value,
        int(np.count_nonzero(traded > 1e-10 * opening_value)),
    )


def simulate(market, settings, end, method="spo"):
    assets = [settings["benchmark"]] if method == "benchmark" else settings["universe"]
    closes_frame = market.closes.loc[market.dates < end, assets]
    dates = closes_frame.index
    closes = closes_frame.to_numpy()
    opens = market.opens.loc[dates, assets].to_numpy()
    features = None if method == "benchmark" else features_from_closes(closes_frame)
    start = dates.searchsorted(pd.Timestamp(settings["backtest_start"]))
    lag = settings["lag_sessions"]
    first_fill = start + lag
    if start < 1 or first_fill >= len(dates) or dates[start - 1].month == dates[start].month:
        raise ValueError("Backtest start must select a first session of a month with sufficient data.")
    positions = np.zeros(len(assets))
    cash = 1.0
    last_close_value = cash
    fill_rate = (settings["cost_bps"] + settings["slippage_bps"]) / 10000
    pending = {}
    daily_results = []
    for session in range(start, len(dates)):
        turnover = 0.0
        n_trades = 0
        target = pending.pop(session, None)
        if method == "benchmark" and session == first_fill:
            target = np.ones(1)
        if target is not None:
            positions, cash, turnover, n_trades = execute_at_open(
                positions, cash, opens[session], target, fill_rate,
            )

        closing_positions = positions * closes[session]
        closing_value = cash + closing_positions.sum()
        if session >= first_fill:
            daily_results.append((closing_value / last_close_value - 1, turnover, n_trades))
        last_close_value = closing_value

        # This date test depends only on today's session and the last observed one.
        if method != "benchmark" and dates[session - 1].month != dates[session].month:
            scores = predict(features, opens, closes, session, settings, method)
            pending[session + lag] = optimal_weights(
                scores, closing_positions / closing_value,
                settings["cost_bps"] / 10000, settings["model"]["max_weight"],
            )

    return pd.DataFrame(
        daily_results, index=dates[first_fill:], columns=["return", "turnover", "n_trades"],
    )


def report_period(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reporting period needs at least two sessions.")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    excess = returns - risk_free.loc[returns.index]
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(252)) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(252)) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def backtest_periods(daily_results, risk_free, split):
    return {
        "is": report_period(daily_results.loc[daily_results.index < split], risk_free),
        "oos": report_period(daily_results.loc[daily_results.index >= split], risk_free),
        "full": report_period(daily_results, risk_free),
    }


def run_robustness(market, settings, split):
    # Restrict the input itself to IS, including the comparison and baseline runs.
    is_market = Market(market.opens.loc[market.dates < split], market.closes.loc[market.dates < split])
    model = settings["model"]
    robustness = settings["robustness"]
    cases = [
        (f"training_sessions_{window}", {**settings, "model": {**model, "training_sessions": window}}, "spo")
        for window in robustness["training_sessions"]
    ]
    cases += [
        ("higher_cost", {**settings, "cost_bps": robustness["higher_cost_bps"]}, "spo"),
        ("least_squares", settings, "least_squares"),
    ]
    for name, variant, method in cases:
        daily_results = simulate(is_market, variant, split, method)
        metrics = report_period(daily_results, reference_returns(is_market, settings, daily_results.index))
        print(f"ROBUSTNESS IS {name}: {json.dumps(metrics, allow_nan=False)}")
    return len(cases)


def reference_returns(market, settings, dates):
    ticker = settings["risk_free"]
    first = dates[0]
    returns = market.closes[ticker].loc[dates].pct_change()
    returns.loc[first] = market.closes.at[first, ticker] / market.opens.at[first, ticker] - 1
    return returns


def main():
    settings, tickers = read_settings()
    start, end = settings["data_start"], settings["data_end_exclusive"]
    raw, fetched_at = fetch_prices(tickers, start, end)
    market = market_from_snapshot(raw, tickers, start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC")

    split = pd.Timestamp(settings["oos_start"])
    trial_count = 1 + run_robustness(market, settings, split)
    daily_results = simulate(market, settings, pd.Timestamp(end))
    risk_free = reference_returns(market, settings, daily_results.index)
    periods = backtest_periods(daily_results, risk_free, split)
    bench = simulate(market, settings, pd.Timestamp(end), method="benchmark")
    benchmark_periods = backtest_periods(bench, risk_free, split)
    if any(periods[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy did not trade in both reporting periods.")
    for name, metrics in periods.items():
        print(f"{name.upper()}: {json.dumps(metrics, allow_nan=False)}")
    print(f"BENCHMARK {settings['benchmark']}: {json.dumps(benchmark_periods, allow_nan=False)}")
    print("LOOK_AHEAD_CHECK: signal uses published closes and fills at a lagged open; "
          "labels mature by signal; split/dividend-adjusted prices enter as ratios; "
          "IS robustness uses only IS prices; rolling OOS fits use fixed settings.")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测 · 待审查")
    results = {
        "strategy": settings["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **periods,
        "benchmark": {"ticker": settings["benchmark"], **benchmark_periods["full"],
                      **benchmark_periods},
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

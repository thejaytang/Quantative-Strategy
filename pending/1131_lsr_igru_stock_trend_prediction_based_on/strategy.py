"""Weekly US equity selection with industry and overnight-return relationships.

Paper: Zhu, Li, Hu, Liu, Cheng and Liang (2024), LSR-IGRU: Stock Trend
Prediction Based on Long Short-Term Relationships and Improved GRU.
https://arxiv.org/abs/2409.08282 (arXiv perpetual non-exclusive distribution license)
https://doi.org/10.1145/3627673.3680012 (author copyright, publication rights licensed to ACM)
Research references, read for ideas only:
https://github.com/ZP1481616577/Baselines_LSR-IGRU (no repository-wide or model-file license found)
https://github.com/TongjiFinLab/THGNN (GPL-3.0)
Data source: Yahoo Finance (finance.yahoo.com via yfinance, daily US equities, SPY and BIL).
"""

import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end):
    """Cache the complete, unmodified yfinance table as CSV and read it on both paths."""
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(
        f"yfinance-daily-actions-v1|{start}|{end}|{','.join(symbols)}".encode()
    ).hexdigest()[:20]
    snapshot = cache_dir / f"yahoo_{key}.csv"
    if snapshot.exists():
        header, csv_bytes = snapshot.read_bytes().split(b"\n", 1)
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {snapshot}")
        fetched_at = header[len(prefix):].decode("ascii")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            downloaded = yf.download(
                symbols,
                start=start,
                end=(pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=False,
                actions=True,
                keepna=True,
                progress=False,
                threads=6,
                timeout=10,
            )
        if downloaded is None or downloaded.empty or "Close" not in downloaded:
            raise RuntimeError("Yahoo Finance returned no usable prices")
        missing = downloaded["Close"].reindex(columns=symbols).isna().all()
        if missing.any():
            raise RuntimeError(f"Yahoo Finance returned no closes for {missing[missing].index.tolist()}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = downloaded.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
            pending.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            pending.write(csv_bytes)
        Path(pending.name).replace(snapshot)
    raw_table = pd.read_csv(io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw_table, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw_table, symbols, benchmark):
    raw_table = raw_table.sort_index()
    if not isinstance(raw_table.index, pd.DatetimeIndex) or not raw_table.index.is_unique:
        raise ValueError("Yahoo Finance snapshot must have unique session dates")
    fields = {}
    for field in ("Open", "High", "Low", "Close", "Volume"):
        values = raw_table[field].reindex(columns=symbols)
        fields[field] = values.where(np.isfinite(values) & (values > 0))
    if fields["Close"].isna().all().any():
        raise ValueError("Snapshot lacks closes for a configured symbol")
    # The benchmark supplies the calendar. Real missing stock bars stay missing.
    sessions = fields["Close"].index[fields["Close"][benchmark].notna()]
    if fields["Open"].loc[sessions, benchmark].isna().any():
        raise ValueError("Snapshot has missing benchmark opens")
    distributions = raw_table["Dividends"].reindex(columns=symbols).fillna(0.0)
    if "Capital Gains" in raw_table:
        distributions += raw_table["Capital Gains"].reindex(columns=symbols).fillna(0.0)
    fields["distributions"] = distributions
    return {field: values.loc[sessions] for field, values in fields.items()}


def overnight_peers(gaps, window):
    """For each date, project observed gaps onto positive-cosine prior neighbors."""
    gaps = gaps.to_numpy()
    peer_gap = np.full_like(gaps, np.nan)
    for day in range(window, len(gaps)):
        history = gaps[day - window:day]
        valid = np.isfinite(history).all(axis=0) & np.isfinite(gaps[day])
        past = history[:, valid]
        norms = np.linalg.norm(past, axis=0)
        unit = past / np.where(norms > 0, norms, 1.0)
        weights = np.maximum(unit.T @ unit, 0.0)
        np.fill_diagonal(weights, 0.0)
        weight_sum = weights.sum(axis=1)
        peer_gap[day, valid] = np.divide(
            weights @ gaps[day, valid], weight_sum,
            out=np.zeros_like(weight_sum), where=weight_sum > 0,
        )
    return peer_gap


def make_features(prices, industries, model):
    stocks = list(industries)
    close, opening, high, low, volume, distributions = (
        prices[field][stocks] for field in ("Close", "Open", "High", "Low", "Volume", "distributions")
    )
    prior_close = close.shift(1)
    reference = (prior_close - distributions).where(prior_close > distributions)
    close_return = close / reference - 1
    gap = opening / reference - 1
    short_window, window = model["short_window"], model["feature_window"]
    # Summed log returns compound the past window after removing ex-date jumps.
    log_return = np.log1p(close_return)
    short_trend = log_return.rolling(short_window).sum()
    trend = log_return.rolling(window).sum()
    industry_excess = pd.DataFrame(index=close.index, columns=stocks, dtype=float)
    market_trend = trend.mean(axis=1)
    for group in sorted(set(industries.values())):
        members = [ticker for ticker in stocks if industries[ticker] == group]
        for ticker in members:
            peers = [other for other in members if other != ticker]
            industry_excess[ticker] = trend[peers].mean(axis=1) - market_trend

    features = np.stack([
        close_return.to_numpy(),
        gap.to_numpy(),
        (close / opening - 1).to_numpy(),
        (high / low - 1).to_numpy(),
        short_trend.to_numpy(),
        trend.to_numpy(),
        close_return.rolling(window).std().to_numpy(),
        np.log(volume / volume.rolling(window).mean()).to_numpy(),
        industry_excess.to_numpy(),
        overnight_peers(gap, model["graph_window"]),
    ], axis=-1)

    # Forward dividend adjustment for training labels only. The execution kernel
    # uses observed split-adjusted opens and separately recognizes distributions.
    if ((distributions > 0) & reference.isna()).any().any():
        raise ValueError("A stock distribution has no usable previous close")
    factors = (reference / prior_close).where(distributions != 0, 1.0)
    total_return_opens = opening / factors.cumprod()
    return features, total_return_opens.to_numpy()


def weekly_inputs(sessions, total_return_opens, lag):
    week = sessions.to_period("W-SUN")
    fill_days = np.flatnonzero(~week.duplicated())
    fill_days = fill_days[fill_days >= lag]
    signal_days = fill_days - lag
    # Future open-to-open labels are used only after the exit open has passed.
    future_returns = total_return_opens[fill_days[1:]] / total_return_opens[fill_days[:-1]] - 1
    return fill_days, signal_days, future_returns


def predict_targets(prices, industries, config, start, is_end, use_overnight_graph=True):
    model = config["model"]
    sessions = prices["Close"].index
    features, total_return_opens = make_features(prices, industries, model)
    if not use_overnight_graph:
        features = features[:, :, :-1]
    lag = config["backtest"]["lag_sessions"]
    fill_days, signal_days, future_returns = weekly_inputs(sessions, total_return_opens, lag)
    training_features = features[signal_days[:-1]]
    usable_label = np.isfinite(future_returns) & np.isfinite(training_features).all(axis=2)
    targets = {}
    final_is = sessions.searchsorted(is_end, side="right") - 1
    frozen_model = None
    for fill, signal in zip(fill_days, signal_days):
        if sessions[fill] < start:
            continue
        cutoff = min(signal, final_is)
        if fill <= final_is or frozen_model is None:
            recent = (signal_days[:-1] >= cutoff - model["train_window_sessions"] + 1)
            recent &= fill_days[1:] <= cutoff
            selected = recent[:, None] & usable_label
            if np.count_nonzero(selected.any(axis=1)) < model["min_training_weeks"]:
                raise ValueError(f"Insufficient matured training weeks for {sessions[fill].date()}")
            labels = future_returns[selected] > 0
            if np.unique(labels).size != 2:
                raise ValueError(f"Training labels need both classes for {sessions[fill].date()}")
            classifier = make_pipeline(
                StandardScaler(), LogisticRegression(C=model["logistic_c"], solver="lbfgs", max_iter=300)
            )
            classifier.fit(training_features[selected], labels)
            if fill > final_is:
                frozen_model = classifier
        else:
            classifier = frozen_model

        current = features[signal]
        candidates = np.flatnonzero(np.isfinite(current).all(axis=1))
        weights = np.zeros(len(industries))
        if candidates.size:
            scores = classifier.predict_proba(current[candidates])[:, 1]
            order = np.argsort(-scores, kind="stable")
            selected = candidates[order[:model["top_k"]]]
            weights[selected] = 1.0 / model["top_k"]
        targets[sessions[fill]] = weights
    return targets


def rebalance(positions, cash, opening, weights, commission, slippage):
    has_open = np.isfinite(opening)
    opening = np.where(has_open, opening, 0.0)
    current = positions * opening
    # Capital with a missing open is locked in its existing position.
    available_value = current.sum() + cash
    target = np.where(has_open, available_value * weights, current)
    delta = target - current
    delta[np.abs(delta) < 1e-6] = 0.0
    sells = np.maximum(-delta, 0.0)
    cash += sells.sum() * (1.0 - slippage) * (1.0 - commission)
    buys = np.maximum(delta, 0.0)
    purchase_factor = (1.0 + slippage) * (1.0 + commission)
    required = buys.sum() * purchase_factor
    if required > cash:
        buys *= cash / required
    cash -= buys.sum() * purchase_factor
    if cash < -1e-7:
        raise ArithmeticError("Opening fills created negative cash")
    cash = max(cash, 0.0)
    positions += np.divide(buys - sells, opening, out=np.zeros_like(positions), where=has_open)
    if (positions < -1e-9).any():
        raise ArithmeticError("Opening fills created a short position")
    np.maximum(positions, 0.0, out=positions)
    notional = buys.sum() + sells.sum()
    trade_count = int(np.count_nonzero(buys) + np.count_nonzero(sells))
    return cash, notional, trade_count


def simulate(prices, tickers, targets, config, start):
    sessions = prices["Close"].index
    opening = prices["Open"][tickers].to_numpy()
    closing = prices["Close"][tickers].to_numpy()
    distributions = prices["distributions"][tickers].to_numpy()
    commission = config["costs_bps"] / 10_000
    slippage = config["slippage_bps"] / 10_000
    cash = previous_value = config["initial_capital"]
    positions = np.zeros(len(tickers))
    marks = np.zeros(len(tickers))
    pending_cash = 0.0
    payments = np.zeros(len(sessions))
    delay = pd.Timedelta(days=config["dividend_cash_delay_days"])
    first = sessions.searchsorted(start)
    daily_results = []
    for i in range(first, len(sessions)):
        day = sessions[i]
        cash += payments[i]
        pending_cash -= payments[i]
        dividend = positions @ distributions[i]
        if dividend:
            pending_cash += dividend
            payment_day = sessions.searchsorted(day + delay)
            if payment_day < len(sessions):
                payments[payment_day] += dividend

        marks = np.where(np.isfinite(opening[i]), opening[i], marks)
        open_value = cash + pending_cash + positions @ marks
        notional = count = 0
        if day in targets:
            cash, notional, count = rebalance(
                positions, cash, opening[i], targets[day], commission, slippage
            )
        marks = np.where(np.isfinite(closing[i]), closing[i], marks)
        value = cash + pending_cash + positions @ marks
        daily_results.append((value / previous_value - 1.0, notional / open_value, count))
        previous_value = value
    return pd.DataFrame(daily_results, index=sessions[first:], columns=["return", "turnover", "trades"])


def measure(daily_results, cash_proxy):
    returns = daily_results["return"]
    excess = returns - cash_proxy.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions and complete BIL returns")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    ann_factor = np.sqrt(252)
    daily_vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1),
        "ann_vol": float(daily_vol * ann_factor),
        "sharpe": float(returns.mean() / daily_vol * ann_factor) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * ann_factor) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["trades"].sum()),
    }


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    data, execution, model = (config[key] for key in ("data", "backtest", "model"))
    industry_pairs = [(symbol, group) for group, symbols in data["industries"].items() for symbol in symbols]
    industries = dict(sorted(industry_pairs))
    stocks = list(industries)
    if (len(stocks) != len(industry_pairs)
            or not 1 <= model["top_k"] <= len(stocks)
            or execution["lag_sessions"] < 1 or execution["dividend_cash_delay_days"] < 1):
        raise ValueError("Check universe, top_k, signal lag and dividend cash delay")
    multiple = config["robustness"]["costs_multiplier"]
    if multiple < 1 or any(not 0 <= execution[key] * multiple < 10_000
                           for key in ("costs_bps", "slippage_bps")):
        raise ValueError("Base and stress costs must be in [0, 10000) basis points")
    start = pd.Timestamp(execution["start"])
    is_end = pd.Timestamp(execution["is_end"])
    end = pd.Timestamp(data["end"])
    if not pd.Timestamp(data["start"]) < start < is_end < end:
        raise ValueError("Expected warm-up start < IS start < IS end < OOS end")
    benchmark, risk_free = data["benchmark"], data["risk_free"]
    symbols = sorted(set(stocks + [benchmark, risk_free]))
    raw_table, fetched_at = fetch_prices(symbols, data["start"], data["end"])
    prices = prepare_prices(raw_table, symbols, benchmark)
    sessions = prices["Close"].index
    if sessions[0] > pd.Timestamp(data["start"]) + pd.Timedelta(days=7) or sessions[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Cached benchmark coverage does not span the configured date range")
    eval_sessions = sessions[sessions >= start]
    bil = prices["Close"][risk_free]
    cash_proxy = (bil + prices["distributions"][risk_free]) / bil.shift(1) - 1
    first = eval_sessions[0]
    cash_proxy.loc[first] = bil.loc[first] / prices["Open"].loc[first, risk_free] - 1
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit cash distributions")

    is_prices = {field: values.loc[:is_end] for field, values in prices.items()}
    print("ROBUSTNESS (IS only, prespecified):")
    trials = 1  # Official configuration, also used for the IS reference row below.
    with threadpool_limits(limits=1):
        reference = predict_targets(is_prices, industries, config, start, is_end)
        print_metrics("IS default", measure(simulate(is_prices, stocks, reference, execution, start), cash_proxy))
        for c in config["robustness"]["logistic_c"]:
            sensitivity = {**config, "model": {**model, "logistic_c": c}}
            targets = predict_targets(is_prices, industries, sensitivity, start, is_end)
            trials += 1
            print_metrics(f"IS logistic C={c:g}", measure(simulate(is_prices, stocks, targets, execution, start), cash_proxy))

        targets = predict_targets(is_prices, industries, config, start, is_end, use_overnight_graph=False)
        trials += 1
        print_metrics("IS without overnight peer graph", measure(simulate(is_prices, stocks, targets, execution, start), cash_proxy))
        stress = {**execution, "costs_bps": execution["costs_bps"] * multiple,
                  "slippage_bps": execution["slippage_bps"] * multiple}
        trials += 1
        print_metrics(f"IS costs and slippage x{multiple:g}", measure(simulate(is_prices, stocks, reference, stress, start), cash_proxy))

        targets = predict_targets(prices, industries, config, start, is_end)
    if any(not np.array_equal(weights, targets[day]) for day, weights in reference.items()):
        raise RuntimeError("IS targets changed when OOS bars were appended")

    daily = simulate(prices, stocks, targets, execution, start)
    bench = simulate(prices, [benchmark], {first: np.ones(1)}, execution, start)
    is_slice = daily.index <= is_end
    is_result = measure(daily.loc[is_slice], cash_proxy)
    oos_result = measure(daily.loc[~is_slice], cash_proxy)
    full_result = measure(daily, cash_proxy)
    benchmark_result = measure(bench, cash_proxy)
    if is_result["n_trades"] == 0 or oos_result["n_trades"] == 0:
        raise RuntimeError("Official simulation produced no fills in IS or OOS")
    print_metrics("IS", is_result)
    print_metrics("OOS", oos_result)
    print_metrics("FULL", full_result)
    print_metrics(f"BENCHMARK {benchmark} IS", measure(bench.loc[is_slice], cash_proxy))
    print_metrics(f"BENCHMARK {benchmark} OOS", measure(bench.loc[~is_slice], cash_proxy))
    print_metrics(f"BENCHMARK {benchmark} FULL", benchmark_result)
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        "is": is_result, "oos": oos_result, "full": full_result, "benchmark": benchmark_result,
    }, allow_nan=False))


if __name__ == "__main__":
    main()

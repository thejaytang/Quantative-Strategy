"""1043_ beyond_trend_following_deep_learning_for

Paper (CC BY 4.0): Beyond Trend Following: Deep Learning for Market Trend
Prediction, Fernando Berzal and Alberto Garcia (2024).
https://arxiv.org/abs/2407.13685

Related open-source references (no copied source):
- Momentum Transformer (MIT), train-only scaling and temporal windows:
  https://github.com/kieranjwood/trading-momentum-transformer/blob/master/mom_trans/model_inputs.py
- scikit-learn (BSD-3-Clause), public MLPClassifier and StandardScaler APIs:
  https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/neural_network/_multilayer_perceptron.py
  https://pypi.org/project/scikit-learn/
- yfinance (Apache-2.0), daily price and action interface:
  https://pypi.org/project/yfinance/
QuantConnect tutorial (read-only, notebook license unclear):
https://www.quantconnect.com/announcements/15945/from-research-to-production-tutorials/

Data source: Yahoo Finance daily ETF prices and distributions via yfinance.
https://finance.yahoo.com/
"""

import json
import warnings
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


# --- DATA FETCH (network) ---
def fetch_data(tickers, start, end_exclusive):
    """Return unmodified yfinance tables and their latest fetch timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {
        ticker: cache_dir / f"yahoo_{ticker}_{start}_{end_exclusive}.csv"
        for ticker in tickers
    }
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        import yfinance as yf
        from curl_cffi.requests import Session

        # Keep yfinance's transient timezone and cookie state out of the snapshot.
        with TemporaryDirectory(dir=cache_dir) as metadata_dir, Session(
            impersonate="chrome"
        ) as session:
            yf.set_tz_cache_location(metadata_dir)
            yf.config.debug.hide_exceptions = False
            for ticker in missing:
                raw = yf.Ticker(ticker, session=session).history(
                    start=start, end=end_exclusive, interval="1d",
                    auto_adjust=False, actions=True, repair=False, timeout=12,
                )
                if raw.empty or not {"Open", "Close", "Dividends"}.issubset(raw):
                    raise ValueError(f"Yahoo Finance returned incomplete data for {ticker}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as snapshot:
                    snapshot.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    snapshot.write(raw.to_csv().encode("utf-8"))
                Path(snapshot.name).replace(paths[ticker])

    raw_tables = {}
    fetch_times = []
    for ticker, path in paths.items():
        with path.open("rb") as snapshot:
            header = snapshot.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path.name}")
            fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
            if fetched_at.utcoffset() is None:
                raise ValueError(f"Missing fetch timezone in {path.name}")
            fetch_times.append(fetched_at)
            raw_tables[ticker] = pd.read_csv(snapshot, index_col=0)
    return raw_tables, max(fetch_times).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def total_return_prices(raw_tables, benchmark, start, end_exclusive):
    """Chain split-basis price ratios and reinvest distributions at the ex-date open."""
    opens = {}
    closes = {}
    for ticker, raw in raw_tables.items():
        sessions = pd.to_datetime(raw.index, utc=True).tz_convert("America/New_York")
        sessions = sessions.tz_localize(None).normalize()
        if sessions.empty or not sessions.is_unique or not sessions.is_monotonic_increasing:
            raise ValueError(f"Missing or unordered Yahoo Finance dates for {ticker}")

        reference_open = raw["Open"].set_axis(sessions)
        reference_close = raw["Close"].set_axis(sessions)
        distributions = raw["Dividends"].set_axis(sessions)
        if "Capital Gains" in raw:
            distributions = distributions + raw["Capital Gains"].set_axis(sessions)
        if not np.isfinite(np.column_stack((reference_open, reference_close, distributions))).all():
            raise ValueError(f"Non-finite OHLC or distributions for {ticker}")
        if ((reference_open <= 0) | (reference_close <= 0) | (distributions < 0)).any():
            raise ValueError(f"Invalid price or distribution for {ticker}")

        open_growth = (reference_open + distributions) / reference_close.shift()
        open_growth.iloc[0] = 1.0
        close_growth = open_growth * (reference_close / reference_open)
        closes[ticker] = close_growth.cumprod()
        opens[ticker] = closes[ticker].shift(fill_value=1.0) * open_growth

    sessions = closes[benchmark].index
    start, end_exclusive = pd.Timestamp(start), pd.Timestamp(end_exclusive)
    tolerance = pd.Timedelta(days=7)
    if not start <= sessions[0] < start + tolerance:
        raise ValueError("Yahoo Finance data do not cover the requested start")
    if not end_exclusive - tolerance <= sessions[-1] < end_exclusive:
        raise ValueError("Yahoo Finance data do not cover the requested end")
    for ticker in closes:
        if not closes[ticker].index.equals(sessions):
            raise ValueError(f"Yahoo Finance calendar for {ticker} differs from {benchmark}")
    return pd.DataFrame(opens), pd.DataFrame(closes)


def make_features(closes, benchmark, model):
    log_prices = np.log(closes)
    blocks = [
        log_prices.diff(window).add_suffix(f"_return_{window}")
        for window in model["return_windows"]
    ]
    market = closes[benchmark]
    window = model["volatility_window"]
    blocks.append(log_prices[benchmark].diff().rolling(window).std().rename("market_volatility"))
    blocks.append((market / market.rolling(window).max() - 1.0).rename("market_drawdown"))
    indicators = pd.concat(blocks, axis=1)
    return pd.concat(
        [indicators.shift(lag).add_suffix(f"_lag_{lag}") for lag in model["feature_lags"]],
        axis=1,
    )


def make_labels(market_open, market_close, lag, horizon, threshold):
    """Each label becomes observable at the close of origin + lag + horizon."""
    if len(market_close) <= lag + horizon:
        raise ValueError("Insufficient price history to observe a full label window")
    future_closes = np.lib.stride_tricks.sliding_window_view(
        market_close.to_numpy()[lag + 1:], horizon
    )
    entries = market_open.to_numpy()[lag:lag + len(future_closes)]
    paths = np.column_stack((entries, future_closes))
    drawdowns = paths / np.maximum.accumulate(paths, axis=1) - 1.0
    return pd.DataFrame(
        {
            "drawdown_event": (drawdowns.min(axis=1) <= -threshold).astype(int),
            "label_end": market_close.index[lag + horizon:],
        },
        index=market_close.index[:len(paths)],
    )


def predict_risk(features, labels, signal_dates, oos_start, model):
    training_rows = features.join(labels, how="inner").dropna()
    cutoffs = pd.DatetimeIndex([
        oos_start if date >= oos_start else pd.Timestamp(year=date.year, month=1, day=1)
        for date in signal_dates
    ])
    scores = pd.Series(index=signal_dates, dtype=float)
    for cutoff in cutoffs.unique():
        train = training_rows.loc[training_rows["label_end"] < cutoff]
        if len(train) < 252 or train["drawdown_event"].nunique() != 2:
            raise ValueError(f"Insufficient mature training data before {cutoff.date()}")
        dates = signal_dates[cutoffs == cutoff]
        predictor = make_pipeline(
            StandardScaler(),
            MLPClassifier(
                hidden_layer_sizes=tuple(model["hidden_layers"]),
                alpha=model["l2_alpha"],
                max_iter=model["max_iterations"],
                random_state=model["random_seed"],
                early_stopping=False,
            ),
        )
        with warnings.catch_warnings():
            # The fixed optimizer budget is part of the declared specification.
            warnings.simplefilter("ignore", ConvergenceWarning)
            predictor.fit(train[features.columns], train["drawdown_event"])
        scores.loc[dates] = predictor.predict_proba(features.loc[dates])[:, 1]
    return scores


def schedule_fills(scores, sessions, universe, threshold, lag):
    targets = pd.Series(index=sessions, dtype=object)
    for date, score in scores.items():
        target_row = sessions.get_loc(date) + lag
        if target_row < len(sessions):
            targets.iloc[target_row] = universe["risk_off"] if score >= threshold else universe["risk_on"]
    return targets


def simulate(opens, closes, targets, commission_bps, slippage_bps):
    """Trade at the open and mark the resulting position at the close."""
    commission = commission_bps / 10_000
    slippage = slippage_bps / 10_000
    positions = opens.columns
    open_rows = opens.to_numpy()
    close_rows = closes.to_numpy()
    cash, units, previous_value = 1.0, 0.0, 1.0
    active = None
    daily_rows = []

    for opening, closing, target in zip(open_rows, close_rows, targets, strict=True):
        traded = 0.0
        n_trades = 0
        opening_value = cash if active is None else units * opening[active]
        if pd.notna(target) and positions.get_loc(target) != active:
            if active is not None:
                traded = units * opening[active]
                cash = traded * (1.0 - slippage) * (1.0 - commission)
                n_trades += 1
            active = positions.get_loc(target)
            units = cash / (opening[active] * (1.0 + slippage) * (1.0 + commission))
            traded += units * opening[active]
            n_trades += 1
            cash = 0.0
        closing_value = cash if active is None else units * closing[active]
        daily_rows.append((closing_value / previous_value - 1.0, traded / opening_value, n_trades))
        previous_value = closing_value

    return pd.DataFrame(daily_rows, index=closes.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.loc[returns.index]
    growth = (1.0 + returns).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    periods = 252
    annualizer = np.sqrt(periods)
    daily_vol = returns.std()
    excess_vol = excess.std()
    return {
        "cagr": float(growth.iloc[-1] ** (periods / len(returns)) - 1.0),
        "ann_vol": float(daily_vol * annualizer),
        "sharpe": float(returns.mean() / daily_vol * annualizer) if daily_vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualizer) if excess_vol > 0 else None,
        "max_drawdown": float((growth / peak - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * periods),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    data = config["data"]
    model = config["model"]
    execution = config["execution"]
    robustness = config["robustness"]
    universe = data["universe"]
    benchmark = universe["benchmark"]
    lag = execution["signal_lag_sessions"]
    commission = execution["commission_bps"]
    slippage = execution["slippage_bps"]
    start = pd.Timestamp(data["start"])
    end_exclusive = pd.Timestamp(data["end_exclusive"])
    oos_start = pd.Timestamp(data["oos_start"])
    evaluation_start = pd.Timestamp(data["evaluation_start"])
    if not start < evaluation_start < oos_start < end_exclusive:
        raise ValueError("Date ranges must place training history before IS and OOS")
    if not isinstance(lag, int) or lag < 1 or min(model["feature_lags"]) < 0:
        raise ValueError("Signals require at least one fill session of lag and causal features")
    if min(*model["return_windows"], model["volatility_window"], model["horizon_sessions"]) < 1:
        raise ValueError("Feature and label windows must be positive")
    if not 0 < model["drawdown_threshold"] < 1 or not all(
        0 < value < 1 for value in [model["risk_threshold"], *robustness["risk_thresholds"]]
    ):
        raise ValueError("Drawdown and risk thresholds must be between zero and one")
    if universe["risk_on"] == universe["risk_off"]:
        raise ValueError("Risk-on and risk-off symbols must differ")
    if not all(0 <= bps < 10_000 for bps in (
        commission, slippage, robustness["stress_commission_bps"], robustness["stress_slippage_bps"]
    )):
        raise ValueError("Execution costs must be in [0, 10000) bps")

    tickers = list(dict.fromkeys([
        benchmark, universe["risk_on"], universe["risk_off"],
        universe["risk_free"], *universe["feature_tickers"],
    ]))
    if not all(ticker.isascii() and ticker.isalpha() and ticker.isupper() for ticker in tickers):
        raise ValueError("The configured Yahoo Finance symbols must be alphabetic ETF symbols")
    raw_tables, fetched_at = fetch_data(
        tickers, start.date().isoformat(), end_exclusive.date().isoformat()
    )
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-basis OHLC, causal ex-date cash reinvestment at the open")
    opens, closes = total_return_prices(raw_tables, benchmark, start, end_exclusive)

    features = make_features(closes[universe["feature_tickers"]], benchmark, model)
    labels = make_labels(
        opens[benchmark], closes[benchmark], lag, model["horizon_sessions"], model["drawdown_threshold"]
    )
    cash_returns = closes[universe["risk_free"]].pct_change()
    opens = opens.loc[evaluation_start:]
    closes = closes.loc[evaluation_start:]
    sessions = closes.index
    is_sessions = sessions[sessions < oos_start]
    oos_sessions = sessions[sessions >= oos_start]
    if min(len(is_sessions), len(oos_sessions)) <= lag:
        raise ValueError("IS and OOS must both contain evaluation sessions")

    # Select each period's first observed session using only dates so far.
    periods = sessions.to_period(execution["rebalance_period"])
    first_sessions = sessions[~periods.duplicated()]
    is_signal_dates = first_sessions[first_sessions < oos_start]
    oos_signal_dates = first_sessions[first_sessions >= oos_start]
    with threadpool_limits(limits=1):
        is_scores = predict_risk(features, labels, is_signal_dates, oos_start, model)

    threshold = model["risk_threshold"]
    stress_commission = robustness["stress_commission_bps"]
    stress_slippage = robustness["stress_slippage_bps"]
    cases = [
        (f"risk_threshold={alternative}", alternative, commission, slippage)
        for alternative in robustness["risk_thresholds"]
    ]
    cases.append((
        f"commission_bps={stress_commission} slippage_bps={stress_slippage}",
        threshold, stress_commission, stress_slippage,
    ))
    print("ROBUSTNESS (IS only)")
    is_opens = opens.loc[is_sessions]
    is_closes = closes.loc[is_sessions]
    trials = 0
    for label, risk_threshold, trial_commission, trial_slippage in cases:
        trial_targets = schedule_fills(is_scores, is_sessions, universe, risk_threshold, lag)
        trial = simulate(is_opens, is_closes, trial_targets, trial_commission, trial_slippage)
        print(f"  {label}: {json.dumps(metrics(trial, cash_returns), allow_nan=False)}")
        trials += 1

    with threadpool_limits(limits=1):
        oos_scores = predict_risk(features, labels, oos_signal_dates, oos_start, model)
    scores = pd.concat([is_scores, oos_scores])
    targets = schedule_fills(scores, sessions, universe, threshold, lag)
    official = simulate(opens, closes, targets, commission, slippage)
    if official["trades"].sum() <= 1:
        raise ValueError("The official specification never switched assets")
    benchmark_targets = pd.Series(index=sessions, dtype=object)
    benchmark_targets.loc[targets.first_valid_index()] = benchmark
    benchmark_results = simulate(opens, closes, benchmark_targets, commission, slippage)

    results = {
        "strategy": config["strategy"],
        "data_range": [sessions[0].date().isoformat(), sessions[-1].date().isoformat()],
        "is": metrics(official.loc[is_sessions], cash_returns),
        "oos": metrics(official.loc[oos_sessions], cash_returns),
        "full": metrics(official, cash_returns),
        "benchmark": metrics(benchmark_results, cash_returns),
    }
    print(f"PARAM_COMBOS_TRIED: {trials + 1}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(results[period], allow_nan=False)}")
    print(f"BENCHMARK ({benchmark} buy and hold)")
    print(f"  IS: {json.dumps(metrics(benchmark_results.loc[is_sessions], cash_returns), allow_nan=False)}")
    print(f"  OOS: {json.dumps(metrics(benchmark_results.loc[oos_sessions], cash_returns), allow_nan=False)}")
    print(f"  FULL: {json.dumps(results['benchmark'], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

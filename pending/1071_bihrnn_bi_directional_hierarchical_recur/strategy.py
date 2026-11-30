"""C513: Hierarchical U.S. inflation forecasts for SPY/TIP rotation.

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance and FRED
(https://fred.stlouisfed.org/graph/fredgraph.csv) for unadjusted BLS CPI-U.
Paper: BiHRNN -- Bi-Directional Hierarchical Recurrent Neural Network for
Inflation Forecasting, Maya Vilenko (2025), https://arxiv.org/abs/2503.01893
(arXiv.org perpetual non-exclusive license).
Release policy and errata: https://www.bls.gov/opub/hom/cpi/presentation.htm
and https://www.bls.gov/bls/errata/cpi-price-corrections-10182016.htm
(U.S. government documentation, no data imported).

References reviewed for method only, with no copied code or research data:
https://github.com/mayavilenko/Maya-Thesis (no license stated)
https://github.com/AllonHammer/CPI_HRNN (no license stated)
https://pypi.org/project/hierarchicalforecast/ (Apache-2.0)
https://www.quantconnect.com/forum/discussion/14270/consumer-price-index-strategy/p1
(no standalone license stated for the forum example)
https://gist.github.com/shankarps/bd06ca02642815da7174db3c423bfd90
(no license stated)
"""

from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-normalized Open/Close (auto_adjust=False) and ex-date "
    "dividend/capital gain cash flows, reinvested at the open"
)


# --- DATA FETCH (network) ---
def download_fred(series_ids):
    from requests import get

    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    with get(url, params={"id": ",".join(series_ids)}, timeout=(5, 15),
             allow_redirects=False) as response:
        if response.status_code != 200:
            raise RuntimeError(f"FRED CSV request returned HTTP {response.status_code}")
        payload = response.content
    columns = payload.splitlines()[0].decode().split(",") if payload else []
    if columns != ["observation_date", *series_ids]:
        raise ValueError("FRED did not return the requested CPI CSV")
    return payload


def download_yahoo(tickers, start, end, cache_dir):
    import yfinance as yf
    from yfinance._http import new_session

    finance_hosts = {"finance.yahoo.com", "query1.finance.yahoo.com", "query2.finance.yahoo.com"}
    deadline = monotonic() + 90
    with TemporaryDirectory(dir=cache_dir, prefix=".yahoo-") as scratch, new_session() as session:
        yf.set_tz_cache_location(scratch)
        yf.config.debug.hide_exceptions = False
        yf.config.network.retries = 0
        send = session.request

        def finance_request(method, url, *args, **kwargs):
            scheme, _, address = url.partition("://")
            if scheme != "https" or address.partition("/")[0] not in finance_hosts:
                raise PermissionError("Only Yahoo Finance hosts are allowed for ETF data")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError("Yahoo Finance download exceeded 90 seconds")
            kwargs.update(timeout=min(remaining, 8), allow_redirects=False)
            return send(method, url, *args, **kwargs)

        session.request = finance_request
        tables = {}
        for ticker in tickers:
            raw = yf.Ticker(ticker, session=session).history(
                start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, keepna=True, repair=False, timeout=8,
            )
            if raw.empty or raw["Open"].isna().all():
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}")
            # CSV is the first serialization of the raw table returned by yfinance.
            tables[ticker] = raw.to_csv().encode("utf-8")
    return tables


def store_snapshot(path, payload):
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    header = f"# fetched_at={fetched_at}\n".encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as pending:
        temporary = Path(pending.name)
        try:
            pending.write(header)
            pending.write(payload)
            pending.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def read_snapshot(path):
    with path.open("rb") as cached:
        header = cached.readline()
        if not header.startswith(b"# fetched_at="):
            raise ValueError(f"Missing source timestamp in {path}")
        timestamp = datetime.fromisoformat(header.split(b"=", 1)[1].decode().strip())
        if timestamp.tzinfo is None:
            raise ValueError(f"Cache timestamp must include the timezone in {path}")
        table = pd.read_csv(BytesIO(cached.read()), na_values=["."])
    return table, timestamp


def load_raw_data(tickers, series_ids, price_start, end):
    if any(not re.fullmatch(r"[A-Z][A-Z0-9]{0,24}", symbol) for symbol in (*tickers, *series_ids)):
        raise ValueError("Use ETF tickers and FRED series identifiers")
    start_text = pd.Timestamp(price_start).date().isoformat()
    end_text = pd.Timestamp(end).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    fred_path = cache_dir / ("fred_" + "_".join(series_ids) + ".csv")
    yahoo_paths = {ticker: cache_dir / f"yahoo_{ticker}_{start_text}_{end_text}.csv"
                   for ticker in tickers}

    if not fred_path.is_file():
        store_snapshot(fred_path, download_fred(series_ids))
    missing = [ticker for ticker, path in yahoo_paths.items() if not path.is_file()]
    if missing:
        for ticker, payload in download_yahoo(missing, start_text, end_text, cache_dir).items():
            store_snapshot(yahoo_paths[ticker], payload)

    cpi, fred_time = read_snapshot(fred_path)
    market = {}
    timestamps = [fred_time]
    for ticker, path in yahoo_paths.items():
        market[ticker], timestamp = read_snapshot(path)
        timestamps.append(timestamp)
    return market, cpi, max(timestamps).isoformat()
# --- END DATA FETCH ---


def prepare_cpi(raw, hierarchy, dates):
    observations = pd.to_datetime(raw["observation_date"], format="%Y-%m-%d", errors="raise")
    index = pd.PeriodIndex(observations, freq="M")
    if not index.is_unique or observations.isna().any() or (observations.dt.day != 1).any():
        raise ValueError("Expected a unique monthly CPI observation axis")
    series_ids = [node["series"] for node in hierarchy.values()]
    levels = raw[series_ids].set_axis(index).set_axis(list(hierarchy), axis=1)
    months = pd.period_range(dates["cpi_start"], pd.Period(dates["end_exclusive"], "M") - 1, freq="M")
    levels = levels.reindex(months)
    if (levels <= 0).any().any() or np.isinf(levels.to_numpy()).any():
        raise ValueError("CPI levels must be positive and finite when present")
    return 100.0 * np.log(levels).diff(12)


def prepare_market(raw, tickers, dates):
    start = pd.Timestamp(dates["price_start"])
    end = pd.Timestamp(dates["end_exclusive"])
    frames = {}
    for ticker in tickers:
        bars = raw[ticker]
        dates_local = pd.to_datetime(bars["Date"].str.slice(0, 10), format="%Y-%m-%d")
        table = bars.set_index(dates_local).sort_index()
        table = table.loc[(table.index >= start) & (table.index < end)]
        if table.empty or not table.index.is_unique or dates_local.isna().any():
            raise ValueError(f"Invalid session dates for {ticker}")
        frames[ticker] = table

    sessions = frames[tickers[0]].index
    if any(not table.index.equals(sessions) for table in frames.values()):
        raise ValueError("Expected a common ETF trading calendar")
    if sessions[0] > start + pd.Timedelta(days=7) or sessions[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Yahoo prices do not cover the configured dates")

    opens = np.column_stack([frames[ticker]["Open"] for ticker in tickers])
    closes = np.column_stack([frames[ticker]["Close"] for ticker in tickers])
    payouts = np.column_stack([table["Dividends"] + table.get("Capital Gains", 0.0)
                               for table in frames.values()])
    if not ((opens > 0).all() and (closes > 0).all() and (payouts >= 0).all()
            and np.isfinite([opens, closes, payouts]).all()):
        raise ValueError("Expected complete positive prices and nonnegative distributions")
    return sessions, opens, closes, payouts


def hierarchy_weights(hierarchy):
    names = list(hierarchy)
    neighbors = np.zeros((len(names), len(names)))
    if names[0] != "headline" or hierarchy["headline"]["parent"] is not None:
        raise ValueError("The hierarchy must start with a headline root")
    for node, name in enumerate(names[1:], start=1):
        parent = hierarchy[name]["parent"]
        if parent not in names[:node]:
            raise ValueError("Every node must follow its parent in the configuration")
        neighbors[node, names.index(parent)] = 1.0
    children = neighbors.T
    child_count = children.sum(axis=1, keepdims=True)
    # Each direction has its own unit mass, divided equally among a node's children.
    anchors = neighbors + children / np.maximum(child_count, 1.0)
    root_children = np.flatnonzero(children[0])
    if not len(root_children):
        raise ValueError("The headline series requires at least one component")
    return anchors, root_children


def fit_forecaster(history, anchors, model, horizon):
    lookback = model["lookback_months"]
    if len(history) < lookback + horizon:
        return None
    windows = np.lib.stride_tricks.sliding_window_view(history, lookback, axis=0)
    predictors = windows[:-horizon]
    outcomes = history[lookback + horizon - 1:]
    complete = np.isfinite(predictors).all(axis=(1, 2)) & np.isfinite(outcomes).all(axis=1)
    predictors, outcomes = predictors[complete], outcomes[complete]
    if len(outcomes) < model["min_training_rows"]:
        return None

    predictor_mean = predictors.mean(axis=0)
    outcome_mean = outcomes.mean(axis=0)
    scale = np.maximum(outcomes.std(axis=0), 1e-8)
    normalized_x = (predictors - predictor_mean) / scale[None, :, None]
    normalized_y = (outcomes - outcome_mean) / scale
    gram = np.einsum("sni,snj->nij", normalized_x, normalized_x) / len(outcomes)
    response = np.einsum("sni,sn->ni", normalized_x, normalized_y) / len(outcomes)
    identity = np.eye(lookback)
    ridge = gram + model["ridge_penalty"] * identity
    independent = np.linalg.solve(ridge, response[..., None]).squeeze(-1)

    strength = model["hierarchy_penalty"]
    neighbor_mass = anchors.sum(axis=1)
    system = ridge + strength * neighbor_mass[:, None, None] * identity
    anchored_response = response + strength * (anchors @ independent)
    coefficients = np.linalg.solve(system, anchored_response[..., None]).squeeze(-1)
    return coefficients, predictor_mean, outcome_mean


def signal_targets(cpi, sessions, run_start, freeze_month, timing, model, anchors, root_children):
    session_months = sessions.to_period("M")
    signal_rows = np.flatnonzero(session_months[:-1] != session_months[1:])
    publication_lag = timing["cpi_publication_lag_months"]
    execution_lag = timing["execution_lag_sessions"]
    horizon = publication_lag + 1
    lookback = model["lookback_months"]
    last_training_month = freeze_month - publication_lag
    targets = {}
    fits = {}
    for signal_row in signal_rows:
        fill_row = signal_row + execution_lag
        if not run_start <= fill_row < len(sessions):
            continue
        latest_month = session_months[signal_row] - publication_lag
        training_month = min(last_training_month, latest_month)
        features = cpi.loc[latest_month - lookback + 1:latest_month].to_numpy().T
        if features.shape[1] != lookback or not np.isfinite(features).all():
            continue
        if training_month not in fits:
            # The final eligible label precedes or equals this published CPI month.
            known = cpi.loc[:training_month].to_numpy()
            fits[training_month] = fit_forecaster(known, anchors, model, horizon)
        fit = fits[training_month]
        if fit is None:
            continue
        coefficients, predictor_mean, outcome_mean = fit
        forecasts = outcome_mean + ((features - predictor_mean) * coefficients).sum(axis=1)
        acceleration = forecasts - features[:, -1]
        component_votes = np.count_nonzero(acceleration[root_children] > 0)
        component_confirmation = not root_children.size or component_votes * 2 > root_children.size
        use_tip = acceleration[0] > 0 and component_confirmation
        targets[fill_row] = 1 if use_tip else 0
    return targets


def simulate(market, targets, start, execution):
    sessions, opens, closes, payouts = market
    fee = execution["costs_bps"] / 10_000
    slippage = execution["slippage_bps"] / 10_000
    value_at_previous_close = 1.0
    cash = 1.0
    selected = None
    quantity = 0.0
    results = []

    for row in range(start, len(sessions)):
        open_prices = opens[row]
        value_at_open = cash
        if selected is not None:
            cash += quantity * payouts[row, selected]
            value_at_open = cash + quantity * open_prices[selected]

        target = targets.get(row, selected)
        traded_value = 0.0
        trades = 0
        if target != selected:
            if selected is not None:
                traded_value = quantity * open_prices[selected]
                cash += traded_value * (1.0 - slippage) * (1.0 - fee)
                trades += 1
            fill_price = open_prices[target] * (1.0 + slippage)
            quantity = cash / (fill_price * (1.0 + fee))
            traded_value += quantity * open_prices[target]
            cash = 0.0  # The buy uses exactly the proceeds remaining after all charges.
            selected = target
            trades += 1
        elif selected is not None:
            quantity += cash / open_prices[selected]
            cash = 0.0

        value_at_close = cash
        if selected is not None:
            value_at_close += quantity * closes[row, selected]
        risk_free = closes[row, 2] * (1.0 + payouts[row, 2] / opens[row, 2]) / closes[row - 1, 2] - 1.0
        results.append((value_at_close / value_at_previous_close - 1.0,
                        risk_free, traded_value / value_at_open, trades))
        value_at_previous_close = value_at_close

    return pd.DataFrame(results, index=sessions[start:],
                        columns=["daily_return", "risk_free", "turnover", "n_trades"])


def summarize(daily_results):
    changes = daily_results["daily_return"].to_numpy()
    excess = changes - daily_results["risk_free"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + changes)]
    years = len(changes) / SESSIONS_PER_YEAR
    volatility = float(changes.std(ddof=1)) if len(changes) > 1 else 0.0
    excess_volatility = float(excess.std(ddof=1)) if len(changes) > 1 else 0.0
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(changes.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer)
        if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_metrics(label, metrics):
    print(f"{label} {json.dumps(metrics, allow_nan=False)}")


def run_robustness(config, cpi, market, start, anchors, children, official_targets):
    settings = config["robustness"]
    model = config["model"]
    execution = config["execution"]
    timing = config["timing"]
    last_month = market[0][-1].to_period("M")
    known_cpi = cpi.loc[:last_month - timing["cpi_publication_lag_months"]]
    variants = [
        (f"{name}={value}", {**model, name: value})
        for name in ("lookback_months", "hierarchy_penalty")
        for value in settings[name]
    ]
    print("ROBUSTNESS (IS only)")
    for label, parameters in variants:
        targets = signal_targets(
            known_cpi, market[0], start, last_month, timing, parameters, anchors, children,
        )
        print_metrics(label, summarize(simulate(market, targets, start, execution)))

    headline_targets = signal_targets(
        known_cpi[["headline"]], market[0], start, last_month, timing, model,
        anchors[:1, :1], children[:0],
    )
    print_metrics("headline_only", summarize(simulate(market, headline_targets, start, execution)))

    multiplier = settings["cost_multiplier"]
    higher_costs = {name: value * multiplier for name, value in execution.items()}
    is_targets = {row: target for row, target in official_targets.items() if row < len(market[0])}
    print_metrics(f"cost_and_slippage_x{multiplier:g}",
                  summarize(simulate(market, is_targets, start, higher_costs)))
    return len(variants) + 2


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    universe, dates = config["universe"], config["dates"]
    hierarchy, timing = config["cpi_hierarchy"], config["timing"]
    model, execution = config["model"], config["execution"]
    start_date, split_date, end = (pd.Timestamp(dates[key])
                                    for key in ("backtest_start", "oos_start", "end_exclusive"))
    if not pd.Timestamp(dates["price_start"]) < start_date < split_date < end:
        raise ValueError("Expected chronological warmup, IS and OOS dates")
    # FRED serves current values. May 2016 headline and core were corrected in October.
    if timing["cpi_publication_lag_months"] < 5 or timing["execution_lag_sessions"] < 1:
        raise ValueError("Require five CPI calendar months for known corrections and one execution session")
    if not (0 < model["ridge_penalty"] and 0 <= model["hierarchy_penalty"]
            and 1 <= model["lookback_months"] and 2 <= model["min_training_rows"]):
        raise ValueError("Expected positive model windows, positive ridge and nonnegative anchoring")
    multiplier = config["robustness"]["cost_multiplier"]
    if not np.isfinite(multiplier) or multiplier < 1.0:
        raise ValueError("The cost stress multiplier must be finite and at least one")
    if not all(0 <= value * multiplier < 10_000 for value in execution.values()):
        raise ValueError("Invalid transaction charges in bps")

    tickers = tuple(universe[key] for key in ("equity", "inflation_bonds", "risk_free"))
    series_ids = tuple(node["series"] for node in hierarchy.values())
    if len(set(tickers)) != len(tickers) or len(set(series_ids)) != len(series_ids):
        raise ValueError("ETF tickers and CPI series must be distinct")
    anchors, children = hierarchy_weights(hierarchy)
    raw_market, raw_cpi, fetched_at = load_raw_data(tickers, series_ids, dates["price_start"], end)
    cpi = prepare_cpi(raw_cpi, hierarchy, dates)
    market = prepare_market(raw_market, tickers, dates)
    sessions = market[0]
    start, split = sessions.searchsorted([start_date, split_date])
    if not 0 < start < split < len(sessions):
        raise ValueError("The market data must cover warmup, IS and OOS sessions")
    last_is_month = sessions[split - 1].to_period("M")
    targets = signal_targets(cpi, sessions, start, last_is_month, timing, model, anchors, children)
    if set(targets.values()) != {0, 1}:
        raise RuntimeError("Official run did not generate signals for both ETFs")
    daily_results = simulate(market, targets, start, execution)
    benchmark_results = simulate(market, {start: 0}, start, execution)
    periods = {"is": slice(0, split - start), "oos": slice(split - start, None), "full": slice(None)}
    metrics = {name: summarize(daily_results.iloc[rows]) for name, rows in periods.items()}
    if any(metrics[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy made no trades in one evaluation period")
    benchmark = {"ticker": tickers[0], **{
        name: summarize(benchmark_results.iloc[rows]) for name, rows in periods.items()
    }}

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("LOOK_AHEAD_CHECK: Month-end close signal, later open sizing and fill, "
          f"{timing['cpi_publication_lag_months']} calendar-month lag on unadjusted CPI, "
          "ex-date ETF payouts, training fixed during OOS. The lag covers the published "
          "October 2016 correction. FRED provides current values.")
    for name, values in metrics.items():
        print_metrics(name.upper(), values)
        print_metrics(f"BENCHMARK {tickers[0]} {name.upper()}", benchmark[name])
    is_market = tuple(data[:split] for data in market)
    trials = 1 + run_robustness(config, cpi, is_market, start, anchors, children, targets)
    discarded = config["research"]["discarded_development_combos"]
    print(f"PARAM_COMBOS_THIS_RUN: {trials}")
    print(f"DISCARDED_DEVELOPMENT_COMBOS: {discarded} (2016 CPI correction timing)")
    print(f"PARAM_COMBOS_TRIED: {trials + discarded}")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **metrics,
        "benchmark": benchmark,
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

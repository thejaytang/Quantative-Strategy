"""C602-inspired temporal-correlation pretraining and monthly stock ranking.

Paper: TCGPN: Temporal-Correlation Graph Pre-trained Network for Stock Forecasting.
Wenbo Yan and Ying Tan (2024). arXiv perpetual non-exclusive distribution license.
https://arxiv.org/abs/2407.18519
https://arxiv.org/html/2407.18519v1
https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html

Read-only research references (implementation written independently):
MGGAL (MIT license file, with additional terms stated in its README).
https://github.com/WinstonLiyt/MGGAL
https://github.com/WinstonLiyt/MGGAL/blob/main/src/model_csi300_csi500.py
MASTER (MIT).
https://github.com/SJTU-DMTai/MASTER
https://github.com/SJTU-DMTai/MASTER/blob/master/master.py
TongjiFinLab reference index (Apache-2.0 license file).
https://github.com/TongjiFinLab/awesome-time-series-forecasting
pyqlib research workflow (MIT) and stock-embeddings package overview (MIT).
https://pypi.org/project/pyqlib/
https://pypi.org/project/stock-embeddings/
QuantConnect correlation tutorial (no separate license stated for the example).
https://www.quantconnect.com/docs/v1/research/plotting-in-research

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import logging
from tempfile import TemporaryDirectory
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def read_snapshot(snapshot):
    with snapshot.open("rb") as source:
        first_line = source.readline().decode("ascii").strip()
        if not first_line.startswith("# fetched_at="):
            raise ValueError("Yahoo Finance snapshot is missing its acquisition timestamp")
        timestamp = first_line.removeprefix("# fetched_at=")
        datetime.fromisoformat(timestamp)
        raw = pd.read_csv(source, header=[0, 1], index_col=0)
    raw.index = pd.DatetimeIndex(raw.index)
    return raw, timestamp


def fetch_raw(symbols, start, end):
    """Cache the unmodified yfinance table as a timestamped CSV snapshot."""
    if len(set(symbols)) != len(symbols) or any(not s.isascii() or not s.isalpha()
                                               for s in symbols):
        raise ValueError("Use unique alphabetic U.S. equity and ETF symbols")
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    key = sha256(",".join(sorted(symbols)).encode()).hexdigest()[:16]
    snapshot = cache / f"yahoo_daily_{start}_{end}_{key}.csv"
    if snapshot.is_file():
        return read_snapshot(snapshot)

    from curl_cffi.requests import Session
    import yfinance as yf

    class YahooFinanceSession(Session):
        def request(self, method, url, **kwargs):
            # Public chart endpoints work without a login or a Yahoo consent redirect.
            if method != "GET" or not url.startswith(("https://query1.finance.yahoo.com/",
                                                       "https://query2.finance.yahoo.com/")):
                raise ConnectionError("Request outside the Yahoo Finance data hosts")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    required = pd.MultiIndex.from_product([["Open", "Close", "Dividends"], symbols])
    logger = logging.getLogger("yfinance")
    previous_level = logger.level
    try:
        logger.setLevel(logging.ERROR)
        with TemporaryDirectory(dir=cache, prefix="yfinance_") as scratch:
            yf.set_tz_cache_location(scratch)
            with YahooFinanceSession(impersonate="chrome") as session:
                for _ in range(2):
                    raw = yf.download(
                        symbols, start=start, end=end, interval="1d", actions=True,
                        auto_adjust=False, back_adjust=False, repair=False, rounding=False,
                        threads=8, timeout=8, progress=False, group_by="column", session=session,
                    )
                    if raw is not None and not raw.empty and required.isin(raw.columns).all():
                        if raw.loc[:, required].notna().any(axis=0).all():
                            break
                else:
                    raise RuntimeError("Yahoo Finance did not return every requested symbol")
            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            pending = Path(scratch) / "raw.csv"
            raw_csv = raw.to_csv(lineterminator="\n").encode("utf-8")
            pending.write_bytes(f"# fetched_at={timestamp}\n".encode("ascii") + raw_csv)
            pending.replace(snapshot)
    finally:
        logger.setLevel(previous_level)
    return read_snapshot(snapshot)
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    log_returns: np.ndarray
    cash_reference: pd.Series


def prepare_market(raw, config):
    symbols = [*config["universe"], config["benchmark"]]
    cash_symbol = config["risk_free"]
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance session dates must be unique and sorted")
    start = pd.Timestamp(config["dates"]["data_start"])
    end = pd.Timestamp(config["dates"]["data_end_exclusive"])
    raw = raw.loc[(raw.index >= start) & (raw.index < end)]
    if (raw.empty or raw.index[0] > start + pd.Timedelta(days=7)
            or raw.index[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance did not cover the configured date range")

    def quotes(field):
        return raw[field].loc[:, [*symbols, cash_symbol]]

    opens = quotes("Open")[symbols]
    closes = quotes("Close")
    distributions = quotes("Dividends").copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=distributions.columns).fillna(0)

    for name, table in (("Open", opens), ("Close", closes[symbols]),
                        ("distribution", distributions[symbols])):
        values = table.to_numpy()
        invalid = ~np.isfinite(values) | (values < 0 if name == "distribution" else values <= 0)
        if invalid.any():
            day, column = np.argwhere(invalid)[0]
            raise ValueError(f"Invalid {name} for {table.columns[column]} on {table.index[day].date()}")

    # Ratios on a single split-consistent scale use only the ex-date or earlier prices.
    gross = (closes + distributions) / closes.shift(1)
    cash_reference = gross[cash_symbol] - 1.0
    evaluation = cash_reference.loc[config["dates"]["is_start"]:]
    if evaluation.empty or not np.isfinite(evaluation).all() or (evaluation <= -1).any():
        raise ValueError(f"Missing or invalid {cash_symbol} returns during evaluation")
    return Market(raw.index, opens.to_numpy(), closes[symbols].to_numpy(),
                  distributions[symbols].to_numpy(), np.log(gross[symbols].to_numpy()),
                  cash_reference)


@dataclass(frozen=True)
class ModelSpec:
    lookback_sessions: int
    buckets: int
    temporal_mask_fraction: float
    edge_mask_fraction: float
    graph_neighbors: int
    momentum_sessions: tuple[int, ...]
    sample_stride_sessions: int
    horizon_sessions: int
    pretrain_widths: tuple[int, ...]
    head_widths: tuple[int, ...]
    pretrain_epochs: int
    head_epochs: int
    pretrain_alpha: float
    head_alpha: float
    seed: int


def validate_settings(config, spec):
    dates = [pd.Timestamp(config["dates"][field]) for field in (
        "data_start", "pretrain_end", "fit_end", "is_start", "oos_start", "data_end_exclusive",
    )]
    if any(left >= right for left, right in zip(dates, dates[1:])):
        raise ValueError("Dates must separate pretraining, supervised fit, IS, and OOS chronologically")
    execution = config["execution"]
    if (execution["lag_sessions"] < 1 or execution["distribution_delay_sessions"] < 1
            or not 0 < execution["top_fraction"] <= 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0):
        raise ValueError("Invalid trading lag, distribution delay, rank fraction, or friction")
    asset_count = len(config["universe"])
    if not 0 < spec.graph_neighbors < asset_count or not spec.momentum_sessions:
        raise ValueError("The graph and momentum settings require multiple stocks and a trend horizon")
    windows = [spec.lookback_sessions, *config["robustness"]["lookback_sessions"]]
    if (spec.buckets < 2 or min(windows) < spec.buckets
            or not 1 <= round(spec.temporal_mask_fraction * spec.buckets) < spec.buckets
            or not 0 < spec.edge_mask_fraction < 1
            or min(*spec.momentum_sessions, spec.horizon_sessions, spec.sample_stride_sessions) < 1):
        raise ValueError("Invalid window, masking fraction, or model horizon")
    if len(set(windows)) != len(windows) or config["robustness"]["high_cost_multiplier"] <= 1:
        raise ValueError("Robustness cases must use distinct windows and higher friction")


def pair_correlations(history, visible):
    """Compute Pearson coefficients using only jointly visible sessions."""
    flags = visible.astype(float)
    known = history * flags
    count = flags.T @ flags
    divisor = np.maximum(count, 1.0)
    totals = known.T @ flags
    covariance = known.T @ known - totals * totals.T / divisor
    variance = (known * known).T @ flags - totals**2 / divisor
    variance = np.maximum(variance, 0.0)
    scale = np.sqrt(variance * variance.T)
    usable = (count >= 4) & (scale > 1e-12)
    correlations = np.divide(covariance, scale, out=np.zeros_like(scale), where=usable)
    np.fill_diagonal(correlations, 0.0)
    return np.clip(correlations, -1.0, 1.0)


def graph_features(correlations, buckets, visible, neighbors):
    indices = np.argsort(-correlations, axis=1, kind="stable")[:, :neighbors]
    strengths = np.maximum(np.take_along_axis(correlations, indices, axis=1), 0.0)
    weights = np.zeros_like(correlations)
    np.put_along_axis(weights, indices, strengths, axis=1)
    numerator = weights @ buckets
    denominator = weights @ visible.astype(float)
    peer_buckets = np.divide(numerator, denominator, out=np.zeros_like(numerator),
                             where=denominator > 0)
    return np.column_stack((peer_buckets, strengths.mean(axis=1)))


def window_features(history, spec, rng=None):
    """Assemble own and neighbor return features, with targets only during pretraining."""
    blocks = np.array_split(history, spec.buckets, axis=0)
    widths = [len(block) for block in blocks]
    buckets = np.column_stack([100 * block.sum(axis=0) / np.sqrt(len(block)) for block in blocks])
    visible = np.ones(buckets.shape, dtype=bool)
    targets = []
    if rng is not None:
        width = round(spec.temporal_mask_fraction * spec.buckets)
        starts = rng.integers(0, spec.buckets - width + 1, size=len(buckets))
        hidden = starts[:, None] + np.arange(width)
        np.put_along_axis(visible, hidden, False, axis=1)
        targets.append(np.take_along_axis(buckets, hidden, axis=1))

    observed_buckets = buckets * visible
    features = [observed_buckets, visible.astype(float)]
    if spec.graph_neighbors:
        visible_days = np.repeat(visible, widths, axis=1).T
        correlations = pair_correlations(history, visible_days)
        if rng is not None:
            withheld = np.triu(rng.random(correlations.shape) < spec.edge_mask_fraction, k=1)
            withheld |= withheld.T
            unmasked = pair_correlations(history, np.ones(history.shape, dtype=bool))
            hidden_edges = unmasked * withheld
            edge_count = np.maximum(1, withheld.sum(axis=1))
            targets.extend([hidden_edges.sum(axis=1) / edge_count,
                            np.sqrt((hidden_edges**2).sum(axis=1) / edge_count)])
            correlations[withheld] = 0.0
        features.append(graph_features(correlations, observed_buckets, visible, spec.graph_neighbors))
    return np.column_stack(features), np.column_stack(targets) if targets else None


def make_mlp(widths, alpha, epochs, seed):
    return MLPRegressor(hidden_layer_sizes=tuple(widths), activation="tanh", alpha=alpha,
                        max_iter=epochs, random_state=seed, early_stopping=False)


def fit_mlp(model, features, targets):
    with warnings.catch_warnings():
        # Fixed iteration budgets are model parameters. Non-finite fits still fail.
        warnings.filterwarnings("ignore", category=ConvergenceWarning)
        model.fit(features, targets)
    if not np.isfinite(model.loss_):
        raise RuntimeError("The neural regression loss is not finite")


def encode(features, scaler, pretrainer):
    latent = scaler.transform(features)
    for weight, bias in zip(pretrainer.coefs_[:-1], pretrainer.intercepts_[:-1]):
        latent = np.tanh(latent @ weight + bias)
    return latent


@dataclass(frozen=True)
class Forecast:
    spec: ModelSpec
    input_scaler: StandardScaler
    pretrainer: MLPRegressor
    head_scaler: StandardScaler
    head: MLPRegressor

    def predict(self, returns, session):
        features = self.design(returns, session)
        return self.head.predict(self.head_scaler.transform(features))

    def design(self, returns, session):
        spec = self.spec
        features, _ = window_features(returns[session + 1 - spec.lookback_sessions:session + 1], spec)
        trends = [100 * returns[session + 1 - days:session + 1].sum(axis=0) / np.sqrt(days)
                  for days in spec.momentum_sessions]
        return np.column_stack((features, *trends, encode(features, self.input_scaler, self.pretrainer)))


def fit_forecast(market, spec, asset_count, dates, lag):
    pretrain_stop = market.dates.searchsorted(dates["pretrain_end"], side="right")
    fit_stop = market.dates.searchsorted(dates["fit_end"], side="right")
    is_first = market.dates.searchsorted(dates["is_start"])
    # Even the earliest signal used for evaluation must follow the last completed fit.
    if fit_stop > is_first - lag + 1:
        raise ValueError("The supervised fit crosses the first evaluation signal")
    returns = market.log_returns[:fit_stop, :asset_count]
    start = max(spec.lookback_sessions, *spec.momentum_sessions)
    pretrain_days = range(start, pretrain_stop, spec.sample_stride_sessions)
    fit_days = range(max(start, pretrain_stop), fit_stop - lag - spec.horizon_sessions,
                     spec.sample_stride_sessions)
    if len(pretrain_days) < 52 or len(fit_days) < 52:
        raise ValueError("Insufficient chronological pretraining or supervised observations")

    rng = np.random.default_rng(spec.seed)
    examples = [window_features(returns[day + 1 - spec.lookback_sessions:day + 1], spec, rng)
                for day in pretrain_days]
    inputs, targets = (np.concatenate(part) for part in zip(*examples))
    scaler = StandardScaler().fit(inputs)
    scaled_targets = StandardScaler().fit_transform(targets)
    pretrainer = make_mlp(spec.pretrain_widths, spec.pretrain_alpha, spec.pretrain_epochs, spec.seed)
    fit_mlp(pretrainer, scaler.transform(inputs), scaled_targets)

    head_scaler = StandardScaler()
    head = make_mlp(spec.head_widths, spec.head_alpha, spec.head_epochs, spec.seed + 1)
    forecast = Forecast(spec, scaler, pretrainer, head_scaler, head)
    opens = market.opens[:fit_stop, :asset_count]
    distributions = market.distributions[:fit_stop, :asset_count]
    open_returns = np.log((opens[1:] + distributions[1:]) / opens[:-1])
    head_features = []
    head_targets = []
    for day in fit_days:
        entry = day + lag
        exit_day = entry + spec.horizon_sessions
        future_returns = open_returns[entry:exit_day].sum(axis=0)
        head_features.append(forecast.design(returns, day))
        head_targets.append(pd.Series(future_returns).rank(pct=True).to_numpy() - 0.5)
    train_x = head_scaler.fit_transform(np.concatenate(head_features))
    fit_mlp(head, train_x, np.concatenate(head_targets))
    return forecast


def rebalance_at_open(open_values, cash, weights, friction):
    """Size equal-weight positions from the opening marks, including both sides' costs."""
    liquid_value = float(open_values.sum()) + cash
    low, high = 0.0, liquid_value
    for _ in range(48):
        midpoint = (low + high) / 2
        fees = friction * np.abs(weights * midpoint - open_values).sum()
        if midpoint + fees > liquid_value:
            high = midpoint
        else:
            low = midpoint

    change = weights * low - open_values
    change[np.abs(change) <= 1e-12 * liquid_value] = 0.0
    sales = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += float(sales.sum()) * (1 - friction)
    buy_cost = float(buys.sum()) * (1 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash = max(0.0, cash - float(buys.sum()) * (1 + friction))
    return open_values - sales + buys, cash, sales + buys


def simulate(market, first, stop, targets, friction, distribution_delay):
    positions = np.zeros(market.opens.shape[1])
    pending_distributions = deque([0.0] * distribution_delay)
    cash = 1.0
    previous_value = cash
    daily_results = []
    for session in range(first, stop):
        cash += pending_distributions.popleft()
        opening_positions = positions
        turnover = 0.0
        n_trades = 0
        if session in targets:
            opens = market.opens[session]
            open_values = positions * opens
            opening_value = float(open_values.sum()) + cash + sum(pending_distributions)
            new_values, cash, traded = rebalance_at_open(open_values, cash, targets[session], friction)
            positions = new_values / opens
            turnover = float(traded.sum()) / opening_value
            n_trades = int(np.count_nonzero(traded))

        # Record ex-date entitlement at the close for positions carried into the session.
        distribution = float(opening_positions @ market.distributions[session])
        pending_distributions.append(distribution)
        value = float(positions @ market.closes[session]) + cash + sum(pending_distributions)
        if value <= 0 or not np.isfinite(value):
            raise RuntimeError(f"Invalid closing portfolio value on {market.dates[session].date()}")
        daily_results.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=market.dates[first:stop],
                        columns=["return", "turnover", "n_trades"])


def rebalance_sessions(dates, first, stop):
    months = dates[:stop].to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    return np.r_[first, month_starts[month_starts > first]]


def strategy_targets(market, forecast, sessions, asset_count, execution):
    lag = execution["lag_sessions"]
    returns = market.log_returns[:, :asset_count]
    selected_count = max(1, int(np.ceil(asset_count * execution["top_fraction"])))
    targets = {}
    for fill_session in sessions:
        signal_session = fill_session - lag
        scores = forecast.predict(returns, signal_session)
        if not np.isfinite(scores).all():
            raise RuntimeError(f"Non-finite scores for {market.dates[signal_session].date()}")
        selected = np.argsort(-scores, kind="stable")[:selected_count]
        weights = np.zeros(market.opens.shape[1])
        weights[selected] = 1.0 / selected_count
        targets[fill_session] = weights
    return targets


def annualized_sharpe(returns):
    volatility = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility) if volatility > 0 else None


def metrics(daily_results, cash_reference):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("An evaluation period needs at least two daily returns")
    excess = returns - cash_reference.loc[daily_results.index].to_numpy()
    years = len(returns) / SESSIONS_PER_YEAR
    value = np.r_[1.0, np.cumprod(1 + returns)]
    return {
        "cagr": float(value[-1] ** (1 / years) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annualized_sharpe(returns),
        "sharpe_excess": annualized_sharpe(excess),
        "max_drawdown": float((value / np.maximum.accumulate(value) - 1).min()),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_reference, split):
    return {
        "is": metrics(daily_results.loc[daily_results.index < split], cash_reference),
        "oos": metrics(daily_results.loc[daily_results.index >= split], cash_reference),
        "full": metrics(daily_results, cash_reference),
    }


def print_result(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}", flush=True)


def run_research(market, config, spec):
    dates = config["dates"]
    execution = config["execution"]
    robustness = config["robustness"]
    asset_count = len(config["universe"])
    first = market.dates.searchsorted(dates["is_start"])
    split = pd.Timestamp(dates["oos_start"])
    split_session = market.dates.searchsorted(split)
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    stressed_friction = friction * robustness["high_cost_multiplier"]
    if not 0 < friction < stressed_friction < 1:
        raise ValueError("Default and stressed one-way friction must be positive and below 100%")
    lag = execution["lag_sessions"]
    delay = execution["distribution_delay_sessions"]
    is_sessions = rebalance_sessions(market.dates, first, split_session)
    if first - lag < max(spec.lookback_sessions, *spec.momentum_sessions):
        raise ValueError("Insufficient price history for the first signal")

    forecast = fit_forecast(market, spec, asset_count, dates, lag)
    targets_is = strategy_targets(market, forecast, is_sessions, asset_count, execution)
    print("ROBUSTNESS (IS only)", flush=True)
    variants = [(f"lookback_{window}", replace(spec, lookback_sessions=window))
                for window in robustness["lookback_sessions"]]
    variants.append(("no_graph", replace(spec, graph_neighbors=0)))
    trials = 1
    for label, variant in variants:
        variant_forecast = fit_forecast(market, variant, asset_count, dates, lag)
        targets = strategy_targets(market, variant_forecast, is_sessions, asset_count, execution)
        daily_results = simulate(market, first, split_session, targets, friction, delay)
        print_result(label, metrics(daily_results, market.cash_reference))
        trials += 1
    stressed = simulate(market, first, split_session, targets_is, stressed_friction, delay)
    print_result("higher_cost", metrics(stressed, market.cash_reference))
    trials += 1

    stop = len(market.dates)
    oos_sessions = rebalance_sessions(market.dates, first, stop)
    oos_sessions = oos_sessions[oos_sessions >= split_session]
    targets = {**targets_is, **strategy_targets(market, forecast, oos_sessions, asset_count, execution)}
    daily_results = simulate(market, first, stop, targets, friction, delay)
    benchmark_weights = np.zeros(market.opens.shape[1])
    benchmark_weights[-1] = 1.0
    benchmark_targets = dict.fromkeys(targets, benchmark_weights)
    benchmark = simulate(market, first, stop, benchmark_targets, friction, delay)
    report = period_metrics(daily_results, market.cash_reference, split)
    benchmark_report = period_metrics(benchmark, market.cash_reference, split)
    for section in ("is", "oos", "full"):
        if report[section]["n_trades"] == 0:
            raise RuntimeError(f"No transactions in the {section.upper()} strategy period")
        print_result(section.upper(), report[section])
        print_result(f"BENCHMARK {config['benchmark']} {section.upper()}", benchmark_report[section])
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: lagged close features, open-priced fills, ex-date distributions, "
          "split-scale ratios, pre-evaluation fit and IS-only variants")
    print("已回测")
    print_result("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **report,
        "benchmark": benchmark_report["full"],
    })


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    spec = ModelSpec(**config["model"])
    validate_settings(config, spec)
    dates = config["dates"]
    symbols = [*config["universe"], config["benchmark"], config["risk_free"]]
    raw, timestamp = fetch_raw(symbols, dates["data_start"], dates["data_end_exclusive"])
    market = prepare_market(raw, config)
    print(f"DATA_FETCHED_AT: {timestamp}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False); "
          "explicit ex-date cash distributions", flush=True)
    with threadpool_limits(limits=1):
        run_research(market, config, spec)


if __name__ == "__main__":
    main()

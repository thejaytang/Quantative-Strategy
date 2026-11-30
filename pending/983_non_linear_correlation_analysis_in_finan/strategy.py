"""C395 distance-correlation pairs research.

Paper: Non-linear correlation analysis in financial markets using hierarchical clustering,
J. E. Salgado-Hernández and Manan Vyas (2023).
https://arxiv.org/abs/2301.05080 (arXiv nonexclusive distribution license 1.0).
https://doi.org/10.1088/2399-6528/acd618 (journal version, CC BY 4.0).
Data source: https://finance.yahoo.com/ via yfinance, auto-adjusted daily OHLC.
Method references (independent implementation):
https://github.com/vnmabus/dcor and https://pypi.org/project/dcor/ (MIT).
https://github.com/Quantquantique1/pairs-trading-backtest (MIT).
"""

from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.spatial.distance import squareform
from statsmodels.tsa.stattools import coint
from threadpoolctl import threadpool_limits
import yaml


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    correlation: str
    lookback: int
    clusters: int
    max_pairs: int
    max_coint_p: float
    max_adf_lag: int
    min_beta: float
    max_beta: float
    entry_z: float
    exit_z: float
    stop_z: float
    max_hold_sessions: int
    lag_sessions: int
    gross_per_pair: float
    cash_buffer: float
    initial_capital: float
    cost_bps: float
    slippage_bps: float
    borrow_bps_annual: float


# --- DATA FETCH (network) ---
def fetch_prices(tickers, start, end):
    folder = Path("data_cache")
    key = sha256(repr(("yahoo-adjusted-v1", tickers, start, end)).encode()).hexdigest()[:16]
    cache_file = folder / f"daily_{key}.csv"
    if not cache_file.exists():
        import yfinance as yf

        folder.mkdir(exist_ok=True)
        end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=folder, prefix="yfinance_") as session_cache:
            yf.set_tz_cache_location(session_cache)
            raw = yf.download(
                list(tickers), start=start, end=end_exclusive, interval="1d",
                auto_adjust=True, repair=False, group_by="column", multi_level_index=True,
                threads=8, timeout=10, progress=False,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily prices.")
        missing = [ticker for ticker in tickers if ("Close", ticker) not in raw
                   or raw["Close", ticker].isna().all()]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no prices for {', '.join(missing)}.")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=folder, suffix=".tmp", delete=False) as pending_file:
            pending_file.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            pending_file.write(csv_bytes)
        Path(pending_file.name).replace(cache_file)

    metadata, csv_bytes = cache_file.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not metadata.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_file}.")
    fetched_at = metadata[len(prefix):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0)
    raw.index = pd.DatetimeIndex(pd.to_datetime(raw.index))
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Pair:
    first: int
    second: int
    beta: float
    center: float
    scale: float

    @property
    def legs(self):
        return [self.first, self.second]

    def score(self, log_close):
        return (log_close[self.first] - self.beta * log_close[self.second] - self.center) / self.scale


def price_panels(raw, tickers):
    opens = raw["Open"].loc[:, list(tickers)]
    closes = raw["Close"].loc[:, list(tickers)]
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected one bar per session in chronological order.")
    for panel in (opens, closes):
        bad = ~np.isfinite(panel.to_numpy()) | (panel.to_numpy() <= 0)
        if bad.any():
            row, col = np.argwhere(bad)[0]
            raise ValueError(f"Missing or invalid daily quote for {tickers[col]} on {raw.index[row].date()}.")
    return opens, closes


def dependence_matrix(returns, method):
    if method == "absolute_pearson":
        return np.clip(np.abs(np.corrcoef(returns, rowvar=False)), 0, 1)
    observations = returns.T
    distances = np.abs(observations[:, :, None] - observations[:, None, :])
    row_means = distances.mean(axis=2, keepdims=True)
    distances -= row_means
    distances -= row_means.transpose(0, 2, 1)
    distances += row_means.mean(axis=1, keepdims=True)
    flattened = distances.reshape(len(observations), -1)
    flattened /= np.linalg.norm(flattened, axis=1, keepdims=True)
    return np.sqrt(np.clip(flattened @ flattened.T, 0, 1))


def form_pairs(log_history, parameters):
    returns = np.expm1(np.diff(log_history, axis=0))
    usable = np.flatnonzero(np.ptp(returns, axis=0) > 1e-12)
    if len(usable) <= parameters.clusters:
        return []
    dependence = dependence_matrix(returns[:, usable], parameters.correlation)
    dissimilarity = np.sqrt(2 * (1 - dependence))
    tree = linkage(squareform(dissimilarity, checks=False), method="average")
    groups = cut_tree(tree, n_clusters=[parameters.clusters]).ravel()
    candidates = [(i, j) for i, j in zip(*np.triu_indices(len(usable), k=1)) if groups[i] == groups[j]]
    candidates.sort(key=lambda pair: -dependence[pair])

    selected = []
    used = set()
    for i, j in candidates:
        first, second = int(usable[i]), int(usable[j])
        if first in used or second in used:
            continue
        y, x = log_history[:, first], log_history[:, second]
        x_centered = x - x.mean()
        beta = float(x_centered @ (y - y.mean()) / (x_centered @ x_centered))
        if not parameters.min_beta <= beta <= parameters.max_beta:
            continue
        spread = y - beta * x
        scale = float(spread.std(ddof=1))
        if scale <= 1e-10:
            continue
        statistic, p_value, _ = coint(y, x, trend="c", maxlag=parameters.max_adf_lag, autolag="aic")
        if not np.isfinite(statistic) or not p_value <= parameters.max_coint_p:
            continue
        selected.append(Pair(first, second, beta, float(spread.mean()), scale))
        used.update((first, second))
        if len(selected) == parameters.max_pairs:
            break
    return selected


def update_signals(selected, active, previous_scores, log_close, session, parameters):
    for pair in selected:
        score = pair.score(log_close)
        if pair in active:
            direction, since = active[pair]
            signed_score = direction * score
            if (signed_score >= -parameters.exit_z or signed_score <= -parameters.stop_z
                    or session - since >= parameters.max_hold_sessions):
                del active[pair]
        elif abs(previous_scores[pair]) < parameters.entry_z <= abs(score) < parameters.stop_z:
            active[pair] = (-int(np.sign(score)), session)
        previous_scores[pair] = score


def fill_amounts(quantities, opens, parameters):
    fill_values = quantities * opens * (1 + np.sign(quantities) * parameters.slippage_bps / 10_000)
    gross = float(np.abs(fill_values).sum())
    debit = float(fill_values.sum()) + gross * parameters.cost_bps / 10_000
    return debit, gross


def execute_targets(cash, positions, targets, opens, parameters):
    closing = np.zeros_like(opens)
    remaining = np.zeros_like(opens)
    for pair, (direction, quantities) in list(positions.items()):
        if targets.get(pair) == direction:
            remaining[pair.legs] += quantities
        else:
            closing[pair.legs] -= quantities
            del positions[pair]

    debit, gross = fill_amounts(closing, opens, parameters)
    cash -= debit
    trades = np.count_nonzero(closing)
    opening_value = cash + float(remaining @ opens)
    if cash < 0 or opening_value <= 0:
        raise RuntimeError("Insufficient funds for scheduled pair exits at the opening prices.")

    additions = {}
    proposed = np.zeros_like(opens)
    for pair, direction in targets.items():
        if pair not in positions:
            budget = opening_value * parameters.gross_per_pair
            notionals = direction * budget * np.array([1.0, -pair.beta]) / (1 + pair.beta)
            quantities = notionals / opens[pair.legs]
            proposed[pair.legs] = quantities
            additions[pair] = (direction, quantities)

    if additions:
        entry_debit, entry_gross = fill_amounts(proposed, opens, parameters)
        new_short_value = -float(np.minimum(proposed, 0) @ opens)
        short_value = -float(np.minimum(remaining, 0) @ opens)
        room = cash - short_value - opening_value * parameters.cash_buffer
        scale = min(1.0, max(0.0, room) / (entry_debit + new_short_value))
        if scale > 0:
            for pair, (direction, quantities) in additions.items():
                positions[pair] = (direction, quantities * scale)
            remaining += proposed * scale
            cash -= entry_debit * scale
            gross += entry_gross * scale
            trades += np.count_nonzero(proposed)
    if cash < 0:
        raise RuntimeError("Opening fills would leave negative cash.")
    return cash, remaining, gross, trades


def simulate(opens, closes, start, parameters):
    dates = closes.index
    opening = opens.to_numpy()
    closing = closes.to_numpy()
    log_closing = np.log(closing)
    first_session = dates.searchsorted(pd.Timestamp(start))
    if first_session < parameters.lookback or first_session >= len(dates):
        raise ValueError("The backtest needs a full warm-up window and at least one session.")

    cash = prior_value = parameters.initial_capital
    positions = {}
    quantities = np.zeros(closing.shape[1])
    pending = deque({} for _ in range(parameters.lag_sessions))
    active = {}
    monthly_pairs = []
    previous_scores = {}
    rows = []
    for session in range(first_session, len(dates)):
        days = (dates[session] - dates[session - 1]).days
        prior_short_value = -float(np.minimum(quantities, 0) @ closing[session - 1])
        cash -= prior_short_value * parameters.borrow_bps_annual / 10_000 * days / 365
        if cash < 0:
            raise RuntimeError(f"Insufficient cash for borrowing charges on {dates[session].date()}.")
        targets = pending.popleft()
        cash, quantities, gross, trades = execute_targets(cash, positions, targets, opening[session], parameters)
        value = cash + float(quantities @ closing[session])
        if value <= 0:
            raise RuntimeError(f"Nonpositive closing equity on {dates[session].date()}.")
        rows.append((value / prior_value - 1, gross / prior_value, trades))
        prior_value = value

        if session == first_session or dates[session].month != dates[session - 1].month:
            monthly_pairs = form_pairs(log_closing[session - parameters.lookback:session + 1], parameters)
            active.clear()
            previous_scores = {pair: pair.score(log_closing[session]) for pair in monthly_pairs}
        else:
            update_signals(monthly_pairs, active, previous_scores, log_closing[session], session, parameters)
        pending.append({pair: state[0] for pair, state in active.items()})

    return pd.DataFrame(rows, index=dates[first_session:], columns=["return", "turnover", "n_trades"])


def buy_and_hold(opens, closes, index, parameters):
    first_open = float(opens.loc[index[0]])
    debit, gross = fill_amounts(np.ones(1), np.array([first_open]), parameters)
    units = parameters.initial_capital / debit
    values = closes.loc[index] * units
    returns = values.pct_change()
    returns.iloc[0] = values.iloc[0] / parameters.initial_capital - 1
    daily = pd.DataFrame({"return": returns, "turnover": 0.0, "n_trades": 0})
    daily.at[index[0], "turnover"] = gross / debit
    daily.at[index[0], "n_trades"] = 1
    return daily


def metrics(daily, cash_returns):
    returns = daily["return"].to_numpy()
    excess = returns - cash_returns.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() / volatility * annualization) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualization) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def robustness_variants(default, settings):
    for lookback in settings["lookbacks"]:
        yield f"lookback={lookback}", replace(default, lookback=lookback)
    for entry_z in settings["entry_z"]:
        yield f"entry_z={entry_z}", replace(default, entry_z=entry_z)
    method = settings["alternative_correlation"]
    yield f"correlation={method}", replace(default, correlation=method)
    multiple = settings["cost_multiplier"]
    yield f"cost_and_slippage_multiple={multiple}", replace(
        default, cost_bps=default.cost_bps * multiple, slippage_bps=default.slippage_bps * multiple,
    )


def validate_parameters(parameters, n_symbols):
    if (parameters.correlation not in {"distance", "absolute_pearson"}
            or not 1 <= parameters.clusters < n_symbols
            or not 1 <= parameters.max_pairs <= n_symbols // 2
            or not 0 <= parameters.max_adf_lag < parameters.lookback // 2 - 2
            or parameters.lag_sessions < 1 or parameters.max_hold_sessions < 1
            or not 0 < parameters.max_coint_p < 1 or not 0 < parameters.min_beta <= parameters.max_beta
            or not 0 <= parameters.exit_z < parameters.entry_z < parameters.stop_z):
        raise ValueError("Invalid strategy parameters.")
    if (not 0 < parameters.gross_per_pair * parameters.max_pairs <= 1
            or not 0 < parameters.cash_buffer < 1 or parameters.initial_capital <= 0
            or parameters.cost_bps < 0 or not 0 <= parameters.slippage_bps < 10_000
            or parameters.borrow_bps_annual < 0):
        raise ValueError("Invalid cost or sizing parameters.")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    symbols = tuple(config["universe"])
    benchmark, cash_proxy = config["benchmark"], config["cash_proxy"]
    tickers = (*symbols, benchmark, cash_proxy)
    if len(tickers) != len(set(tickers)):
        raise ValueError("Expected distinct universe, benchmark and cash-proxy symbols.")
    dates = config["dates"]
    download_start, start, oos_start, end = (dates[key] for key in
                                            ("download_start", "backtest_start", "oos_start", "backtest_end"))
    if not download_start < start < oos_start < end:
        raise ValueError("Expected ordered download, backtest, split and end dates.")
    parameters = Parameters(**config["parameters"])
    variants = list(robustness_variants(parameters, config["robustness"]))
    for case in [parameters, *(variant for _, variant in variants)]:
        validate_parameters(case, len(symbols))

    raw, fetched_at = fetch_prices(tickers, download_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted open and close", flush=True)
    opens, closes = price_panels(raw.loc[download_start:end], tickers)
    if ((closes.index[0] - pd.Timestamp(download_start)).days > 7
            or (pd.Timestamp(end) - closes.index[-1]).days > 7):
        raise ValueError("Yahoo Finance data do not cover the requested date range.")
    cash_returns = closes[cash_proxy].pct_change()
    asset_opens, asset_closes = opens.loc[:, list(symbols)], closes.loc[:, list(symbols)]
    is_mask = closes.index < pd.Timestamp(oos_start)

    cases_run = {parameters}
    with threadpool_limits(limits=1, user_api="blas"):
        print("ROBUSTNESS (IS only, fixed specification)", flush=True)
        for label, variant in variants:
            if variant in cases_run:
                continue
            daily = simulate(asset_opens.loc[is_mask], asset_closes.loc[is_mask], start, variant)
            cases_run.add(variant)
            print(f"ROBUSTNESS_IS {label}: {json.dumps(metrics(daily, cash_returns), allow_nan=False)}", flush=True)
        daily_results = simulate(asset_opens, asset_closes, start, parameters)

    benchmark_results = buy_and_hold(opens[benchmark], closes[benchmark], daily_results.index, parameters)
    is_days = daily_results.index < pd.Timestamp(oos_start)
    if min(is_days.sum(), (~is_days).sum()) < 2:
        raise ValueError("Expected at least two test sessions in each period.")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        "is": metrics(daily_results.loc[is_days], cash_returns),
        "oos": metrics(daily_results.loc[~is_days], cash_returns),
        "full": metrics(daily_results, cash_returns),
        "benchmark": metrics(benchmark_results, cash_returns),
    }
    if results["full"]["n_trades"] == 0:
        raise RuntimeError("The default backtest had no executed trades.")
    print(f"PARAM_COMBOS_TRIED: {len(cases_run)}")
    for period in ("is", "oos", "full", "benchmark"):
        label = benchmark + " benchmark (full)" if period == "benchmark" else period.upper()
        print(f"{label}: {json.dumps(results[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

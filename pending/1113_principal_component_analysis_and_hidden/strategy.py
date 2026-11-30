"""Weekly sector rotation using PCA and a Gaussian hidden Markov model.

Paper: Principal Component Analysis and Hidden Markov Model for Forecasting
Stock Returns, Eugene W. Park, 2023, CC BY 4.0.
https://arxiv.org/abs/2307.00459

References read for methodology, with independent implementation:
hmmlearn (BSD-3-Clause), Gaussian HMM fitting and initialization:
https://github.com/hmmlearn/hmmlearn/blob/main/examples/plot_gaussian_model_selection.py
https://pypi.org/project/hmmlearn/
Regime Adaptive Portfolio (no license declared), forward filtering:
https://github.com/AbdelkrimCode/regime-adaptive-portfolio/blob/main/models/hmm.py
QuantConnect tutorial (example license unconfirmed, read only):
https://www.quantconnect.com/docs/v2/research-environment/machine-learning/popular-libraries/hmmlearn

Data source: Yahoo Finance (https://finance.yahoo.com/), via yfinance
(Apache-2.0). https://ranaroussi.github.io/yfinance/advanced/caching.html
"""

import hashlib
import json
import signal
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from numba import njit


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo Finance via yfinance auto_adjust=True, split/dividend-adjusted OHLC"


def load_config():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    for field in ("data_start", "backtest_start", "oos_start", "data_end"):
        config[field] = pd.Timestamp(config[field])
    if not config["data_start"] < config["backtest_start"] < config["oos_start"] < config["data_end"]:
        raise ValueError("Expected data_start < backtest_start < oos_start < data_end")
    symbols = [*config["universe"], config["benchmark"], config["risk_free_proxy"]]
    if len(set(symbols)) != len(symbols):
        raise ValueError("The universe, benchmark and risk-free symbol must be distinct")
    model = config["model"]
    if not 1 <= model["top_n"] <= len(config["universe"]) or model["lookback_weeks"] < 52:
        raise ValueError("Invalid portfolio size or training window")
    if model["hmm_iterations"] < 2 or min(
        model["hmm_tolerance"], model["variance_floor_fraction"], model["transition_pseudocount"]
    ) <= 0:
        raise ValueError("Invalid HMM fit settings")
    if any(not 0 < value <= 1 for value in (
        model["retained_variance"], *config["robustness"]["retained_variance"]
    )):
        raise ValueError("Retained variance must lie in (0, 1]")
    execution = config["execution"]
    if execution["lag_sessions"] < 1:
        raise ValueError("Execution lag must be at least one session")
    for slippage in (execution["slippage_bps"], config["robustness"]["higher_slippage_bps"]):
        trading_cost(execution["cost_bps"], slippage)
    return config


# --- DATA FETCH (network) ---
def download_snapshot(symbols, start, end, path):
    import yfinance as yf

    # Keep the library's anonymous session artifacts inside the local cache during fetch.
    with TemporaryDirectory(dir=path.parent, prefix="yfinance-") as session_cache:
        yf.set_tz_cache_location(session_cache)
        for _ in range(2):
            table = yf.download(
                symbols,
                start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=True,
                actions=True,
                repair=False,
                progress=False,
                threads=4,
                timeout=12,
                ignore_tz=True,
                multi_level_index=True,
            )
            required = [(field, symbol) for field in ("Open", "Close") for symbol in symbols]
            if not table.empty and all(
                column in table and table[column].notna().any() for column in required
            ):
                break
        else:
            raise RuntimeError("Yahoo Finance did not return every requested open/close series")

    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as snapshot:
        temporary_path = Path(snapshot.name)
        snapshot.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
        snapshot.write(table.to_csv(lineterminator="\n").encode("utf-8"))
    temporary_path.replace(path)


def fetch_data(symbols, start, end):
    """Return the unfiltered yfinance table and timestamp from its CSV snapshot."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(",".join(sorted(symbols)).encode()).hexdigest()[:16]
    path = cache_dir / f"yahoo_adjusted_{start.date()}_{end.date()}_{key}.csv"
    if not path.is_file():
        download_snapshot(symbols, start, end, path)
    with path.open("rb") as source:
        metadata = source.readline().decode("ascii").strip()
        if not metadata.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = metadata.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        table = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


def price_panels(table, config):
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    symbols = [*universe, benchmark, risk_free_proxy]
    table = table.sort_index().loc[config["data_start"]:config["data_end"]]
    if table.index.has_duplicates:
        raise ValueError("Duplicate price dates")
    opens = table["Open"].reindex(columns=symbols)
    closes = table["Close"].reindex(columns=symbols)
    sessions = closes.index[closes[[*universe, benchmark]].notna().any(axis=1)]
    if sessions.empty or (config["data_end"] - sessions[-1]).days > 7:
        raise ValueError("Benchmark history does not reach the requested end")
    opens, closes = opens.loc[sessions], closes.loc[sessions]
    for panel in (opens, closes):
        for required in (panel[[*universe, benchmark]], panel.loc[config["backtest_start"]:, [risk_free_proxy]]):
            valid = np.isfinite(required) & (required > 0)
            if not valid.to_numpy().all():
                first_bad = valid.stack().loc[lambda values: ~values].index[0]
                raise ValueError(f"Missing or invalid adjusted price for {first_bad}")
    return opens, closes


@njit(cache=False)
def forward_backward(emissions, start, transition):
    """Scaled Baum-Welch state probabilities and expected transition counts."""
    n_weeks, n_states = emissions.shape
    forward = np.empty_like(emissions)
    scales = np.empty(n_weeks)
    forward[0] = start * emissions[0]
    scales[0] = forward[0].sum()
    forward[0] /= scales[0]
    for week in range(1, n_weeks):
        for state in range(n_states):
            predicted = 0.0
            for previous in range(n_states):
                predicted += forward[week - 1, previous] * transition[previous, state]
            forward[week, state] = predicted * emissions[week, state]
        scales[week] = forward[week].sum()
        forward[week] /= scales[week]

    posterior = np.empty_like(forward)
    posterior[-1] = forward[-1]
    transition_counts = np.zeros_like(transition)
    backward = np.ones(n_states)
    for week in range(n_weeks - 2, -1, -1):
        next_likelihood = emissions[week + 1] * backward / scales[week + 1]
        for previous in range(n_states):
            backward[previous] = 0.0
            for state in range(n_states):
                contribution = transition[previous, state] * next_likelihood[state]
                backward[previous] += contribution
                transition_counts[previous, state] += forward[week, previous] * contribution
        posterior[week] = forward[week] * backward
        posterior[week] /= posterior[week].sum()
    return posterior, transition_counts, np.log(scales).sum()


def forecast_factors(factors, model):
    """Estimate two diagonal-Gaussian states and forecast from the terminal filter."""
    floor = factors.var(axis=0) * model["variance_floor_fraction"]
    squared = factors ** 2
    energy = np.sum(squared, axis=1)
    initial_partitions = (energy > np.median(energy), factors[:, 0] > np.median(factors[:, 0]))
    pseudocount = model["transition_pseudocount"]
    best_score = -np.inf
    best_forecast = None
    chosen_converged = False
    for high in initial_partitions:
        if high.all() or not high.any():
            continue
        groups = (factors[~high], factors[high])
        means = np.stack([group.mean(axis=0) for group in groups])
        variances = np.maximum(np.stack([group.var(axis=0) for group in groups]), floor)
        transition = np.array([[0.9, 0.1], [0.1, 0.9]])
        start = np.full(2, 0.5)
        prior_score = -np.inf
        for _ in range(model["hmm_iterations"]):
            deviations = factors[:, None, :] - means[None, :, :]
            log_density = -0.5 * (np.log(variances) + deviations ** 2 / variances).sum(axis=2)
            offsets = log_density.max(axis=1, keepdims=True)
            emissions = np.exp(np.maximum(log_density - offsets, -300.0))
            posterior, transition_counts, scaled_score = forward_backward(emissions, start, transition)
            score = scaled_score + offsets.sum()
            converged = abs(score - prior_score) <= model["hmm_tolerance"]
            if score > best_score:
                best_score = score
                best_forecast = posterior[-1] @ transition @ means
                chosen_converged = converged
            if converged:
                # A near-identical score from the previous step can win with a variance floor.
                if best_score - score <= model["hmm_tolerance"]:
                    chosen_converged = True
                break

            prior_score = score
            start = (posterior[0] + pseudocount) / (1 + 2 * pseudocount)
            transition = transition_counts + pseudocount
            transition /= transition.sum(axis=1, keepdims=True)
            state_weights = posterior.sum(axis=0)[:, None]
            means = posterior.T @ factors / state_weights
            variances = np.maximum(posterior.T @ squared / state_weights - means ** 2, floor)

    if best_forecast is None or not np.isfinite(best_forecast).all():
        raise ValueError("Gaussian HMM produced no finite forecast")
    return best_forecast, chosen_converged


def target_weights(window, model):
    center = window.mean(axis=0)
    scale = window.std(axis=0)
    if np.any(scale <= 0):
        raise ValueError("A sector has constant returns in the training window")
    normalized = (window - center) / scale
    # PCA of standardized sector returns. Discard numerically zero eigenvalues.
    variance, vectors = np.linalg.eigh(normalized.T @ normalized)
    variance = variance[::-1]
    positive = variance > variance[0] * 1e-12
    variance = variance[positive]
    explained = np.cumsum(variance) / variance.sum()
    n_factors = min(len(variance), np.searchsorted(explained, model["retained_variance"]) + 1)
    loadings = vectors[:, ::-1][:, :n_factors]
    factor_forecast, converged = forecast_factors(normalized @ loadings, model)
    sector_forecast = (loadings @ factor_forecast) * scale + center
    top_n = model["top_n"]
    winners = np.argsort(-sector_forecast, kind="stable")[:top_n]
    target = np.zeros(window.shape[1])
    target[winners] = 1.0 / top_n
    return target, converged


def build_signals(closes, start, model, lag):
    weekly_closes = closes.resample("W-FRI").last()
    if weekly_closes.isna().any().any():
        raise ValueError("Missing a full week of sector closes")
    weekly_returns = weekly_closes.pct_change(fill_method=None).iloc[1:]
    dates = weekly_returns.index
    returns = weekly_returns.to_numpy()
    lookback = model["lookback_weeks"]
    execution_rows = closes.index.searchsorted(dates, side="right") + lag - 1
    first_row = closes.index.searchsorted(start)
    signals = {}
    unfinished_fits = 0
    for week in range(lookback - 1, len(dates)):
        row = int(execution_rows[week])
        if row >= len(closes):
            break
        if row < first_row:
            continue
        if not dates[week] < closes.index[row]:
            raise RuntimeError("A target was scheduled before its decision became available")
        window = returns[week - lookback + 1:week + 1]
        weights, converged = target_weights(window, model)
        signals[closes.index[row]] = weights
        unfinished_fits += int(not converged)
    if not signals:
        raise ValueError("Insufficient warmup or evaluation history for any signals")
    return signals, unfinished_fits


def trading_cost(cost_bps, slippage_bps):
    if min(cost_bps, slippage_bps) < 0 or cost_bps + slippage_bps >= 10_000:
        raise ValueError("Invalid commission or slippage")
    return (cost_bps + slippage_bps) / 10_000


def simulate(opens, closes, start, signals, rate):
    """Mark fractional positions at the open, rebalance, then mark at the close."""
    opens = opens.loc[start:]
    sessions = opens.index
    overnight = (opens / closes.shift(1).loc[sessions]).to_numpy(copy=True)
    overnight[0] = 1.0
    intraday = (closes.loc[sessions] / opens).to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row, date in enumerate(sessions):
        positions *= overnight[row]
        open_value = cash + positions.sum()
        filled_notional = 0.0
        n_trades = 0
        if date in signals:
            delta = signals[date] * open_value - positions
            sells = np.maximum(-delta, 0.0)
            cash += sells.sum() * (1.0 - rate)
            positions -= sells
            buys = np.maximum(delta, 0.0)
            buy_total = buys.sum()
            if buy_total:
                # Size from open marks and cap gross buys using proceeds after costs.
                buys *= min(1.0, cash / (buy_total * (1.0 + rate)))
            positions += buys
            cash -= buys.sum() * (1.0 + rate)
            if cash < -1e-12 * open_value:
                raise RuntimeError("Negative cash after fills")
            cash = max(cash, 0.0)
            filled_notional = sells.sum() + buys.sum()
            n_trades = int(np.count_nonzero((sells + buys) > open_value * 1e-12))

        positions *= intraday[row]
        end_value = cash + positions.sum()
        daily_results.append((end_value / previous_value - 1, filled_notional / open_value, n_trades))
        previous_value = end_value
    return pd.DataFrame(daily_results, index=sessions, columns=["return", "turnover", "n_trades"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.loc[daily.index].to_numpy()
    cumulative = np.r_[1.0, np.cumprod(1 + returns)]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(cumulative[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() / volatility * scale) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility > 0 else None,
        "max_drawdown": float((cumulative / np.maximum.accumulate(cumulative) - 1).min()),
        "total_return": float(cumulative[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def report(label, payload):
    print(f"{label}: {json.dumps(payload, ensure_ascii=False, allow_nan=False)}", flush=True)


def run():
    config = load_config()
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free_proxy = config["risk_free_proxy"]
    model = config["model"]
    execution = config["execution"]
    lag = execution["lag_sessions"]
    rate = trading_cost(execution["cost_bps"], execution["slippage_bps"])
    start = config["backtest_start"]
    split = config["oos_start"]
    table, fetched_at = fetch_data([*universe, benchmark, risk_free_proxy], config["data_start"], config["data_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    opens, closes = price_panels(table, config)
    risk_free = closes[risk_free_proxy].pct_change(fill_method=None).loc[start:]
    first = risk_free.index[0]
    risk_free.iloc[0] = closes.at[first, risk_free_proxy] / opens.at[first, risk_free_proxy] - 1

    is_opens = opens.loc[opens.index < split, universe]
    is_closes = closes.loc[closes.index < split, universe]
    sensitivities = []
    for retained in config["robustness"]["retained_variance"]:
        varied = {**model, "retained_variance": retained}
        targets, unfinished = build_signals(is_closes, start, varied, lag)
        daily = simulate(is_opens, is_closes, start, targets, rate)
        sensitivities.append({
            "retained_variance": retained,
            "hmm_fits_without_convergence": unfinished,
            **metrics(daily, risk_free),
        })

    high_slippage = config["robustness"]["higher_slippage_bps"]
    high_rate = trading_cost(execution["cost_bps"], high_slippage)
    is_targets, unfinished = build_signals(is_closes, start, model, lag)
    high_cost = simulate(is_opens, is_closes, start, is_targets, high_rate)
    sensitivities.append({
        "retained_variance": model["retained_variance"],
        "slippage_bps": high_slippage,
        "hmm_fits_without_convergence": unfinished,
        **metrics(high_cost, risk_free),
    })
    report("ROBUSTNESS_IS", sensitivities)

    targets, unfinished = build_signals(closes[universe], start, model, lag)
    prefix = {day: weights for day, weights in targets.items() if day < split}
    if prefix.keys() != is_targets.keys() or any(
        not np.array_equal(weights, prefix[day]) for day, weights in is_targets.items()
    ):
        raise RuntimeError("IS signals changed when OOS prices were appended")
    daily_results = simulate(opens[universe], closes[universe], start, targets, rate)
    benchmark_daily = simulate(opens[[benchmark]], closes[[benchmark]], start, {first: np.ones(1)}, rate)
    report("HMM_FIT_DIAGNOSTICS", {"windows": len(targets), "without_convergence": unfinished})
    print(
        "LOOKAHEAD_CHECK: Friday decision uses completed exchange closes; later session open sizes fills. "
        "BIL is used only in metrics. Price ratios remove constant split/dividend back-adjustment scale. "
        "Appending OOS data preserved IS targets; variants used IS dates only."
    )

    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
    }
    periods = {
        "is": daily_results.index < split,
        "oos": daily_results.index >= split,
        "full": slice(None),
    }
    for name, rows in periods.items():
        results[name] = metrics(daily_results.loc[rows], risk_free)
        report(name.upper(), results[name])
        benchmark_result = metrics(benchmark_daily.loc[rows], risk_free)
        report(f"BENCHMARK_{benchmark}_{name.upper()}", benchmark_result)
    results["benchmark"] = benchmark_result
    if any(results[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The default simulation must have fills in both periods")
    print(f"PARAM_COMBOS_TRIED: {1 + len(sensitivities)}")
    report("RESULTS_JSON", results)


def time_limit_reached(_signum, _frame):
    raise TimeoutError("Research run exceeded the 14-minute time limit")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit_reached)
    signal.alarm(14 * 60)
    try:
        run()
    finally:
        signal.alarm(0)

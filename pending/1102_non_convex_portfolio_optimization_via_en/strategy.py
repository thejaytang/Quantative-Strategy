"""Cardinality-constrained energy-based index tracking, strategy 1102.

Source: Non-Convex Portfolio Optimization via Energy-Based Models: A Comparative
Analysis Using the Thermodynamic HypergRaphical Model Library (THRML) for Index
Tracking. Javier Mancilla, Theodoros D. Bouloumis, Frederic Goguikian (2026).
https://arxiv.org/abs/2601.07792 (arXiv non-exclusive distribution license).
Data source: Yahoo Finance (via yfinance), public daily ETF and VIX series.

Research references (ideas only, independently implemented):
THRML, Apache-2.0: https://github.com/extropic-ai/thrml
https://raw.githubusercontent.com/extropic-ai/thrml/main/thrml/models/ising.py
https://docs.thrml.ai/en/latest/02_spin_models.html
https://pypi.org/project/thrml/
sparseIndexTracking, GPL-3.0: https://github.com/dppalomar/sparseIndexTracking
https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R
https://cran.r-project.org/web/packages/sparseIndexTracking/vignettes/SparseIndexTracking.html
QuantConnect Sparse Optimization, read-only tutorial, no page code license found:
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization
"""

import hashlib
import json
import re
import signal
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
PRICE_BASIS = "Yahoo Finance via yfinance auto_adjust=True, split- and distribution-adjusted OHLC ratios"


# --- DATA FETCH (network) ---
def fetch_market_table(symbols, start, end):
    """Cache the original yfinance table as CSV before any transformations."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    date_key = f"{start}_{end}"
    symbol_key = hashlib.sha256(",".join(sorted(symbols)).encode("ascii")).hexdigest()[:16]
    path = cache_dir / f"yahoo_daily_adjusted_{date_key}_{symbol_key}.csv"
    if not path.exists():
        import yfinance as yf

        exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=cache_dir, prefix="yfinance_") as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            for _ in range(2):
                raw = yf.download(
                    symbols, start=start, end=exclusive_end, interval="1d", actions=True,
                    auto_adjust=True, keepna=True, ignore_tz=True, group_by="ticker",
                    progress=False, threads=4, timeout=12,
                )
                missing = [symbol for symbol in symbols
                           if raw is None or (symbol, "Close") not in raw.columns
                           or not raw[(symbol, "Close")].notna().any()]
                if not missing:
                    break
            else:
                raise RuntimeError(f"Yahoo Finance returned no daily history for {', '.join(missing)}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".part", delete=False) as pending:
            staged = Path(pending.name)
            pending.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            pending.write(csv_bytes)
        try:
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)

    header, separator, csv_bytes = path.read_bytes().partition(b"\n")
    if not separator or not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch time in {path}")
    fetched_at = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode("ascii"))
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def market_inputs(raw, assets, benchmark, risk_free, volatility, vix_lag, data_start, end):
    if (not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique
            or not raw.index.is_monotonic_increasing or not raw.columns.is_unique):
        raise ValueError("Expected a chronological table with unique dates and fields")
    symbols = [*assets, benchmark, risk_free]
    dates = raw[(benchmark, "Close")].dropna().index
    if (not len(dates) or not 0 <= (dates[0] - data_start).days <= 7
            or not 0 <= (end - dates[-1]).days <= 7):
        raise ValueError("Benchmark history does not cover the configured span")
    close = raw.xs("Close", level=1, axis=1).loc[dates, symbols]
    opened = raw.xs("Open", level=1, axis=1).loc[dates, symbols]
    volume = raw.xs("Volume", level=1, axis=1).loc[dates, assets]
    vix = raw[(volatility, "Close")].reindex(dates)
    for label, series in (("close", close), ("open", opened), ("VIX", vix)):
        values = series.to_numpy()
        if not (np.isfinite(values).all() and (values > 0).all()):
            raise ValueError(f"Missing or nonpositive {label} on a benchmark session")
    if not (np.isfinite(volume.to_numpy()).all() and (volume.to_numpy() >= 0).all()):
        raise ValueError("Missing or negative ETF volume on a benchmark session")
    overnight = opened / close.shift(1)
    intraday = close / opened
    returns = close.pct_change(fill_method=None)
    return overnight, intraday, returns, volume, vix.shift(vix_lag)


def unit_range(values):
    spread = np.ptp(values)
    if spread == 0:
        return np.zeros_like(values)
    return (values - values.min()) / spread


def energy_terms(window, volume_window, vix, model):
    """Construct E(x) = bias @ x + sum_{i<j} coupling[i,j] * x[i] * x[j]."""
    assets = window[:, :-1]
    centered = window - window.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    if (norms <= 0).any() or not np.isfinite(vix):
        raise ValueError("Undefined correlation or unavailable lagged VIX")
    standardized = centered / norms
    correlations = standardized.T @ standardized
    beta = (centered[:, :-1].T @ centered[:, -1]) / (centered[:, -1] @ centered[:, -1])
    tracking = correlations[:-1, -1] * np.exp(-np.abs(beta - 1.0))
    momentum = unit_range(assets[:-model["momentum_skip_sessions"]].mean(axis=0))
    recent = model["liquidity_recent_sessions"]
    typical_volume = volume_window[:-recent].mean(axis=0)
    if (typical_volume <= 0).any():
        raise ValueError("Relative volume requires positive historical average volume")
    liquidity = unit_range(volume_window[-recent:].mean(axis=0) / typical_volume)
    quality = (model["tracking_weight"] * tracking + model["momentum_weight"] * momentum
               + model["liquidity_weight"] * liquidity)
    strength = model["coupling_base"] * np.exp(-model["vix_decay"] * (vix / model["vix_reference"] - 1))
    strength = np.clip(strength, model["coupling_min"], model["coupling_max"])
    pairwise = correlations[:-1, :-1].copy()
    pairwise[np.abs(pairwise) <= model["correlation_threshold"]] = 0.0
    np.fill_diagonal(pairwise, 0.0)
    return -model["energy_scale"] * quality, model["energy_scale"] * strength * pairwise


def selection_frequencies(bias, coupling, model, rng):
    """Sample a fixed-K Boltzmann model with two-coordinate Gibbs updates."""
    n_assets, cardinality = len(bias), model["cardinality"]
    chains = model["chains"]
    initial = np.array([rng.permutation(n_assets) for _ in range(chains)])
    selected, unselected = initial[:, :cardinality], initial[:, cardinality:]
    fields = bias + coupling[selected].sum(axis=1)
    chain_rows = np.arange(chains)
    frequencies = np.zeros(n_assets, dtype=float)
    temperatures = np.logspace(model["log10_inverse_temperature_min"],
                               model["log10_inverse_temperature_max"], model["temperatures"])
    burnin, samples = model["burnin_sweeps"], model["sample_sweeps"]
    shape = (burnin + samples, n_assets, chains)
    for inverse_temperature in temperatures:
        exit_slots = rng.integers(cardinality, size=shape)
        entry_slots = rng.integers(n_assets - cardinality, size=shape)
        logistic_draws = rng.logistic(size=shape)
        for sweep, (exits, entries, draws) in enumerate(zip(exit_slots, entry_slots, logistic_draws)):
            for exit_slot, entry_slot, draw in zip(exits, entries, draws):
                leaving = selected[chain_rows, exit_slot]
                entering = unselected[chain_rows, entry_slot]
                # The entering field still includes the asset about to leave.
                energy_delta = (fields[chain_rows, entering] - fields[chain_rows, leaving]
                                - coupling[entering, leaving])
                swap = draw < -inverse_temperature * energy_delta
                rows = chain_rows[swap]
                selected[rows, exit_slot[swap]] = entering[swap]
                unselected[rows, entry_slot[swap]] = leaving[swap]
                fields[rows] += coupling[entering[swap]] - coupling[leaving[swap]]
            if sweep >= burnin:
                frequencies += np.bincount(selected.ravel(), minlength=n_assets)
    return frequencies / (len(temperatures) * chains * samples)


def sector_weights(frequencies, groups, model):
    order = np.argsort(-frequencies, kind="stable")
    cardinality, minimum = model["cardinality"], model["min_sectors"]
    cap = int(cardinality * model["max_sector_fraction"])
    count = np.zeros(groups.max() + 1, dtype=int)
    picked = np.zeros(len(order), dtype=bool)
    size = 0
    for index in order:
        if count[groups[index]] == 0:
            picked[index] = True
            count[groups[index]] += 1
            size += 1
            if size == minimum:
                break
    for index in order:
        if size == cardinality:
            break
        if not picked[index] and count[groups[index]] < cap:
            picked[index] = True
            count[groups[index]] += 1
            size += 1
    if size != cardinality or np.count_nonzero(count) < minimum or count.max() > cap:
        raise ValueError("Infeasible cardinality and sector constraints")
    return picked.astype(float) / cardinality


def quarterly_targets(returns, volume, vix, groups, first_row, model, lag):
    dates = returns.index
    quarter = dates.to_period("Q")
    first_of_quarter = np.flatnonzero(quarter[1:] != quarter[:-1]) + 1
    lookback = model["lookback_sessions"]
    targets = {}
    for quarter_row in first_of_quarter:
        signal_row = quarter_row - 1
        fill_row = signal_row + lag
        if not first_row <= fill_row < len(dates):
            continue
        window_start = signal_row - lookback + 1
        if window_start < 1:
            raise ValueError("Insufficient warmup before a quarter's signal")
        past = slice(window_start, signal_row + 1)
        bias, coupling = energy_terms(returns.iloc[past].to_numpy(), volume.iloc[past].to_numpy(),
                                      vix.iloc[signal_row], model)
        rng = np.random.default_rng([model["seed"], dates[signal_row].toordinal()])
        frequencies = selection_frequencies(bias, coupling, model, rng)
        targets[fill_row] = (signal_row, sector_weights(frequencies, groups, model))
    return targets


def opening_rebalance(positions, cash, weights, rate):
    """Find the largest affordable allocation using the current open values."""
    opening_value = cash + positions.sum()
    lower, upper = 0.0, opening_value
    for _ in range(52):
        budget = (lower + upper) / 2
        updated = budget * weights
        required = updated.sum() + rate * np.abs(updated - positions).sum()
        if required <= opening_value:
            lower = budget
        else:
            upper = budget
    updated = lower * weights
    trades = np.abs(updated - positions)
    gross_traded = trades.sum()
    remaining = opening_value - (updated.sum() + rate * gross_traded)
    if remaining < 0:
        raise ArithmeticError("Opening fills were not fully funded")
    return updated, remaining, gross_traded / opening_value, np.count_nonzero(trades > 1e-12 * opening_value)


def simulate(overnight, intraday, first_row, targets, rate):
    overnight_values, intraday_values = overnight.to_numpy(), intraday.to_numpy()
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    rows = []
    for row in range(first_row, len(overnight)):
        positions *= overnight_values[row]
        turnover = trades = 0
        if row in targets:
            positions, cash, turnover, trades = opening_rebalance(positions, cash, targets[row][1], rate)
        positions *= intraday_values[row]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(rows, index=overnight.index[first_row:],
                        columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    equity = np.r_[1.0, (1 + returns.to_numpy()).cumprod()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility, excess_volatility = returns.std(), excess.std()
    return {
        "cagr": float(equity[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((equity / np.maximum.accumulate(equity) - 1).min()),
        "total_return": float(equity[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def cost_rate(execution):
    fees = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    if not (fees >= 0 and slippage >= 0 and fees + slippage < 10_000):
        raise ValueError("Costs and slippage must be nonnegative and total less than 10,000 bps")
    return (fees + slippage) / 10_000


def validate_model(model, groups):
    if not np.isfinite(list(model.values())).all():
        raise ValueError("Model parameters must be finite")
    integer_parameters = ("cardinality", "min_sectors", "lookback_sessions", "momentum_skip_sessions",
                          "liquidity_recent_sessions", "chains", "temperatures", "sample_sweeps",
                          "burnin_sweeps", "seed")
    if any(type(model[key]) is not int for key in integer_parameters):
        raise ValueError("Counts, window lengths and seed must be integers")
    cardinality, minimum = model["cardinality"], model["min_sectors"]
    counts = np.bincount(groups)
    cap = int(cardinality * model["max_sector_fraction"])
    lookback = model["lookback_sessions"]
    if (not 1 <= minimum <= min(cardinality, len(counts)) or not cardinality < len(groups)
            or not 0 < model["max_sector_fraction"] <= 1 or np.minimum(counts, cap).sum() < cardinality
            or not 0 < model["momentum_skip_sessions"] < lookback
            or not 0 < model["liquidity_recent_sessions"] < lookback
            or not 0 <= model["correlation_threshold"] < 1 or model["energy_scale"] <= 0
            or not 0 < model["coupling_min"] <= model["coupling_max"] or model["coupling_base"] <= 0
            or not model["vix_reference"] > 0 or model["vix_decay"] < 0
            or min(model["chains"], model["temperatures"], model["sample_sweeps"]) < 1
            or model["burnin_sweeps"] < 0 or model["seed"] < 0):
        raise ValueError("Invalid model or sector limits")


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    dates = config["dates"]
    data_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in ("data_start", "start", "is_end", "end"))
    universe = config["universe"]
    assets = [symbol for members in universe.values() for symbol in members]
    groups = np.repeat(np.arange(len(universe)), [len(members) for members in universe.values()])
    benchmark, risk_free, volatility = (config[key] for key in ("benchmark", "risk_free_proxy", "volatility_index"))
    symbols = [*assets, benchmark, risk_free, volatility]
    execution, model, robustness = (config[key] for key in ("execution", "model", "robustness"))
    lag, vix_lag = execution["lag_sessions"], execution["vix_lag_sessions"]
    if (not data_start < start <= is_end < end or type(lag) is not int or lag < 1
            or type(vix_lag) is not int or vix_lag < 1 or not universe or any(not group for group in universe.values())
            or len(set(symbols)) != len(symbols)
            or not all(re.fullmatch(r"\^?[A-Z][A-Z.]{0,7}", symbol) for symbol in symbols)):
        raise ValueError("Invalid date, lag or universe settings")
    rate, higher_rate = cost_rate(execution), cost_rate(robustness["higher_cost"])
    if higher_rate <= rate:
        raise ValueError("Robustness costs must exceed official costs")
    variants = [(key, value) for key in ("cardinality", "coupling_base") for value in robustness[key]]
    variants = [(key, value) for key, value in dict.fromkeys(variants) if value != model[key]]
    validate_model(model, groups)
    for key, value in variants:
        validate_model(model | {key: value}, groups)

    raw, fetched_at = fetch_market_table(symbols, data_start.date().isoformat(), end.date().isoformat())
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_BASIS}", flush=True)
    overnight, intraday, returns, volume, vix = market_inputs(raw, assets, benchmark, risk_free,
                                                             volatility, vix_lag, data_start, end)
    first_row = returns.index.searchsorted(start)
    is_stop = returns.index.searchsorted(is_end, side="right")
    if first_row < 1 or is_stop - first_row < 2 or len(returns) - is_stop < 2:
        raise ValueError("Insufficient observations in the configured periods")
    signal_returns = returns[[*assets, benchmark]]
    modeled_overnight, modeled_intraday = overnight[assets], intraday[assets]
    risk_free_returns = returns[risk_free].copy()
    risk_free_returns.iloc[first_row] = intraday[risk_free].iloc[first_row] - 1.0
    benchmark_daily = simulate(overnight[[benchmark]], intraday[[benchmark]], first_row,
                               {first_row: (None, np.ones(1))}, rate)

    def tracking_error(sample):
        active = sample["return"] - benchmark_daily.loc[sample.index, "return"]
        return float(active.std() * np.sqrt(SESSIONS_PER_YEAR))

    print("ROBUSTNESS (IS only)", flush=True)
    trials = 0
    for key, value in variants + [("higher_cost", higher_rate)]:
        variant = model if key == "higher_cost" else model | {key: value}
        variant_rate = higher_rate if key == "higher_cost" else rate
        targets = quarterly_targets(signal_returns.iloc[:is_stop], volume.iloc[:is_stop], vix.iloc[:is_stop],
                                    groups, first_row, variant, lag)
        sample = simulate(modeled_overnight.iloc[:is_stop], modeled_intraday.iloc[:is_stop],
                          first_row, targets, variant_rate)
        trials += 1
        label = f"total_cost_bps={higher_rate * 10_000:g}" if key == "higher_cost" else f"{key}={value:g}"
        print(f"{label} " + json.dumps(metrics(sample, risk_free_returns) | {"tracking_error": tracking_error(sample)},
                                      allow_nan=False), flush=True)

    targets = quarterly_targets(signal_returns, volume, vix, groups, first_row, model, lag)
    if not targets or any(fill_row - signal_row != lag for fill_row, (signal_row, _) in targets.items()):
        raise ArithmeticError("Expected lagged signals and opening fills")
    daily_results = simulate(modeled_overnight, modeled_intraday, first_row, targets, rate)
    trials += 1
    periods = {"is": slice(None, is_end), "oos": slice(is_end + pd.Timedelta(days=1), None), "full": slice(None)}
    official = {period: metrics(daily_results.loc[span], risk_free_returns) for period, span in periods.items()}
    if any(official[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise ArithmeticError("Expected simulated fills in both periods")
    benchmark_results = {period: metrics(benchmark_daily.loc[span], risk_free_returns)
                         for period, span in periods.items()}
    for period, span in periods.items():
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK {benchmark} {period.upper()}: " + json.dumps(benchmark_results[period], allow_nan=False))
        print(f"TRACKING_ERROR {period.upper()}: {tracking_error(daily_results.loc[span]):.8f}")

    print(f"EXECUTION_CHECK: fill_lag={lag}, vix_lag={vix_lag}, min_cash={daily_results['cash'].min():.12f}")
    print("BACKTEST_STATUS: 已回测（待复核）")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": returns.index[is_stop - 1].date().isoformat(),
            "oos_start": returns.index[is_stop].date().isoformat(),
        },
        **official,
        "benchmark": benchmark_results["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()
    signal.alarm(0)

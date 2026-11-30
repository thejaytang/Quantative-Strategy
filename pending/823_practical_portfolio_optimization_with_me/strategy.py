"""Rolling ETF pre-screening and particle swarm optimization of the MAR ratio.

Paper: Practical Portfolio Optimization with Metaheuristics:Pre-assignment Constraint and Margin Trading
Hang Kin Poon (2025), CC BY 4.0, https://arxiv.org/abs/2503.15965
https://arxiv.org/pdf/2503.15965

Open-source research references (ideas only):
skfolio SelectKExtremes (BSD-3-Clause)
https://github.com/skfolio/skfolio/blob/main/src/skfolio/pre_selection/_select_k_extremes.py
https://skfolio.org/auto_examples/model_selection/plot_1_multiple_randomized_cv.html
https://pypi.org/project/skfolio/
PySwarms GlobalBestPSO (MIT)
https://github.com/ljvmiranda921/pyswarms/blob/master/pyswarms/single/global_best.py
https://pypi.org/project/pyswarms/
PyPortfolioOpt (MIT, reviewed for comparison)
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/FAQ.rst
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0)
https://github.com/ranaroussi/yfinance
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
CACHE_DIR = Path("data_cache")


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    open_gross: np.ndarray
    intraday_gross: np.ndarray
    close_gross: np.ndarray


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, first, last):
    """Return the raw yfinance daily table and its original fetch timestamp."""
    CACHE_DIR.mkdir(exist_ok=True)
    key = "|".join(["yahoo_daily_actions_v1", *symbols, first, last])
    path = CACHE_DIR / f"yahoo_{sha256(key.encode()).hexdigest()[:20]}.csv"
    marker = b"# fetched_at="
    if path.exists():
        payload = path.read_bytes()
    else:
        import yfinance as yf

        end = (pd.Timestamp(last) + pd.Timedelta(days=1)).date().isoformat()
        with TemporaryDirectory(dir=CACHE_DIR, prefix="yfinance_") as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            raw = yf.download(
                symbols, start=first, end=end, interval="1d", group_by="ticker",
                actions=True, auto_adjust=False, repair=False, keepna=True,
                ignore_tz=True, progress=False, threads=4, timeout=10,
            )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily observations.")
        for symbol in symbols:
            if (symbol, "Open") not in raw or not raw[symbol]["Open"].notna().any():
                raise RuntimeError(f"Yahoo Finance returned no opening prices for {symbol}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = marker + fetched_at.encode("ascii") + b"\n" + raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=CACHE_DIR, delete=False) as snapshot:
            snapshot.write(payload)
        Path(snapshot.name).replace(path)

    timestamp, separator, csv_bytes = payload.partition(b"\n")
    if not separator or not timestamp.startswith(marker):
        raise ValueError(f"Missing fetch timestamp in {path}.")
    fetched_at = timestamp[len(marker):].decode("ascii")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, symbols, benchmark):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance dates must be unique and ordered.")
    benchmark_open = raw[(benchmark, "Open")].notna()
    any_open = raw.xs("Open", axis=1, level=1).notna().any(axis=1)
    if (any_open & ~benchmark_open).any():
        raise ValueError("The benchmark is missing an opening price on an observed session.")
    dates = raw.index[benchmark_open]
    if len(dates) < 2:
        raise ValueError("The benchmark does not have enough daily observations.")

    def field(name):
        return raw.loc[dates, [(symbol, name) for symbol in symbols]].to_numpy(dtype=float)

    opens = field("Open")
    closes = field("Close")
    if not (np.isfinite(opens).all() and np.isfinite(closes).all()):
        raise ValueError("An instrument has a missing bar on the benchmark calendar.")
    if min(opens.min(), closes.min()) <= 0:
        raise ValueError("Opening and closing prices must be positive.")

    distributions = field("Dividends").copy()
    for column, symbol in enumerate(symbols):
        key = (symbol, "Capital Gains")
        if key in raw:
            distributions[:, column] += raw.loc[dates, key].fillna(0).to_numpy(dtype=float)
    if not np.isfinite(distributions).all() or np.any(distributions < 0):
        raise ValueError("Invalid cash distributions in Yahoo Finance data.")

    # Yahoo's unadjusted-for-distributions OHLC are already split-normalized.
    # A prior close position earns the ex-date cash distribution at the open.
    open_gross = np.ones_like(opens)
    open_gross[1:] = (opens[1:] + distributions[1:]) / closes[:-1]
    intraday_gross = closes / opens
    close_gross = open_gross * intraday_gross
    close_gross[0] = np.nan
    return Market(dates, open_gross, intraday_gross, close_gross)


def project_weights(particles, cap):
    """Project each row onto nonnegative, capped weights with a unit budget."""
    lower = particles.min(axis=1, keepdims=True) - cap
    upper = particles.max(axis=1, keepdims=True)
    for _ in range(35):
        midpoint = (lower + upper) / 2
        totals = np.clip(particles - midpoint, 0, cap).sum(axis=1, keepdims=True)
        lower = np.where(totals > 1.0, midpoint, lower)
        upper = np.where(totals > 1.0, upper, midpoint)
    return np.clip(particles - upper, 0, cap)


def optimize_mar(growth_paths, settings, rng):
    """Maximize trailing buy-and-hold CAGR over the peak-to-trough drawdown."""
    steps = len(growth_paths) - 1
    assets = growth_paths.shape[1]
    count = settings["swarm_size"]
    cap = settings["max_weight"]
    particles = rng.dirichlet(np.ones(assets), size=count)
    particles[0] = 1.0 / assets
    particles = project_weights(particles, cap)
    velocity = np.zeros_like(particles)
    best_particles = particles.copy()
    best_scores = np.full(count, -np.inf)

    for iteration in range(settings["swarm_evaluations"]):
        # Any residual weight after projecting is rounding-level idle cash.
        paths = growth_paths @ particles.T + (1.0 - particles.sum(axis=1))
        peak = np.maximum.accumulate(paths, axis=0)
        drawdown = (1.0 - paths / peak).max(axis=0)
        cagr = paths[-1] ** (SESSIONS_PER_YEAR / steps) - 1.0
        scores = cagr / np.maximum(drawdown, settings["drawdown_floor"])
        improved = scores > best_scores
        best_particles[improved] = particles[improved]
        best_scores[improved] = scores[improved]
        leader = best_particles[best_scores.argmax()]
        if iteration + 1 == settings["swarm_evaluations"]:
            break

        velocity = (
            settings["inertia"] * velocity
            + settings["cognitive"] * rng.random(particles.shape) * (best_particles - particles)
            + settings["social"] * rng.random(particles.shape) * (leader - particles)
        )
        next_particles = project_weights(particles + velocity, cap)
        velocity = next_particles - particles
        particles = next_particles
    return leader


def select_weights(history, asset_count, reference_column, settings, rng):
    excess = history[:, :asset_count] - history[:, [reference_column]]
    risk = excess.std(axis=0, ddof=1)
    sharpe = np.divide(
        excess.mean(axis=0), risk,
        out=np.full(asset_count, -np.inf), where=risk > 0,
    )
    size = settings["shortlist_size"]
    if np.count_nonzero(np.isfinite(sharpe)) < size:
        raise ValueError("Too few funds have a finite trailing excess Sharpe ratio.")
    selected = np.argsort(-sharpe, kind="stable")[:size]
    growth_paths = np.vstack([np.ones(size), np.cumprod(history[:, selected], axis=0)])
    weights = np.zeros(asset_count)
    weights[selected] = optimize_mar(growth_paths, settings, rng)
    return weights


def rebalance(open_values, cash, weights, friction):
    """Size buys and sells from open values and fund them after both frictions."""
    available = cash + open_values.sum()
    lower = 0.0
    upper = available
    # The affordable post-cost value solves value + friction * traded = available.
    for _ in range(48):
        value = (lower + upper) / 2
        traded = np.abs(weights * value - open_values).sum()
        if value + friction * traded <= available:
            lower = value
        else:
            upper = value
    positions = weights * lower
    changes = np.abs(positions - open_values)
    turnover = changes.sum() / available
    trades = int(np.count_nonzero(changes > available * 1e-10))
    cash = available - lower * weights.sum() - friction * changes.sum()
    if cash < -available * 1e-12:
        raise ArithmeticError("Opening rebalance exceeded available cash.")
    return positions, max(cash, 0.0), turnover, trades


def simulate(market, first, asset_count, reference_column, settings, execution, benchmark_column=None):
    """Use one continuous path. Rows before first are exclusively for warm-up."""
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    is_benchmark = benchmark_column is not None
    columns = [benchmark_column] if is_benchmark else slice(0, asset_count)
    rng = np.random.default_rng(settings["random_seed"])
    months = market.dates.to_period("M")
    positions = np.zeros(1 if is_benchmark else asset_count)
    cash = previous_value = 1.0
    rows = []
    for row in range(first, len(market.dates)):
        positions *= market.open_gross[row, columns]
        turnover, trades = 0.0, 0
        should_rebalance = row == first or (not is_benchmark and months[row] != months[row - 1])
        if should_rebalance:
            if is_benchmark:
                weights = np.ones(1)
            else:
                signal_row = row - execution["signal_lag_sessions"]
                history_end = signal_row + 1
                history_start = history_end - settings["lookback_sessions"]
                if history_start < 1:
                    raise ValueError("Insufficient observations before the first signal.")
                history = market.close_gross[history_start:history_end]
                weights = select_weights(history, asset_count, reference_column, settings, rng)
            positions, cash, turnover, trades = rebalance(positions, cash, weights, friction)

        positions *= market.intraday_gross[row, columns]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value

    return pd.DataFrame(rows, index=market.dates[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference):
    returns = daily_results["return"].to_numpy()
    excess = returns - reference.loc[daily_results.index].to_numpy()
    curve = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualize = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(curve[-1] ** (1 / years) - 1.0),
        "ann_vol": float(volatility * annualize),
        "sharpe": float(annualize * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualize * excess.mean() / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(curve / np.maximum.accumulate(curve) - 1.0)),
        "total_return": float(curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def load_config():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = config["dates"]
    universe = config["universe"]
    symbols = [*universe, config["benchmark"], config["cash_reference"]]
    if not universe or len(symbols) != len(set(symbols)):
        raise ValueError("Specify distinct portfolio, benchmark and cash-reference symbols.")
    if not dates["data_start"] < dates["backtest_start"] < dates["is_end"] < dates["backtest_end"]:
        raise ValueError("Specify increasing warm-up, backtest and split dates.")
    settings = config["model"]
    checks = config["robustness"]
    lag = config["execution"]["signal_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("Signal lag must be at least one session.")
    for window in [settings["lookback_sessions"], *checks["lookback_sessions"]]:
        if window < 2:
            raise ValueError("Each lookback needs at least two return observations.")
    for size in [settings["shortlist_size"], *checks["shortlist_size"]]:
        if not 1 <= size <= len(universe) or size * settings["max_weight"] < 1.0:
            raise ValueError("A shortlist must allow an invested portfolio within the weight cap.")
    if not 0 < settings["max_weight"] <= 1 or settings["drawdown_floor"] <= 0:
        raise ValueError("Weight cap and drawdown floor must be positive.")
    if settings["swarm_size"] < 2 or settings["swarm_evaluations"] < 1:
        raise ValueError("The swarm needs at least two particles and one evaluation.")
    for terms in (config["execution"], checks["higher_friction"]):
        cost, slippage = terms["cost_bps"], terms["slippage_bps"]
        if min(cost, slippage) < 0 or cost + slippage >= 10_000:
            raise ValueError("Each friction must be nonnegative and the combined rate below 100%.")
    return config, symbols


def cash_reference(market, first, column):
    reference = market.close_gross[first:, column].copy() - 1.0
    reference[0] = market.intraday_gross[first, column] - 1.0
    return pd.Series(reference, index=market.dates[first:])


def main():
    config, symbols = load_config()
    dates = config["dates"]
    settings = config["model"]
    execution = config["execution"]
    checks = config["robustness"]
    benchmark = config["benchmark"]
    asset_count = len(config["universe"])
    benchmark_column = asset_count
    reference_column = asset_count + 1
    raw, fetched_at = fetch_raw_prices(symbols, dates["data_start"], dates["backtest_end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(
        "PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust=False; split-normalized "
        "OHLC with cash distributions reinvested at the ex-date open.",
        flush=True,
    )

    # Alternative configurations receive no rows after the IS cutoff.
    is_market = prepare_market(raw.loc[:dates["is_end"]], symbols, benchmark)
    first = is_market.dates.searchsorted(dates["backtest_start"])
    if not 0 < first < len(is_market.dates) - 1:
        raise ValueError("Insufficient warm-up or in-sample observations.")
    is_reference = cash_reference(is_market, first, reference_column)
    print("ROBUSTNESS (IS ONLY)", flush=True)
    trials = 0
    for parameter in ("lookback_sessions", "shortlist_size"):
        for value in checks[parameter]:
            variant = {**settings, parameter: value}
            daily = simulate(is_market, first, asset_count, reference_column, variant, execution)
            print(f"  {parameter}={value}: {json.dumps(metrics(daily, is_reference), allow_nan=False)}", flush=True)
            trials += 1
    higher_friction = {**execution, **checks["higher_friction"]}
    daily = simulate(is_market, first, asset_count, reference_column, settings, higher_friction)
    print(f"  higher_cost_and_slippage: {json.dumps(metrics(daily, is_reference), allow_nan=False)}", flush=True)
    trials += 1

    market = prepare_market(raw.loc[:dates["backtest_end"]], symbols, benchmark)
    last_requested = pd.Timestamp(dates["backtest_end"])
    if not 0 <= (last_requested - market.dates[-1]).days <= 7:
        raise ValueError("Yahoo Finance history ends before the configured evaluation period.")
    if is_market.dates[-1] != market.dates[market.dates.searchsorted(dates["is_end"], side="right") - 1]:
        raise ValueError("Inconsistent IS and full calendars.")
    reference = cash_reference(market, first, reference_column)
    official = simulate(market, first, asset_count, reference_column, settings, execution)
    trials += 1
    benchmark_daily = simulate(
        market, first, asset_count, reference_column, settings, execution, benchmark_column,
    )
    if len(official.loc[official.index > dates["is_end"]]) < 2:
        raise ValueError("Insufficient out-of-sample sessions.")
    if not official["n_trades"].any():
        raise RuntimeError("The official backtest has no simulated trades.")

    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": official.index[0].date().isoformat(),
            "end": official.index[-1].date().isoformat(),
        },
    }
    periods = {
        "is": official.index[official.index <= dates["is_end"]],
        "oos": official.index[official.index > dates["is_end"]],
        "full": official.index,
    }
    benchmark_metrics = {}
    print("ROBUSTNESS_BASELINE_IS: " + json.dumps(metrics(official.loc[periods["is"]], reference), allow_nan=False))
    for label, period in periods.items():
        output[label] = metrics(official.loc[period], reference)
        benchmark_metrics[label] = metrics(benchmark_daily.loc[period], reference)
        print(f"{label.upper()}: {json.dumps(output[label], allow_nan=False)}")
        print(f"BENCHMARK_{label.upper()} ({benchmark}): {json.dumps(benchmark_metrics[label], allow_nan=False)}")
    output["benchmark"] = benchmark_metrics["full"]
    print(
        "LOOK_AHEAD_CHECK: lagged close-return fit, ex-date distributions, "
        "open-only fill sizing, split-normalized price ratios, IS-only variants."
    )
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测")
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

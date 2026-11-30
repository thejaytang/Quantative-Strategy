"""Weekly cross-asset allocation with a truncated quadratic objective and target feedback.

Paper: Dynamically optimal portfolios for monotone mean--variance preferences,
Aleš Černý, Johannes Ruf, Martin Schweizer (2025).
https://arxiv.org/abs/2503.08272
https://arxiv.org/html/2503.08272v1 (arXiv perpetual non-exclusive license).

Research references, read for mathematical ideas only:
PyPortfolioOpt EfficientSemivariance (MIT), https://pypi.org/project/pyportfolioopt/
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_semivariance.py
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE
Riskfolio-Lib Portfolio SLPM (BSD-3-Clause), https://pypi.org/project/riskfolio-lib/
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt

Data source: Yahoo Finance via yfinance (Apache-2.0), daily ETF quotes and distributions.
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from datetime import UTC, datetime
from pathlib import Path
import json
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (auto_adjust=False); forward total returns "
    "with distributions reinvested at the ex-date open"
)


# --- DATA FETCH (network) ---
def download_yahoo_tables(tickers, start, end_exclusive, cache_dir):
    import yfinance as yf

    tables = {}
    # Keep the library's transient timezone and anonymous cookie files in this cache.
    with TemporaryDirectory(dir=cache_dir) as library_cache:
        yf.set_tz_cache_location(library_cache)
        for ticker in tickers:
            raw = yf.Ticker(ticker).history(
                start=start,
                end=end_exclusive,
                interval="1d",
                auto_adjust=False,
                actions=True,
                repair=False,
                keepna=True,
                timeout=12,
            )
            if raw.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {ticker}.")
            fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
            # yfinance supplies a DataFrame. Serialize the full, unmodified table as CSV.
            tables[ticker] = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode("utf-8")
    return tables


def load_raw_tables(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    start_text = start.date().isoformat()
    end_text = (end + pd.Timedelta(days=1)).date().isoformat()
    paths = {
        ticker: cache_dir / f"yahoo_{ticker}_{start_text}_{end_text}_daily_actions.csv"
        for ticker in tickers
    }
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        for ticker, raw in download_yahoo_tables(missing, start_text, end_text, cache_dir).items():
            with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
                temp_path = Path(temporary.name)
                temporary.write(raw)
            try:
                temp_path.replace(paths[ticker])
            finally:
                temp_path.unlink(missing_ok=True)

    tables = {}
    fetch_times = []
    for ticker, path in paths.items():
        with path.open("rb") as snapshot:
            header = snapshot.readline()
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path.name}.")
            fetch_times.append(datetime.fromisoformat(header.decode().strip().split("=", 1)[1]))
            tables[ticker] = pd.read_csv(snapshot, index_col=0)
    return tables, max(fetch_times).isoformat(timespec="seconds")


# --- END DATA FETCH ---


def market_returns(raw_tables, start, end):
    """Return overnight and intraday gross factors using actions effective that day."""
    opens, closes, distributions = {}, {}, {}
    sessions = None
    for ticker, raw in raw_tables.items():
        dates = pd.to_datetime(raw.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Duplicate or unordered sessions for {ticker}.")
        if sessions is None:
            sessions = dates
        if not dates.equals(sessions):
            raise ValueError(f"Daily sessions for {ticker} differ from the common calendar.")
        if not {"Open", "Close", "Dividends", "Stock Splits"}.issubset(raw.columns):
            raise ValueError(f"Missing Yahoo Finance price or action fields for {ticker}.")
        opens[ticker] = raw["Open"].to_numpy(dtype=float)
        closes[ticker] = raw["Close"].to_numpy(dtype=float)
        distributions[ticker] = raw["Dividends"].to_numpy(dtype=float, copy=True)
        if "Capital Gains" in raw:
            distributions[ticker] += raw["Capital Gains"].to_numpy(dtype=float)

    market_open = pd.DataFrame(opens, index=sessions)
    market_close = pd.DataFrame(closes, index=sessions)
    cash_distributions = pd.DataFrame(distributions, index=sessions)
    if not (start <= sessions[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= sessions[-1] <= end):
        raise ValueError("Yahoo Finance data did not cover the requested interval.")
    for quotes in (market_open, market_close, market_open + cash_distributions):
        if not np.isfinite(quotes.to_numpy()).all() or (quotes <= 0).any().any():
            raise ValueError("Missing or nonpositive price or gross distribution factor.")
    return (market_open + cash_distributions) / market_close.shift(1), market_close / market_open


def local_exposure(scenarios, exposure_limit, truncated):
    """Return risky exposure per unit of target gap and whether clipping was active."""
    # Optimize fractions of the exposure limit, so the feasible set is a unit simplex with cash.
    scaled = scenarios * exposure_limit
    ones = np.ones(scaled.shape[1])

    def loss(fractions):
        gap = 1.0 - scaled @ fractions
        if truncated:
            gap = np.maximum(gap, 0.0)
        return 0.5 * np.mean(gap ** 2), -(gap @ scaled) / len(scaled)

    solution = minimize(
        loss,
        np.zeros_like(ones),
        jac=True,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * len(ones),
        constraints=({"type": "ineq", "fun": lambda w: 1.0 - w.sum(), "jac": lambda w: -ones},),
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not solution.success or not np.isfinite(solution.x).all() or solution.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Local utility optimization failed: {solution.message}")
    fractions = np.maximum(solution.x, 0.0)
    exposure = fractions * (exposure_limit / max(1.0, fractions.sum()))
    return exposure, bool(np.any(scenarios @ exposure > 1.0)) if truncated else False


def weekly_signals(overnight, intraday, start_row, config, truncated):
    horizon = config["scenario_horizon_sessions"]
    lookback = config["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    log_gross = np.log(overnight * intraday)
    scenarios = np.expm1(log_gross.rolling(horizon).sum()).to_numpy()
    weeks = overnight.index.to_period("W-SUN")
    signals = {}
    clipped = 0
    for fill_row in range(start_row, len(weeks)):
        if weeks[fill_row] == weeks[fill_row - 1]:
            continue
        signal_row = fill_row - lag
        first_scenario = signal_row - lookback + 1
        if first_scenario < horizon:
            raise ValueError("Insufficient warm-up history for the first weekly signal.")
        trailing = scenarios[first_scenario:signal_row + 1]
        exposure, active = local_exposure(trailing, config["local_exposure_limit"], truncated)
        signals[fill_row] = (signal_row, exposure)
        clipped += active
    if start_row not in signals:
        raise ValueError("Scoring must start on the first session of a week.")
    return signals, clipped


def rebalance(open_positions, cash, weights, friction):
    """Size from opening marks and fund sells, buys and friction from current capital."""
    open_value = cash + open_positions.sum()

    def funding_gap(value_after):
        traded = np.abs(weights * value_after - open_positions).sum()
        return value_after + friction * traded - open_value

    value_after = brentq(funding_gap, 0.0, open_value, xtol=1e-15)
    next_positions = value_after * weights
    traded = np.abs(next_positions - open_positions)
    cash_after = open_value - next_positions.sum() - friction * traded.sum()
    if cash_after < -1e-12 * open_value:
        raise RuntimeError("Execution exceeded available cash.")
    trade_count = int(np.count_nonzero(traded > open_value * 1e-8))
    return next_positions, max(0.0, cash_after), traded.sum() / open_value, trade_count


def simulate(overnight, intraday, start_row, config, *, signals=None, constant_gap=False):
    opening_factors = overnight.to_numpy()
    intraday_factors = intraday.to_numpy()
    positions = np.zeros(len(overnight.columns))
    cash = 1.0
    close_values = np.ones(len(overnight))
    previous_quarter = None
    locked = False
    goal = 0.0
    goal_hits = 0
    records = []
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    cushion = config["quarter_target_gain"]
    for row in range(start_row, len(overnight)):
        turnover, n_trades = 0.0, 0
        positions = positions * opening_factors[row]
        if signals is None:
            if row == start_row:
                weights = (overnight.columns == config["benchmark"]).astype(float)
                positions, cash, turnover, n_trades = rebalance(positions, cash, weights, friction)
        elif row in signals:
            signal_row, exposure = signals[row]
            quarter = overnight.index[row].to_period("Q")
            signal_value = close_values[signal_row]
            if quarter != previous_quarter:
                goal = signal_value * (1.0 + cushion)
                previous_quarter = quarter
                locked = False
            gap = cushion if constant_gap else goal / signal_value - 1.0
            if gap <= 0.0 and not locked:
                locked = True
                goal_hits += 1
            weights = exposure * (0.0 if locked else gap)
            weights /= max(1.0, weights.sum())
            positions, cash, turnover, n_trades = rebalance(positions, cash, weights, friction)
        positions = positions * intraday_factors[row]
        close_values[row] = cash + positions.sum()
        records.append((close_values[row] / close_values[row - 1] - 1.0, turnover, n_trades))
    daily_results = pd.DataFrame(records, index=overnight.index[start_row:], columns=["return", "turnover", "n_trades"])
    return daily_results, goal_hits


def metrics(daily_results, bills):
    returns = daily_results["return"]
    excess = returns - bills.reindex(returns.index)
    growth = (1.0 + returns).cumprod()
    sample_years = len(returns) / SESSIONS_PER_YEAR
    root_year = np.sqrt(SESSIONS_PER_YEAR)

    def sharpe(series):
        risk = series.std(ddof=1)
        return float(root_year * series.mean() / risk) if risk > 0.0 else None

    return {
        "cagr": float(growth.iloc[-1] ** (1.0 / sample_years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * root_year),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / sample_years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bills, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], bills),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], bills),
        "full": metrics(daily_results, bills),
    }


def run_robustness(is_opening, is_intraday, start_row, is_bills, config):
    settings = config["robustness"]
    multiplier = settings["friction_multiplier"]
    cases = [
        (f"{key}={value}", {key: value}, True, False)
        for key in ("lookback_sessions", "quarter_target_gain") for value in settings[key]
    ]
    cases += [
        ("higher_friction", {"cost_bps": config["cost_bps"] * multiplier,
                             "slippage_bps": config["slippage_bps"] * multiplier}, True, False),
        ("untruncated_utility", {}, False, False),
        ("constant_gap", {}, True, True),
    ]
    print("ROBUSTNESS (IS only)")
    for label, overrides, truncated, constant_gap in cases:
        variant = {**config, **overrides}
        signals, _ = weekly_signals(is_opening, is_intraday, start_row, variant, truncated)
        daily_results, _ = simulate(
            is_opening, is_intraday, start_row, variant, signals=signals, constant_gap=constant_gap
        )
        print(f"{label}: {json.dumps(metrics(daily_results, is_bills), allow_nan=False)}")
    return len(cases)


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = (pd.Timestamp(config[field]) for field in ("data_start", "start", "is_end", "end"))
    risky = config["universe"]
    risk_free = config["risk_free"]
    tickers = [*risky, risk_free]
    if not data_start < start < is_end < end:
        raise ValueError("Require data_start < start < is_end < end.")
    if (len(set(tickers)) != len(tickers) or config["benchmark"] not in risky or risk_free != "BIL"
            or any(not ticker.isalpha() or not ticker.isupper() for ticker in tickers)):
        raise ValueError("Use distinct ETF symbols, including a risky benchmark and BIL for excess returns.")
    if any(type(config[key]) is not int or config[key] < 1
           for key in ("signal_lag_sessions", "lookback_sessions", "scenario_horizon_sessions")):
        raise ValueError("Signal lag, lookback, and scenario horizon must be positive integers.")
    if not (0 < config["quarter_target_gain"] < 1 and config["local_exposure_limit"] > 0):
        raise ValueError("Invalid local exposure limit or quarter target gain.")
    friction_bps = config["cost_bps"] + config["slippage_bps"]
    multiplier = config["robustness"]["friction_multiplier"]
    if min(config["cost_bps"], config["slippage_bps"]) < 0 or not (1 < multiplier and friction_bps * multiplier < 10_000):
        raise ValueError("Invalid commission or slippage.")

    raw_tables, fetched_at = load_raw_tables(tickers, data_start, end)
    overnight, intraday = market_returns(raw_tables, data_start, end)
    start_row = overnight.index.searchsorted(start)
    is_rows = overnight.index.searchsorted(is_end, side="right")
    if start_row < 1 or is_rows - start_row < 2 or len(overnight) - is_rows < 2:
        raise ValueError("Scoring requires warm-up and at least two sessions per period.")
    bills = (overnight[risk_free] * intraday[risk_free] - 1.0).iloc[start_row:].copy()
    bills.iloc[0] = intraday[risk_free].iloc[start_row] - 1.0
    opening = overnight[risky]
    intraday = intraday[risky]
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    is_opening, is_intraday = opening.loc[:is_end], intraday.loc[:is_end]
    is_signals, is_clipped = weekly_signals(is_opening, is_intraday, start_row, config, True)
    is_daily, _ = simulate(is_opening, is_intraday, start_row, config, signals=is_signals)
    trial_count = 1 + run_robustness(is_opening, is_intraday, start_row, bills.loc[:is_end], config)

    signals, clipped = weekly_signals(opening, intraday, start_row, config, True)
    daily_results, goal_hits = simulate(opening, intraday, start_row, config, signals=signals)
    pd.testing.assert_frame_equal(is_daily, daily_results.loc[:is_end], check_exact=True)
    print("LOOK_AHEAD_CHECK: IS prefix matches; windows end at lagged closes; ex-date actions; open-only sizing")
    print(f"TRUNCATION_ACTIVE_SIGNALS: IS {is_clipped}/{len(is_signals)}, FULL {clipped}/{len(signals)}")
    print(f"QUARTERS_WITH_TARGET_HIT: {goal_hits}")

    benchmark_daily, _ = simulate(opening, intraday, start_row, config)
    official = period_metrics(daily_results, bills, is_end)
    benchmark = period_metrics(benchmark_daily, bills, is_end)
    if any(official[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise RuntimeError("The official path must contain trades in both scored periods.")
    for period, values in official.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
        },
        **official,
        "benchmark": {"ticker": config["benchmark"], **benchmark},
    }
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import requests
import yaml
import yfinance as yf
from pandas.tseries.holiday import USFederalHolidayCalendar


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True total-return adjusted close"
SESSIONS_PER_YEAR = 252
PARAM_COMBOS_TRIED = 1


def cached_frame(source, key, fetch):
    fingerprint = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]
    path = CACHE / f"{source}_{fingerprint}.csv"
    if path.exists():
        with path.open() as snapshot:
            fetched_at = datetime.fromisoformat(snapshot.readline().strip())
            frame = pd.read_csv(snapshot, index_col=0, parse_dates=True)
        return frame, fetched_at

    frame = fetch()
    fetched_at = datetime.now(timezone.utc)
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as snapshot:
        temporary_path = Path(snapshot.name)
        try:
            snapshot.write(f"{fetched_at.isoformat()}\n")
            frame.to_csv(snapshot)
            snapshot.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return frame, fetched_at


def download_prices(tickers, start, end):
    with TemporaryDirectory(dir=CACHE) as temporary_cache:
        yf.set_tz_cache_location(temporary_cache)
        raw = yf.download(
            tickers, start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(), auto_adjust=True,
            progress=False, timeout=20,
        )
    if raw.empty or "Close" not in raw.columns.get_level_values(0):
        raise RuntimeError("Yahoo Finance returned no adjusted closes")
    prices = raw["Close"].reindex(columns=tickers).sort_index()
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    complete = prices.notna().all(axis=1)
    if not complete.any():
        raise RuntimeError("Yahoo Finance has no session with all requested tickers")
    prices = prices.loc[complete[complete].index[0]:]
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise RuntimeError("Yahoo Finance has missing or invalid closes after common inception")
    if not prices.index.is_unique or prices.index[-1] < end - pd.Timedelta(days=4):
        raise RuntimeError("Yahoo Finance returned duplicate dates or incomplete end coverage")
    return prices


def download_yields(series, start, end):
    response = requests.get(
        FRED_URL,
        params={"id": ",".join(series), "cosd": str(start.date()), "coed": str(end.date())},
        timeout=35,
    )
    response.raise_for_status()
    rates = pd.read_csv(io.StringIO(response.text), index_col=0, parse_dates=True)
    rates = rates.loc[:, series].sort_index().loc[start:end].apply(pd.to_numeric, errors="coerce")
    rates = rates.dropna()
    if rates.empty or not rates.index.is_unique or rates.index[-1] < end - pd.Timedelta(days=10):
        raise RuntimeError("FRED returned no complete yield curves near the requested end date")
    return rates / 100.0


def lagged_yields(yields, dates, release_lag):
    holidays = USFederalHolidayCalendar().holidays(
        start=yields.index[0], end=yields.index[-1] + pd.offsets.MonthEnd(2)
    )
    release_dates = np.busday_offset(
        yields.index.values.astype("datetime64[D]"), release_lag,
        roll="forward", holidays=holidays.values.astype("datetime64[D]"),
    )
    releases = yields.set_axis(pd.DatetimeIndex(release_dates).astype(dates.dtype))
    # H.15 is posted after the regular close. A release enters on a later date.
    return pd.merge_asof(
        pd.DataFrame(index=dates), releases, left_index=True, right_index=True,
        allow_exact_matches=False, tolerance=pd.Timedelta(days=14),
    )


def nelson_siegel_loadings(maturities, decay):
    scaled = maturities * decay
    slope = -np.expm1(-scaled) / scaled
    return np.column_stack((np.ones_like(scaled), slope, slope - np.exp(-scaled)))


def fit_factor_dynamics(factors):
    """Estimate an intercept, persistence and innovation scale per monthly factor."""
    previous, following = factors[:-1], factors[1:]
    centered = previous - previous.mean(axis=0)
    persistence = (centered * following).sum(axis=0) / (centered**2).sum(axis=0)
    intercept = following.mean(axis=0) - persistence * previous.mean(axis=0)
    innovations = following - intercept - persistence * previous
    return intercept, persistence, innovations.std(axis=0, ddof=2)


def grid_states(simulated_yields, origin, width, max_states):
    bins = np.rint((simulated_yields - origin) / width).astype(int)
    unique, inverse, counts = np.unique(bins, axis=0, return_inverse=True, return_counts=True)
    if len(unique) <= max_states:
        return origin + unique * width, inverse

    kept = np.argsort(-counts, kind="stable")[:max_states]
    retained = unique[kept]
    nearest = ((unique[:, None] - retained[None, :]) ** 2).sum(axis=2).argmin(axis=1)
    return origin + retained * width, nearest[inverse]


def transition_matrix(previous, following, rows, columns, max_successors):
    counts = np.bincount(previous * columns + following, minlength=rows * columns)
    counts = counts.reshape(rows, columns)
    order = np.argsort(-counts, axis=1, kind="stable")[:, :max_successors]
    retained = np.zeros_like(counts)
    np.put_along_axis(retained, order, np.take_along_axis(counts, order, axis=1), axis=1)
    return retained / retained.sum(axis=1, keepdims=True)


class BondPolicy:
    def __init__(self, config, maturities, dynamics, friction):
        self.actions = np.array(config["allocations"], dtype=float)
        self.intercept, self.persistence, volatility = dynamics
        self.friction = friction
        self.width = config["yield_grid_bps"] / 10_000
        self.max_states = config["max_states"]
        self.max_successors = config["max_successors"]
        horizon = config["horizon_months"]
        self.maturities = maturities[None, :] - np.arange(horizon + 1)[:, None] / 12
        self.loadings = [nelson_siegel_loadings(row, config["decay_per_year"])
                         for row in self.maturities]
        rng = np.random.default_rng(config["random_seed"])
        self.shocks = rng.standard_normal((horizon, config["simulation_paths"], 3)) * volatility

    def scenario_chain(self, current_factors):
        factors = current_factors
        origin = factors @ self.loadings[0].T
        previous = np.zeros(self.shocks.shape[1], dtype=int)
        log_prices = -(origin * self.maturities[0])[None, :]
        probabilities, gross_moves = [], []
        for step, shocks in enumerate(self.shocks, start=1):
            factors = self.intercept + self.persistence * factors + shocks
            grid, following = grid_states(factors @ self.loadings[step].T, origin,
                                          self.width, self.max_states)
            next_log_prices = -grid * self.maturities[step]
            probabilities.append(transition_matrix(previous, following, len(log_prices),
                                                   len(grid), self.max_successors))
            gross_moves.append(np.exp(next_log_prices[None, :, :] - log_prices[:, None, :]))
            log_prices, previous = next_log_prices, following
        return probabilities, gross_moves

    def target(self, current_factors, current_weights):
        probabilities, gross_moves = self.scenario_chain(current_factors)
        continuation = 1.0
        for step in range(len(gross_moves) - 1, -1, -1):
            growth = gross_moves[step] @ self.actions.T
            expected = (probabilities[step][:, :, None] * growth * continuation).sum(axis=1)
            if step == 0:
                # Current weights are observable at signal close. Fill-day drift is charged later.
                turnover = np.abs(self.actions - current_weights).sum(axis=1)
                return self.actions[np.argmax(expected[0] * (1 - self.friction * turnover))]

            # The state includes the old allocation and its drift on the last yield move.
            drifted = gross_moves[step - 1][:, :, None, :] * self.actions[None, None, :, :]
            drifted /= drifted.sum(axis=-1, keepdims=True)
            turnover = np.abs(drifted[:, :, :, None, :] - self.actions).sum(axis=-1)
            continuation = ((1 - self.friction * turnover) * expected[None, :, None, :]).max(axis=-1)


def simulate(gross_moves, signal_factors, execution_lag, policy, friction):
    dates = gross_moves.index
    signal_rows = dates.get_indexer(signal_factors.index)
    eligible = signal_rows + execution_lag < len(dates)
    if not eligible.any():
        raise ValueError("No monthly signal can be filled in the configured evaluation window")
    signals = dict(zip(signal_rows[eligible], signal_factors.to_numpy()[eligible]))
    first_fill = min(signals) + execution_lag
    asset_count = gross_moves.shape[1]
    weights = np.zeros((2, asset_count))
    results = np.zeros((len(dates), 2, 3))
    pending = {}
    for row, asset_growth in enumerate(gross_moves.to_numpy()):
        growth = 1 + weights @ (asset_growth - 1)
        weights *= asset_growth / growth[:, None]

        if row in pending:
            target = pending.pop(row)
            changes = np.abs(target - weights[0])
            results[row, 0, 1:] = changes.sum(), np.count_nonzero(changes > 1e-12)
            weights[0] = target
        if row == first_fill:
            results[row, 1, 1:] = 1.0, asset_count
            weights[1] = 1 / asset_count

        results[row, :, 0] = growth * (1 - friction * results[row, :, 1]) - 1
        if row in signals:
            pending[row + execution_lag] = policy.target(signals[row], weights[0])

    return tuple(pd.DataFrame(results[first_fill:, column], index=dates[first_fill:],
                              columns=["return", "turnover", "n_trades"])
                 for column in range(2))


def period_metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two daily observations")
    excess = returns - risk_free_returns.loc[returns.index]
    cumulative = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    standard_deviation = returns.std()
    excess_deviation = excess.std()
    return {
        "cagr": cumulative[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1,
        "ann_vol": standard_deviation * annualization,
        "sharpe": returns.mean() / standard_deviation * annualization if standard_deviation else None,
        "sharpe_excess": excess.mean() / excess_deviation * annualization if excess_deviation else None,
        "max_drawdown": (cumulative / np.maximum.accumulate(cumulative) - 1).min(),
        "total_return": cumulative[-1] - 1,
        "turnover": daily_results["turnover"].sum(),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open() as stream:
        config = yaml.safe_load(stream)
    history_start, backtest_start, is_end, backtest_end = (
        pd.Timestamp(config[key]) for key in ("history_start", "backtest_start", "is_end", "backtest_end")
    )
    if not history_start < backtest_start <= is_end < backtest_end:
        raise ValueError("Invalid calibration and evaluation dates")
    execution_lag = config["execution_lag_sessions"]
    release_lag = config["fred_release_lag_business_days"]
    if any(not isinstance(lag, int) or lag < 1 for lag in (execution_lag, release_lag)):
        raise ValueError("Both execution and publication lags must be positive integers")

    universe = list(config["universe"])
    risk_free_ticker = config["risk_free_ticker"]
    tickers = list(dict.fromkeys([*universe, risk_free_ticker]))
    series = list(config["fred_maturities_years"])
    model = config["model"]
    maturities = np.array(list(config["universe"].values()))
    allocations = np.asarray(model["allocations"])
    if (allocations.ndim != 2 or not len(allocations) or allocations.shape[1] != len(universe)
            or (allocations < 0).any()
            or not np.allclose(allocations.sum(axis=1), 1)):
        raise ValueError("Allocations must be long-only, total one and follow universe order")
    if not 0 < model["horizon_months"] / 12 < min(maturities):
        raise ValueError("Proxy bonds must stay outstanding through a positive model horizon")
    fee, slippage = config["cost_bps"] / 10_000, config["slippage_bps"] / 10_000
    if min(fee, slippage) < 0 or not 0 <= fee + slippage < 0.5:
        raise ValueError("Invalid fees or slippage")
    friction = fee + slippage

    CACHE.mkdir(exist_ok=True)
    end_key = str(backtest_end.date())
    fred_start = history_start - pd.Timedelta(days=14)
    prices, price_time = cached_frame("yahoo", [tickers, str(history_start.date()), end_key, PRICE_ADJUSTMENT],
                                      lambda: download_prices(tickers, history_start, backtest_end))
    yields, yield_time = cached_frame("fred", [series, str(fred_start.date()), end_key],
                                     lambda: download_yields(series, fred_start, backtest_end))

    sessions = prices.index[~prices.index.to_period("M").duplicated()]
    monthly_yields = lagged_yields(yields, sessions, release_lag)
    if monthly_yields.isna().any().any():
        raise RuntimeError("A monthly signal has no recent released FRED yield curve")
    loadings = nelson_siegel_loadings(np.array(list(config["fred_maturities_years"].values())),
                                        model["decay_per_year"])
    factors = pd.DataFrame(monthly_yields.to_numpy() @ np.linalg.pinv(loadings).T, index=sessions)
    calibration = factors.loc[factors.index < backtest_start]
    if len(calibration) < 24:
        raise ValueError("Use at least 24 monthly observations before the evaluation start")
    dynamics = fit_factor_dynamics(calibration.to_numpy())
    policy = BondPolicy(model, maturities, dynamics, friction)

    gross_moves = prices.div(prices.shift())[universe].loc[backtest_start:backtest_end]
    signal_factors = factors.loc[backtest_start:backtest_end]
    daily_results, benchmark = simulate(gross_moves, signal_factors, execution_lag, policy, friction)
    risk_free_returns = prices[risk_free_ticker].pct_change()
    periods = {"is": slice(None, is_end), "oos": daily_results.index > is_end, "full": slice(None)}
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
    }
    print(f"PARAM_COMBOS_TRIED: {PARAM_COMBOS_TRIED}")
    print(f"DATA_FETCHED_AT: {min(price_time, yield_time).isoformat()}")
    print(f"Source timestamps: Yahoo Finance {price_time.isoformat()}, FRED {yield_time.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"Benchmark: equal-weight buy-and-hold {', '.join(universe)}. Excess Sharpe vs {risk_free_ticker}.")
    benchmark_by_period = {}
    for name, period in periods.items():
        result[name] = period_metrics(daily_results.loc[period], risk_free_returns)
        benchmark_by_period[name] = period_metrics(benchmark.loc[period], risk_free_returns)
        print(f"{name.upper()} strategy {json.dumps(result[name], allow_nan=False)}")
        print(f"{name.upper()} benchmark {json.dumps(benchmark_by_period[name], allow_nan=False)}")
    result["benchmark"] = benchmark_by_period["full"]
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

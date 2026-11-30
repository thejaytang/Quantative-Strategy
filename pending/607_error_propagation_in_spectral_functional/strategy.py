"""Rolling spectral stress signals and next-open sector ETF allocation.

Paper and overlapping-window bootstrap: https://arxiv.org/abs/2607.06373
FRDS absorption ratio (MIT, methodological reference):
https://github.com/mgao6767/frds/blob/main/src/frds/measures/_absorption_ratio.py
https://pypi.org/project/frds/2.0.1/
RegimeLab trailing absorption features and open-price sizing notes (MIT, references):
https://github.com/AlgorithmicMind/regimelab/blob/main/src/regimelab/features/absorption.py
https://github.com/AlgorithmicMind/regimelab/blob/main/docs/next_open_execution.md
https://pypi.org/project/regimelab/
Ledoit-Wolf estimator (scikit-learn API, BSD-3-Clause):
https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html
"""

import hashlib
import json
import signal
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq
from sklearn.covariance import LedoitWolf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    covariance_sessions: int
    components: int
    rotation_stride_sessions: int
    absorption_baseline_weeks: int
    absorption_z_threshold: float
    rotation_quantile: float
    bootstrap_draws: int
    bootstrap_seed: int
    use_rotation: bool
    equity_exposure: tuple[float, float, float]
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000

    def validate(self, n_sectors):
        if not (1 <= self.components < n_sectors < self.covariance_sessions):
            raise ValueError("Require 1 <= components < sector count < covariance sessions")
        if not (1 <= self.rotation_stride_sessions < self.covariance_sessions):
            raise ValueError("The two covariance windows must overlap")
        if self.absorption_baseline_weeks < 2 or not np.isfinite(self.absorption_z_threshold):
            raise ValueError("Invalid absorption baseline or threshold")
        if not (0 < self.rotation_quantile < 1 and self.bootstrap_draws > 1):
            raise ValueError("Invalid bootstrap quantile or draw count")
        normal, caution, stress = self.equity_exposure
        if not 0 <= stress <= caution <= normal <= 1:
            raise ValueError("Equity exposures must be long-only and decline with stress")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Invalid trading frictions")


def extract_prices(quotes, symbols, start, end):
    frames = []
    for field in ("Open", "Close"):
        prices = quotes[field].reindex(columns=symbols).astype(float)
        prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
        prices = prices.sort_index().loc[start:end]
        if prices.empty or not prices.index.is_unique:
            raise ValueError(f"Missing or duplicate adjusted {field.lower()} prices")
        if (prices.index[0] - start).days > 4 or (end - prices.index[-1]).days > 4:
            raise ValueError(f"The adjusted {field.lower()} panel does not cover the requested dates")
        invalid = ~np.isfinite(prices) | (prices <= 0)
        if invalid.any().any():
            day, ticker = invalid.stack().loc[lambda mask: mask].index[0]
            raise ValueError(f"Missing or invalid adjusted {field.lower()} for {ticker} on {day.date()}")
        frames.append(prices)
    return tuple(frames)


def load_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    request = f"yf-adjusted-open-close:{','.join(symbols)}:{start.date()}:{end.date()}"
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_{key}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip().removeprefix("# fetched_at=")
            if datetime.fromisoformat(fetched_at).utcoffset() is None:
                raise ValueError("Price cache needs a timezone-aware download timestamp")
            quotes = pd.read_csv(source, header=[0, 1], index_col=0)
        return (*extract_prices(quotes, symbols, start, end), fetched_at)

    with TemporaryDirectory(dir=CACHE, prefix="yf_session_") as session_cache:
        yf.set_tz_cache_location(session_cache)
        quotes = yf.download(
            symbols, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
            interval="1d", auto_adjust=True, actions=False, ignore_tz=True, keepna=True,
            multi_level_index=True, threads=4, progress=False, timeout=10,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    opens, closes = extract_prices(quotes, symbols, start, end)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as temp:
        staging = Path(temp.name)
        try:
            temp.write(f"# fetched_at={fetched_at}\n")
            pd.concat({"Open": opens, "Close": closes}, axis=1).to_csv(temp)
            temp.close()
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)
    return opens, closes, fetched_at


def sample_covariance(windows):
    centered = windows - windows.mean(axis=-2, keepdims=True)
    return centered.swapaxes(-1, -2) @ centered / windows.shape[-2]


def top_projector(covariance, components):
    directions = np.linalg.eigh(covariance)[1][..., -components:]
    return directions @ directions.swapaxes(-1, -2)


def rotation_statistic(recent, previous, covariance, spec, day):
    # Identity-target shrinkage preserves the sample eigenvector ordering.
    # Use the sample basis as its continuous extension at full shrinkage.
    current_projector = top_projector(sample_covariance(recent), spec.components)
    previous_projector = top_projector(sample_covariance(previous), spec.components)
    distance = np.linalg.norm(current_projector - previous_projector)
    rng = np.random.default_rng(np.random.SeedSequence([spec.bootstrap_seed, day.toordinal()]))
    length = spec.covariance_sessions
    stride = spec.rotation_stride_sessions
    normals = rng.standard_normal((spec.bootstrap_draws, length + stride, recent.shape[1]))
    paths = normals @ np.linalg.cholesky(covariance).T
    current_null = top_projector(sample_covariance(paths[:, stride:]), spec.components)
    previous_null = top_projector(sample_covariance(paths[:, :length]), spec.components)
    null_distances = np.linalg.norm(current_null - previous_null, axis=(-2, -1))
    return distance, np.quantile(null_distances, spec.rotation_quantile)


def spectral_features(closes, weekday, spec):
    returns = np.log(closes).diff().iloc[1:]
    observed = returns.to_numpy()
    length = spec.covariance_sessions
    stride = spec.rotation_stride_sessions
    values = []
    for i in np.flatnonzero(returns.index.day_of_week == weekday):
        if i + 1 < length + stride:
            continue
        end = i + 1
        recent = observed[end - length:end]
        previous = observed[end - length - stride:end - stride]
        covariance = LedoitWolf(store_precision=False).fit(recent).covariance_
        eigenvalues = np.linalg.eigvalsh(covariance)
        absorption = eigenvalues[-spec.components:].sum() / eigenvalues.sum()
        day = returns.index[i]
        distance, cutoff = rotation_statistic(recent, previous, covariance, spec, day)
        values.append((day, absorption, distance, cutoff))
    features = pd.DataFrame(values, columns=["date", "absorption", "rotation", "rotation_cutoff"]).set_index("date")
    baseline = features["absorption"].shift(1).rolling(spec.absorption_baseline_weeks)
    deviation = baseline.std(ddof=1)
    features["absorption_z"] = (features["absorption"] - baseline.mean()) / deviation.where(deviation > 0)
    return features.dropna()


def target_weights(features, symbols, spec):
    flags = (features["absorption_z"] > spec.absorption_z_threshold).astype(int)
    if spec.use_rotation:
        flags += (features["rotation"] > features["rotation_cutoff"]).astype(int)
    equity = np.asarray(spec.equity_exposure)[flags.to_numpy()]
    weights = pd.DataFrame(
        np.repeat((equity / (len(symbols) - 1))[:, None], len(symbols), axis=1),
        index=features.index, columns=symbols,
    )
    weights[symbols[-1]] = 1 - equity
    return weights


def rebalance(opening_values, open_prices, cash, weights, friction):
    opening_equity = cash + opening_values.sum()
    # Solve target equity plus total friction = opening equity.
    def required_funds(equity):
        return equity + friction * np.abs(weights * equity - opening_values).sum() - opening_equity

    invested_equity = brentq(required_funds, 0.0, opening_equity, xtol=1e-14)
    desired_values = weights * invested_equity
    trades = desired_values - opening_values
    gross = np.abs(trades).sum()
    cash_from_fills = cash - trades.sum() - friction * gross
    if cash_from_fills < -1e-12 * opening_equity:
        raise ArithmeticError("A rebalance exceeded available cash")
    counted = np.abs(trades) > 1e-12 * opening_equity
    return desired_values / open_prices, max(0.0, cash_from_fills), gross / opening_equity, counted


def simulate(opens, closes, weights, start, lag, friction):
    sessions = opens.index
    signal_rows = sessions.get_indexer(weights.index)
    if lag < 1 or (signal_rows < 0).any():
        raise ValueError("Signals must belong to the price calendar and precede fills")
    order_rows = signal_rows + lag
    fill_schedule = {row: signal_row for row, signal_row in zip(order_rows, signal_rows) if row < len(sessions)}
    open_values = opens.to_numpy()
    close_values = closes.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_close_equity = 1.0
    daily = []
    for i in range(sessions.searchsorted(start), len(sessions)):
        turnover = 0.0
        trades = 0
        bill_fill = False
        decision = pd.NaT
        if i in fill_schedule:
            decision = sessions[fill_schedule[i]]
            target = weights.loc[decision].to_numpy()
            positions, cash, turnover, counted = rebalance(
                positions * open_values[i], open_values[i], cash, target, friction,
            )
            trades = int(counted.sum())
            bill_fill = bool(counted[-1])
        close_equity = cash + positions @ close_values[i]
        daily.append((close_equity / previous_close_equity - 1, turnover, trades, bill_fill, cash, decision))
        previous_close_equity = close_equity
    return pd.DataFrame(
        daily, index=sessions[sessions.searchsorted(start):],
        columns=["return", "turnover", "trades", "bill_fill", "cash", "signal_date"],
    )


def metrics(daily, bill_returns):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    equity = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    excess = returns - bill_returns.loc[returns.index]
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(equity[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float((equity / np.maximum.accumulate(equity) - 1).min()),
        "total_return": float(equity[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def period_metrics(daily, bill_returns, is_end):
    return {
        "is": metrics(daily.loc[:is_end], bill_returns),
        "oos": metrics(daily.loc[daily.index > is_end], bill_returns),
        "full": metrics(daily, bill_returns),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    sectors = config["universe"]
    bill = config["treasury_etf"]
    symbols = [*sectors, bill]
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "end_inclusive")
    )
    lag = config["signal_lag_sessions"]
    weekday = config["rebalance_weekday"]
    if not (data_start < start < is_end < end and 0 <= weekday <= 4 and lag >= 1):
        raise ValueError("Invalid date boundaries, rebalance weekday or execution lag")
    if len(set(symbols)) != len(symbols):
        raise ValueError("ETF symbols must be unique")

    parameters = config["parameters"]
    official = Parameters(**{**parameters, "equity_exposure": tuple(parameters["equity_exposure"])})
    cases = {label: replace(official, **overrides) for label, overrides in config["robustness"].items()}
    if len(set(cases.values()) | {official}) != len(cases) + 1:
        raise ValueError("Parameter combinations must be distinct")
    for spec in (official, *cases.values()):
        spec.validate(len(sectors))

    opens, closes, fetched_at = load_prices(symbols, data_start, end)
    bill_returns = closes[bill].pct_change(fill_method=None)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted open and close")

    is_opens, is_closes = opens.loc[:is_end], closes.loc[:is_end]
    is_features = {}
    is_official_features = is_official_weights = is_official_daily = None
    print("ROBUSTNESS (IS only)")
    for label, spec in {"official": official, **cases}.items():
        spectral_key = (
            spec.covariance_sessions, spec.components, spec.rotation_stride_sessions,
            spec.absorption_baseline_weeks, spec.rotation_quantile, spec.bootstrap_draws, spec.bootstrap_seed,
        )
        if spectral_key not in is_features:
            is_features[spectral_key] = spectral_features(is_closes[sectors], weekday, spec)
        weights = target_weights(is_features[spectral_key], symbols, spec)
        daily = simulate(is_opens, is_closes, weights, start, lag, spec.friction)
        if label == "official":
            is_official_features, is_official_weights, is_official_daily = is_features[spectral_key], weights, daily
        print(f"  {label}: {json.dumps({'parameters': asdict(spec), 'is': metrics(daily, bill_returns.loc[:is_end])}, allow_nan=False)}")

    features = spectral_features(closes[sectors], weekday, official)
    weights = target_weights(features, symbols, official)
    daily = simulate(opens, closes, weights, start, lag, official.friction)
    pd.testing.assert_frame_equal(features.loc[:is_end], is_official_features)
    pd.testing.assert_frame_equal(weights.loc[:is_end], is_official_weights)
    pd.testing.assert_frame_equal(daily.loc[:is_end], is_official_daily)
    fills = daily["signal_date"].dropna()
    session_steps = opens.index.get_indexer(fills.index) - opens.index.get_indexer(fills)
    if not ((session_steps == lag).all() and (daily["cash"] >= 0).all()):
        raise AssertionError("Execution lag or cash checks failed")
    if not daily.loc[:is_end, "bill_fill"].any() or not daily.loc[daily.index > is_end, "bill_fill"].any():
        raise RuntimeError("Official run requires signal-driven BIL fills in both periods")

    benchmark_name = "Weekly equal-weight sector ETFs"
    benchmark_weights = pd.DataFrame(1 / len(sectors), index=weights.index, columns=symbols)
    benchmark_weights[bill] = 0.0
    benchmark = simulate(opens, closes, benchmark_weights, start, lag, official.friction)
    official_results = period_metrics(daily, bill_returns, is_end)
    benchmark_results = period_metrics(benchmark, bill_returns, is_end)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        **official_results,
        "benchmark": {"name": benchmark_name, **benchmark_results},
    }
    print("LOOK_AHEAD_CHECK: IS prefix identical | observed close to later open | open-only sizing and nonnegative cash")
    print("DATA_AVAILABILITY: daily ETF quotes assumed available before the next open; BIL excess is ex post")
    print(f"PARAM_COMBOS_TRIED: {1 + len(cases)}")
    print(f"DEFENSIVE_FILLS: {int(daily['bill_fill'].sum())} BIL buy/sell fills")
    for period, summary in official_results.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_results[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

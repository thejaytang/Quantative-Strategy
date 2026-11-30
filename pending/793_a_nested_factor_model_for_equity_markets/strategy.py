"""Weekly SPY sizing from a sector-assisted rough volatility forecast.

Nested factor model: https://arxiv.org/abs/2505.02678
Forecast kernel and moment scaling: https://arxiv.org/html/1410.3394#S5
Related implementations consulted, with no code copied:
https://github.com/jgatheral/RoughVolatilityWorkshop (GPL-3.0)
https://github.com/fbourgey/RoughVolatilityWorkshop2024 (GPL-3.0)
https://github.com/morelhugo/Volatility-is-rough (no license listed)
https://pypi.org/project/hurst/ (MIT)
https://pypi.org/project/fractvol/ (MIT)
"""

import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import least_squares
from scipy.special import betainc, gamma


HERE = Path(__file__).resolve().parent
CACHE = HERE / "data_cache"
PRICE_FIELDS = ["Open", "High", "Low", "Close"]
ACTION_FIELDS = ["Dividends", "Capital Gains", "Stock Splits"]
STARTING_VALUE = 1_000_000.0


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    structure_lags: list[int]
    hurst_bounds: list[float]
    kernel_sessions: int
    forecast_sessions: int
    sector_blend: float
    target_vol: float

    def __post_init__(self):
        if (
            not (2 <= self.kernel_sessions <= self.lookback_sessions)
            or not (0 < min(self.structure_lags) < max(self.structure_lags) < self.lookback_sessions)
            or not (0 < self.hurst_bounds[0] < self.hurst_bounds[1] < 0.5)
            or self.forecast_sessions < 1
            or not 0 <= self.sector_blend <= 1
            or self.target_vol <= 0
        ):
            raise ValueError("Invalid model parameters")


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    cost_bps: float
    slippage_bps: float
    trading_days_per_year: int

    def __post_init__(self):
        if (
            self.signal_lag_sessions < 1
            or self.trading_days_per_year < 1
            or not 0 <= self.cost_bps < 10_000
            or not 0 <= self.slippage_bps < 10_000
        ):
            raise ValueError("Invalid execution parameters")


@dataclass(frozen=True)
class Market:
    open_prices: pd.Series
    overnight: pd.Series
    intraday: pd.Series
    log_returns: pd.DataFrame
    gk_variance: pd.DataFrame
    risk_free_returns: pd.Series
    risk_free_intraday: pd.Series


def check_bars(bars, symbols, data_start, end):
    prices = bars[PRICE_FIELDS].reindex(columns=pd.MultiIndex.from_product([PRICE_FIELDS, symbols]))
    if (
        bars.empty
        or not bars.index.is_unique
        or not bars.index.is_monotonic_increasing
        or bars.index[0] != data_start
        or bars.index[-1] != end
        or not np.isfinite(prices.to_numpy()).all()
        or (prices.to_numpy() <= 0).any()
    ):
        raise ValueError("Yahoo Finance supplied incomplete or invalid daily prices for the requested sessions")
    actions = bars[["Dividends", "Stock Splits"]].reindex(
        columns=pd.MultiIndex.from_product([["Dividends", "Stock Splits"], symbols])
    )
    if not np.isfinite(actions.to_numpy()).all() or (actions.to_numpy() < 0).any():
        raise ValueError("Yahoo Finance supplied incomplete or invalid distribution or split data")


def fetch_bars(symbols, data_start, end):
    end_exclusive = end + pd.Timedelta(days=1)
    # Keep the provider's automatic HTTP session cache local and temporary.
    with TemporaryDirectory(prefix="yahoo_session_", dir=CACHE) as session_cache:
        yf.set_tz_cache_location(session_cache)
        for attempt in range(2):
            download = yf.download(
                symbols, start=str(data_start.date()), end=str(end_exclusive.date()),
                auto_adjust=False, actions=True, repair=False, interval="1d",
                ignore_tz=True, threads=6, progress=False, timeout=12,
            )
            try:
                if download is None or download.empty:
                    raise ValueError("Empty Yahoo Finance download")
                bars = download.drop(columns=["Adj Close", "Volume"], level=0, errors="ignore").copy()
                for symbol in symbols:
                    if ("Capital Gains", symbol) not in bars:
                        bars[("Capital Gains", symbol)] = 0.0
                bars = bars.sort_index(axis=1)
                check_bars(bars, symbols, data_start, end)
                return bars
            except (KeyError, ValueError):
                if attempt == 1:
                    raise


def load_bars(symbols, data_start, end):
    CACHE.mkdir(exist_ok=True)
    key = json.dumps([symbols, str(data_start.date()), str(end.date()), PRICE_FIELDS + ACTION_FIELDS])
    path = CACHE / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if path.exists():
        with path.open() as cached:
            fetched_at = cached.readline().strip()
            datetime.fromisoformat(fetched_at)
            bars = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        check_bars(bars, symbols, data_start, end)
        return bars, fetched_at

    bars = fetch_bars(symbols, data_start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", dir=CACHE, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        temporary.write(fetched_at + "\n")
        bars.to_csv(temporary)
    temporary_path.replace(path)
    return bars, fetched_at


def market_inputs(bars, universe):
    equity, risk_free = universe["equity"], universe["risk_free"]
    signal_symbols = [equity, *universe["sectors"]]
    open_prices, close_prices = bars["Open"], bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    if not np.isfinite(distributions.to_numpy()).all() or (distributions.to_numpy() < 0).any():
        raise ValueError("Missing or invalid cash distributions")

    # Yahoo quotes are already split-adjusted. Credit distributions at their own ex-date open.
    overnight = (open_prices + distributions) / close_prices.shift(1)
    intraday = close_prices / open_prices
    close_to_close = overnight * intraday
    log_range = np.log(bars["High"][signal_symbols] / bars["Low"][signal_symbols])
    log_intraday = np.log(intraday[signal_symbols])
    gk = 0.5 * log_range**2 - (2 * np.log(2) - 1) * log_intraday**2
    if (gk.to_numpy() < -1e-10).any():
        raise ValueError("Yahoo Finance OHLC contains an inconsistent intraday range")
    return Market(
        open_prices[equity], overnight[equity], intraday[equity],
        np.log(close_to_close[signal_symbols]), gk.clip(lower=1e-12),
        close_to_close[risk_free] - 1.0, intraday[risk_free] - 1.0,
    )


def sector_factor_variance(sector_returns, sector_variance):
    # Estimate the paper's rank-one approximation using only off-diagonal covariances.
    covariance = np.cov(sector_returns, rowvar=False)
    scale = np.diag(covariance).mean()
    left, right = np.triu_indices(covariance.shape[0], k=1)
    normalized_covariance = covariance / scale
    eigenvalues, eigenvectors = np.linalg.eigh(normalized_covariance)
    initial = np.abs(eigenvectors[:, -1]) * np.sqrt(eigenvalues[-1])
    observed = normalized_covariance[left, right]
    fit = least_squares(
        lambda exposures: exposures[left] * exposures[right] - observed,
        initial, bounds=(0.0, np.inf), max_nfev=100,
    )
    if not fit.success:
        raise RuntimeError("Sector covariance fit failed")
    exposure_squared = fit.x**2 * scale
    return sector_variance @ exposure_squared / (exposure_squared @ exposure_squared)


def forecast_volatility(history_returns, history_variance, model, annual_days, lag):
    spy_variance = history_variance[:, 0]
    log_variance = np.log(spy_variance)
    if model.sector_blend > 0:
        sector_variance = sector_factor_variance(history_returns[:, 1:], history_variance[:, 1:])
        scaled_sector = sector_variance * (spy_variance.mean() / sector_variance.mean())
        log_variance = (1 - model.sector_blend) * log_variance + model.sector_blend * np.log(scaled_sector)

    # Second-order structure function of log variance, whose log-log slope is 2H.
    log_lags = np.log(model.structure_lags)
    moments = np.array([
        np.mean((log_variance[step:] - log_variance[:-step])**2) for step in model.structure_lags
    ])
    log_moments = np.log(np.maximum(moments, 1e-16))
    slope = np.polyfit(log_lags, log_moments, deg=1)[0]
    hurst = np.clip(slope / 2, *model.hurst_bounds)
    increment_scale = np.exp(np.mean(log_moments - 2 * hurst * log_lags))

    # Integrate the RFSV density over each one-day bin using its beta CDF.
    edges = np.arange(model.kernel_sessions + 1)
    horizons = np.arange(lag, lag + model.forecast_sessions)
    beta_points = edges[None, :] / (edges[None, :] + horizons[:, None])
    cumulative = betainc(0.5 - hurst, 0.5 + hurst, beta_points)
    weights = np.diff(cumulative, axis=1) / cumulative[:, -1, None]
    mean_log_variance = weights @ log_variance[-model.kernel_sessions:][::-1]
    conditional_scale = gamma(1.5 - hurst) / (gamma(0.5 + hurst) * gamma(2 - 2 * hurst))
    lognormal_correction = 0.5 * conditional_scale * increment_scale * horizons**(2 * hurst)
    daily_forecasts = np.exp(mean_log_variance + lognormal_correction)
    total_variance_scale = np.mean(history_returns[:, 0]**2) / np.exp(log_variance).mean()
    return np.sqrt(annual_days * total_variance_scale * daily_forecasts.mean())


def build_targets(market, start, model, execution):
    dates = market.open_prices.index
    weeks = pd.Series(dates.to_period("W-SUN"), index=dates)
    active = dates >= start
    weekly_opens = np.flatnonzero(active & weeks.ne(weeks.shift()).to_numpy())
    first_row = np.flatnonzero(active)[0]
    fill_rows = np.union1d([first_row], weekly_opens)
    log_returns = market.log_returns.to_numpy()
    gk = market.gk_variance.to_numpy()
    targets = pd.Series(np.nan, index=dates[first_row:], name="target_weight")
    for fill_row in fill_rows:
        signal_row = fill_row - execution.signal_lag_sessions
        first_input = signal_row + 1 - model.lookback_sessions
        if first_input < 1:
            raise ValueError("Insufficient pre-start data for the required trailing model window")
        window = slice(first_input, signal_row + 1)
        risk = forecast_volatility(log_returns[window], gk[window], model,
                                   execution.trading_days_per_year, execution.signal_lag_sessions)
        if not np.isfinite(risk) or risk <= 0:
            raise ValueError("Invalid volatility forecast")
        targets.at[dates[fill_row]] = min(1.0, model.target_vol / risk)
    return targets


def fill_at_open(cash, equity_open, opening_price, target, execution):
    before_trade = cash + equity_open
    desired_change = target * before_trade - equity_open
    if abs(desired_change) <= 1e-12 * before_trade:
        return cash, equity_open, 0.0

    fee = execution.cost_bps / 10_000
    slip = execution.slippage_bps / 10_000
    # Solve for the target as a fraction of the value remaining after the fill costs.
    if desired_change > 0:
        buy_cost = (1 + slip) * (1 + fee) - 1
        fill_value = min(desired_change / (1 + target * buy_cost), cash / (1 + buy_cost))
        fill_units = fill_value / opening_price
        cash -= fill_value * (1 + buy_cost)
    else:
        sell_cost = 1 - (1 - slip) * (1 - fee)
        fill_value = max(desired_change / (1 - target * sell_cost), -equity_open)
        fill_units = fill_value / opening_price
        cash -= fill_value * (1 - sell_cost)
    equity_open += fill_value
    if cash < -1e-9 or equity_open < 0:
        raise RuntimeError("Invalid cash or equity after fill")
    return max(0.0, cash), equity_open, fill_units


def simulate(market, targets, execution):
    cash, equity_close, previous_value = STARTING_VALUE, 0.0, STARTING_VALUE
    dates = targets.index
    rows = []
    for opening_price, overnight, intraday, target in zip(
        market.open_prices.loc[dates], market.overnight.loc[dates], market.intraday.loc[dates], targets,
        strict=True,
    ):
        equity_open = equity_close * overnight
        before_trade = cash + equity_open
        filled_units = 0.0
        if np.isfinite(target):
            cash, equity_open, filled_units = fill_at_open(cash, equity_open, opening_price, target, execution)
        equity_close = equity_open * intraday
        close_value = cash + equity_close
        rows.append((close_value / previous_value - 1, abs(filled_units) * opening_price / before_trade,
                     filled_units, cash))
        previous_value = close_value
    daily_results = pd.DataFrame(rows, index=dates, columns=["return", "turnover", "filled_units", "cash"])
    daily_results["target_weight"] = targets
    daily_results["risk_free_return"] = market.risk_free_returns.loc[dates]
    daily_results.loc[dates[0], "risk_free_return"] = market.risk_free_intraday.at[dates[0]]
    return daily_results


def metrics(daily_results, annual_days):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["risk_free_return"].to_numpy()
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    volatility = np.std(returns, ddof=1) * np.sqrt(annual_days)
    excess_vol = np.std(excess, ddof=1) * np.sqrt(annual_days)
    return {
        "cagr": float(growth[-1]**(annual_days / len(returns)) - 1),
        "ann_vol": float(volatility),
        "sharpe": float(returns.mean() * annual_days / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annual_days / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * annual_days),
        "n_trades": int(daily_results["filled_units"].ne(0.0).sum()),
    }


def run_strategy(market, start, model, execution):
    return simulate(market, build_targets(market, start, model, execution), execution)


def run_robustness(market, start, model, execution, robustness):
    variants = [
        (f"lookback_sessions={value}", replace(model, lookback_sessions=value), execution)
        for value in robustness["lookback_sessions"]
    ] + [
        (f"target_vol={value:.0%}", replace(model, target_vol=value), execution)
        for value in robustness["target_vol"]
    ] + [
        (f"sector_blend={robustness['sector_blend']}",
         replace(model, sector_blend=robustness["sector_blend"]), execution),
        ("higher_cost_and_slippage",
         model, replace(execution, cost_bps=robustness["higher_cost_bps"],
                        slippage_bps=robustness["higher_slippage_bps"])),
    ]
    print("ROBUSTNESS (IS only)")
    for label, variant_model, variant_execution in variants:
        result = run_strategy(market, start, variant_model, variant_execution)
        print(label, json.dumps(metrics(result, execution.trading_days_per_year), allow_nan=False))
    return len(variants)


def audit_timing(bars, universe, start, model, execution, is_result, official_is):
    # A fresh computation from the IS data prefix must reproduce the full run's IS prefix.
    pd.testing.assert_frame_equal(is_result, official_is)

    trade_dates = is_result.index[is_result["filled_units"].ne(0)]
    probe_date = trade_dates[:4][-1]
    prefix = bars.loc[:probe_date].copy()
    equity = universe["equity"]
    prefix.loc[probe_date, ("Close", equity)] *= 1.25
    prefix.loc[probe_date, ("High", equity)] = max(
        prefix.loc[probe_date, ("High", equity)], prefix.loc[probe_date, ("Close", equity)],
    )
    changed = run_strategy(market_inputs(prefix, universe), start, model, execution)
    timing_fields = ["target_weight", "filled_units", "turnover", "cash"]
    pd.testing.assert_frame_equal(changed.loc[:, timing_fields], is_result.loc[:probe_date, timing_fields])

    # A subsequent split rescales earlier OHLC and per-unit distributions together.
    prefix = bars.loc[:start].copy()
    base = market_inputs(prefix, universe)
    scaled_symbol = universe["sectors"][0]
    price_units = [(field, scaled_symbol) for field in PRICE_FIELDS + ACTION_FIELDS[:2]]
    prefix.loc[:, price_units] /= 2
    rescaled = market_inputs(prefix, universe)
    pd.testing.assert_frame_equal(base.log_returns, rescaled.log_returns)
    pd.testing.assert_frame_equal(base.gk_variance, rescaled.gk_variance)

    # Perturb a distribution on the probe date and check when the input first changes.
    prefix = bars.loc[:probe_date].copy()
    base = market_inputs(prefix, universe)
    prefix.loc[probe_date, ("Dividends", equity)] += 1.0
    larger_distribution = market_inputs(prefix, universe)
    pd.testing.assert_frame_equal(base.log_returns.iloc[:-1], larger_distribution.log_returns.iloc[:-1])
    if larger_distribution.overnight.at[probe_date] <= base.overnight.at[probe_date]:
        raise AssertionError("Distribution did not affect the ex-date opening return")
    pd.testing.assert_series_equal(base.intraday, larger_distribution.intraday)
    print("LOOKAHEAD_CHECK: lagged close signal, opening size, ex-date distributions, split scale and IS prefix checked")


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    model = Model(**cfg["model"])
    execution = Execution(**cfg["execution"])
    data_start, start, oos_start, end = (pd.Timestamp(cfg["dates"][name])
                                        for name in ["data_start", "start", "oos_start", "end"])
    if not data_start < start < oos_start <= end:
        raise ValueError("Invalid chronological split")
    universe = cfg["universe"]
    symbols = [universe["equity"], *universe["sectors"], universe["risk_free"]]
    if len(universe["sectors"]) < 3 or len(symbols) != len(set(symbols)):
        raise ValueError("Provide at least three distinct sector symbols, plus equity and risk-free symbols")
    bars, fetched_at = load_bars(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; total return from ex-date distributions at the open")

    is_bars = bars.loc[bars.index < oos_start]
    is_market = market_inputs(is_bars, universe)
    trial_count = 1 + run_robustness(is_market, start, model, execution, cfg["robustness"])
    is_result = run_strategy(is_market, start, model, execution)

    market = market_inputs(bars, universe)
    full = run_strategy(market, start, model, execution)
    in_sample = full.loc[full.index < oos_start]
    out_of_sample = full.loc[full.index >= oos_start]
    if in_sample["filled_units"].eq(0).all() or out_of_sample["filled_units"].eq(0).all():
        raise RuntimeError("Expected nonzero fills in both periods")
    audit_timing(is_bars, universe, start, model, execution, is_result, in_sample)

    benchmark_targets = pd.Series(np.nan, index=full.index)
    benchmark_targets.iloc[0] = 1.0
    benchmark = simulate(market, benchmark_targets, execution)
    annual_days = execution.trading_days_per_year
    output = {
        "strategy": cfg["strategy"],
        "data_range": f"{full.index[0].date()}..{full.index[-1].date()}",
        "is": metrics(in_sample, annual_days),
        "oos": metrics(out_of_sample, annual_days),
        "full": metrics(full, annual_days),
        "benchmark": metrics(benchmark, annual_days),
    }
    for label, period in [("IS", in_sample), ("OOS", out_of_sample), ("FULL", full), ("BENCHMARK", benchmark)]:
        print(f"{label} {period.index[0].date()}..{period.index[-1].date()}", output[label.lower()])
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    main()

"""Asset and Factor Risk Budgeting research with public ETF proxies.

Paper: Adil Rengim Cetingoz and Olivier Guéant (2023), Asset and Factor Risk
Budgeting: A Balanced Approach, CC BY 4.0, https://arxiv.org/abs/2312.11132
https://creativecommons.org/licenses/by/4.0/
Data source: Yahoo Finance daily ETF data via yfinance, https://finance.yahoo.com/

Related implementations, concepts only:
Riskfolio-Lib Tutorial 46 and PyPI distribution, BSD-3-Clause:
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/examples/Tutorial%2046%20-%20Risk%20Parity%20with%20Risk%20Factors.ipynb
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
skfolio variance risk budgeting tutorial and PyPI distribution, BSD-3-Clause:
https://skfolio.org/auto_examples/risk_budgeting/plot_1_risk_parity_variance.html
https://pypi.org/project/skfolio/
https://github.com/skfolio/skfolio/blob/main/LICENSE
"""

import hashlib
import json
import math
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq


# --- DATA FETCH (network) ---
def load_raw_prices(tickers, start, end):
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    request = json.dumps(["yahoo_daily_split_ohlc_actions", tickers, start, end])
    key = hashlib.sha256(request.encode()).hexdigest()[:16]
    path = cache / f"yahoo_{key}.csv"
    if not path.exists():
        with TemporaryDirectory(dir=cache) as transport_cache:
            yf.set_tz_cache_location(transport_cache)
            raw = yf.download(
                tickers, start=start, end=end, interval="1d", auto_adjust=False,
                actions=True, repair=False, keepna=True, ignore_tz=True,
                group_by="column", progress=False, threads=False, timeout=12,
            )
        if raw is None or raw.empty or raw["Close"].isna().all().any():
            raise RuntimeError("Yahoo Finance returned empty history for one or more ETFs")

        # yfinance returns a DataFrame. Store its unmodified CSV serialization.
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache, suffix=".partial", delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                stream.write(csv_bytes)
                stream.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)

    header, csv_bytes = path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not header.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {path}")
    fetched_at = header[len(prefix):].decode("utf-8")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise ValueError(f"Fetch timestamp has no time zone in {path}")
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, tickers, start, end):
    if (not isinstance(raw.index, pd.DatetimeIndex) or raw.index.hasnans
            or not raw.index.is_unique or not raw.index.is_monotonic_increasing):
        raise ValueError("Expected unique, ascending Yahoo Finance session dates")
    if not (start <= raw.index[0] <= start + pd.Timedelta(days=5)):
        raise ValueError("The price history begins outside the requested range")
    if not (end - pd.Timedelta(days=5) <= raw.index[-1] <= end):
        raise ValueError("The price history ends outside the requested range")

    opens = raw["Open"].loc[:, tickers]
    closes = raw["Close"].loc[:, tickers]
    distributions = raw["Dividends"].loc[:, tickers].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        # The field is optional per ETF. Require valid data wherever Yahoo supplies it.
        capital_gains = raw["Capital Gains"].dropna(axis=1, how="all")
        for ticker in capital_gains.columns:
            distributions[ticker] += capital_gains[ticker]
    splits = raw["Stock Splits"].loc[:, tickers]
    for field, frame in (("Open", opens), ("Close", closes),
                         ("Distributions", distributions), ("Stock Splits", splits)):
        invalid = ~np.isfinite(frame) | (frame < 0)
        if field in ("Open", "Close"):
            invalid |= frame == 0
        if invalid.any().any():
            ticker = invalid.any()[invalid.any()].index[0]
            date = invalid.index[invalid[ticker]][0].date()
            raise ValueError(f"Invalid {field} for {ticker} on {date}")

    # Daily total returns from contemporaneous split-adjusted closes and ex-date amounts.
    returns = (closes + distributions) / closes.shift(1) - 1.0
    return opens, closes, distributions, returns


def monthly_schedule(dates, first, last, lag):
    """Map fill session to the signal close of the month's first session."""
    return {
        signal + lag: signal
        for signal in range(first, last - lag + 1)
        if dates[signal].month != dates[signal - 1].month
    }


def budget_weights(asset_window, factor_window, factor_importance):
    """Solve paper equation (6) for half-variance, with two log barriers."""
    assets = asset_window - asset_window.mean(axis=0)
    factors = factor_window - factor_window.mean(axis=0)
    betas, _, rank, _ = np.linalg.lstsq(factors, assets, rcond=None)
    if rank != factors.shape[1]:
        raise ValueError("Factor regression does not have full rank")
    betas = betas.T
    reference_exposures = betas.mean(axis=0)
    if np.any(np.abs(reference_exposures) < 1e-10):
        raise ValueError("The equal-weight reference has an indistinguishable factor sign")
    # Select a feasible factor orientation from this window alone.
    betas *= np.sign(reference_exposures)

    covariance = assets.T @ assets
    covariance /= covariance.diagonal().mean()
    np.linalg.cholesky(covariance)
    asset_penalty = (1.0 - factor_importance) / assets.shape[1]
    factor_penalty = factor_importance / factors.shape[1]
    x = np.ones(assets.shape[1])
    x /= math.sqrt(x @ covariance @ x)

    for _ in range(100):
        z = betas.T @ x
        variance_gradient = covariance @ x
        gradient = variance_gradient - asset_penalty / x - betas @ (factor_penalty / z)
        hessian = (covariance + np.diag(asset_penalty / x**2)
                   + (betas * (factor_penalty / z**2)) @ betas.T)
        step = np.linalg.solve(hessian, -gradient)
        slope = gradient @ step
        if -slope < 1e-14:
            return x / x.sum()

        objective = (0.5 * x @ variance_gradient - asset_penalty * np.log(x).sum()
                     - factor_penalty * np.log(z).sum())
        fraction = 1.0
        for _ in range(60):
            candidate = x + fraction * step
            exposure = betas.T @ candidate
            if (candidate > 0.0).all() and (exposure > 0.0).all():
                value = (0.5 * candidate @ covariance @ candidate
                         - asset_penalty * np.log(candidate).sum()
                         - factor_penalty * np.log(exposure).sum())
                if value <= objective + 1e-4 * fraction * slope:
                    x = candidate
                    break
            fraction *= 0.5
        else:
            raise RuntimeError("Risk-budget line search failed")
    raise RuntimeError("Risk-budget optimizer exceeded its iteration limit")


def fit_targets(asset_returns, factor_returns, schedule, lookback, importance):
    targets = {}
    for fill, signal in schedule.items():
        start = signal - lookback + 1
        if start < 1 or signal >= fill:
            raise ValueError("Insufficient prior prices or an invalid signal lag")
        try:
            targets[fill] = budget_weights(
                asset_returns[start:signal + 1], factor_returns[start:signal + 1], importance
            )
        except (ValueError, RuntimeError, np.linalg.LinAlgError) as error:
            raise RuntimeError(f"Risk-budget solve failed at session {signal}: {error}") from error
    return targets


def rebalance_at_open(positions, cash, prices, weights, friction):
    current = positions * prices
    opening_value = current.sum() + cash

    def cash_needed(target_value):
        return target_value + friction * np.abs(weights * target_value - current).sum()

    target_value = brentq(lambda value: cash_needed(value) - opening_value,
                          0.0, opening_value, xtol=1e-14 * opening_value)
    changes = weights * target_value - current
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + (1.0 - friction) * sells.sum()
    buy_cost = (1.0 + friction) * buys.sum()
    if buy_cost > available:
        if buy_cost - available > 1e-10 * opening_value:
            raise RuntimeError("Target buys exceed cash available after sales")
        buys *= available / buy_cost
        buy_cost = (1.0 + friction) * buys.sum()
    cash = max(0.0, available - buy_cost)

    traded = sells + buys
    positions = (current - sells + buys) / prices
    return positions, cash, traded.sum() / opening_value, int((traded > 0.0).sum())


def simulate(opens, closes, distributions, dates, first, last, targets, friction):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, last + 1):
        # Entitlement comes from positions held before today's open.
        distribution = positions @ distributions[day]
        turnover = trades = 0
        if day in targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, opens[day], targets[day], friction
            )
        cash += distribution
        value = cash + positions @ closes[day]
        if cash < 0.0 or (positions < 0.0).any() or not math.isfinite(value) or value <= 0.0:
            raise RuntimeError(f"Invalid simulated state on {dates[day].date()}")
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=dates[first:last + 1],
                        columns=["daily_return", "turnover", "n_trades"])


def metrics(daily_results, cash_proxy_returns):
    returns = daily_results["daily_return"].to_numpy()
    n_days = len(returns)
    if n_days < 2:
        raise ValueError("At least two sessions are required per reported period")
    excess = returns - cash_proxy_returns.loc[daily_results.index].to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    annualize = math.sqrt(252)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (252 / n_days) - 1.0),
        "ann_vol": float(vol * annualize),
        "sharpe": float(returns.mean() / vol * annualize) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualize) if excess_vol > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() * 252 / n_days),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, cash_proxy_returns, split):
    return {
        "is": metrics(daily_results.loc[:split], cash_proxy_returns),
        "oos": metrics(daily_results.loc[daily_results.index > split], cash_proxy_returns),
        "full": metrics(daily_results, cash_proxy_returns),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    market = config["factors"]["market"]
    styles = config["factors"]["styles"]
    proxy = config["risk_free_proxy"]
    tickers = list(dict.fromkeys([*universe, market, *styles, proxy]))
    settings = config["dates"]
    data_start, sample_start, split, sample_end = (
        pd.Timestamp(settings[key])
        for key in ("prices_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < sample_start < split < sample_end:
        raise ValueError("Price start, backtest start, IS end and backtest end must be in order")
    execution = config["execution"]
    lag = execution["lag_sessions"]
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    model = config["model"]
    lookback = model["lookback_sessions"]
    importance = model["factor_importance"]
    alternatives = config["robustness"]["factor_importance"]
    friction_multiple = config["robustness"]["friction_multiple"]
    friction = (cost + slippage) / 10000.0
    if (type(lag) is not int or lag < 1 or execution["rebalance"] != "monthly_first_session"
            or type(lookback) is not int or lookback <= max(len(universe), len(styles) + 1)
            or len(set(universe)) != len(universe) or not styles or market in styles
            or len(set(styles)) != len(styles) or not all(0 < x < 1 for x in [importance, *alternatives])
            or len(set([importance, *alternatives])) != len(alternatives) + 1
            or not (cost >= 0 and slippage >= 0 and friction_multiple > 1
                    and 0 < friction * friction_multiple < 1)):
        raise ValueError("Invalid universe, model, robustness or execution settings")

    end_exclusive = sample_end + pd.Timedelta(days=1)
    raw, fetched_at = load_raw_prices(tickers, data_start.date().isoformat(),
                                     end_exclusive.date().isoformat())
    opens, closes, distributions, returns = prepare_prices(raw, tickers, data_start, sample_end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close, explicit ex-date distributions")
    dates = returns.index
    first, is_last, last = map(int, [dates.searchsorted(sample_start),
                                   dates.searchsorted(split, side="right") - 1,
                                   dates.searchsorted(sample_end, side="right") - 1])
    if not 0 < first < is_last < last:
        raise ValueError("Missing sufficient backtest sessions for both periods")
    schedule = monthly_schedule(dates, first, last, lag)
    is_schedule = {fill: signal for fill, signal in schedule.items() if fill <= is_last}
    oos_schedule = {fill: signal for fill, signal in schedule.items() if fill > is_last}
    if not is_schedule or not oos_schedule:
        raise ValueError("Each period must include monthly executions")

    factor_returns = pd.concat([returns[market], returns[styles].sub(returns[market], axis=0)],
                               axis=1).to_numpy()
    asset_returns = returns[universe].to_numpy()
    execution_arrays = tuple(frame[universe].to_numpy() for frame in (opens, closes, distributions))
    cash_proxy_returns = returns[proxy]

    print("ROBUSTNESS (IS only)")
    # Truncate the inputs as well as the schedule for every IS run.
    is_stop = is_last + 1
    is_arrays = tuple(array[:is_stop] for array in execution_arrays)
    is_targets = fit_targets(asset_returns[:is_stop], factor_returns[:is_stop],
                             is_schedule, lookback, importance)
    for alternative in alternatives:
        targets = fit_targets(asset_returns[:is_stop], factor_returns[:is_stop],
                              is_schedule, lookback, alternative)
        trial = simulate(*is_arrays, dates[:is_stop], first, is_last, targets, friction)
        print(f"ROBUSTNESS_IS factor_importance={alternative}: "
              + json.dumps(metrics(trial, cash_proxy_returns), allow_nan=False))
    stress = simulate(*is_arrays, dates[:is_stop], first, is_last, is_targets,
                      friction * friction_multiple)
    print(f"ROBUSTNESS_IS friction_x{friction_multiple}: "
          + json.dumps(metrics(stress, cash_proxy_returns), allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(alternatives) + 2}")

    oos_targets = fit_targets(asset_returns, factor_returns, oos_schedule, lookback, importance)
    daily_results = simulate(*execution_arrays, dates, first, last, is_targets | oos_targets, friction)
    equal_weights = np.full(len(universe), 1.0 / len(universe))
    benchmark_results = simulate(*execution_arrays, dates, first, last,
                                 dict.fromkeys(schedule, equal_weights), friction)
    official = period_metrics(daily_results, cash_proxy_returns, split)
    benchmark = period_metrics(benchmark_results, cash_proxy_returns, split)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official strategy must execute trades in both periods")

    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(official[period], allow_nan=False))
        print(f"BENCHMARK_EQUAL_WEIGHT_{period.upper()}: "
              + json.dumps(benchmark[period], allow_nan=False))
    results = {
        "strategy": config["strategy"],
        "data_range": {
            "price_start": dates[0].date().isoformat(),
            "start": dates[first].date().isoformat(),
            "is_end": dates[is_last].date().isoformat(),
            "oos_start": dates[is_last + 1].date().isoformat(),
            "end": dates[last].date().isoformat(),
        },
        **official,
        "benchmark": {"name": "monthly_equal_weight", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

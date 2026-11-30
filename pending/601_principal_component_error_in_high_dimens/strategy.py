"""Rolling PCA diversification for the historical SPDR sector ETF universe.

Paper, Section 7 and Theorem 2: https://arxiv.org/abs/2609.20550
Authors' simulation (MIT), especially the notebook for the observable floor:
https://github.com/alexbstl/factor_lab_pc_concentration_code
https://github.com/alexbstl/factor_lab_pc_concentration_code/blob/main/notebooks/ex-3_pathwise_formula31_flplot_mono_sharedB.ipynb
Related correlation denoising (BSD-3-Clause): https://pypi.org/project/skfolio/
https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py
Independent implementation. The simulation and library were studied for their methods.
"""

from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains", "Stock Splits"]


class ExchangeHolidays(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year's Day", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr,
        USPresidentsDay,
        GoodFriday,
        USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, observance=nearest_workday,
                start_date="2022-01-01"),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Christmas Day", month=12, day=25, observance=nearest_workday),
        Holiday("Bush day of mourning", year=2018, month=12, day=5),
        Holiday("Carter day of mourning", year=2025, month=1, day=9),
    ]


def exchange_sessions(start, end):
    session = pd.offsets.CustomBusinessDay(calendar=ExchangeHolidays())
    return pd.date_range(start=start, end=end, freq=session)


def validate_prices(prices, sessions, tickers):
    missing = sessions.difference(prices.index)
    unexpected = prices.index.difference(sessions)
    if prices.index.has_duplicates or len(missing) or len(unexpected):
        raise ValueError(f"Invalid US session coverage, missing={list(missing[:5])}, "
                         f"unexpected={list(unexpected[:5])}")
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, tickers])
    prices = prices.reindex(index=sessions, columns=columns)
    for field in PRICE_FIELDS:
        values = prices[field]
        bad = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            bad |= values == 0
        if bad.to_numpy().any():
            row, col = np.argwhere(bad.to_numpy())[0]
            raise ValueError(f"Invalid Yahoo {field} for {tickers[col]} on {sessions[row].date()}")
    return prices


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    dates_and_tickers = json.dumps([str(start.date()), str(end.date()), tickers])
    cache_key = hashlib.sha256(dates_and_tickers.encode()).hexdigest()[:16]
    path = CACHE / f"yf_ohlc_actions_v1_{cache_key}.csv"
    sessions = exchange_sessions(start, end)
    if not path.exists():
        with TemporaryDirectory(dir=CACHE) as download_state:
            yf.set_tz_cache_location(download_state)
            raw = yf.download(
                tickers, start=start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                ignore_tz=True, group_by="column", progress=False, threads=6, timeout=15,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if raw.empty:
            raise RuntimeError("yfinance returned no market data")
        fields = raw.columns.get_level_values(0)
        required = ["Open", "Close", "Dividends", "Stock Splits"]
        if any(field not in fields for field in required):
            raise RuntimeError("Yahoo download is missing OHLC or corporate actions")
        raw.index = pd.DatetimeIndex(raw.index).normalize()
        panels = {field: raw[field].reindex(columns=tickers) for field in required}
        if "Capital Gains" in fields:
            panels["Capital Gains"] = raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
        else:
            panels["Capital Gains"] = pd.DataFrame(0.0, index=raw.index, columns=tickers)
        prices = validate_prices(pd.concat(panels, axis=1), sessions, tickers)
        with NamedTemporaryFile("w", dir=CACHE, encoding="utf-8", delete=False) as tmp:
            temp_path = Path(tmp.name)
            tmp.write(f"{fetched_at}\n")
            prices.to_csv(tmp, index_label="Date", date_format="%Y-%m-%d")
        temp_path.replace(path)

    payload = path.read_bytes()
    stamp, csv = payload.split(b"\n", maxsplit=1)
    fetched_at = datetime.fromisoformat(stamp.decode("ascii"))
    prices = pd.read_csv(io.BytesIO(csv), header=[0, 1], index_col=0)
    prices.index = pd.DatetimeIndex(prices.index)
    return validate_prices(prices, sessions, tickers), fetched_at, hashlib.sha256(payload).hexdigest()


def total_return_prices(prices):
    """Chain Yahoo's dividend multiplier forward in already split-normalized units."""
    close = prices["Close"]
    distributions = prices["Dividends"] + prices["Capital Gains"]
    prior_ex_distribution = close.shift(1) - distributions
    if not (prior_ex_distribution.iloc[1:] > 0).to_numpy().all():
        raise ValueError("Distribution equals or exceeds the previous close")
    gross_close = close / prior_ex_distribution
    gross_close.iloc[0] = 1.0
    indexed_close = gross_close.cumprod()
    # The factor on the execution day uses its ex-date actions and the prior close only.
    indexed_open = indexed_close.shift(1) * (prices["Open"] / prior_ex_distribution)
    return indexed_open, indexed_close, gross_close - 1.0


def correlation_model(window, factor_count, use_error_floor):
    # Zero-mean second moments as in the paper, with window-local RMS normalization.
    rms = np.sqrt(np.mean(window**2, axis=0))
    if not (rms > 0).all():
        raise ValueError("Zero RMS in a signal window")
    sample = window / rms / np.sqrt(len(window))
    _, singular_values, directions = np.linalg.svd(sample, full_matrices=False)
    eigenvalues = singular_values**2
    spikes = eigenvalues[:factor_count]
    if (spikes <= np.finfo(float).eps).any():
        raise ValueError("Degenerate leading PCA directions")
    # Dual sample eigenvalues share the paper's scale up to a common factor.
    # When there are fewer assets than sessions, the unlisted dual eigenvalues are zero.
    bulk_mean = eigenvalues[factor_count:].sum() / (len(window) - factor_count)
    floor = np.clip(bulk_mean / spikes, 0.0, 1.0)
    effective_spikes = spikes * (1.0 - floor)**2 if use_error_floor else spikes
    factors = directions[:factor_count].T * np.sqrt(effective_spikes)
    correlation = factors @ factors.T
    np.fill_diagonal(correlation, 1.0)
    return correlation


def target_weights(window, model):
    correlation = correlation_model(window, model["factor_count"], model["use_error_floor"])
    equal_weight = np.full(window.shape[1], 1.0 / window.shape[1])
    cap = model["max_weight"]
    penalty = model["equal_weight_penalty"]

    def objective(weights):
        difference = weights - equal_weight
        return 0.5 * (weights @ correlation @ weights + penalty * (difference @ difference))

    fit = minimize(
        objective, equal_weight, method="SLSQP",
        jac=lambda w: correlation @ w + penalty * (w - equal_weight),
        bounds=[(0.0, cap)] * len(equal_weight),
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0,
                      "jac": lambda w: np.ones_like(w)}],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not fit.success or not np.isfinite(fit.x).all() or abs(fit.x.sum() - 1.0) > 1e-9:
        raise RuntimeError(f"ETF weight optimization failed: {fit.message}")
    weights = np.clip(fit.x, 0.0, cap)
    return weights / weights.sum()


def fill_at_open(positions, cash, open_prices, weights, rate):
    values = positions * open_prices
    opening_value = cash + values.sum()
    weights_before = values / opening_value

    def financing_gap(invested_fraction):
        traded_fraction = np.abs(weights * invested_fraction - weights_before).sum()
        return invested_fraction + rate * traded_fraction - 1.0

    # Reserve enough cash to absorb the rounding of all negligible fills.
    rounding_threshold = 1e-12
    cushion = 2 * (len(weights) + 1) * rounding_threshold
    invested_fraction = brentq(financing_gap, 0.0, 1.0, xtol=1e-14) - cushion
    targets = weights * (opening_value * invested_fraction)
    fills = targets - values
    fills[np.abs(fills) <= rounding_threshold * opening_value] = 0.0
    traded = np.abs(fills).sum()
    cash = cash - fills.sum() - rate * traded
    if cash < 0:
        raise RuntimeError(f"Opening rebalance requires negative cash: {cash}")
    quantities = (values + fills) / open_prices
    return quantities, cash, traded / opening_value, int(np.count_nonzero(fills))


def fill_schedule(index, lag):
    calendar = exchange_sessions(index[0], index[-1] + pd.Timedelta(days=7))
    month_ends = calendar[:-1][calendar[:-1].month != calendar[1:].month]
    signal_positions = np.flatnonzero(index.isin(month_ends))
    return {pos + lag: pos for pos in signal_positions if pos + lag < len(index)}


def simulate(open_prices, close_prices, asset_returns, start, model, execution, equal=False):
    index = close_prices.index
    schedule = fill_schedule(index, execution["lag_sessions"])
    rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    lookback = model["lookback_sessions"]
    prices_open = open_prices.to_numpy()
    prices_close = close_prices.to_numpy()
    returns = asset_returns.to_numpy()
    n_assets = len(close_prices.columns)
    fixed_weights = np.full(n_assets, 1.0 / n_assets)
    positions = np.zeros(n_assets)
    cash = previous_value = 1.0
    rows = []
    first = index.searchsorted(start)
    for day in range(first, len(index)):
        turnover = trades = 0
        if day in schedule:
            signal_day = schedule[day]
            if signal_day < lookback:
                raise ValueError("Insufficient close history before the first signal")
            window = returns[signal_day - lookback + 1:signal_day + 1]
            weights = fixed_weights if equal else target_weights(window, model)
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, prices_open[day], weights, rate,
            )
        value = cash + positions @ prices_close[day]
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=index[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns.reindex(daily_results.index).to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1]**(1.0 / years) - 1.0),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": (float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR))
                          if excess_vol > 0 else None),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_results(daily_results, cash_returns, is_end):
    in_sample = daily_results.index <= is_end
    periods = {"is": daily_results[in_sample], "oos": daily_results[~in_sample],
               "full": daily_results}
    if min(map(len, periods.values())) < 2:
        raise ValueError("The IS and OOS segments need at least two sessions each")
    return {name: metrics(period, cash_returns) for name, period in periods.items()}


def validate_settings(model, execution, n_assets):
    if not 1 <= model["factor_count"] < min(model["lookback_sessions"], n_assets):
        raise ValueError("Factor count must be smaller than the window and universe")
    if not 1.0 / n_assets <= model["max_weight"] <= 1.0 or model["equal_weight_penalty"] <= 0:
        raise ValueError("Invalid weight cap or equal-weight penalty")
    if (not isinstance(execution["lag_sessions"], int) or execution["lag_sessions"] < 1
            or min(execution["cost_bps"], execution["slippage_bps"]) < 0
            or execution["cost_bps"] + execution["slippage_bps"] >= 10_000):
        raise ValueError("Invalid signal lag or execution rate")


def run():
    with (ROOT / "config.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    universe = config["universe"]
    cash_ticker = config["risk_free_ticker"]
    tickers = universe + [cash_ticker]
    if len(set(tickers)) != len(tickers):
        raise ValueError("ETF symbols in the configuration must be unique")
    dates = {name: pd.Timestamp(date) for name, date in config["dates"].items()}
    warmup, start, is_end, end = (dates[name] for name in ("warmup_start", "backtest_start", "is_end", "end"))
    if not warmup < start <= is_end < end:
        raise ValueError("Invalid warmup, IS, or OOS boundaries")
    model = config["model"]
    execution = config["execution"]
    validate_settings(model, execution, len(universe))

    prices, fetched_at, fingerprint = load_prices(tickers, warmup, end)
    opens, closes, all_returns = total_return_prices(prices)
    cash_returns = all_returns[cash_ticker]
    market = (opens[universe], closes[universe], all_returns[universe])
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}")
    print(f"DATA_SHA256: {fingerprint}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC, forward-chained total return "
          "using yfinance ex-date cash distributions")

    print("ROBUSTNESS (IS only, predeclared settings)")
    is_market = tuple(frame.loc[:is_end] for frame in market)
    is_cash_returns = cash_returns.loc[:is_end]
    trials = 0
    for variant in config["robustness_is"]:
        name = variant["name"]
        cost_multiplier = variant.get("cost_multiplier", 1.0)
        variant_model = {**model, **{key: variant[key] for key in model if key in variant}}
        variant_execution = {
            **execution, "cost_bps": execution["cost_bps"] * cost_multiplier,
            "slippage_bps": execution["slippage_bps"] * cost_multiplier,
        }
        validate_settings(variant_model, variant_execution, len(universe))
        daily_results = simulate(*is_market, start, variant_model, variant_execution)
        print(f"  {name}: {json.dumps(metrics(daily_results, is_cash_returns), allow_nan=False)}")
        trials += 1

    daily_results = simulate(*market, start, model, execution)
    trials += 1
    benchmark_results = simulate(*market, start, model, execution, equal=True)
    official = period_results(daily_results, cash_returns, is_end)
    benchmark = {
        "name": "Monthly equal-weight historical SPDR sector ETF universe",
        **period_results(benchmark_results, cash_returns, is_end),
    }
    if min(official[name]["n_trades"] for name in ("is", "oos")) <= 0:
        raise RuntimeError("The official simulation must contain fills in both segments")
    result_index = daily_results.index
    data_range = {
        "warmup_start": prices.index[0].date().isoformat(),
        "start": result_index[0].date().isoformat(),
        "is_end": result_index[result_index <= is_end][-1].date().isoformat(),
        "oos_start": result_index[result_index > is_end][0].date().isoformat(),
        "end": result_index[-1].date().isoformat(),
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for name in ("is", "oos", "full"):
        print(f"{name.upper()}: {json.dumps(official[name], allow_nan=False)}")
        print(f"{name.upper()} BENCHMARK: {json.dumps(benchmark[name], allow_nan=False)}")
    result = {"strategy": config["strategy"], "data_range": data_range,
              **official, "benchmark": benchmark}
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    signal.alarm(14 * 60)
    # Tiny monthly optimizations are faster and more reproducible on one BLAS thread.
    with threadpool_limits(limits=1, user_api="blas"):
        run()

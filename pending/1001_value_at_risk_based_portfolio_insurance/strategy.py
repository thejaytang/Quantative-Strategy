"""Walk-forward, no-leverage portfolio insurance research for C417.

Data source: Yahoo Finance via yfinance (Apache-2.0), SPY and BIL daily bars
https://github.com/ranaroussi/yfinance
https://finance.yahoo.com/quote/SPY/history/
https://finance.yahoo.com/quote/BIL/history/
FRED DGS3MO, U.S. public domain with citation requested:
https://fred.stlouisfed.org/series/DGS3MO
H.15 publication schedule: https://www.federalreserve.gov/releases/h15/

Peyman Alipour and Ali Foroush Bastani (2023), Value-at-Risk-Based Portfolio
Insurance: Performance Evaluation and Benchmarking Against CPPI in a
Markov-Modulated Regime-Switching Market (CC BY 4.0).
https://arxiv.org/abs/2305.12539
https://arxiv.org/pdf/2305.12539
https://creativecommons.org/licenses/by/4.0/

Implementation references (no copied code):
statsmodels Markov regression tutorial (BSD-3-Clause):
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
AssetManagementToolkit (no explicit license found):
https://github.com/nutdnuy/AssetManagementToolkit
https://raw.githubusercontent.com/nutdnuy/AssetManagementToolkit/main/src/asset_management_toolkit/allocation/cppi.py
edgetrader CPPI tutorial (no explicit license found):
https://github.com/edgetrader/constant-proportion-portfolio-insurance
PyInsurance and MeridianAlgo examples (MIT):
https://pypi.org/project/pyinsurance/1.1.5/
https://pypi.org/project/meridianalgo/7.1.0/
"""

import json
import warnings
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression


SESSIONS_PER_YEAR = 252
DAYS_PER_YEAR = 365.25
SESSION_FRACTION_OF_DAY = 6.5 / 24


# --- DATA FETCH (network) ---
def fetch_data(config):
    from tempfile import TemporaryDirectory

    import requests
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)

    universe = config["universe"]
    start = config["data_start"]
    end = config["end"]
    yahoo_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    tables, timestamps = {}, {}
    sources = [
        ("yahoo", universe["equity"]),
        ("yahoo", universe["excess_reference"]),
        ("fred", universe["cash_rate"]),
    ]
    with TemporaryDirectory(prefix="fetch-", dir=cache) as staging:
        staging = Path(staging)
        yf.set_tz_cache_location(str(staging / "yfinance"))
        for source, name in sources:
            snapshot = cache / f"{source}_{name}_{start}_{end}.csv"
            if not snapshot.exists():
                if source == "yahoo":
                    table = yf.Ticker(name).history(
                        start=start, end=yahoo_end, interval="1d", auto_adjust=False,
                        actions=True, repair=False, timeout=15,
                    )
                    if table.empty:
                        raise RuntimeError(f"Yahoo returned no history for {name}")
                    payload = table.to_csv().encode("utf-8")
                else:
                    response = requests.get(
                        "https://fred.stlouisfed.org/graph/fredgraph.csv",
                        params={"id": name, "cosd": start, "coed": end},
                        timeout=(10, 30),
                        allow_redirects=False,
                    )
                    response.raise_for_status()
                    if response.status_code != 200:
                        raise RuntimeError(f"FRED returned HTTP {response.status_code}")
                    payload = response.content
                    header = payload.splitlines()[0].decode("utf-8") if payload else ""
                    if name not in header.split(","):
                        raise RuntimeError(f"FRED did not return a CSV for {name}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                pending = staging / snapshot.name
                pending.write_bytes(f"# fetched_at={fetched_at}\n".encode("utf-8") + payload)
                pending.replace(snapshot)

            header, payload = snapshot.read_bytes().split(b"\n", 1)
            prefix = b"# fetched_at="
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {snapshot}")
            timestamps[name] = datetime.fromisoformat(header[len(prefix):].decode("utf-8"))
            tables[name] = pd.read_csv(BytesIO(payload))
    return tables, timestamps
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Signal:
    close_row: int
    tail_log_return: float
    fallback: bool


def validate_config(config):
    universe = config["universe"]
    if universe["equity"] != "SPY" or universe["excess_reference"] != "BIL":
        raise ValueError("This specification uses SPY as equity and BIL as excess reference")
    if universe["cash_rate"] != "DGS3MO":
        raise ValueError("This specification uses the DGS3MO investment-basis yield")
    dates = [pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "end")]
    if any(left >= right for left, right in zip(dates, dates[1:])):
        raise ValueError("Config dates must satisfy data_start < backtest_start < is_end < end")
    if config["initial_capital"] <= 0 or not 0 < config["floor_fraction"] <= 1:
        raise ValueError("Invalid initial capital or terminal floor fraction")
    if not 0 < config["max_equity_weight"] <= 1:
        raise ValueError("Equity weight cap must be in (0, 1]")
    if config["lookback_sessions"] < 60 or not 1 <= config["var_horizon_sessions"] <= 252:
        raise ValueError("Need at least 60 fit sessions and a VaR horizon of 1–252 sessions")
    if config["signal_lag_sessions"] < 1 or config["rate_publication_lag_sessions"] < 2:
        raise ValueError("Minimum lags are one session for signals and two for FRED releases")
    if config["max_rate_age_calendar_days"] < 1:
        raise ValueError("Maximum rate age must be positive")
    if not 0 < config["tail_probability"] < 0.5:
        raise ValueError("The lower-tail probability must be in (0, 0.5)")
    fee, slippage = config["fee_bps"], config["slippage_bps"]
    if min(fee, slippage) < 0 or fee + slippage >= 10_000:
        raise ValueError("Fee and slippage must be nonnegative and sum to less than 10000 bps")


def parse_prices(raw):
    prices = raw.set_index(pd.to_datetime(raw["Date"].str[:10])).sort_index()
    if not prices.index.is_unique or prices.index.hasnans:
        raise ValueError("Price sessions must have unique valid dates")
    prices = prices[["Open", "Close", "Dividends"]].rename(
        columns={"Open": "open", "Close": "close", "Dividends": "distribution"}
    )
    # Capital gains are a separate cash event when Yahoo supplies that field.
    if "Capital Gains" in raw:
        gains = raw.set_index(pd.to_datetime(raw["Date"].str[:10]))["Capital Gains"]
        prices["distribution"] += gains
    if not np.isfinite(prices.to_numpy()).all() or (prices[["open", "close"]] <= 0).any().any():
        raise ValueError("Incomplete or nonpositive Yahoo prices")
    if (prices["distribution"] < 0).any():
        raise ValueError("Unexpected negative distribution in Yahoo data")
    prices["return"] = (prices["close"] + prices["distribution"]) / prices["close"].shift() - 1
    return prices


def prepare_market(tables, config):
    universe = config["universe"]
    market = parse_prices(tables[universe["equity"]])
    reference = parse_prices(tables[universe["excess_reference"]])
    rate_name = universe["cash_rate"]
    raw_rates = tables[rate_name]
    rate_dates = pd.to_datetime(raw_rates.iloc[:, 0])
    rates = pd.Series(pd.to_numeric(raw_rates[rate_name], errors="coerce").to_numpy(), index=rate_dates)
    rates = rates.dropna().sort_index() / 100
    if rates.empty or not rates.index.is_unique or not np.isfinite(rates).all() or (rates <= -1).any():
        raise ValueError("Invalid FRED rate observations")

    sessions = market.index
    lag = config["rate_publication_lag_sessions"]
    cutoffs = pd.Series(sessions, index=sessions).shift(lag)
    rate_rows = rates.index.searchsorted(cutoffs, side="right") - 1
    usable = cutoffs.notna().to_numpy() & (rate_rows >= 0)
    market["rate_date"] = pd.NaT
    market.loc[usable, "rate_date"] = rates.index[rate_rows[usable]]
    market["cash_log_rate"] = np.log1p(market["rate_date"].map(rates))
    market["equity_log_return"] = np.log1p(market["return"])
    market["reference_return"] = reference["return"].reindex(sessions)

    first = sessions.searchsorted(pd.Timestamp(config["backtest_start"]))
    last = sessions.searchsorted(pd.Timestamp(config["end"]), side="right") - 1
    if first < config["lookback_sessions"] + config["signal_lag_sessions"] or first >= last:
        raise ValueError("Missing prehistory or insufficient backtest sessions")
    if ((sessions[first] - pd.Timestamp(config["backtest_start"])).days > 7
            or (pd.Timestamp(config["end"]) - sessions[last]).days > 7):
        raise ValueError("Yahoo sample does not cover the configured dates")
    market = market.iloc[:last + 1].copy()
    expected_sessions = reference.loc[sessions[first]:sessions[last]].index
    if not expected_sessions.equals(sessions[first:last + 1]):
        raise ValueError("SPY and BIL sessions differ on the evaluation interval")
    checks = market.iloc[first - config["signal_lag_sessions"]:]
    rate_age = (checks.index - checks["rate_date"]).dt.days
    if checks["rate_date"].isna().any() or (rate_age > config["max_rate_age_calendar_days"]).any():
        raise ValueError("Missing or stale cash rate in the evaluation period")
    if (checks["rate_date"] > cutoffs.loc[checks.index]).any():
        raise RuntimeError("A cash rate passed the publication lag too early")
    if not np.isfinite(market["reference_return"].iloc[first:]).all():
        raise ValueError("Missing BIL returns on the evaluation interval")
    return market, first


def occupation_probabilities(filtered, transition, horizon, delay):
    """Return probabilities for 0 through horizon days in regime 1."""
    mass = np.zeros((2, horizon + 1))
    mass[:, 0] = np.linalg.matrix_power(transition, delay) @ filtered
    for _ in range(horizon):
        incoming = transition @ mass
        mass[0] = incoming[0]
        mass[1, 1:] = incoming[1, :-1]
        mass[1, 0] = 0.0
    probabilities = mass.sum(axis=0)
    return probabilities / probabilities.sum()


def estimate_tail(window, horizon, delay, tail_probability):
    # Scale log returns to percentage points for the likelihood optimization.
    model = MarkovRegression(window * 100, k_regimes=2, trend="c", switching_variance=True)
    fitted = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        warnings.simplefilter("ignore", RuntimeWarning)
        try:
            fitted = model.fit(disp=False, maxiter=100, em_iter=8, cov_type="none")
        except (ValueError, np.linalg.LinAlgError, FloatingPointError):
            pass
    if fitted is not None and fitted.mle_retvals["converged"] and np.isfinite(fitted.llf):
        params = dict(zip(model.param_names, fitted.params))
        means = np.array([params["const[0]"], params["const[1]"]]) / 100
        variances = np.array([params["sigma2[0]"], params["sigma2[1]"]]) / 10_000
        filtered = np.asarray(fitted.filtered_marginal_probabilities)[-1]
        transition = model.regime_transition_matrix(fitted.params)[:, :, 0]
        if (np.isfinite(fitted.params).all() and np.isfinite(filtered).all()
                and np.all(variances > 1e-10) and np.all(transition >= 0)
                and np.allclose(transition.sum(axis=0), 1)):
            probabilities = occupation_probabilities(filtered, transition, horizon, delay)
            state_one_days = np.arange(horizon + 1)
            state_zero_days = horizon - state_one_days
            means = state_zero_days * means[0] + state_one_days * means[1]
            deviations = np.sqrt(state_zero_days * variances[0] + state_one_days * variances[1])

            def centered_cdf(log_return):
                return float(probabilities @ ndtr((log_return - means) / deviations) - tail_probability)

            lower = float(np.min(means + ndtri(tail_probability / 2) * deviations))
            upper = float(np.max(means + ndtri((1 + tail_probability) / 2) * deviations))
            return brentq(centered_cdf, lower, upper), False

    tail = horizon * window.mean() + np.sqrt(horizon) * window.std(ddof=1) * ndtri(tail_probability)
    return float(tail), True


def build_signals(market, first, config):
    dates = market.index
    months = dates.to_period("M")
    returns = market["equity_log_return"].to_numpy()
    lookback = config["lookback_sessions"]
    lag = config["signal_lag_sessions"]
    signals = {}
    for fill_row in range(first, len(dates)):
        if fill_row != first and months[fill_row] == months[fill_row - 1]:
            continue
        close_row = fill_row - lag
        window = returns[close_row + 1 - lookback:close_row + 1]
        if len(window) != lookback or not np.isfinite(window).all():
            raise ValueError(f"Incomplete VaR window ending {dates[close_row].date()}")
        tail, fallback = estimate_tail(
            window, config["var_horizon_sessions"], lag - 1, config["tail_probability"]
        )
        signals[fill_row] = Signal(close_row, tail, fallback)
    return signals


def discounted_floor(terminal_floor, maturity, date, cash_log_rate):
    years_left = max((maturity - date).days, 0) / DAYS_PER_YEAR
    return terminal_floor * np.exp(-cash_log_rate * years_left)


def vbpi_weight(cushion_fraction, loss_fraction, cap):
    if cushion_fraction <= 0:
        return 0.0
    if loss_fraction <= 0:
        return cap
    return min(cap, cushion_fraction / loss_fraction)


def fill_at_open(cash, equity_units, open_price, target_weight, execution_rate):
    equity_value = equity_units * open_price
    value_at_open = cash + equity_value
    target_gap = target_weight * value_at_open - equity_value
    if abs(target_gap) <= value_at_open * 1e-12:
        return cash, equity_units, 0.0
    # Solve for the signed notional that reaches the target after all fees.
    signed_rate = np.copysign(execution_rate, target_gap)
    notional = target_gap / (1 + target_weight * signed_rate)
    cash_after = cash - notional - abs(notional) * execution_rate
    units_after = (equity_value + notional) / open_price
    tolerance = value_at_open * 1e-12
    if cash_after < -tolerance or units_after * open_price < -tolerance:
        raise RuntimeError("Opening fill would cause negative cash or a short position")
    return max(cash_after, 0.0), max(units_after, 0.0), abs(notional) / value_at_open


def backtest(market, first, signals, config, *, use_cppi=False):
    dates = market.index
    rates = market["cash_log_rate"].to_numpy()
    quotes = market[["open", "close", "distribution"]].to_numpy()
    capital = config["initial_capital"]
    cap = config["max_equity_weight"]
    fee_rate = (config["fee_bps"] + config["slippage_bps"]) / 10_000
    lag = config["signal_lag_sessions"]
    horizon = config["var_horizon_sessions"]

    cash, equity_units = capital, 0.0
    close_values = np.full(len(dates), capital)
    daily_results = []
    current_year = None
    for row in range(first, len(dates)):
        date = dates[row]
        open_price, close_price, distribution = quotes[row]
        carried_units = equity_units
        prior_rate = rates[row - 1]
        elapsed_days = (date - dates[row - 1]).days
        cash *= np.exp(prior_rate * (elapsed_days - SESSION_FRACTION_OF_DAY) / DAYS_PER_YEAR)
        turnover = 0.0
        if row in signals:
            signal = signals[row]
            signal_row = signal.close_row
            if row - signal_row != lag or dates[signal_row] >= date:
                raise RuntimeError("A signal is outside the configured execution lag")
            at_signal = close_values[signal_row]
            new_year = date.year != current_year
            if new_year:
                current_year = date.year
                maturity = pd.Timestamp(year=current_year, month=12, day=31)
                terminal_floor = at_signal * config["floor_fraction"]
            present_floor = discounted_floor(terminal_floor, maturity, dates[signal_row], rates[signal_row])
            cushion = max(1 - present_floor / at_signal, 0.0)
            loss_fraction = -np.expm1(signal.tail_log_return - rates[signal_row] * horizon / SESSIONS_PER_YEAR)
            target = vbpi_weight(cushion, loss_fraction, cap)
            if use_cppi:
                if new_year:
                    multiplier = target / cushion if cushion > 0 else 0.0
                target = min(multiplier * cushion, cap)
            cash, equity_units, turnover = fill_at_open(cash, equity_units, open_price, target, fee_rate)

        cash *= np.exp(prior_rate * SESSION_FRACTION_OF_DAY / DAYS_PER_YEAR)
        cash += carried_units * distribution
        close_values[row] = cash + equity_units * close_price
        floor_at_close = discounted_floor(terminal_floor, maturity, date, rates[row])
        daily_results.append((
            close_values[row] / close_values[row - 1] - 1,
            turnover,
            int(turnover > 0),
            close_values[row] < floor_at_close * (1 - 1e-12),
        ))
    return pd.DataFrame(
        daily_results, index=dates[first:], columns=["return", "turnover", "trade", "floor_breach"]
    )


def metrics(daily_results, reference):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2 or not np.isfinite(returns).all() or (returns <= -1).any():
        raise ValueError("Evaluation segment has insufficient or invalid returns")
    excess = returns - reference.loc[daily_results.index].to_numpy()
    values = np.r_[1.0, np.cumprod(1 + returns)]
    deviation = returns.std(ddof=1)
    excess_deviation = excess.std(ddof=1)
    years = len(returns) / SESSIONS_PER_YEAR
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(values[-1] ** (1 / years) - 1),
        "ann_vol": float(deviation * annual_scale),
        "sharpe": float(returns.mean() / deviation * annual_scale) if deviation > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_deviation * annual_scale) if excess_deviation > 0 else None,
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(values[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trade"].sum()),
    }


def split_metrics(daily_results, reference, cutoff):
    in_sample = daily_results.index <= cutoff
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def print_json(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False, sort_keys=True)}", flush=True)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    tables, fetched = fetch_data(config)
    print(f"DATA_FETCHED_AT: {max(fetched.values()).isoformat()}", flush=True)
    print_json("DATA_SNAPSHOTS", {name: stamp.isoformat() for name, stamp in fetched.items()})
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC, explicit ex-date cash distributions", flush=True)

    market, first = prepare_market(tables, config)
    cutoff = pd.Timestamp(config["is_end"])
    market_is = market.loc[:cutoff].copy()
    reference_is = market_is["reference_return"]
    print("ROBUSTNESS (IS ONLY)", flush=True)
    combos_tried = 0
    for variant in config["robustness"]:
        case = config | variant
        validate_config(case)
        signals = build_signals(market_is, first, case)
        results = backtest(market_is, first, signals, case)
        combos_tried += 1
        print_json(variant["label"], {
            "tail_probability": case["tail_probability"],
            "execution_bps": case["fee_bps"] + case["slippage_bps"],
            **metrics(results, reference_is),
            "floor_breach_days": int(results["floor_breach"].sum()),
            "fit_fallbacks": sum(signal.fallback for signal in signals.values()),
        })

    official_signals = build_signals(market, first, config)
    daily_results = backtest(market, first, official_signals, config)
    benchmark = backtest(market, first, official_signals, config, use_cppi=True)
    combos_tried += 1
    reference = market["reference_return"]
    periods = split_metrics(daily_results, reference, cutoff)
    benchmark_periods = split_metrics(benchmark, reference, cutoff)
    if periods["is"]["n_trades"] == 0 or periods["oos"]["n_trades"] == 0:
        raise RuntimeError("The configured strategy needs actual fills in both periods")
    print(f"PARAM_COMBOS_TRIED: {combos_tried}", flush=True)
    for label in ("is", "oos", "full"):
        print_json(label.upper(), periods[label])
        print_json(f"CPPI_{label.upper()}", benchmark_periods[label])
    print_json("INSURANCE_DIAGNOSTICS", {
        "n_monthly_signals": len(official_signals),
        "fit_fallbacks": sum(signal.fallback for signal in official_signals.values()),
        "vbpi_floor_breach_days": int(daily_results["floor_breach"].sum()),
        "cppi_floor_breach_days": int(benchmark["floor_breach"].sum()),
    })
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        **periods,
        "benchmark": benchmark_periods["full"],
    })


if __name__ == "__main__":
    main()

"""C443. Monthly SPY allocation with a utility-weighted discount rate.

Paper: Portfolio Time Consistency and Utility Weighted Discount Rates,
Oumar Mbodji and Traian A. Pirvu (2023), https://arxiv.org/abs/2402.05113
Paper license: arXiv perpetual non-exclusive distribution license.
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Read-only implementation references (MIT, no code copied):
- financialkit, https://github.com/cpoli/financialkit
  https://pypi.org/project/financialkit/
  https://cpoli.github.io/financialkit/_modules/financialkit/portfolio/systems/growth.html
- merton-hjb-solver, https://github.com/pratycodes/merton-hjb-solver

Data source: Yahoo Finance (yfinance, SPY and BIL) and FRED (TB3MS).
"""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.sparse import csr_matrix


# --- DATA FETCH (network) ---
def fetch_data(config):
    from datetime import datetime, timezone
    from io import BytesIO
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    import requests
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)

    def cached_csv(filename, download, parse):
        path = cache / filename
        if path.exists():
            header, _, body = path.read_bytes().partition(b"\n")
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            stamp = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode())
            return parse(BytesIO(body)), stamp

        body = download()
        stamp = datetime.now(timezone.utc)
        table = parse(BytesIO(body))
        with NamedTemporaryFile(dir=cache, delete=False) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(f"# fetched_at={stamp.isoformat()}\n".encode())
            temporary_file.write(body)
        temporary_path.replace(path)
        return table, stamp

    universe = config["universe"]
    tickers = [universe["equity"], universe["sharpe_reference"]]
    rate_series = universe["cash_rate_series"]
    if any(not ticker.isascii() or not ticker.isalpha() for ticker in tickers):
        raise ValueError("Expected two alphabetic ETF tickers")
    if rate_series != "TB3MS":
        raise ValueError("The cash conversion requires the TB3MS discount-basis series")
    start = pd.Timestamp(config["dates"]["warmup_start"]).date().isoformat()
    end = (pd.Timestamp(config["dates"]["end"]) + pd.Timedelta(days=1)).date().isoformat()

    def download_prices():
        with TemporaryDirectory(dir=cache) as connection_cache:
            yf.set_tz_cache_location(connection_cache)
            prices = yf.download(
                tickers, start=start, end=end, auto_adjust=False, actions=True,
                repair=False, progress=False, threads=False, timeout=12,
            )
        if prices.empty or prices["Close"][tickers].isna().all().any():
            raise RuntimeError("Yahoo Finance did not return price histories for both ETFs")
        # Yahoo's chart payload is JSON. Preserve the yfinance table as CSV before processing.
        return prices.to_csv().encode("utf-8")

    def parse_prices(csv):
        return pd.read_csv(csv, header=[0, 1], index_col=0, parse_dates=[0])

    def download_rates():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={rate_series}"
        with requests.get(url, timeout=(5, 15), allow_redirects=False) as response:
            response.raise_for_status()
            return response.content

    def parse_rates(csv):
        table = pd.read_csv(csv, index_col=0, parse_dates=[0], na_values=["."])
        if rate_series not in table.columns or table[rate_series].isna().all():
            raise ValueError("FRED returned an invalid TB3MS CSV")
        return table

    price_name = f"yahoo_{'_'.join(tickers)}_{start}_{end}.csv"
    prices, prices_stamp = cached_csv(price_name, download_prices, parse_prices)
    rates, rates_stamp = cached_csv(f"fred_{rate_series}.csv", download_rates, parse_rates)
    return prices, rates, {"yahoo": prices_stamp, "fred": rates_stamp}
# --- END DATA FETCH ---


def prepare_market(raw_prices, raw_rates, config):
    equity = raw_prices.xs(config["universe"]["equity"], level=1, axis=1).sort_index()
    reference = raw_prices.xs(config["universe"]["sharpe_reference"], level=1, axis=1)
    reference = reference.reindex(equity.index)
    market = pd.DataFrame(index=equity.index)
    market["open"] = equity["Open"]
    market["close"] = equity["Close"]
    market["distribution"] = equity["Dividends"] + equity.get("Capital Gains", 0.0)
    reference_distribution = reference["Dividends"] + reference.get("Capital Gains", 0.0)
    market["reference_return"] = (
        (reference["Close"] + reference_distribution) / reference["Close"].shift() - 1
    )
    market["equity_log_return"] = np.log(
        (market["close"] + market["distribution"]) / market["close"].shift()
    )
    market["calendar_days"] = market.index.to_series().diff().dt.days

    execution = config["execution"]
    release_lag = execution["publication_lag_days_after_month_end"]
    if release_lag < 20:
        raise ValueError("Keep at least 20 calendar days after the TB3MS observation month")
    discount_rates = raw_rates[config["universe"]["cash_rate_series"]].dropna().sort_index()
    available_at = discount_rates.index + pd.offsets.MonthEnd(0) + pd.Timedelta(days=release_lag)
    # A 91-day bill quoted on a 360-day bank-discount basis has price 1 - d*91/360.
    cash_rate = -np.log1p(-discount_rates.to_numpy() / 100 * 91 / 360) * 365 / 91
    rate_frame = pd.DataFrame({"rate_available_at": available_at, "cash_rate": cash_rate})
    known_rates = pd.merge_asof(
        market.index.to_frame(index=False, name="session"), rate_frame,
        left_on="session", right_on="rate_available_at", direction="backward",
    ).set_index("session")
    market["cash_rate"] = known_rates["cash_rate"]
    market["overnight_rate"] = known_rates["cash_rate"].shift()
    market["rate_available_at"] = known_rates["rate_available_at"]

    last_session = pd.Timestamp(config["dates"]["end"])
    market = market.loc[:last_session]
    price_columns = ["open", "close", "distribution"]
    if (
        market.empty or market.index.has_duplicates
        or not np.isfinite(market[price_columns].to_numpy()).all()
        or (market[["open", "close"]] <= 0).any().any()
        or not np.isfinite(market["reference_return"].iloc[1:]).all()
        or not np.isfinite(market[["cash_rate", "equity_log_return"]].iloc[1:]).all().all()
        or last_session - market.index[-1] > pd.Timedelta(days=7)
        or market.index[-1] - market["rate_available_at"].iloc[-1] > pd.Timedelta(days=62)
    ):
        raise ValueError("Incomplete or invalid market data for the configured dates")
    return market


def tilted_transition(log_prices, volatility, drift, dt):
    """Three-point normal quadrature with linear interpolation in log price."""
    spacing = log_prices[1] - log_prices[0]
    shocks = np.sqrt(3 * dt) * np.array([-1, 0, 1])
    next_prices = log_prices[:, None] + drift[:, None] * dt + volatility[:, None] * shocks
    fractional_nodes = np.clip(
        (next_prices - log_prices[0]) / spacing, 0, len(log_prices) - 1,
    )
    left = np.minimum(fractional_nodes.astype(int), len(log_prices) - 2)
    fraction = fractional_nodes - left
    masses = np.array([1, 4, 1]) / 6
    probabilities = np.r_[((1 - fraction) * masses).ravel(), (fraction * masses).ravel()]
    rows = np.tile(np.repeat(np.arange(len(log_prices)), len(masses)), 2)
    columns = np.r_[left.ravel(), (left + 1).ravel()]
    return csr_matrix((probabilities, (rows, columns)), shape=(len(log_prices), len(log_prices)))


def equity_weight(realized_volatility, cash_rate, model):
    """Approximate paper equations (5.15), (5.17), and (9.42)–(9.44)."""
    gamma = model["utility_exponent"]
    inverse_aversion = 1 / (1 - gamma)
    premium = model["equity_risk_premium"]
    points = model["state_points"]
    steps = model["time_steps"]
    horizon = model["horizon_years"]
    dt = horizon / steps
    log_limit = model["log_price_limit"]
    log_prices = np.linspace(-log_limit, log_limit, points)
    initial_volatility = np.clip(realized_volatility, model["volatility_floor"], model["volatility_cap"])
    volatility = np.clip(
        initial_volatility * np.exp(model["volatility_elasticity"] * log_prices),
        model["volatility_floor"], model["volatility_cap"],
    )
    theta = premium / volatility
    drift = cash_rate + inverse_aversion * premium - volatility**2 / 2
    transition = tilted_transition(log_prices, volatility, drift, dt)
    reaction = inverse_aversion * gamma * (cash_rate + inverse_aversion * theta**2 / 2)

    elapsed = np.arange(steps + 1) * dt
    hyperbolic_a, hyperbolic_b = model["hyperbolic_a"], model["hyperbolic_b"]
    exponential_rate = model["exponential_rate"]
    discount = np.exp(-exponential_rate * elapsed) * (1 + hyperbolic_a * elapsed) ** (
        -hyperbolic_b / hyperbolic_a
    )
    discount_rate = exponential_rate + hyperbolic_b / (1 + hyperbolic_a * elapsed)

    value = np.ones(points)
    # Columns carry conditional discount moments from the next grid time to each future maturity.
    moments = value[:, None]
    for remaining in range(1, steps + 1):
        if hyperbolic_b == 0:
            weighted_rate = exponential_rate
        else:
            continuation = transition @ moments
            maturity_weights = dt * discount[1:remaining + 1]
            maturity_weights[-1] = (1 + dt / 2) * discount[remaining]  # Terminal flow plus bequest.
            denominator = continuation @ maturity_weights
            numerator = continuation @ (maturity_weights * discount_rate[1:remaining + 1])
            weighted_rate = np.full(points, discount_rate[0])
            for _ in range(model["fixed_point_steps"]):
                multiplier = np.exp(dt * (reaction - inverse_aversion * gamma * weighted_rate))
                updated_rate = (dt / 2 * discount_rate[0] + multiplier * numerator) / (
                    dt / 2 + multiplier * denominator
                )
                if np.max(np.abs(updated_rate - weighted_rate)) <= model["fixed_point_tolerance"]:
                    weighted_rate = updated_rate
                    break
                weighted_rate = updated_rate
            else:
                raise ArithmeticError("The utility-weighted discount fixed point did not converge")
            if not np.all((weighted_rate >= discount_rate[remaining] - 1e-12)
                          & (weighted_rate <= discount_rate[0] + 1e-12)):
                raise ArithmeticError("The utility-weighted rate exceeded the paper's bounds")
            multiplier = np.exp(dt * (reaction - inverse_aversion * gamma * weighted_rate))
            moments = np.column_stack((np.ones(points), multiplier[:, None] * continuation))

        # Keep the PDE reaction (5.15) distinct from the utility moment reaction (9.42).
        step_growth = np.exp(dt * (reaction - inverse_aversion * weighted_rate))
        value = dt / 2 + step_growth * (transition @ (value + dt / 2))

    center = points // 2
    log_step = log_prices[center + 1] - log_prices[center]
    hedge = (value[center + 1] - value[center - 1]) / (2 * log_step * value[center])
    myopic = inverse_aversion * premium / volatility[center]**2
    return float(np.clip(myopic + hedge, 0, 1))


def scheduled_weights(market, start, config, model):
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    if lag < 1 or model["state_points"] < 3 or model["state_points"] % 2 != 1:
        raise ValueError("Use a positive signal lag and an odd grid with a center and neighbors")
    volatility = market["equity_log_return"].rolling(model["volatility_lookback"]).std()
    volatility *= math.sqrt(execution["sessions_per_year"])
    signal_weights = pd.Series(index=market.index, dtype=float)
    eligible = market.loc[start:].index
    # At the close, the first session of the month is already observable.
    months = eligible.to_period("M")
    for session in eligible[~months.duplicated()]:
        if not np.isfinite(volatility.at[session]):
            raise ValueError(f"Insufficient volatility warm-up at {session.date()}")
        signal_weights.at[session] = equity_weight(
            volatility.at[session], market.at[session, "cash_rate"], model,
        )
    return signal_weights.shift(lag).loc[start:]


def simulate(market, fill_weights, execution):
    cost = (execution["costs_bps"] + execution["slippage_bps"]) / 10_000
    if min(execution["costs_bps"], execution["slippage_bps"]) < 0 or cost >= 1:
        raise ValueError("Invalid friction in basis points")
    shares, cash, prior_value = 0.0, 1.0, 1.0
    rows = []
    for day, target in zip(market.itertuples(), fill_weights, strict=True):
        dividend = shares * day.distribution  # Entitlement from the previous close.
        cash *= math.exp(day.overnight_rate * day.calendar_days / 365)
        opening_equity = shares * day.open
        opening_value = opening_equity + cash
        trade_value = 0.0
        if math.isfinite(target):
            gap = target * opening_value - opening_equity
            trade_value = gap / (1 + math.copysign(cost * target, gap))
            trade_value = min(max(trade_value, -opening_equity), cash / (1 + cost))
            if abs(trade_value) > 1e-12 * opening_value:
                cash -= trade_value + cost * abs(trade_value)
                shares = (opening_equity + trade_value) / day.open
                if cash < -1e-12 * opening_value or shares < 0:
                    raise ArithmeticError("Negative cash or shares after the opening fill")
                cash = max(cash, 0.0)  # Remove round-off after an all-cash purchase.
            else:
                trade_value = 0.0

        cash += dividend
        close_value = shares * day.close + cash
        rows.append((close_value / prior_value - 1, abs(trade_value) / opening_value, int(trade_value != 0)))
        prior_value = close_value
    return pd.DataFrame(rows, index=market.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference, sessions_per_year):
    returns = daily_results["return"]
    curve = (1 + returns).cumprod()
    peaks = curve.cummax().clip(lower=1)
    excess = returns - reference
    annualizer = math.sqrt(sessions_per_year)
    daily_volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(curve.iloc[-1] ** (sessions_per_year / len(returns)) - 1),
        "ann_vol": float(daily_volatility * annualizer),
        "sharpe": float(returns.mean() / daily_volatility * annualizer) if daily_volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility > 0 else None,
        "max_drawdown": float((curve / peaks - 1).min()),
        "total_return": float(curve.iloc[-1] - 1),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates, execution = config["dates"], config["execution"]
    warmup, start, split, end = (pd.Timestamp(dates[key]) for key in ("warmup_start", "start", "oos_start", "end"))
    if not warmup < start < split <= end:
        raise ValueError("Expected warm-up start < sample start < OOS start <= end")
    raw_prices, raw_rates, fetched_at = fetch_data(config)
    print(f"DATA_FETCHED_AT: {max(fetched_at.values()).isoformat()}")
    print("SOURCE_FETCHED_AT: " + ", ".join(f"{name}={stamp.isoformat()}" for name, stamp in fetched_at.items()))
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit ex-date cash distributions")

    market = prepare_market(raw_prices, raw_rates, config)
    model = config["model"]
    sessions_per_year = execution["sessions_per_year"]
    reference = market["reference_return"]
    in_sample_market = market.loc[market.index < split]
    in_sample_dates = in_sample_market.loc[start:].index
    if len(in_sample_dates) < 2 or (market.index >= split).sum() < 2:
        raise ValueError("IS and OOS must each have at least two sessions")

    robustness = config["robustness"]
    variants = [("default", model)]
    variants.extend(
        (f"lookback_{length}", {**model, "volatility_lookback": length})
        for length in robustness["lookbacks"]
    )
    variants.extend([
        ("exponential_discount", {
            **model, "hyperbolic_b": 0,
            "exponential_rate": model["exponential_rate"] + model["hyperbolic_b"],
        }),
        ("refined_grid", {
            **model, "time_steps": robustness["refined_time_steps"],
            "state_points": robustness["refined_state_points"],
        }),
    ])

    print("ROBUSTNESS: IS only, default fixed before the backtest")
    trials = set()
    for label, parameters in variants:
        weights = scheduled_weights(in_sample_market, start, config, parameters)
        result = simulate(in_sample_market.loc[start:], weights, execution)
        trials.add(tuple(sorted(parameters.items())))
        if label == "default":
            default_weights = weights
            default_is = result
        summary = metrics(result, reference.loc[in_sample_dates], sessions_per_year)
        shift_bps = (weights - default_weights).abs().mean() * 10_000
        print(f"  {label}: mean absolute target difference {shift_bps:.4f} bps | {json.dumps(summary)}")

    fill_weights = scheduled_weights(market, start, config, model)
    history = market.loc[start:]
    official = simulate(history, fill_weights, execution)
    official_is = official.loc[official.index < split]
    pd.testing.assert_series_equal(default_weights, fill_weights.loc[in_sample_dates])
    pd.testing.assert_frame_equal(default_is, official_is)
    benchmark_weights = pd.Series(np.nan, index=history.index)
    benchmark_weights.iloc[0] = 1.0
    benchmark = simulate(history, benchmark_weights, execution)
    equity = config["universe"]["equity"]

    periods = {"is": official_is, "oos": official.loc[official.index >= split], "full": official}
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(history.index[0].date()), "end": str(history.index[-1].date())},
    }
    for period, daily_results in periods.items():
        dates_in_period = daily_results.index
        results[period] = metrics(daily_results, reference.loc[dates_in_period], sessions_per_year)
        print(f"{period.upper()} {dates_in_period[0].date()} to {dates_in_period[-1].date()}: {json.dumps(results[period])}")
        if period == "full":
            results["benchmark"] = {
                "ticker": equity, **metrics(benchmark, reference.loc[dates_in_period], sessions_per_year),
            }
            print(f"BENCHMARK {equity} buy and hold: {json.dumps(results['benchmark'])}")
    if results["full"]["n_trades"] == 0:
        raise RuntimeError("The official configuration produced zero fills")
    print("LOOK_AHEAD_CHECK: IS signals and daily results match the run on the IS-only prefix")
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

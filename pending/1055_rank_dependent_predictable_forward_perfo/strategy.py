"""C495. Predictable rank-dependent utility for monthly SPY and cash allocation.

Paper: Rank-Dependent Predictable Forward Performance Processes,
Bahman Angoshtari and Shida Duan (2024), https://arxiv.org/abs/2403.16228
arXiv perpetual non-exclusive license: https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Implementation references, read for ideas only:
- Cui et al. CPT/ADMM package, MIT, https://github.com/INFORMSJoC/2023.0243
- Stanford CVX Group CPT optimizer, no stated code license, https://github.com/cvxgrp/cptopt

Data source: Yahoo Finance (yfinance, SPY and BIL) and FRED (DGS3MO).
"""

from collections import deque
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
import yaml


# --- DATA FETCH (network) ---
def fetch_data(config):
    from datetime import datetime, timezone
    from io import BytesIO
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    from curl_cffi.requests import Session
    import yfinance as yf

    class PublicDataSession(Session):
        def request(self, method, url, *args, **kwargs):
            allowed = (
                "https://query1.finance.yahoo.com/v8/finance/chart/",
                "https://query2.finance.yahoo.com/v8/finance/chart/",
                "https://fred.stlouisfed.org/graph/fredgraph.csv",
            )
            if method.upper() != "GET" or not url.startswith(allowed):
                # yfinance can proceed without cookies for the public chart endpoint.
                raise ConnectionError("Only public Yahoo chart and FRED CSV downloads are enabled")
            kwargs["allow_redirects"] = False
            return super().request(method, url, *args, **kwargs)

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    universe = config["universe"]
    tickers = [universe["equity"], universe["sharpe_reference"]]
    series = universe["cash_rate_series"]
    dates = config["dates"]
    start = pd.Timestamp(dates["warmup_start"])
    end = pd.Timestamp(dates["end"])
    end_exclusive = end + pd.Timedelta(days=1)
    rate_start = start - pd.Timedelta(days=config["execution"]["rate_publication_lag_days"] + 30)

    def read_or_fetch(filename, download, parse):
        path = cache / filename
        if path.exists():
            header, _, payload = path.read_bytes().partition(b"\n")
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            stamp = datetime.fromisoformat(header.removeprefix(b"# fetched_at=").decode())
            return parse(BytesIO(payload)), stamp

        payload = download()
        stamp = datetime.now(timezone.utc)
        table = parse(BytesIO(payload))
        with NamedTemporaryFile(dir=cache, delete=False) as output:
            output.write(f"# fetched_at={stamp.isoformat()}\n".encode())
            output.write(payload)
        Path(output.name).replace(path)
        return table, stamp

    def download_prices():
        with TemporaryDirectory(dir=cache) as connections, PublicDataSession(impersonate="chrome") as session:
            yf.set_tz_cache_location(connections)
            prices = yf.download(
                tickers, start=start.date().isoformat(), end=end_exclusive.date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                threads=False, progress=False, timeout=15, session=session,
            )
        if prices.empty or prices["Close"][tickers].isna().all().any():
            raise RuntimeError("Yahoo Finance did not supply both ETF price histories")
        # The upstream chart payload is JSON. Cache the yfinance table as CSV as delivered.
        return prices.to_csv().encode()

    def download_rates():
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
        params = {"id": series, "cosd": rate_start.date().isoformat(), "coed": end.date().isoformat()}
        with PublicDataSession(impersonate="chrome") as session:
            response = session.get(url, params=params, timeout=20)
            if response.status_code != 200:
                raise RuntimeError(f"FRED CSV returned HTTP {response.status_code}")
            return response.content

    def parse_rates(payload):
        table = pd.read_csv(payload, index_col=0, parse_dates=[0], na_values=["."])
        if series not in table or table[series].notna().sum() == 0:
            raise ValueError("FRED CSV has no observations for the configured series")
        return table

    prices, price_stamp = read_or_fetch(
        f"yahoo_{'_'.join(tickers)}_{start.date()}_{end_exclusive.date()}.csv",
        download_prices, lambda payload: pd.read_csv(payload, header=[0, 1], index_col=0, parse_dates=[0]),
    )
    rates, rate_stamp = read_or_fetch(
        f"fred_{series}_{rate_start.date()}_{end.date()}.csv", download_rates, parse_rates,
    )
    return prices, rates, price_stamp, rate_stamp
# --- END DATA FETCH ---


def prepare_market(prices, rates, config):
    universe = config["universe"]
    equity = prices.xs(universe["equity"], level=1, axis=1).sort_index()
    reference = prices.xs(universe["sharpe_reference"], level=1, axis=1).reindex(equity.index)
    for table in (equity, reference):
        fields = table[["Open", "Close", "Dividends", "Stock Splits"]]
        if not np.isfinite(fields.to_numpy()).all() or (fields[["Open", "Close"]] <= 0).any().any():
            raise ValueError("Missing or invalid price or corporate-action observation")
    if equity["Stock Splits"].ne(0).any():
        raise ValueError("A split appeared in traded SPY history")
    # BIL is only a return reference. Yahoo has already put its OHLC and
    # distributions on the same per-share basis across its reverse split.
    split_gap = (reference["Open"] / reference["Close"].shift()).loc[reference["Stock Splits"].ne(0)]
    if not split_gap.between(0.95, 1.05).all():
        raise ValueError("BIL prices are discontinuous across a split")

    market = equity[["Open", "Close"]].rename(columns={"Open": "open", "Close": "close"}).copy()
    market["distribution"] = equity["Dividends"] + equity.get("Capital Gains", 0.0)
    reference_distribution = reference["Dividends"] + reference.get("Capital Gains", 0.0)
    if (not np.isfinite(market["distribution"]).all() or (market["distribution"] < 0).any()
            or not np.isfinite(reference_distribution).all() or (reference_distribution < 0).any()):
        raise ValueError("Invalid cash distribution")
    market["equity_log_return"] = np.log((market["close"] + market["distribution"]) / market["close"].shift())
    market["reference_return"] = (reference["Close"] + reference_distribution) / reference["Close"].shift() - 1
    market["reference_intraday"] = reference["Close"] / reference["Open"] - 1
    market["calendar_days"] = market.index.to_series().diff().dt.days

    observations = rates[universe["cash_rate_series"]].dropna().sort_index().astype(float)
    lag = pd.Timedelta(days=config["execution"]["rate_publication_lag_days"])
    if lag < pd.Timedelta(days=10) or not np.isfinite(observations).all() or not isinstance(observations.index, pd.DatetimeIndex):
        raise ValueError("Require finite dated rates and a publication buffer of at least ten days")
    releases = pd.DataFrame({
        "observed": observations.index, "available": observations.index + lag,
        "rate": observations.to_numpy() / 100,
    })
    known = pd.merge_asof(market.index.to_frame(index=False, name="session"), releases,
                          left_on="session", right_on="available", direction="backward").set_index("session")
    market["rate"] = known["rate"]
    market["previous_rate"] = known["rate"].shift()

    dates = config["dates"]
    market = market.loc[pd.Timestamp(dates["warmup_start"]):pd.Timestamp(dates["end"])]
    if (market.empty or market.index.has_duplicates
            or (market.index[0] - pd.Timestamp(dates["warmup_start"])).days > 5
            or (pd.Timestamp(dates["end"]) - market.index[-1]).days > 5
            or not np.isfinite(market[["rate", "previous_rate", "reference_return",
                                       "equity_log_return"]].iloc[1:].to_numpy()).all()):
        raise ValueError("Incomplete market observations for the configured sample")
    known = known.reindex(market.index)
    age = known.index.to_series() - known["available"]
    if (age.isna().any() or (age < pd.Timedelta(0)).any() or (age > pd.Timedelta(days=14)).any()
            or not (known["available"] - known["observed"]).eq(lag).all()):
        raise ValueError("Missing, premature or stale FRED observation")
    return market


def decision_weights(size, distortion):
    if not 0.5 <= distortion <= 1.0:
        raise ValueError("Distortion exponent must be between 0.5 and 1")
    survival = np.linspace(1.0, 0.0, size + 1)
    upper = survival**distortion
    lower = (1 - survival)**distortion
    distorted_survival = upper / (upper + lower)**(1 / distortion)
    return -np.diff(distorted_survival)


def optimal_exposure(equity_log_returns, cash_log_return, risk_aversion, weights):
    excess = np.expm1(np.sort(equity_log_returns) - cash_log_return)

    def slope(weight):
        return weights @ (excess * (1 + weight * excess)**(-risk_aversion))

    if slope(0.0) <= 0:
        target = 0.0
    elif slope(1.0) >= 0:
        target = 1.0
    else:
        target = brentq(slope, 0.0, 1.0)
    moment = weights @ (1 + target * excess)**(1 - risk_aversion)
    return target, math.log(moment)


def monthly_targets(market, config):
    model = config["model"]
    horizon = model["horizon_sessions"]
    lookback = model["lookback_sessions"]
    risk_aversion = model["risk_aversion"]
    lag = config["execution"]["signal_lag_sessions"]
    year = config["execution"]["sessions_per_year"]
    if not 0 < risk_aversion < 1 or not lookback >= horizon >= 1 or lag < 1:
        raise ValueError("Require positive horizon and lag, enough history, and CRRA in (0, 1)")
    count = lookback - horizon + 1
    weights = decision_weights(count, model["distortion"])
    returns = market["equity_log_return"].rolling(horizon).sum()
    month_starts = ~market.index.to_period("M").duplicated()
    fills = np.flatnonzero(month_starts & (market.index >= pd.Timestamp(config["dates"]["start"])))
    log_scale = 0.0
    rows = []
    for fill_index in fills:
        signal_index = fill_index - lag
        first_return = signal_index - count + 1
        if first_return < horizon:
            raise ValueError("Insufficient pre-sample history for the first trade")
        scenarios = returns.iloc[first_return:signal_index + 1]
        fill_day = market.index[fill_index]
        signal_day = market.index[signal_index]
        if scenarios.index[-1] != signal_day or signal_day >= fill_day or not np.isfinite(scenarios).all():
            raise ValueError("Invalid causal scenario window")
        cash_log_return = market["rate"].iat[signal_index] * horizon / year
        target, log_moment = optimal_exposure(scenarios.to_numpy(), cash_log_return, risk_aversion, weights)
        # The forward utility scale times the optimal moment equals the previous scale.
        log_scale -= log_moment
        rows.append((fill_day, signal_day, target, log_scale))
    return pd.DataFrame(rows, columns=["fill", "signal", "target", "log_utility_scale"]).set_index("fill")


def opening_trade(positions, cash, price, target, friction):
    equity_value = positions * price
    deployable = equity_value + cash
    difference = target * deployable - equity_value
    if abs(difference) <= deployable * 1e-12:
        return positions, cash, 0.0
    # Solve for the target weight after paying commission and slippage on the trade.
    delta = difference / (1 + math.copysign(target * friction, difference))
    next_cash = cash - delta - abs(delta) * friction
    if next_cash < -deployable * 1e-12:
        raise ArithmeticError("Trade would spend more than the available cash")
    return (equity_value + delta) / price, max(0.0, next_cash), abs(delta)


def simulate(market, scheduled, execution, reinvest=False):
    friction = (execution["costs_bps"] + execution["slippage_bps"]) / 10_000
    payment_lag = pd.Timedelta(days=execution["distribution_cash_lag_days"])
    if not 0 <= friction < 1 or payment_lag <= pd.Timedelta(0):
        raise ValueError("Invalid trade friction or cash distribution lag")

    cash, positions, previous_value = 1.0, 0.0, 1.0
    receivables = deque()
    daily = []
    intraday_days = 6.5 / 24
    columns = ["open", "close", "distribution", "reference_return", "reference_intraday",
               "calendar_days", "previous_rate"]
    for number, row in enumerate(market[columns].itertuples()):
        day, rate = row.Index, row.previous_rate
        # Only shares already held before this open receive the distribution.
        if row.distribution and positions:
            receivables.append((day + payment_lag, positions * row.distribution))
        if number:
            cash *= math.exp(rate * (row.calendar_days - intraday_days) / 365)
        payment = 0.0
        while receivables and receivables[0][0] <= day:
            payment += receivables.popleft()[1]
        cash += payment
        pending = sum(amount for _, amount in receivables)
        opening_value = cash + positions * row.open + pending

        target = scheduled.get(day)
        if reinvest and payment:
            target = 1.0
        amount = 0.0
        if target is not None:
            positions, cash, amount = opening_trade(positions, cash, row.open, target, friction)
        if number:
            cash *= math.exp(rate * intraday_days / 365)
        closing_value = cash + positions * row.close + pending
        if not (cash >= 0 and positions >= 0 and 0 < closing_value < math.inf):
            raise ArithmeticError("Invalid cash, positions or closing value")
        reference = row.reference_return if number else row.reference_intraday
        daily.append((closing_value / previous_value - 1, reference,
                      amount / opening_value, int(amount > 0)))
        previous_value = closing_value
    return pd.DataFrame(daily, index=market.index, columns=["return", "reference", "turnover", "trades"])


def metrics(daily, year):
    returns = daily["return"].to_numpy()
    excess = returns - daily["reference"].to_numpy()
    value = np.r_[1.0, np.cumprod(1 + returns)]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return float(series.mean() / volatility * math.sqrt(year)) if volatility > 0 else None

    return {
        "cagr": float(value[-1]**(year / len(returns)) - 1),
        "ann_vol": float(returns.std(ddof=1) * math.sqrt(year)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(value[-1] - 1),
        "turnover": float(daily["turnover"].mean() * year),
        "n_trades": int(daily["trades"].sum()),
    }


def robustness_cases(config):
    model = config["model"]
    execution = config["execution"]
    checks = config["robustness"]
    for length in checks["lookbacks"]:
        yield f"lookback_{length}", {**config, "model": {**model, "lookback_sessions": length}}
    for distortion in checks["distortions"]:
        yield f"distortion_{distortion}", {**config, "model": {**model, "distortion": distortion}}
    yield "identity_distortion", {**config, "model": {**model, "distortion": 1.0}}
    multiplier = checks["cost_multiplier"]
    yield f"friction_x{multiplier:g}", {**config, "execution": {
        **execution, "costs_bps": execution["costs_bps"] * multiplier,
        "slippage_bps": execution["slippage_bps"] * multiplier,
    }}


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    if config["universe"] != {"equity": "SPY", "sharpe_reference": "BIL", "cash_rate_series": "DGS3MO"}:
        raise ValueError("The model uses a fixed SPY, BIL and DGS3MO universe")
    dates = config["dates"]
    if not dates["warmup_start"] < dates["start"] < dates["oos_start"] <= dates["end"]:
        raise ValueError("Invalid warm-up, IS or OOS dates")

    prices, rates, price_stamp, rate_stamp = fetch_data(config)
    print(f"DATA_FETCHED_AT: {max(price_stamp, rate_stamp).isoformat()}")
    print(f"DATA_SNAPSHOTS: Yahoo={price_stamp.isoformat()} FRED={rate_stamp.isoformat()}")
    market = prepare_market(prices, rates, config)
    print("PRICE_ADJUSTMENT: Yahoo auto_adjust=False; dividend-exclusive opens; ex-date distributions; Yahoo split basis")
    execution = config["execution"]
    year = execution["sessions_per_year"]
    start, cutoff = pd.Timestamp(dates["start"]), pd.Timestamp(dates["oos_start"])
    sample = market.loc[start:]
    is_market = market.loc[market.index < cutoff]
    is_sample = is_market.loc[start:]
    if len(is_sample) < 2 or len(sample) - len(is_sample) < 2:
        raise ValueError("IS and OOS must each contain at least two sessions")

    targets = monthly_targets(market, config)
    official = simulate(sample, targets["target"].to_dict(), execution)
    benchmark = simulate(sample, {sample.index[0]: 1.0}, execution, reinvest=True)
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(sample.index[0].date()), "end": str(sample.index[-1].date()),
                       "oos_start": str(sample.index[len(is_sample)].date())},
    }
    periods = {"is": slice(None, len(is_sample)), "oos": slice(len(is_sample), None), "full": slice(None)}
    for label, period in periods.items():
        results[label] = metrics(official.iloc[period], year)
        comparator = metrics(benchmark.iloc[period], year)
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
        print(f"BENCHMARK_SPY_{label.upper()}: {json.dumps(comparator, allow_nan=False)}")
        if label == "full":
            results["benchmark"] = comparator
    if not results["is"]["n_trades"] or not results["oos"]["n_trades"]:
        raise RuntimeError("The default path must execute trades in both scored periods")

    # Rebuilding the official signals from the truncated prefix must preserve every IS decision.
    pd.testing.assert_frame_equal(targets.loc[targets.index < cutoff], monthly_targets(is_market, config))
    print("LOOKAHEAD_CHECK: lagged closes and open sizing; FRED publication buffer and prior rate; SPY split check and BIL reference continuity; independent IS prefix")
    print("ROBUSTNESS (IS ONLY)")
    trials = 1
    for name, variant in robustness_cases(config):
        weights = monthly_targets(is_market, variant)["target"].to_dict()
        daily = simulate(is_sample, weights, variant["execution"])
        print(f"{name}: {json.dumps(metrics(daily, year), allow_nan=False)}")
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RUN_STATUS: 已回测 · 待审")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

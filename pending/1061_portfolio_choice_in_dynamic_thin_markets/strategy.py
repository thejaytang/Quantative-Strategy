"""Discrete two-investor allocation with market-impact externalities.

Paper: Portfolio Choice In Dynamic Thin Markets: Merton Meets Cournot,
Puru Gupta and Saul D. Jacka, 2023. https://arxiv.org/abs/2309.16047
Full text: https://arxiv.org/pdf/2309.16047
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Author's paper page (license unspecified):
https://gupta-puru.github.io/website/papers/paper1/
Open-source research reference (ideas only, GPL-3.0-or-later):
https://github.com/cvxgrp/cvxportfolio
https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py
https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py
https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE
https://pypi.org/project/cvxportfolio/
Data source: Yahoo Finance via yfinance (SPY, BIL) and FRED (DGS3MO).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear
import yaml


SESSIONS_PER_YEAR = 252
SESSIONS_PER_MONTH = 21
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted OHLC and causal total-return units with ex-date "
    "distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def cached_csv(path, download):
    if path.exists():
        with path.open("rb") as source:
            header = source.readline().decode("ascii").strip()
            payload = source.read()
        prefix = "# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix(prefix))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Fetch timestamp has no timezone in {path}")
        return pd.read_csv(BytesIO(payload)), fetched_at

    payload = download()
    fetched_at = datetime.now(timezone.utc)
    table = pd.read_csv(BytesIO(payload))
    if table.empty:
        raise ValueError(f"Empty download for {path}")
    with NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        staged_path = Path(staged.name)
        try:
            staged.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("ascii"))
            staged.write(payload)
            staged.close()
            staged_path.replace(path)
        finally:
            staged_path.unlink(missing_ok=True)
    return table, fetched_at


def yahoo_csv(yf, symbol, start, stop):
    bars = yf.Ticker(symbol).history(
        start=start, end=stop, interval="1d", auto_adjust=False,
        actions=True, repair=False, timeout=20,
    )
    if bars.empty:
        raise ValueError(f"Yahoo Finance returned no bars for {symbol}")
    # yfinance returns a DataFrame. Serialize it before modifying any field.
    return bars.to_csv(lineterminator="\n").encode("utf-8")


def fred_csv(series, start, end):
    import requests

    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    response = requests.get(
        url, params={"id": series, "cosd": start, "coed": end},
        timeout=(10, 30), allow_redirects=False,
    )
    if response.status_code != 200:
        raise RuntimeError(f"FRED CSV HTTP status: {response.status_code}")
    return response.content


def fetch_raw_tables(config):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    universe = config["universe"]
    dates = config["dates"]
    start, end = dates["history_start"], dates["end"]
    stop = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    tables = {}
    timestamps = []
    roles = ("risky", "excess_return_reference")
    paths = {role: cache_dir / f"yahoo_{universe[role]}_{start}_{end}.csv" for role in roles}
    # yfinance shares one internal cache across both tickers for the life of the process.
    with TemporaryDirectory(dir=cache_dir) as temporary:
        import yfinance as yf

        yf.set_tz_cache_location(temporary)
        yf.config.debug.hide_exceptions = False
        for role in roles:
            tables[role], fetched_at = cached_csv(
                paths[role], lambda: yahoo_csv(yf, universe[role], start, stop),
            )
            timestamps.append(fetched_at)

    series = universe["cash_rate_series"]
    tables["cash_rate"], fetched_at = cached_csv(
        cache_dir / f"fred_{series}_{start}_{end}.csv",
        lambda: fred_csv(series, start, end),
    )
    timestamps.append(fetched_at)
    return tables, max(timestamps)
# --- END DATA FETCH ---


def validate_config(config):
    dates = config["dates"]
    for value in dates.values():
        if pd.Timestamp(value).date().isoformat() != value:
            raise ValueError("Dates must be quoted ISO dates")
    if not dates["history_start"] < dates["backtest_start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("History, evaluation and split dates are out of order")

    universe = config["universe"]
    for key in ("risky", "excess_return_reference"):
        if not re.fullmatch(r"[A-Z]{1,6}", universe[key]):
            raise ValueError(f"Expected a US equity or ETF symbol for {key}")
    if universe["risky"] == universe["excess_return_reference"]:
        raise ValueError("The risky ETF and excess-return reference must differ")
    if universe["cash_rate_series"] != "DGS3MO":
        raise ValueError("Cash conversion requires the DGS3MO investment-basis yield")

    execution = config["execution"]
    for key, minimum in (("signal_lag_sessions", 1), ("cash_publication_lag_days", 2)):
        if type(execution[key]) is not int or execution[key] < minimum:
            raise ValueError(f"Invalid lag for {key}")
    for key in ("commission_bps", "slippage_bps"):
        if not 0 <= execution[key] < 10_000:
            raise ValueError(f"Invalid friction for {key}")

    model = config["model"]
    for key, minimum in (
        ("lookback_sessions", 2), ("liquidity_short_sessions", 1),
        ("planning_horizon_months", 1),
    ):
        if type(model[key]) is not int or model[key] < minimum:
            raise ValueError(f"Invalid window for {key}")
    if model["liquidity_short_sessions"] > model["lookback_sessions"]:
        raise ValueError("The short liquidity window exceeds the long window")
    if not 0 <= model["strategic_strength"] < 0.5:
        raise ValueError("Strategic strength must preserve convergence of best responses")
    for key in ("risk_aversion", "rival_risk_aversion", "adjustment_strength"):
        if not np.isfinite(model[key]) or model[key] <= 0:
            raise ValueError(f"Expected positive finite {key}")


def total_return_bars(raw):
    dates = pd.to_datetime(raw["Date"], utc=True).dt.tz_convert("America/New_York")
    bars = raw.set_index(dates.dt.tz_localize(None).dt.normalize()).sort_index()
    prices = bars[["Open", "Close"]]
    if prices.empty or bars.index.has_duplicates or not np.isfinite(prices).all().all() or (prices <= 0).any().any():
        raise ValueError("Yahoo data have duplicate sessions or invalid opening/closing prices")

    distributions = bars["Dividends"] + bars.get("Capital Gains", 0.0)
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Invalid Yahoo distribution data")
    # Each ex-date distribution is known at the open. Future adjustments never scale these units.
    reinvested_units = (1.0 + distributions / prices["Open"]).cumprod()
    return pd.DataFrame({
        "open": prices["Open"] / prices["Close"].iloc[0] * reinvested_units,
        "close": prices["Close"] / prices["Close"].iloc[0] * reinvested_units,
        "dollar_volume": prices["Close"] * bars["Volume"],
    })


def lagged_cash_rates(raw, series, sessions, lag_days):
    observed = pd.to_datetime(raw["observation_date"])
    rates = pd.Series(pd.to_numeric(raw[series], errors="coerce").to_numpy() / 100.0,
                      index=observed + pd.Timedelta(days=lag_days)).dropna().sort_index()
    if rates.index.has_duplicates or not np.isfinite(rates).all():
        raise ValueError("FRED data have duplicate timestamps or invalid rates")
    return rates.reindex(sessions, method="ffill", tolerance=pd.Timedelta(days=10))


def prepare_market(tables, config):
    dates = config["dates"]
    market = total_return_bars(tables["risky"]).loc[dates["history_start"]:dates["end"]].copy()
    reference = total_return_bars(tables["excess_return_reference"]).loc[market.index]
    if (market.index[0] - pd.Timestamp(dates["history_start"])).days > 7 or (
        pd.Timestamp(dates["end"]) - market.index[-1]
    ).days > 7:
        raise ValueError("Yahoo bars do not cover the requested history")
    if not np.isfinite(market["dollar_volume"]).all() or (market["dollar_volume"] <= 0).any():
        raise ValueError("The risky ETF has missing or nonpositive dollar volume")

    market["reference_return"] = reference["close"].pct_change()
    market["risky_return"] = market["close"].pct_change()
    market["cash_rate"] = lagged_cash_rates(
        tables["cash_rate"], config["universe"]["cash_rate_series"], market.index,
        config["execution"]["cash_publication_lag_days"],
    )
    market["prior_cash_rate"] = market["cash_rate"].shift()
    market["calendar_days"] = market.index.to_series().diff().dt.days
    market["first_month_session"] = market.index.to_period("M") != market.index.to_series().shift().dt.to_period("M")
    return market


def make_forecasts(market, model):
    daily_returns = market["risky_return"]
    long_window = model["lookback_sessions"]
    history = daily_returns.rolling(long_window)
    illiquidity = daily_returns.abs() / market["dollar_volume"]
    liquidity_ratio = (
        illiquidity.rolling(model["liquidity_short_sessions"]).mean()
        / illiquidity.rolling(long_window).mean()
    ).clip(0.25, 4.0)
    return pd.DataFrame({
        "premium": (history.mean() - market["cash_rate"] / SESSIONS_PER_YEAR) * SESSIONS_PER_MONTH,
        "variance": history.var() * SESSIONS_PER_MONTH,
        "liquidity_ratio": liquidity_ratio,
    })


def equilibrium_targets(start_weights, premium, variance, liquidity_ratio, model):
    """Return the first weights of a finite-horizon open-loop Nash equilibrium."""
    horizon = model["planning_horizon_months"]
    identity = np.eye(horizon)
    change = identity - np.eye(horizon, k=-1)
    starting = np.zeros((2, horizon))
    starting[:, 0] = start_weights
    plans = np.repeat(np.asarray(start_weights)[:, None], horizon, axis=1)

    risk = variance * np.array([model["risk_aversion"], model["rival_risk_aversion"]])
    impact = min(risk) * model["strategic_strength"] * liquidity_ratio / (1.0 + liquidity_ratio)
    adjustment_scale = np.sqrt(model["adjustment_strength"] * liquidity_ratio)
    design = np.vstack((identity, adjustment_scale * change))

    def best_response(player):
        rival = 1 - player
        rival_changes = change @ plans[rival] - starting[rival]
        reward = (premium + impact * rival_changes) / risk[player]

        response = np.concatenate((reward, adjustment_scale * starting[player]))
        solution = lsq_linear(design, response, bounds=(0.0, 1.0), method="bvls", tol=1e-12)
        if not solution.success:
            raise RuntimeError(f"Best-response optimization failed: {solution.message}")
        return solution.x

    # Simultaneous updates preserve independent best responses. The scaled coupling is a contraction.
    for _ in range(64):
        updated = np.array([best_response(0), best_response(1)])
        if np.max(np.abs(updated - plans)) <= 1e-7:
            return updated[:, 0]
        plans = updated
    raise RuntimeError("Best-response iteration did not converge")


@dataclass
class Position:
    cash: float = 1.0
    units: float = 0.0

    def value(self, price):
        return self.cash + self.units * price

    def fill(self, opening_price, target, commission, slippage):
        """Set the post-cost weight using the opening mark and available cash."""
        exposure = self.units * opening_price
        opening_value = self.cash + exposure
        difference = target * opening_value - exposure
        if abs(difference) <= 1e-12 * opening_value:
            return 0.0, 0
        if difference > 0:
            purchase_multiplier = (1.0 + slippage) * (1.0 + commission)
            notional = difference / (1.0 + target * (purchase_multiplier - 1.0))
            notional = min(notional, self.cash / purchase_multiplier)
            self.cash = max(0.0, self.cash - notional * purchase_multiplier)
            exposure += notional
        else:
            sale_multiplier = (1.0 - slippage) * (1.0 - commission)
            notional = -difference / (1.0 - target * (1.0 - sale_multiplier))
            notional = min(notional, exposure)
            self.cash += notional * sale_multiplier
            exposure -= notional
        self.units = exposure / opening_price
        return notional / opening_value, int(notional > 0.0)


def simulate(market, config, benchmark=False):
    start = config["dates"]["backtest_start"]
    model = config["model"]
    execution = config["execution"]
    commission = execution["commission_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    lag = execution["signal_lag_sessions"]
    sessions = market.loc[start:].copy()
    if not benchmark:
        sessions = sessions.join(make_forecasts(market, model))
    positions = [Position()] if benchmark else [Position(), Position()]
    pending = {0: (1.0,)} if benchmark else {}
    previous_value = 1.0
    daily_results = []

    for offset, row in enumerate(sessions.itertuples()):
        if not np.isfinite(row.prior_cash_rate) or not np.isfinite(row.reference_return):
            raise ValueError(f"Missing prior cash rate or reference return on {row.Index.date()}")
        daily_rate = row.prior_cash_rate / 365.0
        for position in positions:
            position.cash *= np.exp(daily_rate * (row.calendar_days - 1.0))

        turnover, fills = 0.0, 0
        targets = pending.pop(offset, None)
        if targets is not None:
            for player, (position, target) in enumerate(zip(positions, targets, strict=True)):
                fill_turnover, fill_count = position.fill(row.open, target, commission, slippage)
                if player == 0:
                    turnover, fills = fill_turnover, fill_count

        for position in positions:
            position.cash *= np.exp(daily_rate)
        close_value = positions[0].value(row.close)
        daily_results.append((close_value / previous_value - 1.0, row.reference_return, turnover, fills))
        previous_value = close_value

        if not benchmark and row.first_month_session:
            forecast = (row.premium, row.variance, row.liquidity_ratio)
            if not np.isfinite(forecast).all() or row.variance <= 0:
                raise ValueError(f"Insufficient or invalid forecast history on {row.Index.date()}")
            weights = [position.units * row.close / position.value(row.close) for position in positions]
            pending[offset + lag] = equilibrium_targets(weights, *forecast, model)

    return pd.DataFrame(daily_results, index=sessions.index,
                        columns=["return", "reference_return", "turnover", "fills"])


def annual_sharpe(returns):
    volatility = returns.std(ddof=1)
    if volatility == 0.0:
        return None
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / volatility)


def metrics(daily):
    if len(daily) < 2:
        raise ValueError("A reporting period needs at least two sessions")
    years = len(daily) / SESSIONS_PER_YEAR
    returns = daily["return"]
    growth = (1.0 + returns).cumprod()
    peak = growth.cummax().clip(lower=1.0)
    return {
        "cagr": float(growth.iloc[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": annual_sharpe(returns),
        "sharpe_excess": annual_sharpe(returns - daily["reference_return"]),
        "max_drawdown": float((growth / peak - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["fills"].sum()),
    }


def report(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    validate_config(config)
    tables, fetched_at = fetch_raw_tables(config)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    market = prepare_market(tables, config)
    is_end = pd.Timestamp(config["dates"]["is_end"])
    official = simulate(market, config)
    baseline = simulate(market, config, benchmark=True)

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": official.index[0].date().isoformat(),
                       "end": official.index[-1].date().isoformat()},
        "is": metrics(official.loc[:is_end]),
        "oos": metrics(official.loc[official.index > is_end]),
        "full": metrics(official),
        "benchmark": metrics(baseline),
    }
    if min(results[name]["n_trades"] for name in ("is", "oos")) == 0:
        raise RuntimeError("The official strategy needs simulated fills in both reporting periods")

    for label in ("is", "oos", "full"):
        report(label.upper(), results[label])
    report("BENCHMARK IS", metrics(baseline.loc[:is_end]))
    report("BENCHMARK OOS", metrics(baseline.loc[baseline.index > is_end]))
    report("BENCHMARK FULL", results["benchmark"])

    print("ROBUSTNESS (IS ONLY)")
    trials = 1
    for variant in config["robustness"]:
        alternative = dict(config)
        for section in ("model", "execution"):
            alternative[section] = config[section] | variant.get(section, {})
        validate_config(alternative)
        alternative_is = simulate(market.loc[:is_end], alternative)
        report(variant["label"], metrics(alternative_is))
        trials += 1
    print(f"PARAM_COMBOS_TRIED: {trials}")
    report("RESULTS_JSON", results)


if __name__ == "__main__":
    main()

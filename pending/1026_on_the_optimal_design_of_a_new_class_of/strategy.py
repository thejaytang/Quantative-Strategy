"""C451: jump-diffusion proportional portfolio insurance with public data.

Paper: Katia Colaneri, Daniele Mancinelli, Immacolata Oliva (2024),
On the optimal design of a new class of proportional portfolio insurance
strategies in a jump-diffusion framework.
arXiv.org perpetual non-exclusive license:
https://arxiv.org/abs/2407.21148
https://arxiv.org/html/2407.21148v1
https://info.arxiv.org/help/license/index.html

Data source: Yahoo Finance via yfinance (Apache-2.0) and FRED DGS3MO
(U.S. public domain, attribution requested).
https://github.com/ranaroussi/yfinance
https://finance.yahoo.com/quote/SPY/history/
https://finance.yahoo.com/quote/SHV/history/
https://finance.yahoo.com/quote/BIL/history/
https://fred.stlouisfed.org/series/DGS3MO
https://www.federalreserve.gov/releases/h15/

Implementation references (ideas only):
financialkit (MIT):
https://cpoli.github.io/financialkit/_modules/financialkit/portfolio/systems/growth.html
https://pypi.org/project/financialkit/
https://github.com/cpoli/financialkit/blob/main/LICENSE
AssetManagementToolkit (no explicit license found):
https://github.com/nutdnuy/AssetManagementToolkit
https://raw.githubusercontent.com/nutdnuy/AssetManagementToolkit/main/src/asset_management_toolkit/allocation/cppi.py
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq


SESSIONS_PER_YEAR = 252
DAYS_PER_YEAR = 365.25


# --- DATA FETCH (network) ---
def fetch_data(config):
    from io import BytesIO
    from tempfile import TemporaryDirectory

    import requests
    import yfinance as yf

    start, end = config["data_start"], config["end"]
    exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    raw_tables, fetched_times = {}, {}
    with TemporaryDirectory(prefix="fetch-", dir=cache) as temporary:
        staging = Path(temporary)
        yf.set_tz_cache_location(str(staging / "yfinance"))
        for role, name in config["universe"].items():
            source = "fred" if role == "floor_rate" else "yahoo"
            snapshot = cache / f"{source}_{name}_{start}_{end}.csv"
            if not snapshot.exists():
                if source == "fred":
                    response = requests.get(
                        "https://fred.stlouisfed.org/graph/fredgraph.csv",
                        params={"id": name, "cosd": start, "coed": end},
                        allow_redirects=False,
                        timeout=(10, 30),
                    )
                    response.raise_for_status()
                    payload = response.content
                    if response.status_code != 200 or name.encode() not in payload.partition(b"\n")[0]:
                        raise RuntimeError(f"FRED did not return a CSV for {name}")
                else:
                    bars = yf.Ticker(name).history(
                        start=start,
                        end=exclusive_end,
                        interval="1d",
                        auto_adjust=False,
                        actions=True,
                        repair=False,
                        timeout=15,
                    )
                    if bars.empty:
                        raise RuntimeError(f"Yahoo Finance returned no daily prices for {name}")
                    payload = bars.to_csv().encode("utf-8")
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                pending = staging / snapshot.name
                pending.write_bytes(f"# fetched_at={stamp}\n".encode("utf-8") + payload)
                pending.replace(snapshot)

            header, payload = snapshot.read_bytes().split(b"\n", 1)
            prefix = b"# fetched_at="
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {snapshot}")
            fetched_times[role] = datetime.fromisoformat(header[len(prefix):].decode("utf-8"))
            raw_tables[role] = pd.read_csv(BytesIO(payload))
    return raw_tables, fetched_times
# --- END DATA FETCH ---


def validate_config(config):
    if config["universe"] != {
        "risk": "SPY", "reserve": "SHV", "excess_reference": "BIL", "floor_rate": "DGS3MO"
    }:
        raise ValueError("This specification uses SPY, SHV, BIL and DGS3MO")
    dates = [pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "end")]
    if any(left >= right for left, right in zip(dates, dates[1:])):
        raise ValueError("Require data_start < backtest_start < is_end < end")
    if config["rebalance"] != "weekly":
        raise ValueError("Rebalance must be weekly")
    for key, minimum in {
        "signal_lag_sessions": 1,
        "rate_publication_lag_sessions": 2,
        "max_rate_age_days": 1,
        "lookback_sessions": 20,
        "prior_jump_sessions": 1,
    }.items():
        if type(config[key]) is not int or config[key] < minimum:
            raise ValueError(f"{key} must be an integer of at least {minimum}")
    for key in ("terminal_floor_fraction", "max_risk_weight", "min_jump_threshold", "prior_jump_loss"):
        if not 0 < config[key] <= 1:
            raise ValueError(f"{key} must be in (0, 1]")
    for key in (
        "initial_capital", "jump_threshold_multiple", "prior_jump_events",
        "min_diffusion_volatility", "pre_jump_excess_drift", "utility_curvature", "max_multiplier",
    ):
        if not np.isfinite(config[key]) or config[key] <= 0:
            raise ValueError(f"{key} must be finite and positive")
    if config["prior_jump_events"] > config["prior_jump_sessions"] or config["prior_jump_loss"] >= 1:
        raise ValueError("Invalid jump prior")
    if "fixed_multiplier" in config and not 0 <= config["fixed_multiplier"] <= config["max_multiplier"]:
        raise ValueError("Fixed multiplier must be nonnegative and within the configured cap")
    fee, slippage = config["fee_bps"], config["slippage_bps"]
    if not np.isfinite([fee, slippage]).all() or min(fee, slippage) < 0 or fee + slippage >= 10_000:
        raise ValueError("Fee and slippage must be nonnegative and total less than 10000 bps")


def parse_bars(raw):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str[:10]), name="date")
    bars = raw.set_index(dates).sort_index().rename(columns={"Open": "open", "Close": "close"})
    if dates.hasnans or not dates.is_unique:
        raise ValueError("Price sessions must have unique valid dates")
    distribution = bars["Dividends"] + bars.get("Capital Gains", 0)
    bars = bars[["open", "close"]].assign(distribution=distribution)
    if not np.isfinite(bars.to_numpy()).all() or (bars[["open", "close"]] <= 0).any().any():
        raise ValueError("Incomplete or nonpositive Yahoo Finance prices")
    if (distribution < 0).any():
        raise ValueError("Unexpected negative ETF distribution")
    bars["total_return"] = (bars["close"] + distribution) / bars["close"].shift() - 1
    return bars


def align_rates(raw, sessions, config):
    dates = pd.to_datetime(raw.iloc[:, 0])
    values = pd.to_numeric(raw[config["universe"]["floor_rate"]], errors="coerce") / 100
    rates = pd.DataFrame({"rate": values, "rate_observed": dates}).dropna().set_index("rate_observed", drop=False)
    rates = rates.sort_index()
    if rates.empty or not rates.index.is_unique or not np.isfinite(rates["rate"]).all():
        raise ValueError("Invalid FRED rate observations")
    lag = config["rate_publication_lag_sessions"]
    aligned = rates.reindex(sessions[:-lag], method="ffill").set_axis(sessions[lag:])
    age = (aligned.index.to_series() - aligned["rate_observed"]).dt.days
    aligned.loc[age > config["max_rate_age_days"], "rate"] = np.nan
    return aligned


def prepare_market(raw_tables, config):
    risk = parse_bars(raw_tables["risk"])
    reserve = parse_bars(raw_tables["reserve"])
    reference = parse_bars(raw_tables["excess_reference"])
    if not risk.index.equals(reserve.index) or not risk.index.equals(reference.index):
        raise ValueError("SPY, SHV and BIL must cover identical trading sessions")
    end = pd.Timestamp(config["end"])
    if risk.empty or not end - pd.Timedelta(days=4) <= risk.index[-1] <= end:
        raise ValueError("Yahoo Finance data is incomplete for the configured end date")
    rates = align_rates(raw_tables["floor_rate"], risk.index, config)
    return pd.concat(
        [risk.add_prefix("risk_"), reserve.add_prefix("reserve_"), reference.add_prefix("reference_"), rates],
        axis=1,
    )


def estimate_multipliers(returns, config):
    """Estimate a locally stationary version of Corollary 6.1 using trailing returns."""
    width = config["lookback_sessions"]
    downside = returns.clip(upper=0).pow(2).rolling(width).mean().pow(0.5).shift(1)
    cutoff = (config["jump_threshold_multiple"] * downside).clip(lower=config["min_jump_threshold"])
    jump = returns < -cutoff
    events = jump.astype(float).where(cutoff.notna()).rolling(width).sum()
    intensity = SESSIONS_PER_YEAR * (events + config["prior_jump_events"]) / (
        width + config["prior_jump_sessions"]
    )
    loss = (-returns.where(jump, 0)).rolling(width).max().clip(lower=config["prior_jump_loss"])
    diffusion = returns.mask(jump).rolling(width, min_periods=2).var() * SESSIONS_PER_YEAR
    diffusion = diffusion.clip(lower=config["min_diffusion_volatility"] ** 2)
    inputs = pd.concat([intensity, loss, diffusion], axis=1).dropna()
    delta = config["utility_curvature"]
    premium = config["pre_jump_excess_drift"]
    multipliers = pd.Series(np.nan, index=returns.index, dtype=float)

    for date, arrival_rate, jump_loss, variance in inputs.itertuples(name=None):
        upper = min(config["max_multiplier"], (1 - 1e-8) / jump_loss)

        def first_order(multiplier):
            return premium - delta * variance * multiplier - arrival_rate * jump_loss * (
                1 - jump_loss * multiplier
            ) ** (-delta)

        if first_order(0) <= 0:
            multiplier = 0.0
        elif first_order(upper) >= 0:
            multiplier = upper
        else:
            multiplier = brentq(first_order, 0, upper)
        multipliers.at[date] = multiplier
    return multipliers


def rebalance_at_open(positions, cash, opening_prices, target_weight, cost_rate):
    opening_amounts = positions * opening_prices
    opening_value = cash + opening_amounts.sum()
    targets = opening_value * np.array([target_weight, 1 - target_weight])
    changes = targets - opening_amounts
    changes[np.abs(changes) < opening_value * 1e-12] = 0
    sales = np.maximum(-changes, 0)
    buys = np.maximum(changes, 0)

    available = cash + sales.sum() * (1 - cost_rate)
    required = buys.sum() * (1 + cost_rate)
    if required > available:
        buys *= available / required
    cash = available - buys.sum() * (1 + cost_rate)
    if cash < -opening_value * 1e-12:
        raise ArithmeticError("Opening trades exceeded available cash")

    positions = (opening_amounts - sales + buys) / opening_prices
    turnover = (sales + buys).sum() / opening_value
    return positions, max(0.0, cash), turnover, int(np.count_nonzero(sales + buys))


def discounted_floor(guarantee, maturity, date, rate):
    return guarantee * np.exp(-rate * (maturity - date).days / DAYS_PER_YEAR)


def run_path(market, config, *, benchmark=False):
    dates = market.index
    first = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    lag = config["signal_lag_sessions"]
    if not lag <= first < len(dates):
        raise ValueError("Insufficient backtest or signal history")
    multiplier = config.get("fixed_multiplier")
    if not benchmark and multiplier is None:
        multipliers = estimate_multipliers(market["risk_total_return"], config).to_numpy()
    else:
        multipliers = np.full(len(dates), multiplier if multiplier is not None else 0.0)
    opening = market[["risk_open", "reserve_open"]].to_numpy()
    closing = market[["risk_close", "reserve_close"]].to_numpy()
    distributions = market[["risk_distribution", "reserve_distribution"]].to_numpy()
    rates = market["rate"].to_numpy()
    week = dates.to_period("W-SUN")
    cash = config["initial_capital"]
    previous_value = cash
    positions = np.zeros(2)
    close_values = np.full(len(dates), cash)
    cost_rate = (config["fee_bps"] + config["slippage_bps"]) / 10_000
    daily_results = []

    for i in range(first, len(dates)):
        prior_positions = positions
        turnover, trades = 0.0, 0
        target_weight, signal_date = np.nan, pd.NaT
        new_year = i == first or dates[i].year != dates[i - 1].year
        new_week = i == first or week[i] != week[i - 1]
        if benchmark:
            if i == first:
                target_weight = 1.0
        elif new_year or new_week:
            signal = i - lag
            signal_date = dates[signal]
            capital = close_values[signal]
            if new_year:
                maturity = pd.Timestamp(year=dates[i].year, month=12, day=31)
                guarantee = config["terminal_floor_fraction"] * capital
            if not np.isfinite([multipliers[signal], rates[signal]]).all():
                raise ValueError(f"Insufficient trailing returns or published rate at {signal_date.date()}")
            floor = discounted_floor(guarantee, maturity, signal_date, rates[signal])
            cushion = max(0, capital - floor)
            target_weight = min(config["max_risk_weight"], multipliers[signal] * cushion / capital)

        if np.isfinite(target_weight):
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, opening[i], target_weight, cost_rate
            )

        cash += prior_positions @ distributions[i]
        value = cash + positions @ closing[i]
        close_values[i] = value
        floor_breached = False
        if not benchmark:
            if not np.isfinite(rates[i]):
                raise ValueError(f"No recent published yield for floor marking at {dates[i].date()}")
            floor_breached = value < discounted_floor(guarantee, maturity, dates[i], rates[i])
        daily_results.append((value / previous_value - 1, turnover, trades, cash,
                              target_weight, signal_date, floor_breached))
        previous_value = value

    results = pd.DataFrame(
        daily_results, index=dates[first:],
        columns=["return", "turnover", "n_trades", "cash", "risk_target", "signal_date", "floor_breached"],
    )
    results["reference_return"] = market["reference_total_return"].iloc[first:]
    results.loc[dates[first], "reference_return"] = (
        market["reference_close"].iat[first] / market["reference_open"].iat[first] - 1
    )
    return results


def metrics(results):
    returns = results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each reporting period must have at least two sessions")
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    volatility = returns.std(ddof=1)
    excess = returns - results["reference_return"].to_numpy()
    excess_volatility = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer) if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    validate_config(config)
    variants = config["robustness"]
    for overrides in variants.values():
        validate_config({**config, **overrides})

    raw_tables, fetched_times = fetch_data(config)
    market = prepare_market(raw_tables, config)
    official = run_path(market, config)
    benchmark = run_path(market, config, benchmark=True)
    boundary = pd.Timestamp(config["is_end"])
    in_sample = official.loc[:boundary]
    out_of_sample = official.loc[official.index > boundary]
    period_metrics = {"is": metrics(in_sample), "oos": metrics(out_of_sample), "full": metrics(official)}
    if period_metrics["full"]["n_trades"] == 0:
        raise ValueError("The official path did not execute any fills")

    is_market = market.loc[:boundary]
    robustness = {}
    for name, overrides in variants.items():
        trial = run_path(is_market, {**config, **overrides})
        robustness[name] = {**metrics(trial), "floor_breach_closes": int(trial["floor_breached"].sum())}

    print(f"DATA_FETCHED_AT: {max(fetched_times.values()).isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized open/close with explicit ex-date distributions")
    print(f"IS: {json.dumps(period_metrics['is'], allow_nan=False)}")
    print(f"OOS: {json.dumps(period_metrics['oos'], allow_nan=False)}")
    print(f"FULL: {json.dumps(period_metrics['full'], allow_nan=False)}")
    benchmark_metrics = metrics(benchmark)
    print(f"BENCHMARK (SPY buy and hold): {json.dumps(benchmark_metrics, allow_nan=False)}")
    floor_diagnostics = {
        label: int(path["floor_breached"].sum())
        for label, path in (("is", in_sample), ("oos", out_of_sample), ("full", official))
    }
    print(f"FLOOR_BREACH_CLOSES: {json.dumps(floor_diagnostics)}")
    print("ROBUSTNESS (IS only)")
    for name, result in robustness.items():
        print(f"  {name}: {json.dumps(result, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(robustness)}")
    print("已回测 | 确有交易 | 待审查")
    results = {
        "strategy": config["strategy"],
        "data_range": [official.index[0].date().isoformat(), official.index[-1].date().isoformat()],
        **period_metrics,
        "benchmark": benchmark_metrics,
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

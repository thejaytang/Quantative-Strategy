"""Rolling INR FX persistence and momentum, evaluated on U.S. currency funds.

Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/
Analysis of Indian foreign exchange markets: A Multifractal Detrended
Fluctuation Analysis (MFDFA) approach, R.P.Datta (2023).
arXiv non-exclusive distribution license.
https://arxiv.org/abs/2306.16162
https://arxiv.org/pdf/2306.16162
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Methods references, independently implemented here.
LRydin/MFDFA (MIT)
https://github.com/LRydin/MFDFA
https://github.com/LRydin/MFDFA/blob/master/MFDFA/MFDFA.py
https://mfdfa.readthedocs.io/en/latest/
https://pypi.org/project/MFDFA/
https://github.com/LRydin/MFDFA/blob/master/LICENSE
fathon (GPL-3.0-or-later)
https://github.com/stfbnc/fathon
https://github.com/stfbnc/fathon/blob/master/fathon/mfdfa.pyx
https://pypi.org/project/fathon/
https://github.com/stfbnc/fathon/blob/master/LICENSE
hurst-strategy (license unspecified, design comparison only)
https://github.com/GabrielisLOgic/hurst-strategy/blob/main/README.md
"""

from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def read_snapshot(path):
    with path.open("rb") as snapshot:
        stamp = snapshot.readline().decode("ascii").strip()
        prefix = "# fetched_at="
        if not stamp.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(stamp.removeprefix(prefix))
        raw = pd.read_csv(snapshot, index_col=0)
    return raw, fetched_at


def load_market_data(symbols, start, end):
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    raw_tables = {}
    timestamps = []
    for symbol in symbols:
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9=.-]*", symbol):
            raise ValueError(f"Unexpected Yahoo symbol: {symbol!r}")
    with TemporaryDirectory(prefix="yf-", dir=cache_dir) as session_cache:
        yf.set_tz_cache_location(session_cache)
        yf.config.debug.hide_exceptions = False
        for symbol in dict.fromkeys(symbols):
            path = cache_dir / f"{symbol}_{start}_{end}.csv"
            if not path.exists():
                raw = yf.Ticker(symbol).history(
                    start=start, end=end, interval="1d", auto_adjust=False,
                    actions=True, repair=False, timeout=12,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo returned no daily observations for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                csv_bytes = raw.to_csv(index_label="Date").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
                    temp.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                    temp.write(csv_bytes)
                Path(temp.name).replace(path)
            raw_tables[symbol], fetched_at = read_snapshot(path)
            timestamps.append(fetched_at)
    return raw_tables, max(timestamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def dated_table(raw):
    table = raw.copy()
    # Preserve Yahoo's local session date, including across changes in UTC offset.
    table.index = pd.to_datetime(table.index.str.slice(0, 10), format="%Y-%m-%d")
    if table.empty or not table.index.is_unique or not table.index.is_monotonic_increasing:
        raise ValueError("Expected nonempty, unique daily observations in chronological order")
    return table


def total_return_prices(table):
    # Yahoo already expresses its OHLC and distributions in split-normalized units.
    prices = table[["Open", "Close"]]
    if not np.isfinite(prices).all().all() or prices.le(0).any().any():
        raise ValueError("Missing or nonpositive fund price")
    distributions = table["Dividends"] + table.get("Capital Gains", 0.0)
    if not np.isfinite(distributions).all() or distributions.lt(0).any():
        raise ValueError("Unexpected distribution data")
    # An ex-date factor uses the previous close, including for the adjusted open.
    remaining = 1.0 - distributions.iloc[1:].to_numpy() / prices["Close"].to_numpy()[:-1]
    if np.any(remaining <= 0):
        raise ValueError("Distribution is at least as large as the previous close")
    factors = np.r_[1.0, 1.0 / np.cumprod(remaining)]
    return prices.mul(factors, axis=0)


def dfa_hurst(log_returns, scales):
    """Return the slope of log F₂ versus log scale after fitting segment lines."""
    profile = np.cumsum(log_returns - log_returns.mean())
    variances = []
    for scale in scales:
        used = len(profile) // scale * scale
        segments = np.vstack((profile[:used].reshape(-1, scale),
                              profile[-used:].reshape(-1, scale)))
        time = np.arange(scale, dtype=float) - (scale - 1) / 2
        centered = segments - segments.mean(axis=1, keepdims=True)
        slopes = (centered @ time) / (time @ time)
        residuals = centered - slopes[:, None] * time
        variances.append(np.mean(residuals ** 2))
    if min(variances) <= 0:
        return np.nan
    return float(np.polyfit(np.log(scales), 0.5 * np.log(variances), 1)[0])


def month_starts(sessions, start):
    starts = sessions[~sessions.to_period("M").duplicated()]
    return starts[starts >= start]


def monthly_targets(sessions, log_fx, start, config, rule):
    targets = {}
    lookback = rule["momentum_window"]
    if rule["use_dfa"]:
        lookback = max(lookback, rule["dfa_window"])
    scales = config["dfa_scales"]
    signal_lag = config["signal_lag_sessions"]
    quote_delay = config["quote_delay_sessions"]
    if signal_lag < 1 or quote_delay < 1:
        raise ValueError("Both signal and quote lags must be positive")
    if rule["use_dfa"] and (min(scales) < 3 or max(scales) * 4 > rule["dfa_window"]):
        raise ValueError("DFA scales must allow fitting and at least four segments")
    for fill_day in month_starts(sessions, start):
        fill_idx = sessions.get_loc(fill_day)
        if fill_idx < signal_lag + quote_delay:
            raise ValueError("Insufficient history for the configured lags")
        signal_day = sessions[fill_idx - signal_lag]
        cutoff = sessions[fill_idx - signal_lag - quote_delay]
        eligible = []
        for idx, prices in enumerate(log_fx.values()):
            stop = prices.index.searchsorted(cutoff, side="right")
            window = prices.iloc[max(0, stop - lookback - 1):stop]
            if len(window) != lookback + 1:
                raise ValueError(f"Insufficient FX lookback at {cutoff.date()}")
            if (cutoff - window.index[-1]).days > config["max_quote_age_days"]:
                continue
            assert window.index[-1] <= cutoff < signal_day < fill_day
            momentum = window.iloc[-1] - window.iloc[-1 - rule["momentum_window"]]
            if momentum <= 0:
                continue
            if rule["use_dfa"]:
                log_returns = np.diff(window.iloc[-1 - rule["dfa_window"]:].to_numpy())
                hurst = dfa_hurst(log_returns, scales)
                if not hurst > rule["hurst_threshold"]:
                    continue
            eligible.append((momentum, idx))
        weights = np.zeros(len(log_fx))
        slots = rule["slots"]
        for _, idx in sorted(eligible, key=lambda entry: -entry[0])[:slots]:
            weights[idx] = 1.0 / slots
        targets[fill_day] = weights
    return targets


def rebalance(positions, cash, opening, weights, bid, ask):
    opening_value = cash + positions @ opening
    desired = opening_value * weights / opening
    delta = desired - positions
    delta[np.abs(delta) * opening <= opening_value * 1e-12] = 0.0
    sells = np.maximum(-delta, 0.0)
    cash_after_sales = cash + (sells @ opening) * bid
    buys = np.maximum(delta, 0.0)
    desired_spend = (buys @ opening) * ask
    spend = min(cash_after_sales, desired_spend)
    if desired_spend > 0.0:
        buys *= spend / desired_spend
    positions = positions - sells + buys
    cash = cash_after_sales - spend
    assert cash >= 0 and (positions >= 0).all()
    turnover = ((sells + buys) @ opening) / opening_value
    trades = np.count_nonzero(sells) + np.count_nonzero(buys)
    return positions, cash, turnover, trades


def simulate(opens, closes, targets, rule):
    cost = rule["cost_bps"] / 10_000
    slip = rule["slippage_bps"] / 10_000
    if not (0 < cost < 1 and 0 < slip < 1):
        raise ValueError("Cost and slippage must both be positive and below 100%")
    bid = (1.0 - slip) * (1.0 - cost)
    ask = (1.0 + slip) * (1.0 + cost)
    positions = np.zeros(opens.shape[1])
    cash = previous = 1.0
    rows = []
    for date, opening, closing in zip(opens.index, opens.to_numpy(), closes.to_numpy()):
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = rebalance(
                positions, cash, opening, targets[date], bid, ask,
            )
        closing_value = cash + positions @ closing
        rows.append((closing_value / previous - 1.0, turnover, trades, cash))
        previous = closing_value
    return pd.DataFrame(rows, columns=["return", "turnover", "trades", "cash"], index=opens.index)


def annual_sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(np.sqrt(252) * returns.mean() / deviation) if deviation > 0 else None


def metrics(daily_results, cash_reference):
    daily = daily_results["return"]
    if len(daily) < 2 or cash_reference.reindex(daily.index).isna().any():
        raise ValueError("Insufficient performance or BIL history")
    growth = np.r_[1.0, (1.0 + daily).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (252 / len(daily)) - 1),
        "ann_vol": float(daily.std(ddof=1) * np.sqrt(252)),
        "sharpe": annual_sharpe(daily),
        "sharpe_excess": annual_sharpe(daily - cash_reference.loc[daily.index]),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * 252),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, cash_reference, split):
    return {
        "is": metrics(daily_results.loc[:split], cash_reference),
        "oos": metrics(daily_results.loc[daily_results.index > split], cash_reference),
        "full": metrics(daily_results, cash_reference),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    cash_symbol = config["risk_free"]
    start, split, end = (pd.Timestamp(config[key]) for key in ("test_start", "is_end", "test_end"))
    data_start = pd.Timestamp(config["data_start"])
    if not data_start < start <= split < end:
        raise ValueError("Expected warmup, IS and OOS in chronological order")
    raw_tables, fetched_at = load_market_data(
        [*universe, *universe.values(), cash_symbol],
        data_start.date().isoformat(), (end + pd.Timedelta(days=1)).date().isoformat(),
    )
    tables = {symbol: dated_table(raw) for symbol, raw in raw_tables.items()}
    funds = {symbol: total_return_prices(tables[symbol]) for symbol in [*universe, cash_symbol]}
    sessions = funds[cash_symbol].index
    if any(not fund.index.equals(sessions) for fund in funds.values()):
        raise ValueError("Currency fund history disagrees with the BIL session calendar")
    if (sessions[0] - data_start).days > 7 or (end - sessions[-1]).days > 7:
        raise ValueError("Fund data do not cover the configured dates")
    fx = {fund: tables[symbol]["Close"].dropna() for fund, symbol in universe.items()}
    if any(not np.isfinite(prices).all() or prices.le(0).any() for prices in fx.values()):
        raise ValueError("Nonpositive or nonfinite FX close")
    log_fx = {fund: np.log(prices) for fund, prices in fx.items()}
    opens = pd.DataFrame({fund: funds[fund]["Open"] for fund in universe}).loc[start:end]
    closes = pd.DataFrame({fund: funds[fund]["Close"] for fund in universe}).loc[opens.index]
    cash_reference = funds[cash_symbol]["Close"].pct_change()

    official = config["official"]
    trials = [official | variant["overrides"] for variant in config["robustness"]]
    if any(not 1 <= rule["slots"] <= len(universe) for rule in [official, *trials]):
        raise ValueError("Position slots must fit within the currency universe")
    targets = monthly_targets(sessions[sessions <= end], log_fx, start, config, official)
    official_daily = simulate(opens, closes, targets, official)
    official_periods = period_metrics(official_daily, cash_reference, split)
    if not official_periods["is"]["n_trades"] or not official_periods["oos"]["n_trades"]:
        raise RuntimeError("The official strategy must execute simulated trades in both periods")

    equal = np.full(len(universe), 1.0 / len(universe))
    benchmark_days = month_starts(sessions[sessions <= end], start)
    benchmark_daily = simulate(opens, closes, dict.fromkeys(benchmark_days, equal), official)
    benchmark = period_metrics(benchmark_daily, cash_reference, split)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized fund OHLC with causal ex-date total-return factors; unadjusted spot FX closes")
    print("ROBUSTNESS (IS only)")
    print("official", json.dumps(official_periods["is"], allow_nan=False))
    is_sessions = sessions[sessions <= split]
    is_fx = {fund: prices.loc[:split] for fund, prices in log_fx.items()}
    for variant, rule in zip(config["robustness"], trials):
        targets = monthly_targets(is_sessions, is_fx, start, config, rule)
        daily = simulate(opens.loc[:split], closes.loc[:split], targets, rule)
        scores = metrics(daily, cash_reference.loc[:split])
        print(variant["name"], json.dumps(scores, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    for label, scores in official_periods.items():
        print(label.upper(), json.dumps(scores, allow_nan=False))
    print("BENCHMARK (monthly equal-weight currency funds)", json.dumps(benchmark, allow_nan=False))
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": opens.index[0].date().isoformat(), "end": opens.index[-1].date().isoformat()},
        **official_periods,
        "benchmark": {"name": "monthly equal-weight currency funds", **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

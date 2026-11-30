"""Monthly SPY/BIL allocation using a jump-diffusion wealth feedback rule.

Paper: Qiyue Zhang and Jingtao Shi (2025), Two Stochastic Control Methods for
Mean-Variance Portfolio Selection of Jump Diffusions and Their Relationship.
https://arxiv.org/abs/2508.01138 (CC0 1.0 Universal).

Calibration references (ideas only):
https://github.com/YanickAnnema/jump-diffusion-pricing/blob/main/src/jump_diffusion/calibration.py (MIT).
https://github.com/jdospina/jump-diffusion-estimation/blob/main/src/jump_diffusion/estimation/maximum_likelihood.py (MIT).
https://pypi.org/project/jump-diffusion-estimation/ (MIT, same project).

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(https://github.com/ranaroussi/yfinance, Apache-2.0), and FRED
(https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO).
"""

import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252
CALENDAR_DAYS_PER_YEAR = 365.25
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, Yahoo split-normalized OHLC; forward total-return "
    "units with cash distributions reinvested at the ex-date open"
)


@dataclass(frozen=True)
class Rules:
    lookback_sessions: int
    jump_threshold: float
    terminal_premium: float
    cost_bps: float
    slippage_bps: float
    diffusion_only: bool = False

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 3:
            raise ValueError("lookback_sessions must be an integer of at least three.")
        if not self.jump_threshold > 0 or not self.terminal_premium > 0:
            raise ValueError("Jump threshold and terminal premium must be positive.")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Cost and slippage must be nonnegative and sum to less than 100%.")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def load_csv(path, download):
    marker = b"# fetched_at="
    if path.exists():
        header, payload = path.read_bytes().split(b"\n", 1)
        if not header.startswith(marker):
            raise ValueError(f"Missing fetch timestamp in {path}.")
        fetched_at = datetime.fromisoformat(header[len(marker):].decode("ascii"))
        if fetched_at.tzinfo is None:
            raise ValueError(f"Fetch timestamp requires a time zone in {path}.")
    else:
        payload = download()
        fetched_at = datetime.now(timezone.utc)
        with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            pending = Path(temp.name)
            try:
                temp.write(marker + fetched_at.isoformat().encode("ascii") + b"\n")
                temp.write(payload)
                temp.close()
                pending.replace(path)
            finally:
                pending.unlink(missing_ok=True)
    return pd.read_csv(BytesIO(payload)), fetched_at


def download_yahoo(symbol, start, end):
    import requests
    from yfinance.scrapers.history import PriceHistory

    with requests.Session() as session:
        class PublicChart:
            def get(self, url, params, timeout):
                allowed = (
                    f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                    f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}",
                )
                if url not in allowed:
                    raise ValueError(f"Unexpected Yahoo chart URL for {symbol}.")
                response = session.get(url, params=params, timeout=timeout, allow_redirects=False)
                response.raise_for_status()
                return response

            cache_get = get

        history = PriceHistory(PublicChart(), symbol, "America/New_York", session)
        table = history.history(
            start=start,
            end=end,
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            keepna=True,
            timeout=20,
            raise_errors=True,
        )
    if table.empty:
        raise RuntimeError(f"Yahoo Finance returned no daily history for {symbol}.")
    # The Yahoo transport is JSON. Preserve the complete yfinance output table as CSV.
    return table.to_csv().encode("utf-8")


def download_fred(series, start, end):
    import requests

    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    with requests.Session() as session:
        response = session.get(
            url,
            params={"id": series, "cosd": start, "coed": end},
            timeout=20,
            allow_redirects=False,
        )
        response.raise_for_status()
    payload = response.content
    if not payload.startswith(f"observation_date,{series}".encode("ascii")):
        raise ValueError(f"Unexpected FRED CSV response for {series}.")
    return payload


def fetch_raw_tables(config, symbols):
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    start, end = config["data_start"], config["backtest_end"]
    exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    quotes = {}
    timestamps = {}
    for symbol in symbols:
        quotes[symbol], timestamps[symbol] = load_csv(
            cache / f"yahoo_{symbol}_{start}_{end}.csv",
            lambda: download_yahoo(symbol, start, exclusive_end),
        )
    series = config["fred_series"]
    rates, timestamps[series] = load_csv(
        cache / f"fred_{series}_{start}_{end}.csv",
        lambda: download_fred(series, start, end),
    )
    return quotes, rates, timestamps
# --- END DATA FETCH ---


def total_return_prices(raw):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str.slice(0, 10), format="%Y-%m-%d"))
    prices = raw[["Open", "Close"]].set_axis(dates).sort_index()
    if dates.has_duplicates or dates.hasnans:
        raise ValueError("Yahoo data contain duplicate or missing dates.")
    if not np.isfinite(prices).all().all() or (prices <= 0).any().any():
        raise ValueError("Yahoo data contain invalid opening or closing prices.")

    distributions = raw["Dividends"].copy()
    if "Capital Gains" in raw:
        distributions += raw["Capital Gains"]
    distributions = distributions.set_axis(dates).reindex(prices.index)
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Yahoo data contain invalid cash distributions.")

    # Yahoo already expresses prices and cash actions in split-normalized units.
    # The current opening factor uses the current open and ex-date distribution.
    reinvestment = (1 + distributions / prices["Open"]).cumprod()
    scale = reinvestment / (reinvestment.iloc[0] * prices["Open"].iloc[0])
    return prices.mul(scale, axis=0)


def published_rates(raw, series, sessions, lag):
    dates = pd.DatetimeIndex(pd.to_datetime(raw["observation_date"], format="%Y-%m-%d"))
    yields = pd.to_numeric(raw[series], errors="raise")
    if dates.has_duplicates or dates.hasnans:
        raise ValueError("FRED data contain duplicate or missing dates.")
    observed = yields.set_axis(dates).dropna().sort_index() / 100
    if not np.isfinite(observed).all() or (observed <= -1).any():
        raise ValueError("FRED data contain invalid yields.")
    # Carry only the latest observation on or before the delayed calendar cutoff.
    known = observed.reindex(sessions, method="ffill").shift(lag)
    return np.log1p(known)


def fit_jump_diffusion(returns, rules):
    """Estimate compensated arithmetic drift and instantaneous return variance."""
    center = returns.mean()
    drift = SESSIONS_PER_YEAR * center
    if rules.diffusion_only:
        return drift, SESSIONS_PER_YEAR * returns.var(ddof=1)

    cutoff = rules.jump_threshold * returns.std(ddof=1)
    is_jump = np.abs(returns - center) > cutoff
    diffusion = returns[~is_jump]
    if len(diffusion) < 2:
        raise ValueError("Too few diffusion observations in the estimation window.")
    # lambda * E[J^2], with J measured relative to the non-jump daily drift.
    jumps = returns[is_jump] - diffusion.mean()
    jump_variance = SESSIONS_PER_YEAR * np.square(jumps).sum() / len(returns)
    diffusion_variance = SESSIONS_PER_YEAR * diffusion.var(ddof=1)
    return drift, diffusion_variance + jump_variance


def close_signal_weights(wealth, terminal_level, years_left, rate, drift, variance):
    """Apply Eq. 3.17 with frozen forward rates and long-only constraints."""
    if variance <= 0:
        return np.array([0.0, 1.0])
    discounted_level = terminal_level * np.exp(-rate * years_left)
    gap_fraction = max(discounted_level / wealth - 1, 0.0)
    excess_drift = max(drift - rate, 0.0)
    risky_weight = float(np.clip(gap_fraction * excess_drift / variance, 0, 1))
    return np.array([risky_weight, 1 - risky_weight])


def fill_at_open(positions, cash, opening_prices, weights, friction):
    """Sell first and use at most the available cash for the buy legs."""
    before = positions * opening_prices
    open_value = float(before.sum() + cash)
    desired_change = weights * open_value - before
    desired_change[np.abs(desired_change) < open_value * 1e-12] = 0
    sales = np.maximum(-desired_change, 0)
    buys = np.maximum(desired_change, 0)
    available = cash + sales.sum() * (1 - friction)
    requested = buys.sum()
    if requested:
        buys *= min(1.0, available / ((1 + friction) * requested))
    cash_left = available - buys.sum() * (1 + friction)
    if cash_left < -open_value * 1e-12:
        raise ValueError("Rebalance exceeded cash available at the open.")
    traded = buys + sales
    return (
        (before - sales + buys) / opening_prices,
        max(float(cash_left), 0.0),
        float(traded.sum() / open_value),
        int(np.count_nonzero(traded)),
    )


def simulate(opens, closes, rates, start, lag, rules):
    sessions = closes.index
    first = sessions.searchsorted(start)
    open_prices = opens.to_numpy()
    close_prices = closes.to_numpy()
    risky_returns = closes.iloc[:, 0].pct_change().to_numpy()
    first_of_month = np.flatnonzero(sessions.month[1:] != sessions.month[:-1]) + 1
    # At each month's first open the prior session's close is already known.
    # Extra execution delay moves the fill while preserving that original signal.
    signals = {i + lag - 1: i - 1 for i in first_of_month if first <= i < len(sessions)}
    if first not in first_of_month:
        raise ValueError("Start the backtest in a month with a preceding signal close.")

    positions = np.zeros(open_prices.shape[1])
    cash = previous_value = 1.0
    terminal_level = None
    terminal_date = None
    daily_results = []
    for i in range(first, len(sessions)):
        turnover = 0.0
        trades = 0
        if i in signals:
            signal_row = signals[i]
            signal_date = sessions[signal_row]
            evaluation_year = sessions[signal_row + 1].year
            year_end = pd.Timestamp(year=evaluation_year, month=12, day=31)
            years_left = (year_end - signal_date).days / CALENDAR_DAYS_PER_YEAR
            rate = float(rates.iloc[signal_row])
            window_start = signal_row + 1 - rules.lookback_sessions
            window = risky_returns[window_start:signal_row + 1]
            if window_start < 1 or not np.isfinite(window).all() or not np.isfinite(rate):
                raise ValueError(f"Insufficient history for signal at {signal_date.date()}.")
            drift, variance = fit_jump_diffusion(window, rules)
            # No other scheduled fill occurs between this signal and its execution.
            signal_value = float(positions @ close_prices[signal_row] + cash)
            if terminal_date != year_end:
                terminal_date = year_end
                terminal_level = signal_value * np.exp(
                    (rate + np.log1p(rules.terminal_premium)) * years_left
                )
            weights = close_signal_weights(
                signal_value, terminal_level, years_left, rate, drift, variance
            )
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, open_prices[i], weights, rules.friction
            )
        value = float(positions @ close_prices[i] + cash)
        daily_results.append((value / previous_value - 1, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(
        daily_results, index=sessions[first:], columns=["return", "turnover", "trades", "cash"]
    )


def benchmarks(opens, closes, start, friction):
    evaluation = closes.loc[start:]
    close_returns = evaluation.pct_change()
    close_returns.iloc[0] = evaluation.iloc[0] / opens.loc[evaluation.index[0]] - 1
    buy_and_hold = pd.DataFrame(
        {"return": close_returns.iloc[:, 0], "turnover": 0.0, "trades": 0}
    )
    first = evaluation.index[0]
    invested = 1 / (1 + friction)
    buy_and_hold.loc[first, "return"] = invested * (1 + buy_and_hold.loc[first, "return"]) - 1
    buy_and_hold.loc[first, ["turnover", "trades"]] = [invested, 1]
    return buy_and_hold, close_returns.iloc[:, 1]


def metrics(daily, reference):
    returns = daily["return"]
    excess = returns - reference.loc[returns.index]
    if len(returns) < 2:
        raise ValueError("Each reporting period needs at least two sessions.")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    sigma, excess_sigma = returns.std(ddof=1), excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(sigma * annual_scale),
        "sharpe": float(returns.mean() / sigma * annual_scale) if sigma > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_sigma * annual_scale)
        if excess_sigma > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["trades"].sum()),
    }


def robustness_cases(default, settings):
    cases = {}
    for field in ("lookback_sessions", "jump_threshold", "terminal_premium"):
        for value in settings[field]:
            variant = replace(default, **{field: value})
            if variant != default:
                cases[variant] = f"{field}={value}"
    cases[replace(default, diffusion_only=True)] = "diffusion_only"
    extra_slippage = default.slippage_bps + settings["extra_slippage_bps"]
    if extra_slippage > default.slippage_bps:
        cases[replace(default, slippage_bps=extra_slippage)] = f"slippage_bps={extra_slippage}"
    return cases


def print_json(label, payload):
    print(f"{label}: {json.dumps(payload, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    symbols = (config["universe"]["risky"], config["universe"]["defensive"])
    if symbols != ("SPY", "BIL") or config["fred_series"] != "DGS3MO":
        raise ValueError("This specification uses SPY, BIL and FRED DGS3MO.")
    data_start, start, split, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    if not data_start < start < split < end:
        raise ValueError("Dates must be ordered from warm-up through the end of OOS.")
    lag, publication_lag = config["execution_lag_sessions"], config["publication_lag_sessions"]
    if type(lag) is not int or not 1 <= lag <= 10:
        raise ValueError("Execution lag must be between one and ten sessions.")
    if type(publication_lag) is not int or publication_lag < 2:
        raise ValueError("FRED observation lag must be at least two sessions.")
    default = Rules(**{key: config[key] for key in (
        "lookback_sessions", "jump_threshold", "terminal_premium", "cost_bps", "slippage_bps"
    )})

    quotes, fred, fetched = fetch_raw_tables(config, symbols)
    risky, defensive = (total_return_prices(quotes[symbol]).loc[data_start:end] for symbol in symbols)
    if not risky.index.equals(defensive.index):
        raise ValueError("SPY and BIL must have matching trading sessions.")
    if risky.empty or end - risky.index[-1] > pd.Timedelta(days=4):
        raise ValueError("ETF data do not reach the requested end date.")
    opens = pd.concat([risky["Open"], defensive["Open"]], axis=1, keys=symbols)
    closes = pd.concat([risky["Close"], defensive["Close"]], axis=1, keys=symbols)
    rates = published_rates(fred, config["fred_series"], closes.index, publication_lag)
    print(f"DATA_FETCHED_AT: {max(fetched.values()).isoformat()}")
    print_json("DATA_FETCH_TIMES", {source: stamp.isoformat() for source, stamp in fetched.items()})
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    # Run prespecified checks using data ending at the IS boundary.
    _, is_reference = benchmarks(opens.loc[:split], closes.loc[:split], start, default.friction)
    tried = 0
    print("ROBUSTNESS (IS only)")
    for rules, description in robustness_cases(default, config["robustness"]).items():
        daily = simulate(opens.loc[:split], closes.loc[:split], rates.loc[:split], start, lag, rules)
        tried += 1
        print_json(description, metrics(daily, is_reference))

    daily = simulate(opens, closes, rates, start, lag, default)
    tried += 1
    benchmark, reference = benchmarks(opens, closes, start, default.friction)
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": metrics(daily.loc[:split], reference),
        "oos": metrics(daily.loc[daily.index > split], reference),
        "full": metrics(daily, reference),
        "benchmark": metrics(benchmark, reference),
    }
    if not results["is"]["n_trades"] or not results["oos"]["n_trades"]:
        raise RuntimeError("The default specification must have fills in both reporting periods.")
    for key, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL"), ("benchmark", "BENCHMARK SPY")):
        print_json(label, results[key])
    print(f"PARAM_COMBOS_TRIED: {tried}")
    print("STATUS: 已回测 · 待审查")
    print_json("RESULTS_JSON", results)


def stop_on_deadline(_signum, _frame):
    raise TimeoutError("Backtest exceeded the 13-minute limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_deadline)
    signal.alarm(13 * 60)
    try:
        main()
    finally:
        signal.alarm(0)

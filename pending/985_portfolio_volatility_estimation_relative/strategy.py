"""C398 lagged equity selection using market and single-symbol intrinsic entropy.

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt

Claudiu Vinte and Marcel Ausloos (2023), Portfolio Volatility Estimation Relative
to Stock Market Cross-Sectional Intrinsic Entropy (CC BY 4.0):
https://arxiv.org/abs/2303.09330 ; https://www.mdpi.com/1911-8074/16/2/114
Companion longitudinal IE estimator (CC BY 4.0):
https://www.mdpi.com/1099-4300/23/4/484

Related OHLC implementations read for comparison. Code written independently.
volstats (MIT): https://github.com/BayesianBets/volstats/tree/main/volstats
https://pypi.org/project/volstats/ ; https://github.com/BayesianBets/volstats/blob/main/LICENSE
TTR (GPL-2.0-or-later): https://github.com/joshuaulrich/TTR/blob/master/R/volatility.R
https://cran.r-project.org/web/packages/TTR/index.html
"""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


TRADING_DAYS = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted OHLC and volume (auto_adjust=False), "
    "cash distributions credited explicitly"
)


# --- DATA FETCH (network) ---
def fetch_yahoo(symbols, first_day, last_day):
    """Return the original daily table and the fetch timestamp."""
    from io import BytesIO
    from tempfile import TemporaryDirectory

    cache_dir = Path("data_cache")
    request = json.dumps(["yahoo-ohlcv-actions-v1", sorted(symbols), first_day, last_day])
    cache_path = cache_dir / f"yahoo_{sha256(request.encode()).hexdigest()[:16]}.csv"
    if not cache_path.exists():
        import yfinance as yf

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir) as temp_dir:
            yf.set_tz_cache_location(temp_dir)
            end_exclusive = (pd.Timestamp(last_day) + pd.Timedelta(days=1)).date()
            table = yf.download(
                list(symbols), start=first_day, end=str(end_exclusive), interval="1d",
                actions=True, auto_adjust=False, repair=False, keepna=True,
                group_by="column", multi_level_index=True, threads=8,
                ignore_tz=True, timeout=8, progress=False,
            )
            if table is None or table.empty:
                raise RuntimeError("Yahoo returned no observations.")
            missing = [
                symbol for symbol in symbols
                if ("Close", symbol) not in table or not table[("Close", symbol)].notna().any()
            ]
            if missing:
                raise RuntimeError(f"Yahoo returned no observations for {', '.join(missing)}.")
            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            snapshot = Path(temp_dir) / "snapshot.csv"
            snapshot.write_bytes(f"# fetched_at={timestamp}\n".encode() + table.to_csv().encode())
            snapshot.replace(cache_path)

    metadata, csv_bytes = cache_path.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not metadata.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_path}.")
    timestamp = metadata[len(prefix):].decode()
    datetime.fromisoformat(timestamp)
    table = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return table, timestamp
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Parameters:
    beta_window: int
    entropy_window: int
    alpha: float
    max_stocks: int
    min_cross_section: int
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if min(self.beta_window, self.entropy_window, self.min_cross_section) < 2:
            raise ValueError("Windows and the minimum cross section must be at least two.")
        if not self.alpha > 1 or min(self.lag_sessions, self.max_stocks) < 1:
            raise ValueError("Alpha must exceed one, and lag and stock cap must be positive.")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.friction < 1):
            raise ValueError("Costs must be nonnegative and total less than 10,000 bp.")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


@dataclass(frozen=True)
class DailyBars:
    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    distributions: pd.DataFrame

    def total_factors(self):
        return (self.close + self.distributions).div(self.close.shift(1))


def align_bars(raw, symbols, benchmark):
    raw = raw.sort_index()
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.has_duplicates:
        raise ValueError("Expected unique daily observations from Yahoo.")
    calendar = raw.index[raw[("Close", benchmark)].gt(0)]

    def field(name):
        return raw[name].reindex(index=calendar, columns=symbols)

    prices_and_volume = []
    for name in ("Open", "High", "Low", "Close", "Volume"):
        values = field(name)
        prices_and_volume.append(values.where(np.isfinite(values) & values.gt(0)))
    distributions = field("Dividends").fillna(0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += field("Capital Gains").fillna(0)
    if not np.isfinite(distributions.to_numpy()).all() or distributions.lt(0).any().any():
        raise ValueError("Expected finite and nonnegative cash distributions.")
    return DailyBars(*prices_and_volume, distributions)


def entropy_mixture_weight(alpha, count):
    return (alpha - 1) / (alpha + (count + 1) / (count - 1))


def market_entropy(bars, universe, params, intraday, price_range):
    """Signed CSIE, using equations 15–21 of Vinte and Ausloos."""
    value = bars.close[universe] * bars.volume[universe]
    value = value.where(intraday[universe].notna() & price_range[universe].notna())
    count = value.count(axis=1)
    shares = value.div(value.sum(axis=1), axis=0)
    entropy_weights = -shares * np.log(shares)
    open_close = (entropy_weights * intraday[universe]).sum(axis=1, min_count=1)
    range_part = (entropy_weights * price_range[universe]).sum(axis=1, min_count=1)
    blend = entropy_mixture_weight(params.alpha, count.where(count >= params.min_cross_section))
    daily_entropy = (1 - blend) * open_close + blend * range_part
    return daily_entropy.rolling(params.entropy_window).mean()


def entropy_weighted_total(change, volume, window):
    """Sum change * (-p log p) with p equal to a trailing volume share."""
    volume = volume.where(change.notna())
    total = volume.rolling(window).sum()
    weighted = change * volume
    return (
        np.log(total) * weighted.rolling(window).sum()
        - (weighted * np.log(volume)).rolling(window).sum()
    ) / total


def signal_weights(bars, universe, benchmark, params):
    intraday = bars.close / bars.open - 1
    price_range = (
        (bars.high / bars.open - 1) * (bars.high / bars.close - 1)
        + (bars.low / bars.open - 1) * (bars.low / bars.close - 1)
    )
    market = market_entropy(bars, universe, params, intraday, price_range)
    # Equations 24–27 of the companion paper. Align the overnight term to
    # the previous session's volume and normalize across those prior sessions.
    overnight = (bars.open + bars.distributions) / bars.close.shift(1) - 1
    window = params.entropy_window
    blend = entropy_mixture_weight(params.alpha, window)
    ie = (
        entropy_weighted_total(overnight, bars.volume.shift(1), window)
        + blend * entropy_weighted_total(intraday, bars.volume, window)
        + (1 - blend) * entropy_weighted_total(price_range, bars.volume, window)
    ).abs()
    variance = market.rolling(params.beta_window).var()
    betas = ie.rolling(params.beta_window).cov(market).div(variance.where(variance > 0), axis=0)

    # Summed log gross returns rank identically to cumulative simple returns.
    relative_return = np.log(bars.total_factors()).rolling(params.beta_window).sum()
    eligible = (
        betas[universe].gt(0)
        & betas[universe].le(betas[benchmark], axis=0)
        & relative_return[universe].ge(relative_return[benchmark], axis=0)
    )
    ranks = betas[sorted(universe)].where(eligible).rank(axis=1, method="first")
    selected = ranks.le(params.max_stocks).reindex(columns=universe).astype(float)
    return selected.div(selected.sum(axis=1).replace(0, 1), axis=0)


def monthly_targets(weights, lag_sessions):
    month = weights.index.to_period("M").to_series(index=weights.index)
    first_session = month.ne(month.shift(1))
    return weights.shift(lag_sessions).loc[first_session]


def fill_at_open(positions, cash, open_prices, last_marks, target, friction):
    """Use the observed open to size fills, with sell proceeds funding buys."""
    can_fill = np.isfinite(open_prices)
    marks = np.where(can_fill, open_prices, last_marks)
    position_values = positions * marks
    opening_value = cash + position_values.sum()
    change = np.where(can_fill, opening_value * target - position_values, 0)
    change[np.abs(change) <= opening_value * 1e-12] = 0

    sells = np.maximum(-change, 0)
    cash += sells.sum() * (1 - friction)
    buys = np.maximum(change, 0)
    requested = buys.sum()
    if requested:
        buys *= min(1, cash / ((1 + friction) * requested))
        cash -= buys.sum() * (1 + friction)
    if cash < -opening_value * 1e-12:
        raise ArithmeticError("Purchases exceeded available cash.")
    cash = max(cash, 0)
    next_positions = np.maximum(positions + (buys - sells) / marks, 0)
    traded = buys + sells
    return next_positions, cash, traded.sum() / opening_value, np.count_nonzero(traded)


def simulate(bars, targets, universe, start, friction):
    dates = bars.close.loc[start:].index
    target_values = targets.reindex(dates).to_numpy()
    opens = bars.open.loc[dates, universe].to_numpy()
    closes = bars.close.loc[dates, universe].to_numpy()
    distributions = bars.distributions.loc[dates, universe].to_numpy()
    positions = np.zeros(len(universe))
    marks = np.ones(len(universe))
    cash = previous_value = 1.0
    rows = []
    for day, open_prices, close_prices, payouts, target in zip(
        dates, opens, closes, distributions, target_values, strict=True
    ):
        previous_positions = positions
        turnover = trades = 0
        if np.isfinite(target).all():
            positions, cash, turnover, trades = fill_at_open(
                positions, cash, open_prices, marks, target, friction,
            )
        # The preceding close determines eligibility for today's distribution.
        # This cash becomes available for purchases after today's opening fill.
        cash += previous_positions @ payouts
        marks = np.where(np.isfinite(open_prices), open_prices, marks)
        marks = np.where(np.isfinite(close_prices), close_prices, marks)
        value = cash + positions @ marks
        rows.append((day, value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, columns=["date", "return", "turnover", "n_trades"]).set_index("date")


def run_model(bars, config, params):
    universe, benchmark = config["universe"], config["benchmark"]
    signal = signal_weights(bars, universe, benchmark, params)
    targets = monthly_targets(signal, params.lag_sessions)
    daily_results = simulate(bars, targets, universe, config["start"], params.friction)
    return targets, daily_results


def buy_and_hold(bars, dates, symbol):
    returns = bars.total_factors()[symbol].reindex(dates).sub(1)
    first_day = dates[0]
    returns.loc[first_day] = bars.close.at[first_day, symbol] / bars.open.at[first_day, symbol] - 1
    daily_results = pd.DataFrame({"return": returns, "turnover": 0.0, "n_trades": 0})
    daily_results.loc[first_day, ["turnover", "n_trades"]] = 1.0, 1
    return daily_results


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free_returns.reindex(daily_results.index).to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two finite returns with matching BIL observations.")
    growth = np.concatenate(([1.0], np.cumprod(1 + returns)))
    years = len(returns) / TRADING_DAYS
    std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(std * np.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() / std * np.sqrt(TRADING_DAYS)) if std > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_std * np.sqrt(TRADING_DAYS)) if excess_std > 0 else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free_returns),
        "oos": metrics(daily_results.loc[~in_sample], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    params = Parameters(**config["model"])
    is_end = pd.Timestamp(config["is_end"])
    data_start, start, end = pd.to_datetime([config["data_start"], config["start"], config["end"]])
    if not data_start < start < is_end < end:
        raise ValueError("Expected chronological warmup, evaluation start, split, and end dates.")
    symbols = [*config["universe"], config["benchmark"], config["risk_free"]]
    if len(set(symbols)) != len(symbols) or params.min_cross_section > len(config["universe"]):
        raise ValueError("Use distinct symbols and a cross section no larger than the universe.")
    raw, fetched_at = fetch_yahoo(symbols, config["data_start"], config["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    print("ROBUSTNESS (IS ONLY)")
    is_bars = align_bars(raw.loc[:is_end], symbols, config["benchmark"])
    is_risk_free = is_bars.total_factors()[config["risk_free"]].sub(1)
    trials = [params, *(replace(params, **trial) for trial in config["robustness"])]
    if len(set(trials)) != len(trials):
        raise ValueError("Robustness configurations must be distinct from each other and the default.")
    is_targets, is_daily = run_model(is_bars, config, params)
    print("IS DEFAULT " + json.dumps(metrics(is_daily, is_risk_free), allow_nan=False))
    for variant in trials[1:]:
        _, variant_daily = run_model(is_bars, config, variant)
        payload = {"params": asdict(variant), **metrics(variant_daily, is_risk_free)}
        print("IS VARIANT " + json.dumps(payload, allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {len(trials)}")

    bars = align_bars(raw, symbols, config["benchmark"])
    targets, daily_results = run_model(bars, config, params)
    pd.testing.assert_frame_equal(is_targets, targets.loc[:is_end])
    pd.testing.assert_frame_equal(is_daily, daily_results.loc[:is_end])
    dates = daily_results.index
    if (
        dates[0] > start + pd.Timedelta(days=7)
        or dates[-1] < end - pd.Timedelta(days=7)
    ):
        raise RuntimeError("Yahoo observations do not span the configured evaluation dates.")
    baseline = buy_and_hold(bars, dates, config["benchmark"])
    risk_free = bars.total_factors()[config["risk_free"]].sub(1)
    official = period_metrics(daily_results, risk_free, is_end)
    benchmark = period_metrics(baseline, risk_free, is_end)
    if not official["is"]["n_trades"] or not official["oos"]["n_trades"]:
        raise RuntimeError("The default must produce fills in both evaluation periods.")
    print(
        f"LOOK_AHEAD_CHECK: EOD inputs, {params.lag_sessions}-session lag, "
        "opening quotes and prior marks size fills, ex-date payouts credited after fills, "
        "split-matched price and volume, BIL scoring only, IS prefix matches full run"
    )
    for period, summary in official.items():
        print(f"STRATEGY {period.upper()} " + json.dumps(summary, allow_nan=False))
        print(f"BENCHMARK {config['benchmark']} {period.upper()} "
              + json.dumps(benchmark[period], allow_nan=False))
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(dates[0].date()), "end": str(dates[-1].date())},
        **official,
        "benchmark": {"name": config["benchmark"], **benchmark["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()

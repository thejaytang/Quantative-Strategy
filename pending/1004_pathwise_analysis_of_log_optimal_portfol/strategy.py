"""Rolling empirical log-growth allocation across public ETFs (research only).

Paper: Pathwise analysis of log-optimal portfolios (2025), Andrew L. Allan,
Anna P. Kwossek, Chong Liu, David J. Prömel.
https://arxiv.org/abs/2507.18232 | https://arxiv.org/pdf/2507.18232
arXiv non-exclusive distribution license:
https://arxiv.org/licenses/nonexclusive-distrib/1.0/
Data source: Yahoo Finance (finance.yahoo.com) via yfinance.
Read-only references; no external strategy code or datasets used:
- universal-portfolios (Feedback MIT License / FMIT):
  https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/bcrp.py
  https://github.com/Marigold/universal-portfolios/blob/master/universal/tools.py
  https://github.com/Marigold/universal-portfolios/blob/master/LICENSE
  https://pypi.org/project/universal-portfolios/
- OLPS (Apache-2.0):
  https://github.com/OLPS/OLPS/blob/master/Strategy/bcrp_run.m
  https://github.com/OLPS/OLPS/blob/master/LICENSE
- Quantopian Kelly example (license unclear):
  https://github.com/quantopian/research_public/blob/master/drafts/kelly/kelly_kalman_pairs.py
"""

import json
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Parameters:
    lookback_sessions: int
    lag_sessions: int
    commission_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two")
        if type(self.lag_sessions) is not int or self.lag_sessions < 1:
            raise ValueError("lag_sessions must be a positive integer")
        for rate in (self.commission_bps, self.slippage_bps):
            if not np.isfinite(rate) or rate < 0:
                raise ValueError("commission and slippage must be finite and nonnegative")
        if self.commission_bps + self.slippage_bps >= 10_000:
            raise ValueError("combined friction must be below 10,000 bps")


# --- DATA FETCH (network) ---
def load_market_data(symbols, start, end):
    """Return the unmodified daily table from yfinance and its snapshot time."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = sha256(",".join([start, end, *sorted(symbols)]).encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_daily_{key}.csv"
    if cache_file.exists():
        timestamp, csv_bytes = cache_file.read_bytes().split(b"\n", 1)
        fetched_at = timestamp.decode().removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
    else:
        import yfinance as yf

        with TemporaryDirectory(prefix="yfinance-", dir=cache_dir) as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            raw = yf.download(
                sorted(symbols), start=start, end=end, interval="1d", actions=True,
                auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
                progress=False, threads=True, timeout=12, multi_level_index=True,
            )
            if raw is None or raw.empty or "Open" not in raw.columns.get_level_values(0):
                raise RuntimeError("Yahoo Finance returned no opening prices")
            missing = raw["Open"].reindex(columns=symbols).isna().all()
            if missing.any():
                raise RuntimeError(f"Yahoo Finance returned no history for {list(missing[missing].index)}")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # yfinance returns a table. Snapshot the full table before any calculation.
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            temporary_file = Path(vendor_cache) / cache_file.name
            temporary_file.write_bytes(f"# fetched_at={fetched_at}\n".encode() + csv_bytes)
            temporary_file.replace(cache_file)

    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def price_factors(raw, symbols):
    """Separate the return earned by the old positions from the intraday move."""
    raw = raw.sort_index()
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Yahoo data must have a unique daily date index")
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    for quotes in (opens, closes):
        valid = np.isfinite(quotes) & (quotes > 0.0)
        if not valid.to_numpy().all():
            row, column = np.argwhere(~valid.to_numpy())[0]
            raise ValueError(f"Invalid OHLC for {quotes.columns[column]} on {quotes.index[row]:%F}")

    distributions = raw["Dividends"].loc[:, symbols].fillna(0.0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).to_numpy().any():
        raise ValueError("Cash distributions must be finite and nonnegative")

    # All values use Yahoo's split-adjusted basis. Ex-date distributions are
    # reinvested economically at the open by the previous owners.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight.iloc[1:], intraday.iloc[1:]


def log_growth_weights(returns):
    """Maximize the sample mean log of daily portfolio gross returns."""
    asset_count = returns.shape[1]
    initial = np.full(asset_count, 1.0 / asset_count)
    simplex_gradient = np.ones(asset_count)

    def negative_log_growth(weights):
        profit = returns @ weights
        # Annualizing this objective improves the numerical scale without changing its optimum.
        value = -SESSIONS_PER_YEAR * np.log1p(profit).mean()
        gradient = -SESSIONS_PER_YEAR * (returns / (1.0 + profit[:, None])).mean(axis=0)
        return value, gradient

    result = minimize(
        negative_log_growth, initial, method="SLSQP", jac=True,
        bounds=[(0.0, 1.0)] * asset_count,
        constraints={
            "type": "eq", "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: simplex_gradient,
        },
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Log-growth optimization failed: {result.message}")
    weights = np.clip(result.x, 0.0, 1.0)
    weights[weights < 1e-10] = 0.0
    return weights / weights.sum()


def monthly_targets(close_returns, first_session, parameters):
    months = close_returns.index.to_period("M")
    month_starts = np.flatnonzero(months[1:] != months[:-1]) + 1
    observations = close_returns.to_numpy()
    targets = {}
    for month_start in month_starts:
        signal = month_start - 1
        execution = signal + parameters.lag_sessions
        if execution < first_session or execution >= len(close_returns):
            continue
        window_start = signal + 1 - parameters.lookback_sessions
        if window_start < 0:
            raise ValueError("Insufficient pre-signal history for the configured lookback")
        targets[execution] = log_growth_weights(observations[window_start:signal + 1])
    if not targets:
        raise ValueError("No monthly rebalances fit the requested sample and lag")
    return targets


def rebalance_at_open(opening_positions, cash, target_weights, commission_rate, slippage_rate):
    """Size the target after fees and slippage, using sale proceeds before buys."""
    opening_value = opening_positions.sum() + cash
    rate = commission_rate + slippage_rate

    def cash_after_fills(trades):
        sales = np.maximum(-trades, 0.0).sum()
        buys = np.maximum(trades, 0.0).sum()
        return cash + sales * (1.0 - rate) - buys * (1.0 + rate)

    # Cash decreases monotonically with invested scale. Keep the affordable
    # endpoint throughout so rounding never requires funding a negative balance.
    affordable, ceiling = 0.0, opening_value
    for _ in range(50):
        scale = (affordable + ceiling) / 2.0
        if cash_after_fills(scale * target_weights - opening_positions) >= 0.0:
            affordable = scale
        else:
            ceiling = scale

    positions = affordable * target_weights
    trades = positions - opening_positions
    remaining_cash = cash_after_fills(trades)
    if remaining_cash < 0.0:
        raise RuntimeError("Rebalance exceeds available opening cash")
    turnover = np.abs(trades).sum() / opening_value
    fills = np.count_nonzero(np.abs(trades) > opening_value * 1e-10)
    return positions, remaining_cash, turnover, fills


def simulate(overnight, intraday, first_session, targets, parameters):
    opening_factors = overnight.to_numpy()
    intraday_factors = intraday.to_numpy()
    commission_rate = parameters.commission_bps / 10_000
    slippage_rate = parameters.slippage_bps / 10_000
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    daily_results = []

    for session in range(first_session, len(overnight)):
        positions = positions * opening_factors[session]
        turnover = fills = 0
        if session in targets:
            positions, cash, turnover, fills = rebalance_at_open(
                positions, cash, targets[session], commission_rate, slippage_rate,
            )
        positions = positions * intraday_factors[session]
        close_value = positions.sum() + cash
        daily_results.append((close_value / previous_value - 1.0, turnover, fills))
        previous_value = close_value

    return pd.DataFrame(
        daily_results, index=overnight.index[first_session:],
        columns=["net_return", "turnover", "n_trades"],
    )


def metrics(daily_results, cash_returns):
    daily = daily_results["net_return"].to_numpy()
    if len(daily) < 2:
        raise ValueError("Each reported period must have at least two sessions")
    excess = daily - cash_returns.loc[daily_results.index].to_numpy()
    path = np.r_[1.0, np.cumprod(1.0 + daily)]
    volatility = daily.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(annualization * daily.mean() / volatility) if volatility else None,
        "sharpe_excess": (
            float(annualization * excess.mean() / excess_volatility) if excess_volatility else None
        ),
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1.0).min()),
        "total_return": float(path[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily_results["turnover"].mean()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    if len(set(universe)) != len(universe) or len(universe) < 2:
        raise ValueError("The universe must contain at least two distinct symbols")
    symbols = list(dict.fromkeys([*universe, config["benchmark"], config["cash_proxy"]]))
    parameters = Parameters(**{key: config[key] for key in Parameters.__dataclass_fields__})
    data_start = config["data_start"]
    data_end = config["data_end_exclusive"]
    if not data_start < config["backtest_start"] < config["oos_start"] < data_end:
        raise ValueError("Dates must be ordered as data start, backtest start, OOS start, data end")

    raw, fetched_at = load_market_data(symbols, data_start, data_end)
    overnight, intraday = price_factors(raw, symbols)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at the open")

    close_returns = overnight * intraday - 1.0
    first_session = close_returns.index.searchsorted(pd.Timestamp(config["backtest_start"]))
    oos_session = close_returns.index.searchsorted(pd.Timestamp(config["oos_start"]))
    universe_returns = close_returns[universe]
    universe_opens, universe_intraday = overnight[universe], intraday[universe]
    cash_returns = close_returns[config["cash_proxy"]]

    # Variant signals, fills and metric inputs all stop before the first OOS session.
    print("ROBUSTNESS (IS only)")
    trials = 0
    for variant in config["robustness"]:
        changes = {key: value for key, value in variant.items() if key != "name"}
        alternative = replace(parameters, **changes)
        targets = monthly_targets(universe_returns.iloc[:oos_session], first_session, alternative)
        daily = simulate(
            universe_opens.iloc[:oos_session], universe_intraday.iloc[:oos_session],
            first_session, targets, alternative,
        )
        trials += 1
        print(f"  {variant['name']}: {json.dumps(metrics(daily, cash_returns), allow_nan=False)}")

    targets = monthly_targets(universe_returns, first_session, parameters)
    daily_results = simulate(universe_opens, universe_intraday, first_session, targets, parameters)
    trials += 1
    benchmark = config["benchmark"]
    benchmark_results = simulate(
        overnight[[benchmark]], intraday[[benchmark]], first_session,
        {first_session: np.ones(1)}, parameters,
    )
    split = oos_session - first_session
    results = {
        "strategy": config["strategy"],
        "data_range": [daily_results.index[0].date().isoformat(), daily_results.index[-1].date().isoformat()],
        "is": metrics(daily_results.iloc[:split], cash_returns),
        "oos": metrics(daily_results.iloc[split:], cash_returns),
        "full": metrics(daily_results, cash_returns),
        "benchmark": metrics(benchmark_results, cash_returns),
    }
    if not results["full"]["n_trades"]:
        raise RuntimeError("The official configuration produced no fills")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"IS ({daily_results.index[0]:%F} through {daily_results.index[split - 1]:%F}): {results['is']}")
    print(f"OOS ({daily_results.index[split]:%F} through {daily_results.index[-1]:%F}): {results['oos']}")
    print(f"FULL: {results['full']}")
    print(f"BENCHMARK ({benchmark} buy and hold): {results['benchmark']}")
    print(f"确有交易 | 已回测 | pending review | {len(targets)} scheduled rebalances")
    print("RESULTS_JSON: " + json.dumps(results, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

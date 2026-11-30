"""Monthly sector selection through two-phase Quicksort and Bradley–Terry.

Paper: https://arxiv.org/abs/2504.16093
Methods (d) and (f): https://arxiv.org/html/2504.16093v1
choix (MIT, reference for likelihood fitting, no code copied):
https://raw.githubusercontent.com/lucasmaystre/choix/master/choix/opt.py
https://raw.githubusercontent.com/lucasmaystre/choix/master/LICENSE
https://pypi.org/project/choix/
Quantopian factor ranking notebook (conceptual reference, no code copied):
https://github.com/quantopian/research_public/blob/master/notebooks/lectures/Ranking_Universes_by_Factors/notebook.ipynb
https://notebook.community/quantopian/research_public/notebooks/lectures/Ranking_Universes_by_Factors/notebook
"""

import gzip
import hashlib
import json
import signal
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize
from scipy.special import expit, ndtr


ROOT = Path(__file__).resolve().parent
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")
TRADING_DAYS = 252


@dataclass(frozen=True)
class ModelSpec:
    comparison_graph: str
    momentum_days: int
    momentum_skip_days: int
    sharpe_days: int
    volatility_days: int
    block_days: int
    probability_floor: float
    top_k: int

    def validate(self, n_assets):
        windows = (self.momentum_days, self.sharpe_days, self.volatility_days)
        if self.block_days < 1 or any(
            window < 2 * self.block_days or window % self.block_days for window in windows
        ):
            raise ValueError("Each lookback must contain at least two whole blocks.")
        if self.momentum_skip_days < 0 or not 0 < self.probability_floor < 0.5:
            raise ValueError("Set a nonnegative skip and a probability floor between 0 and 0.5.")
        if not 1 <= self.top_k < n_assets:
            raise ValueError("top_k must select a proper subset of the universe.")
        if self.comparison_graph not in ("quicksort_cycle", "complete"):
            raise ValueError("Unknown comparison graph.")


def market_frame(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    key = json.dumps([tickers, start.isoformat(), end.isoformat(), FIELDS])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_daily_{digest}.csv.gz"
    columns = pd.MultiIndex.from_product([FIELDS, tickers], names=["Price", "Ticker"])

    def validate(frame):
        frame = frame.reindex(columns=columns)
        if (
            frame.empty
            or not frame.index.is_monotonic_increasing
            or not frame.index.is_unique
            or not start <= frame.index[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= frame.index[-1] <= end
            or not np.isfinite(frame.to_numpy()).all()
            or (frame[["Open", "Close"]] <= 0).to_numpy().any()
            or (frame[["Dividends", "Capital Gains", "Stock Splits"]] < 0).to_numpy().any()
        ):
            raise RuntimeError("Yahoo history is incomplete or invalid for the configured universe.")
        return frame

    if cache_file.exists():
        with gzip.open(cache_file, "rt", encoding="utf-8") as cached:
            stamp = cached.readline().removeprefix("# ").strip()
            datetime.fromisoformat(stamp)
            frame = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        return validate(frame), stamp

    # Keep the provider's transient session state within the working folder.
    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as scratch:
        yf.set_tz_cache_location(scratch)
        frame = yf.download(
            tickers,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=False,
            actions=True,
            progress=False,
            threads=4,
            timeout=12,
        )
        yf.set_tz_cache_location(str(cache_dir))

    frame = validate(frame)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=cache_dir, prefix=".download-", delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        with gzip.open(temp_path, "wt", encoding="utf-8") as output:
            output.write(f"# {stamp}\n")
            frame.to_csv(output)
        temp_path.replace(cache_file)
    finally:
        temp_path.unlink(missing_ok=True)
    return frame, stamp


def total_return_prices(frame):
    """Reinvest distributions at the open using Yahoo's split-normalized quotes."""
    opens = frame["Open"]
    closes = frame["Close"]
    distributions = frame["Dividends"] + frame["Capital Gains"]
    reinvestment = 1 + distributions / opens
    reinvestment.iloc[0] = 1.0
    scales = reinvestment.cumprod() / closes.iloc[0]
    return opens * scales, closes * scales


def block_estimates(values, block_days, statistic):
    """Full-window estimate and estimates after deleting each time block."""
    n_blocks = len(values) // block_days
    omitted = []
    for block in range(n_blocks):
        first = block * block_days
        rest = np.concatenate((values[:first], values[first + block_days :]), axis=0)
        omitted.append(statistic(rest))
    return statistic(values), np.stack(omitted)


def trailing_preferences(stock_returns, bil_returns, spec):
    momentum_end = len(stock_returns) - spec.momentum_skip_days
    momentum = np.log1p(stock_returns[momentum_end - spec.momentum_days : momentum_end])
    excess = stock_returns[-spec.sharpe_days :] - bil_returns[-spec.sharpe_days :, None]
    volatility = stock_returns[-spec.volatility_days :]

    def mean_return(values):
        return values.mean(axis=0)

    def sharpe(values):
        return values.mean(axis=0) / np.maximum(values.std(axis=0, ddof=1), 1e-12)

    def low_volatility(values):
        return -values.std(axis=0, ddof=1)

    estimates = [
        block_estimates(momentum, spec.block_days, mean_return),
        block_estimates(excess, spec.block_days, sharpe),
        block_estimates(volatility, spec.block_days, low_volatility),
    ]

    def probability(left, right):
        probabilities = []
        for scores, omitted in estimates:
            differences = omitted[:, left] - omitted[:, right]
            error = np.sqrt(
                np.sum((differences - differences.mean()) ** 2) * (1 - 1 / len(differences))
            )
            standardized = (scores[left] - scores[right]) / max(error, 1e-12)
            probabilities.append(
                np.clip(ndtr(standardized), spec.probability_floor, 1 - spec.probability_floor)
            )
        return float(np.mean(probabilities))

    return probability


def preference_quicksort(items, probability):
    if len(items) < 2:
        return items
    pivot = items[len(items) // 2]
    better, worse = [], []
    for item in items:
        if item == pivot:
            continue
        chance = probability(item, pivot)
        group = better if chance > 0.5 or (chance == 0.5 and item < pivot) else worse
        group.append(item)
    return preference_quicksort(better, probability) + [pivot] + preference_quicksort(
        worse, probability
    )


def bradley_terry(n_assets, edges, probability):
    left, right = edges
    # The final asset's log strength is the reference value of zero.
    contrasts = (np.eye(n_assets)[left] - np.eye(n_assets)[right])[:, :-1]
    wins = np.array([probability(i, j) for i, j in zip(left, right)])

    def loss_and_gradient(log_strength):
        differences = contrasts @ log_strength
        loss = np.sum(np.logaddexp(0, differences) - wins * differences)
        gradient = contrasts.T @ (expit(differences) - wins)
        return loss, gradient

    fit = minimize(
        loss_and_gradient,
        np.zeros(n_assets - 1),
        jac=True,
        method="BFGS",
        options={"maxiter": 250, "gtol": 1e-8},
    )
    # Check stationarity directly, including when rounding limits the line search.
    gradient_error = np.linalg.norm(fit.jac, ord=np.inf)
    if not np.isfinite(fit.x).all() or not np.isfinite(gradient_error) or gradient_error > 1e-6:
        raise RuntimeError(f"Bradley–Terry fit did not converge: {fit.message}")
    return np.r_[fit.x, 0.0]


def make_targets(close_returns, tickers, bil, spec, first_session, lag):
    dates = close_returns.index
    month_ids = dates.to_period("M")
    # Session dates alone fix the prior month-end signal and its later fill.
    signal_sessions = np.flatnonzero(month_ids[1:] != month_ids[:-1])
    sector_returns = close_returns[tickers].to_numpy()
    bil_returns = close_returns[bil].to_numpy()
    warmup = max(
        spec.momentum_days + spec.momentum_skip_days, spec.sharpe_days, spec.volatility_days
    )
    targets = {}
    for signal_session in signal_sessions:
        fill_session = signal_session + lag
        if not first_session <= fill_session < len(dates):
            continue
        if signal_session < warmup or dates[signal_session] >= dates[fill_session]:
            raise RuntimeError("Invalid warm-up or signal-to-fill timing.")
        history = slice(signal_session - warmup + 1, signal_session + 1)
        probability = trailing_preferences(
            sector_returns[history], bil_returns[history], spec
        )

        if spec.comparison_graph == "quicksort_cycle":
            ranking = preference_quicksort(list(range(len(tickers))), probability)
            edges = ranking, np.roll(ranking, -1)
        else:
            edges = np.triu_indices(len(tickers), k=1)
        strength = bradley_terry(len(tickers), edges, probability)
        leaders = np.argsort(-strength, kind="stable")[: spec.top_k]
        weights = np.zeros(len(tickers))
        weights[leaders] = 1.0 / spec.top_k
        targets[fill_session] = weights
    return targets


def rebalance_open(positions, cash, prices, weights, rate):
    old_dollars = positions * prices
    value = cash + old_dollars.sum()
    current_weights = old_dollars / value

    def budget_error(invested_fraction):
        delta = invested_fraction * weights - current_weights
        return invested_fraction + rate * np.abs(delta).sum() - 1.0

    invested_fraction = brentq(budget_error, 0.0, 1.0, xtol=1e-13)
    # Leave a rounding reserve below the feasible root.
    invested = max(0.0, invested_fraction - 1e-12) * value
    target_dollars = invested * weights
    change = target_dollars - old_dollars
    sales = np.maximum(-change, 0.0).sum()
    purchases = np.maximum(change, 0.0).sum()
    cash += sales * (1 - rate) - purchases * (1 + rate)
    if cash < 0:
        raise RuntimeError("Opening rebalance exhausted available cash.")
    traded = sales + purchases
    n_trades = int(np.count_nonzero(np.abs(change) > 1e-10 * value))
    return target_dollars / prices, cash, traded / value, n_trades


def simulate(open_prices, close_prices, targets, first_session, rate):
    opens, closes = open_prices.to_numpy(), close_prices.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for session in range(first_session, len(opens)):
        turnover, n_trades = 0.0, 0
        if session in targets:
            positions, cash, turnover, n_trades = rebalance_open(
                positions, cash, opens[session], targets[session], rate
            )
        close_value = cash + positions @ closes[session]
        rows.append((close_value / previous_value - 1, turnover, n_trades))
        previous_value = close_value
    return pd.DataFrame(
        rows, index=open_prices.index[first_session:], columns=["return", "turnover", "n_trades"]
    )


def summarize(daily_results, bil_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - bil_returns.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    years = len(returns) / TRADING_DAYS

    def annual_sharpe(values):
        sd = values.std(ddof=1)
        return float(np.sqrt(TRADING_DAYS) * values.mean() / sd) if sd > 0 else 0.0

    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS)),
        "sharpe": annual_sharpe(returns),
        "sharpe_excess": annual_sharpe(excess),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe = sorted(config["universe"])
    benchmark = config["benchmark"]
    bil = config["risk_free_proxy"]
    tickers = sorted([*universe, benchmark, bil])
    warmup_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("warmup_start", "start", "is_end", "end")
    )
    lag = config["signal_lag_sessions"]
    cost, slippage = config["cost_bps"], config["slippage_bps"]
    rate = (cost + slippage) / 10_000
    if len(universe) < 3 or len(tickers) != len(set(tickers)):
        raise ValueError("Use at least three distinct assets and distinct reference tickers.")
    if not warmup_start < start <= is_end < end or lag < 1 or min(cost, slippage) < 0 or not rate < 1:
        raise ValueError("Check dates, signal lag, cost and slippage in config.yaml.")
    official = ModelSpec(**config["model"])
    cases = {
        label: replace(official, **overrides)
        for label, overrides in config["robustness_is"].items()
    }
    official.validate(len(universe))
    for spec in cases.values():
        spec.validate(len(universe))

    frame, stamp = market_frame(tickers, warmup_start, end)
    opens, closes = total_return_prices(frame)
    close_returns = closes.pct_change(fill_method=None)
    bil_returns = close_returns[bil]
    first_session = int(closes.index.searchsorted(start))
    split = int(closes.index.searchsorted(is_end, side="right"))
    if min(split - first_session, len(closes) - split) < 2:
        raise RuntimeError("Both evaluation periods need at least two sessions.")
    print(f"DATA_FETCHED_AT: {stamp}")
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC with forward ex-date reinvestment at open")

    print("ROBUSTNESS (IS only)")
    trials = 0
    for label, spec in cases.items():
        targets = make_targets(close_returns.iloc[:split], universe, bil, spec, first_session, lag)
        sample = simulate(
            opens[universe].iloc[:split], closes[universe].iloc[:split], targets, first_session, rate
        )
        print(f"  {label} {json.dumps(summarize(sample, bil_returns), allow_nan=False)}")
        trials += 1

    targets = make_targets(close_returns, universe, bil, official, first_session, lag)
    daily = simulate(opens[universe], closes[universe], targets, first_session, rate)
    passive = simulate(
        opens[[benchmark]], closes[[benchmark]], {first_session: np.ones(1)}, first_session, rate
    )
    trials += 1
    is_daily, oos_daily = daily.iloc[: split - first_session], daily.iloc[split - first_session :]
    periods = {
        "is": summarize(is_daily, bil_returns),
        "oos": summarize(oos_daily, bil_returns),
        "full": summarize(daily, bil_returns),
        "benchmark": summarize(passive, bil_returns),
    }
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("The configured run did not trade in both periods.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(
        "LOOKAHEAD_CHECK: month-end close then later open; open-only sizing; "
        "price and ex-date history available by signal close; split-normalized quotes "
        "and causal distribution factors; variants ended at the IS cut."
    )
    print("已回测 | 待审查")
    captions = {"is": "IS", "oos": "OOS", "full": "FULL", "benchmark": f"BENCHMARK {benchmark}"}
    for key, caption in captions.items():
        print(f"{caption}: {json.dumps(periods[key], allow_nan=False)}")
    data_range = {
        "start": daily.index[0].date().isoformat(),
        "end": daily.index[-1].date().isoformat(),
        "warmup_start": closes.index[0].date().isoformat(),
        "is_end": is_daily.index[-1].date().isoformat(),
        "oos_start": oos_daily.index[0].date().isoformat(),
    }
    result = {"strategy": config["strategy"], "data_range": data_range, **periods}
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

"""Monthly sector allocation by minimum empirical Entropic Value-at-Risk."""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-8
FIRST_CLOSE = dict.fromkeys("XLB XLE XLF XLI XLK XLP XLU XLV XLY".split(), "1998-12-22")
FIRST_CLOSE.update(XLRE="2015-10-08", XLC="2018-06-19")


@dataclass(frozen=True)
class Specification:
    lookback_sessions: int
    confidence: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        if type(self.lookback_sessions) is not int or self.lookback_sessions < 2:
            raise ValueError("lookback_sessions must be an integer of at least two")
        if not 0 < self.confidence < 1:
            raise ValueError("confidence must lie strictly between zero and one")
        if not (0 <= self.cost_bps and 0 <= self.slippage_bps and self.drag < 1):
            raise ValueError("Cost and slippage must be nonnegative and total below 10000 bps")

    @property
    def drag(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def load_config():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    for key in ("price_start", "start", "is_end", "end"):
        config[key] = pd.Timestamp(config[key])
    if not config["price_start"] < config["start"] <= config["is_end"] < config["end"]:
        raise ValueError("Dates must satisfy price_start < start <= is_end < end")
    tickers = config["universe"]
    if not tickers or len(tickers) != len(set(tickers)) or not set(tickers) <= FIRST_CLOSE.keys():
        raise ValueError("universe must contain unique Select Sector SPDR symbols")
    if config["risk_free"] != "^IRX":
        raise ValueError("risk_free must be ^IRX for the T-bill discount-rate conversion")
    lag = config["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("execution_lag_sessions must be an integer of at least one")

    default = Specification(**config["default"])
    alternatives = {
        label: replace(default, **overrides)
        for label, overrides in config["robustness_is"].items()
    }
    if "default" in alternatives or len({default, *alternatives.values()}) != 1 + len(alternatives):
        raise ValueError("Each strategy specification must have a distinct label and parameters")
    return config, default, alternatives


def risk_free_returns(quotes, sessions):
    # Use the latest quote available before the return interval ends.
    prior = quotes.dropna().reindex(
        sessions - pd.Timedelta(days=1), method="ffill", tolerance=pd.Timedelta(days=10)
    )
    bill_price = 1.0 - prior.to_numpy() / 100 * 91 / 360
    if not (np.isfinite(bill_price) & (bill_price > 0)).all():
        raise ValueError("Missing or invalid prior ^IRX quote during the evaluation period")
    daily_rate = np.expm1(-np.log(bill_price) * 365.25 / (91 * SESSIONS_PER_YEAR))
    return pd.Series(daily_rate, index=sessions)


def validate_prices(close, sectors, config):
    if close.index.has_duplicates or not close.index.is_monotonic_increasing:
        raise ValueError("Price dates must be unique and increasing")
    start, end = config["price_start"], config["end"]
    close = close.loc[start:end]
    sector_close = close[sectors].dropna(how="all")
    if sector_close.empty or sector_close.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError(f"Missing sector prices near {end.date()}")
    for ticker in sectors:
        expected = max(start, pd.Timestamp(FIRST_CLOSE[ticker]))
        prices = sector_close[ticker]
        first = prices.first_valid_index()
        if first is None or not expected <= first <= expected + pd.Timedelta(days=7):
            raise ValueError(f"Unexpected start of price history for {ticker} near {expected.date()}")
        if not (np.isfinite(prices.loc[first:]) & (prices.loc[first:] > 0)).all():
            raise ValueError(f"Missing or invalid {ticker} close after {first.date()}")
    risk_free = risk_free_returns(close[config["risk_free"]], sector_close.loc[config["start"]:].index)
    return sector_close, risk_free


def load_prices(config):
    start, end = config["price_start"], config["end"]
    sectors = [ticker for ticker in config["universe"] if pd.Timestamp(FIRST_CLOSE[ticker]) <= end]
    if not sectors:
        raise ValueError("No configured ETF had launched by the end date")
    tickers = [*sectors, config["risk_free"]]
    ticker_key = sha256(",".join(sorted(tickers)).encode()).hexdigest()[:12]
    CACHE_DIR.mkdir(exist_ok=True)
    snapshot = CACHE_DIR / f"yahoo_adjusted_{start.date()}_{end.date()}_{ticker_key}.csv"
    if snapshot.exists():
        with snapshot.open(encoding="utf-8") as source:
            header = source.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {snapshot.name}")
            fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
            if fetched_at.tzinfo is None:
                raise ValueError(f"Missing timestamp offset in {snapshot.name}")
            close = pd.read_csv(source, index_col=0, parse_dates=True)
        sector_close, risk_free = validate_prices(close, sectors, config)
        return sector_close, risk_free, fetched_at

    with TemporaryDirectory(dir=CACHE_DIR) as vendor_cache:
        yf.set_tz_cache_location(vendor_cache)
        raw = yf.download(
            tickers,
            start=start.date().isoformat(),
            end=(end + pd.Timedelta(days=1)).date().isoformat(),
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=4,
            timeout=10,
        )
    if raw is None or raw.empty:
        raise RuntimeError("yfinance returned no daily prices for the configured symbols and dates")
    fetched_at = datetime.now(timezone.utc).replace(microsecond=0)
    close = raw["Close"].reindex(columns=tickers)
    close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
    sector_close, risk_free = validate_prices(close, sectors, config)

    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE_DIR, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            tmp.write(f"# fetched_at={fetched_at.isoformat()}\n")
            close.to_csv(tmp)
            tmp.flush()
            tmp_path.replace(snapshot)
        finally:
            tmp_path.unlink(missing_ok=True)
    return sector_close, risk_free, fetched_at


def minimum_evar_weights(returns, confidence):
    losses = -100 * returns  # Percentage points improve numerical scaling.
    n_scenarios, n_assets = losses.shape
    equal = np.full(n_assets, 1 / n_assets)
    if n_assets == 1:
        return equal
    log_tail = -np.log1p(-confidence)
    min_scale = 1e-8

    def objective(choice):
        # v = 1/u puts the empirical log-MGF in its jointly convex perspective form.
        weights, v = choice[:-1], choice[-1]
        losses_by_day = losses @ weights
        worst = losses_by_day.max()
        centered = (losses_by_day - worst) / v
        mass = np.exp(centered)
        total_mass = mass.sum()
        probabilities = mass / total_mass
        log_term = np.log(total_mass / n_scenarios) + log_tail
        return worst + v * log_term, np.r_[probabilities @ losses, log_term - probabilities @ centered]

    start_v = max(10 * min_scale, np.std(losses @ equal) / np.sqrt(2 * log_tail))
    budget = np.r_[np.ones(n_assets), 0.0]
    solution = minimize(
        objective, np.r_[equal, start_v], method="SLSQP", jac=True,
        bounds=[(0, 1)] * n_assets + [(min_scale, None)],
        constraints={"type": "eq", "fun": lambda choice: budget @ choice - 1,
                     "jac": lambda _choice: budget},
        options={"ftol": 1e-10, "maxiter": 200},
    )
    if not solution.success or not np.isfinite(solution.fun):
        raise RuntimeError(f"EVaR solver failed: {solution.message}")
    weights = np.clip(solution.x[:-1], 0.0, 1.0)
    if abs(weights.sum() - 1.0) > 1e-8:
        raise RuntimeError("EVaR solver did not satisfy the budget constraint")
    return weights / weights.sum()


def build_targets(returns, start, lag, spec, benchmark=False):
    sessions = returns.index
    months = sessions.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    daily_returns = returns.to_numpy()
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        first_row = signal_row + 1 - spec.lookback_sessions
        if first_row < 0 or fill_row >= len(sessions) or sessions[fill_row] < start:
            continue
        window = daily_returns[first_row:signal_row + 1]
        eligible = np.isfinite(window).all(axis=0)
        if not eligible.any():
            continue
        target = np.zeros(returns.shape[1])
        if benchmark:
            target[eligible] = 1 / eligible.sum()
        else:
            try:
                target[eligible] = minimum_evar_weights(window[:, eligible], spec.confidence)
            except RuntimeError as error:
                raise RuntimeError(f"Signal at {sessions[signal_row].date()}: {error}") from error
        targets[sessions[fill_row]] = target
    if not targets:
        raise ValueError("No executable month-end signal has sufficient estimation history")
    return targets


def simulate(returns, targets, drag):
    weights = np.zeros(returns.shape[1])
    daily_results = []
    # Price checks limit missing returns to dates at or before each fund's first close.
    for date, row in zip(returns.index, returns.fillna(0.0).to_numpy(), strict=True):
        gross_factor = 1.0 + weights @ row
        drifted = weights * (1.0 + row) / gross_factor
        weights = drifted
        turnover, trades = 0.0, 0
        if date in targets:
            target = targets[date]
            turnover = (np.abs(target - drifted).sum() + abs(1.0 - drifted.sum())) / 2

            # Old weights earn today's return. Fund the new positions at today's close,
            # paying both bps charges on the actual sum of buys and sells.
            def budget_gap(fraction):
                return fraction + drag * np.abs(fraction * target - drifted).sum() - 1.0

            fraction = brentq(budget_gap, 0, 1)
            trades = int(np.count_nonzero(np.abs(fraction * target - drifted) > TRADE_TOLERANCE))
            gross_factor *= fraction
            weights = target
        daily_results.append((gross_factor - 1, turnover, trades))
    return pd.DataFrame(daily_results, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    if len(daily_results) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    vol, excess_vol = float(returns.std()), float(excess.std())
    log_path = np.r_[0.0, np.log1p(returns.to_numpy()).cumsum()]
    years = len(returns) / SESSIONS_PER_YEAR
    annualizer = float(np.sqrt(SESSIONS_PER_YEAR))
    return {
        "cagr": float(np.expm1(log_path[-1] / years)),
        "ann_vol": vol * annualizer,
        "sharpe": float(returns.mean()) * annualizer / vol if vol else None,
        "sharpe_excess": float(excess.mean()) * annualizer / excess_vol if excess_vol else None,
        "max_drawdown": float(np.expm1(log_path - np.maximum.accumulate(log_path)).min()),
        "total_return": float(np.expm1(log_path[-1])),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    config, default, alternatives = load_config()
    close, risk_free, fetched_at = load_prices(config)
    start, is_end, lag = config["start"], config["is_end"], config["execution_lag_sessions"]
    returns = close.pct_change(fill_method=None)
    evaluation = returns.loc[start:]
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return closes for sector ETFs")
    print(f"OFFICIAL {default} | close-to-close execution lag: {lag} session(s) | IS ends {is_end.date()}")

    is_history = returns.loc[:is_end]
    is_evaluation = evaluation.loc[:is_end]
    print("ROBUSTNESS (IS only)")
    is_default_targets = build_targets(is_history, start, lag, default)
    for label, spec in {"default": default, **alternatives}.items():
        if (spec.lookback_sessions, spec.confidence) == (default.lookback_sessions, default.confidence):
            is_targets = is_default_targets
        else:
            is_targets = build_targets(is_history, start, lag, spec)
        if min(is_targets) != min(is_default_targets):
            raise ValueError(f"{label} needs additional warm-up for a common IS entry date")
        stats = metrics(simulate(is_evaluation, is_targets, spec.drag), risk_free)
        print(f"  {label} {spec} | {json.dumps(stats, allow_nan=False)}")

    targets = build_targets(returns, start, lag, default)
    equal_targets = build_targets(returns, start, lag, default, benchmark=True)
    official = period_metrics(simulate(evaluation, targets, default.drag), risk_free, is_end)
    benchmark_name = "monthly_equal_weight_sectors"
    benchmark = period_metrics(simulate(evaluation, equal_targets, default.drag), risk_free, is_end)
    for period in ("is", "oos", "full"):
        print(f"{period.upper()} strategy | {json.dumps(official[period], allow_nan=False)}")
        print(f"{period.upper()} {benchmark_name} | {json.dumps(benchmark[period], allow_nan=False)}")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation.index[0].date()), "end": str(evaluation.index[-1].date())},
        **official,
        "benchmark": {"name": benchmark_name, **benchmark},
    }
    print(f"PARAM_COMBOS_TRIED: {1 + len(alternatives)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()

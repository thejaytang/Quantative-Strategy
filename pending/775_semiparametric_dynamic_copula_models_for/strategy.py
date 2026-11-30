"""Rolling empirical beta copula allocation for U.S.-listed country ETFs.

Paper: https://arxiv.org/abs/2504.12266
Research references for this independent implementation:
https://github.com/savitapareek/copula-portfolio-optimization (license unspecified)
https://jds-online.org/journal/JDS/article/1488/file/14614 (journal supplement)
https://cran.r-project.org/package=copula (GPL-3-or-later)
https://raw.githubusercontent.com/cran/copula/master/R/empCopula.R (GPL-3-or-later)
https://pypi.org/project/copulae/ (MIT)
https://copulae.readthedocs.io/en/latest/_modules/copulae/empirical/empirical.html (MIT)
https://www.quantconnect.com/docs/v2/writing-algorithms/machine-learning/popular-libraries/copula
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import stdtrit
from scipy.stats import t
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    scenarios: int
    student_df_min: float
    student_df_max: float
    seed: int

    def __post_init__(self):
        if self.lookback_sessions < 30 or self.scenarios < 100:
            raise ValueError("Need at least 30 return observations and 100 scenarios")
        if not 2 < self.student_df_min < self.student_df_max or self.seed < 0:
            raise ValueError("Invalid Student-t degrees of freedom bounds or random seed")


def validate_prices(raw, dates, columns):
    start, end = dates
    if raw.empty or not raw.index.is_monotonic_increasing or not raw.index.is_unique:
        raise ValueError("Daily panel is empty, out of order, or has duplicate sessions")
    if not 0 <= (raw.index[0] - start).days <= 4 or not 0 <= (end - raw.index[-1]).days <= 4:
        raise ValueError("Daily prices do not cover the requested range")
    if not raw.columns.equals(columns):
        raise ValueError("Unexpected daily price columns")
    invalid = ~np.isfinite(raw) | raw.lt(0)
    invalid.loc[:, ["Open", "Close"]] |= raw.loc[:, ["Open", "Close"]].eq(0)
    if invalid.to_numpy().any():
        row, col = np.argwhere(invalid.to_numpy())[0]
        raise ValueError(f"Missing or invalid {raw.columns[col]} on {raw.index[row].date()}")


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    signature = sha256(",".join(tickers).encode()).hexdigest()[:12]
    path = cache_dir / f"yf_daily_{start.date()}_{end.date()}_{signature}.csv"
    columns = pd.MultiIndex.from_product([FIELDS, tickers])
    if path.exists():
        with path.open() as cache:
            fetched_at = cache.readline().strip().removeprefix("DATA_FETCHED_AT: ")
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(cache, header=[0, 1], index_col=0, parse_dates=True)
        validate_prices(raw, (start, end), columns)
        return raw, fetched_at

    # Keep yfinance's incidental request caches inside the strategy directory.
    with TemporaryDirectory(dir=cache_dir) as request_cache:
        yf.set_tz_cache_location(request_cache)
        bars = yf.download(
            list(tickers),
            start=start.isoformat()[:10],
            end=(end + pd.Timedelta(days=1)).isoformat()[:10],
            interval="1d",
            auto_adjust=False,
            actions=True,
            repair=False,
            keepna=True,
            ignore_tz=True,
            threads=False,
            timeout=12,
            progress=False,
        )
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    raw = bars.reindex(columns=columns)
    # Yahoo can omit the capital gains field for an ETF with no such events.
    raw["Capital Gains"] = raw["Capital Gains"].fillna(0.0)
    validate_prices(raw, (start, end), columns)

    with NamedTemporaryFile(mode="w", dir=cache_dir, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(f"DATA_FETCHED_AT: {fetched_at}\n")
            raw.to_csv(temporary)
            temporary.flush()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return raw, fetched_at


def total_return_prices(raw):
    # Yahoo history is already split-adjusted. Forward reinvestment uses only the
    # ex-date cash distribution and opening quote. The same scale applies at close.
    opens = raw["Open"]
    distributions = raw["Dividends"] + raw["Capital Gains"]
    reinvestment_scale = (1.0 + distributions / opens).cumprod()
    return opens * reinvestment_scale, raw["Close"] * reinvestment_scale


def fit_student(returns, df_bounds):
    center = returns.mean()
    volatility = returns.std(ddof=1)
    if volatility <= 0:
        raise ValueError("Cannot fit a Student-t margin to a constant return series")
    standardized = (returns - center) / volatility

    def negative_log_likelihood(parameters):
        df, location, log_scale = parameters
        return -t.logpdf(standardized, df, loc=location, scale=np.exp(log_scale)).sum()

    result = minimize(
        negative_log_likelihood,
        x0=[np.clip(8.0, *df_bounds), 0.0, 0.0],
        bounds=[df_bounds, (None, None), (-7.0, 3.0)],
        method="L-BFGS-B",
        options={"ftol": 1e-9, "maxiter": 150},
    )
    if not result.success or not np.isfinite(result.fun):
        raise RuntimeError(f"Student-t margin fit failed: {result.message}")
    df, location, log_scale = result.x
    return df, center + volatility * location, volatility * np.exp(log_scale)


def copula_covariance(window, model, signal_date):
    sample_size, asset_count = window.shape
    rng = np.random.default_rng([model.seed, int(signal_date.strftime("%Y%m%d"))])
    # A continuous fitted marginal preserves ranks. Break ties within each asset
    # using seeded random order so the ranks still form a permutation.
    sorted_rows = np.lexsort((rng.random(window.shape), window), axis=0)
    ranks = np.empty_like(sorted_rows)
    np.put_along_axis(ranks, sorted_rows, np.arange(1, sample_size + 1)[:, None], axis=0)
    shapes = ranks[rng.integers(sample_size, size=model.scenarios)]
    uniforms = rng.beta(shapes, sample_size + 1 - shapes)
    eps = np.finfo(float).eps
    uniforms = np.clip(uniforms, eps, 1.0 - eps)

    scenarios = np.empty((model.scenarios, asset_count))
    df_bounds = (model.student_df_min, model.student_df_max)
    for column in range(asset_count):
        df, location, scale = fit_student(window[:, column], df_bounds)
        scenarios[:, column] = location + scale * stdtrit(df, uniforms[:, column])
    return np.cov(scenarios, rowvar=False)


def minimum_variance(covariance, expected_returns):
    ones = np.ones(len(expected_returns))
    equal_weights = ones / len(ones)
    # Center the return constraint at the equal-weight training mean.
    relative_means = expected_returns - expected_returns.mean()
    relative_means /= max(np.abs(relative_means).max(), 1e-10)
    covariance = covariance / np.diag(covariance).mean()
    solution = minimize(
        lambda weights: weights @ covariance @ weights,
        equal_weights,
        jac=lambda weights: 2.0 * (covariance @ weights),
        method="SLSQP",
        bounds=[(0.0, 1.0)] * len(ones),
        constraints=[
            {
                "type": "eq",
                "fun": lambda weights: weights.sum() - 1.0,
                "jac": lambda weights: ones,
            },
            {
                "type": "ineq",
                "fun": lambda weights: weights @ relative_means,
                "jac": lambda weights: relative_means,
            },
        ],
        options={"ftol": 1e-11, "maxiter": 150},
    )
    weights = solution.x
    if (
        not solution.success
        or not np.isfinite(weights).all()
        or np.min(weights) < -1e-10
        or abs(weights.sum() - 1.0) > 1e-8
        or weights @ relative_means < -1e-8
    ):
        raise RuntimeError(f"Constrained minimum variance failed: {solution.message}")
    weights = np.maximum(weights, 0.0)
    return weights / weights.sum()


def rebalance_schedule(sessions, start, lag, warmup):
    months = sessions.to_period("M")
    # Signal on each month-end; the default lag fills on the next session's open.
    # A month-end without a later session in the panel has no fill.
    signal_rows = np.flatnonzero(months[1:] != months[:-1])
    schedule = {}
    for signal_row in signal_rows:
        fill_row = signal_row + lag
        if fill_row >= len(sessions) or sessions[fill_row] < start:
            continue
        if signal_row < warmup:
            raise ValueError("Insufficient warm-up before the first eligible monthly fill")
        schedule[sessions[fill_row]] = signal_row
    if not schedule:
        raise ValueError("No monthly rebalances in the configured period")
    return schedule


def build_targets(closes, schedule, model, use_sample_covariance=False):
    returns = (100.0 * np.log(closes).diff()).to_numpy()
    targets = {}
    for fill_date, signal_row in schedule.items():
        signal_date = closes.index[signal_row]
        window = returns[signal_row + 1 - model.lookback_sessions : signal_row + 1]
        try:
            covariance = (
                np.cov(window, rowvar=False)
                if use_sample_covariance
                else copula_covariance(window, model, signal_date)
            )
            targets[fill_date] = minimum_variance(covariance, window.mean(axis=0))
        except (ValueError, RuntimeError) as error:
            raise RuntimeError(f"Could not compute weights on {signal_date.date()}") from error
    return targets


def rebalance_at_open(positions, open_prices, cash, target, friction):
    current = positions * open_prices
    available = current.sum() + cash

    # Solve for the post-friction invested value. Retain the feasible side of the
    # bracket so target value plus fees never exceeds available resources.
    lower, upper = 0.0, available
    for _ in range(48):
        invested = (lower + upper) / 2.0
        proposed = invested * target
        traded = np.abs(proposed - current).sum()
        if proposed.sum() + friction * traded <= available:
            lower = invested
        else:
            upper = invested

    proposed = lower * target
    changes = np.abs(proposed - current)
    cash = available - (proposed.sum() + friction * changes.sum())
    if cash < 0:
        raise RuntimeError("Opening rebalance exceeded available resources")
    n_trades = int(np.count_nonzero(changes > 1e-10 * available))
    return proposed / open_prices, cash, changes.sum() / available, n_trades


def simulate(opens, closes, fill_weights, friction):
    positions = np.zeros(opens.shape[1])
    cash, previous_value = 1.0, 1.0
    sessions = opens.index[opens.index >= min(fill_weights)]
    rows = []
    for date, open_prices, close_prices in zip(
        sessions, opens.loc[sessions].to_numpy(), closes.loc[sessions].to_numpy(), strict=True
    ):
        turnover, trades = 0.0, 0
        if date in fill_weights:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, open_prices, cash, fill_weights[date], friction
            )
        value = positions @ close_prices + cash
        rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=sessions, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("Each evaluation period must cover at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    if not np.isfinite(excess).all():
        raise ValueError("Missing daily returns for the excess Sharpe calculation")
    growth = np.r_[1.0, (1.0 + returns).cumprod()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility) if volatility else None,
        "sharpe_excess": (
            float(excess.mean() * annualizer / excess_volatility) if excess_volatility else None
        ),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, oos_start):
    is_rows = daily_results.index < oos_start
    return {
        "is": metrics(daily_results.loc[is_rows], risk_free),
        "oos": metrics(daily_results.loc[~is_rows], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    universe = cfg["universe"]
    risk_free_ticker = cfg["risk_free"]
    tickers = [*universe, risk_free_ticker]
    if len(universe) < 2 or len(tickers) != len(set(tickers)) or risk_free_ticker != "BIL":
        raise ValueError("Use at least two distinct U.S.-listed assets and BIL for excess Sharpe")
    data_start, start, oos_start, end = (
        pd.Timestamp(cfg[key]) for key in ("data_start", "backtest_start", "oos_start", "end_date")
    )
    lag = cfg["signal_lag_sessions"]
    if not data_start < start < oos_start < end or type(lag) is not int or lag < 1:
        raise ValueError("Invalid study dates or signal lag")
    if cfg["rebalance"] != "monthly":
        raise ValueError("Only monthly rebalancing is supported")
    model = Model(**cfg["model"])
    costs = [cfg["cost_bps"], cfg["slippage_bps"]]
    friction = sum(costs) / 10_000
    stress = cfg["robustness"]["friction_multiplier"]
    if min(costs) < 0 or not 0 < friction < friction * stress < 1.0:
        raise ValueError("Invalid transaction costs, slippage, or stress multiplier")
    sensitivity = cfg["robustness"]["lookback_sessions"]
    if len(set([*sensitivity, model.lookback_sessions])) != len(sensitivity) + 1:
        raise ValueError("Each sensitivity lookback must be distinct from the default and others")

    raw, fetched_at = load_prices(tickers, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward ex-date open reinvestment", flush=True)
    opens, closes = total_return_prices(raw)
    risk_free = closes[risk_free_ticker].pct_change()
    opens, closes = opens[universe], closes[universe]
    max_lookback = max(model.lookback_sessions, *sensitivity)

    # Restrict variants to the IS data before fitting or simulating them.
    is_opens = opens.loc[opens.index < oos_start]
    is_closes = closes.loc[closes.index < oos_start]
    is_risk_free = risk_free.loc[is_opens.index]
    is_schedule = rebalance_schedule(is_closes.index, start, lag, max_lookback)
    default_is_targets = build_targets(is_closes, is_schedule, model)
    trials = 1
    print("ROBUSTNESS (IS only)", flush=True)
    variants = [
        (f"lookback_{lookback}", replace(model, lookback_sessions=lookback), False, friction)
        for lookback in sensitivity
    ]
    variants.extend(
        [
            ("sample_covariance", model, True, friction),
            (f"friction_{stress:g}x", model, False, friction * stress),
        ]
    )
    for name, variant, use_sample_covariance, rate in variants:
        targets = (
            default_is_targets
            if variant == model and not use_sample_covariance
            else build_targets(is_closes, is_schedule, variant, use_sample_covariance)
        )
        daily_results = simulate(is_opens, is_closes, targets, rate)
        trials += 1
        print(f"  {name}: {json.dumps(metrics(daily_results, is_risk_free), allow_nan=False)}", flush=True)

    schedule = rebalance_schedule(closes.index, start, lag, max_lookback)
    oos_schedule = {date: row for date, row in schedule.items() if date >= oos_start}
    targets = default_is_targets | build_targets(closes, oos_schedule, model)
    official_daily = simulate(opens, closes, targets, friction)
    official = period_metrics(official_daily, risk_free, oos_start)
    if min(official["is"]["n_trades"], official["oos"]["n_trades"]) < 1:
        raise RuntimeError("The official setup must execute trades in both evaluation periods")

    equal = np.full(len(universe), 1.0 / len(universe))
    equal_daily = simulate(opens, closes, dict.fromkeys(schedule, equal), friction)
    benchmark = period_metrics(equal_daily, risk_free, oos_start)
    for period, summary in official.items():
        print(f"{period.upper()} strategy: {json.dumps(summary, allow_nan=False)}")
        print(f"{period.upper()} equal-weight benchmark: {json.dumps(benchmark[period], allow_nan=False)}")

    first_fill = min(targets)
    print(f"FIRST_SIGNAL: {closes.index[schedule[first_fill]].date()} close")
    print(f"FIRST_FILL: {first_fill.date()} open")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("状态: 已回测，待审查")
    results = {
        "strategy": cfg["strategy"],
        "data_range": {
            "start": official_daily.index[0].date().isoformat(),
            "end": official_daily.index[-1].date().isoformat(),
        },
        **official,
        "benchmark": {"name": "monthly_equal_weight", **benchmark["full"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    # These small rolling fits run faster without BLAS worker startup costs.
    with threadpool_limits(limits=1, user_api="blas"):
        main()

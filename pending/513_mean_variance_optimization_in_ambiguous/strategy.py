"""Monthly Bayesian mean-variance research strategy for public ETF data."""

import json
import signal
import sys
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

sys.dont_write_bytecode = True
if __name__ == "__main__":
    signal.alarm(840)

import numpy as np
import pandas as pd
import yaml
from pandas.tseries.holiday import USFederalHolidayCalendar
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, dividend- and split-adjusted daily Close"


@dataclass(frozen=True)
class Model:
    prior_sessions: int
    learning_sessions: int
    horizon_sessions: int
    covariance_diagonal_weight: float
    risk_aversion: float
    ambiguity_premium: float
    cost_bps: float
    slippage_bps: float

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


def cached_csv(source, request, fetch):
    digest = sha256(json.dumps(request).encode()).hexdigest()[:16]
    path = CACHE / f"{source}_{digest}.csv"
    if path.exists():
        with path.open(encoding="utf-8") as handle:
            fetched_at = handle.readline().strip().removeprefix("# fetched_at=")
            datetime.fromisoformat(fetched_at)
            data = pd.read_csv(handle, index_col=0, parse_dates=[0])
        return data, fetched_at

    data = fetch()
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as handle:
        temp_path = Path(handle.name)
        handle.write(f"# fetched_at={fetched_at}\n")
        data.to_csv(handle, index_label="date")
    temp_path.replace(path)
    return data, fetched_at


def download_prices(tickers, data_start, end):
    import yfinance as yf

    # Yahoo's end date is exclusive.
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=CACHE, prefix=".yfinance-") as temporary_cache:
        yf.set_tz_cache_location(temporary_cache)
        for _ in range(2):
            raw = yf.download(
                tickers, start=data_start.date().isoformat(), end=end_exclusive,
                auto_adjust=True, interval="1d", ignore_tz=True, multi_level_index=True,
                progress=False, threads=False, timeout=12,
            )
            if raw is None or raw.empty or "Close" not in raw.columns.get_level_values(0):
                continue
            prices = raw["Close"].reindex(columns=tickers).sort_index()
            if prices.isna().any().any() or not np.isfinite(prices).all().all():
                continue
            if (prices > 0).all().all() and end - prices.index[-1] <= pd.Timedelta(days=7):
                return prices
    raise RuntimeError("Yahoo Finance did not supply complete adjusted closes for " + ", ".join(tickers))


def download_yields(series, data_start, end):
    params = urlencode({
        "id": series,
        "cosd": (data_start - pd.Timedelta(days=30)).date().isoformat(),
        "coed": end.date().isoformat(),
    })
    with urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?" + params, timeout=20) as reply:
        raw = pd.read_csv(reply, index_col=0, parse_dates=[0], na_values=["."])
    yields = raw[[series]].dropna().sort_index() / 100
    if yields.empty or end - yields.index[-1] > pd.Timedelta(days=10):
        raise RuntimeError(f"FRED did not supply the requested coverage for {series}")
    return yields


def lagged_yields(observations, dates, lag):
    holidays = USFederalHolidayCalendar().holidays(
        start=observations.index[0], end=dates[-1] + pd.Timedelta(days=3 * lag + 10)
    )
    # The second federal business day leaves room for next-day, post-close H.15 publication.
    release_dates = np.busday_offset(
        observations.index.to_numpy(dtype="datetime64[D]"), lag, roll="backward",
        holidays=holidays.to_numpy(dtype="datetime64[D]"),
    )
    dated = observations.set_axis(pd.DatetimeIndex(release_dates))
    dated = dated.groupby(level=0).last()
    return dated.reindex(dates, method="ffill")


def target_weights(prior, recent, annual_yield, model):
    covariance = np.cov(prior, rowvar=False, ddof=1)
    covariance = np.atleast_2d(covariance)
    shrinkage = model.covariance_diagonal_weight
    daily_cov = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))

    # With common daily covariance, the two disjoint samples contribute precision
    # in proportion to their lengths.
    sample_size = len(prior) + len(recent)
    posterior_mean = (prior.sum(axis=0) + recent.sum(axis=0)) / sample_size
    posterior_cov = daily_cov / sample_size

    horizon = model.horizon_sessions
    cash_daily = np.expm1(np.log1p(annual_yield) / SESSIONS_PER_YEAR)
    excess_mean = horizon * (posterior_mean - cash_daily)
    market_risk = model.risk_aversion * horizon * daily_cov
    drift_risk = (model.risk_aversion + model.ambiguity_premium) * horizon**2 * posterior_cov
    penalty = market_risk + drift_risk

    n_assets = len(posterior_mean)
    result = minimize(
        lambda weights: 0.5 * weights @ penalty @ weights - excess_mean @ weights,
        x0=np.zeros(n_assets),
        jac=lambda weights: penalty @ weights - excess_mean,
        bounds=[(0.0, 1.0)] * n_assets,
        constraints=[{
            "type": "ineq",
            "fun": lambda weights: 1.0 - weights.sum(),
            "jac": lambda weights: -np.ones(n_assets),
        }],
        method="SLSQP", options={"ftol": 1e-12, "maxiter": 150},
    )
    if not result.success or result.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f"Mean-variance solve failed: {result.message}")
    weights = np.where(result.x < 1e-9, 0.0, result.x)
    return weights / max(1.0, weights.sum())


def monthly_targets(returns, annual_yields, lag, first_session, model):
    dates = returns.index
    returns = returns.to_numpy()
    annual_yields = annual_yields.to_numpy()
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = {}
    for signal_row in month_ends:
        fill_row = signal_row + lag
        if not first_session <= fill_row < len(dates):
            continue
        prior_end = signal_row + 1 - model.learning_sessions
        prior_start = prior_end - model.prior_sessions
        if prior_start < 1:
            raise ValueError("Increase the warm-up history for the requested lookbacks")
        targets[dates[fill_row]] = target_weights(
            returns[prior_start:prior_end], returns[prior_end:signal_row + 1],
            annual_yields[signal_row], model,
        )
    return targets


def simulate(returns, cash_returns, targets, friction):
    weights = np.zeros(returns.shape[1])
    rows = []
    for date, asset_returns, cash_return in zip(
        returns.index, returns.to_numpy(), cash_returns.to_numpy(), strict=True
    ):
        # Mark the old portfolio through today's close before applying the fill.
        marked = weights * (1.0 + asset_returns)
        cash_weight = max(0.0, 1.0 - weights.sum())
        growth = marked.sum() + cash_weight * (1.0 + cash_return)
        weights = marked / growth
        turnover, n_trades = 0.0, 0
        if date in targets:
            target = targets[date]

            # Size trades from post-cost capital so the new weights are self-financing.
            def remaining_equation(remaining):
                traded = np.abs(remaining * target - weights).sum()
                return remaining + friction * traded - 1.0

            remaining = brentq(remaining_equation, 0.0, 1.0, xtol=1e-14)
            trades = np.abs(remaining * target - weights)
            turnover = float(trades.sum())
            n_trades = int(np.count_nonzero(trades > 1e-8))
            growth *= remaining
            weights = target
        rows.append((growth - 1.0, turnover, n_trades))
    return pd.DataFrame(rows, index=returns.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, excess_reference):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each period needs at least two evaluation sessions")
    excess = returns - excess_reference.loc[returns.index]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * scale),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 1e-12 else None,
        "sharpe_excess": (
            float(scale * excess.mean() / excess_volatility) if excess_volatility > 1e-12 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    model = Model(**config["model"])
    cases = [(label, replace(model, **changes)) for label, changes in config["robustness"]]
    universe = config["universe"]
    benchmark_ticker = config["benchmark_ticker"]
    excess_ticker = config["excess_ticker"]
    fred_series = config["fred_series"]
    tickers = sorted(set([*universe, benchmark_ticker, excess_ticker]))
    if not universe or len(set(universe)) != len(universe):
        raise ValueError("The universe must contain distinct ETF symbols")
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < start < is_end < end < pd.Timestamp.now().normalize():
        raise ValueError("Use ordered dates ending on a completed day")
    lag = config["execution_lag_sessions"]
    fred_lag = config["fred_lag_business_days"]
    if not isinstance(lag, int) or lag < 1 or not isinstance(fred_lag, int) or fred_lag < 2:
        raise ValueError("Use at least one execution session and two FRED business days")
    for spec in [model, *(spec for _, spec in cases)]:
        if (
            spec.prior_sessions < 2 or spec.learning_sessions < 1 or spec.horizon_sessions < 1
            or not 0 <= spec.covariance_diagonal_weight <= 1
            or not spec.risk_aversion > 0 or not spec.ambiguity_premium >= 0
            or min(spec.cost_bps, spec.slippage_bps) < 0 or not 0 <= spec.friction < 1
        ):
            raise ValueError(f"Invalid model parameters: {spec}")

    CACHE.mkdir(exist_ok=True)
    date_request = [data_start.date().isoformat(), end.date().isoformat()]
    prices, price_fetched_at = cached_csv(
        "yfinance_adjusted_close", [tickers, *date_request],
        lambda: download_prices(tickers, data_start, end),
    )
    yields, fred_fetched_at = cached_csv(
        "fred_yield", [fred_series, *date_request],
        lambda: download_yields(fred_series, data_start, end),
    )
    returns = prices.pct_change(fill_method=None)
    annual_yields = lagged_yields(yields[fred_series], prices.index, fred_lag)
    days = prices.index.to_series().diff().dt.days
    cash_returns = np.expm1(np.log1p(annual_yields.shift(1)) * days / 365.0)
    reference = returns[excess_ticker]
    risky_returns = returns[universe]
    evaluation = risky_returns.loc[start:end]
    first_session = prices.index.get_loc(evaluation.index[0])
    if not np.isfinite(cash_returns.loc[evaluation.index]).all():
        raise ValueError("Missing lagged FRED yields for the evaluation period")

    print(f"DATA_FETCHED_AT: {max(price_fetched_at, fred_fetched_at)}", flush=True)
    print(f"SOURCE_FETCHED_AT: yfinance={price_fetched_at} FRED={fred_fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"EXCESS_SHARPE_REFERENCE: {excess_ticker}")
    print(f"BENCHMARK: {benchmark_ticker} buy-and-hold")

    # Only the default model sees evaluation sessions after the split.
    robustness = []
    is_evaluation = evaluation.loc[:is_end]
    for label, spec in cases:
        targets = monthly_targets(
            risky_returns.loc[:is_end], annual_yields.loc[:is_end], lag, first_session, spec
        )
        sample = simulate(is_evaluation, cash_returns.loc[is_evaluation.index], targets, spec.friction)
        robustness.append((label, metrics(sample, reference.loc[:is_end])))

    targets = monthly_targets(risky_returns, annual_yields, lag, first_session, model)
    evaluation_cash = cash_returns.loc[evaluation.index]
    daily_results = simulate(evaluation, evaluation_cash, targets, model.friction)
    first_date = evaluation.index[0]
    benchmark_results = simulate(
        returns.loc[evaluation.index, [benchmark_ticker]], evaluation_cash,
        {first_date: np.ones(1)}, model.friction,
    )
    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": first_date.date().isoformat(),
            "end": evaluation.index[-1].date().isoformat(),
        },
    }
    benchmark = {}
    for label, period in (
        ("is", evaluation.index[evaluation.index <= is_end]),
        ("oos", evaluation.index[evaluation.index > is_end]),
        ("full", evaluation.index),
    ):
        output[label] = metrics(daily_results.loc[period], reference)
        benchmark[label] = metrics(benchmark_results.loc[period], reference)
        print(f"{label.upper()}: {json.dumps(output[label], allow_nan=False)}")
        print(f"BENCHMARK_{label.upper()}: {json.dumps(benchmark[label], allow_nan=False)}")
    output["benchmark"] = benchmark["full"]
    print("ROBUSTNESS (IS ONLY)")
    print(f"default: {json.dumps(output['is'], allow_nan=False)}")
    for label, row in robustness:
        print(f"{label}: {json.dumps(row, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(robustness)}")
    print(f"RESULTS_JSON: {json.dumps(output, allow_nan=False)}")


if __name__ == "__main__":
    try:
        main()
    finally:
        signal.alarm(0)

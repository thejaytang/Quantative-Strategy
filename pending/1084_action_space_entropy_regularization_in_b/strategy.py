"""Monthly empirical-Bayes sector allocation, C544.

Source: Action-Space Entropy Regularization in Bayesian Markowitz, Andy Au (2026).
https://arxiv.org/abs/2602.16862 and https://arxiv.org/html/2602.16862v4 (CC BY-SA 4.0).
Estimator: Bayes-Stein Estimation for Portfolio Analysis, Philippe Jorion (1986).
https://doi.org/10.2307/2331042 (copyright University of Washington, 1986).
Open-source references, consulted for estimator design with original code here:
skfolio, BSD-3-Clause, https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/expected_returns/_shrunk_mu.py
https://skfolio.org/generated/skfolio.moments.ShrunkMu.html and https://pypi.org/project/skfolio/
Riskfolio-Lib, BSD-3-Clause, https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ParamsEstimation.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md and https://pypi.org/project/riskfolio-lib/
Data source: Yahoo Finance, https://finance.yahoo.com/ via yfinance (Apache-2.0).
"""

import json
import re
import signal
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import Bounds, LinearConstraint, minimize


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-10
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, Yahoo split-adjusted Open/Close, "
    "ex-date dividends and capital gains added explicitly"
)


# --- DATA FETCH (network) ---
def fetch_quotes(tickers, start, end):
    """Return the unfiltered yfinance table and the UTC time of its snapshot."""
    from datetime import datetime, timezone
    from io import BytesIO
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    import yfinance as yf
    from curl_cffi.requests import Session

    class FinanceSession(Session):
        def request(self, method, url, **kwargs):
            chart_hosts = ("https://query1.finance.yahoo.com/", "https://query2.finance.yahoo.com/")
            if not url.startswith(chart_hosts):
                raise PermissionError("Only Yahoo Finance chart hosts are enabled")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    symbol_key = "_".join(sorted(tickers))
    path = cache / f"yahoo_daily_actions_{start.date()}_{end.date()}_{symbol_key}.csv"

    if path.exists():
        snapshot = path.read_bytes()
    else:
        with TemporaryDirectory(dir=cache, prefix=".yfinance-") as client_cache:
            yf.set_tz_cache_location(client_cache)
            with FinanceSession(impersonate="chrome") as session:
                raw = yf.download(
                    tickers=sorted(tickers), start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d", auto_adjust=False, actions=True, repair=False,
                    group_by="ticker", multi_level_index=True, ignore_tz=True,
                    keepna=True, threads=4, progress=False, timeout=15, session=session,
                )
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance did not return daily quotes")
        try:
            for ticker in tickers:
                bars = raw[ticker][["Open", "Close", "Dividends", "Stock Splits"]]
                if bars.isna().any().any():
                    raise ValueError(f"Incomplete daily quotes for {ticker}")
        except KeyError as exc:
            raise ValueError("Yahoo Finance response omitted a ticker or required field") from exc
        if not (start <= raw.index[0] <= start + pd.Timedelta(days=7)
                and end - pd.Timedelta(days=7) <= raw.index[-1] <= end):
            raise ValueError("Yahoo Finance response does not cover the requested dates")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance exposes a DataFrame. Serialize every returned column and row unchanged.
        snapshot = f"# fetched_at={fetched_at}\n".encode() + raw.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache, prefix=".yahoo-", delete=False) as stream:
            temporary_path = Path(stream.name)
            stream.write(snapshot)
        try:
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)

    first_line, payload = snapshot.split(b"\n", 1)
    if not first_line.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {path}")
    fetched_at = datetime.fromisoformat(first_line[len(b"# fetched_at="):].decode())
    if fetched_at.tzinfo is None:
        raise ValueError(f"Fetch timestamp has no timezone in {path}")
    raw = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at.isoformat()
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    risk_aversion: float
    covariance_diagonal_weight: float
    max_weight: float
    cost_horizon_sessions: int


@dataclass(frozen=True)
class Execution:
    lag_sessions: int
    cost_bps: float
    slippage_bps: float

    @property
    def rate(self):
        return (self.cost_bps + self.slippage_bps) / 10_000.0


def market_inputs(raw, tickers, start, end):
    """Validate the common trading calendar and separate bars from ex-date events."""
    dates = raw.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.empty or dates.has_duplicates
            or dates.hasnans or not dates.is_monotonic_increasing
            or not start <= dates[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("Expected a complete, ordered daily Yahoo Finance snapshot")

    fields = {}
    for field in ("Open", "Close", "Dividends", "Stock Splits", "Capital Gains"):
        series = []
        for ticker in tickers:
            key = (ticker, field)
            if field == "Capital Gains" and key not in raw.columns:
                series.append(pd.Series(0.0, index=dates, name=ticker))
            else:
                series.append(raw[key].rename(ticker))
        frame = pd.concat(series, axis=1)
        if not np.isfinite(frame.to_numpy()).all() or (frame < 0).any().any():
            raise ValueError(f"Invalid or missing {field} on the shared ETF calendar")
        fields[field] = frame

    opens, closes = fields["Open"], fields["Close"]
    if (opens <= 0).any().any() or (closes <= 0).any().any():
        raise ValueError("Nonpositive price in daily ETF quotes")
    splits = fields["Stock Splits"]
    split_rows = splits.iloc[1:].to_numpy() > 0
    overnight_ratios = (opens / closes.shift(1)).iloc[1:].to_numpy()[split_rows]
    split_ratios = splits.iloc[1:].to_numpy()[split_rows]
    if np.any(np.abs(np.log(overnight_ratios)) >= np.abs(np.log(overnight_ratios * split_ratios))):
        raise ValueError("Price discontinuity at a reported split, check Yahoo split basis")
    distributions = fields["Dividends"] + fields["Capital Gains"]
    return opens, closes, distributions, int(np.count_nonzero(split_rows))


def bayes_stein_moments(window, diagonal_weight):
    """Daily drift and predictive covariance from the trailing return window."""
    observations, assets = window.shape
    mean = window.mean(axis=0)
    sample_covariance = np.cov(window, rowvar=False)
    covariance = ((1.0 - diagonal_weight) * sample_covariance
                  + diagonal_weight * np.diag(np.diag(sample_covariance)))

    ones = np.ones(assets)
    precision_ones = np.linalg.solve(covariance, ones)
    precision_sum = ones @ precision_ones
    target = (precision_ones @ mean) / precision_sum
    deviation = mean - target
    distance = deviation @ np.linalg.solve(covariance, deviation)
    prior_weight = (assets + 2) / (assets + 2 + observations * distance)
    posterior_mean = mean - prior_weight * deviation

    # Express the predictive covariance correction without dividing by 1 - prior_weight.
    predictive = (covariance * (1.0 + (1.0 - prior_weight) / observations)
                  + (prior_weight / ((observations + 1 - prior_weight) * precision_sum))
                  * np.outer(ones, ones))
    return posterior_mean, predictive


def allocate(window, prior_weights, model, rate):
    """Solve long-only mean–variance utility with a linear turnover penalty."""
    mean, covariance = bayes_stein_moments(window, model.covariance_diagonal_weight)
    assets = len(mean)
    horizon = model.cost_horizon_sessions
    utility_scale = SESSIONS_PER_YEAR
    risk = utility_scale * model.risk_aversion * covariance
    drift = utility_scale * mean
    cost = utility_scale * rate / horizon
    ones = np.ones(assets)
    zeros = np.zeros(assets)
    identity = np.eye(assets)

    # The second vector bounds each absolute change from the signal-close allocation.
    budget = LinearConstraint(np.r_[ones, zeros], 1.0, 1.0)
    turnover = LinearConstraint(
        np.block([[identity, -identity], [-identity, -identity]]),
        -np.inf, np.r_[prior_weights, -prior_weights],
    )
    bounds = Bounds(np.zeros(2 * assets), np.r_[ones * model.max_weight, ones * np.inf])
    equal = ones / assets

    def objective(decision):
        weights, changes = np.split(decision, 2)
        return 0.5 * weights @ risk @ weights - drift @ weights + cost * changes.sum()

    def gradient(decision):
        return np.r_[risk @ decision[:assets] - drift, cost * ones]

    solved = minimize(
        objective, np.r_[equal, np.abs(equal - prior_weights)], jac=gradient,
        method="SLSQP", bounds=bounds, constraints=(budget, turnover),
        options={"ftol": 1e-11, "maxiter": 120},
    )
    if not solved.success or not np.isfinite(solved.x).all():
        raise RuntimeError(f"Mean–variance optimization failed: {solved.message}")
    weights = np.clip(solved.x[:assets], 0.0, model.max_weight)
    if (abs(weights.sum() - 1.0) > 1e-8
            or np.any(solved.x[assets:] + 1e-8 < np.abs(weights - prior_weights))):
        raise RuntimeError("Optimizer returned weights outside its constraints")
    return weights / weights.sum()


def execute_at_open(marked, cash, target, rate):
    """Size at the open with fees funded from the same opening value."""
    opening_value = marked.sum() + cash
    low, high = 0.0, opening_value
    for _ in range(52):
        budget = (low + high) / 2.0
        proposed = budget * target
        fee = rate * np.abs(proposed - marked).sum()
        if proposed.sum() + fee <= opening_value:
            low = budget
        else:
            high = budget

    positions = low * target
    dollars_traded = np.abs(positions - marked)
    spent = positions.sum() + rate * dollars_traded.sum()
    cash_left = opening_value - spent
    if cash_left < 0:
        raise RuntimeError("Open rebalance spent more than its budget")
    trades = np.count_nonzero(dollars_traded > TRADE_TOLERANCE * opening_value)
    return positions, cash_left, dollars_traded.sum() / opening_value, int(trades)


def simulate(opens, closes, distributions, start, execution, model=None):
    dates = opens.index
    first_day = dates.searchsorted(start)
    month = dates.to_period("M")
    opening_prices, closing_prices = opens.to_numpy(), closes.to_numpy()
    dividends = distributions.to_numpy()
    total_returns = (closing_prices[1:] + dividends[1:]) / closing_prices[:-1] - 1.0
    assets = len(opens.columns)
    close_weights = np.zeros_like(closing_prices)
    positions = np.zeros(assets)
    equal = np.full(assets, 1.0 / assets)
    cash, previous_value = 1.0, 1.0
    history = []

    for day in range(first_day, len(dates)):
        open_price = opening_prices[day]
        previous_close = closing_prices[day - 1]
        carried_positions = positions
        positions = carried_positions * (open_price / previous_close)
        turnover, trades = 0.0, 0
        signal_day = pd.NaT

        if day == first_day or month[day] != month[day - 1]:
            cutoff = day - execution.lag_sessions
            if model is None:
                target = equal
            else:
                # Row k of total_returns is earned through closing_prices[k + 1].
                start_row = cutoff - model.lookback_sessions
                if start_row < 0:
                    raise ValueError("Insufficient warmup data before the first signal")
                window = total_returns[start_row:cutoff]
                target = allocate(window, close_weights[cutoff], model, execution.rate)
            signal_day = dates[cutoff]
            positions, cash, turnover, trades = execute_at_open(positions, cash, target, execution.rate)

        # Only positions carried overnight earned today's distribution. Credit it after the fill.
        cash += carried_positions @ (dividends[day] / previous_close)
        positions = positions * (closing_prices[day] / open_price)
        closing_value = positions.sum() + cash
        close_weights[day] = positions / closing_value
        history.append((closing_value / previous_value - 1.0, turnover, trades, cash, signal_day))
        previous_value = closing_value

    return pd.DataFrame(history, index=dates[first_day:],
                        columns=["return", "turnover", "n_trades", "cash", "signal_day"])


def metrics(daily, risk_free):
    returns = daily["return"].to_numpy()
    excess = returns - risk_free.loc[daily.index].to_numpy()
    scale = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * scale),
        "sharpe": float(returns.mean() * scale / vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() * scale / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def check_causality(official, is_only, benchmark, dates, lag):
    pd.testing.assert_frame_equal(official.loc[is_only.index], is_only, check_exact=True)
    for daily in (official, benchmark):
        scheduled = daily["signal_day"].dropna()
        offsets = dates.get_indexer(scheduled.index) - dates.get_indexer(scheduled.to_numpy())
        if not np.all(offsets == lag) or daily["cash"].min() < 0:
            raise RuntimeError("Signal lag or cash constraint failed")
        if ((daily["n_trades"] > 0) & daily["signal_day"].isna()).any():
            raise RuntimeError("A fill has no lagged signal")


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    universe, risk_free_ticker = config["universe"], config["risk_free"]
    tickers = [*universe, risk_free_ticker]
    dates = config["dates"]
    data_start, start, is_end, end = (pd.Timestamp(dates[key])
                                     for key in ("data_start", "start", "is_end", "end"))
    model = Model(**config["model"])
    execution = Execution(**config["execution"])
    robustness = config["robustness"]

    if (len(universe) < 2 or len(tickers) != len(set(tickers))
            or any(not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in tickers)):
        raise ValueError("Expected distinct US ETF symbols for the universe and cash proxy")
    if not data_start < start < is_end < end:
        raise ValueError("Expected data_start < start < is_end < end")
    if (execution.lag_sessions < 1 or min(execution.cost_bps, execution.slippage_bps) < 0
            or not 0 < execution.rate < 1 or not 0 < model.covariance_diagonal_weight <= 1
            or not 1 / len(universe) <= model.max_weight <= 1 or model.cost_horizon_sessions < 1):
        raise ValueError("Invalid lag, costs or portfolio constraints")

    cost_multiplier = robustness["cost_multiplier"]
    stress_execution = replace(execution, cost_bps=execution.cost_bps * cost_multiplier,
                               slippage_bps=execution.slippage_bps * cost_multiplier)
    alternatives = [
        *[(f"lookback_sessions={length}", replace(model, lookback_sessions=length), execution)
          for length in robustness["lookback_sessions"]],
        *[(f"risk_aversion={value:g}", replace(model, risk_aversion=value), execution)
          for value in robustness["risk_aversion"]],
        (f"cost_multiplier={cost_multiplier:g}", model, stress_execution),
    ]
    specifications = {(model, execution)} | {(variant, fills) for _, variant, fills in alternatives}
    if (len(specifications) != 1 + len(alternatives) or cost_multiplier <= 1
            or stress_execution.rate >= 1
            or any(spec.lookback_sessions <= len(universe) + 2 or spec.risk_aversion <= 0
                   for spec, _ in specifications)):
        raise ValueError("Provide distinct, valid model and robustness specifications")

    raw, fetched_at = fetch_quotes(tickers, data_start, end)
    all_opens, all_closes, all_distributions, split_events = market_inputs(raw, tickers, data_start, end)
    risk_free = (all_closes[risk_free_ticker] + all_distributions[risk_free_ticker]) / (
        all_closes[risk_free_ticker].shift(1)) - 1.0
    market = (all_opens[universe], all_closes[universe], all_distributions[universe])
    is_market = tuple(table.loc[:is_end] for table in market)
    is_risk_free = risk_free.loc[:is_end]
    if (all_closes.index.searchsorted(start) < max(spec.lookback_sessions for spec, _ in specifications)
            + execution.lag_sessions):
        raise ValueError("Increase data warmup for the longest lookback and signal lag")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    is_only = simulate(*is_market, start, execution, model)
    print("default: " + json.dumps(metrics(is_only, is_risk_free), allow_nan=False))
    for label, variant, fills in alternatives:
        daily = simulate(*is_market, start, fills, variant)
        print(f"{label}: " + json.dumps(metrics(daily, is_risk_free), allow_nan=False))

    official = simulate(*market, start, execution, model)
    benchmark = simulate(*market, start, execution)
    check_causality(official, is_only, benchmark, all_closes.index, execution.lag_sessions)
    print(f"LOOK_AHEAD_CHECK: signal uses lagged closes, fills use only current open and prior positions; "
          f"ex-date actions reach the model at close; checked {split_events} split events; "
          "the truncated IS run exactly matches the official IS prefix")
    print(f"PARAM_COMBOS_TRIED: {len(specifications)}")

    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
    }
    periods = {"is": official.index <= is_end, "oos": official.index > is_end,
               "full": np.ones(len(official), dtype=bool)}
    for name, mask in periods.items():
        result[name] = metrics(official.loc[mask], risk_free)
        benchmark_metrics = metrics(benchmark.loc[mask], risk_free)
        print(f"STRATEGY {name.upper()}: " + json.dumps(result[name], allow_nan=False))
        print(f"BENCHMARK {name.upper()}: " + json.dumps(benchmark_metrics, allow_nan=False))
    result["benchmark"] = {"name": "Monthly equal-weight sector ETFs", **benchmark_metrics}
    if any(result[name]["n_trades"] <= 0 for name in ("is", "oos", "benchmark")):
        raise RuntimeError("Expected fills in both strategy periods and the benchmark")
    print(f"MIN_CASH: strategy={official['cash'].min():.12g} | benchmark={benchmark['cash'].min():.12g}")
    print("已回测 | 确有交易 | 待审查")
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

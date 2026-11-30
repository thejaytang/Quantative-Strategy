"""Monthly long/cash research backtest using a time-varying AR(1) coefficient.

Paper: Estimation of market efficiency process within time-varying autoregressive
models by extended Kalman filtering approach, Maria Kulikova and Gennady Kulikov
(2023), https://arxiv.org/abs/2310.04125 (arXiv perpetual non-exclusive license).
Model and appendix: https://arxiv.org/html/2310.04125v1 (same license).
Open-source references, read for method only:
- statsmodels Model 1, BSD-3-Clause:
  https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_custom_models.html
  https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
- FilterPy EKF, MIT:
  https://filterpy.readthedocs.io/en/latest/_modules/filterpy/kalman/EKF.html
  https://github.com/rlabbe/filterpy/blob/master/LICENSE
  https://pypi.org/project/filterpy/
- KF-TVAR Granger causality, BSD-3-Clause, related literature only:
  https://github.com/alphanumericslab/kalman-granger-causality
Data source: public Yahoo Finance daily history via yfinance, Apache-2.0.
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

import json
from collections import deque
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def fetch_history(tickers, start, end):
    """Return unchanged daily yfinance tables and their UTC fetch times."""
    import yfinance as yf

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    raw_tables = {}
    fetched_times = []

    with TemporaryDirectory(dir=cache_dir, prefix="yfinance-") as client_cache:
        yf.set_tz_cache_location(client_cache)
        yf.config.debug.hide_exceptions = False
        for ticker in tickers:
            if not ticker.isascii() or not ticker.isalpha() or not ticker.isupper():
                raise ValueError(f"Expected a plain uppercase ETF ticker: {ticker!r}")
            path = cache_dir / f"{ticker}_{start}_{end}_1d.csv"
            if path.exists():
                raw_bytes = path.read_bytes()
            else:
                table = yf.Ticker(ticker).history(
                    start=start,
                    end=end_exclusive,
                    interval="1d",
                    auto_adjust=False,
                    actions=True,
                    repair=False,
                    keepna=True,
                    timeout=15,
                )
                if table.empty:
                    raise ValueError(f"Yahoo Finance returned no daily history for {ticker}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                csv_bytes = table.to_csv(lineterminator="\n").encode("utf-8")
                raw_bytes = f"# fetched_at={fetched_at}\n".encode("ascii") + csv_bytes
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temp_file:
                    temp_file.write(raw_bytes)
                Path(temp_file.name).replace(path)

            header, csv_bytes = raw_bytes.split(b"\n", maxsplit=1)
            if not header.startswith(b"# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            fetched_times.append(datetime.fromisoformat(header.decode("ascii").split("=", 1)[1]))
            raw_tables[ticker] = pd.read_csv(BytesIO(csv_bytes), index_col="Date")

    return raw_tables, max(fetched_times).isoformat()
# --- END DATA FETCH ---


def prepare_prices(raw_tables, universe, risk_free_ticker, dates):
    prices = {}
    for ticker, raw in raw_tables.items():
        table = raw.copy()
        table.index = pd.to_datetime(table.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
        table = table.sort_index()
        columns = ["Open", "Close"] if ticker in universe else ["Adj Close"]
        quotes = table[columns].to_numpy(dtype=float)
        if table.index.has_duplicates or not np.isfinite(quotes).all() or (quotes <= 0).any():
            raise ValueError(f"Duplicate, missing or nonpositive daily quotes for {ticker}")
        if table.index[-1] != pd.Timestamp(dates["end"]):
            raise ValueError(f"Daily history for {ticker} does not reach {dates['end']}")
        if ticker in universe:
            distributions = table["Dividends"] + table.get("Capital Gains", 0.0)
            if not np.isfinite(distributions).all() or (distributions < 0).any():
                raise ValueError(f"Missing or negative cash distributions for {ticker}")
            prices[ticker] = table[columns].assign(distribution=distributions)
        else:
            prices[ticker] = table[columns]

    calendar = prices[universe[0]].index
    if any(not prices[ticker].index.equals(calendar) for ticker in universe):
        raise ValueError("Equity ETF daily sessions do not agree")
    if pd.Timestamp(dates["evaluation_start"]) not in calendar or pd.Timestamp(dates["oos_start"]) not in calendar:
        raise ValueError("Evaluation and OOS boundaries must be sessions in the equity data")
    risk_free = prices[risk_free_ticker]["Adj Close"].pct_change().reindex(calendar)
    evaluation = risk_free.loc[dates["evaluation_start"]:]
    if not np.isfinite(evaluation).all():
        raise ValueError("Missing BIL returns in the evaluation period")
    return {ticker: prices[ticker] for ticker in universe}, risk_free


def month_end_sessions(calendar):
    # By the first session of a new month, the preceding session is a known month-end.
    months = calendar.to_period("M")
    return calendar[:-1][months[:-1] != months[1:]]


def monthly_returns(prices, month_ends):
    daily_log_returns = np.log((prices["Close"] + prices["distribution"]) / prices["Close"].shift())
    return daily_log_returns.cumsum().loc[month_ends].diff().dropna()


def filter_beta(returns, calibration_end, settings, process_variance):
    calibration = returns.loc[:calibration_end]
    observations = returns.loc[returns.index > pd.Timestamp(calibration_end)] - calibration.mean()
    return_variance = float(calibration.var(ddof=1))
    if len(calibration) < 12 or len(observations) < 2 or not np.isfinite(return_variance) or return_variance <= 0:
        raise ValueError("Insufficient monthly data for the pre-evaluation calibration or filter")

    state = np.array([settings["initial_beta"], observations.iloc[0]])
    identity = np.eye(2)
    covariance = identity.copy()
    observe_return = np.array([0.0, 1.0])
    process_noise = np.diag([process_variance, return_variance])
    measurement_variance = settings["measurement_variance"]
    estimates = []
    for observed in observations.iloc[1:]:
        beta, previous_return = state
        prediction = np.array([beta, beta * previous_return])
        transition_jacobian = np.array([[1.0, 0.0], [previous_return, beta]])
        noise_loading = np.array([[1.0, 0.0], [previous_return, 1.0]])
        prior_cov = transition_jacobian @ covariance @ transition_jacobian.T
        prior_cov += noise_loading @ process_noise @ noise_loading.T

        innovation_variance = prior_cov[1, 1] + measurement_variance
        gain = prior_cov[:, 1] / innovation_variance
        state = prediction + gain * (observed - prediction[1])
        residual_transform = identity - np.outer(gain, observe_return)
        covariance = residual_transform @ prior_cov @ residual_transform.T
        covariance += measurement_variance * np.outer(gain, gain)
        estimates.append(state[0])

    if not np.isfinite(estimates).all():
        raise ValueError("Nonfinite EKF coefficient estimate")
    return pd.Series(estimates, index=observations.index[1:], name="beta")


def execution_targets(prices, config, process_variance):
    calendar = next(iter(prices.values())).index
    month_ends = month_end_sessions(calendar)
    lag = config["execution"]["signal_lag_sessions"]
    settings = config["filter"]
    targets = {}
    for ticker, table in prices.items():
        returns = monthly_returns(table, month_ends)
        beta = filter_beta(returns, config["dates"]["calibration_end"], settings, process_variance)
        fill_offsets = calendar.get_indexer(beta.index) + lag
        within_history = fill_offsets < len(calendar)
        target = (beta.iloc[within_history] > settings["long_threshold"]).copy()
        target.index = calendar[fill_offsets[within_history]]
        targets[ticker] = target

    return pd.DataFrame(targets).loc[config["dates"]["evaluation_start"]:]


def simulate(prices, targets, execution, initial_day, friction_multiplier=1.0):
    tickers = list(prices)
    calendar = prices[tickers[0]].loc[initial_day:].index
    opens = np.column_stack([prices[ticker].loc[calendar, "Open"] for ticker in tickers])
    closes = np.column_stack([prices[ticker].loc[calendar, "Close"] for ticker in tickers])
    distributions = np.column_stack([prices[ticker].loc[calendar, "distribution"] for ticker in tickers])
    target_by_day = {date: row for date, *row in targets.itertuples()}
    fee = execution["commission_bps"] * friction_multiplier / 10_000
    slip = execution["slippage_bps"] * friction_multiplier / 10_000
    distribution_lag = pd.Timedelta(days=execution["distribution_cash_lag_days"])
    cash = np.full(len(tickers), execution["initial_value"] / len(tickers))
    units = np.zeros(len(tickers))
    receivable = np.zeros(len(tickers))
    payments_due = [deque() for ticker in tickers]
    daily_results = []
    previous_value = execution["initial_value"]

    for date, open_prices, close_prices, paid_per_unit in zip(calendar, opens, closes, distributions):
        entitled_units = units.copy()
        for i, due in enumerate(payments_due):
            while due and due[0][0] <= date:
                _, amount = due.popleft()
                cash[i] += amount
                receivable[i] -= amount

        open_value = float((cash + units * open_prices + receivable).sum())
        traded = 0.0
        fills = 0
        if date in target_by_day:
            for i, want_long in enumerate(target_by_day[date]):
                if want_long and cash[i] > 0.0:
                    fill_price = open_prices[i] * (1.0 + slip)
                    added = cash[i] / (fill_price * (1.0 + fee))
                    units[i] += added
                    cash[i] = 0.0
                    traded += added * open_prices[i]
                    fills += 1
                elif not want_long and units[i] > 0.0:
                    fill_price = open_prices[i] * (1.0 - slip)
                    cash[i] += units[i] * fill_price * (1.0 - fee)
                    traded += units[i] * open_prices[i]
                    units[i] = 0.0
                    fills += 1

        for i, amount in enumerate(entitled_units * paid_per_unit):
            if amount > 0.0:
                receivable[i] += amount
                payments_due[i].append((date + distribution_lag, amount))

        value = float((cash + units * close_prices + receivable).sum())
        if (cash < 0).any() or not np.isfinite(value) or value <= 0.0:
            raise ValueError(f"Invalid cash or portfolio value on {date.date()}")
        daily_results.append((value / previous_value - 1.0, traded / open_value, fills))
        previous_value = value

    return pd.DataFrame(daily_results, columns=["return", "turnover", "fills"], index=calendar)


def performance(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    curve = (1.0 + returns).cumprod()
    growth = float(curve.iloc[-1])
    risk = float(returns.std())
    excess_risk = float(excess.std())
    return {
        "cagr": growth ** (252.0 / len(returns)) - 1.0,
        "ann_vol": risk * np.sqrt(252.0),
        "sharpe": float(returns.mean()) / risk * np.sqrt(252.0) if risk > 0 else None,
        "sharpe_excess": float(excess.mean()) / excess_risk * np.sqrt(252.0) if excess_risk > 0 else None,
        "max_drawdown": float((curve / curve.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": growth - 1.0,
        "turnover": float(daily_results["turnover"].mean() * 252.0),
        "n_trades": int(daily_results["fills"].sum()),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    execution = config["execution"]
    universe = config["universe"]
    risk_free_ticker = config["risk_free_ticker"]
    process_variance = config["filter"]["beta_process_variance"]
    if not dates["history_start"] < dates["calibration_end"] < dates["evaluation_start"] < dates["oos_start"] < dates["end"]:
        raise ValueError("History, calibration, evaluation, OOS and end dates must be strictly ordered")
    if execution["signal_lag_sessions"] < 1 or execution["distribution_cash_lag_days"] < 1:
        raise ValueError("Signal and distribution cash lags must be positive")
    if not universe or len(set(universe)) != len(universe) or risk_free_ticker in universe:
        raise ValueError("Use distinct equity ETFs and a separate BIL series")
    if process_variance <= 0 or config["filter"]["measurement_variance"] <= 0:
        raise ValueError("Filter noise variances must be positive")
    if execution["initial_value"] <= 0:
        raise ValueError("Initial value must be positive")
    friction_multiplier = config["robustness"]["friction_multiplier"]
    for setting in ("commission_bps", "slippage_bps"):
        if not 0 <= execution[setting] * max(1.0, friction_multiplier) < 10_000:
            raise ValueError(f"Invalid {setting} for the requested friction stress")
    initial_day = dates["evaluation_start"]
    oos_start = pd.Timestamp(dates["oos_start"])

    raw_tables, fetched_at = fetch_history([*universe, risk_free_ticker], dates["history_start"], dates["end"])
    prices, risk_free = prepare_prices(raw_tables, universe, risk_free_ticker, dates)
    targets = execution_targets(prices, config, process_variance)
    daily_results = simulate(prices, targets, execution, initial_day)
    is_daily = daily_results.loc[daily_results.index < oos_start]
    oos_daily = daily_results.loc[daily_results.index >= oos_start]

    benchmark_dates = daily_results.index.to_series().groupby(daily_results.index.to_period("M")).first()
    benchmark_targets = pd.DataFrame(True, index=pd.DatetimeIndex(benchmark_dates), columns=universe)
    benchmark_daily = simulate(prices, benchmark_targets, execution, initial_day)
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": is_daily.index[0].date().isoformat(), "end": daily_results.index[-1].date().isoformat()},
        "is": performance(is_daily, risk_free),
        "oos": performance(oos_daily, risk_free),
        "full": performance(daily_results, risk_free),
        "benchmark": performance(benchmark_daily, risk_free),
    }

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC, cash distributions modeled separately; BIL Adj Close")
    print(f"IS: {json.dumps(result['is'], allow_nan=False)}")
    print(f"OOS: {json.dumps(result['oos'], allow_nan=False)}")
    print(f"FULL: {json.dumps(result['full'], allow_nan=False)}")
    print(f"BENCHMARK ({'/'.join(universe)} initially equal, buy and hold with monthly reinvestment): "
          f"{json.dumps(result['benchmark'], allow_nan=False)}")

    print("ROBUSTNESS (IS only)")
    in_sample_prices = {ticker: table.loc[table.index < oos_start] for ticker, table in prices.items()}
    trials = 1
    for multiplier in config["robustness"]["beta_variance_multipliers"]:
        variance = process_variance * multiplier
        variant_targets = execution_targets(in_sample_prices, config, variance)
        variant_daily = simulate(in_sample_prices, variant_targets, execution, initial_day)
        print(f"  beta_process_variance={variance:g} IS: {json.dumps(performance(variant_daily, risk_free), allow_nan=False)}")
        trials += 1

    base_is_targets = execution_targets(in_sample_prices, config, process_variance)
    stressed_daily = simulate(in_sample_prices, base_is_targets, execution, initial_day, friction_multiplier)
    print(f"  friction_multiplier={friction_multiplier:g} IS: "
          f"{json.dumps(performance(stressed_daily, risk_free), allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials + 1}")
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

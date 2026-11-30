"""C600: Conditional-quantile risk allocation using US size/style ETFs.

Data source: Yahoo Finance (finance.yahoo.com via yfinance), including BIL.
Paper: Modeling and evaluating conditional quantile dynamics in VaR forecasts,
Fabrizio Cipollini, Giampiero M. Gallo, Alessandro Palandri (2023), CC BY 4.0.
https://arxiv.org/abs/2305.20067
https://arxiv.org/pdf/2305.20067

Reference implementations consulted; no source code or datasets were copied:
CAViaR, BSD-3-Clause: https://github.com/yatshunlee/CAViaR
https://raw.githubusercontent.com/yatshunlee/CAViaR/main/caviar/_caviar_function.py
QuantileModels, GPL-3.0-or-later: https://github.com/cran/QuantileModels
https://raw.githubusercontent.com/cran/QuantileModels/master/R/CAViaR.R
https://cran.rstudio.com/web/packages/QuantileModels/vignettes/Introduction.html
https://cran.r-project.org/package=QuantileModels
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


# --- DATA FETCH (network) ---
def fetch_market_table(symbols, start, end):
    """Return the unmodified yfinance table and its UTC download timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    request_key = json.dumps([symbols, start, end_exclusive, "daily-actions-v1"])
    cache_key = hashlib.sha256(request_key.encode("utf-8")).hexdigest()[:16]
    cache_file = cache_dir / f"yfinance_{cache_key}.csv"

    if not cache_file.is_file():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix="yf_runtime_") as runtime_dir:
            yf.set_tz_cache_location(runtime_dir)
            raw = yf.download(
                symbols,
                start=start,
                end=end_exclusive,
                interval="1d",
                auto_adjust=False,
                actions=True,
                ignore_tz=True,
                group_by="column",
                multi_level_index=True,
                progress=False,
                timeout=10,
            )

        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no data")
        for symbol in symbols:
            for field in ("Open", "Close", "Dividends", "Stock Splits"):
                if (field, symbol) not in raw or raw[field, symbol].isna().any():
                    raise RuntimeError(f"Yahoo Finance returned incomplete {field} for {symbol}")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                temporary.write(csv_bytes)
                temporary.close()
                temporary_path.replace(cache_file)
            finally:
                temporary_path.unlink(missing_ok=True)

    with cache_file.open("rb") as cached:
        header = cached.readline().decode("utf-8").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing download timestamp in {cache_file}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def market_multipliers(raw, symbols):
    """Construct overnight and intraday total-return multipliers separately."""
    if not isinstance(raw.index, pd.DatetimeIndex) or not raw.index.is_unique:
        raise ValueError("Market data require unique session dates")
    raw = raw.sort_index()
    opens = raw["Open"].loc[:, symbols]
    closes = raw["Close"].loc[:, symbols]
    distributions = raw["Dividends"].loc[:, symbols]
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)

    for values in (opens, closes, distributions):
        if not np.isfinite(values.to_numpy()).all():
            raise ValueError("Incomplete or invalid prices or distributions")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (distributions < 0).any().any():
        raise ValueError("Prices must be positive and distributions nonnegative")

    # Yahoo prices and distributions share its split-adjusted per-share basis.
    # The opening mark uses the opening price, prior close and known ex-date distribution.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday


def track_quantiles(log_returns, model, start, tracking=True):
    """After-close forecasts for the following session and their realized errors."""
    tau = model["tail_probability"]
    decay = model["breach_decay"]
    lower_limit, upper_limit = model["standardized_quantile_limits"]
    window = model["moments_sessions"]
    mean = log_returns.rolling(window).mean()
    volatility = log_returns.rolling(window).std(ddof=1)
    residuals = ((log_returns - mean.shift(1)) / volatility.shift(1)).iloc[window + 1:]

    seed_size = model["seed_sessions"]
    pilot_end = seed_size + model["band_sessions"]
    observations = residuals.to_numpy()
    if len(residuals) <= pilot_end or residuals.index[pilot_end] >= start:
        raise ValueError("Insufficient pre-backtest data for quantile initialization")
    if not np.isfinite(observations).all():
        raise ValueError("Non-finite standardized return")

    initial = np.quantile(observations[:seed_size], tau, axis=0)
    quantile = np.clip(initial, lower_limit, upper_limit)
    frequency = np.full(residuals.shape[1], tau)
    pilot_frequencies = []
    for observation in observations[seed_size:pilot_end]:
        frequency = decay * frequency + (1.0 - decay) * (observation < quantile)
        pilot_frequencies.append(frequency)

    tail_mass = (1.0 - model["band_coverage"]) / 2.0
    low, middle, high = np.quantile(pilot_frequencies, [tail_mass, 0.5, 1.0 - tail_mass], axis=0)
    low = np.maximum(0.0, tau + low - middle)
    high = np.minimum(1.0, tau + high - middle)
    frequency.fill(tau)

    dates = residuals.index[pilot_end:]
    observed_log_returns = log_returns.loc[dates].to_numpy()
    prior_mean = mean.shift(1).loc[dates].to_numpy()
    prior_volatility = volatility.shift(1).loc[dates].to_numpy()
    next_mean = mean.loc[dates].to_numpy()
    next_volatility = volatility.loc[dates].to_numpy()
    forecast_errors = np.empty_like(observed_log_returns)
    next_log_var = np.empty_like(observed_log_returns)

    for row, observation in enumerate(observations[pilot_end:]):
        # Score the previously available forecast before consuming today's residual.
        forecast_errors[row] = observed_log_returns[row] - (
            prior_mean[row] + prior_volatility[row] * quantile
        )
        if tracking:
            frequency = decay * frequency + (1.0 - decay) * (observation < quantile)
            multiplier = np.ones_like(quantile)
            multiplier[frequency < low] = model["low_breach_multiplier"]
            multiplier[frequency > high] = model["high_breach_multiplier"]
            quantile = np.clip(quantile * multiplier, lower_limit, upper_limit)
        next_log_var[row] = next_mean[row] + next_volatility[row] * quantile

    loss_var = np.maximum(-np.expm1(next_log_var), model["min_loss_var"])
    inverse_loss = 1.0 / loss_var
    weights = inverse_loss / inverse_loss.sum(axis=1, keepdims=True)
    return (
        pd.DataFrame(weights, index=dates, columns=log_returns.columns),
        pd.DataFrame(forecast_errors, index=dates, columns=log_returns.columns),
    )


def scheduled_targets(weights, dates, lag):
    """Use the prior close target when the opening session starts a new month."""
    months = dates.to_period("M")
    first_sessions = np.r_[False, months[1:] != months[:-1]]
    targets = weights.reindex(dates).shift(1)
    targets.loc[~first_sessions] = np.nan
    return targets.shift(lag - 1)


def rebalance(positions, cash, target, rate):
    """Size at the opening mark, sell first, and spend at most available cash."""
    open_value = positions.sum() + cash
    change = target * open_value - positions
    change[np.abs(change) <= 1e-12 * open_value] = 0.0
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sells.sum() * (1.0 - rate)
    required = buys.sum() * (1.0 + rate)
    if required > cash:
        buys *= cash / required
    cash -= buys.sum() * (1.0 + rate)
    if cash < -1e-12 * open_value:
        raise RuntimeError("Opening trade would leave negative cash")

    traded = sells + buys
    return positions - sells + buys, max(cash, 0.0), traded.sum() / open_value, np.count_nonzero(traded)


def simulate(overnight, intraday, targets, rate, start):
    dates = overnight.loc[start:].index
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    opening_moves = overnight.loc[dates].to_numpy()
    session_moves = intraday.loc[dates].to_numpy()
    opening_targets = targets.loc[dates].to_numpy()

    for overnight_move, intraday_move, target in zip(opening_moves, session_moves, opening_targets):
        positions *= overnight_move
        turnover = trades = 0
        if np.isfinite(target).all():
            positions, cash, turnover, trades = rebalance(positions, cash, target, rate)
        positions *= intraday_move
        closing_value = positions.sum() + cash
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value

    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "n_trades"])


def sharpe(daily):
    volatility = daily.std(ddof=1)
    return float(np.sqrt(252) * daily.mean() / volatility) if volatility > 0 else None


def metrics(daily, bill_returns):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Each reporting period requires at least two daily observations")
    growth = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    drawdown = growth / np.maximum.accumulate(growth) - 1.0
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(252)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - bill_returns.loc[returns.index]),
        "max_drawdown": float(drawdown.min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * 252),
        "n_trades": int(daily["n_trades"].sum()),
    }


def forecast_diagnostics(errors, tau):
    error = errors.to_numpy()
    hits = error < 0
    return {
        "breach_rate": float(hits.mean()),
        "mean_pinball_loss_bps": float((error * (tau - hits)).mean() * 10_000),
    }


def report_periods(daily, bill_returns, is_end):
    return {
        "is": metrics(daily.loc[:is_end], bill_returns),
        "oos": metrics(daily.loc[daily.index > is_end], bill_returns),
        "full": metrics(daily, bill_returns),
    }


def run_robustness(settings, overnight, intraday, bill_returns, start, is_end, rate):
    """Evaluate only the predeclared variations on the in-sample prefix."""
    overnight = overnight.loc[:is_end]
    intraday = intraday.loc[:is_end]
    log_returns = np.log(overnight * intraday)
    bill_returns = bill_returns.loc[:is_end]
    model = settings["model"]
    lag = settings["execution_lag_sessions"]
    robustness = settings["robustness"]
    variants = [
        (f"breach_decay={decay:g}", {**model, "breach_decay": decay}, True, rate)
        for decay in robustness["breach_decay"]
    ]
    cost_multiplier = robustness["cost_multiplier"]
    variants.extend([
        ("fixed_standardized_quantile", model, False, rate),
        (f"execution_cost_x{cost_multiplier:g}", model, True, rate * cost_multiplier),
    ])
    print("ROBUSTNESS (IS only)")
    for name, variant, tracking, variant_rate in variants:
        weights, errors = track_quantiles(log_returns, variant, start, tracking)
        targets = scheduled_targets(weights, log_returns.index, lag)
        daily = simulate(overnight, intraday, targets, variant_rate, start)
        summary = {
            **metrics(daily, bill_returns),
            **forecast_diagnostics(errors.loc[start:], variant["tail_probability"]),
        }
        print(f"  {name}: {json.dumps(summary, allow_nan=False)}")
    return len(variants)


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = settings["universe"]
    benchmark = settings["benchmark"]
    risk_free = settings["risk_free"]
    symbols = sorted(set([*universe, benchmark, risk_free]))
    start, is_end, end = (pd.Timestamp(settings[key]) for key in ("start", "is_end", "end"))
    lag = settings["execution_lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution lag must be a positive number of sessions")
    if not pd.Timestamp(settings["download_start"]) < start <= is_end < end:
        raise ValueError("Dates must leave pre-backtest, in-sample and out-of-sample periods")
    costs = settings["cost_bps"], settings["slippage_bps"]
    rate = sum(costs) / 10_000
    if min(costs) < 0 or max(rate, rate * settings["robustness"]["cost_multiplier"]) >= 1:
        raise ValueError("Execution costs must be nonnegative and below 100%")

    raw, fetched_at = fetch_market_table(symbols, settings["download_start"], settings["end"])
    overnight, intraday = market_multipliers(raw.loc[:end], symbols)
    if overnight.index[-1] < end - pd.Timedelta(days=4):
        raise RuntimeError("Yahoo Finance response ended before the requested sample")
    bill_returns = overnight[risk_free] * intraday[risk_free] - 1.0
    strategy_overnight = overnight[universe]
    strategy_intraday = intraday[universe]
    log_returns = np.log(strategy_overnight * strategy_intraday)
    weights, errors = track_quantiles(log_returns, settings["model"], start)
    targets = scheduled_targets(weights, overnight.index, lag)
    daily = simulate(strategy_overnight, strategy_intraday, targets, rate, start)
    fills = daily.index[daily["n_trades"] > 0]
    if fills.empty:
        raise RuntimeError("The default strategy produced no trades")

    benchmark_targets = pd.DataFrame(np.nan, index=overnight.index, columns=[benchmark])
    benchmark_targets.loc[fills[0], benchmark] = 1.0
    benchmark_daily = simulate(
        overnight[[benchmark]], intraday[[benchmark]], benchmark_targets, rate, start
    )
    official = report_periods(daily, bill_returns, is_end)
    benchmark_periods = report_periods(benchmark_daily, bill_returns, is_end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at the open")
    for label, period in official.items():
        print(f"{label.upper()}: {json.dumps(period, allow_nan=False)}")
        print(f"BENCHMARK {benchmark} {label.upper()}: {json.dumps(benchmark_periods[label], allow_nan=False)}")
    tau = settings["model"]["tail_probability"]
    print(f"VaR IS: {json.dumps(forecast_diagnostics(errors.loc[start:is_end], tau), allow_nan=False)}")
    oos_errors = errors.loc[errors.index > is_end]
    print(f"VaR OOS: {json.dumps(forecast_diagnostics(oos_errors, tau), allow_nan=False)}")

    trials = 1 + run_robustness(settings, strategy_overnight, strategy_intraday, bill_returns, start, is_end, rate)
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("已回测（待审查）")
    result = {
        "strategy": settings["strategy"],
        "data_range": [str(daily.index[0].date()), str(daily.index[-1].date())],
        **official,
        "benchmark": {"symbol": benchmark, **benchmark_periods["full"]},
    }
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

"""Research backtest for 989_forecasting_and_backtesting_gradient_all.

Paper: Forecasting and Backtesting Gradient Allocations of Expected Shortfall,
Takaaki Koike, Cathy W.S. Chen, and Edward M.H. Lin (2024).
https://arxiv.org/abs/2401.11701 (arXiv perpetual non-exclusive license)
https://arxiv.org/html/2401.11701v2 (full text and supplements, same license)

Open-source references, read for concepts only:
https://github.com/skfolio/skfolio (BSD-3-Clause)
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py (BSD-3-Clause)
https://skfolio.org/auto_examples/risk_budgeting/plot_2_risk_budgeting_CVaR.html (BSD-3-Clause)
https://pypi.org/project/skfolio/ (BSD-3-Clause)
https://github.com/rengimcetingoz/stochastic_rb (MIT)
https://github.com/rengimcetingoz/stochastic_rb/blob/main/risk_budgeting/risk_budgeting.py (MIT)

Data source: Yahoo Finance via yfinance (sector ETFs and BIL).
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import softmax
import yaml


TRADING_DAYS = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close plus cash distributions reinvested at the ex-date open"
)


# --- DATA FETCH (network) ---
def fetch_prices(tickers, start, end):
    """Return the unmodified yfinance table and its original fetch timestamp."""
    cache_dir = Path("data_cache")
    symbols = "-".join(tickers)
    cache_path = cache_dir / f"yahoo_daily_{start}_{end}_{symbols}.csv"
    if cache_path.is_file():
        with cache_path.open("r", encoding="utf-8", newline="") as source:
            header = source.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {cache_path}")
            timestamp = header.removeprefix("# fetched_at=")
            datetime.fromisoformat(timestamp)
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
        return prices, timestamp

    import yfinance as yf

    cache_dir.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=cache_dir, prefix="yahoo_session_") as session_dir:
        yf.set_tz_cache_location(session_dir)
        prices = yf.download(
            tickers, start=start, end=end, interval="1d", group_by="ticker",
            auto_adjust=False, actions=True, repair=False, keepna=True, rounding=False,
            threads=4, progress=False, timeout=10, multi_level_index=True,
        )
    if prices is None or prices.empty:
        raise RuntimeError("Yahoo Finance returned no daily bars")
    for ticker in tickers:
        if (ticker, "Close") not in prices or prices[ticker]["Close"].dropna().empty:
            raise RuntimeError(f"Yahoo Finance returned no closing prices for {ticker}")

    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    csv_bytes = prices.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
        staged_path = Path(temp.name)
        try:
            temp.write(f"# fetched_at={timestamp}\n".encode("ascii"))
            temp.write(csv_bytes)
            temp.close()
            staged_path.replace(cache_path)
        finally:
            staged_path.unlink(missing_ok=True)
    return prices, timestamp
# --- END DATA FETCH ---


def market_returns(prices, universe, risk_free, start, end):
    """Separate ex-date-adjusted overnight and regular-session price changes."""
    prices = prices.sort_index()
    if not prices.index.is_unique:
        raise ValueError("Duplicate session dates in Yahoo Finance data")
    calendar = prices.index
    if calendar[0] - pd.Timestamp(start) > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance data do not cover the warm-up start")
    if pd.Timestamp(end) - calendar[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance data end before the configured sample")

    opening = prices.xs("Open", level=1, axis=1)[[*universe, risk_free]]
    closing = prices.xs("Close", level=1, axis=1)[opening.columns]
    distribution = prices.xs("Dividends", level=1, axis=1)[opening.columns].fillna(0.0)
    if "Capital Gains" in prices.columns.get_level_values(1):
        gains = prices.xs("Capital Gains", level=1, axis=1)
        distribution += gains.reindex_like(distribution).fillna(0.0)
    for label, values in (("open", opening[universe]), ("close", closing[universe])):
        invalid = ~np.isfinite(values) | (values <= 0)
        if invalid.to_numpy().any():
            row, col = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {label} for {values.columns[col]} on {calendar[row].date()}")

    overnight = (opening + distribution) / closing.shift(1)
    intraday = closing / opening
    risk_free_returns = (overnight[risk_free] * intraday[risk_free] - 1.0).iloc[1:]
    return overnight[universe].iloc[1:], intraday[universe].iloc[1:], risk_free_returns


def empirical_forecasts(losses, lookback, confidence, decay):
    """Forecast equal-weight VaR, ES and its Euler decomposition for each date."""
    # Row i's scale uses squared losses through i-1, including for historical shocks.
    scale = np.sqrt(losses.pow(2).ewm(alpha=1.0 - decay, adjust=False, min_periods=20)
                    .mean().shift(1)).clip(lower=1e-8).to_numpy()
    shocks = losses.to_numpy() / scale
    first_forecast = lookback + 20
    var = np.full(len(losses), np.nan)
    contributions = np.full_like(shocks, np.nan)
    quantile_index = int(np.ceil(confidence * lookback)) - 1
    tail_mass = (1.0 - confidence) * lookback
    for i in range(first_forecast, len(losses)):
        scenarios = shocks[i - lookback:i] * scale[i]
        aggregate = scenarios.sum(axis=1)
        threshold = np.partition(aggregate, quantile_index)[quantile_index]
        above = aggregate > threshold
        tied = aggregate == threshold
        # Use only the remaining probability mass at the empirical VaR boundary.
        fraction = np.clip((tail_mass - above.sum()) / tied.sum(), 0.0, 1.0)
        contributions[i] = (scenarios[above].sum(axis=0)
                            + fraction * scenarios[tied].sum(axis=0)) / tail_mass
        var[i] = threshold
    return var, contributions, first_forecast


def composition_features(losses, lookback, floor):
    """Return lagged, centered log ratios of both local covariance profiles."""
    aggregate = losses.sum(axis=1)
    local = losses.mul(aggregate, axis=0).rolling(lookback).mean().shift(1).to_numpy()
    logs = np.log(np.stack((np.maximum(local, floor), np.maximum(-local, floor)), axis=2))
    return logs - logs.mean(axis=1, keepdims=True)


def fit_composition(base_logits, features, es, outcomes, ridge, bound):
    """Fit the two shared slopes to realized component losses on VaR breaches."""
    scale = np.square(es).sum()

    def score(slopes):
        shares = softmax(base_logits + features @ slopes, axis=1)
        estimates = es[:, None] * shares
        error = estimates - outcomes
        loss = np.square(error).sum() / scale + ridge * (slopes @ slopes)
        average_features = (shares[:, :, None] * features).sum(axis=1, keepdims=True)
        gradient = ((error * estimates)[:, :, None] * (features - average_features)).sum(axis=(0, 1))
        return loss, 2.0 * (gradient / scale + ridge * slopes)

    result = minimize(score, np.zeros(2), jac=True, method="L-BFGS-B",
                      bounds=[(-bound, bound)] * 2)
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"Compositional fit failed: {result.message}")
    return result.x


def rebalance_dates(index, start):
    months = index.to_period("M")
    return index[(~months.duplicated()) & (index >= start)]


def monthly_targets(returns, start, lag, model, use_composition=True):
    asset_count = returns.shape[1]
    equal = np.full(asset_count, 1.0 / asset_count)
    losses = -returns / asset_count
    var, contributions, first_forecast = empirical_forecasts(
        losses, model["scenario_lookback"], model["confidence"], model["ewma_decay"],
    )
    es = contributions.sum(axis=1)
    if (es[first_forecast:] <= 0).any() or not np.isfinite(es[first_forecast:]).all():
        raise ValueError("Expected positive, finite empirical shortfall in every forecast")
    floor = model["share_floor_multiple"] / asset_count
    base_logits = np.log(np.maximum(contributions / es[:, None], floor))
    features = composition_features(losses, model["covariance_lookback"], model["covariance_floor"])
    outcomes = losses.to_numpy()
    targets = {}
    fit_count = 0
    fallback_count = 0
    min_exceedances = None
    score_lookback = model["score_lookback"]
    for fill_date in rebalance_dates(returns.index, start):
        fill_index = returns.index.get_loc(fill_date)
        forecast_index = fill_index - lag + 1
        train_start = forecast_index - score_lookback
        if train_start < max(first_forecast, model["covariance_lookback"]):
            raise ValueError(f"Insufficient score warm-up before {fill_date.date()}")
        train = slice(train_start, forecast_index)
        shares = softmax(base_logits[forecast_index])
        if use_composition:
            exceedances = outcomes[train].sum(axis=1) > var[train]
            count = int(exceedances.sum())
            min_exceedances = count if min_exceedances is None else min(min_exceedances, count)
            if count >= model["min_training_exceedances"]:
                slopes = fit_composition(base_logits[train][exceedances], features[train][exceedances],
                                         es[train][exceedances], outcomes[train][exceedances],
                                         model["ridge"], model["coefficient_bound"])
                shares = softmax(base_logits[forecast_index] + features[forecast_index] @ slopes)
                fit_count += 1
            else:
                fallback_count += 1
        inverse = 1.0 / np.maximum(shares, floor)
        blend = model["inverse_share_blend"]
        targets[fill_date] = (1.0 - blend) * equal + blend * inverse / inverse.sum()
    return targets, (fit_count, fallback_count, min_exceedances)


def backtest(overnight, intraday, targets, friction):
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    previous_value = cash
    rows = []
    for date, gap, session in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True):
        positions *= gap
        n_trades = 0
        turnover = 0.0
        if date in targets:
            opening_value = cash + positions.sum()
            changes = opening_value * targets[date] - positions
            changes[np.abs(changes) < opening_value * 1e-12] = 0.0
            sells = np.maximum(-changes, 0.0)
            buys = np.maximum(changes, 0.0)
            spendable = cash + sells.sum() * (1.0 - friction)
            buy_cost = buys.sum() * (1.0 + friction)
            if buy_cost > spendable:
                buys *= spendable / buy_cost
            cash = max(0.0, spendable - buys.sum() * (1.0 + friction))
            positions += buys - sells
            turnover = (sells.sum() + buys.sum()) / opening_value
            n_trades = int(np.count_nonzero(sells) + np.count_nonzero(buys))
        positions *= session
        value = cash + positions.sum()
        rows.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=overnight.index, columns=["return", "turnover", "n_trades"])


def summarize(label, daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    volatility = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    metrics = {
        "cagr": float(growth[-1] ** (TRADING_DAYS / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(TRADING_DAYS)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(TRADING_DAYS)),
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(TRADING_DAYS)),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * TRADING_DAYS),
        "n_trades": int(daily_results["n_trades"].sum()),
    }
    print(f"{label} {returns.index[0].date()} to {returns.index[-1].date()} "
          f"{json.dumps(metrics, allow_nan=False)}")
    return metrics


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        cfg = yaml.safe_load(source)
    universe = cfg["universe"]
    symbols = [*universe, cfg["risk_free"]]
    if len(universe) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Use at least two distinct sector ETFs and a separate risk-free proxy")
    if any(not re.fullmatch(r"[A-Z]{1,6}", ticker) for ticker in symbols):
        raise ValueError("Use US ETF ticker symbols")

    dates = cfg["dates"]
    download_start = pd.Timestamp(dates["download_start"])
    download_end = pd.Timestamp(dates["download_end_exclusive"])
    start = pd.Timestamp(dates["backtest_start"])
    split = pd.Timestamp(dates["is_end"])
    if not download_start < start <= split < download_end:
        raise ValueError("Dates must be ordered as warm-up start, backtest start, IS end, download end")
    execution = cfg["execution"]
    lag = execution["lag_sessions"]
    cost = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    friction = (cost + slippage) / 10_000
    stress_multiplier = cfg["robustness"]["friction_multiplier"]
    if (not isinstance(lag, int) or lag < 1 or min(cost, slippage) < 0
            or stress_multiplier < 1 or friction * stress_multiplier >= 1):
        raise ValueError("Invalid execution lag or friction")

    fetch_start = download_start.date().isoformat()
    fetch_end = download_end.date().isoformat()
    raw_prices, fetched_at = fetch_prices(symbols, fetch_start, fetch_end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    overnight, intraday, risk_free = market_returns(raw_prices, universe, cfg["risk_free"], fetch_start, fetch_end)
    returns = overnight * intraday - 1.0
    evaluation = returns.loc[start:].index
    is_dates = evaluation[evaluation <= split]
    oos_dates = evaluation[evaluation > split]
    if min(len(is_dates), len(oos_dates)) < 2 or not np.isfinite(risk_free.loc[evaluation]).all():
        raise ValueError("Need both evaluation periods and complete BIL returns over them")

    model = cfg["model"]
    print("ROBUSTNESS (IS only)")
    is_returns = returns.loc[:split]
    is_overnight = overnight.loc[is_dates]
    is_intraday = intraday.loc[is_dates]
    is_targets, _ = monthly_targets(is_returns, start, lag, model)
    summarize("IS configured reference", backtest(is_overnight, is_intraday, is_targets, friction), risk_free)
    trials = 1
    for lookback in cfg["robustness"]["scenario_lookbacks"]:
        variant = {**model, "scenario_lookback": lookback}
        targets, _ = monthly_targets(is_returns, start, lag, variant)
        summarize(f"IS empirical lookback {lookback}", backtest(is_overnight, is_intraday, targets, friction), risk_free)
        trials += 1
    targets, _ = monthly_targets(is_returns, start, lag, model, use_composition=False)
    summarize("IS empirical shares only", backtest(is_overnight, is_intraday, targets, friction), risk_free)
    trials += 1
    summarize(f"IS friction x{stress_multiplier:g}",
              backtest(is_overnight, is_intraday, is_targets, friction * stress_multiplier), risk_free)
    trials += 1

    targets, (fit_count, fallback_count, min_exceedances) = monthly_targets(returns, start, lag, model)
    for date, weights in is_targets.items():
        if not np.array_equal(weights, targets[date]):
            raise RuntimeError(f"Adding OOS data changed the dated IS weights on {date.date()}")
    print("LOOK_AHEAD_CHECK: identical IS weights with prices truncated at the IS end")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print(f"EXECUTION: {lag} session(s) after signal close at the open, {cost:g} bp costs "
          f"plus {slippage:g} bp slippage per side")
    print(f"COMPOSITION: {fit_count} monthly fits, {fallback_count} empirical fallbacks, "
          f"minimum {min_exceedances} training exceedances")
    daily_results = backtest(overnight.loc[evaluation], intraday.loc[evaluation], targets, friction)
    equal = np.full(len(universe), 1.0 / len(universe))
    benchmark_targets = dict.fromkeys(targets, equal)
    benchmark = backtest(overnight.loc[evaluation], intraday.loc[evaluation], benchmark_targets, friction)
    result = {
        "strategy": cfg["strategy"],
        "data_range": [evaluation[0].date().isoformat(), evaluation[-1].date().isoformat()],
        "is": summarize("IS", daily_results.loc[is_dates], risk_free),
        "oos": summarize("OOS", daily_results.loc[oos_dates], risk_free),
        "full": summarize("FULL", daily_results, risk_free),
        "benchmark": summarize("BENCHMARK monthly equal weight", benchmark, risk_free),
    }
    if any(result[period]["n_trades"] <= 0 for period in ("is", "oos", "full", "benchmark")):
        raise RuntimeError("Expected simulated fills in each reported period")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

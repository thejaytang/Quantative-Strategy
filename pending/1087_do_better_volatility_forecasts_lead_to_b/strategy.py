"""Weekly graph-augmented HAR forecasts and long-only minimum variance.

Data source: Yahoo Finance via yfinance (sector ETFs, SPY and BIL).
Paper: Rylan Wade (2026), Do Better Volatility Forecasts Lead to Better
Portfolios? Evidence from Graph Neural Networks, https://arxiv.org/abs/2605.19278
(arXiv perpetual non-exclusive distribution license).
References read for design only; implementation written independently:
https://github.com/waderylan/sp500-gnn (no public code license found)
https://github.com/AlexLong152/realized-vol-forecast (MIT)
https://pypi.org/project/arch/ (NCSA)
https://bashtage.github.io/arch/univariate/generated/arch.univariate.HARX.html (NCSA)
"""

import hashlib
import json
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo Finance adjusted close for forecasts and BIL; split-adjusted Open/Close for fills and marks; "
    "distributions credited separately"
)


# --- DATA FETCH (network) ---
def fetch_raw(tickers, start, end):
    """Return the unmodified yfinance table and its original UTC download time."""
    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    key = ",".join([str(start.date()), str(end.date()), *sorted(tickers)])
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = cache / f"yahoo_daily_{digest}.csv"
    if path.exists():
        with path.open(encoding="utf-8", newline="") as cached:
            header = cached.readline().strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch time in {path}")
            raw = pd.read_csv(cached, header=[0, 1], index_col=0)
        return raw, datetime.fromisoformat(header.removeprefix("# fetched_at=")).isoformat()

    import yfinance as yf

    fields = pd.MultiIndex.from_product([["Open", "Close", "Adj Close", "Dividends"], tickers])
    with TemporaryDirectory(dir=cache, prefix="yfinance_") as scratch:
        yf.set_tz_cache_location(scratch)
        for _ in range(2):
            raw = yf.download(
                tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                auto_adjust=False, actions=True, progress=False, threads=4, timeout=12,
            )
            if raw is not None and not raw.empty and raw.reindex(columns=fields).notna().all().all():
                break
        else:
            raise RuntimeError("Yahoo Finance did not return complete daily bars for the configured symbols")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # yfinance exposes a DataFrame, so preserve every returned field and row in CSV.
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=cache, delete=False) as output:
        temporary_path = Path(output.name)
        try:
            output.write(f"# fetched_at={fetched_at}\n")
            raw.to_csv(output)
            output.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def price_relatives(raw, tickers, start, end):
    raw = raw.copy()
    raw.index = pd.DatetimeIndex(pd.to_datetime(raw.index)).tz_localize(None).normalize()
    raw = raw.sort_index().loc[start:end]
    dates = raw.index
    if len(dates) < 2 or not dates.is_unique or dates[0] - start > pd.Timedelta(days=7):
        raise ValueError("Missing start coverage or duplicate Yahoo Finance sessions")
    if end - dates[-1] > pd.Timedelta(days=7) or (dates[1:] - dates[:-1]).days.max() > 7:
        raise ValueError("Missing end coverage or a gap in Yahoo Finance sessions")

    close = raw["Close"][tickers].astype(float)
    adjusted_close = raw["Adj Close"][tickers].astype(float)
    open_price = raw["Open"][tickers].astype(float)
    for prices in (close, adjusted_close, open_price):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Invalid daily bar in the fixed universe")

    distributions = raw["Dividends"][tickers].astype(float)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    if not np.isfinite(distributions.to_numpy()).all() or (distributions < 0).any().any():
        raise ValueError("Invalid cash distribution in the fixed universe")

    # Yahoo already normalizes split units in Open, Close and distributions.
    # Any later adjustment common to adjacent prices cancels in these ratios.
    previous_close = close.shift(1)
    total_return = np.log(adjusted_close / adjusted_close.shift(1))
    return total_return, open_price / previous_close, close / open_price, distributions / previous_close


def weekly_inputs(log_returns, assets, market, spec, end):
    returns = log_returns[assets]
    weekly = returns.resample("W-FRI")
    observed = weekly.std().where(weekly.count() >= spec["min_sessions_per_label"])
    observed *= np.sqrt(SESSIONS_PER_YEAR)
    # Decide at the Friday close time each week, even when Friday is a holiday.
    weeks = observed.index[observed.index <= end]
    observed = observed.loc[weeks]
    close_locations = returns.index.searchsorted(weeks, side="right") - 1

    log_volatility = [
        np.log(returns.rolling(days).std() * np.sqrt(SESSIONS_PER_YEAR))
        for days in spec["har_days"]
    ]
    market_volatility = np.log(
        log_returns[market].rolling(spec["har_days"][1]).std() * np.sqrt(SESSIONS_PER_YEAR)
    )
    n_weeks, n_assets = len(weeks), len(assets)
    include_peers = spec["include_peers"]
    feature_count = len(log_volatility) + 1 + (2 if include_peers else 0)
    features = np.full((n_weeks, n_assets, feature_count), np.nan)
    correlation = np.full((n_weeks, n_assets, n_assets), np.nan)
    risk_days = spec["covariance_days"]
    peer_days = spec["peer_corr_days"]
    daily_values = returns.to_numpy()
    for week, session in enumerate(close_locations):
        if session < max(risk_days, peer_days if include_peers else 0):
            continue
        end = session + 1
        own = np.column_stack([values.iloc[session].to_numpy() for values in log_volatility])
        features[week, :, :own.shape[1]] = own
        features[week, :, own.shape[1]] = market_volatility.iloc[session]
        correlation[week] = np.corrcoef(daily_values[end - risk_days:end], rowvar=False)
        if include_peers:
            peer_corr = np.corrcoef(daily_values[end - peer_days:end], rowvar=False)
            adjacent = np.abs(peer_corr) >= spec["peer_corr_threshold"]
            # Exclude self edges except as a fallback for an isolated fund.
            np.fill_diagonal(adjacent, False)
            adjacent |= np.diag(~adjacent.any(axis=1))
            features[week, :, -2:] = (adjacent @ own[:, :2]) / adjacent.sum(axis=1, keepdims=True)
    return observed, features, correlation


def fit_ridge(features, target, penalty):
    # Center by sector to estimate sector intercepts and shared slopes.
    feature_mean = features.mean(axis=0)
    target_mean = target.mean(axis=0)
    centered = (features - feature_mean).reshape(-1, features.shape[-1])
    feature_scale = centered.std(axis=0)
    feature_scale[feature_scale == 0] = 1.0
    design = centered / feature_scale
    ridge = penalty * len(design) * np.eye(design.shape[1])
    slopes = np.linalg.solve(design.T @ design + ridge, design.T @ (target - target_mean).ravel())
    slopes /= feature_scale
    return target_mean - feature_mean @ slopes, slopes


def min_variance(volatility, correlation, shrinkage, max_weight):
    size = len(volatility)
    shrunk_corr = (1.0 - shrinkage) * correlation + shrinkage * np.eye(size)
    covariance = shrunk_corr * np.outer(volatility, volatility)
    covariance /= np.trace(covariance) / size
    result = minimize(
        lambda weights: 0.5 * weights @ covariance @ weights,
        np.full(size, 1.0 / size),
        jac=lambda weights: covariance @ weights,
        method="SLSQP",
        bounds=[(0.0, max_weight)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-10, "maxiter": 100},
    )
    if not result.success or not np.isclose(result.x.sum(), 1.0, atol=1e-9, rtol=0):
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    weights = result.x.clip(0.0, max_weight)
    return weights / weights.sum()


def build_targets(log_returns, assets, market, spec, start, end, is_end, lag):
    log_returns = log_returns.loc[:end]
    observed, features, correlations = weekly_inputs(log_returns, assets, market, spec, end)
    target = np.log(observed.to_numpy())[1:]
    complete_features = np.isfinite(features).all(axis=(1, 2))
    complete_rows = complete_features[:-1] & np.isfinite(target).all(axis=1)
    weeks = observed.index
    is_label_limit = max(0, weeks.searchsorted(is_end, side="right") - 1)
    sessions = log_returns.index
    targets = {}
    scored = []
    last_fit_stop = None
    for week, as_of in enumerate(weeks):
        fill_row = sessions.searchsorted(as_of, side="right") + lag - 1
        if fill_row >= len(sessions) or not start <= sessions[fill_row] <= end:
            continue
        if not complete_features[week] or not np.isfinite(correlations[week]).all():
            raise ValueError(f"Insufficient trailing feature data at {as_of.date()}")
        # Pair row j with realized week j+1. At origin i use j+1 <= i,
        # and never use a realized label beyond the IS cutoff.
        fit_stop = min(week, is_label_limit)
        if fit_stop != last_fit_stop:
            labels_known = complete_rows[:fit_stop]
            if labels_known.sum() < spec["min_train_weeks"]:
                raise ValueError(f"Insufficient completed training weeks at {as_of.date()}")
            intercept, slopes = fit_ridge(
                features[:fit_stop][labels_known], target[:fit_stop][labels_known], spec["ridge_penalty"],
            )
            last_fit_stop = fit_stop
        forecast = np.exp(intercept + features[week] @ slopes)
        if not np.isfinite(forecast).all() or (forecast <= 0).any():
            raise ValueError(f"Invalid volatility forecast at {as_of.date()}")
        targets[sessions[fill_row]] = min_variance(
            forecast, correlations[week], spec["correlation_shrinkage"], spec["max_weight"],
        )
        if week + 1 < len(weeks) and start <= weeks[week + 1] <= end:
            actual = observed.iloc[week + 1]
            if np.isfinite(actual).all():
                prediction = pd.Series(forecast, index=assets)
                mse = np.square(prediction - actual).mean()
                rank_ic = prediction.rank().corr(actual.rank())
                scored.append((weeks[week + 1], mse, rank_ic))
    scores = pd.DataFrame(scored, columns=["label_end", "mse", "rank_ic"]).set_index("label_end")
    return targets, scores


def simulate(overnight, intraday, distributions, targets, friction, cash_lag):
    positions = np.zeros(overnight.shape[1])
    cash = 1.0
    receivables = deque()
    pending_value = 0.0
    daily_rows = []
    for date, gap, session_move, distribution in zip(
        overnight.index, overnight.to_numpy(), intraday.to_numpy(), distributions.to_numpy(),
    ):
        prior_close_value = cash + positions.sum() + pending_value
        while receivables and receivables[0][0] <= date:
            _, payment = receivables.popleft()
            cash += payment
            pending_value -= payment
        earned = positions @ distribution
        positions *= gap
        gross_turnover = 0.0
        trades = 0
        if date in targets:
            open_value = cash + positions.sum()
            changes = open_value * targets[date] - positions
            changes[np.abs(changes) < 1e-12 * open_value] = 0.0
            sales = (-changes).clip(min=0)
            buys = changes.clip(min=0)
            cash += (1.0 - friction) * sales.sum()
            requested = (1.0 + friction) * buys.sum()
            if requested > cash:
                buys *= cash / requested
                cash = 0.0
            else:
                cash -= requested
            positions += buys - sales
            traded = buys + sales
            gross_turnover = traded.sum() / (open_value + pending_value)
            trades = int(np.count_nonzero(traded))
        # Close prices mark the result after all opening fills and fees.
        positions *= session_move
        if earned > 0:
            receivables.append((date + cash_lag, earned))
            pending_value += earned
        close_value = cash + positions.sum() + pending_value
        daily_rows.append((close_value / prior_close_value - 1.0, gross_turnover, trades))
    return pd.DataFrame(daily_rows, index=overnight.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    excess = returns - risk_free.loc[returns.index]
    growth = (1.0 + returns).cumprod()
    volatility = returns.std()
    excess_volatility = excess.std()
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth.iloc[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() * annualizer / volatility),
        "sharpe_excess": float(excess.mean() * annualizer / excess_volatility),
        "max_drawdown": float((growth / growth.cummax().clip(lower=1.0) - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def print_line(label, values):
    print(f"{label}: {json.dumps(values, ensure_ascii=False, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    assets, market, cash_proxy = config["universe"], config["market_reference"], config["risk_free_reference"]
    tickers = [*assets, market, cash_proxy]
    data_start, start, is_end, end = (
        pd.Timestamp(config["dates"][key])
        for key in ("data_start", "backtest_start", "is_end", "backtest_end")
    )
    spec = {**config["model"], "include_peers": True}
    execution = config["execution"]
    lag = execution["signal_lag_sessions"]
    cost = execution["transaction_cost_bps"]
    slippage = execution["slippage_bps"]
    cash_lag_days = execution["distribution_cash_lag_days"]
    friction = (cost + slippage) / 10_000.0
    robustness = config["robustness"]
    stress_friction = (cost + robustness["higher_slippage_bps"]) / 10_000.0
    if len(tickers) != len(set(tickers)) or len(assets) < 2:
        raise ValueError("Configure distinct symbols and at least two portfolio assets")
    if not data_start < start < is_end < end or type(lag) is not int or lag < 1:
        raise ValueError("Expected chronological dates and a positive integer signal lag")
    if type(cash_lag_days) is not int or cash_lag_days < 1:
        raise ValueError("Expected a positive integer distribution cash lag")
    cash_lag = pd.Timedelta(days=cash_lag_days)
    if min(cost, slippage) < 0 or not friction < stress_friction < 1:
        raise ValueError("Expected nonnegative trading frictions and a higher stress cost below 100%")
    if len(spec["har_days"]) != 3 or min(spec["har_days"]) < 2 or spec["ridge_penalty"] <= 0:
        raise ValueError("Configure three volatility lookbacks and a positive ridge penalty")
    if not 1 / len(assets) <= spec["max_weight"] <= 1 or not 0 < spec["correlation_shrinkage"] <= 1:
        raise ValueError("Infeasible allocation limits or correlation shrinkage")

    raw, fetched_at = fetch_raw(tickers, data_start, end)
    log_returns, all_overnight, all_intraday, all_distributions = price_relatives(raw, tickers, data_start, end)
    overnight = all_overnight.loc[start:end, assets]
    intraday = all_intraday.loc[start:end, assets]
    distributions = all_distributions.loc[start:end, assets]
    risk_free = np.expm1(log_returns.loc[start:end, cash_proxy])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    # The predeclared default always supplies the official result.
    targets, forecast_scores = build_targets(log_returns, assets, market, spec, start, end, is_end, lag)
    official = simulate(overnight, intraday, distributions, targets, friction, cash_lag)
    equal_weights = np.full(len(assets), 1.0 / len(assets))
    benchmark = simulate(
        overnight, intraday, distributions, dict.fromkeys(targets, equal_weights), friction, cash_lag,
    )
    periods = {"is": official.loc[:is_end].index, "oos": official.loc[official.index > is_end].index,
               "full": official.index}
    output = {"strategy": config["strategy"], "data_range": {
        "start": str(official.index[0].date()), "end": str(official.index[-1].date()),
    }}
    for name, dates in periods.items():
        output[name] = metrics(official.loc[dates], risk_free)
        benchmark_metrics = metrics(benchmark.loc[dates], risk_free)
        print_line(name.upper(), output[name])
        print_line(f"BENCHMARK_{name.upper()} (weekly equal weight)", benchmark_metrics)
    output["benchmark"] = benchmark_metrics
    if min(output["is"]["n_trades"], output["oos"]["n_trades"]) < 1:
        raise RuntimeError("Required opening fills are missing in at least one period")
    for name, scores in (("IS", forecast_scores.loc[:is_end]),
                         ("OOS", forecast_scores.loc[forecast_scores.index > is_end])):
        print_line(f"VOLATILITY_FORECAST_{name}", {**scores.mean().to_dict(), "weeks": len(scores)})

    print("ROBUSTNESS (IS ONLY)")
    is_overnight, is_intraday = overnight.loc[:is_end], intraday.loc[:is_end]
    is_distributions = distributions.loc[:is_end]
    print_line("default", output["is"])
    variants = [(f"peer_corr_days_{days}", {**spec, "peer_corr_days": days})
                for days in robustness["peer_corr_days"]]
    variants.append(("without_peer_features", {**spec, "include_peers": False}))
    trials = 1
    for label, variant in variants:
        variant_targets, variant_scores = build_targets(
            log_returns.loc[:is_end], assets, market, variant, start, is_end, is_end, lag,
        )
        trial = simulate(is_overnight, is_intraday, is_distributions, variant_targets, friction, cash_lag)
        print_line(label, {**metrics(trial, risk_free), **variant_scores.mean().to_dict()})
        trials += 1
    is_targets = {date: weights for date, weights in targets.items() if date <= is_end}
    stressed = simulate(is_overnight, is_intraday, is_distributions, is_targets, stress_friction, cash_lag)
    print_line("higher_slippage", metrics(stressed, risk_free))
    trials += 1

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("STATUS: 已回测 | pending review")
    print_line("RESULTS_JSON", output)


if __name__ == "__main__":
    main()

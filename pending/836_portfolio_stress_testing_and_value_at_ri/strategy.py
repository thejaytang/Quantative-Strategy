"""Walk-forward portfolio stress and Value at Risk sizing for research.

Paper: Portfolio Stress Testing and Value at Risk (VaR) Incorporating Current
Market Conditions, Krishan Mohan Nagpal (2024), CC BY-NC-SA 4.0.
https://arxiv.org/abs/2409.18970

References (ideas and estimator API; independently written strategy):
- Finite variational mixture tutorial (BSD-3-Clause):
  https://scikit-learn.org/stable/auto_examples/mixture/plot_concentration_prior.html
  https://github.com/scikit-learn/scikit-learn/blob/main/examples/mixture/plot_concentration_prior.py
  https://pypi.org/project/scikit-learn/
- Unsupervised Discovery of Market Regimes (no license found, ideas only):
  https://github.com/nickdatak/Unsupervised-Discovery-of-Market-Regimes
- Regime-Conditional Value-at-Risk via HMMs (no license found, ideas only):
  https://github.com/Qassim-Ali/Regime-Conditional-VAR-using-HMM
- Notebook search references only (no notebook license established):
  https://quantopian-archive.netlify.app/notebooks/notebooks/quantopian_notebook_385
  https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models

Data source: Yahoo Finance via yfinance (SPY, SHV, BIL) and FRED CSV
(VIXCLS, T10Y2Y).
"""

import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view
from sklearn.mixture import BayesianGaussianMixture
from threadpoolctl import threadpool_limits


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_fred(series, start, end):
    from urllib.request import HTTPRedirectHandler, build_opener

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={start}&coed={end}"
    with build_opener(NoRedirect()).open(url, timeout=30) as response:
        if response.headers.get_content_type() not in {"application/csv", "text/csv"}:
            raise RuntimeError(f"FRED {series} returned a non-CSV response")
        return response.read()


def read_or_fetch_csv(path, download):
    from tempfile import NamedTemporaryFile

    if not path.exists():
        content = download()
        table = pd.read_csv(BytesIO(content))
        if table.empty:
            raise ValueError(f"Empty data response for {path.name}")
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temporary = NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False)
        temporary_path = Path(temporary.name)
        try:
            with temporary:
                temporary.write(f"# fetched_at={timestamp}\n".encode("ascii"))
                temporary.write(content)
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)

    with path.open("rb") as cached:
        header = cached.readline().decode("ascii").strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path.name}")
        timestamp = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        return pd.read_csv(cached), timestamp


def download_yahoo(ticker, start, exclusive_end):
    import yfinance as yf

    # yfinance returns a parsed table. Serialize the entire table before any
    # filtering or transformations rather than attempting to recover an HTTP CSV.
    table = yf.Ticker(ticker).history(
        start=start, end=exclusive_end, interval="1d", auto_adjust=False,
        actions=True, repair=False, timeout=15,
    )
    return table.to_csv().encode("utf-8")


def fetch_tables(cfg):
    from tempfile import TemporaryDirectory

    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    start, end = (cfg["dates"][key] for key in ("data_start", "end"))
    exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    prices, macro, fetch_times = {}, {}, []
    with TemporaryDirectory(prefix="yfinance-", dir=cache) as yahoo_cache:
        yf.set_tz_cache_location(yahoo_cache)
        yf.config.debug.hide_exceptions = False
        for ticker in dict.fromkeys(cfg["universe"].values()):
            path = cache / f"yahoo_{ticker}_{start}_{end}.csv"
            prices[ticker], timestamp = read_or_fetch_csv(
                path, lambda: download_yahoo(ticker, start, exclusive_end),
            )
            fetch_times.append(timestamp)
    for role in ("vix", "yield_spread"):
        series = cfg["macro"][role]
        path = cache / f"fred_{series}_{start}_{end}.csv"
        macro[series], timestamp = read_or_fetch_csv(path, lambda: download_fred(series, start, end))
        fetch_times.append(timestamp)
    return prices, macro, max(fetch_times).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def forward_adjust_prices(table):
    dates = pd.to_datetime(table["Date"].str.slice(0, 10), format="%Y-%m-%d")
    bars = table.set_index(pd.DatetimeIndex(dates)).sort_index()
    if not bars.index.is_unique:
        raise ValueError("Duplicate Yahoo Finance sessions")
    prices = bars[["Open", "Close"]]
    if not np.isfinite(prices).to_numpy().all() or (prices <= 0).to_numpy().any():
        raise ValueError("Missing or invalid ETF open or close")
    distributions = bars["Dividends"].copy()
    if "Capital Gains" in bars:
        distributions += bars["Capital Gains"]
    # Yahoo's quote prices already reflect splits. Chain cash distributions
    # forward using the preceding close and the declared ex-date amount.
    distribution_fraction = distributions / prices["Close"].shift(1)
    distribution_fraction.iloc[0] = 0.0
    if not np.isfinite(distribution_fraction).all() or not distribution_fraction.between(0, 1, inclusive="left").all():
        raise ValueError("Missing or invalid ETF distribution")
    factor = (1.0 / (1.0 - distribution_fraction)).cumprod()
    return prices.mul(factor, axis=0)


def lagged_fred(table, series, sessions, lag):
    dates = pd.to_datetime(table.iloc[:, 0], format="%Y-%m-%d")
    values = pd.Series(pd.to_numeric(table[series], errors="coerce").to_numpy(), index=dates)
    values = values.dropna().sort_index()
    if not values.index.is_unique or values.empty or values.index[-1] < sessions[-1] - pd.Timedelta(days=7):
        raise ValueError(f"Missing recent observations or duplicate dates in {series}")
    # Align only backward, then apply the publication buffer on the ETF calendar.
    return values.reindex(sessions, method="ffill").shift(lag)


def prepare_inputs(raw_prices, raw_macro, cfg):
    dates, universe, macro = (cfg[key] for key in ("dates", "universe", "macro"))
    adjusted = {ticker: forward_adjust_prices(table) for ticker, table in raw_prices.items()}
    equity = adjusted[universe["equity"]].loc[dates["data_start"]:dates["end"]]
    sessions = equity.index
    if (sessions.empty or sessions[0] > pd.Timestamp(dates["data_start"]) + pd.Timedelta(days=7)
            or sessions[-1] < pd.Timestamp(dates["end"]) - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance history does not cover the requested date range")
    for ticker, bars in adjusted.items():
        if not bars.loc[dates["data_start"]:dates["end"]].index.equals(sessions):
            raise ValueError(f"ETF sessions for {ticker} differ from the equity calendar")
    opens = pd.DataFrame({ticker: bars.loc[sessions, "Open"] for ticker, bars in adjusted.items()})
    closes = pd.DataFrame({ticker: bars.loc[sessions, "Close"] for ticker, bars in adjusted.items()})
    vix, spread = (
        lagged_fred(raw_macro[macro[role]], macro[role], sessions, macro["publication_lag_sessions"])
        for role in ("vix", "yield_spread")
    )
    lookback = cfg["model"]["feature_sessions"]
    log_close = np.log(equity["Close"])
    features = pd.DataFrame({
        "equity_log_return": log_close.diff(lookback),
        "equity_realized_vol": log_close.diff().rolling(lookback).std() * np.sqrt(SESSIONS_PER_YEAR),
        "log_vix": np.log(vix),
        "yield_spread": spread,
    })
    return opens, closes, features


def forward_loss_samples(equity_opens, lag, model):
    """Index each outcome by its signal row, starting the path at its fill open."""
    prices = equity_opens[lag:]
    var_horizon, stress_horizon = model["var_horizon"], model["stress_horizon"]
    var_losses = 1.0 - prices[var_horizon:] / prices[:-var_horizon]
    paths = sliding_window_view(prices, stress_horizon + 1)
    peak_losses = np.zeros(len(paths))
    for duration in range(1, model["stress_duration"] + 1):
        losses = 1.0 - paths[:, duration:] / paths[:, :-duration]
        peak_losses = np.maximum(peak_losses, losses.max(axis=1))
    return var_losses, peak_losses


def empirical_loss_quantile(losses, confidence, probabilities=None):
    if probabilities is None:
        index = int(np.ceil(confidence * len(losses))) - 1
        return max(0.0, float(np.partition(losses, index)[index]))

    order = np.argsort(losses)
    cumulative = probabilities[order].cumsum()
    index = np.searchsorted(cumulative, confidence * cumulative[-1])
    return max(0.0, float(losses[order[index]]))


def conditional_loss(mixture, center, scale, feature_values, current, sample, losses, confidence, prior):
    if mixture is None:
        return empirical_loss_quantile(losses[sample], confidence)

    membership = mixture.predict_proba((feature_values[sample] - center) / scale)
    # Convert memberships to an empirical distribution within each component.
    # The prior shares a fixed small amount of mass across all mature outcomes.
    conditional_mass = (membership + prior / len(membership)) / (membership.sum(axis=0) + prior)
    return empirical_loss_quantile(losses[sample], confidence, conditional_mass @ current)


def estimate_targets(features, outcomes, fill_rows, cfg, fit_sessions, conditional=True):
    execution, model = cfg["execution"], cfg["model"]
    lag = execution["lag_sessions"]
    feature_values = features.to_numpy()
    results = []
    iteration_limit_hits = 0
    for fill in fill_rows:
        signal = fill - lag
        var_stop = signal - lag - model["var_horizon"] + 1
        stress_stop = signal - lag - model["stress_horizon"] + 1
        var_start = var_stop - model["var_samples"]
        stress_start = stress_stop - model["stress_samples"]
        fit_start = signal - fit_sessions
        if min(fit_start, var_start, stress_start) < 0:
            raise ValueError("The configured start date leaves insufficient warm-up history")
        if not np.isfinite(feature_values[min(fit_start, var_start, stress_start):signal + 1]).all():
            raise ValueError(f"Missing market features before {features.index[signal].date()}")

        mixture = center = scale = current = None
        if conditional:
            train = feature_values[fit_start:signal]
            center, scale = train.mean(axis=0), train.std(axis=0)
            scale = np.where(scale > 0, scale, 1.0)
            mixture = BayesianGaussianMixture(
                n_components=model["components"], covariance_type="tied", reg_covar=1e-5,
                weight_concentration_prior_type="dirichlet_distribution",
                weight_concentration_prior=model["dirichlet_weight_prior"],
                max_iter=model["max_iter"], init_params="k-means++",
                random_state=model["random_seed"],
            ).fit((train - center) / scale)
            iteration_limit_hits += int(not mixture.converged_)
            current = mixture.predict_proba((feature_values[[signal]] - center) / scale)[0]

        var = conditional_loss(
            mixture, center, scale, feature_values, current, slice(var_start, var_stop),
            outcomes[0], model["var_confidence"], model["prior_observations"],
        )
        stress = conditional_loss(
            mixture, center, scale, feature_values, current, slice(stress_start, stress_stop),
            outcomes[1], model["stress_confidence"], model["prior_observations"],
        )
        equity_weight = min(
            model["var_budget"] / max(model["var_budget"], var),
            model["stress_budget"] / max(model["stress_budget"], stress),
        )
        results.append((signal, var, stress, equity_weight))

    targets = pd.DataFrame(
        results, index=features.index[fill_rows], columns=["signal_row", "var", "stress", "equity_weight"],
    )
    return targets, iteration_limit_hits


def rebalance_at_open(positions, cash, open_prices, weights, fee_rate):
    position_values = positions * open_prices
    open_value = float(position_values.sum()) + cash
    low, high = 0.0, open_value
    # Find the post-fee value that funds the specified weights. Fees are
    # charged on each side, including sales that fund purchases.
    for _ in range(48):
        trial = (low + high) / 2.0
        traded_value = np.abs(weights * trial - position_values).sum()
        if trial + fee_rate * traded_value <= open_value:
            low = trial
        else:
            high = trial

    changes = weights * low - position_values
    changes[np.abs(changes) <= open_value * 1e-12] = 0.0
    sold = np.maximum(-changes, 0.0)
    bought = np.maximum(changes, 0.0)
    cash += float(sold.sum()) * (1.0 - fee_rate)
    buy_cost = float(bought.sum()) * (1.0 + fee_rate)
    if buy_cost > cash:
        bought *= cash / buy_cost
        buy_cost = cash
    cash -= buy_cost
    positions = (position_values - sold + bought) / open_prices
    turnover = float((sold + bought).sum()) / open_value
    n_trades = int(np.count_nonzero(sold + bought))
    return positions, cash, turnover, n_trades


def simulate(opens, closes, targets, fee_rate):
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    trades = targets.reindex(opens.index).to_numpy()
    rows = []
    for opening, closing, weights in zip(opens.to_numpy(), closes.to_numpy(), trades, strict=True):
        turnover = n_trades = 0
        if np.isfinite(weights).all():
            positions, cash, turnover, n_trades = rebalance_at_open(positions, cash, opening, weights, fee_rate)
        if cash < 0.0 or (positions < 0.0).any():
            raise ArithmeticError("Negative cash or positions after rebalance")
        value = float(positions @ closing) + cash
        rows.append((value / previous_value - 1.0, turnover, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=opens.index, columns=["daily_return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["daily_return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / SESSIONS_PER_YEAR
    daily_vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": growth[-1] ** (1.0 / years) - 1.0,
        "ann_vol": daily_vol * annualizer,
        "sharpe": float(returns.mean()) * annualizer / daily_vol if daily_vol else None,
        "sharpe_excess": float(excess.mean()) * annualizer / excess_vol if excess_vol else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": growth[-1] - 1.0,
        "turnover": float(daily_results["turnover"].sum()) / years,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def risk_diagnostics(targets, outcomes, last_session, cfg):
    signals = targets["signal_row"].to_numpy(dtype=int)
    lag = cfg["execution"]["lag_sessions"]
    summary = {"mean_target_equity_weight": float(targets["equity_weight"].mean())}
    for name, losses in zip(("var", "stress"), outcomes, strict=True):
        mature = signals + lag + cfg["model"][f"{name}_horizon"] <= last_session
        realized = losses[signals[mature]]
        forecast = targets[name].to_numpy()[mature]
        summary[f"{name}_forecasts"] = len(realized)
        summary[f"{name}_breach_rate"] = float(np.mean(realized > forecast)) if len(realized) else None
    return summary


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        cfg = yaml.safe_load(source)
    dates, execution, model = (cfg[key] for key in ("dates", "execution", "model"))
    if execution["lag_sessions"] < 1 or cfg["macro"]["publication_lag_sessions"] < 1:
        raise ValueError("Both execution and publication lags must be positive")
    if not 0 < model["stress_duration"] <= model["stress_horizon"] or model["var_horizon"] < 1:
        raise ValueError("Invalid forecast horizons")
    fee_rate = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or fee_rate * max(1.0, cfg["robustness"]["cost_multiplier"]) >= 1:
        raise ValueError("Invalid execution cost")

    raw_prices, raw_macro, fetched_at = fetch_tables(cfg)
    opens, closes, features = prepare_inputs(raw_prices, raw_macro, cfg)
    equity, defensive, risk_free_ticker = (cfg["universe"][key] for key in ("equity", "defensive", "risk_free"))
    outcomes = forward_loss_samples(opens[equity].to_numpy(), execution["lag_sessions"], model)
    calendar = opens.index
    first, split = calendar.searchsorted([dates["backtest_start"], dates["oos_start"]])
    if first + 1 >= split or split + 1 >= len(calendar):
        raise ValueError("Both evaluation periods need at least two sessions")
    weeks = calendar.to_period("W-SUN")
    weekly_opens = np.flatnonzero(weeks[1:] != weeks[:-1]) + 1
    fill_rows = np.r_[first, weekly_opens[weekly_opens > first]]
    is_fills = fill_rows[fill_rows < split]
    trading_opens, trading_closes = (frame.iloc[first:][[equity, defensive]] for frame in (opens, closes))
    risk_free = closes[risk_free_ticker].pct_change().iloc[first:].copy()
    risk_free.iloc[0] = closes[risk_free_ticker].iloc[first] / opens[risk_free_ticker].iloc[first] - 1.0

    def simulate_targets(targets, opening, closing, fees):
        weights = pd.DataFrame({equity: targets["equity_weight"], defensive: 1.0 - targets["equity_weight"]})
        return simulate(opening, closing, weights, fees)

    with threadpool_limits(limits=1):
        targets, limit_hits = estimate_targets(features, outcomes, fill_rows, cfg, model["fit_sessions"])
        official = simulate_targets(targets, trading_opens, trading_closes, fee_rate)
        benchmark_weights = pd.DataFrame({equity: [1.0]}, index=trading_opens.index[:1])
        benchmark = simulate(trading_opens[[equity]], trading_closes[[equity]], benchmark_weights, fee_rate)
        is_end = calendar[split - 1]
        is_targets = targets.loc[:is_end]
        is_opens, is_closes = trading_opens.loc[:is_end], trading_closes.loc[:is_end]
        is_features = features.iloc[:split]
        is_outcomes = forward_loss_samples(opens[equity].iloc[:split].to_numpy(), execution["lag_sessions"], model)
        robustness = []
        for fit_sessions in cfg["robustness"]["fit_sessions"]:
            nearby, nearby_limit_hits = estimate_targets(is_features, is_outcomes, is_fills, cfg, fit_sessions)
            robustness.append((f"fit_sessions={fit_sessions}", nearby, fee_rate, nearby_limit_hits))
        unconditional, _ = estimate_targets(is_features, is_outcomes, is_fills, cfg, model["fit_sessions"], conditional=False)
        robustness.extend([
            ("unconditional empirical tails", unconditional, fee_rate, None),
            (f"costs x{cfg['robustness']['cost_multiplier']:g}", is_targets,
             fee_rate * cfg["robustness"]["cost_multiplier"], None),
        ])

    period_slices = {"is": slice(None, is_end), "oos": slice(calendar[split], None), "full": slice(None)}
    evaluated = {period: metrics(official.loc[dates_slice], risk_free) for period, dates_slice in period_slices.items()}
    if (official["n_trades"] > 0).sum() < 2:
        raise ValueError("The official backtest did not rebalance after entry")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted bars; forward cash-distribution total-return adjustment")
    date_range = [calendar[first].date().isoformat(), calendar[-1].date().isoformat()]
    print(f"DATE RANGE: {date_range[0]} to {date_range[1]}")
    print(f"IS_END: {is_end.date()}  OOS_START: {calendar[split].date()}")
    print(f"REGIME_FIT_LIMIT_HITS: {limit_hits}/{len(targets)}")
    for period, result in evaluated.items():
        details = risk_diagnostics(targets.loc[period_slices[period]], outcomes, split - 1 if period == "is" else len(calendar) - 1, cfg)
        print(f"{period.upper()}: {json.dumps(result, allow_nan=False)}")
        print(f"RISK_FORECAST_{period.upper()}: {json.dumps(details, allow_nan=False)}")
    benchmark_metrics = {period: metrics(benchmark.loc[dates_slice], risk_free) for period, dates_slice in period_slices.items()}
    for period, result in benchmark_metrics.items():
        print(f"BENCHMARK_{equity}_{period.upper()}: {json.dumps(result, allow_nan=False)}")

    print("ROBUSTNESS (IS ONLY)")
    for label, variant, fees, hits in robustness:
        result = metrics(simulate_targets(variant, is_opens, is_closes, fees), risk_free)
        print(f"{label}: {json.dumps(result, allow_nan=False)}")
        if hits is not None:
            print(f"REGIME_FIT_LIMIT_HITS {label}: {hits}/{len(variant)}")
    target_difference = (is_targets["equity_weight"] - unconditional["equity_weight"]).abs()
    print(f"IS_CONDITIONING_TARGET_CHANGES: {int(target_difference.gt(1e-6).sum())}/{len(is_targets)} "
          "(absolute weight difference > 1e-6)")
    print(f"PARAM_COMBOS_TRIED: {1 + len(robustness)}")
    results = {"strategy": cfg["strategy"], "data_range": date_range, **evaluated, "benchmark": benchmark_metrics["full"]}
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

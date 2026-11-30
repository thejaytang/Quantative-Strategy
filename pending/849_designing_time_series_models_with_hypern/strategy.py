"""Asset-conditioned ordinal risk forecasts for a monthly ETF allocation.

Paper: Filip Staněk (2024), Designing Time-Series Models With Hypernetworks &
Adversarial Portfolios, CC BY 4.0, https://arxiv.org/abs/2407.20352
Reference: https://github.com/stanek-fi/M6_article (GPL-3.0)
Reference: https://github.com/stanek-fi/M6 (no license stated)
The references informed the design. No external code or data was copied.
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from scipy.special import softmax
from threadpoolctl import threadpool_limits
import yaml


PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted OHLC (auto_adjust=False); forward total-return Open/Close "
    "from prior close and ex-date cash distributions"
)
SESSIONS_PER_YEAR = 252
RANK_BINS = 5


# --- DATA FETCH (network) ---
def fetch_daily_table(settings):
    from datetime import UTC, datetime
    from hashlib import sha256
    import logging
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    from curl_cffi.requests import Session
    import yfinance as yf

    class YahooFinanceSession(Session):
        def request(self, method, url, **kwargs):
            if not url.startswith((
                "https://query1.finance.yahoo.com/",
                "https://query2.finance.yahoo.com/",
                "https://finance.yahoo.com/",
            )):
                raise ConnectionError("Only Yahoo Finance hosts are allowed")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    symbols = sorted(set(settings["universe"]) | {settings["risk_free"]})
    start = str(settings["dates"]["data_start"])
    end = (pd.Timestamp(settings["dates"]["end"]) + pd.Timedelta(days=1)).date().isoformat()
    key = sha256(" ".join([start, end, *symbols]).encode()).hexdigest()[:16]
    path = cache / f"yahoo_daily_{key}.csv"

    if not path.exists():
        logger = logging.getLogger("yfinance")
        previous_level = logger.level
        # The session intentionally declines Yahoo's optional outside-host cookie requests.
        logger.setLevel(logging.ERROR)
        try:
            with TemporaryDirectory(dir=cache) as library_cache, YahooFinanceSession(
                impersonate="chrome"
            ) as session:
                yf.set_tz_cache_location(library_cache)
                raw = yf.download(
                    symbols, start=start, end=end, interval="1d", group_by="ticker",
                    auto_adjust=False, repair=False, actions=True, keepna=True,
                    ignore_tz=True, threads=False, progress=False, timeout=12, session=session,
                )
        finally:
            logger.setLevel(previous_level)
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily histories")
        missing = [
            symbol for symbol in symbols if symbol not in raw.columns.get_level_values(0)
            or "Close" not in raw[symbol] or raw[symbol]["Close"].isna().all()
        ]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned incomplete histories: {missing}")
        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        # yfinance returns a table. Preserve its CSV serialization before any processing.
        with NamedTemporaryFile(dir=cache, delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode())
            temporary.write(raw.to_csv().encode())
        Path(temporary.name).replace(path)

    with path.open("rb") as cached:
        header = cached.readline().decode().strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        raw = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


# --- END DATA FETCH ---


def read_settings():
    with Path("config.yaml").open(encoding="utf-8") as source:
        settings = yaml.safe_load(source)
    symbols = settings["universe"]
    dates = settings["dates"]
    execution = settings["execution"]
    model = settings["model"]
    portfolio = settings["portfolio"]
    robustness = settings["robustness"]
    if len(set(symbols)) != len(symbols) or len(symbols) < RANK_BINS:
        raise ValueError("Use at least five distinct ETFs")
    if settings["market_calendar"] not in symbols or settings["risk_free"] in symbols:
        raise ValueError("Use a universe ETF for the calendar and a separate cash reference")
    if not dates["data_start"] < dates["start"] <= dates["is_end"] < dates["end"]:
        raise ValueError("Dates must be ordered with a distinct OOS period")
    if not isinstance(execution["lag_sessions"], int) or execution["lag_sessions"] < 1:
        raise ValueError("Fills must lag signals by at least one session")
    friction_rate(execution["cost_bps"], execution["slippage_bps"])
    friction_rate(robustness["higher_cost_bps"], robustness["higher_slippage_bps"])
    if robustness["higher_cost_bps"] + robustness["higher_slippage_bps"] <= (
        execution["cost_bps"] + execution["slippage_bps"]
    ):
        raise ValueError("The trading friction stress must exceed the official setting")
    if portfolio["covariance_sessions"] < 2 or not 1 / len(symbols) <= portfolio["max_weight"] <= 1:
        raise ValueError("Invalid covariance lookback or infeasible long-only weight cap")
    if not 0 <= portfolio["covariance_shrinkage"] <= 1 or not 0 < portfolio["rank_risk_weight"] <= 1:
        raise ValueError("Invalid covariance shrinkage or rank risk blend")
    years = [model["training_years"], *robustness["training_years"]]
    if (len(years) < 3 or len(set(years)) != len(years) or min(years) < 1
            or min(model["feature_windows"]) < 2 or model["horizon_sessions"] < 1
            or model["hidden_width"] < 1 or model["l2"] <= 0 or model["optimizer_iterations"] < 1):
        raise ValueError("Invalid training settings or repeated sensitivity values")
    return settings


def total_return_prices(raw, symbols, market_calendar):
    index = raw[market_calendar]["Close"].dropna().index
    if not index.is_unique or not index.is_monotonic_increasing:
        raise ValueError("Yahoo session dates must be sorted and unique")
    outside_calendar = raw.loc[~raw.index.isin(index)].xs("Close", axis=1, level=1)
    if outside_calendar.notna().any().any():
        raise ValueError(f"Missing {market_calendar} date with observed ETF prices")
    opens, closes = {}, {}
    for symbol in symbols:
        bars = raw[symbol].reindex(index)
        price = bars[["Open", "Close"]]
        if not np.isfinite(price.to_numpy()).all() or (price <= 0).any().any():
            raise ValueError(f"Nonpositive or missing open/close on calendar sessions for {symbol}")
        distributions = bars.reindex(columns=["Dividends", "Capital Gains"]).fillna(0).sum(axis=1)
        divisor = 1 - distributions / price["Close"].shift(1)
        divisor.iloc[0] = 1.0
        if not np.isfinite(divisor.to_numpy()).all() or (divisor <= 0).any():
            raise ValueError(f"Invalid cash distribution history for {symbol}")
        factor = (1 / divisor).cumprod()
        opens[symbol] = price["Open"] * factor
        closes[symbol] = price["Close"] * factor
    return pd.DataFrame(opens), pd.DataFrame(closes)


def feature_array(closes, windows):
    log_prices = np.log(closes)
    daily = log_prices.diff()
    features = []
    for window in windows:
        momentum = log_prices.diff(window).to_numpy()
        volatility = daily.rolling(window).std() * np.sqrt(SESSIONS_PER_YEAR)
        relative_volatility = volatility.div(volatility.median(axis=1), axis=0)
        features.extend((momentum, volatility.to_numpy(), relative_volatility.to_numpy()))
    return np.stack(features, axis=-1)


def training_examples(index, opens, features, lag, horizon):
    weeks = index.to_period("W-FRI")
    origins = np.flatnonzero(weeks[:-1] != weeks[1:])
    origins = origins[(origins + lag + horizon < len(index))
                      & np.isfinite(features[origins]).all(axis=(1, 2))]
    starts = origins + lag
    matured = starts + horizon
    forward = opens[matured] / opens[starts] - 1
    ranks = pd.DataFrame(forward).rank(axis=1, method="average").to_numpy()
    classes = ((ranks - 0.5) * RANK_BINS / opens.shape[1]).astype(int)
    cumulative = classes[..., None] <= np.arange(RANK_BINS - 1)
    return origins, matured, cumulative


def ranked_loss(logits, observed_cdf):
    probabilities = softmax(logits, axis=1)
    error = probabilities.cumsum(axis=1)[:, :-1] - observed_cdf
    loss = np.square(error).mean()
    probability_gradient = np.zeros_like(probabilities)
    probability_gradient[:, :-1] = (2 / error.size) * error[:, ::-1].cumsum(axis=1)[:, ::-1]
    logits_gradient = probabilities * (
        probability_gradient - (probabilities * probability_gradient).sum(axis=1, keepdims=True)
    )
    return loss, logits_gradient


def fit_rank_model(training_features, observed_cdf, settings):
    """Fit a shared feature layer and an asset-conditioned final layer in two stages."""
    weeks, n_assets, n_features = training_features.shape
    width = settings["hidden_width"]
    penalty = settings["l2"]
    features = training_features.reshape(-1, n_features)
    center = features.mean(axis=0)
    scale = np.maximum(features.std(axis=0), 1e-8)
    design = np.column_stack(((features - center) / scale, np.ones(len(features))))
    cdf = observed_cdf.reshape(-1, RANK_BINS - 1)
    hidden_size = design.shape[1] * width
    output_size = (width + 1) * RANK_BINS
    base_size = hidden_size + output_size

    def weights(parameters):
        hidden_weights = parameters[:hidden_size].reshape(-1, width)
        shared_output = parameters[hidden_size:base_size].reshape(-1, RANK_BINS)
        return hidden_weights, shared_output

    def objective(parameters, localize):
        hidden_weights, shared_output = weights(parameters)
        hidden = np.tanh(design @ hidden_weights)
        output_features = np.column_stack((hidden, np.ones(len(hidden))))
        logits = output_features @ shared_output
        if localize:
            meta = parameters[base_size:base_size + output_size].reshape(-1, RANK_BINS)
            embedding = np.tile(parameters[-n_assets:], weeks)
            offsets = output_features @ meta
            logits += embedding[:, None] * offsets

        loss, gradient = ranked_loss(logits, cdf)
        hidden_gradient = gradient @ shared_output[:-1].T
        output_gradient = output_features.T @ gradient
        if localize:
            hidden_gradient += (gradient @ meta[:-1].T) * embedding[:, None]
        hidden_gradient *= 1 - np.square(hidden)
        pieces = [(design.T @ hidden_gradient).ravel(), output_gradient.ravel()]
        if localize:
            pieces.append((output_features.T @ (gradient * embedding[:, None])).ravel())
            pieces.append((gradient * offsets).sum(axis=1).reshape(weeks, n_assets).sum(axis=0))
        return (loss + 0.5 * penalty * (parameters @ parameters),
                np.concatenate(pieces) + penalty * parameters)

    rng = np.random.default_rng(settings["seed"])
    initial = rng.normal(scale=0.15, size=base_size)
    options = {"maxiter": settings["optimizer_iterations"], "ftol": 1e-8}
    pooled = minimize(objective, initial, args=(False,), method="L-BFGS-B", jac=True, options=options)
    initial = np.concatenate((pooled.x, rng.normal(scale=0.15, size=output_size), np.zeros(n_assets)))
    fitted = minimize(objective, initial, args=(True,), method="L-BFGS-B", jac=True, options=options)
    for fit in (pooled, fitted):
        if fit.status not in (0, 1) or not np.isfinite(fit.fun) or not np.isfinite(fit.x).all():
            raise RuntimeError(f"Rank model fitting failed: {fit.message}")
    hidden_weights, shared_output = weights(fitted.x)
    meta = fitted.x[base_size:base_size + output_size].reshape(-1, RANK_BINS)
    embedding = fitted.x[-n_assets:]

    def predict(next_features):
        design_next = np.column_stack(((next_features - center) / scale, np.ones(n_assets)))
        hidden = np.tanh(design_next @ hidden_weights)
        output_features = np.column_stack((hidden, np.ones(n_assets)))
        return softmax(output_features @ shared_output + embedding[:, None] * (output_features @ meta), axis=1)

    return predict


def minimum_variance(returns, risk_scale, settings):
    covariance = np.cov(returns, rowvar=False)
    shrinkage = settings["covariance_shrinkage"]
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(covariance.diagonal())
    covariance *= np.outer(risk_scale, risk_scale)
    covariance /= np.diag(covariance).mean()
    initial = np.full(len(risk_scale), 1 / len(risk_scale))

    def objective(weights):
        marginal = covariance @ weights
        return 0.5 * (weights @ marginal), marginal

    cap = settings["max_weight"]
    result = minimize(
        objective, initial, jac=True, method="SLSQP", bounds=[(0, cap)] * len(initial),
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-11},
    )
    if not result.success or not np.isfinite(result.x).all() or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f"Allocation fit failed: {result.message}")
    weights = np.clip(result.x, 0, cap)
    return weights / weights.sum()


def rebalance_dates(index, settings, end):
    lag = settings["execution"]["lag_sessions"]
    months = index.to_period("M")
    signals = np.flatnonzero(months[:-1] != months[1:])
    fills = signals + lag
    start = pd.Timestamp(settings["dates"]["start"])
    valid = (fills >= index.searchsorted(start)) & (fills < index.searchsorted(end, side="right"))
    return zip(signals[valid], fills[valid], strict=True)


def portfolio_targets(index, features, returns, examples, settings, end, years, rank_blend):
    origins, matured, observed_cdf = examples
    last_is = index.searchsorted(pd.Timestamp(settings["dates"]["is_end"]), side="right") - 1
    covariance_sessions = settings["portfolio"]["covariance_sessions"]
    squared_ranks = np.square(np.arange(RANK_BINS) - (RANK_BINS - 1) / 2)
    targets = {}
    fitted_at = None
    for signal, fill in rebalance_dates(index, settings, end):
        if fill - signal != settings["execution"]["lag_sessions"] or not index[signal] < index[fill]:
            raise RuntimeError("Rebalance occurred before the configured lag")
        risk_scale = np.ones(features.shape[1])
        if rank_blend:
            if not np.isfinite(features[signal]).all():
                raise ValueError("Insufficient feature history before signal")
            cutoff = min(signal, last_is)
            if cutoff != fitted_at:
                earliest = index.searchsorted(index[cutoff] - pd.DateOffset(years=years))
                eligible = (origins >= earliest) & (matured <= cutoff)
                if eligible.sum() < 40:
                    raise ValueError("At least 40 matured weekly samples are required before each fit")
                predict = fit_rank_model(features[origins[eligible]], observed_cdf[eligible], settings["model"])
                fitted_at = cutoff
            ordinal_risk = predict(features[signal]) @ squared_ranks / squared_ranks.mean()
            risk_scale = np.sqrt(1 - rank_blend + rank_blend * ordinal_risk)

        trailing = returns[signal - covariance_sessions + 1:signal + 1]
        if len(trailing) != covariance_sessions or not np.isfinite(trailing).all():
            raise ValueError("Insufficient trailing covariance data before signal")
        targets[fill] = minimum_variance(trailing, risk_scale, settings["portfolio"])
    return targets


def friction_rate(cost_bps, slippage_bps):
    if min(cost_bps, slippage_bps) < 0 or cost_bps + slippage_bps >= 10_000:
        raise ValueError("Trading cost and slippage must be nonnegative and total under 10,000 bps")
    return (cost_bps + slippage_bps) / 10_000


def simulate(opens, closes, targets, first, last, friction):
    units = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for row in range(first, last + 1):
        traded = trade_count = 0
        if row in targets:
            open_values = units * opens[row]
            open_value = cash + open_values.sum()
            target = targets[row]
            current_weights = open_values / open_value

            # Find the fraction of open value available after friction on both sides.
            def funding_gap(investable_fraction):
                turnover = np.abs(investable_fraction * target - current_weights).sum()
                return investable_fraction + friction * turnover - 1

            investable_fraction = brentq(funding_gap, 0, 1, xtol=1e-14) if friction else 1
            desired = open_value * investable_fraction * target
            changes = np.abs(desired - open_values)
            cash = open_value - desired.sum() - friction * changes.sum()
            if cash < -1e-12 * open_value:
                raise RuntimeError("Open rebalance exceeds available cash")
            cash = max(cash, 0.0)
            units = desired / opens[row]
            traded = changes.sum() / open_value
            trade_count = int(np.count_nonzero(changes > open_value * 1e-10))
        close_value = cash + units @ closes[row]
        daily_results.append((close_value / previous_value - 1, traded, trade_count))
        previous_value = close_value
    return pd.DataFrame(daily_results, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, cash_returns):
    daily = daily_results["return"].to_numpy()
    if len(daily) < 2 or not np.isfinite(cash_returns).all():
        raise ValueError("Each evaluation period requires at least two sessions and valid BIL returns")
    growth = np.r_[1.0, np.cumprod(1 + daily)]
    excess = daily - cash_returns
    volatility = daily.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    annual_scale = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1),
        "ann_vol": float(volatility * annual_scale),
        "sharpe": float(daily.mean() * annual_scale / volatility) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() * annual_scale / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run(settings, raw, fetched_at):
    symbols = settings["universe"]
    cash_symbol = settings["risk_free"]
    dates = settings["dates"]
    execution = settings["execution"]
    model = settings["model"]
    robustness = settings["robustness"]
    opens, closes = total_return_prices(raw, [*symbols, cash_symbol], settings["market_calendar"])
    index = closes.index
    start, is_end, end = (pd.Timestamp(dates[key]) for key in ("start", "is_end", "end"))
    first = index.searchsorted(start)
    last = index.searchsorted(end, side="right") - 1
    last_is = index.searchsorted(is_end, side="right") - 1
    if not 0 < first < last_is < last or index[last] < end - pd.Timedelta(days=4):
        raise ValueError("Downloaded prices do not cover the requested evaluation dates")
    cash_returns = closes[cash_symbol].pct_change().to_numpy()
    open_values = opens[symbols].to_numpy()
    close_values = closes[symbols].to_numpy()
    features = feature_array(closes[symbols], model["feature_windows"])
    asset_returns = closes[symbols].pct_change().to_numpy()
    examples = training_examples(index, open_values, features, execution["lag_sessions"], model["horizon_sessions"])
    friction = friction_rate(execution["cost_bps"], execution["slippage_bps"])
    stressed_friction = friction_rate(robustness["higher_cost_bps"], robustness["higher_slippage_bps"])
    years = model["training_years"]
    blend = settings["portfolio"]["rank_risk_weight"]

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat(timespec='seconds')}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS ONLY)")
    with threadpool_limits(limits=1, user_api="blas"):
        is_targets = portfolio_targets(index, features, asset_returns, examples, settings, is_end, years, blend)
        for nearby in robustness["training_years"]:
            targets = portfolio_targets(index, features, asset_returns, examples, settings, is_end, nearby, blend)
            daily_results = simulate(open_values, close_values, targets, first, last_is, friction)
            print(f"training_years_{nearby}: {json.dumps(metrics(daily_results, cash_returns[first:last_is + 1]), allow_nan=False)}")
        covariance_targets = portfolio_targets(index, features, asset_returns, examples, settings, is_end, years, 0)
        for name, targets, rate in (
            ("default", is_targets, friction),
            ("higher_cost_and_slippage", is_targets, stressed_friction),
            ("covariance_without_rank_risk", covariance_targets, friction),
        ):
            daily_results = simulate(open_values, close_values, targets, first, last_is, rate)
            print(f"{name}: {json.dumps(metrics(daily_results, cash_returns[first:last_is + 1]), allow_nan=False)}")
        official = portfolio_targets(index, features, asset_returns, examples, settings, end, years, blend)

    if set(is_targets) != {day for day in official if day <= last_is} or any(
        not np.array_equal(weights, official[day]) for day, weights in is_targets.items()
    ):
        raise RuntimeError("Official and IS-only targets disagree before the split")

    daily_results = simulate(open_values, close_values, official, first, last, friction)
    equal = np.full(len(symbols), 1 / len(symbols))
    benchmark_targets = {day: equal for day in official}
    benchmark_results = simulate(open_values, close_values, benchmark_targets, first, last, friction)
    output = {"strategy": settings["strategy"], "data_range": {
        "start": index[first].date().isoformat(), "end": index[last].date().isoformat(),
    }}
    benchmark = {}
    for name, begin, finish in (("is", first, last_is), ("oos", last_is + 1, last), ("full", first, last)):
        selected = slice(begin - first, finish - first + 1)
        reference = cash_returns[begin:finish + 1]
        output[name] = metrics(daily_results.iloc[selected], reference)
        benchmark[name] = metrics(benchmark_results.iloc[selected], reference)
        print(f"{name.upper()}: {json.dumps(output[name], allow_nan=False)}")
        print(f"BENCHMARK_{name.upper()}: {json.dumps(benchmark[name], allow_nan=False)}")
    if not output["is"]["n_trades"] or not output["oos"]["n_trades"]:
        raise RuntimeError("The official strategy requires simulated fills in both periods")
    output["benchmark"] = {"name": "Monthly equal-weight, same ETFs", **benchmark["full"], **benchmark}
    print(f"PARAM_COMBOS_TRIED: {3 + len(robustness['training_years'])}")
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    config = read_settings()
    daily_table, timestamp = fetch_daily_table(config)
    run(config, daily_table, timestamp)

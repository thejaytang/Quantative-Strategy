"""Decision-focused PCA covariance estimation for a monthly ETF portfolio.

C265: https://arxiv.org/abs/2508.10776
Method and experiments: https://arxiv.org/html/2508.10776v1
Implementation references (ideas only):
RIEnet (MIT): https://github.com/bongiornoc/RIEnet
https://raw.githubusercontent.com/bongiornoc/RIEnet/main/rienet/trainable_layers.py
https://raw.githubusercontent.com/bongiornoc/RIEnet/main/rienet/losses.py
https://pypi.org/project/rienet/
PyPortfolioOpt (MIT): https://github.com/PyPortfolio/PyPortfolioOpt
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py
https://pypi.org/project/pyportfolioopt/
QuantConnect LEAN (Apache-2.0):
https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py
Additional examples consulted:
https://github.com/bongiornoc/CrossRIEnet
https://github.com/jeandelhaye/rmt-covariance-cleaning
https://github.com/k-dickinson/optimized-portfolio-pca
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
from scipy.special import expit
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
YEAR = 252
REQUIRED_FIELDS = ["Open", "Close", "Dividends", "Stock Splits"]
FIELDS = REQUIRED_FIELDS + ["Capital Gains"]
ADJUSTMENT = (
    "yfinance auto_adjust=False split-normalized OHLC; total return with "
    "ex-date distributions applied to the previous close"
)


@dataclass(frozen=True)
class Model:
    fast_sessions: int
    slow_sessions: int
    components: int
    max_weight: float
    min_training_months: int
    state_clip: float
    coefficient_bound: float
    penalty: float
    learn: bool


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    reinvestment: np.ndarray
    close_returns: np.ndarray
    open_returns: np.ndarray
    cash_reference: pd.Series
    cash_reference_intraday: pd.Series


@dataclass(frozen=True)
class Forecast:
    fill: int
    signal: int
    slow: np.ndarray
    fast: np.ndarray
    state: float


def load_prices(tickers, start, end):
    CACHE.mkdir(exist_ok=True)
    end_exclusive = end + pd.Timedelta(days=1)
    request = [tickers, start.date().isoformat(), end_exclusive.date().isoformat(),
               ADJUSTMENT, FIELDS, yf.__version__]
    key = sha256(json.dumps(request).encode()).hexdigest()[:16]
    cache_file = CACHE / f"yahoo_daily_{key}.csv.gz"
    cached = cache_file.is_file()
    if cached:
        with gzip.open(cache_file, "rt", encoding="utf-8") as source:
            fetched_at = json.loads(source.readline())["fetched_at"]
            bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
                               float_precision="round_trip")
    else:
        with TemporaryDirectory(dir=CACHE, prefix="yfinance_") as request_dir:
            yf.set_tz_cache_location(request_dir)
            bars = yf.download(
                tickers, start=request[1], end=request[2], interval="1d",
                auto_adjust=False, actions=True, repair=False, ignore_tz=True,
                threads=8, timeout=12, multi_level_index=True, progress=False,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    required = pd.MultiIndex.from_product([REQUIRED_FIELDS, tickers])
    if bars is None or bars.empty or not required.isin(bars.columns).all():
        raise RuntimeError("Yahoo Finance did not supply the required bars and action series.")
    bars = bars.reindex(columns=pd.MultiIndex.from_product([FIELDS, tickers])).sort_index()
    # The provider omits this column for funds with zero reported capital gains.
    bars["Capital Gains"] = bars["Capital Gains"].fillna(0.0)
    dates = bars.index
    if (not isinstance(dates, pd.DatetimeIndex) or dates.has_duplicates or dates.hasnans
            or not start <= dates[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise RuntimeError("Yahoo Finance dates do not cover the requested range.")
    for field in FIELDS:
        values = bars[field].to_numpy()
        invalid = ~np.isfinite(values) | (values < 0.0)
        if field in ("Open", "Close"):
            invalid |= values == 0.0
        if invalid.any():
            row, col = np.argwhere(invalid)[0]
            raise RuntimeError(f"Invalid {field} for {tickers[col]} on {dates[row].date()}.")
    if datetime.fromisoformat(fetched_at).utcoffset() is None:
        raise RuntimeError("The download timestamp needs a time zone.")

    if not cached:
        with NamedTemporaryFile(dir=CACHE, delete=False) as target:
            temporary_path = Path(target.name)
        try:
            with gzip.open(temporary_path, "wt", encoding="utf-8") as target:
                target.write(json.dumps({"fetched_at": fetched_at}) + "\n")
                bars.to_csv(target, index_label="Date")
            temporary_path.replace(cache_file)
        finally:
            temporary_path.unlink(missing_ok=True)
    return bars, fetched_at


def prepare_market(bars, assets, risk_free):
    opens = bars["Open"]
    closes = bars["Close"]
    distributions = bars["Dividends"] + bars["Capital Gains"]
    previous = closes.shift(1)
    ex_base = previous - distributions
    if (ex_base.iloc[1:] <= 0.0).any().any():
        raise RuntimeError("A distribution consumes its previous closing price.")
    opening_gap = opens / ex_base
    splits = bars["Stock Splits"]
    log_split = np.log(splits.where(splits > 0.0))
    large_split = log_split.abs() >= np.log(1.25)
    suspicious = large_split & (np.log(opening_gap).abs() > log_split.abs() / 2)
    if suspicious.any().any():
        row, col = np.argwhere(suspicious.to_numpy())[0]
        raise RuntimeError(f"Possible unadjusted split for {opens.columns[col]} on "
                           f"{opens.index[row].date()}.")
    intraday = closes / opens
    cc_returns = closes / ex_base - 1.0
    oo_returns = intraday.shift(1) * opening_gap - 1.0
    return Market(
        bars.index, opens[assets].to_numpy(), closes[assets].to_numpy(),
        (previous / ex_base)[assets].to_numpy(), cc_returns[assets].to_numpy(),
        oo_returns[assets].to_numpy(), cc_returns[risk_free], intraday[risk_free] - 1.0,
    )


def pca_covariance(returns, components):
    sample = np.cov(returns, rowvar=False, ddof=1)
    eigenvalues, eigenvectors = np.linalg.eigh(sample)
    basis = eigenvectors[:, -components:]
    factors = (basis * np.maximum(eigenvalues[-components:], 0.0)) @ basis.T
    floor = np.trace(sample) / len(sample) * 1e-6
    if not np.isfinite(floor) or floor <= 0.0:
        raise RuntimeError("PCA window has invalid variance.")
    residual = np.maximum(np.diag(sample - factors), floor)
    return factors + np.diag(residual)


def forecast_at(returns, fill, signal_index, model):
    slow = pca_covariance(returns[signal_index + 1 - model.slow_sessions:signal_index + 1],
                          model.components)
    fast = pca_covariance(returns[signal_index + 1 - model.fast_sessions:signal_index + 1],
                          model.components)
    state = float(np.clip(np.log(np.trace(fast) / np.trace(slow)),
                          -model.state_clip, model.state_clip))
    return Forecast(fill, signal_index, slow, fast, state)


def mixed_covariance(forecast, coefficients):
    fast_weight = expit(coefficients[0] + coefficients[1] * forecast.state)
    shrinkage = expit(coefficients[2])
    difference = forecast.fast - forecast.slow
    mixed = forecast.slow + fast_weight * difference
    diagonal = np.diag(np.diag(mixed))
    covariance = (1.0 - shrinkage) * mixed + shrinkage * diagonal
    mix_change = ((1.0 - shrinkage) * difference
                  + shrinkage * np.diag(np.diag(difference)))
    mix_change *= fast_weight * (1.0 - fast_weight)
    shrink_change = shrinkage * (1.0 - shrinkage) * (diagonal - mixed)
    return covariance, np.stack((mix_change, forecast.state * mix_change, shrink_change))


def minimum_variance(covariance, cap):
    count = len(covariance)
    ones = np.ones(count)
    if cap * count <= 1.0 + 1e-12:
        return ones / count
    scaled = covariance / (np.trace(covariance) / count)
    solved = minimize(
        lambda weights: float(weights @ scaled @ weights), ones / count,
        jac=lambda weights: 2 * (scaled @ weights), method="SLSQP",
        bounds=[(0.0, cap)] * count,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: ones},
        options={"ftol": 1e-13, "maxiter": 120},
    )
    weights = np.clip(solved.x, 0.0, cap)
    if not solved.success or not np.isfinite(weights).all() or abs(weights.sum() - 1.0) > 1e-9:
        raise RuntimeError(f"GMVP solve failed: {solved.message}")
    return weights


def decision_loss(coefficients, training, cap, penalty, scale):
    value = 0.0
    gradient = np.zeros_like(coefficients)
    for forecast, realized in training:
        covariance, changes = mixed_covariance(forecast, coefficients)
        weights = minimum_variance(covariance, cap)
        risk = realized @ weights
        value += weights @ risk
        free = (weights > 1e-7) & (weights < cap - 1e-7)
        if free.sum() > 1:
            # From the KKT equations, bound weights are fixed and free changes sum to zero.
            free_covariance = covariance[np.ix_(free, free)]
            inverse_risk, inverse_ones = np.linalg.solve(
                free_covariance, np.column_stack((2 * risk[free], np.ones(free.sum())))
            ).T
            adjoint = inverse_risk - inverse_ones * (inverse_risk.sum() / inverse_ones.sum())
            gradient -= (changes @ weights)[:, free] @ adjoint
    return (value / scale + 0.5 * penalty * (coefficients @ coefficients),
            gradient / scale + penalty * coefficients)


def fit_model(training, model):
    if len(training) < model.min_training_months:
        raise RuntimeError("Insufficient completed holding periods before fitting.")
    size = len(training[0][1])
    equal = np.full(size, 1.0 / size)
    scale = sum(equal @ realized @ equal for _, realized in training)
    if not np.isfinite(scale) or scale <= 0.0:
        raise RuntimeError("Training covariances have invalid aggregate variance.")
    fitted = minimize(
        decision_loss, np.zeros(3), method="L-BFGS-B", jac=True,
        args=(training, model.max_weight, model.penalty, scale),
        bounds=[(-model.coefficient_bound, model.coefficient_bound)] * 3,
        options={"maxiter": 48, "ftol": 1e-10, "gtol": 1e-6},
    )
    if not fitted.success or not np.isfinite(fitted.x).all():
        raise RuntimeError(f"Covariance calibration failed: {fitted.message}")
    return fitted.x


def make_targets(market, start, is_end, lag, model):
    dates = market.dates
    is_last = dates.searchsorted(is_end, side="right") - 1
    first_of_month = np.flatnonzero(~dates.to_period("M").duplicated())
    forecasts = [forecast_at(market.close_returns, fill, fill - lag, model)
                 for fill in first_of_month if fill - lag >= model.slow_sessions]
    labels = []
    if model.learn:
        for current, following in zip(forecasts, forecasts[1:]):
            if following.fill > is_last:
                break
            # Open-to-open returns are indexed by their ending session.
            realized = np.cov(market.open_returns[current.fill + 1:following.fill + 1],
                              rowvar=False, ddof=1)
            labels.append((following.fill, current, realized))

    targets = {}
    calibration_dates = []
    fit_key = None
    for forecast in forecasts:
        fill_date = dates[forecast.fill]
        if fill_date < start:
            continue
        if forecast.fill - forecast.signal != lag or forecast.signal >= forecast.fill:
            raise RuntimeError("Signal and opening fill dates are out of order.")
        if model.learn:
            key = fill_date.year if forecast.fill <= is_last else "oos"
            if key != fit_key:
                cutoff = min(forecast.signal, is_last)
                known = [(end, past, realized) for end, past, realized in labels if end <= cutoff]
                coefficients = fit_model([(past, realized) for _, past, realized in known], model)
                calibration_dates.append((fill_date, dates[known[-1][0]]))
                fit_key = key
            covariance, _ = mixed_covariance(forecast, coefficients)
        else:
            covariance = forecast.slow
        targets[forecast.fill] = minimum_variance(covariance, model.max_weight)
    return targets, calibration_dates


def execute_rebalance(open_positions, cash, target, friction):
    capital = open_positions.sum() + cash
    before = open_positions / capital
    investable = brentq(
        lambda fraction: fraction + friction * np.abs(fraction * target - before).sum() - 1.0,
        0.0, 1.0, xtol=1e-14,
    )
    changes = capital * investable * target - open_positions
    changes[np.abs(changes) <= capital * 1e-10] = 0.0
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sells.sum() * (1.0 - friction)
    buy_cost = buys.sum() * (1.0 + friction)
    if buy_cost > available:
        buys *= available / buy_cost
        buy_cost = buys.sum() * (1.0 + friction)
    if buy_cost - available > capital * 1e-12:
        raise RuntimeError("Opening rebalance exceeds available cash.")
    cash_after = max(0.0, available - buy_cost)
    traded = sells + buys
    return open_positions - sells + buys, cash_after, traded.sum() / capital, np.count_nonzero(traded)


def simulate(market, targets, start, friction):
    start_index = market.dates.searchsorted(start)
    if start_index not in targets:
        raise RuntimeError("Backtest start must be a scheduled fill with sufficient history.")
    units = np.zeros(market.opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(start_index, len(market.dates)):
        units *= market.reinvestment[day]
        if day in targets:
            opening = market.opens[day]
            open_positions, cash, turnover, fills = execute_rebalance(
                units * opening, cash, targets[day], friction,
            )
            units = open_positions / opening
        else:
            turnover, fills = 0.0, 0
        close_value = units @ market.closes[day] + cash
        rows.append((close_value / previous_value - 1.0, turnover, fills))
        previous_value = close_value
    return pd.DataFrame(rows, index=market.dates[start_index:],
                        columns=["return", "turnover", "fills"])


def metrics(daily, reference):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    deviation = returns.std(ddof=1)
    excess_deviation = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (YEAR / len(returns)) - 1.0),
        "ann_vol": float(deviation * np.sqrt(YEAR)),
        "sharpe": float(returns.mean() / deviation * np.sqrt(YEAR)),
        "sharpe_excess": float(excess.mean() / excess_deviation * np.sqrt(YEAR)),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * YEAR),
        "n_trades": int(daily["fills"].sum()),
    }


def period_metrics(daily, reference, is_end):
    return {"is": metrics(daily.loc[:is_end], reference),
            "oos": metrics(daily.loc[daily.index > is_end], reference),
            "full": metrics(daily, reference)}


def bps_rate(cost, slippage):
    rate = (cost + slippage) / 10_000
    if not (0.0 <= cost and 0.0 <= slippage and rate < 1.0):
        raise ValueError("Cost and slippage must be nonnegative and total less than 10000 bps.")
    return rate


def show(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}", flush=True)


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    data_start, start, is_end, end = (pd.Timestamp(config["dates"][name]) for name in
                                     ("data_start", "backtest_start", "is_end", "end"))
    if not data_start < start < is_end < end:
        raise ValueError("Dates must have a warm-up, an IS period and an OOS period.")
    assets = config["universe"]["assets"]
    risk_free = config["universe"]["risk_free"]
    symbols = [*assets, risk_free]
    if len(assets) < 2 or len(set(symbols)) != len(symbols):
        raise ValueError("Provide at least two distinct assets and a separate cash reference.")
    lag = config["execution"]["lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution requires a positive whole-session lag.")
    cost = config["execution"]["cost_bps"]
    slippage = config["execution"]["slippage_bps"]
    friction = bps_rate(cost, slippage)
    model = Model(**config["model"])
    sensitivity = config["robustness"]
    variants = [(f"components_{value}", replace(model, components=value))
                for value in sensitivity["components"]]
    variants += [(f"slow_sessions_{value}", replace(model, slow_sessions=value))
                 for value in sensitivity["slow_sessions"]]
    if sensitivity["slow_pca_only"]:
        variants.append(("slow_pca_without_learning", replace(model, learn=False)))
    for choice in [model, *(choice for _, choice in variants)]:
        if not (2 <= choice.fast_sessions < choice.slow_sessions
                and 1 <= choice.components < min(len(assets), choice.fast_sessions)
                and 1 / len(assets) <= choice.max_weight <= 1
                and choice.min_training_months >= 1 and choice.state_clip > 0
                and choice.penalty > 0 and choice.coefficient_bound > 0):
            raise ValueError(f"Invalid model parameters: {choice}")

    bars, fetched_at = load_prices(symbols, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {ADJUSTMENT}", flush=True)

    is_market = prepare_market(bars.loc[:is_end], assets, risk_free)
    is_reference = is_market.cash_reference.copy()
    first_session = is_market.dates[is_market.dates.searchsorted(start)]
    is_reference.loc[first_session] = is_market.cash_reference_intraday.loc[first_session]
    prefix_targets, prefix_calibrations = make_targets(is_market, start, is_end, lag, model)
    print("ROBUSTNESS (IS only)", flush=True)
    trial_count = 0
    for name, choice in variants:
        targets, _ = make_targets(is_market, start, is_end, lag, choice)
        daily = simulate(is_market, targets, start, friction)
        trial_count += 1
        show(name, metrics(daily, is_reference))
    multiplier = sensitivity["friction_multiplier"]
    stress = bps_rate(multiplier * cost, multiplier * slippage)
    daily = simulate(is_market, prefix_targets, start, stress)
    trial_count += 1
    show(f"friction_{multiplier:g}x", metrics(daily, is_reference))

    market = prepare_market(bars, assets, risk_free)
    targets, calibrations = make_targets(market, start, is_end, lag, model)
    full_prefix = {fill: weights for fill, weights in targets.items()
                   if market.dates[fill] <= is_end}
    if (full_prefix.keys() != prefix_targets.keys()
            or any(not np.allclose(weights, prefix_targets[fill], rtol=0.0, atol=1e-11)
                   for fill, weights in full_prefix.items())
            or prefix_calibrations != [pair for pair in calibrations if pair[0] <= is_end]):
        raise RuntimeError("The full run changed allocations before the IS cutoff.")
    oos_calibrations = [(fill, label) for fill, label in calibrations if fill > is_end]
    if model.learn and (len(oos_calibrations) != 1 or oos_calibrations[0][1] > is_end):
        raise RuntimeError("OOS fitting used an invalid training cutoff.")
    last_label = oos_calibrations[0][1].date().isoformat() if oos_calibrations else None
    show("LOOKAHEAD_CHECK", {
        "signal_to_fill_sessions": lag, "signal_data": "close and ex-date actions",
        "size_price": "fill-session open", "IS_prefix_matches": True,
        "last_training_label_before_oos": last_label, "oos_coefficients_frozen": model.learn,
    })

    reference = market.cash_reference.copy()
    reference.loc[first_session] = market.cash_reference_intraday.loc[first_session]
    daily_results = simulate(market, targets, start, friction)
    trial_count += 1
    equal_weights = np.full(len(assets), 1.0 / len(assets))
    baseline = simulate(market, dict.fromkeys(targets, equal_weights), start, friction)
    results = period_metrics(daily_results, reference, is_end)
    benchmark = period_metrics(baseline, reference, is_end)
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The official path requires fills in both periods.")
    for period in ("is", "oos", "full"):
        show(period.upper(), results[period])
        show(f"BENCHMARK {period.upper()} (monthly equal weight)", benchmark[period])

    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测")
    show("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {
            "warmup_start": market.dates[0].date().isoformat(),
            "start": daily_results.index[0].date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
        **results,
        "benchmark": {"name": "monthly_equal_weight", **benchmark["full"], **benchmark},
    })


if __name__ == "__main__":
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api="blas"):
        main()
    signal.alarm(0)

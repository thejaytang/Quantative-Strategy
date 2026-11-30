"""Rolling mixing-law ambiguity and cumulative-prospect allocation.

Paper: https://arxiv.org/abs/2607.18813
Full text and TeX inventory: https://arxiv.org/html/2607.18813v1
https://arxiv.org/src/2607.18813v1
Related implementations, consulted for methods; code implemented independently:
https://github.com/cvxgrp/cptopt
https://web.stanford.edu/~boyd/papers/cpt_opt.html
https://github.com/krisskul/mvem
https://pypi.org/project/mvem/
https://mvem.readthedocs.io/en/latest/index.html
https://github.com/INFORMSJoC/2023.0243
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook
"""

import gzip
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.linalg import solve_triangular
from scipy.optimize import brentq, minimize_scalar, nnls
from scipy.special import logsumexp, ndtri
from scipy.stats import qmc
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
FAMILIES = {
    "inverse_gamma": (2.05, 40.0, 4.0),
    "gamma": (0.35, 50.0, 3.0),
    "lognormal": (0.08, 1.8, 0.6),
}


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    download_end = end + pd.Timedelta(days=1)
    key = hashlib.sha256(f"ohlc-actions-v1|{tickers}|{start}|{end}".encode()).hexdigest()[:16]
    path = cache_dir / f"yahoo-{key}.csv.gz"
    if path.exists():
        with gzip.open(path, "rt") as source:
            fetched_at = source.readline().strip()
            prices = pd.read_csv(source, index_col=0, header=[0, 1], parse_dates=True)
        validate_prices(prices, tickers, start, end)
        return prices, fetched_at

    with TemporaryDirectory(dir=cache_dir) as download_cache:
        yf.set_tz_cache_location(download_cache)
        prices = yf.download(
            tickers, start=start.date().isoformat(), end=download_end.date().isoformat(),
            auto_adjust=False, actions=True, progress=False, threads=4, timeout=12,
        )
        validate_prices(prices, tickers, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=cache_dir, delete=False) as part:
        temporary_path = Path(part.name)
    try:
        with gzip.open(temporary_path, "wt") as destination:
            destination.write(fetched_at + "\n")
            prices.to_csv(destination)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def validate_prices(prices, tickers, start, end):
    if prices.empty or prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise ValueError("Yahoo history is empty or its dates are out of sequence")
    if prices.index[0] != start or prices.index[-1] != end:
        raise ValueError(f"Incomplete Yahoo dates: {prices.index[0]} through {prices.index[-1]}")
    for field in ("Open", "Close", "Adj Close", "Dividends", "Stock Splits"):
        values = prices[field].reindex(columns=tickers).to_numpy()
        if not np.isfinite(values).all():
            raise ValueError(f"Incomplete Yahoo {field} history")
        if field in ("Open", "Close", "Adj Close") and (values <= 0).any():
            raise ValueError(f"Nonpositive Yahoo {field} history")


def price_inputs(prices, tickers):
    opens = prices["Open"][tickers]
    closes = prices["Close"][tickers]
    distributions = prices["Dividends"][tickers].copy()
    if "Capital Gains" in prices.columns.get_level_values(0):
        distributions += prices["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    previous_close = closes.shift(1)
    after_distribution = previous_close - distributions
    if (distributions < 0).any().any() or (after_distribution.iloc[1:] <= 0).any().any():
        raise ValueError("Invalid Yahoo ETF distributions")
    distribution_units = (previous_close / after_distribution).fillna(1.0)
    total_returns = closes / after_distribution - 1.0

    # Adj Close is an independent provider reconciliation input only.
    provider_returns = prices["Adj Close"][tickers].pct_change(fill_method=None)
    errors = (total_returns - provider_returns).abs().iloc[1:]
    return opens, closes, distribution_units, total_returns, errors


def daily_rate(annual_rate):
    return np.expm1(np.log1p(annual_rate) / SESSIONS_PER_YEAR)


@dataclass(frozen=True)
class Mixture:
    location: np.ndarray
    skew: np.ndarray
    covariance: np.ndarray
    log_shape: float


class MixingGrid:
    def __init__(self, settings):
        self.log_points = np.linspace(np.log(settings["mixing_grid_min"]),
                                      np.log(settings["mixing_grid_max"]),
                                      settings["mixing_grid_size"])
        self.points = np.exp(self.log_points)
        self.reciprocals = 1.0 / self.points
        self.log_integration_weights = np.zeros_like(self.points)
        self.log_integration_weights[[0, -1]] = np.log(0.5)
        self.iterations = settings["em_max_iterations"]
        self.tolerance = settings["em_score_tolerance"]
        self.fits = 0
        self.fit_caps = 0

    def log_masses(self, family, log_shape):
        shape = np.exp(log_shape)
        # Densities in log(Z) with continuous E[Z] set to one.
        if family == "inverse_gamma":
            log_density = -shape * self.log_points - (shape - 1.0) * self.reciprocals
        elif family == "gamma":
            log_density = shape * (self.log_points - self.points)
        else:
            log_density = -0.5 * ((self.log_points + 0.5 * shape**2) / shape)**2
        log_weights = log_density + self.log_integration_weights
        centered = log_weights - log_weights.max()
        return centered - np.log(np.exp(centered).sum())

    def log_joint(self, observations, model, family):
        chol = np.linalg.cholesky(model.covariance)
        residuals = solve_triangular(chol, (observations - model.location).T, lower=True)
        skew = solve_triangular(chol, model.skew, lower=True)
        log_det = 2.0 * np.log(np.diag(chol)).sum()
        constant = observations.shape[1] * (np.log(2.0 * np.pi) + self.log_points) + log_det
        distance = np.einsum("ij,ij->j", residuals, residuals)
        cross = skew @ residuals
        return self.log_masses(family, model.log_shape) + cross[:, None] - 0.5 * (
            constant + distance[:, None] * self.reciprocals + (skew @ skew) * self.points
        )

    def fit(self, observations, family, initial=None):
        lower, upper, starting_shape = FAMILIES[family]
        model = initial
        if model is None:
            model = Mixture(observations.mean(axis=0), np.zeros(observations.shape[1]),
                            np.cov(observations, rowvar=False), np.log(starting_shape))
        count = len(observations)
        x_sum = observations.sum(axis=0)
        previous_score = -np.inf
        self.fits += 1
        for _ in range(self.iterations):
            log_joint = self.log_joint(observations, model, family)
            shift = log_joint.max(axis=1, keepdims=True)
            relative_mass = np.exp(log_joint - shift)
            mass = relative_mass.sum(axis=1, keepdims=True)
            score = (shift + np.log(mass)).mean()
            if score < previous_score - 1e-8:
                raise ArithmeticError(f"{family} EM likelihood declined")
            if score - previous_score <= self.tolerance:
                return model
            previous_score = score

            responsibilities = relative_mass / mass
            mean_z = (responsibilities @ self.points).sum()
            expected_inverse_z = responsibilities @ self.reciprocals
            mean_inverse_z = expected_inverse_z.sum()
            weighted_x_sum = expected_inverse_z @ observations
            determinant = mean_z * mean_inverse_z - count**2
            location = (mean_z * weighted_x_sum - count * x_sum) / determinant
            skew = (mean_inverse_z * x_sum - count * weighted_x_sum) / determinant
            residuals = observations - location
            cross = np.outer(residuals.sum(axis=0), skew)
            covariance = (residuals.T @ (expected_inverse_z[:, None] * residuals)
                          - cross - cross.T + mean_z * np.outer(skew, skew)) / count
            responsibilities_sum = responsibilities.sum(axis=0)

            def shape_loss(log_shape):
                return -responsibilities_sum @ self.log_masses(family, log_shape)

            optimum = minimize_scalar(shape_loss, bounds=(np.log(lower), np.log(upper)),
                                      method="bounded", options={"xatol": 1e-5})
            choices = [optimum.x, model.log_shape, np.log(lower), np.log(upper)]
            log_shape = min(choices, key=shape_loss)
            model = Mixture(location, skew, (covariance + covariance.T) / 2.0, log_shape)
        self.fit_caps += 1
        return model

    def project(self, model, family, direction, cash_rate, scenarios):
        cdf = np.cumsum(np.exp(self.log_masses(family, model.log_shape)))
        cdf[-1] = 1.0
        z = self.points[np.searchsorted(cdf, scenarios.mixing_uniform)]
        scale = np.sqrt(direction @ model.covariance @ direction)
        projected = (model.location @ direction - cash_rate + (model.skew @ direction) * z
                     + scale * np.sqrt(z) * scenarios.normal)
        return np.quantile(projected, scenarios.quantiles)


class Scenarios:
    def __init__(self, settings):
        self.settings = settings
        draws = qmc.Sobol(d=2, scramble=True, seed=settings["seed"]).random_base2(
            m=settings["sobol_power"]
        )
        self.mixing_uniform = draws[:, 0]
        self.normal = ndtri(np.clip(draws[:, 1], 1e-12, 1.0 - 1e-12))
        count = settings["projection_quantiles"]
        self.quantiles = (np.arange(count) + 0.5) / count

    @lru_cache(maxsize=None)
    def bootstrap_indices(self, count):
        settings = self.settings
        block = settings["bootstrap_block_sessions"]
        rng = np.random.default_rng(settings["seed"])
        starts = rng.integers(count, size=(settings["bootstrap_replicates"],
                                         (count + block - 1) // block))
        indices = (starts[:, :, None] + np.arange(block)) % count
        return indices.reshape(len(starts), -1)[:, :count]


def long_only_direction(observations, cash_rate, shrinkage):
    covariance = np.cov(observations, rowvar=False)
    covariance = (1.0 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    chol = np.linalg.cholesky(covariance)
    excess_means = observations.mean(axis=0) - cash_rate
    rhs = solve_triangular(chol, excess_means, lower=True)
    # NNLS minimizes 1/2 x' S x - excess_means' x with x >= 0.
    direction, _ = nnls(chol.T, rhs)
    return direction / direction.sum() if direction.any() else direction


def predictive_mixtures(observations, grid, scenarios, settings):
    validation_count = int(np.ceil(len(observations) * settings["validation_fraction"]))
    training, validation = observations[:-validation_count], observations[-validation_count:]
    fits = {family: grid.fit(training, family) for family in FAMILIES}
    scores = np.array([logsumexp(grid.log_joint(validation, fit, family), axis=1)
                       for family, fit in fits.items()])
    best = np.argmax(scores.mean(axis=1))
    differences = scores[best] - scores
    indices = scenarios.bootstrap_indices(validation_count)
    differences = differences[:, indices].mean(axis=2)
    tail = (1.0 - settings["estimation"]["bootstrap_confidence"]) / 2.0
    lower, upper = np.quantile(differences, [tail, 1.0 - tail], axis=1)
    return {family: grid.fit(observations, family, initial=fits[family])
            for index, family in enumerate(fits) if lower[index] <= 0.0 <= upper[index]}


class Prospect:
    def __init__(self, settings, count):
        self.gain_curvature = settings["gain_curvature"]
        self.loss_curvature = settings["loss_curvature"]
        probabilities = np.linspace(0.0, 1.0, count + 1)
        self.loss_weights = settings["loss_aversion"] * np.diff(
            self.distort(probabilities, settings["loss_distortion"])
        )
        self.gain_weights = np.diff(self.distort(probabilities, settings["gain_distortion"]))[::-1]

    @staticmethod
    def distort(probability, exponent):
        left = probability**exponent
        right = (1.0 - probability)**exponent
        return left / (left + right)**(1.0 / exponent)

    def exposure(self, projections, gap, cap):
        def lower_envelope(exposures):
            outcomes = gap + np.asarray(exposures)[..., None, None] * projections
            gains = np.maximum(outcomes, 0.0)**self.gain_curvature
            losses = np.maximum(-outcomes, 0.0)**self.loss_curvature
            return np.min(gains @ self.gain_weights - losses @ self.loss_weights, axis=-1)

        candidates = cap * np.unique(np.r_[0.0, np.geomspace(1e-6, 1.0, 121),
                                           np.linspace(0.0, 1.0, 81)])
        values = lower_envelope(candidates)
        best = int(np.argmax(values))
        best_weight, best_value = candidates[best], values[best]
        local_peaks = np.flatnonzero((values[1:-1] > values[:-2]) &
                                     (values[1:-1] >= values[2:])) + 1
        for peak in local_peaks:
            fine = minimize_scalar(lambda weight: -lower_envelope(weight),
                                   bounds=(candidates[peak - 1], candidates[peak + 1]),
                                   method="bounded", options={"xatol": 1e-8})
            if -fine.fun > best_value:
                best_weight, best_value = fine.x, -fine.fun
        return best_weight


class Allocation:
    def __init__(self, returns, settings):
        self.dates = returns.index
        self.observations = returns.to_numpy() * 100.0
        self.settings = settings
        estimation = settings["estimation"]
        self.grid = MixingGrid(estimation)
        self.scenarios = Scenarios(estimation)
        self.prospect = Prospect(settings["cpt"], estimation["projection_quantiles"])
        self.cash_rate = 100.0 * daily_rate(settings["annual_model_cash_rate"])
        months = self.dates.to_period("M")
        self.signal_rows = np.flatnonzero(months[1:] != months[:-1]) + 1

    @lru_cache(maxsize=None)
    def fit_signal(self, signal_row, lookback):
        first = signal_row - lookback + 1
        if first < 1:
            raise ValueError("Insufficient price history for the requested lookback")
        observations = self.observations[first:signal_row + 1]
        direction = long_only_direction(observations, self.cash_rate,
                                        self.settings["covariance_diagonal_shrinkage"])
        if not direction.any():
            return direction, None
        models = predictive_mixtures(observations, self.grid, self.scenarios, self.settings)
        projections = np.array([self.grid.project(model, family, direction, self.cash_rate, self.scenarios)
                                for family, model in models.items()])
        return direction, projections

    def plan(self, start, end, lookback, annual_reference):
        settings = self.settings
        reserve_weights = np.r_[np.zeros(self.observations.shape[1]), 1.0]
        targets = {start: reserve_weights}
        model_counts = []
        exposures = []
        reference_gap = self.cash_rate - 100.0 * daily_rate(annual_reference)
        for signal_row in self.signal_rows:
            fill_row = signal_row + settings["execution_lag_sessions"]
            if fill_row >= len(self.dates) or self.dates[fill_row] > end:
                break
            if self.dates[signal_row] < start:
                continue
            direction, projections = self.fit_signal(signal_row, lookback)
            exposure = 0.0
            if projections is not None:
                model_counts.append(len(projections))
                exposure = self.prospect.exposure(projections, reference_gap, settings["max_risky_weight"])
            exposures.append(exposure)
            targets[self.dates[fill_row]] = np.r_[exposure * direction, 1.0 - exposure]
        return targets, model_counts, exposures


def trade_at_open(positions, cash, opens, target, fee_rate):
    marked = positions * opens
    starting_value = cash + marked.sum()

    def balance(value):
        return value + fee_rate * np.abs(target * value - marked).sum() - starting_value

    after_fees = brentq(balance, 0.0, starting_value, xtol=5e-15)
    change = target * after_fees - marked
    change[np.abs(change) < starting_value * 1e-10] = 0.0
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    cash += sells.sum() * (1.0 - fee_rate)
    purchase_cost = buys.sum() * (1.0 + fee_rate)
    if purchase_cost > cash:
        buys *= cash / purchase_cost
        purchase_cost = cash
    cash -= purchase_cost
    positions = (marked - sells + buys) / opens
    traded = sells + buys
    if not np.isclose(cash + positions @ opens + fee_rate * traded.sum(), starting_value,
                      rtol=1e-12, atol=0.0) or cash < 0.0 or (positions < 0.0).any():
        raise ArithmeticError("Open fills violated cash, funding or long-only constraints")
    return positions, cash, traded / starting_value


def simulate(opens, closes, distribution_units, targets, fee_rate, risky_count):
    dates = opens.index
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    for date, opening, closing, distribution in zip(dates, opens.to_numpy(), closes.to_numpy(),
                                                    distribution_units.to_numpy(), strict=True):
        positions *= distribution
        turnover, trade_count, risky_trades = 0.0, 0, 0
        if date in targets:
            positions, cash, traded = trade_at_open(positions, cash, opening, targets[date], fee_rate)
            turnover = traded.sum()
            trade_count = np.count_nonzero(traded)
            risky_trades = np.count_nonzero(traded[:risky_count])
        value = cash + positions @ closing
        daily_results.append((value / previous_value - 1.0, turnover, trade_count, risky_trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=dates,
                        columns=["return", "turnover", "n_trades", "risky_trades"])


def metrics(period, reserve_returns):
    returns = period["return"]
    excess = returns - reserve_returns.loc[returns.index]

    def sharpe(series):
        volatility = series.std(ddof=1)
        return np.sqrt(SESSIONS_PER_YEAR) * series.mean() / volatility if volatility > 0 else None

    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": growth[-1]**(SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(excess),
        "max_drawdown": (growth / np.maximum.accumulate(growth) - 1.0).min(),
        "total_return": growth[-1] - 1.0,
        "turnover": period["turnover"].mean() * SESSIONS_PER_YEAR,
        "n_trades": int(period["n_trades"].sum()),
    }


def validate_settings(settings):
    start, split, end, history_start = (pd.Timestamp(settings[key]) for key in
                                        ("start", "is_end", "end", "data_start"))
    if not history_start < start < split < end:
        raise ValueError("Dates must run from warm-up through IS and OOS in order")
    if type(settings["execution_lag_sessions"]) is not int or settings["execution_lag_sessions"] < 1:
        raise ValueError("Execution must lag the signal by at least one session")
    if not 0 < settings["max_risky_weight"] <= 1:
        raise ValueError("Risky weight cap must be in (0, 1]")
    costs = (settings["commission_bps"], settings["slippage_bps"])
    multiplier = settings["robustness"]["higher_cost_multiplier"]
    if min(costs) < 0 or multiplier <= 1 or not 0 < sum(costs) * multiplier < 10000:
        raise ValueError("Invalid trading costs or higher-cost multiplier")
    lookbacks = [settings["lookback_sessions"], *settings["robustness"]["lookback_sessions"]]
    if min(lookbacks) * (1 - settings["validation_fraction"]) <= len(settings["universe"]) + 1:
        raise ValueError("The chronological training window is too small")
    return start, split, end, history_start


def main():
    settings = yaml.safe_load((ROOT / "config.yaml").read_text())
    start, split, end, history_start = validate_settings(settings)
    risky_tickers = settings["universe"]
    reserve = settings["reserve"]
    benchmark = settings["benchmark"]
    strategy_assets = [*risky_tickers, reserve]
    tickers = [*strategy_assets, benchmark]
    if len(set(tickers)) != len(tickers):
        raise ValueError("Risky, reserve and benchmark tickers must be distinct")
    raw_prices, fetched_at = load_prices(tickers, history_start, end)
    opens, closes, distributions, returns, errors = price_inputs(raw_prices, tickers)
    if start not in opens.index or split not in opens.index:
        raise ValueError("Start and IS end must correspond to observed sessions")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC (auto_adjust=False); "
          "total return via ex-date distributions and previous close", flush=True)
    print(f"ADJUSTMENT_AUDIT: max gap vs Yahoo Adj Close {1e4 * errors.max().max():.3f} bps, "
          f"{int((errors > 0.0025).sum().sum())} asset-sessions above 25 bps", flush=True)

    reserve_returns = returns.loc[start:end, reserve].copy()
    reserve_returns.loc[start] = closes.at[start, reserve] / opens.at[start, reserve] - 1.0
    allocation = Allocation(returns[risky_tickers], settings)
    fee_rate = (settings["commission_bps"] + settings["slippage_bps"]) / 10000.0
    lookback = settings["lookback_sessions"]
    reference = settings["annual_reference_return"]
    robustness = settings["robustness"]
    variants = [(f"lookback={length}", length, reference, fee_rate)
                for length in robustness["lookback_sessions"]]
    variants += [(f"annual_reference={rate:.1%}", lookback, rate, fee_rate)
                 for rate in robustness["annual_reference_returns"]]
    variants.append((f"cost_multiplier={robustness['higher_cost_multiplier']:g}", lookback, reference,
                     fee_rate * robustness["higher_cost_multiplier"]))

    def evaluate(targets, until, cost, assets, risky_count):
        return simulate(opens.loc[start:until, assets], closes.loc[start:until, assets],
                        distributions.loc[start:until, assets], targets, cost, risky_count)

    trials = 0
    with threadpool_limits(limits=1, user_api="blas"):
        print("ROBUSTNESS (IS only; official configuration fixed)", flush=True)
        for label, length, rate, cost in variants:
            targets, _, _ = allocation.plan(start, split, length, rate)
            daily_results = evaluate(targets, split, cost, strategy_assets, len(risky_tickers))
            trials += 1
            print(f"  {label} {json.dumps(metrics(daily_results, reserve_returns), allow_nan=False)}", flush=True)

        targets, model_counts, exposures = allocation.plan(start, end, lookback, reference)
        daily_results = evaluate(targets, end, fee_rate, strategy_assets, len(risky_tickers))
        trials += 1
        benchmark_results = evaluate({start: np.ones(1)}, end, fee_rate, [benchmark], 0)

    is_results = daily_results.loc[:split]
    oos_results = daily_results.loc[daily_results.index > split]
    is_risky = int(is_results["risky_trades"].sum())
    oos_risky = int(oos_results["risky_trades"].sum())
    if min(is_risky, oos_risky) < 1:
        raise RuntimeError("No risky asset fills in IS or OOS")
    print(f"DIAGNOSTICS: {len(exposures)} monthly signals; "
          f"{sum(count > 1 for count in model_counts)} retained multiple mixing families; "
          f"EM cap reached in {allocation.grid.fit_caps}/{allocation.grid.fits} fits across all runs; "
          f"risky fills IS={is_risky}, OOS={oos_risky}")
    print("LOOK_AHEAD_CHECK: close signal and trailing model validation; later open fills; "
          "ex-date actions and split-normalized ratios; IS-only variants, continuous frozen-spec OOS")
    results = {"strategy": settings["strategy"],
               "data_range": [daily_results.index[0].date().isoformat(),
                              daily_results.index[-1].date().isoformat()]}
    for label, period in (("is", is_results), ("oos", oos_results), ("full", daily_results),
                          ("benchmark", benchmark_results)):
        results[label] = metrics(period, reserve_returns)
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RUN_STATUS: 已回测")
    print("REVIEW_STATUS: pending review")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

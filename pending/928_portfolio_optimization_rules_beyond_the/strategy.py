"""Worst-case asymmetric Laplace allocation using US equity sector ETFs.

Paper: Portfolio Optimization Rules beyond the Mean-Variance Approach,
Maxime Markov, Vladimir Markov (2023), CC BY 4.0.
https://arxiv.org/abs/2305.08530

Open-source research references (ideas only, no copied code):
Riskfolio-Lib (BSD-3-Clause).
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
https://pypi.org/project/riskfolio-lib/
skfolio (BSD-3-Clause).
https://skfolio.org/auto_examples/mean_risk/plot_9_uncertainty_set.html
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_base.py
https://github.com/skfolio/skfolio/blob/main/LICENSE
https://pypi.org/project/skfolio/

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance (Apache-2.0).
https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.optimize import LinearConstraint, minimize
from scipy.stats import norm
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo Finance split-adjusted Open and Close (yfinance auto_adjust=False), "
    "with explicit ex-date cash distributions"
)


# --- DATA FETCH (network) ---
def fetch_raw_prices(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    symbols = "-".join(sorted(tickers))
    cache_path = cache_dir / f"yahoo_daily_{symbols}_{start.date()}_{end.date()}.csv"
    if not cache_path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as temporary_cache:
            yf.set_tz_cache_location(temporary_cache)
            for _ in range(2):
                raw = yf.download(
                    list(tickers),
                    start=start.date().isoformat(),
                    end=(end + pd.Timedelta(days=1)).date().isoformat(),
                    interval="1d",
                    auto_adjust=False,
                    actions=True,
                    repair=False,
                    keepna=True,
                    progress=False,
                    threads=True,
                    ignore_tz=True,
                    timeout=12,
                )
                if raw is not None and not raw.empty and "Close" in raw:
                    closing_prices = raw["Close"].reindex(columns=tickers)
                    if closing_prices.notna().any().all():
                        break
            else:
                raise RuntimeError("Yahoo Finance did not return prices for every requested ETF")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance returns a DataFrame, so preserve its unmodified CSV serialization.
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".csv.tmp", delete=False) as temporary:
            temporary.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            temporary.write(payload)
        temporary_path = Path(temporary.name)
        try:
            temporary_path.replace(cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)

    with cache_path.open("rb") as stream:
        prefix = "# fetched_at="
        first_line = stream.readline().decode("utf-8").strip()
        if not first_line.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_path}")
        fetched_at = datetime.fromisoformat(first_line[len(prefix):]).isoformat()
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    sector_returns: np.ndarray
    risk_free_returns: pd.Series


def prepare_market(raw, tickers, risk_free, data_start, end):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.has_duplicates:
        raise ValueError("Price rows require a unique trading-date index")
    raw = raw.sort_index().loc[data_start:end]
    if raw.empty or raw.index[0] > data_start + pd.Timedelta(days=7):
        raise ValueError("Yahoo snapshot is missing the start of the warm-up period")
    if raw.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("Yahoo snapshot is missing the end of the requested period")

    symbols = [*tickers, risk_free]
    opens = raw["Open"].reindex(columns=symbols)
    closes = raw["Close"].reindex(columns=symbols)
    for field, quotes in (("Open", opens), ("Close", closes)):
        invalid = ~np.isfinite(quotes) | (quotes <= 0)
        if invalid.to_numpy().any():
            row, column = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {field} for {symbols[column]} on {raw.index[row].date()}")

    # Yahoo's OHLC and cash amounts use split-adjusted units. Do not apply splits twice.
    dividends = raw["Dividends"].reindex(columns=symbols)
    gains = raw.get("Capital Gains", pd.DataFrame(index=raw.index))
    distributions = dividends + gains.reindex(columns=symbols).fillna(0.0)
    if not np.isfinite(distributions).to_numpy().all() or (distributions < 0).to_numpy().any():
        raise ValueError("Invalid or missing cash distributions in the Yahoo snapshot")

    # The signal for row t uses prices and ex-date distributions through row t.
    total_returns = (closes + distributions).div(closes.shift(1)) - 1.0
    return Market(
        dates=raw.index,
        opens=opens[tickers].to_numpy(),
        closes=closes[tickers].to_numpy(),
        distributions=distributions[tickers].to_numpy(),
        sector_returns=total_returns[tickers].to_numpy(),
        risk_free_returns=total_returns[risk_free],
    )


def expected_maximum_normal(n_assets):
    """Negative expected minimum of independent standard normals, Eq. (49)."""
    expected_max, _ = quad(
        lambda x: x * n_assets * norm.pdf(x) * norm.cdf(x) ** (n_assets - 1),
        -10.0,
        10.0,
    )
    return expected_max


def fit_ald(returns, diagonal_shrinkage, max_skew_size):
    """Fit moments for X = location + skew_shift * E + sqrt(E) * Z."""
    mean = returns.mean(axis=0)
    centered = returns - mean
    sample_covariance = centered.T @ centered / len(returns)
    variances = np.diag(sample_covariance)
    if (variances <= 0).any():
        raise ValueError("ALD fit requires positive sample variances")
    deviations = np.sqrt(variances)
    covariance = (
        (1.0 - diagonal_shrinkage) * sample_covariance
        + diagonal_shrinkage * np.diag(variances)
    )

    # Marginal skewness is 3d - d^3 for d = skew_shift / standard deviation.
    skewness = np.mean((centered / deviations) ** 3, axis=0)
    skew_shift = deviations * 2.0 * np.sin(np.arcsin(np.clip(skewness / 2, -1, 1)) / 3)
    skew_size = skew_shift @ np.linalg.solve(covariance, skew_shift)
    if skew_size > max_skew_size:
        skew_shift *= np.sqrt(max_skew_size / skew_size)

    location = mean - skew_shift
    latent_covariance = covariance - np.outer(skew_shift, skew_shift)
    common_mean_error = np.sqrt(variances.mean() / len(returns))
    return location, skew_shift, latent_covariance, common_mean_error


def optimize_weights(returns, model, normal_max):
    location, skew_shift, covariance, mean_error = fit_ald(
        returns, model["covariance_diagonal_shrinkage"], model["max_skew_mahalanobis_squared"]
    )
    aversion = model["risk_aversion"]
    ambiguity = model["uncertainty_multiplier"] * normal_max * mean_error
    n_assets = len(location)
    initial = np.full(n_assets + 1, 1.0 / n_assets)
    scale = 1.0 / mean_error
    domain_floor = 1e-8
    # Concavity of the log argument gives a lower bound from the simplex vertices.
    vertex_arguments = 1.0 + aversion * skew_shift - aversion**2 / 2 * np.diag(covariance)
    if vertex_arguments.min() <= domain_floor:
        raise ValueError("CARA risk aversion places part of the simplex outside the ALD domain")

    def loss(candidate):
        weights, largest_weight = candidate[:-1], candidate[-1]
        covariance_product = covariance @ weights
        increment = aversion * (skew_shift @ weights - aversion / 2 * (weights @ covariance_product))
        argument = 1.0 + increment
        if argument >= domain_floor:
            log_argument = np.log1p(increment)
        else:
            # Smooth linear extension for numerical trial points outside the simplex.
            log_argument = np.log(domain_floor) + (argument - domain_floor) / domain_floor
        risk_gradient = (aversion * covariance_product - skew_shift) / max(argument, domain_floor)
        value = -location @ weights + ambiguity * largest_weight - log_argument / aversion
        gradient = np.r_[risk_gradient - location, ambiguity]
        return scale * value, scale * gradient

    budget = LinearConstraint(np.r_[np.ones(n_assets), 0.0], 1.0, 1.0)
    concentration = LinearConstraint(np.c_[np.eye(n_assets), -np.ones(n_assets)], -np.inf, 0.0)
    solution = minimize(
        loss,
        initial,
        method="SLSQP",
        jac=True,
        bounds=[(0.0, 1.0)] * (n_assets + 1),
        constraints=[budget, concentration],
        options={"ftol": 1e-10, "maxiter": 200},
    )
    weights = solution.x[:-1]
    if (
        not solution.success
        or not np.isfinite(solution.x).all()
        or abs(weights.sum() - 1.0) > 1e-8
        or weights.max() - solution.x[-1] > 1e-8
    ):
        raise RuntimeError(f"ALD optimization failed: {solution.message}")
    weights = np.maximum(weights, 0.0)
    return weights / weights.sum()


def rebalance_at_open(positions, cash, prices, weights, friction_rate):
    current = positions * prices
    liquid_value = cash + current.sum()
    desired = liquid_value * weights
    changes = desired - current
    changes[np.abs(changes) <= 1e-10 * liquid_value] = 0.0

    # Sale proceeds fund buys after both fees and slippage. Scale all buys together.
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    spendable = cash + sales.sum() * (1.0 - friction_rate)
    requested = buys.sum() * (1.0 + friction_rate)
    if requested > spendable:
        buys *= spendable / requested
    remaining_cash = spendable - buys.sum() * (1.0 + friction_rate)
    if remaining_cash < -1e-12 * liquid_value:
        raise ArithmeticError("Rebalance would overspend available cash")
    next_positions = (current - sales + buys) / prices
    traded = sales + buys
    trade_count = int(np.count_nonzero(traded))
    return next_positions, max(0.0, remaining_cash), traded.sum() / liquid_value, trade_count


def run_backtest(market, start, end, config, model=None):
    first_row = market.dates.searchsorted(start)
    stop_row = market.dates.searchsorted(end, side="right")
    lag = config["signal_lag_sessions"]
    if stop_row - first_row <= lag:
        raise ValueError("Evaluation period ends before the first possible execution")
    if model is not None and first_row < model["lookback_sessions"]:
        raise ValueError("Warm-up data is too short for the configured lookback")
    if market.dates[first_row] > start + pd.Timedelta(days=7):
        raise ValueError("Yahoo snapshot is missing the start of the evaluation period")

    n_assets = market.opens.shape[1]
    normal_max = expected_maximum_normal(n_assets) if model is not None else None
    equal_weights = np.full(n_assets, 1.0 / n_assets)
    positions = np.zeros(n_assets)
    cash = 1.0
    prior_value = cash
    outstanding_distributions = 0.0
    due_cash = np.zeros(stop_row + config["distribution_cash_lag_sessions"])
    next_targets = {}
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000
    rows = []

    for row in range(first_row, stop_row):
        # Ex-date entitlement belongs to positions carried from the previous close.
        distribution = positions @ market.distributions[row]
        release_row = row + config["distribution_cash_lag_sessions"]
        due_cash[release_row] += distribution
        cash += due_cash[row]
        outstanding_distributions += distribution - due_cash[row]

        turnover, trades = 0.0, 0
        if row in next_targets:
            positions, cash, turnover, trades = rebalance_at_open(
                positions, cash, market.opens[row], next_targets.pop(row), friction
            )

        closing_value = positions @ market.closes[row] + cash + outstanding_distributions
        rows.append((closing_value / prior_value - 1.0, turnover, trades))
        prior_value = closing_value

        first_session = row == first_row or market.dates[row].month != market.dates[row - 1].month
        if first_session and row + lag < stop_row:
            if model is None:
                weights = equal_weights
            else:
                lookback = model["lookback_sessions"]
                window = market.sector_returns[row - lookback + 1 : row + 1]
                weights = optimize_weights(window, model, normal_max)
            next_targets[row + lag] = weights

    return pd.DataFrame(
        rows, index=market.dates[first_row:stop_row], columns=["return", "turnover", "trades"]
    )


def metrics(daily_results, risk_free_returns):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Metrics require at least two sessions per period")
    excess = returns - risk_free_returns.loc[returns.index]
    if excess.isna().any():
        raise ValueError("Missing BIL return in the evaluation period")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    ann_factor = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(vol * ann_factor),
        "sharpe": float(returns.mean() / vol * ann_factor) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * ann_factor) if excess_vol > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free_returns, is_end):
    is_rows = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[is_rows], risk_free_returns),
        "oos": metrics(daily_results.loc[~is_rows], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
    }


def robustness_checks(market, start, is_end, config):
    print("ROBUSTNESS (IS only)")
    model = config["model"]
    sensitivity = config["robustness"]
    alternate = {
        **config,
        "cost_bps": sensitivity["high_cost_bps"],
        "slippage_bps": sensitivity["high_slippage_bps"],
    }
    trials = [
        (f"{parameter}={value}", config, {**model, parameter: value})
        for parameter in ("risk_aversion", "uncertainty_multiplier")
        for value in sensitivity[parameter]
    ]
    trials.append((
        f"cost_bps={alternate['cost_bps']}, slippage_bps={alternate['slippage_bps']}",
        alternate,
        model,
    ))
    for label, variant, variant_model in trials:
        daily_results = run_backtest(market, start, is_end, variant, variant_model)
        results = metrics(daily_results, market.risk_free_returns)
        print(f"  {label}: {json.dumps(results, allow_nan=False)}")
    return len(trials)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("data_start", "start", "is_end", "end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Expected data_start < start < is_end < end")
    if config["rebalance"] != "first_session_of_month" or config["signal_lag_sessions"] < 1:
        raise ValueError("Expected a monthly schedule with at least one session of execution lag")
    if config["distribution_cash_lag_sessions"] < 1:
        raise ValueError("Distributions cannot be spent on the ex-date")
    if min(config["cost_bps"], config["slippage_bps"]) < 0 or (
        config["cost_bps"] + config["slippage_bps"] >= 10_000
    ):
        raise ValueError("Trading frictions must be nonnegative and total less than 100%")
    if not (
        config["model"]["lookback_sessions"] >= 3
        and config["model"]["risk_aversion"] > 0
        and config["model"]["uncertainty_multiplier"] >= 0
        and 0 < config["model"]["covariance_diagonal_shrinkage"] <= 1
        and 0 < config["model"]["max_skew_mahalanobis_squared"] < 1
    ):
        raise ValueError("Invalid ALD model configuration")
    tickers, risk_free = config["universe"], config["risk_free_ticker"]
    if len(tickers) < 2 or len(set(tickers)) != len(tickers) or risk_free in tickers:
        raise ValueError("Expected at least two unique sector ETFs and a separate BIL proxy")

    raw, fetched_at = fetch_raw_prices([*tickers, risk_free], data_start, end)
    market = prepare_market(raw, tickers, risk_free, data_start, end)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    n_variants = robustness_checks(market, start, is_end, config)
    daily_results = run_backtest(market, start, end, config, config["model"])
    equal_weight_results = run_backtest(market, start, end, config)
    official = period_metrics(daily_results, market.risk_free_returns, is_end)
    benchmark = period_metrics(equal_weight_results, market.risk_free_returns, is_end)
    if any(official[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("No strategy executions in at least one evaluation period")
    for label, periods in (("Strategy", official), ("Equal-weight benchmark", benchmark)):
        for period, results in periods.items():
            print(f"{label} {period.upper()}: {json.dumps(results, allow_nan=False)}")

    print(f"PARAM_COMBOS_TRIED: {n_variants + 1}")
    result = {
        "strategy": config["strategy"],
        "data_range": [
            daily_results.index[0].date().isoformat(),
            daily_results.index[-1].date().isoformat(),
        ],
        **official,
        "benchmark": benchmark["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

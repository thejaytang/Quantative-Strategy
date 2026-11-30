"""Average Oracle filtering for a long-only, global minimum-variance ETF portfolio.

Paper: https://arxiv.org/abs/2309.17219
Average Oracle method: https://arxiv.org/abs/2111.13109
Bongiorno's calibration notebook (license unspecified, method only):
https://gitlab-research.centralesupelec.fr/2019bongiornc/average-oracle-cleaning
Covariance shrinkage references (MIT, method only): https://github.com/oledoit/covShrinkage
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://pypi.org/project/pyportfolioopt/
AO tutorial: https://portfoliooptimizer.io/blog/covariance-matrix-forecasting-average-oracle-method/
Optimizer example (Apache-2.0, method only):
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/UnconstrainedMeanVariancePortfolioOptimizer.py
"""

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize
from sklearn.covariance import ledoit_wolf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252


def load_config():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    dates = ["download_start", "backtest_start", "is_end", "backtest_end"]
    for key in dates:
        config[key] = pd.Timestamp(config[key])
    download_start, start, split, end = (config[key] for key in dates)
    if not download_start < start <= split < end:
        raise ValueError("Download, evaluation and split dates are out of order.")
    symbols = [*config["universe"], config["cash_proxy"]]
    if len(symbols) < 3 or len(set(symbols)) != len(symbols):
        raise ValueError("Supply distinct ETF tickers and a separate cash proxy.")
    if config["cash_proxy"] != "BIL":
        raise ValueError("This backtest uses BIL total returns as its cash proxy.")
    if not isinstance(config["lag_sessions"], int) or config["lag_sessions"] < 1:
        raise ValueError("Signal lag must be a positive number of sessions.")
    if not 1 / len(config["universe"]) <= config["max_weight"] <= 1:
        raise ValueError("The weight cap must permit a fully invested portfolio.")
    if not np.isfinite(config["weight_change_penalty"]) or config["weight_change_penalty"] < 0:
        raise ValueError("Weight change penalty must be finite and nonnegative.")
    return config


def validate_prices(prices, tickers, start, end):
    columns = pd.MultiIndex.from_product([["Open", "Close"], tickers])
    prices = prices.reindex(columns=columns)
    if prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Yahoo Finance dates must be unique, increasing and nonempty.")
    if not (start <= prices.index[0] <= start + pd.offsets.BDay(3)):
        raise ValueError("Yahoo Finance history does not cover the requested start.")
    if not (end - pd.offsets.BDay(3) <= prices.index[-1] <= end):
        raise ValueError("Yahoo Finance history does not cover the requested end.")
    bad = ~np.isfinite(prices) | (prices <= 0)
    if bad.to_numpy().any():
        incomplete = sorted({ticker for field, ticker in bad.columns[bad.any()]})
        raise ValueError(f"Missing or invalid adjusted prices for {incomplete}.")
    return prices


def load_prices(tickers, start, end):
    key = ["yfinance-adjusted-open-close-v1", tickers, str(start.date()), str(end.date())]
    digest = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]
    cache_file = CACHE_DIR / f"prices_{digest}.csv.gz"
    if cache_file.exists():
        with gzip.open(cache_file, "rt", encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip()).isoformat()
            prices = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
        prices.index = pd.to_datetime(prices.index)
        return validate_prices(prices, tickers, start, end), fetched_at

    CACHE_DIR.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE_DIR) as request_cache:
        yf.set_tz_cache_location(request_cache)
        for attempt in range(3):
            try:
                raw_prices = yf.download(
                    tickers,
                    start=str(start.date()),
                    end=str((end + pd.Timedelta(days=1)).date()),
                    interval="1d",
                    auto_adjust=True,
                    ignore_tz=True,
                    progress=False,
                    threads=4,
                    timeout=8,
                )
                prices = validate_prices(raw_prices, tickers, start, end)
                break
            except (AttributeError, ValueError) as error:
                if attempt == 2:
                    raise RuntimeError("Unable to fetch complete Yahoo Finance daily bars.") from error
                sleep(2 ** attempt)

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE_DIR, delete=False) as temporary_file:
        temporary_path = Path(temporary_file.name)
    try:
        with gzip.open(temporary_path, "wt", encoding="utf-8") as target:
            target.write(fetched_at + "\n")
            prices.to_csv(target)
        temporary_path.replace(cache_file)
    finally:
        temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def calibrate_oracle(returns, lookback, response, stride):
    """Pair adjacent windows wholly within the supplied calibration sample."""
    if min(lookback, response) < 2 or stride < 1:
        raise ValueError("Invalid Average Oracle window lengths.")
    projections = []
    # Align the last response window with the final calibration close.
    for cut in range(len(returns) - response, lookback - 1, -stride):
        before = np.corrcoef(returns[cut - lookback:cut], rowvar=False)
        after = np.corrcoef(returns[cut:cut + response], rowvar=False)
        _, directions = np.linalg.eigh(before)
        projections.append(np.sum(directions * (after @ directions), axis=0))
    if not projections:
        raise ValueError("Insufficient returns for historical Average Oracle pairs.")
    eigenvalues = np.mean(projections, axis=0)
    if not np.all(np.isfinite(eigenvalues) & (eigenvalues > 0)):
        raise ValueError("The calibrated spectrum must be finite and positive.")
    return eigenvalues, len(projections)


def oracle_covariance(returns, eigenvalues):
    _, directions = np.linalg.eigh(np.corrcoef(returns, rowvar=False))
    filtered = (directions * eigenvalues) @ directions.T
    scales = returns.std(axis=0, ddof=1) / np.sqrt(filtered.diagonal())
    return filtered * np.outer(scales, scales)


def averaged_shrinkage(returns, windows):
    width = len(returns) // 2
    if width < 2 or not 2 <= windows <= len(returns) - width + 1:
        raise ValueError("Invalid number of Ledoit–Wolf windows.")
    starts = np.linspace(0, len(returns) - width, windows, dtype=int)
    estimates = [ledoit_wolf(returns[left:left + width])[0] for left in starts]
    return np.mean(estimates, axis=0)


def minimum_variance(covariance, prior_weights, cap, penalty):
    n_assets = len(prior_weights)
    annual_covariance = covariance * SESSIONS_PER_YEAR

    def objective(weights):
        change = weights - prior_weights
        return weights @ annual_covariance @ weights + penalty * (change @ change)

    def gradient(weights):
        return 2 * (annual_covariance @ weights + penalty * (weights - prior_weights))

    result = minimize(
        objective,
        np.full(n_assets, 1 / n_assets),
        jac=gradient,
        method="SLSQP",
        bounds=[(0, cap)] * n_assets,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-12, "maxiter": 200},
    )
    if not result.success:
        raise RuntimeError(f"Minimum-variance optimization failed: {result.message}")
    return result.x


def execute_at_open(positions, cash, opens, target_weights, fee, slippage):
    open_values = positions * opens
    pre_trade_value = open_values.sum() + cash
    changes = pre_trade_value * target_weights - open_values
    changes[np.abs(changes) < pre_trade_value * 1e-10] = 0.0

    sales = np.maximum(-changes, 0)
    cash += sales.sum() * (1 - slippage) * (1 - fee)
    purchases = np.maximum(changes, 0)
    purchase_outlay = purchases.sum() * (1 + slippage) * (1 + fee)
    if purchase_outlay > cash:
        purchases *= cash / purchase_outlay
        cash = 0.0
    else:
        cash -= purchase_outlay
    positions = (open_values - sales + purchases) / opens
    turnover = (sales.sum() + purchases.sum()) / pre_trade_value
    fills = np.count_nonzero(sales) + np.count_nonzero(purchases)
    return positions, cash, turnover, fills


def simulate(opens, closes, config, start, stop, target_allocator, cost_multiplier=1):
    """Simulate the half-open session range [start, stop)."""
    lag = config["lag_sessions"]
    fee = config["cost_bps"] * cost_multiplier / 10_000
    slippage = config["slippage_bps"] * cost_multiplier / 10_000
    if not (0 <= fee < 1 and 0 <= slippage < 1):
        raise ValueError("Costs and slippage must be nonnegative and below 10,000 bps.")

    dates = closes.index
    months = dates.to_period("M")
    open_array, close_array = opens.to_numpy(), closes.to_numpy()
    n_assets = close_array.shape[1]
    signal_weights = np.zeros((stop - start, n_assets))
    positions = np.zeros(n_assets)
    empty_weights = np.zeros(n_assets)
    cash = previous_value = 1.0
    rows = []
    for fill_day in range(start, stop):
        signal_day = fill_day - lag
        turnover = 0.0
        fills = 0
        if signal_day >= 0 and months[signal_day] != months[signal_day + 1]:
            # The observed month transition is known by this open, including with longer lags.
            prior = signal_weights[signal_day - start] if signal_day >= start else empty_weights
            targets = target_allocator(signal_day, prior)
            if not (np.all((targets >= 0) & np.isfinite(targets)) and abs(targets.sum() - 1) < 1e-8):
                raise RuntimeError("The allocator returned invalid long-only weights.")
            positions, cash, turnover, fills = execute_at_open(
                positions, cash, open_array[fill_day], targets, fee, slippage
            )
        if cash < 0 or np.any(positions < 0):
            raise RuntimeError("Simulation produced a negative position or cash balance.")

        close_values = positions * close_array[fill_day]
        value = cash + close_values.sum()
        signal_weights[fill_day - start] = close_values / value
        rows.append((value / previous_value - 1, turnover, fills))
        previous_value = value
    return pd.DataFrame(rows, index=dates[start:stop], columns=["return", "turnover", "fills"])


def measure(daily_results, cash_returns):
    returns = daily_results["return"].to_numpy()
    excess = returns - cash_returns.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require at least two sessions and aligned BIL returns.")
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    ann_vol = returns.std(ddof=1) * scale
    excess_vol = excess.std(ddof=1) * scale
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(ann_vol),
        "sharpe": float(returns.mean() * SESSIONS_PER_YEAR / ann_vol) if ann_vol > 0 else None,
        "sharpe_excess": float(excess.mean() * SESSIONS_PER_YEAR / excess_vol) if excess_vol > 0 else None,
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1).min()),
        "total_return": float(wealth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["fills"].sum()),
    }


def report_periods(daily_results, cash_returns, split):
    in_sample = daily_results.index <= split
    return {
        "is": measure(daily_results.loc[in_sample], cash_returns),
        "oos": measure(daily_results.loc[~in_sample], cash_returns),
        "full": measure(daily_results, cash_returns),
    }


def main():
    config = load_config()
    tickers = config["universe"]
    cash_proxy = config["cash_proxy"]
    prices, fetched_at = load_prices(
        [*tickers, cash_proxy], config["download_start"], config["backtest_end"]
    )
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust total-return Open and Close")

    opens = prices["Open"][tickers]
    closes = prices["Close"][tickers]
    asset_returns = closes.pct_change(fill_method=None).to_numpy()
    cash_returns = prices["Close"][cash_proxy].pct_change(fill_method=None)
    start = closes.index.searchsorted(config["backtest_start"])
    split = config["is_end"]
    is_stop = closes.index.searchsorted(split, side="right")
    if start + 2 > is_stop or is_stop + 2 > len(closes):
        raise ValueError("Both evaluation periods need at least two sessions.")

    ao = config["average_oracle"]
    calibration_start = start - ao["calibration_sessions"]
    if calibration_start < 1:
        raise ValueError("Insufficient pre-evaluation history for Average Oracle calibration.")
    calibration_returns = asset_returns[calibration_start:start]
    print(f"CALIBRATION_RANGE: {closes.index[calibration_start].date()} to {closes.index[start - 1].date()}")

    def make_allocator(window, *, eigenvalues=None, lw_windows=None):
        def allocate(signal_day, prior):
            if signal_day < start - 1 or signal_day < window:
                raise RuntimeError("Signal predates available model calibration or price history.")
            history = asset_returns[signal_day + 1 - window:signal_day + 1]
            if eigenvalues is not None:
                covariance = oracle_covariance(history, eigenvalues)
            else:
                covariance = averaged_shrinkage(history, lw_windows)
            return minimum_variance(covariance, prior, config["max_weight"], config["weight_change_penalty"])

        return allocate

    def fit(window):
        return calibrate_oracle(calibration_returns, window, ao["response_sessions"], ao["calibration_stride"])

    window = ao["lookback_sessions"]
    official_spectrum, pairs = fit(window)
    official_allocator = make_allocator(window, eigenvalues=official_spectrum)
    print(f"AO_CALIBRATION_PAIRS: {pairs}")

    robustness = config["robustness"]
    print("ROBUSTNESS: in-sample only")
    trials = 0
    for nearby_window in robustness["lookback_sessions"]:
        spectrum, _ = fit(nearby_window)
        control = simulate(opens, closes, config, start, is_stop, make_allocator(nearby_window, eigenvalues=spectrum))
        print(f"  AO_LOOKBACK_{nearby_window}: {json.dumps(measure(control, cash_returns), allow_nan=False)}")
        trials += 1

    lw_allocator = make_allocator(window, lw_windows=robustness["ledoit_wolf_windows"])
    control = simulate(opens, closes, config, start, is_stop, lw_allocator)
    print(f"  OVERLAPPING_LEDOIT_WOLF: {json.dumps(measure(control, cash_returns), allow_nan=False)}")
    trials += 1

    cost_multiplier = robustness["cost_multiplier"]
    control = simulate(opens, closes, config, start, is_stop, official_allocator, cost_multiplier)
    print(f"  COSTS_AND_SLIPPAGE_X{cost_multiplier}: {json.dumps(measure(control, cash_returns), allow_nan=False)}")
    trials += 1

    daily_results = simulate(opens, closes, config, start, len(closes), official_allocator)
    trials += 1
    equal_weights = np.full(len(tickers), 1 / len(tickers))
    benchmark = simulate(opens, closes, config, start, len(closes), lambda day, weights: equal_weights)
    official = report_periods(daily_results, cash_returns, split)
    baseline = report_periods(benchmark, cash_returns, split)
    if official["is"]["n_trades"] == 0 or official["oos"]["n_trades"] == 0:
        raise RuntimeError("The official run must contain simulated fills in both periods.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    for period, metrics in official.items():
        print(f"{period.upper()}: {json.dumps(metrics, allow_nan=False)}")
    for period, metrics in baseline.items():
        print(f"BENCHMARK_{period.upper()}: {json.dumps(metrics, allow_nan=False)}")
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **official,
        "benchmark": baseline["full"],
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

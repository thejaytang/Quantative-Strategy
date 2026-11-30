"""Rolling Markov-regime CVaR allocation, candidate C437.

Paper: An Asymptotic CVaR Measure of Risk for Markov Chains, Shivam Patel,
Vivek Borkar, 2024. CC BY 4.0. https://arxiv.org/abs/2405.13513
Full text: https://arxiv.org/html/2405.13513
Data source: Yahoo Finance (finance.yahoo.com) via yfinance.

Open-source references:
statsmodels variance-switching example, BSD-3-Clause:
https://github.com/statsmodels/statsmodels/blob/main/examples/python/markov_autoregression.py
https://pypi.org/project/statsmodels/
skfolio CVaR formulation, BSD-3-Clause:
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_base.py
https://pypi.org/project/skfolio/
Lore2003 HMM ETF optimizer, MIT, related design:
https://github.com/Lore2003/HMM-Regime-Switching-ETF-Portfolio-Optimizer
QuantConnect HMM research notebook, page license unspecified, search reference only:
https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
yfinance history interface, Apache-2.0:
https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py

The allocation and execution code is original. The portfolio loss objective
uses finite-horizon scenarios. The paper estimates an asymptotic conditional
expectation under an exponentially tilted kernel.
"""

import json
import signal
import warnings
from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq, linprog
from scipy.sparse import csr_matrix, eye, hstack
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression


# --- DATA FETCH (network) ---
def download_yahoo(paths, start, end, cache_dir):
    import yfinance as yf

    # Dispose of library-specific transport state. Keep only the CSV snapshots.
    with TemporaryDirectory(dir=cache_dir) as transport_dir:
        yf.set_tz_cache_location(transport_dir)
        for symbol, path in paths.items():
            raw = yf.Ticker(symbol).history(
                start=start, end=end, interval="1d", auto_adjust=False,
                back_adjust=False, actions=True, repair=False, timeout=12,
            )
            if raw.empty:
                raise RuntimeError(f"Yahoo Finance returned no daily bars for {symbol}.")
            fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            # The yfinance API returns a table. Preserve its columns, index,
            # and full decimal precision before applying any research filters.
            csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
            payload = f"# fetched_at={fetched_at}\n".encode("ascii") + csv_bytes
            with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as out:
                out.write(payload)
            Path(out.name).replace(path)


def fetch_yahoo(symbols, start, end):
    """Return the unmodified yfinance tables and their snapshot timestamps."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    paths = {symbol: cache_dir / f"yahoo_{symbol}_{start}_{end}.csv" for symbol in symbols}
    missing = {symbol: path for symbol, path in paths.items() if not path.exists()}
    if missing:
        download_yahoo(missing, start, end, cache_dir)
    tables, timestamps = {}, {}
    for symbol, path in paths.items():
        stamp, csv_bytes = path.read_bytes().split(b"\n", 1)
        prefix = b"# fetched_at="
        if not stamp.startswith(prefix):
            raise ValueError(f"Missing cache timestamp in {path.name}.")
        timestamps[symbol] = datetime.fromisoformat(stamp[len(prefix):].decode("ascii"))
        tables[symbol] = pd.read_csv(BytesIO(csv_bytes))
    return tables, timestamps
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    distributions: np.ndarray
    returns: np.ndarray
    bill_returns: np.ndarray


def prepare_market(raw_tables, universe, regime_ticker, bill_ticker):
    tables = {}
    for ticker, raw in raw_tables.items():
        dates = pd.to_datetime(raw["Date"].str[:10], format="%Y-%m-%d")
        table = raw.set_index(pd.DatetimeIndex(dates)).sort_index()
        if not table.index.is_unique:
            raise ValueError(f"Duplicate daily bars for {ticker}.")
        tables[ticker] = table

    dates = tables[regime_ticker].index
    if len(dates) < 2 or (dates[1:] - dates[:-1]).max() > pd.Timedelta(days=7):
        raise ValueError("The exchange calendar has missing data.")
    series = []
    for ticker in [*universe, bill_ticker]:
        table = tables[ticker].reindex(dates)
        prices = table[["Open", "Close"]].to_numpy(dtype=float)
        distributions = table["Dividends"].to_numpy(dtype=float, copy=True)
        if "Capital Gains" in table:
            distributions += table["Capital Gains"].to_numpy(dtype=float)
        if (not np.isfinite(prices).all() or np.any(prices <= 0)
                or not np.isfinite(distributions).all() or np.any(distributions < 0)):
            raise ValueError(f"Missing or invalid prices or distributions for {ticker}.")
        series.append((prices, distributions))

    opens = np.column_stack([prices[:, 0] for prices, _ in series])
    closes = np.column_stack([prices[:, 1] for prices, _ in series])
    distributions = np.column_stack([payouts for _, payouts in series])
    returns = np.full(closes.shape, np.nan)
    # O/H/L/C and distributions already share Yahoo's split-normalized units.
    returns[1:] = (closes[1:] + distributions[1:]) / closes[:-1] - 1.0
    return Market(dates, opens[:, :-1], closes[:, :-1], distributions[:, :-1],
                  returns[:, :-1], returns[:, -1])


def fit_regimes(spy_returns, min_observations):
    model = MarkovRegression(100 * spy_returns, k_regimes=2, trend="n",
                             switching_variance=True)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", RuntimeWarning)
            result = model.fit(disp=False, maxiter=100, cov_type="none")
    except (ValueError, np.linalg.LinAlgError, FloatingPointError):
        return None
    if not result.mle_retvals["converged"] or not np.isfinite(result.params).all():
        return None

    order = np.argsort(result.params[model.parameters["variance"]])
    # statsmodels indexes transitions as [next, previous, time].
    transition = result.regime_transition[:, :, 0].T[np.ix_(order, order)]
    filtered = np.asarray(result.filtered_marginal_probabilities)[-1, order]
    smoothed = np.asarray(result.smoothed_marginal_probabilities)[:, order]
    if (not np.isfinite(transition).all() or not np.isfinite(filtered).all()
            or not np.isfinite(smoothed).all() or np.any(smoothed.sum(axis=0) < min_observations)):
        return None
    return transition, filtered, smoothed


def sample_paths(history, regimes, rng, path_count, horizon):
    # Use common random numbers across specifications for the same signal date.
    start_draw = rng.random(path_count)
    transition_draws = rng.random((horizon, path_count))
    return_draws = rng.random((horizon, path_count))
    if regimes is None:
        rows = (return_draws * len(history)).astype(int)
    else:
        transition, filtered, smoothed = regimes
        cdf = np.cumsum(smoothed, axis=0)
        cdf /= cdf[-1]
        state = (start_draw >= filtered[0]).astype(int)
        rows = np.empty((horizon, path_count), dtype=int)
        for step in range(horizon):
            state = (transition_draws[step] >= transition[state, 0]).astype(int)
            for regime in range(2):
                mask = state == regime
                rows[step, mask] = np.searchsorted(cdf[:, regime], return_draws[step, mask],
                                                     side="right")
    return np.prod(1.0 + history[rows], axis=0) - 1.0


def minimize_cvar(scenarios, confidence, max_weight):
    path_count, n_assets = scenarios.shape
    # Variables are asset weights, the VaR cutoff and one excess loss per path.
    objective = np.r_[np.zeros(n_assets), 1.0,
                      np.full(path_count, 1.0 / (path_count * (1.0 - confidence)))]
    excess_constraints = hstack((csr_matrix(-scenarios),
                                 csr_matrix(-np.ones((path_count, 1))),
                                 -eye(path_count)), format="csr")
    budget = csr_matrix(np.r_[np.ones(n_assets), np.zeros(path_count + 1)][None, :])
    solution = linprog(objective, A_ub=excess_constraints, b_ub=np.zeros(path_count),
                       A_eq=budget, b_eq=[1.0], method="highs",
                       bounds=[(0, max_weight)] * n_assets + [(None, None)]
                       + [(0, None)] * path_count)
    if not solution.success:
        raise RuntimeError(f"CVaR optimization failed: {solution.message}")
    weights = np.maximum(solution.x[:n_assets], 0.0)
    return weights / weights.sum()


def monthly_targets(returns, dates, fills, config, use_regimes=True):
    targets = {}
    fallbacks = 0
    regime_column = config["universe"].index(config["regime_ticker"])
    for fill in fills:
        signal = fill - config["signal_lag_sessions"]
        left = signal + 1 - config["lookback_sessions"]
        if left < 1 or signal >= len(returns):
            raise ValueError("Missing history for a scheduled signal.")
        history = returns[left:signal + 1]
        regime_fit = None
        if use_regimes:
            regime_fit = fit_regimes(history[:, regime_column], config["min_regime_observations"])
            fallbacks += int(regime_fit is None)
        rng = np.random.default_rng([config["random_seed"], dates[signal].toordinal()])
        scenarios = sample_paths(history, regime_fit, rng, config["scenario_count"],
                                 config["scenario_horizon_sessions"])
        targets[fill] = minimize_cvar(scenarios, config["confidence"], config["max_weight"])
    return targets, fallbacks


def trade_at_open(positions, cash, opens, weights, commission, slippage):
    marked = positions * opens
    opening_value = marked.sum() + cash
    buy_multiplier = (1 + commission) * (1 + slippage)
    sell_multiplier = (1 - commission) * (1 - slippage)

    def budget_gap(target_value):
        delta = target_value * weights - marked
        purchases = np.maximum(delta, 0).sum()
        sales = np.maximum(-delta, 0).sum()
        return purchases * buy_multiplier - sales * sell_multiplier - cash

    # Finance the target using current cash and proceeds net of sell friction.
    investable = brentq(budget_gap, 0.0, opening_value * (1 + 1e-12))
    delta = investable * weights - marked
    delta[np.abs(delta) <= opening_value * 1e-10] = 0.0
    sells = np.minimum(delta, 0.0)
    buys = np.maximum(delta, 0.0)
    available = cash - sells.sum() * sell_multiplier
    purchase_cost = buys.sum() * buy_multiplier
    if purchase_cost > available:
        buys *= available / purchase_cost
    remaining_cash = max(0.0, available - buys.sum() * buy_multiplier)
    traded = buys - sells
    next_positions = (marked + buys + sells) / opens
    if not np.isfinite(remaining_cash) or np.any(next_positions < 0):
        raise RuntimeError("Invalid opening fill.")
    turnover = float(traded.sum() / opening_value)
    return next_positions, remaining_cash, turnover, int(np.count_nonzero(traded))


def backtest(market, targets, config, start, stop):
    cash = previous_value = float(config["initial_value"])
    positions = np.zeros(market.opens.shape[1])
    commission = config["commission_bps"] / 10_000
    slippage = config["slippage_bps"] / 10_000
    rows = []
    for i in range(start, stop):
        # The prior close's owners earn today's ex-date distribution. Credit it
        # after the open so it cannot finance the same open's purchases.
        distribution = float(positions @ market.distributions[i])
        turnover, n_trades = 0.0, 0
        if i in targets:
            positions, cash, turnover, n_trades = trade_at_open(
                positions, cash, market.opens[i], targets[i], commission, slippage,
            )
        cash += distribution
        value = float(positions @ market.closes[i] + cash)
        if not np.isfinite(value) or value <= 0 or cash < 0:
            raise RuntimeError(f"Invalid cash or portfolio value on {market.dates[i]:%Y-%m-%d}.")
        rows.append((value / previous_value - 1, turnover, n_trades))
        previous_value = value
    daily_results = pd.DataFrame(rows, index=market.dates[start:stop],
                                 columns=["return", "turnover", "n_trades"])
    daily_results["bill_return"] = market.bill_returns[start:stop]
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["bill_return"].to_numpy()
    curve = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / 252
    scale = np.sqrt(252.0)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(curve[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() / volatility * scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else None,
        "max_drawdown": float((curve / np.maximum.accumulate(curve) - 1.0).min()),
        "total_return": float(curve[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False, sort_keys=True)}", flush=True)


def run_robustness(market, dates, is_fills, config, start, split, default_targets):
    robustness = config["robustness"]
    variants = [
        (f"{key}={value}", {**config, key: value}, True)
        for key in ("lookback_sessions", "confidence") for value in robustness[key]
    ]
    if robustness["include_iid"]:
        variants.append(("iid_no_regimes", config, False))

    print("ROBUSTNESS (IS only)", flush=True)
    for label, variant, use_regimes in variants:
        targets, fallbacks = monthly_targets(market.returns[:split], dates[:split], is_fills,
                                             variant, use_regimes)
        result = metrics(backtest(market, targets, variant, start, split))
        print_metrics(label, {**result, "iid_fallbacks": fallbacks})

    higher_cost = {**config, "commission_bps": robustness["high_cost_commission_bps"],
                   "slippage_bps": robustness["high_cost_slippage_bps"]}
    result = metrics(backtest(market, default_targets, higher_cost, start, split))
    print_metrics("high_cost", result)
    return len(variants) + 1


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    regime = config["regime_ticker"]
    bill = config["risk_free_proxy"]
    if (len(universe) < 2 or len(set(universe)) != len(universe) or regime not in universe
            or bill in universe or not all(symbol.isalpha() and symbol.isupper()
                                            for symbol in [*universe, bill])):
        raise ValueError("Use distinct uppercase ETF symbols and include the regime proxy in the universe.")
    if (config["rebalance"] != "monthly_first_open" or config["signal_lag_sessions"] < 1
            or not 1 / len(universe) <= config["max_weight"] <= 1
            or not 0 < config["confidence"] < 1 or config["initial_value"] <= 0
            or not all(0 <= config[key] < 10_000 for key in ("commission_bps", "slippage_bps"))):
        raise ValueError("Invalid allocation or execution configuration.")

    end_date = pd.Timestamp(config["end_date"])
    end_exclusive = (end_date + pd.Timedelta(days=1)).date().isoformat()
    raw, timestamps = fetch_yahoo([*universe, bill], str(config["data_start"]), end_exclusive)
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False), "
          "ex-date cash distributions handled separately.", flush=True)
    market = prepare_market(raw, universe, regime, bill)
    dates = market.dates
    start = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    split = dates.searchsorted(pd.Timestamp(config["oos_start"]))
    stop = dates.searchsorted(end_date, side="right")
    if not (0 < start < split - 1 and split + 1 < stop
            and end_date - dates[stop - 1] <= pd.Timedelta(days=7)):
        raise ValueError("Invalid backtest coverage or split.")

    month = dates.to_period("M")
    fills = np.flatnonzero(np.r_[False, month[1:] != month[:-1]])
    is_fills = fills[(fills >= start) & (fills < split)]
    oos_fills = fills[(fills >= split) & (fills < stop)]
    targets, is_fallbacks = monthly_targets(market.returns[:split], dates[:split], is_fills, config)
    print_metrics("IS", metrics(backtest(market, targets, config, start, split)))
    variant_count = 1 + run_robustness(market, dates, is_fills, config, start, split, targets)

    oos_targets, oos_fallbacks = monthly_targets(market.returns[:stop], dates[:stop], oos_fills, config)
    targets.update(oos_targets)
    daily_results = backtest(market, targets, config, start, stop)
    eq = np.full(len(universe), 1.0 / len(universe))
    benchmark = backtest(market, dict.fromkeys(targets, eq), config, start, stop)
    oos_day = dates[split]
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": dates[start].date().isoformat(), "end": dates[stop - 1].date().isoformat()},
        "is": metrics(daily_results.loc[daily_results.index < oos_day]),
        "oos": metrics(daily_results.loc[oos_day:]),
        "full": metrics(daily_results),
        "benchmark": metrics(benchmark),
    }
    if results["is"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("Official backtest requires fills in both periods.")
    print_metrics("OOS", results["oos"])
    print_metrics("FULL", results["full"])
    print_metrics("BENCHMARK IS (monthly equal weight)", metrics(benchmark.loc[benchmark.index < oos_day]))
    print_metrics("BENCHMARK OOS (monthly equal weight)", metrics(benchmark.loc[oos_day:]))
    print_metrics("BENCHMARK FULL (monthly equal weight)", results["benchmark"])
    print(f"IID_FALLBACKS: IS={is_fallbacks}/{len(is_fills)}, OOS={oos_fallbacks}/{len(oos_fills)}")
    print(f"PARAM_COMBOS_TRIED: {variant_count}")
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


def stop_on_timeout(_signum, _frame):
    raise TimeoutError("Backtest exceeded the 14-minute runtime limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, stop_on_timeout)
    signal.setitimer(signal.ITIMER_REAL, 14 * 60)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)

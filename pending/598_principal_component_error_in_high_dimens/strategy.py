"""C198: long-only ETF allocation with rolling PCA risk estimation.

Paper: https://arxiv.org/abs/2609.20550
Paper simulation and pathwise estimator (MIT, ideas):
https://github.com/alexbstl/factor_lab_pc_concentration_code
https://github.com/alexbstl/factor_lab_pc_concentration_code/blob/main/notebooks/ex-3_pathwise_formula31_flplot_mono_sharedB.ipynb
Correlation spectrum and Marchenko–Pastur cutoff (BSD-3-Clause, ideas):
https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py
https://skfolio.org/generated/skfolio.moments.DenoiseCovariance.html
https://pypi.org/project/skfolio/
Related research example:
https://www.quantconnect.com/research/18987/portfolio-construction-using-topological-data-analysis/p1
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_FIELDS = ("Open", "Close", "Dividends", "Capital Gains", "Stock Splits")


def extract_prices(download, symbols):
    panels = {}
    for field in PRICE_FIELDS:
        if field == "Capital Gains" and field not in download:
            panels[field] = pd.DataFrame(0.0, index=download.index, columns=symbols)
        else:
            panels[field] = download[field].reindex(columns=symbols)
    return panels


def check_prices(panels, start, end):
    sessions = panels["Open"].index
    if (sessions.empty or not sessions.is_monotonic_increasing
            or sessions.has_duplicates or sessions.min() < start or sessions.max() > end
            or sessions.min() - start > pd.Timedelta(days=4)
            or end - sessions.max() > pd.Timedelta(days=4)):
        raise ValueError("Yahoo session dates do not cover the configured range")
    for field, panel in panels.items():
        values = panel.to_numpy(dtype=float)
        bad = ~np.isfinite(values) | (values < 0)
        if field in ("Open", "Close"):
            bad |= values == 0
        if bad.any():
            first_row, first_col = np.argwhere(bad)[0]
            raise ValueError(
                f"Incomplete {field}: {panel.columns[first_col]} on "
                f"{sessions[first_row].date()}. No prices were imputed."
            )


def load_prices(symbols, start, end):
    cache_key = json.dumps(["yahoo-split-bars-distributions-v2", symbols, str(start), str(end)])
    cache_path = CACHE / f"yahoo_{hashlib.sha256(cache_key.encode()).hexdigest()[:20]}.npz"
    if cache_path.exists():
        with np.load(cache_path, allow_pickle=False) as cached:
            sessions = pd.to_datetime(cached["dates"])
            panels = {
                field: pd.DataFrame(cached[field], index=sessions, columns=symbols)
                for field in PRICE_FIELDS
            }
            fetched_at = cached["fetched_at"].item()
        check_prices(panels, start, end)
        return panels, fetched_at

    CACHE.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=CACHE, prefix="transport_") as transport:
        yf.set_tz_cache_location(transport)
        download = yf.download(
            symbols, start=start.date(), end=(end + pd.Timedelta(days=1)).date(),
            interval="1d", auto_adjust=False, actions=True, repair=False, ignore_tz=True,
            progress=False, threads=6, timeout=10,
        )
    if download is None or download.empty:
        raise RuntimeError("Yahoo returned no bars for the configured symbols")
    panels = extract_prices(download, symbols)
    check_prices(panels, start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # Publish the snapshot and its actual download timestamp together.
    with NamedTemporaryFile(dir=CACHE, suffix=".npz", delete=False) as snapshot:
        temporary_path = Path(snapshot.name)
        try:
            np.savez_compressed(
                snapshot, dates=download.index.to_numpy(dtype="datetime64[ns]"),
                fetched_at=fetched_at, **{field: panel.to_numpy() for field, panel in panels.items()},
            )
            snapshot.flush()
            temporary_path.replace(cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return panels, fetched_at


def total_return_prices(panels):
    opens = panels["Open"]
    closes = panels["Close"]
    distributions = panels["Dividends"] + panels["Capital Gains"]
    # Yahoo OHLC uses a split-normalized share basis. Reinvest distributions at
    # the ex-date open going forward. The current day's close never scales its open.
    units_per_base = (1.0 + distributions / opens).cumprod() / opens.iloc[0]
    return opens * units_per_base, closes * units_per_base


def risk_covariance(window, model):
    observations, dimensions = window.shape
    centered = window - window.mean(axis=0)
    sample = centered.T @ centered / (observations - 1)
    if model["covariance"] == "sample":
        return sample

    volatility = np.sqrt(sample.diagonal())
    if (volatility <= 0).any():
        raise ValueError("Zero volatility in the trailing PCA window")
    scale = np.outer(volatility, volatility)
    eigenvalues, directions = np.linalg.eigh(sample / scale)
    rank = model["max_components"]
    # Average over only the dimension supported by centered observations.
    spectrum_size = min(dimensions, observations - 1)
    bulk = eigenvalues[-spectrum_size:-rank].mean()
    edge = bulk * (1.0 + np.sqrt(dimensions / (observations - 1))) ** 2
    spikes = eigenvalues[-rank:]
    # The edge bounds bulk/spike, the paper's observable error proxy.
    strengths = np.where(spikes > edge, spikes - bulk, 0.0)
    top_directions = directions[:, -rank:]
    systematic = (top_directions * strengths) @ top_directions.T
    specific = np.maximum(1.0 - systematic.diagonal(), 1e-8)
    return (systematic + np.diag(specific)) * scale


def target_weights(window, model):
    covariance = risk_covariance(window, model)
    dimensions = covariance.shape[0]
    equal_weights = np.full(dimensions, 1.0 / dimensions)
    typical_variance = float(np.median(covariance.diagonal()))
    if typical_variance <= 0:
        raise ValueError("No positive risk scale in the trailing window")
    # On the sum-to-one constraint, ridge on weights is a penalty relative to 1/N.
    objective_matrix = covariance / typical_variance + model["equal_weight_penalty"] * np.eye(dimensions)
    cap = model["max_weight"]
    optimum = minimize(
        lambda weights: weights @ objective_matrix @ weights,
        equal_weights,
        jac=lambda weights: 2.0 * (objective_matrix @ weights),
        bounds=[(0.0, cap)] * dimensions,
        constraints={
            "type": "eq",
            "fun": lambda weights: weights.sum() - 1.0,
            "jac": lambda weights: np.ones_like(weights),
        },
        method="SLSQP",
        options={"ftol": 1e-10, "maxiter": 150},
    )
    if (not optimum.success or not np.isclose(optimum.x.sum(), 1.0, rtol=0, atol=1e-9)
            or optimum.x.min() < -1e-9 or optimum.x.max() > cap + 1e-9):
        raise RuntimeError(f"Long-only allocation failed: {optimum.message}")
    weights = np.clip(optimum.x, 0.0, cap)
    return weights / weights.sum()


def rebalance(positions, cash, open_prices, weights, friction):
    current = positions * open_prices
    available = cash + current.sum()
    # Solve for the largest invested value that pays friction on the actual
    # buys and sells. The lower bound always leaves nonnegative cash.
    lower, upper = 0.0, available
    for _ in range(52):
        middle = (lower + upper) / 2.0
        traded = np.abs(middle * weights - current).sum()
        if (middle * weights).sum() + friction * traded <= available:
            lower = middle
        else:
            upper = middle
    desired = lower * weights
    trade_sizes = np.abs(desired - current)
    gross = trade_sizes.sum()
    cash = available - (desired.sum() + friction * gross)
    if cash < 0.0:
        raise RuntimeError("Rebalance exceeded available cash")
    return desired / open_prices, cash, gross / available, int(np.count_nonzero(trade_sizes > 1e-12 * available))


def simulate(opens, closes, start, lag, friction, model=None):
    sessions = closes.index
    first = int(sessions.searchsorted(start))
    close_values = closes.to_numpy()
    open_values = opens.to_numpy()
    # Trailing samples exclude the fill session and contain only known closes.
    features = closes.pct_change(fill_method=None).to_numpy() if model is not None else None
    positions = np.zeros(closes.shape[1])
    cash = previous_value = 1.0
    rows = []
    month = sessions.to_period("M")
    for i in range(first, len(sessions)):
        turnover, trades = 0.0, 0
        if i == first or (model is not None and month[i] != month[i - 1]):
            if model is None:
                weights = np.ones(1)
            else:
                last_signal = i - lag
                first_signal = last_signal - model["lookback_sessions"] + 1
                if first_signal < 1:
                    raise ValueError("Increase warm-up history for the signal lookback and lag")
                weights = target_weights(features[first_signal:last_signal + 1], model)
            positions, cash, turnover, trades = rebalance(
                positions, cash, open_values[i], weights, friction,
            )
        close_value = cash + positions @ close_values[i]
        rows.append((close_value / previous_value - 1.0, turnover, trades))
        previous_value = close_value
    return pd.DataFrame(rows, index=sessions[first:], columns=["return", "turnover", "n_trades"])


def metrics(daily_results, reference, annual_sessions):
    returns = daily_results["return"]
    if len(returns) < 2 or reference.reindex(returns.index).isna().any():
        raise ValueError("Insufficient period data or missing BIL returns")
    growth = np.r_[1.0, (1.0 + returns.to_numpy()).cumprod()]
    excess = returns - reference.reindex(returns.index)
    root_year = np.sqrt(annual_sessions)
    std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (annual_sessions / len(returns)) - 1.0),
        "ann_vol": float(std * root_year),
        "sharpe": float(returns.mean() * root_year / std) if std else None,
        "sharpe_excess": float(excess.mean() * root_year / excess_std) if excess_std else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * annual_sessions),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def check_model(model, dimensions):
    window, rank = model["lookback_sessions"], model["max_components"]
    if not 1 <= rank < min(dimensions, window - 1):
        raise ValueError("PCA rank must leave room for an observable eigenvalue bulk")
    if not 1.0 / dimensions <= model["max_weight"] <= 1.0 or model["equal_weight_penalty"] < 0.0:
        raise ValueError("Infeasible weight cap or negative equal-weight penalty")
    if model["covariance"] not in ("filtered_pca", "sample"):
        raise ValueError("Unknown covariance model")


@threadpool_limits.wrap(limits=1, user_api="blas")
def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe, benchmark, proxy = config["universe"], config["benchmark"], config["risk_free_proxy"]
    symbols = [*universe, benchmark, proxy]
    if len(set(symbols)) != len(symbols):
        raise ValueError("ETF universe, benchmark and BIL proxy must be distinct")
    warmup, start, is_end, end = (pd.Timestamp(config[key]) for key in ("warmup_start", "start", "is_end", "end"))
    lag, annual_sessions = config["signal_lag_sessions"], config["annual_sessions"]
    if not warmup < start < is_end < end or lag < 1 or annual_sessions < 1:
        raise ValueError("Invalid dates, signal lag or annualization basis")
    if min(config["cost_bps"], config["slippage_bps"]) < 0:
        raise ValueError("Cost and slippage must be nonnegative")
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    default_model = config["model"]
    trials = []
    for variant in config["robustness"]:
        overrides = dict(variant)
        name = overrides.pop("name")
        trial_friction = friction * overrides.pop("friction_multiplier", 1)
        if not 0 <= trial_friction < 1 or not overrides.keys() <= default_model.keys():
            raise ValueError(f"Invalid robustness variant: {name}")
        trials.append((name, default_model | overrides, trial_friction))
    for name, model, trial_friction in [("official", default_model, friction), *trials]:
        if not 0 <= trial_friction < 1:
            raise ValueError(f"Invalid total trading friction: {name}")
        check_model(model, len(universe))

    panels, fetched_at = load_prices(symbols, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-normalized OHLC (auto_adjust=False); "
          "forward ex-date distribution reinvestment at open", flush=True)
    opens, closes = total_return_prices(panels)
    reference = closes[proxy].pct_change(fill_method=None)
    first = int(closes.index.searchsorted(start))
    first_date = closes.index[first]
    reference.loc[first_date] = closes[proxy].iloc[first] / opens[proxy].iloc[first] - 1.0
    equity_opens, equity_closes = opens[universe], closes[universe]

    trial_count = 0
    print("ROBUSTNESS (IS only)", flush=True)
    for name, model, trial_friction in trials:
        is_trial = simulate(equity_opens.loc[:is_end], equity_closes.loc[:is_end], start, lag, trial_friction, model)
        trial_count += 1
        print(f"  {name}: {json.dumps(metrics(is_trial, reference.loc[:is_end], annual_sessions), allow_nan=False)}", flush=True)

    daily_results = simulate(equity_opens, equity_closes, start, lag, friction, default_model)
    trial_count += 1
    baseline = simulate(opens[[benchmark]], closes[[benchmark]], start, lag, friction)
    is_days = daily_results.index <= is_end
    result = {
        "strategy": config["strategy"],
        "data_range": [first_date.date().isoformat(), daily_results.index[-1].date().isoformat()],
        "is": metrics(daily_results.loc[is_days], reference, annual_sessions),
        "oos": metrics(daily_results.loc[~is_days], reference, annual_sessions),
        "full": metrics(daily_results, reference, annual_sessions),
        "benchmark": metrics(baseline, reference, annual_sessions),
    }
    if min(result[period]["n_trades"] for period in ("is", "oos")) < 1:
        raise RuntimeError("The default specification needs actual fills in both periods")
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    for key, label in (("is", "IS"), ("oos", "OOS"), ("full", "FULL"), ("benchmark", f"BENCHMARK {benchmark}")):
        print(f"{label}: {json.dumps(result[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

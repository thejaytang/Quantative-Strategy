"""Rolling benchmark-relative variance regret for US sector and diversifier ETFs.

Paper (CC BY 4.0): Yannick Becker, Pascal Halffmann, Anita Schöbel (2024),
Risk management in multi-objective portfolio optimization under uncertainty,
https://arxiv.org/abs/2407.19936
Paper's illustrative inputs (license undetermined, unused):
https://gitlab.cc-asp.fraunhofer.de/beckerya/asset-data-with-regime-specific-risk-values
Related implementations (research references, no code copied):
- skfolio (BSD-3-Clause): https://github.com/skfolio/skfolio
  https://github.com/skfolio/skfolio/blob/main/docs/user_guide/optimization.rst
  https://pypi.org/project/skfolio/
- Quantopian lecture, QuantRocket edition (CC BY 4.0):
  https://www.quantrocket.com/codeload/quant-finance-lectures/quant_finance_lectures/Lecture26-Estimating-Covariance-Matrices.ipynb.html
Data source: Yahoo Finance (finance.yahoo.com via yfinance), daily ETF quotes and distributions.
"""

from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted Open/Close; explicit ex-date distributions"


def required_symbols(config):
    return [*config["universe"], config["benchmark"], config["risk_free_proxy"]]


# --- DATA FETCH (network) ---
def fetch_data(config):
    import yfinance as yf

    symbols = sorted(required_symbols(config))
    key = repr(("daily_actions_v1", symbols, config["data_start"], config["data_end"]))
    cache_dir = Path("data_cache")
    cache_file = cache_dir / f"yahoo_{sha256(key.encode()).hexdigest()[:16]}.csv"

    if cache_file.is_file():
        metadata, payload = cache_file.read_bytes().split(b"\n", 1)
        if not metadata.startswith(b"# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {cache_file}")
        fetched_at = metadata.removeprefix(b"# fetched_at=").decode("ascii")
    else:
        cache_dir.mkdir(exist_ok=True)
        # Keep the downloader's transient metadata outside the reusable snapshot.
        with TemporaryDirectory(dir=cache_dir) as library_cache:
            yf.set_tz_cache_location(library_cache)
            downloaded = yf.download(
                symbols,
                start=config["data_start"].isoformat(),
                end=(config["data_end"] + pd.Timedelta(days=1)).isoformat(),
                interval="1d",
                actions=True,
                auto_adjust=False,
                repair=False,
                ignore_tz=True,
                progress=False,
                threads=4,
                timeout=8,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Preserve the entire yfinance table before any selection or adjustment.
        if downloaded is None or downloaded.empty:
            raise RuntimeError("Yahoo Finance returned no daily quotes")
        check_quotes(downloaded, config)
        payload = downloaded.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as output:
            output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
            output.write(payload)
        Path(output.name).replace(cache_file)

    raw = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def check_quotes(raw, config):
    dates = raw.index
    if raw.empty or not dates.is_monotonic_increasing or not dates.is_unique:
        raise ValueError("Daily quote dates must be nonempty, sorted and unique")
    if (dates[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7)
            or dates[-1] < pd.Timestamp(config["data_end"]) - pd.Timedelta(days=7)):
        raise ValueError("Yahoo quotes do not cover the requested window")
    for field in ("Open", "Close", "Dividends"):
        required = [(field, symbol) for symbol in required_symbols(config)]
        missing = [symbol for column, symbol in required if (column, symbol) not in raw]
        if missing:
            raise ValueError(f"Missing {field} data for {', '.join(missing)}")
        values = raw.loc[:, required]
        invalid = ~np.isfinite(values) | (values < 0 if field == "Dividends" else values <= 0)
        if invalid.to_numpy().any():
            row, column = np.argwhere(invalid.to_numpy())[0]
            raise ValueError(f"Invalid {field} for {required[column][1]} on {dates[row].date()}")


def prepare_prices(raw, config):
    check_quotes(raw, config)
    symbols = required_symbols(config)
    opened = raw["Open"][symbols]
    closed = raw["Close"][symbols]
    distributions = raw["Dividends"][symbols].copy()
    if "Capital Gains" in raw:
        gains = raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)
        if not np.isfinite(gains.to_numpy()).all() or (gains < 0).to_numpy().any():
            raise ValueError("Invalid capital gains distributions")
        distributions += gains
    return opened, closed, distributions


def estimate_scenarios(asset_returns, market_state, config):
    mean = SESSIONS_PER_YEAR * asset_returns.mean(axis=0)
    pooled = SESSIONS_PER_YEAR * np.cov(asset_returns, rowvar=False)
    groups = np.array_split(np.argsort(market_state, kind="stable"), 3)
    shrinkage = config["covariance_shrinkage"]
    covariances = np.stack([
        (1.0 - shrinkage) * SESSIONS_PER_YEAR * np.cov(asset_returns[group], rowvar=False)
        + shrinkage * pooled
        for group in groups
    ])
    return mean, covariances


def bounded_risk_benchmarks(mean, covariances, cap, variance_limit):
    n_assets = len(mean)
    ones = np.ones(n_assets)
    equal = ones / n_assets
    max_return = np.zeros(n_assets)
    max_return[np.argsort(-mean, kind="stable")] = np.clip(
        1.0 - cap * np.arange(n_assets), 0.0, cap
    )
    bounds = [(0.0, cap)] * n_assets
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: ones}
    minimum_risk = []
    benchmarks = []
    for covariance in covariances:
        def variance(w):
            return float(w @ covariance @ w)

        def variance_gradient(w):
            return 2.0 * (covariance @ w)

        low = minimize(
            variance, equal, jac=variance_gradient, method="SLSQP", bounds=bounds,
            constraints=[budget], options={"ftol": 1e-11},
        )
        if not low.success:
            raise RuntimeError(f"Minimum-variance scenario solve failed: {low.message}")
        minimum_risk.append(low.x)
        if variance(low.x) >= variance_limit - 1e-10:
            # Use the feasible portfolio closest to the paper's risk ceiling.
            reference = low.x
        elif variance(max_return) <= variance_limit:
            reference = max_return
        else:
            risk_limit = {
                "type": "ineq",
                "fun": lambda w: variance_limit - variance(w),
                "jac": lambda w: -variance_gradient(w),
            }
            result = minimize(
                lambda w: -mean @ w, low.x, jac=lambda w: -mean, method="SLSQP",
                bounds=bounds, constraints=[budget, risk_limit], options={"ftol": 1e-11},
            )
            if not result.success or variance(result.x) > variance_limit + 1e-8:
                raise RuntimeError(f"Bounded-risk benchmark solve failed: {result.message}")
            reference = result.x
        benchmarks.append(reference)
    return np.stack(benchmarks), [equal, max_return, *minimum_risk]


def target_weights(mean, covariances, config):
    cap = config["max_weight"]
    penalty = config["regret_penalty"]
    benchmarks, starts = bounded_risk_benchmarks(
        mean, covariances, cap, config["benchmark_variance_limit"]
    )
    reference = np.einsum("si,sij,sj->s", benchmarks, covariances, benchmarks)

    def variance_gap(w):
        return np.einsum("i,sij,j->s", w, covariances, w) - reference

    def epigraph(x):
        gap = variance_gap(x[:-1])
        return np.concatenate([x[-1] - gap, x[-1] + gap])

    def epigraph_gradient(x):
        gradient = 2.0 * (covariances @ x[:-1])
        signed = np.vstack([-gradient, gradient])
        return np.column_stack([signed, np.ones(len(signed))])

    n_assets = len(mean)
    objective = np.r_[-mean, penalty]
    bounds = [(0.0, cap)] * n_assets + [(0.0, None)]
    constraints = [
        {"type": "eq", "fun": lambda x: x[:-1].sum() - 1.0,
         "jac": lambda x: np.r_[np.ones(n_assets), 0.0]},
        {"type": "ineq", "fun": epigraph, "jac": epigraph_gradient},
    ]
    solutions = []
    for start in [*starts, *benchmarks]:
        initial = np.r_[start, np.abs(variance_gap(start)).max()]
        result = minimize(
            lambda x: objective @ x, initial, jac=lambda x: objective, method="SLSQP",
            bounds=bounds, constraints=constraints, options={"ftol": 1e-10},
        )
        if (result.success and epigraph(result.x).min() >= -1e-8
                and abs(result.x[:-1].sum() - 1.0) <= 1e-8):
            solutions.append(result.x[:-1])
    if not solutions:
        raise RuntimeError("All starts of the variance-regret solve failed")
    return min(solutions, key=lambda w: penalty * np.abs(variance_gap(w)).max() - mean @ w)


def close_returns(closed, distributions):
    return (closed + distributions).div(closed.shift(1)).sub(1.0)


def monthly_targets(prices, config):
    _, closed, distributions = prices
    returns = close_returns(closed, distributions)
    assets = returns[config["universe"]].to_numpy()
    market = returns[config["benchmark"]]
    # The state for a historical return dated s ends at the close of s-1.
    state = (
        np.log1p(market).rolling(config["regime_lookback"]).sum().shift(1).to_numpy()
    )
    dates = closed.index
    months = dates.to_period("M")
    lookback = config["lookback"]
    lag = config["lag_sessions"]
    start = int(dates.searchsorted(pd.Timestamp(config["backtest_start"])))
    for execution in range(start, len(dates)):
        signal = execution - lag
        if signal < lookback + config["regime_lookback"]:
            continue
        if months[signal] == months[signal + 1]:
            continue
        window = slice(signal + 1 - lookback, signal + 1)
        mean, covariances = estimate_scenarios(assets[window], state[window], config)
        yield execution, target_weights(mean, covariances, config)


def rebalance(opening_positions, opening_value, target, friction):
    # The lower bracket always funds both gross legs and their costs.
    lower, upper = 0.0, opening_value / target.sum()
    for _ in range(50):
        trial = (lower + upper) / 2.0
        desired = trial * target
        spent = desired.sum() + friction * np.abs(desired - opening_positions).sum()
        if spent <= opening_value:
            lower = trial
        else:
            upper = trial
    positions = lower * target
    change = np.abs(positions - opening_positions)
    remaining = opening_value - (positions.sum() + friction * change.sum())
    if remaining < 0.0:
        raise RuntimeError("Rebalance exceeds available cash")
    trades = int(np.count_nonzero(change > 1e-8 * opening_value))
    return positions, remaining, change.sum() / opening_value, trades


def backtest(prices, config):
    opened, closed, distributions = prices
    symbols = config["universe"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    targets = dict(monthly_targets(prices, config))
    if not targets:
        raise ValueError("No scheduled rebalances with sufficient warm-up")
    opening = opened[symbols].to_numpy()
    closing = closed[symbols].to_numpy()
    payouts = distributions[symbols].to_numpy()
    start = min(targets)
    positions = np.zeros(len(symbols))
    cash, previous_value = 1.0, 1.0
    records = []
    for day in range(start, len(closed)):
        prior_close = closing[day - 1]
        dividend_cash = positions @ (payouts[day] / prior_close)
        positions = positions * (opening[day] / prior_close)
        opening_value = positions.sum() + cash
        turnover, trades = 0.0, 0
        if day in targets:
            positions, cash, turnover, trades = rebalance(
                positions, opening_value, targets[day], friction
            )
        positions = positions * (closing[day] / opening[day])
        cash += dividend_cash
        value = positions.sum() + cash
        records.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(
        records, index=closed.index[start:], columns=["return", "turnover", "n_trades"]
    )


def benchmark_results(prices, dates, config):
    opened, closed, distributions = prices
    symbol, proxy = config["benchmark"], config["risk_free_proxy"]
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10_000.0
    returns = close_returns(closed[[symbol, proxy]], distributions[[symbol, proxy]])
    returns = returns.loc[dates].copy()
    first = dates[0]
    returns.loc[first] = closed.loc[first, [symbol, proxy]] / opened.loc[first, [symbol, proxy]] - 1.0
    returns.loc[first, symbol] = (1.0 + returns.loc[first, symbol]) / (1.0 + friction) - 1.0
    benchmark = pd.DataFrame({"return": returns[symbol], "turnover": 0.0, "n_trades": 0})
    benchmark.loc[first, ["turnover", "n_trades"]] = [1.0 / (1.0 + friction), 1]
    return benchmark, returns[proxy]


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("A reporting period needs at least two trading sessions")
    growth = (1.0 + returns).cumprod().to_numpy()
    peaks = np.maximum.accumulate(np.r_[1.0, growth])[1:]
    excess = returns - risk_free.loc[returns.index]
    deviation, excess_deviation = returns.std(), excess.std()
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(deviation * annualizer),
        "sharpe": float(annualizer * returns.mean() / deviation) if deviation > 0 else None,
        "sharpe_excess": (
            float(annualizer * excess.mean() / excess_deviation) if excess_deviation > 0 else None
        ),
        "max_drawdown": float(np.min(growth / peaks - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def validate_model(config):
    n_assets = len(config["universe"])
    symbols = required_symbols(config)
    if n_assets < 2 or len(symbols) != len(set(symbols)):
        raise ValueError("Use distinct symbols and at least two portfolio ETFs")
    if not 1.0 / n_assets <= config["max_weight"] <= 1.0:
        raise ValueError("Infeasible allocation cap")
    if (config["lookback"] < 6 or config["regime_lookback"] < 1
            or config["lag_sessions"] < 1 or not 0.0 <= config["covariance_shrinkage"] <= 1.0
            or config["benchmark_variance_limit"] <= 0.0 or config["regret_penalty"] <= 0.0):
        raise ValueError("Invalid model parameters")
    if min(config["cost_bps"], config["slippage_bps"]) < 0 or (
        config["cost_bps"] + config["slippage_bps"] >= 10_000
    ):
        raise ValueError("Invalid transaction friction")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if not config["data_start"] < config["backtest_start"] < config["oos_start"] <= config["data_end"]:
        raise ValueError("Invalid data, backtest or split dates")
    variants = config["robustness"]
    validate_model(config)
    raw, fetched_at = fetch_data(config)
    prices = prepare_prices(raw, config)
    split = pd.Timestamp(config["oos_start"])
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    print("ROBUSTNESS (IS only)", flush=True)

    is_prices = tuple(table.loc[table.index < split] for table in prices)
    for variant in variants:
        settings = config | {key: value for key, value in variant.items() if key != "name"}
        validate_model(settings)
        daily = backtest(is_prices, settings)
        _, risk_free = benchmark_results(is_prices, daily.index, settings)
        print(f"  {variant['name']}: {json.dumps(metrics(daily, risk_free), allow_nan=False)}", flush=True)
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")

    daily = backtest(prices, config)
    benchmark, risk_free = benchmark_results(prices, daily.index, config)
    sample = {
        "is": daily.loc[daily.index < split],
        "oos": daily.loc[daily.index >= split],
        "full": daily,
    }
    periods = {name: metrics(period, risk_free) for name, period in sample.items()}
    benchmark_metrics = metrics(benchmark, risk_free)
    print(f"IS ends {sample['is'].index[-1].date()}, OOS starts {sample['oos'].index[0].date()}")
    for name, result in periods.items():
        print(f"{name.upper()}: {json.dumps(result, allow_nan=False)}")
    print(f"BENCHMARK ({config['benchmark']}): {json.dumps(benchmark_metrics, allow_nan=False)}")
    results = {
        "strategy": config["strategy"],
        "data_range": [str(daily.index[0].date()), str(daily.index[-1].date())],
        **periods,
        "benchmark": benchmark_metrics,
    }
    print(f"RESULTS_JSON: {json.dumps(results, allow_nan=False)}")


if __name__ == "__main__":
    main()

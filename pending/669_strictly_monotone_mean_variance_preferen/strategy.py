"""Monthly cross-asset allocation with strictly monotone mean-variance utility.

Paper: https://arxiv.org/abs/2412.13523
Full text: https://arxiv.org/html/2412.13523v3
Related modeling references, with no copied code:
PyPortfolioOpt (MIT)
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_semivariance.py
https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/LICENSE
Riskfolio-Lib (BSD 3-Clause)
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py
https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.optimize import brentq, minimize


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_ADJUSTMENT = "yfinance auto_adjust=True, total-return adjusted daily Open and Close"
SESSIONS_PER_YEAR = 252


def check_prices(prices, tickers, data_start, end):
    columns = pd.MultiIndex.from_product([["Open", "Close"], tickers])
    prices = prices.reindex(columns=columns).sort_index()
    if (
        prices.empty
        or prices.index.has_duplicates
        or prices.index[0] < data_start
        or prices.index[0] > data_start + pd.Timedelta(days=5)
        or prices.index[-1] > end
        or prices.index[-1] < end - pd.Timedelta(days=5)
    ):
        raise ValueError("Adjusted price dates do not span the configured range.")
    values = prices.to_numpy(dtype=float)
    invalid = (~np.isfinite(values) | (values <= 0)).any(axis=0)
    if invalid.any():
        raise ValueError(f"Incomplete adjusted bars: {list(prices.columns[invalid])}")
    return prices


def download_prices(tickers, data_start, end):
    with TemporaryDirectory(dir=CACHE, prefix="yf-session-") as session_dir:
        yf.set_tz_cache_location(session_dir)
        for threaded in (True, False):
            prices = yf.download(
                tickers,
                start=data_start.date().isoformat(),
                end=(end + pd.Timedelta(days=1)).date().isoformat(),
                interval="1d",
                auto_adjust=True,
                actions=False,
                group_by="column",
                multi_level_index=True,
                ignore_tz=True,
                keepna=True,
                threads=threaded,
                progress=False,
                timeout=10,
            )
            try:
                return check_prices(prices, tickers, data_start, end)
            except ValueError as error:
                if not threaded:
                    raise RuntimeError("Could not obtain complete yfinance bars.") from error
                print(f"PRICE_DOWNLOAD_RETRY: {error}", flush=True)


def load_prices(tickers, data_start, end):
    CACHE.mkdir(exist_ok=True)
    key = f"{PRICE_ADJUSTMENT}:{data_start.date()}:{end.date()}:{','.join(tickers)}"
    digest = hashlib.sha256(key.encode()).hexdigest()[:16]
    path = CACHE / f"yfinance_adjusted_open_close_{digest}.csv"
    if path.is_file():
        with path.open(encoding="utf-8") as stream:
            fetched_at = stream.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
        return check_prices(prices, tickers, data_start, end), fetched_at

    prices = download_prices(tickers, data_start, end)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(fetched_at + "\n")
            prices.to_csv(stream, index_label="Date")
            stream.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def utility(weights, scenarios, theta, zeta, objective):
    """Evaluate the profiled utility and its gradient in the units of scenarios."""
    payoffs = scenarios @ weights
    mean_payoff = payoffs.mean()
    if objective == "mv":
        centered = payoffs - mean_payoff
        value = mean_payoff - 0.5 * theta * np.mean(centered**2)
        density = 1.0 - theta * centered
        return value, density @ scenarios / len(payoffs), False

    # The first consistent cutoff uses exactly the scenarios below it.
    ordered = np.sort(payoffs)
    counts = np.arange(1, len(payoffs) + 1)
    remaining_mass = 1.0 - zeta
    candidates = (np.cumsum(ordered) + len(payoffs) * remaining_mass / theta) / counts
    consistent = np.flatnonzero(candidates[:-1] <= ordered[1:])
    cutoff = candidates[consistent[0]] if consistent.size else candidates[-1]
    gaps = np.maximum(cutoff - payoffs, 0.0)
    density = zeta + theta * gaps

    value = zeta * mean_payoff + remaining_mass * cutoff - 0.5 * theta * np.mean(gaps**2)
    gradient = density @ scenarios / len(payoffs)
    floor_binding = bool(ordered[-1] > cutoff + 1e-9)
    return value, gradient, floor_binding


def choose_weights(scenarios, theta, zeta, max_weights, initial_weights, objective):
    # Percentage units improve conditioning. Divide theta by 100 for the same preference.
    scaled = 100.0 * scenarios
    penalty = theta / 100.0

    def loss(weights):
        value, gradient, _ = utility(weights, scaled, penalty, zeta, objective)
        return -value, -gradient

    budget = {
        "type": "eq",
        "fun": lambda weights: weights.sum() - 1.0,
        "jac": lambda weights: np.ones_like(weights),
    }
    solution = minimize(
        loss,
        initial_weights,
        jac=True,
        method="SLSQP",
        bounds=[(0.0, cap) for cap in max_weights],
        constraints=[budget],
        options={"ftol": 1e-12, "maxiter": 150},
    )
    if not solution.success or abs(solution.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Portfolio optimization failed: {solution.message}")
    weights = np.clip(solution.x, 0.0, max_weights)
    weights /= weights.sum()
    _, _, floor_binding = utility(weights, scaled, penalty, zeta, objective)
    return weights, floor_binding


def scheduled_targets(closes, start_row, config, objective="smmv"):
    lag = config["lag_sessions"]
    lookback = config["lookback_sessions"]
    horizon = config["horizon_sessions"]
    close_values = closes.to_numpy()
    month_ids = closes.index.to_period("M")
    month_end_rows = np.flatnonzero(month_ids[1:] != month_ids[:-1])

    max_weights = np.full(closes.shape[1], config["risky_asset_cap"])
    bill_column = closes.columns.get_loc(config["risk_free"])
    max_weights[bill_column] = 1.0
    initial_weights = np.zeros_like(max_weights)
    initial_weights[bill_column] = 1.0

    targets = {}
    floor_binding_count = 0
    for signal_row in month_end_rows:
        fill_row = signal_row + lag
        if not start_row <= fill_row < len(closes):
            continue
        stop = signal_row + 1
        first = stop - lookback
        if first < horizon:
            raise ValueError(f"Insufficient warmup at {closes.index[signal_row].date()}.")
        scenarios = close_values[first:stop] / close_values[first - horizon:stop - horizon] - 1.0
        try:
            targets[fill_row], floor_binding = choose_weights(
                scenarios, config["theta"], config["zeta"], max_weights, initial_weights, objective
            )
        except RuntimeError as error:
            raise RuntimeError(f"Signal failed on {closes.index[signal_row].date()}: {error}") from error
        floor_binding_count += floor_binding
    if not targets:
        raise ValueError("No monthly targets fall in the evaluation window.")
    return targets, floor_binding_count


def rebalance(positions, cash, weights, cost_rate, slippage_rate):
    """Trade open-dollar amounts, allowing the target to absorb both frictions."""
    open_value = positions.sum() + cash
    friction = cost_rate + slippage_rate
    current_weights = positions / open_value

    def funding_gap(remaining_fraction):
        changes = remaining_fraction * weights - current_weights
        return remaining_fraction + friction * np.abs(changes).sum() - 1.0

    # Solve for the fraction of open value left after fees on the resulting trades.
    remaining_fraction = brentq(funding_gap, 0.0, 1.0, xtol=1e-14)
    changes = open_value * remaining_fraction * weights - positions
    sells = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    available = cash + sells.sum() * (1.0 - friction)
    buy_total = buys.sum()
    if buy_total > 0.0:
        buys *= min(1.0, available / ((1.0 + friction) * buy_total))
    cash = available - (1.0 + friction) * buys.sum()
    if cash < -1e-12 * open_value:
        raise ArithmeticError("Buy funding exceeds available cash.")

    traded = buys + sells
    turnover = float(traded.sum() / open_value)
    n_trades = int(np.count_nonzero(traded > open_value * 1e-8))
    return positions - sells + buys, max(0.0, cash), turnover, n_trades


def simulate(prices, start_row, targets, config):
    opens = prices["Open"].to_numpy()
    closes = prices["Close"].to_numpy()
    cost_rate = config["cost_bps"] / 10_000.0
    slippage_rate = config["slippage_bps"] / 10_000.0
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    rows = []
    for row in range(start_row, len(prices)):
        if row > start_row:
            positions *= opens[row] / closes[row - 1]
        turnover = 0.0
        n_trades = 0
        if row in targets:
            positions, cash, turnover, n_trades = rebalance(
                positions, cash, targets[row], cost_rate, slippage_rate
            )
        positions *= closes[row] / opens[row]
        close_value = cash + positions.sum()
        rows.append((close_value / previous_value - 1.0, turnover, n_trades))
        previous_value = close_value
    return pd.DataFrame(rows, index=prices.index[start_row:], columns=["return", "turnover", "n_trades"])


def bill_returns(prices, start_row, ticker):
    closes = prices["Close"][ticker]
    returns = closes.pct_change(fill_method=None).iloc[start_row:].copy()
    returns.iloc[0] = closes.iloc[start_row] / prices["Open"][ticker].iloc[start_row] - 1.0
    return returns


def metrics(daily_results, bills):
    returns = daily_results["return"]
    compounded = (1.0 + returns).cumprod()
    peak = compounded.cummax().clip(lower=1.0)
    years = len(returns) / SESSIONS_PER_YEAR
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess = returns - bills.loc[returns.index]
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(compounded.iloc[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": (
            float(annualizer * excess.mean() / excess_volatility) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((compounded / peak - 1.0).min()),
        "total_return": float(compounded.iloc[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, bills, is_end):
    is_rows = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[is_rows], bills),
        "oos": metrics(daily_results.loc[~is_rows], bills),
        "full": metrics(daily_results, bills),
    }


def run_robustness(prices, start_row, bills, config, official_targets, official_floor_count):
    variants = config["robustness"]
    print("ROBUSTNESS IS ONLY", flush=True)
    trials = 1
    for parameter in ("theta", "zeta"):
        for value in variants[parameter]:
            alternative = {**config, parameter: value}
            targets, floor_count = scheduled_targets(prices["Close"], start_row, alternative)
            daily_results = simulate(prices, start_row, targets, alternative)
            report = {**metrics(daily_results, bills), "floor_binding_signals": floor_count}
            print(f"{parameter}={value:g} {json.dumps(report, allow_nan=False)}")
            trials += 1

    multiplier = variants["friction_multiplier"]
    higher_friction = {
        **config,
        "cost_bps": config["cost_bps"] * multiplier,
        "slippage_bps": config["slippage_bps"] * multiplier,
    }
    daily_results = simulate(prices, start_row, official_targets, higher_friction)
    report = {**metrics(daily_results, bills), "floor_binding_signals": official_floor_count}
    print(f"friction_x{multiplier:g} {json.dumps(report, allow_nan=False)}")

    mv_targets, _ = scheduled_targets(prices["Close"], start_row, config, objective="mv")
    mv_daily = simulate(prices, start_row, mv_targets, config)
    print("mean_variance " + json.dumps(metrics(mv_daily, bills), allow_nan=False))
    return trials + 2


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    tickers = config["universe"]
    data_start, start, is_end, end = (
        pd.Timestamp(config[field]) for field in ("data_start", "start", "is_end", "end")
    )
    if not data_start < start < is_end < end:
        raise ValueError("Require data_start < start < is_end < end.")
    if config["lag_sessions"] < 1 or min(config["lookback_sessions"], config["horizon_sessions"]) < 1:
        raise ValueError("Lookback, horizon and execution lag must be positive.")
    if not (config["theta"] > 0 and 0 < config["zeta"] < 1 and 0 < config["risky_asset_cap"] <= 1):
        raise ValueError("Invalid preference parameters or risky asset cap.")
    if len(set(tickers)) != len(tickers) or not {config["benchmark"], config["risk_free"]} <= set(tickers):
        raise ValueError("Use distinct universe symbols, including the benchmark and cash proxy.")
    friction_bps = config["cost_bps"] + config["slippage_bps"]
    multiplier = config["robustness"]["friction_multiplier"]
    if min(config["cost_bps"], config["slippage_bps"]) < 0 or not 0 <= friction_bps * multiplier < 10_000:
        raise ValueError("Invalid execution friction.")

    prices, fetched_at = load_prices(tickers, data_start, end)
    start_row = prices.index.searchsorted(start)
    is_prices = prices.loc[:is_end]
    if len(is_prices) - start_row < 2 or len(prices) - len(is_prices) < 2:
        raise ValueError("Both IS and OOS must contain scored sessions.")
    bills = bill_returns(prices, start_row, config["risk_free"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    is_targets, is_floor_count = scheduled_targets(is_prices["Close"], start_row, config)
    is_daily = simulate(is_prices, start_row, is_targets, config)
    trials = run_robustness(is_prices, start_row, bills.loc[:is_end], config, is_targets, is_floor_count)

    targets, floor_count = scheduled_targets(prices["Close"], start_row, config)
    daily_results = simulate(prices, start_row, targets, config)
    pd.testing.assert_frame_equal(daily_results.loc[:is_end], is_daily, check_exact=True)
    print(
        f"LOOK_AHEAD_CHECK: IS prefix match, close-to-open lag {config['lag_sessions']} session(s), "
        "no macro releases, total-return ratios, IS-only robustness"
    )
    print(f"SMMV_FLOOR_BINDING_SIGNALS: IS {is_floor_count}/{len(is_targets)}, FULL {floor_count}/{len(targets)}")

    benchmark_weights = np.zeros(len(tickers))
    benchmark_weights[tickers.index(config["benchmark"])] = 1.0
    benchmark_daily = simulate(prices, start_row, {start_row: benchmark_weights}, config)
    official = period_metrics(daily_results, bills, is_end)
    benchmark = period_metrics(benchmark_daily, bills, is_end)
    if any(official[period]["n_trades"] <= 0 for period in ("is", "oos")):
        raise RuntimeError("The official path must have simulated trades in both scored periods.")
    payload = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
            "is_end": daily_results.loc[:is_end].index[-1].date().isoformat(),
            "oos_start": daily_results.loc[daily_results.index > is_end].index[0].date().isoformat(),
        },
        **official,
        "benchmark": {"ticker": config["benchmark"], **benchmark},
    }
    for period, values in official.items():
        print(f"{period.upper()}: {json.dumps(values, allow_nan=False)}")
        print(f"BENCHMARK {config['benchmark']} {period.upper()}: {json.dumps(benchmark[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False), flush=True)


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

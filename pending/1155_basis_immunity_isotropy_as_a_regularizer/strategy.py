"""Isotropy-regularized long/short sector trend research.

Paper: Basis Immunity: Isotropy as a Regularizer for Uncertainty,
Florent Segonne, 2025. https://arxiv.org/abs/2511.13334
Paper license: arXiv non-exclusive distribution license.
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance.
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance
Related implementations, read for comparison; no reference code copied:
- Quant Buffet (no open-source license identified):
  https://quantbuffet.com/en/strategies/basis-immunity-isotropy-as-a-regularizer-for-uncertainty
- PyPortfolioOpt (MIT): https://pypi.org/project/pyportfolioopt/
  https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/risk_models.html
- uncorbets (MIT): https://github.com/Reckziegel/uncorbets
"""

import io
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize


# --- DATA FETCH (network) ---
import yfinance as yf


def load_raw_bars(symbols, data_start, end_exclusive):
    """Return the untouched yfinance table and its snapshot timestamp."""
    cache_root = Path("data_cache")
    cache_root.mkdir(exist_ok=True)
    path = cache_root / f"yahoo_{data_start}_{end_exclusive}_{'-'.join(symbols)}.csv"
    header = b"# fetched_at="
    if path.is_file():
        with path.open("rb") as snapshot:
            first_line = snapshot.readline()
            if not first_line.startswith(header):
                raise ValueError(f"Missing fetch timestamp in {path}")
            stamp = first_line.removeprefix(header).decode("ascii").strip()
            datetime.fromisoformat(stamp)
            csv_bytes = snapshot.read()
    else:
        with TemporaryDirectory(dir=cache_root) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            raw_bars = yf.download(
                symbols, start=data_start, end=end_exclusive, interval="1d",
                group_by="ticker", auto_adjust=False, actions=True, repair=False,
                ignore_tz=True, threads=4, timeout=15, progress=False,
            )
        missing = [
            symbol for symbol in symbols
            if (symbol, "Open") not in raw_bars or raw_bars[symbol]["Open"].dropna().empty
        ]
        if missing:
            raise RuntimeError(f"Yahoo Finance returned no daily bars for {', '.join(missing)}")
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw_bars.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_root, suffix=".tmp", delete=False) as snapshot:
            snapshot.write(header + stamp.encode("ascii") + b"\n")
            snapshot.write(csv_bytes)
        Path(snapshot.name).replace(path)

    bars = pd.read_csv(io.BytesIO(csv_bytes), header=[0, 1], index_col=0, parse_dates=True)
    return bars, stamp


# --- END DATA FETCH ---

SESSIONS_PER_YEAR = 252
BPS = 10_000


def price_panels(raw_bars, universe, benchmark, cash_proxy, start):
    # Missing sector bars must not silently shift the trade or label by a session.
    sessions = raw_bars[(benchmark, "Close")].dropna().index
    if (not isinstance(sessions, pd.DatetimeIndex) or sessions.empty
            or not sessions.is_unique or not sessions.is_monotonic_increasing):
        raise ValueError("Yahoo benchmark dates are empty, duplicated or out of order")
    symbols = universe + [benchmark, cash_proxy]
    opens = raw_bars.xs("Open", axis=1, level=1).reindex(index=sessions, columns=symbols)
    closes = raw_bars.xs("Close", axis=1, level=1).reindex(index=sessions, columns=symbols)
    distributions = pd.DataFrame(0.0, index=sessions, columns=symbols)
    for symbol in symbols:
        block = raw_bars[symbol]
        for field in ("Dividends", "Capital Gains"):
            if field in block:
                paid = block[field].dropna()
                if (paid.loc[~paid.index.isin(sessions)] != 0).any():
                    raise ValueError(f"Distribution on a missing benchmark session for {symbol}")
                distributions[symbol] += paid.reindex(sessions, fill_value=0.0)

    cash_start = sessions.searchsorted(start) - 1
    if cash_start < 0 or cash_start == len(sessions) - 1:
        raise ValueError("Missing price history around the backtest start")
    required = (
        opens[universe + [benchmark]].to_numpy(),
        closes[universe + [benchmark]].to_numpy(),
        closes[cash_proxy].iloc[cash_start:].to_numpy(),
    )
    if any(not np.isfinite(panel).all() or (panel <= 0).any() for panel in required):
        raise ValueError("Missing, nonpositive or nonfinite prices in the required sessions")
    return opens, closes, distributions


def total_returns(prices, distributions):
    return (prices + distributions) / prices.shift(1) - 1.0


def inverse_sqrt(covariance):
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    floor = eigenvalues[-1] * 1e-10
    if not np.isfinite(floor) or floor <= 0.0:
        raise ValueError("Cannot whiten a covariance with no positive variance")
    return (eigenvectors / np.sqrt(np.maximum(eigenvalues, floor))) @ eigenvectors.T


def regularized_modes(strengths, tau):
    """Solve equations 58–59 for eta=1 using squared mode amplitudes."""
    n = strengths.size
    # With eta=1, raising all squared amplitudes to mean one improves both the
    # objective and isotropy. The feasible set in squared amplitudes is convex.
    mean_variance_power = n * (strengths / np.linalg.norm(strengths)) ** 2
    if tau is None or np.mean((mean_variance_power - 1) ** 2) <= 2 * tau:
        return np.sqrt(mean_variance_power), False
    if tau == 0:
        return np.ones(n), True

    score = strengths / strengths[0]
    result = minimize(
        lambda power: -(score @ np.sqrt(power)),
        x0=np.ones(n),
        jac=lambda power: -score / (2 * np.sqrt(power)),
        method="SLSQP",
        bounds=[(1e-12, n)] * n,
        constraints=[
            {"type": "eq", "fun": lambda power: power.mean() - 1,
             "jac": lambda power: np.full(n, 1 / n)},
            {"type": "ineq", "fun": lambda power: 2 * tau - np.mean((power - 1) ** 2),
             "jac": lambda power: -2 * (power - 1) / n},
        ],
        options={"ftol": 1e-11, "maxiter": 200},
    )
    power = result.x
    if (not result.success or abs(power.mean() - 1) > 1e-8
            or np.mean((power - 1) ** 2) > 2 * tau + 1e-8):
        raise RuntimeError(f"Isotropy optimization failed: {result.message}")
    return np.sqrt(power), True


def allocation(historical_signals, completed_returns, latest_signal, model, tau):
    n = latest_signal.size
    joint_covariance = np.cov(np.column_stack((completed_returns, historical_signals)), rowvar=False)
    shrinkage = model["joint_covariance_shrinkage"]
    diagonal = np.diag(np.diag(joint_covariance))
    joint_covariance = (1 - shrinkage) * joint_covariance + shrinkage * diagonal
    return_whitener = inverse_sqrt(joint_covariance[:n, :n])
    signal_whitener = inverse_sqrt(joint_covariance[n:, n:])
    predictability = return_whitener @ joint_covariance[:n, n:] @ signal_whitener
    left, strengths, right_transpose = np.linalg.svd(predictability, full_matrices=False)
    if strengths[0] < 1e-12:
        return np.zeros(n), False, False

    modes, constrained = regularized_modes(strengths, tau)
    daily_risk_scale = model["annual_risk_target"] / np.sqrt(SESSIONS_PER_YEAR * n)
    signal_map = daily_risk_scale * (
        return_whitener @ (left * modes) @ right_transpose @ signal_whitener
    )
    weights = signal_map @ latest_signal
    gross = np.abs(weights).sum()
    if gross > model["max_gross_weight"]:
        weights *= model["max_gross_weight"] / gross
    negative_cross_term = signal_map.sum() < np.trace(signal_map)
    return weights, constrained, negative_cross_term


def monthly_targets(opens, closes, distributions, start, lag, model, tau):
    open_returns = total_returns(opens, distributions).to_numpy()
    trends = total_returns(closes, distributions).ewm(
        alpha=1 - model["trend_decay"], adjust=False,
        min_periods=model["trend_warmup_sessions"],
    ).mean().to_numpy()
    dates = opens.index
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    targets = pd.DataFrame(np.nan, index=dates[dates >= start], columns=opens.columns)
    scheduled = 0
    constrained_count = 0
    negative_cross_count = 0
    for decision_index in month_ends:
        fill_index = decision_index + lag
        if fill_index >= len(dates) or dates[fill_index] < start:
            continue
        # Signal for session s is paired with the return from open s+lag to
        # open s+lag+1. The last usable label ends on the decision day's open.
        stop = decision_index - lag
        first = stop - model["estimation_sessions"]
        historical_signals = trends[max(first, 0):stop]
        if first < 0 or not np.isfinite(historical_signals).all():
            raise ValueError(f"Insufficient model history at {dates[decision_index].date()}")
        completed_returns = open_returns[first + lag + 1:decision_index + 1]
        weights, constrained, negative_cross_term = allocation(
            historical_signals, completed_returns, trends[decision_index], model, tau,
        )
        targets.loc[dates[fill_index]] = weights
        scheduled += 1
        constrained_count += int(constrained)
        negative_cross_count += int(negative_cross_term)

    return targets, {
        "scheduled_rebalances": scheduled,
        "isotropy_bound_active": constrained_count,
        "negative_average_off_diagonal": negative_cross_count,
    }


def simulate(opens, closes, distributions, targets, cost_rate, borrow_rate):
    dates = targets.index
    positions = np.zeros(targets.shape[1])
    cash, previous_value, previous_short_value = 1.0, 1.0, 0.0
    previous_date = dates[0]
    records = []
    rows = zip(
        dates, opens.loc[dates].to_numpy(), closes.loc[dates].to_numpy(),
        distributions.loc[dates].to_numpy(), targets.to_numpy(), strict=True,
    )
    for date, opening, closing, paid, target in rows:
        cash += positions @ paid
        cash -= previous_short_value * borrow_rate * (date - previous_date).days / 365
        if cash < -1e-12:
            raise RuntimeError(f"Cash exhausted before the open on {date.date()}")
        traded, trades, increased_shorts = 0.0, 0, 0
        if np.isfinite(target).all():
            opening_values = positions * opening
            opening_value = cash + opening_values.sum()
            if opening_value <= 0:
                raise RuntimeError(f"Nonpositive portfolio value on {date.date()}")
            gross = np.abs(target).sum()
            # Size from this open only. The fee upper bound covers both sides,
            # so the actual fee leaves enough equity for the target gross.
            max_fee = cost_rate * (np.abs(opening_values).sum() + gross * opening_value)
            if max_fee >= opening_value:
                raise RuntimeError(f"Fee budget exceeds portfolio value on {date.date()}")
            desired_values = target * (opening_value - max_fee)
            changes = desired_values - opening_values
            fee = cost_rate * np.abs(changes).sum()
            cash -= changes.sum() + fee
            short_value = -np.minimum(desired_values, 0).sum()
            if cash - 2 * short_value < -1e-12:
                raise RuntimeError(f"Insufficient cash collateral after the open on {date.date()}")
            trades = int(np.count_nonzero(np.abs(changes) > 1e-12 * opening_value))
            increased_shorts = int(np.count_nonzero(
                np.minimum(desired_values, 0) < np.minimum(opening_values, 0) - 1e-12 * opening_value
            ))
            positions = desired_values / opening
            traded = np.abs(changes).sum() / opening_value
        cash = max(cash, 0.0)
        closing_values = positions * closing
        value = cash + closing_values.sum()
        if value <= 0 or not np.isfinite(value):
            raise RuntimeError(f"Invalid closing value on {date.date()}")
        records.append((value / previous_value - 1, traded, trades, increased_shorts))
        previous_value, previous_date = value, date
        previous_short_value = -np.minimum(closing_values, 0).sum()
    return pd.DataFrame(records, index=dates, columns=[
        "daily_return", "traded_fraction", "trades", "increased_shorts",
    ])


def calculate_metrics(daily_results, cash_returns):
    returns = daily_results["daily_return"]
    excess = returns - cash_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("A metrics period needs at least two sessions with cash proxy data")
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    volatility = returns.std() * np.sqrt(SESSIONS_PER_YEAR)
    excess_volatility = excess.std() * np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility),
        "sharpe": float(SESSIONS_PER_YEAR * returns.mean() / volatility) if volatility else None,
        "sharpe_excess": float(SESSIONS_PER_YEAR * excess.mean() / excess_volatility)
        if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["traded_fraction"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        cfg = yaml.safe_load(config_file)
    universe = cfg["universe"]
    benchmark = cfg["benchmark"]
    cash_proxy = cfg["cash_proxy"]
    symbols = universe + [benchmark, cash_proxy]
    model = cfg["model"]
    costs = cfg["execution"]
    lag = cfg["signal_lag_sessions"]
    dates = cfg["dates"]
    start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ("backtest_start", "is_end", "backtest_end")
    )
    data_start = pd.Timestamp(dates["data_start"])
    if not data_start < start <= is_end < end or not isinstance(lag, int) or lag < 1:
        raise ValueError("Invalid sample dates or execution lag")
    if len(set(symbols)) != len(symbols) or len(universe) < 2:
        raise ValueError("The sector universe, benchmark and cash proxy must be distinct")
    if any(not (symbol.isascii() and symbol.isalpha() and symbol.isupper()) for symbol in symbols):
        raise ValueError("Use uppercase US ETF ticker symbols")
    if not 0 < model["max_gross_weight"] <= 1 or min(costs.values()) < 0:
        raise ValueError("Invalid gross limit or negative costs")
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    raw_bars, stamp = load_raw_bars(symbols, data_start.date().isoformat(), end_exclusive)
    raw_bars = raw_bars.loc[:end]
    opens, closes, distributions = price_panels(raw_bars, universe, benchmark, cash_proxy, start)
    sector_panels = tuple(panel[universe] for panel in (opens, closes, distributions))
    cash_returns = total_returns(closes[cash_proxy], distributions[cash_proxy])
    cost_rate = (costs["commission_bps"] + costs["slippage_bps"]) / BPS
    borrow_rate = costs["annual_short_borrow_bps"] / BPS
    tau = model["isotropy_tau"]
    targets, diagnostics = monthly_targets(*sector_panels, start, lag, model, tau)
    official = simulate(*sector_panels, targets, cost_rate, borrow_rate)
    if not official["trades"].any():
        raise RuntimeError("Official run produced no fills")

    benchmark_targets = pd.DataFrame(np.nan, index=official.index, columns=[benchmark])
    benchmark_targets.iloc[0, 0] = 1.0
    benchmark_panels = tuple(panel[[benchmark]] for panel in (opens, closes, distributions))
    comparison = simulate(*benchmark_panels, benchmark_targets, cost_rate, 0.0)
    results = {
        "strategy": cfg["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date())},
        "is": calculate_metrics(official.loc[:is_end], cash_returns),
        "oos": calculate_metrics(official.loc[official.index > is_end], cash_returns),
        "full": calculate_metrics(official, cash_returns),
        "benchmark": calculate_metrics(comparison, cash_returns),
    }
    print(f"DATA_FETCHED_AT: {stamp}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; explicit ex-date cash distributions")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: " + json.dumps(results[period], allow_nan=False))
    print(f"BENCHMARK ({benchmark} buy and hold): " + json.dumps(results["benchmark"], allow_nan=False))
    print("BENCHMARK_IS: " + json.dumps(calculate_metrics(comparison.loc[:is_end], cash_returns)))
    print("BENCHMARK_OOS: " + json.dumps(
        calculate_metrics(comparison.loc[comparison.index > is_end], cash_returns)
    ))
    diagnostics["fills_increasing_shorts"] = int(official["increased_shorts"].sum())
    print("ALLOCATION_DIAGNOSTICS: " + json.dumps(diagnostics))

    is_panels = tuple(panel.loc[:is_end] for panel in sector_panels)
    trials = 1
    print("ROBUSTNESS (IS only)")
    print(f"BASE (tau={tau}): " + json.dumps(results["is"], allow_nan=False))
    for alternative_tau in cfg["robustness"]["isotropy_tau"]:
        alternative_targets, alternative_diagnostics = monthly_targets(
            *is_panels, start, lag, model, alternative_tau,
        )
        alternative = simulate(*is_panels, alternative_targets, cost_rate, borrow_rate)
        metrics = calculate_metrics(alternative, cash_returns)
        metrics["isotropy_bound_active"] = alternative_diagnostics["isotropy_bound_active"]
        trials += 1
        print(f"ISOTROPY (tau={alternative_tau}): " + json.dumps(metrics, allow_nan=False))
    multiplier = cfg["robustness"]["execution_cost_multiplier"]
    higher_cost = simulate(*is_panels, targets.loc[:is_end], cost_rate * multiplier, borrow_rate)
    trials += 1
    print(f"EXECUTION COST ({multiplier}x): " + json.dumps(
        calculate_metrics(higher_cost, cash_returns), allow_nan=False,
    ))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

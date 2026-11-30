"""Rolling sector allocation using Ding (2023), https://arxiv.org/abs/2302.00452.

Research references. The implementation is independently written.
E2E-DRO (Apache-2.0): https://github.com/Iyengar-Lab/E2E-DRO
https://github.com/Iyengar-Lab/E2E-DRO/blob/main/e2edro/e2edro.py
skfolio (BSD-3-Clause): https://pypi.org/project/skfolio/
https://skfolio.org/auto_examples/distributionally_robust_cvar/plot_1_distributionally_robust_cvar.html
https://skfolio.org/user_guide/backtesting_and_evaluation.html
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
from scipy.optimize import brentq, linprog


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def load_prices(tickers, start, end):
    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(json.dumps([tickers, start, end]).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_adjusted_oc_{cache_key}.csv"
    fields = pd.MultiIndex.from_product([["Open", "Close"], tickers])

    def check_panel(panel):
        if panel.empty or not panel.index.is_monotonic_increasing or not panel.index.is_unique:
            raise ValueError("Yahoo prices must have a nonempty, sorted, unique session index")
        prices = panel.to_numpy(dtype=float)
        if not np.isfinite(prices).all() or (prices <= 0).any():
            missing = panel.columns[panel.isna().any()].to_list()
            raise ValueError(f"Yahoo prices are missing or invalid. Missing series: {missing}")
        first, last = panel.index[[0, -1]]
        if not (0 <= (first - pd.Timestamp(start)).days <= 7
                and 0 <= (pd.Timestamp(end) - last).days <= 7):
            raise ValueError(f"Yahoo returned incomplete endpoints: {first.date()} to {last.date()}")
        return panel

    if cache_path.is_file():
        with cache_path.open(encoding="utf-8") as cached:
            fetched_at = cached.readline().strip()
            datetime.fromisoformat(fetched_at)
            panel = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        return check_panel(panel.reindex(columns=fields)), fetched_at

    exclusive_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    # Keep Yahoo's transient client cache out of the persistent price snapshot.
    with TemporaryDirectory(prefix="client_", dir=cache_dir) as client_cache:
        yf.set_tz_cache_location(client_cache)
        for attempt in range(3):
            downloaded = yf.download(
                tickers, start=start, end=exclusive_end, interval="1d", auto_adjust=True,
                repair=False, progress=False, ignore_tz=True, timeout=12, multi_level_index=True,
            )
            try:
                panel = check_panel(downloaded.reindex(columns=fields))
                break
            except ValueError:
                if attempt == 2:
                    raise

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as snapshot:
        snapshot.write(fetched_at + "\n")
        panel.to_csv(snapshot)
    Path(snapshot.name).replace(cache_path)
    return panel, fetched_at


def worst_probabilities(losses, radius):
    """Maximize expected loss with 0.5 * sum((sqrt(q) - sqrt(p))**2) <= radius."""
    uniform = np.full(len(losses), 1.0 / len(losses))
    spread = losses.max() - losses
    if radius == 0 or spread.max() == 0:
        return uniform

    worst = spread == 0
    if radius >= 1 - np.sqrt(worst.mean()):
        return worst / worst.sum()

    # Stationarity gives q proportional to p / (eta - loss)**2, eta > max(loss).
    relative_spread = spread / spread.max()

    def probabilities(gap):
        odds = (gap / (gap + relative_spread)) ** 2
        return odds / odds.sum()

    worst_only = worst / worst.sum()

    def radius_error(gap):
        q = worst_only if gap == 0 else probabilities(gap)
        return 0.5 * np.square(np.sqrt(q) - np.sqrt(uniform)).sum() - radius

    gap = brentq(radius_error, 0, 1 / np.sqrt(radius), xtol=1e-14)
    return probabilities(gap)


def stress_betas(losses, radius):
    weighted_losses = worst_probabilities(losses[:, -1], radius) @ losses
    if weighted_losses[-1] <= 0:
        raise ValueError("Positive stressed market loss is required to normalize beta")
    return weighted_losses / weighted_losses[-1]


def market_drawdown_losses(returns):
    """Asset loss measured over the same peak-to-current intervals as the market."""
    cumulative = np.vstack([np.zeros(returns.shape[1]), returns.cumsum(axis=0)])
    market_path = cumulative[:, -1]
    new_peak = market_path == np.maximum.accumulate(market_path)
    peak_rows = np.maximum.accumulate(np.where(new_peak, np.arange(len(new_peak)), 0))
    return (cumulative[peak_rows] - cumulative)[1:]


def target_weights(returns, radius, max_weight):
    deviation_betas = stress_betas(returns.mean(axis=0) - returns, radius)
    drawdown_betas = stress_betas(market_drawdown_losses(returns), radius)
    n_assets = returns.shape[1] - 1

    # The last variable bounds both portfolio betas from above.
    result = linprog(
        c=[0.0] * n_assets + [1.0],
        A_ub=[[*deviation_betas[:-1], -1.0], [*drawdown_betas[:-1], -1.0]],
        b_ub=[0.0, 0.0], A_eq=[[1.0] * n_assets + [0.0]], b_eq=[1.0],
        bounds=[(0.0, max_weight)] * n_assets + [(None, None)], method="highs",
    )
    if not result.success:
        raise RuntimeError(f"Portfolio optimization failed: {result.message}")
    return result.x[:-1]


def make_targets(close_prices, first_row, lag, model):
    returns = close_prices.pct_change(fill_method=None).to_numpy()
    months = close_prices.index.to_period("M")
    lookback = model["lookback_sessions"]
    if first_row - lag < lookback:
        raise ValueError("Insufficient pre-sample data for the requested lookback and lag")

    targets = {}
    for fill_row in range(first_row, len(returns)):
        if fill_row == first_row or months[fill_row] != months[fill_row - 1]:
            signal_end = fill_row - lag + 1
            window = returns[signal_end - lookback:signal_end]
            targets[fill_row] = target_weights(window, model["hellinger_radius"], model["max_weight"])
    return targets


def fill_at_open(open_positions, cash, weights, charge_rate):
    """Size fractional total-return units at the open with fees funded by available cash."""
    pretrade_value = open_positions.sum() + cash

    def funding_gap(invested):
        traded = np.abs(invested * weights - open_positions).sum()
        return invested + traded * charge_rate - pretrade_value

    tolerance = pretrade_value * 1e-14
    invested = brentq(funding_gap, 0.0, pretrade_value, xtol=tolerance)
    # Round the funding solution toward cash so the calculated fills stay feasible.
    invested = max(0.0, invested - tolerance)
    positions = invested * weights
    changes = positions - open_positions
    sales = np.maximum(-changes, 0).sum()
    purchases = np.maximum(changes, 0).sum()
    cash_after = cash + sales * (1 - charge_rate) - purchases * (1 + charge_rate)
    if cash_after < 0:
        raise RuntimeError("Open fills would exceed available cash")
    turnover = (sales + purchases) / pretrade_value
    trades = int(np.count_nonzero(np.abs(changes) > 1e-12 * pretrade_value))
    return positions, cash_after, turnover, trades


def simulate(open_prices, close_prices, first_row, targets, charge_rate):
    opens, closes = open_prices.to_numpy(), close_prices.to_numpy()
    positions = np.zeros(opens.shape[1])
    cash = 1.0
    records = []
    for row in range(first_row, len(opens)):
        previous_value = positions.sum() + cash
        open_positions = positions * (opens[row] / closes[row - 1])
        turnover, trades = 0.0, 0
        if row in targets:
            open_positions, cash, turnover, trades = fill_at_open(
                open_positions, cash, targets[row], charge_rate,
            )
        positions = open_positions * (closes[row] / opens[row])
        daily_return = (positions.sum() + cash) / previous_value - 1
        records.append((daily_return, turnover, trades))
    return pd.DataFrame(records, index=close_prices.index[first_row:],
                        columns=["return", "turnover", "trades"])


def metrics(daily_results, cash_returns):
    returns = daily_results["return"]
    excess = returns - cash_returns.loc[returns.index]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions")
    path = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(path[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility)
        if excess_volatility > 0 else None,
        "max_drawdown": float((path / np.maximum.accumulate(path) - 1).min()),
        "total_return": float(path[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, cash_returns, is_end):
    inside = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[inside], cash_returns),
        "oos": metrics(daily_results.loc[~inside], cash_returns),
        "full": metrics(daily_results, cash_returns),
    }


def print_json(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    universe, benchmark, risk_free = config["universe"], config["benchmark"], config["risk_free"]
    tickers = [*universe, benchmark, risk_free]
    model, execution, robustness = config["model"], config["execution"], config["robustness"]
    lag = execution["lag_sessions"]
    commission, slippage = execution["commission_bps"], execution["slippage_bps"]
    charge_rate = (commission + slippage) / 10_000
    start, is_end, end = (pd.Timestamp(config[key]) for key in ("start", "is_end", "end"))
    if len(set(tickers)) != len(tickers) or len(universe) * model["max_weight"] < 1:
        raise ValueError("The universe must be distinct and the weight cap feasible")
    if execution["rebalance"] != "monthly_first_session_open" or not isinstance(lag, int) or lag < 1:
        raise ValueError("Monthly open execution requires a positive session lag")
    if not pd.Timestamp(config["data_start"]) < start < is_end < end:
        raise ValueError("Warm-up, first session, IS end and final session are out of order")
    cost_stress = robustness["cost_multiplier"]
    if (min(commission, slippage) < 0 or cost_stress <= 1
            or not 0 <= charge_rate * cost_stress < 1):
        raise ValueError("Invalid fee, slippage or cost stress")
    if not all(0 < radius < 1 for radius in [model["hellinger_radius"], *robustness["hellinger_radii"]]):
        raise ValueError("Hellinger beta requires a radius strictly between zero and one")
    if not all(isinstance(value, int) and value >= 2
               for value in [model["lookback_sessions"], *robustness["lookback_sessions"]]):
        raise ValueError("Every lookback must contain at least two sessions")

    prices, fetched_at = load_prices(tickers, config["data_start"], config["end"])
    opens, closes = prices["Open"], prices["Close"]
    first_row = closes.index.searchsorted(start)
    cash_returns = closes[risk_free].pct_change(fill_method=None)
    cash_returns.iloc[first_row] = closes[risk_free].iloc[first_row] / opens[risk_free].iloc[first_row] - 1
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return Open and Close")

    signal_closes = closes[[*universe, benchmark]]
    trials = [("radius", {**model, "hellinger_radius": radius}, 1) for radius in robustness["hellinger_radii"]]
    trials.extend(("lookback", {**model, "lookback_sessions": lookback}, 1)
                  for lookback in robustness["lookback_sessions"])
    trials.append(("higher_cost", model, cost_stress))
    print("ROBUSTNESS (IS ONLY)")
    for name, trial_model, cost_multiplier in trials:
        trial_targets = make_targets(signal_closes.loc[:is_end], first_row, lag, trial_model)
        trial = simulate(opens.loc[:is_end, universe], closes.loc[:is_end, universe],
                         first_row, trial_targets, charge_rate * cost_multiplier)
        print_json("ROBUSTNESS", {
            "variant": name, **trial_model, "commission_bps": commission * cost_multiplier,
            "slippage_bps": slippage * cost_multiplier, "is": metrics(trial, cash_returns.loc[:is_end]),
        })

    targets = make_targets(signal_closes, first_row, lag, model)
    daily_results = simulate(opens[universe], closes[universe], first_row, targets, charge_rate)
    reference_results = simulate(opens[[benchmark]], closes[[benchmark]], first_row,
                                 {first_row: np.ones(1)}, charge_rate)
    summary = period_metrics(daily_results, cash_returns, is_end)
    reference = period_metrics(reference_results, cash_returns, is_end)
    if not all(summary[period]["n_trades"] > 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy must have fills in both evaluation periods")
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    for period in ("is", "oos", "full"):
        print_json(period.upper(), summary[period])
        print_json(f"BENCHMARK {benchmark} {period.upper()}", reference[period])
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat(),
                       "is_end": is_end.date().isoformat()},
        **summary, "benchmark": {"name": benchmark, **reference["full"], **reference},
    })


if __name__ == "__main__":
    main()

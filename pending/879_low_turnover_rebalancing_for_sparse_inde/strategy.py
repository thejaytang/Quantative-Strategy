"""Research backtest of sparse tracking with uncertainty-gated local repairs.

Paper: Dimitrios Roxanas, Low-Turnover Rebalancing for Sparse Index Tracking,
arXiv first submission 2025, revised 2026 (CC BY-NC-SA 4.0).
https://arxiv.org/abs/2512.22109 https://arxiv.org/html/2512.22109v2
Research references (ideas only, independent implementation):
https://github.com/droxanas/Low-Turnover-Rebalancing-for-Sparse-Index-Tracking (GPL-3.0-or-later)
https://github.com/dppalomar/sparseIndexTracking (GPL-3.0, see repository LICENSE)
https://portfoliooptimizationbook.com/python-code/python-index-tracking.html (page code license unclear)
https://pypi.org/project/skfolio/ (BSD-3-Clause)
https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization (example license unclear)
Data source: Yahoo Finance daily OHLC, distributions and split events via yfinance.
Universe chronology references (read-only reporting, publisher copyright):
https://finance.yahoo.com/news/dow-jones-industrial-average-changed-150013276.html
https://finance.yahoo.com/news/stock-market-news-live-august-25-2020-223407425.html
https://finance.yahoo.com/news/1-amazon-set-join-dow-225237962.html
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import signal

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import yaml


# --- DATA FETCH (network) ---
def fetch_raw(config):
    """Return the untouched yfinance table and its retrieval time."""
    symbols = config["universe"] + [config["benchmark"], config["cash_proxy"]]
    request = [symbols, config["data_start"], config["data_end"]]
    cache_key = sha256(json.dumps(request).encode()).hexdigest()[:16]
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    snapshot = cache_dir / f"yahoo_daily_{cache_key}.csv"
    if not snapshot.is_file():
        download_snapshot(config, symbols, snapshot)
    with snapshot.open("r", encoding="utf-8") as stream:
        header = stream.readline().strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing download time in {snapshot}")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at


def download_snapshot(config, symbols, snapshot):
    from tempfile import TemporaryDirectory
    import yfinance as yf

    end_exclusive = pd.Timestamp(config["data_end"]) + pd.Timedelta(days=1)
    # yfinance's transient session databases live alongside the download and are discarded.
    with TemporaryDirectory(dir=snapshot.parent) as runtime:
        yf.set_tz_cache_location(runtime)
        for _ in range(2):
            raw = yf.download(
                symbols, start=config["data_start"], end=end_exclusive.strftime("%Y-%m-%d"),
                interval="1d", auto_adjust=False, actions=True, keepna=True,
                ignore_tz=True, threads=False, progress=False, timeout=12,
            )
            missing = [
                symbol for symbol in symbols
                if raw is None or ("Close", symbol) not in raw or not raw[("Close", symbol)].notna().any()
            ]
            if not missing:
                break
        if missing:
            raise RuntimeError(f"Yahoo did not return daily prices for: {', '.join(missing)}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        temporary = Path(runtime) / snapshot.name
        with temporary.open("w", encoding="utf-8", newline="") as stream:
            stream.write(f"# fetched_at={fetched_at}\n")
            raw.to_csv(stream)
        temporary.replace(snapshot)
# --- END DATA FETCH ---


def prepare_prices(raw, config):
    symbols = config["universe"] + [config["benchmark"], config["cash_proxy"]]
    close = raw["Close"].reindex(columns=symbols).sort_index()
    opening = raw["Open"].reindex(index=close.index, columns=symbols)
    close = close.where(np.isfinite(close) & (close > 0))
    opening = opening.where(np.isfinite(opening) & (opening > 0))
    # Calendar comes from SPY alone, independent of future stock coverage.
    sessions = close.index[close[config["benchmark"]].notna()]
    close, opening = close.loc[sessions], opening.loc[sessions]
    if not sessions.is_unique or sessions[-1] != pd.Timestamp(config["data_end"]):
        raise ValueError("Benchmark sessions have duplicates or do not reach the configured end.")
    distribution = pd.DataFrame(0.0, index=sessions, columns=symbols)
    for field in ("Dividends", "Capital Gains"):
        if field in raw.columns.get_level_values(0):
            distribution += raw[field].reindex(index=sessions, columns=symbols).fillna(0.0)
    returns = (close + distribution).div(close.shift()) - 1.0
    if opening.iloc[:, -2:].isna().any().any() or returns.iloc[1:, -2:].isna().any().any():
        raise ValueError("Benchmark or cash proxy prices are incomplete.")
    return opening, close, distribution, returns


def window_moments(returns, config):
    """Bayesian bootstrap over contiguous blocks, with each date equally weighted on average."""
    if len(returns) != config["lookback_sessions"]:
        raise ValueError("Insufficient observations for the configured lookback.")
    eligible = np.isfinite(returns[:, :-1]).all(axis=0)
    joint = 100.0 * returns[:, np.append(eligible, True)]
    block_size = config["bootstrap_block_sessions"]
    blocks = np.array_split(joint, np.arange(block_size, len(joint), block_size))
    lengths = np.array([len(block) for block in blocks])
    moments = np.stack([(block.T @ block / len(block)).ravel() for block in blocks])
    # Concentrations sum to the number of blocks, including for a short final block.
    concentration = lengths / lengths.mean()
    rng = np.random.default_rng(config["random_seed"])
    block_weights = rng.dirichlet(concentration, size=config["bootstrap_draws"])
    mean = ((lengths / lengths.sum()) @ moments).reshape(joint.shape[1], -1)
    draws = (block_weights @ moments).reshape(len(block_weights), *mean.shape)
    return eligible, mean, draws


def simplex_fit(moment, ridge_strength):
    gram = moment[:-1, :-1]
    linear = moment[:-1, -1]
    n_assets = len(linear)
    ridge = ridge_strength * gram.trace() / n_assets
    hessian = gram + ridge * np.eye(n_assets)

    def loss(weights):
        gradient_part = hessian @ weights
        return weights @ (gradient_part - 2 * linear), 2 * (gradient_part - linear)

    budget = {
        "type": "eq",
        "fun": lambda weights: weights.sum() - 1.0,
        "jac": lambda weights: np.ones(n_assets),
    }
    fit = minimize(
        loss, np.full(n_assets, 1.0 / n_assets), jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * n_assets, constraints=budget,
        options={"ftol": 1e-10, "maxiter": 150},
    )
    if not fit.success:
        raise RuntimeError(f"Simplex fit did not converge: {fit.message}")
    weights = np.maximum(fit.x, 0.0)
    return weights / weights.sum()


def initial_weights(window, config):
    eligible, mean, draws = window_moments(window, config)
    support_size = config["max_initial_names"]
    if eligible.sum() < support_size:
        raise ValueError("Too few stocks had a complete initial fit window.")
    sampled_weights = np.array([simplex_fit(draw, config["ridge_strength"]) for draw in draws])
    floor = config["initial_weight_floor"]
    frequency = (sampled_weights >= floor).mean(axis=0)
    ranking = np.lexsort((-sampled_weights.mean(axis=0), -frequency))
    support = ranking[:support_size]
    selection = np.append(support, len(mean) - 1)
    weights = simplex_fit(mean[np.ix_(selection, selection)], config["ridge_strength"])
    weights[weights < floor] = 0.0
    target = np.zeros(len(eligible))
    target[np.flatnonzero(eligible)[support]] = weights / weights.sum()
    return target


def local_repair(window, current, config):
    eligible, mean, draws = window_moments(window, config)
    signal_weights = np.zeros_like(current)
    if not eligible.any() or np.any(current[~eligible] > 0):
        return signal_weights
    starting_weights = current[eligible]
    weights = starting_weights.copy()
    gram, linear = mean[:-1, :-1], mean[:-1, -1]
    draw_gram, draw_linear = draws[:, :-1, :-1], draws[:, :-1, -1]
    idx = np.arange(len(weights))
    remaining = min(config["one_way_budget"], config["one_way_cap"])
    move = np.zeros_like(weights)
    curvature = gram[idx, idx][:, None] + gram[idx, idx] - 2 * gram
    draw_diagonal = draw_gram[:, idx, idx]
    draw_curvature = draw_diagonal[:, :, None] + draw_diagonal[:, None, :] - 2 * draw_gram
    gate = np.where(
        starting_weights > 0, config["existing_direction_probability"],
        config["new_direction_probability"],
    )

    for _ in range(config["max_repair_pairs"]):
        # Donors index rows, recipients index columns. A name cannot switch sides.
        amount = np.minimum(weights, min(remaining, config["max_pair_weight"]))[:, None]
        feasible = (amount >= config["min_repair_weight"]) & (move[:, None] <= 0) & (move >= 0)
        grad = gram @ weights - linear
        penalty = config["repair_penalty"]
        gain = amount * (2 * (grad[:, None] - grad) - amount * curvature - penalty)
        draw_grad = draw_gram @ weights - draw_linear
        draw_gain = 2 * (draw_grad[:, :, None] - draw_grad[:, None, :]) - amount * draw_curvature
        confidence = (draw_gain > penalty).mean(axis=0)
        score = np.where(feasible & (gain > 0) & (confidence >= gate), gain * confidence, 0.0)
        donor, recipient = np.unravel_index(score.argmax(), score.shape)
        if score[donor, recipient] <= 0:
            break
        transfer = amount[donor, 0]
        weights[donor] -= transfer
        weights[recipient] += transfer
        move[donor] -= transfer
        move[recipient] += transfer
        remaining -= transfer

    signal_weights[eligible] = move
    return signal_weights


def fill_at_open(positions, cash, opening, order_weights, friction):
    """Fill a lagged order using only the opening quotes, selling before buying."""
    requested = order_weights != 0
    if not requested.any() or not np.isfinite(opening[requested]).all():
        return positions, cash, 0.0, 0
    price = np.where(np.isfinite(opening), opening, 1.0)
    before = cash + positions @ price
    desired = order_weights * before
    sell_units = np.minimum(positions, np.maximum(-desired, 0.0) / price)
    sales = sell_units * price
    cash += sales.sum() * (1.0 - friction)
    buys = np.maximum(desired, 0.0)
    if buys.sum() > 0:
        buys *= min(1.0, cash / ((1.0 + friction) * buys.sum()))
    cash -= buys.sum() * (1.0 + friction)
    if cash < -1e-12:
        raise RuntimeError("Simulated buys exceeded available cash.")
    positions = positions - sell_units + buys / price
    turnover = (sales.sum() + buys.sum()) / (2.0 * before)
    fills = int(np.count_nonzero(sales) + np.count_nonzero(buys))
    return positions, max(0.0, cash), turnover, fills


def simulate(prices, config, last_session):
    opening, close, distribution, total_returns = (table.loc[:last_session] for table in prices)
    dates = close.index
    num_names = len(config["universe"])
    signal_row = dates.get_loc(pd.Timestamp(config["initial_signal_date"]))
    lag = config["lag_sessions"]
    start = signal_row + lag
    scope = config["lookback_sessions"]
    signals = total_returns.iloc[:, :num_names + 1].to_numpy()
    shares = np.zeros(num_names)
    cash, value = 1.0, 1.0
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10000.0
    target = initial_weights(signals[signal_row - scope + 1:signal_row + 1], config)
    pending = {start: target}
    period_active = []
    previous_rmse = None
    rows = []
    benchmark_returns = total_returns.iloc[:, -2].to_numpy(copy=True)
    cash_returns = total_returns.iloc[:, -1].to_numpy(copy=True)
    open_array, close_array, payouts = (table.to_numpy() for table in (opening, close, distribution))
    benchmark_returns[start] = close_array[start, -2] / open_array[start, -2] - 1.0
    cash_returns[start] = close_array[start, -1] / open_array[start, -1] - 1.0
    months = config["rebalance_months"]
    periods = (dates.year * 12 + dates.month - 1) // months

    for day in range(start, len(dates)):
        open_prices = open_array[day, :num_names]
        overnight = shares
        held = overnight > 0
        if not np.isfinite(open_prices[held]).all():
            raise ValueError(f"Missing opening price for an existing position on {dates[day].date()}.")

        turnover, fills = 0.0, 0
        order = pending.pop(day, None)
        if order is not None:
            shares, cash, turnover, fills = fill_at_open(shares, cash, open_prices, order, friction)
        if day == start and not fills:
            raise ValueError("Initial basket could not be bought on its scheduled opening.")
        close_prices = close_array[day, :num_names]
        held_after = (shares > 0) | held
        if not np.isfinite(close_prices[held_after]).all():
            raise ValueError(f"Cannot mark a position at the close on {dates[day].date()}.")
        marking_prices = np.where(np.isfinite(close_prices), close_prices, 1.0)
        shares = shares + overnight * payouts[day, :num_names] / marking_prices
        new_value = cash + shares @ marking_prices
        daily_return = new_value / value - 1.0
        value = new_value
        active = daily_return - benchmark_returns[day]

        if day > start and periods[day] != periods[day - 1]:
            if len(period_active) >= config["min_monitor_sessions"]:
                rmse = 10000.0 * np.sqrt(np.mean(np.square(period_active)))
                jump = previous_rmse is not None and rmse - previous_rmse >= config["trigger_jump_bps"]
                if config["one_way_budget"] > 0 and (rmse > config["trigger_rmse_bps"] or jump):
                    current = shares * marking_prices / value
                    move = local_repair(signals[day - scope + 1:day + 1], current, config)
                    if move.any():
                        pending[day + lag] = move
                previous_rmse = rmse
            period_active.clear()
        period_active.append(active)
        rows.append((daily_return, benchmark_returns[day], cash_returns[day], turnover, fills))

    return pd.DataFrame(
        rows, index=dates[start:], columns=["strategy", "benchmark", "cash_proxy", "turnover", "fills"],
    )


def metrics(returns, cash_proxy, turnover, fills):
    growth = (1.0 + returns).cumprod()
    peaks = growth.cummax().clip(lower=1.0)
    volatility = returns.std(ddof=1)
    excess = returns - cash_proxy
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth.iloc[-1] ** (252.0 / len(growth)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(252.0)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(252.0)),
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(252.0)),
        "max_drawdown": float((growth / peaks - 1.0).min()),
        "total_return": float(growth.iloc[-1] - 1.0),
        "turnover": float(turnover.sum()),
        "n_trades": int(fills.sum()),
    }


def period_metrics(daily, split, series, turnover, fills):
    periods = {"is": daily.index <= split, "oos": daily.index > split, "full": slice(None)}
    return {
        name: metrics(daily.loc[days, series], daily.loc[days, "cash_proxy"], turnover.loc[days], fills.loc[days])
        for name, days in periods.items()
    }


def report_tracking(label, daily, includes_entry=True):
    errors = daily["strategy"] - daily["benchmark"]
    rmse = 10000.0 * np.sqrt(np.mean(np.square(errors)))
    repair_period = daily.iloc[1:] if includes_entry else daily
    print(
        f"{label} | daily tracking RMSE {rmse:.2f} bp | one-way turnover {daily['turnover'].sum():.4%}"
        f" | repair turnover {repair_period['turnover'].sum():.4%} | fills {daily['fills'].sum()}"
        f" | repair days {(repair_period['fills'] > 0).sum()}"
    )


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if config["lag_sessions"] < 1:
        raise ValueError("Orders require at least one session of lag.")
    if not 0 <= config["one_way_budget"] <= config["one_way_cap"] < 1:
        raise ValueError("Invalid one-way turnover limits.")
    if not 0 <= (config["cost_bps"] + config["slippage_bps"]) < 10000:
        raise ValueError("Invalid costs or slippage.")
    raw, timestamp = fetch_raw(config)
    prices = prepare_prices(raw, config)
    split = pd.Timestamp(config["is_end"])
    last_session = pd.Timestamp(config["data_end"])
    if not pd.Timestamp(config["initial_signal_date"]) < split < last_session:
        raise ValueError("The IS split must follow the first signal and precede the end date.")

    print(f"DATA_FETCHED_AT: {timestamp}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; distributions reinvested at ex-date close")
    print("ROBUSTNESS (IS only; specifications fixed in config.yaml)")
    for variant in config["robustness"]:
        overrides = {key: value for key, value in variant.items() if key != "name"}
        sample = simulate(prices, config | overrides, split)
        report_tracking(variant["name"], sample)

    daily = simulate(prices, config, last_session)
    report_tracking("default (IS)", daily.loc[:split])
    report_tracking("default (OOS)", daily.loc[daily.index > split], includes_entry=False)
    report_tracking("default (full)", daily)
    if daily["fills"].sum() == 0:
        raise RuntimeError("The official configuration produced no fills.")
    friction = (config["cost_bps"] + config["slippage_bps"]) / 10000.0
    benchmark = daily["benchmark"].copy()
    benchmark.iloc[0] = (1.0 + benchmark.iloc[0]) / (1.0 + friction) - 1.0
    daily["benchmark_net"] = benchmark
    benchmark_turnover = pd.Series(0.0, index=daily.index)
    benchmark_turnover.iloc[0] = 0.5 / (1.0 + friction)
    benchmark_fills = pd.Series(0, index=daily.index)
    benchmark_fills.iloc[0] = 1

    strategy_metrics = period_metrics(daily, split, "strategy", daily["turnover"], daily["fills"])
    benchmark_metrics = period_metrics(daily, split, "benchmark_net", benchmark_turnover, benchmark_fills)
    print(f"Date Range: {daily.index[0].date()} to {daily.index[-1].date()}")
    for name in ("is", "oos", "full"):
        print(f"{name.upper()} strategy: {json.dumps(strategy_metrics[name], allow_nan=False)}")
        print(f"{name.upper()} {config['benchmark']}: {json.dumps(benchmark_metrics[name], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {1 + len(config['robustness'])}")
    print("已回测 | pending review")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(daily.index[0].date()), "end": str(daily.index[-1].date())},
        **strategy_metrics,
        "benchmark": {"symbol": config["benchmark"], **benchmark_metrics},
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


def time_limit(_number, _frame):
    raise SystemExit("Backtest exceeded its 14-minute time limit.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, time_limit)
    signal.alarm(840)
    try:
        main()
    finally:
        signal.alarm(0)

"""Rolling distributionally robust log-growth allocation.

Paper: On Accelerating Large-Scale Robust Portfolio Optimization,
Chung-Han Hsieh and Jie-Ling Lu (2024), https://arxiv.org/abs/2408.07879
(arXiv.org perpetual non-exclusive license).
Relative-probability box: Chung-Han Hsieh, https://arxiv.org/abs/2202.03858
(2022 arXiv preprint, CC BY 4.0).
Open-source references reviewed for ideas, with independently written code:
Sun and Boyd, https://github.com/QingyunSun/Distributional-Robust-Kelly-Gambling
(public reference, no license stated), linked from
https://web.stanford.edu/~boyd/papers/robust_kelly.html (no code license stated).
MO-book, https://github.com/mobook/MO-book/blob/main/notebooks/06/07-optimal-growth-portfolios.ipynb
(MIT, https://github.com/mobook/MO-book/blob/main/LICENSE).
Riskfolio-Lib, https://pypi.org/project/riskfolio-lib/ (BSD-3-Clause, package overview).
SciPy linprog/HiGHS, https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html
(BSD-3-Clause, https://github.com/scipy/scipy/blob/main/LICENSE.txt).
Data source: https://finance.yahoo.com via yfinance (daily quotes and distributions).
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, linprog
from scipy.sparse import csr_matrix, eye, hstack, vstack
import yaml


ANNUAL_SESSIONS = 252
UTILITY_SCALE = 10_000.0
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (auto_adjust=False); total return with "
    "reported ex-date cash distributions reinvested at the open"
)


# --- DATA FETCH (network) ---
def fetch_daily_table(symbols, start, end_exclusive):
    """Return the untransformed yfinance table and its snapshot timestamp."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_id = ",".join(symbols) + f"/{start}/{end_exclusive}/1d/quotes-actions-v1"
    digest = sha256(request_id.encode()).hexdigest()[:16]
    cache_file = cache_dir / f"yahoo_{digest}.csv"
    if not cache_file.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as yf_cache:
            yf.set_tz_cache_location(yf_cache)
            quotes = yf.download(
                list(symbols), start=start, end=end_exclusive, interval="1d",
                group_by="column", auto_adjust=False, back_adjust=False, actions=True,
                repair=False, rounding=False, ignore_tz=True, threads=4, progress=False,
                timeout=12, multi_level_index=True,
            )
        if quotes is None or quotes.empty or "Open" not in quotes.columns.levels[0]:
            raise RuntimeError("Yahoo Finance supplied no daily quotes.")
        missing = [symbol for symbol in symbols if ("Open", symbol) not in quotes
                   or not quotes["Open", symbol].notna().any()]
        if missing:
            raise RuntimeError(f"Yahoo Finance supplied no openings for {missing}.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = quotes.to_csv(lineterminator="\n").encode("utf-8")
        # Cache the exact CSV serialization of the download before any model transforms.
        with NamedTemporaryFile(dir=cache_dir, prefix="yahoo_", delete=False) as output:
            output.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            output.write(csv_bytes)
        Path(output.name).replace(cache_file)

    with cache_file.open(encoding="utf-8", newline="") as source:
        header = source.readline().rstrip("\r\n")
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing timestamp in {cache_file}.")
        fetched_at = header.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        quotes = pd.read_csv(source, header=[0, 1], index_col=0)
    return quotes, fetched_at
# --- END DATA FETCH ---


def price_relatives(quotes, symbols):
    dates = pd.DatetimeIndex(pd.to_datetime(quotes.index, format="%Y-%m-%d"), name="Date")
    if not dates.is_monotonic_increasing or dates.has_duplicates:
        raise ValueError("Daily quote dates must be unique and increasing.")
    quotes = quotes.set_axis(dates)
    opens = quotes["Open"].loc[:, symbols]
    closes = quotes["Close"].loc[:, symbols]
    distributions = quotes["Dividends"].loc[:, symbols]
    if "Capital Gains" in quotes.columns.get_level_values(0):
        # Some Yahoo symbols have no separate capital-gain event series.
        capital_gains = quotes["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        distributions = distributions + capital_gains
    for field, frame, floor in (
        ("Open", opens, 0.0), ("Close", closes, 0.0), ("distributions", distributions, -1e-12),
    ):
        invalid = (~np.isfinite(frame) | frame.le(floor)).stack()
        if invalid.any():
            raise ValueError(f"Missing or invalid {field} for {invalid[invalid].index[0]}.")

    # With provider split normalization, the same share scale cancels in both ratios.
    # The opening mark uses the previous close and the current opening quote and action.
    overnight = (opens + distributions) / closes.shift(1)
    intraday = closes / opens
    return overnight, intraday, overnight.mul(intraday).sub(1.0)


def log_tangents(low, high, tolerance):
    """Tangents to log(gross), using its scale-invariant intersection error."""
    def intersection_error(log_step):
        offset = log_step / -np.expm1(-log_step) - 1.0
        return offset - np.log1p(offset)

    max_log_step = brentq(lambda step: intersection_error(step) - tolerance, 1e-8, 2.0)
    intervals = max(1, int(np.ceil(np.log(high / low) / max_log_step)))
    points = np.geomspace(low, high, intervals + 1)
    if low <= 1.0 <= high:
        points = np.append(points, 1.0)
    points = np.unique(points)
    return zip(1.0 / points, np.log(points) + 1.0 / points - 1.0, strict=True)


def robust_weights(scenarios, previous_weights, caps, model, friction):
    """Maximize the lower expectation over the box of scenario probabilities."""
    scenario_count, asset_count = scenarios.shape
    gamma = model["ambiguity"]
    # Variables are weights, absolute changes, scenario utilities, nonnegative
    # shortfalls, a free cutoff, and the common log utility of turnover costs.
    changes = slice(asset_count, 2 * asset_count)
    utilities = slice(2 * asset_count, 2 * asset_count + scenario_count)
    shortfalls = slice(utilities.stop, utilities.stop + scenario_count)
    cutoff, cost_utility = shortfalls.stop, shortfalls.stop + 1
    column_count = cost_utility + 1
    objective = np.zeros(column_count)
    objective[utilities] = -(1.0 - gamma) / scenario_count
    objective[shortfalls] = 2.0 * gamma / scenario_count
    objective[cutoff] = -gamma
    objective[cost_utility] = -1.0

    # Bounding the gross return with individual scenario returns is valid for
    # long-only weights summing to at most one, with the remainder in cash.
    min_gross = 1.0 + min(float(scenarios.min()), 0.0)
    max_gross = 1.0 + max(float(scenarios.max()), 0.0)
    friction_planes = list(log_tangents(1.0 - 2.0 * friction, 1.0, model["friction_tolerance"]))
    structural = np.zeros((2 + 2 * asset_count + len(friction_planes), column_count))
    structural[0, :asset_count] = 1.0
    structural[1, changes] = 1.0
    asset_eye = np.eye(asset_count)
    structural[2:2 + asset_count, :asset_count] = asset_eye
    structural[2 + asset_count:2 + 2 * asset_count, :asset_count] = -asset_eye
    structural[2:2 + asset_count, changes] = -asset_eye
    structural[2 + asset_count:2 + 2 * asset_count, changes] = -asset_eye
    rhs = [1.0, 2.0, *previous_weights, *(-previous_weights)]
    for row, (slope, intercept) in enumerate(friction_planes, start=2 + 2 * asset_count):
        structural[row, changes] = UTILITY_SCALE * slope * friction
        structural[row, cost_utility] = 1.0
        rhs.append(UTILITY_SCALE * intercept)

    identity = eye(scenario_count, format="csr")
    scenario_blocks = [csr_matrix(structural)]
    targets = [np.asarray(rhs)]
    for slope, intercept in log_tangents(min_gross, max_gross, model["return_tolerance"]):
        scenario_blocks.append(hstack([
            csr_matrix(-UTILITY_SCALE * slope * scenarios),
            csr_matrix((scenario_count, asset_count)), identity,
            csr_matrix((scenario_count, scenario_count + 2)),
        ]))
        targets.append(np.full(scenario_count, UTILITY_SCALE * intercept))
    # Dual of the worst-case probability allocation: each scenario has baseline
    # mass (1-gamma)/m and can receive up to 2*gamma/m additional mass.
    scenario_blocks.append(hstack([
        csr_matrix((scenario_count, 2 * asset_count)), -identity, -identity,
        csr_matrix(np.ones((scenario_count, 1))), csr_matrix((scenario_count, 1)),
    ]))
    targets.append(np.zeros(scenario_count))
    bounds = (
        [(0.0, cap) for cap in caps] + [(0.0, None)] * asset_count
        + [(None, None)] * scenario_count + [(0.0, None)] * scenario_count
        + [(None, None)] * 2
    )
    solution = linprog(
        objective, A_ub=vstack(scenario_blocks, format="csr"), b_ub=np.concatenate(targets),
        bounds=bounds, method="highs", options={"time_limit": 2.0},
    )
    if not solution.success:
        raise RuntimeError(f"Weight optimization failed: {solution.message}")
    weights = np.clip(solution.x[:asset_count], 0.0, caps)
    return weights / max(1.0, weights.sum())


def simulate_fill(positions, cash, weights, friction):
    """Size fractional trades in dollars at the opening marks."""
    before = float(positions.sum() + cash)

    def required_wealth(after):
        return after + friction * np.abs(weights * after - positions).sum() - before

    after = brentq(required_wealth, 0.0, before, xtol=1e-14)
    next_positions = weights * after
    next_cash = max(0.0, 1.0 - weights.sum()) * after
    traded = np.abs(next_positions - positions)
    if not np.isclose(next_positions.sum() + next_cash + traded.sum() * friction, before,
                      rtol=1e-12, atol=1e-13):
        raise ArithmeticError("Simulated fill failed the cash conservation check.")
    return next_positions, next_cash, float(traded.sum() / before), int((traded > before * 1e-10).sum())


def backtest(overnight, intraday, daily_moves, config, model, execution, end, benchmark=False):
    risk_free = config["risk_free_proxy"]
    symbols = [config["benchmark"]] if benchmark else config["universe"]
    dates = daily_moves.index
    start_index = int(dates.searchsorted(config["dates"]["start"]))
    stop_index = int(dates.searchsorted(end, side="right"))
    lag = execution["lag_sessions"]
    lookback = model["lookback_days"]
    if start_index - lag - lookback + 1 < 1 or stop_index <= start_index:
        raise ValueError("Insufficient history for the requested lookback, lag or evaluation dates.")
    months = dates.month.to_numpy()
    first_of_month = np.r_[True, dates.to_period("M")[1:] != dates.to_period("M")[:-1]]
    rebalance = first_of_month & ((months - 1) % execution["rebalance_months"] == 0)
    if not rebalance[start_index]:
        raise ValueError("The backtest must begin on a scheduled rebalance month’s first session.")
    fill_days = np.flatnonzero(rebalance[start_index:stop_index]) + start_index
    if benchmark:
        fill_days = fill_days[:1]
    signal_days = set(fill_days - lag)
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    over = overnight.loc[:, symbols].to_numpy()
    day = intraday.loc[:, symbols].to_numpy()
    moves = daily_moves.loc[:, symbols].to_numpy()
    caps = np.array([1.0 if asset == risk_free else model["sector_weight_cap"] for asset in symbols])

    positions = np.zeros(len(symbols))
    cash = 1.0
    previous_value = 1.0
    pending = {}
    rows = []
    for i in range(start_index - lag, stop_index):
        if i >= start_index:
            positions = positions * over[i]
            turnover, trades = 0.0, 0
            if i in pending:
                positions, cash, turnover, trades = simulate_fill(
                    positions, cash, pending.pop(i), friction,
                )
            positions = positions * day[i]
            value = float(positions.sum() + cash)
            rows.append((value / previous_value - 1.0, turnover, trades, cash / value))
            previous_value = value

        if i in signal_days:
            if benchmark:
                weights = np.ones(1)
            else:
                scenarios = moves[i - lookback + 1:i + 1]
                weights = robust_weights(scenarios, positions / previous_value, caps, model, friction)
            pending[i + lag] = weights

    daily_results = pd.DataFrame(
        rows, index=dates[start_index:stop_index], columns=["return", "turnover", "trades", "cash_weight"],
    )
    daily_results["risk_free"] = daily_moves[risk_free].reindex(daily_results.index)
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_results["risk_free"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    volatility = float(np.std(returns, ddof=1))
    excess_volatility = float(np.std(excess, ddof=1))
    return {
        "cagr": float(growth[-1] ** (ANNUAL_SESSIONS / len(returns)) - 1.0),
        "ann_vol": volatility * np.sqrt(ANNUAL_SESSIONS),
        "sharpe": float(returns.mean() / volatility * np.sqrt(ANNUAL_SESSIONS)) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * np.sqrt(ANNUAL_SESSIONS))
            if excess_volatility > 0 else None
        ),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * ANNUAL_SESSIONS),
        "n_trades": int(daily_results["trades"].sum()),
    }


def split_metrics(daily_results, split):
    return {
        "is": metrics(daily_results.loc[:split]),
        "oos": metrics(daily_results.loc[daily_results.index > split]),
        "full": metrics(daily_results),
    }


def search_cases(config):
    model, execution = config["model"], config["execution"]
    variants = config["robustness"]
    for parameter in ("ambiguity", "lookback_days"):
        for value in variants[parameter]:
            yield f"{parameter}={value}", {**model, parameter: value}, execution
    yield "higher_friction", model, {**execution, **variants["higher_friction"]}


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    model, execution = config["model"], config["execution"]
    symbols = list(dict.fromkeys([*config["universe"], config["benchmark"], config["risk_free_proxy"]]))
    if not dates["history_start"] < dates["start"] < dates["is_end"] < dates["end"]:
        raise ValueError("History, evaluation start, IS end and evaluation end must be in order.")
    if execution["lag_sessions"] < 1 or execution["rebalance_months"] not in (1, 2, 3, 4, 6, 12):
        raise ValueError("The lag must be positive and the rebalance interval must divide 12 months.")
    end_exclusive = (pd.Timestamp(dates["end"]) + pd.Timedelta(days=1)).date().isoformat()
    quotes, fetched_at = fetch_daily_table(symbols, dates["history_start"], end_exclusive)
    over, day, moves = price_relatives(quotes, symbols)
    if moves.index[-1] < pd.Timestamp(dates["end"]) - pd.Timedelta(days=4):
        raise ValueError("Yahoo Finance snapshot does not cover the configured end date.")
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    split = pd.Timestamp(dates["is_end"])
    trials = 0
    for name, test_model, test_execution in search_cases(config):
        result = backtest(over.loc[:split], day.loc[:split], moves.loc[:split], config,
                          test_model, test_execution, split)
        trials += 1
        print(json.dumps({"case": name, "is": metrics(result)}, allow_nan=False), flush=True)

    daily_results = backtest(over, day, moves, config, model, execution, dates["end"])
    trials += 1
    benchmark = backtest(over, day, moves, config, model, execution, dates["end"], benchmark=True)
    report = {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **split_metrics(daily_results, split),
        "benchmark": {"ticker": config["benchmark"], **split_metrics(benchmark, split)},
    }
    if min(report[period]["n_trades"] for period in ("is", "oos")) <= 0:
        raise RuntimeError("The official strategy must generate simulated trades in both periods.")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(report[period], allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(report['benchmark'], allow_nan=False)}")
    print("已回测 · pending review")
    print(f"RESULTS_JSON: {json.dumps(report, ensure_ascii=False, allow_nan=False)}")


if __name__ == "__main__":
    main()

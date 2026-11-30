"""Rolling box-robust recovery AVaR allocation, for research.

Paper: Robust portfolio selection under Recovery Average Value at Risk,
Cosimo Munari, Justin Plückebaum, Stefan Weber (2023).
https://arxiv.org/abs/2303.01167 (arXiv non-exclusive distribution license)
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Reference implementations, consulted for the CVaR formulation without copying code:
PyPortfolioOpt (MIT): https://pypi.org/project/pyportfolioopt/
https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_cvar.html
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Riskfolio-Lib (BSD-3-Clause): https://pypi.org/project/riskfolio-lib/
https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
QuantConnect related forum post (no code license found, read only):
https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/

Data source: Yahoo Finance (finance.yahoo.com via yfinance) and FRED (fred.stlouisfed.org).
yfinance (Apache-2.0): https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
Yahoo historical split convention: https://help.yahoo.com/kb/SLN28256.html
FRED financing series: https://fred.stlouisfed.org/series/DTB3
"""

import hashlib
import json
import signal
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import linprog
from scipy.sparse import eye, lil_matrix


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance split-adjusted OHLC (auto_adjust=False), with dividends and "
    "capital gains reinvested at the ex-date open in synthetic total-return units"
)


# --- DATA FETCH (network) ---
def cached_csv(cache_path, download):
    """Preserve the CSV payload after a single timestamp line."""
    if not cache_path.exists():
        payload = download()
        fetched_at = datetime.now(timezone.utc).isoformat()
        with NamedTemporaryFile(dir=cache_path.parent, delete=False) as output:
            temp_path = Path(output.name)
            try:
                output.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
                output.write(payload)
                output.close()
                temp_path.replace(cache_path)
            finally:
                temp_path.unlink(missing_ok=True)

    header, payload = cache_path.read_bytes().split(b"\n", 1)
    if not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {cache_path}")
    return payload, datetime.fromisoformat(header.split(b"=", 1)[1].decode("ascii"))


def fetch_data(config):
    """Return source tables before price adjustment, selection or date alignment."""
    from urllib.request import urlopen

    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    tickers = sorted({*config["universe"], *config["benchmark_weights"], config["cash_proxy"]})
    start, end = config["data_start"], config["end"]
    yahoo_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    query = json.dumps([tickers, start, yahoo_end])
    price_key = hashlib.sha256(query.encode()).hexdigest()[:16]
    series = config["financing_series"]
    if series != "DTB3":
        raise ValueError("financing_series must be DTB3 for the discount-basis rate proxy")
    rate_start = (
        pd.Timestamp(start) - pd.Timedelta(days=31 + config["rate_lag_calendar_days"])
    ).date().isoformat()

    def download_prices():
        with TemporaryDirectory(dir=cache) as library_cache:
            yf.set_tz_cache_location(library_cache)
            table = yf.download(
                tickers, start=start, end=yahoo_end, interval="1d", actions=True,
                auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
                multi_level_index=True, progress=False, threads=True, timeout=10,
            )
        if table is None or table.empty or any(
            ticker not in table["Open"] or table["Open"][ticker].isna().all()
            for ticker in tickers
        ):
            raise RuntimeError("Yahoo Finance did not return prices for the complete universe")
        # yfinance exposes the source table as a DataFrame rather than CSV bytes.
        return table.to_csv(lineterminator="\n").encode("utf-8")

    def download_rates():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={rate_start}&coed={end}"
        with urlopen(url, timeout=20) as response:
            payload = response.read()
        if not payload.splitlines() or not payload.splitlines()[0].endswith(b",DTB3"):
            raise RuntimeError("FRED did not return a DTB3 CSV")
        return payload

    price_csv, price_time = cached_csv(cache / f"yahoo_daily_{price_key}.csv", download_prices)
    rate_csv, rate_time = cached_csv(cache / f"fred_{series}_{rate_start}_{end}.csv", download_rates)
    prices = pd.read_csv(BytesIO(price_csv), header=[0, 1], index_col=0, parse_dates=True)
    rates = pd.read_csv(BytesIO(rate_csv), index_col=0, parse_dates=True, na_values=["."])
    return prices, rates, min(price_time, rate_time)
# --- END DATA FETCH ---


def total_return_prices(raw_prices):
    """Use forward distribution factors that are computable at each open."""
    raw_prices = raw_prices.sort_index()
    if raw_prices.index.has_duplicates:
        raise ValueError("Duplicate Yahoo Finance session dates")
    opens = raw_prices["Open"]
    closes = raw_prices["Close"].reindex(columns=opens.columns)
    dividends = raw_prices["Dividends"].reindex(columns=opens.columns)
    if "Capital Gains" in raw_prices.columns.get_level_values(0):
        gains = raw_prices["Capital Gains"].reindex(columns=opens.columns).fillna(0)
        dividends = dividends + gains
    for table in (opens, closes, dividends):
        if not np.isfinite(table.to_numpy()).all():
            raise ValueError("Incomplete Yahoo Finance session or distribution data")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (dividends < 0).any().any():
        raise ValueError("Invalid price or distribution")

    factor = (1.0 + dividends.div(opens)).cumprod()
    return opens * factor, closes * factor


def available_daily_rates(raw_rates, dates, config):
    rates = raw_rates[config["financing_series"]].dropna().sort_index()
    rates.index = rates.index + pd.Timedelta(days=config["rate_lag_calendar_days"])
    return rates.reindex(dates, method="ffill").clip(lower=0) / (100 * SESSIONS_PER_YEAR)


def worst_case_mean(values, box_width):
    # The support function of sum(delta)=0 and |delta_j|<=box_width/n
    # is box_width times the mean absolute deviation from a median.
    return values.mean() - box_width * np.abs(values - np.median(values)).mean()


def recovery_weights(returns, financing_rates, model):
    """Minimize worst-case recovery AVaR subject to a worst-case return floor."""
    scenarios, assets = returns.shape
    width = model["box_width"]
    caps = model["max_weight"]
    recovery = model["recovery"]
    fractions = [tier["fraction"] for tier in recovery]
    tails = [tier["tail_mass"] for tier in recovery]
    if not 0 <= width <= 1 or not 1 / assets <= caps <= 1 or model["liability_share"] < 0:
        raise ValueError("Invalid probability box, weight cap or liability share")
    if not recovery or fractions != sorted(set(fractions)) or not 0 <= fractions[0] <= fractions[-1] == 1:
        raise ValueError("Recovery fractions must increase to 1")
    if tails != sorted(tails) or not 0 < tails[0] <= tails[-1] <= (scenarios // 2) * (1 + width) / scenarios:
        raise ValueError("Tail masses must increase and fit inside the upper-weight half of the probability box")
    if not np.isfinite(returns).all() or not np.isfinite(financing_rates).all():
        raise ValueError("Missing scenario return or lagged financing rate")

    # Work in basis points to keep the risk and return constraints well scaled.
    returns = returns * 10_000
    financing_rates = financing_rates * 10_000
    liabilities = model["liability_share"] * 10_000 + financing_rates
    equal_weight_returns = returns.mean(axis=1)
    return_floor = min(financing_rates.mean(), worst_case_mean(equal_weight_returns, width))

    # Variables after the weights: max risk, one threshold and one hinge vector
    # per recovery tier, then a center and deviations for the robust mean.
    risk = assets
    tier_size = 1 + scenarios
    center = risk + 1 + len(recovery) * tier_size
    deviations = slice(center + 1, center + 1 + scenarios)
    width_lp = deviations.stop
    height_lp = len(recovery) * tier_size + 2 * scenarios + 1
    constraints = lil_matrix((height_lp, width_lp))
    rhs = np.zeros(height_lp)
    weights = slice(0, assets)
    identity = eye(scenarios, format="csr")

    for tier, (fraction, tail) in enumerate(zip(fractions, tails, strict=True)):
        row = tier * tier_size
        threshold = risk + 1 + tier * tier_size
        hinges = slice(threshold + 1, threshold + 1 + scenarios)
        scenario_rows = slice(row + 1, row + 1 + scenarios)

        # The worst distribution can give every loss in the tail probability
        # (1+width)/n and still satisfy the box and total-mass constraint.
        constraints[row, risk] = -1
        constraints[row, threshold] = 1
        constraints[row, hinges] = (1 + width) / (tail * scenarios)
        constraints[scenario_rows, weights] = -returns
        constraints[scenario_rows, threshold] = -1
        constraints[scenario_rows, hinges] = -identity
        rhs[scenario_rows] = -fraction * liabilities

    row = len(recovery) * tier_size
    positive = slice(row, row + scenarios)
    negative = slice(row + scenarios, row + 2 * scenarios)
    constraints[positive, weights] = returns
    constraints[positive, center] = -1
    constraints[positive, deviations] = -identity
    constraints[negative, weights] = -returns
    constraints[negative, center] = 1
    constraints[negative, deviations] = -identity
    constraints[-1, weights] = -returns.mean(axis=0)
    constraints[-1, deviations] = width / scenarios
    rhs[-1] = -return_floor

    objective = np.zeros(width_lp)
    objective[risk] = 1
    budget = np.zeros((1, width_lp))
    budget[0, weights] = 1
    free = (None, None)
    nonnegative = (0, None)
    bounds = [(0, caps)] * assets + [free]
    bounds += ([free] + [nonnegative] * scenarios) * len(recovery)
    bounds += [free] + [nonnegative] * scenarios
    solution = linprog(
        objective, A_ub=constraints.tocsr(), b_ub=rhs, A_eq=budget, b_eq=[1],
        bounds=bounds, method="highs", options={"time_limit": 5.0},
    )
    if not solution.success:
        raise RuntimeError(f"Recovery AVaR optimization failed: {solution.message}")
    target = np.clip(solution.x[weights], 0, caps)
    target /= target.sum()
    if worst_case_mean(returns @ target, width) < return_floor - 1e-6:
        raise RuntimeError("Solution breaches the worst-case return floor")
    return target


def monthly_schedule(dates, start, end, lag):
    """Map fill sessions to month-end signal sessions on the exchange calendar."""
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("lag_sessions must be a positive integer")
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    return {
        position + lag: position
        for position in month_ends
        if position + lag < len(dates) and start <= dates[position + lag] <= end
    }


def model_targets(closes, daily_rates, schedule, model):
    returns = closes.pct_change(fill_method=None).to_numpy()
    rates = daily_rates.to_numpy()
    lookback = model["lookback_sessions"]
    if not isinstance(lookback, int) or lookback < 2:
        raise ValueError("lookback_sessions must be an integer of at least two")
    targets = {}
    for fill, signal_day in schedule.items():
        first = signal_day + 1 - lookback
        if first < 1 or fill <= signal_day:
            raise ValueError("Insufficient warmup or invalid fill lag")
        window = slice(first, signal_day + 1)
        targets[closes.index[fill]] = recovery_weights(returns[window], rates[window], model)
    return targets


def resize_at_open(positions, cash, open_prices, target, friction):
    """Find the largest post-cost budget supportable by the current open marks."""
    current = positions * open_prices
    before = current.sum() + cash
    lower, upper = 0.0, before
    for _ in range(53):
        budget = (lower + upper) / 2
        proposed = target * budget
        gross = np.abs(proposed - current).sum()
        if proposed.sum() + friction * gross <= before:
            lower = budget
        else:
            upper = budget

    dollars = target * lower
    changes = np.abs(dollars - current)
    gross = changes.sum()
    cash = before - (dollars.sum() + friction * gross)
    if cash < 0:
        raise RuntimeError("Negative cash after open trades")
    return dollars / open_prices, cash, gross / before, int((changes > before * 1e-10).sum())


def backtest(opens, closes, targets, execution):
    costs = execution["cost_bps"]
    slippage = execution["slippage_bps"]
    friction = (costs + slippage) / 10_000
    if costs < 0 or slippage < 0 or not 0 <= friction < 1:
        raise ValueError("Invalid fee or slippage setting")
    cash = previous_value = 1.0
    positions = np.zeros(len(opens.columns))
    daily_results = []
    for date, open_prices, close_prices in zip(opens.index, opens.to_numpy(), closes.to_numpy(), strict=True):
        turnover = trades = 0
        if date in targets:
            positions, cash, turnover, trades = resize_at_open(positions, cash, open_prices, targets[date], friction)
        value = positions @ close_prices + cash
        daily_results.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Period too short or missing BIL returns")
    growth = np.r_[1, np.cumprod(1 + returns)]
    annualization = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualization),
        "sharpe": float(returns.mean() / volatility * annualization) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualization) if excess_volatility else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def run_model(opens, closes, rates, start, end, model, execution):
    schedule = monthly_schedule(closes.index, start, end, execution["lag_sessions"])
    targets = model_targets(closes, rates, schedule, model)
    return backtest(opens.loc[start:end], closes.loc[start:end], targets, execution)


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    start, split, end = (pd.Timestamp(config[key]) for key in ("start", "oos_start", "end"))
    if not pd.Timestamp(config["data_start"]) < start < split < end:
        raise ValueError("Invalid warmup and evaluation date order")
    if not isinstance(config["rate_lag_calendar_days"], int) or config["rate_lag_calendar_days"] < 7:
        raise ValueError("DTB3 publication buffer must be at least seven calendar days")
    raw_prices, raw_rates, fetched_at = fetch_data(config)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    opens, closes = total_return_prices(raw_prices)
    if closes.index[-1] < end - pd.Timedelta(days=4):
        raise ValueError("Price history ends before the requested evaluation period")
    rates = available_daily_rates(raw_rates, closes.index, config)
    risk_free = closes[config["cash_proxy"]].pct_change(fill_method=None)
    assets = config["universe"]
    model = config["model"]
    execution = config["execution"]

    print("ROBUSTNESS (IS ONLY)")
    is_end = split - pd.Timedelta(days=1)
    is_opens = opens.loc[:is_end, assets]
    is_closes = closes.loc[:is_end, assets]
    is_rates = rates.loc[:is_end]
    trials = 0
    for case in config["robustness"]:
        case_model = model | case.get("model", {})
        case_execution = execution | case.get("execution", {})
        path = run_model(is_opens, is_closes, is_rates, start, is_end, case_model, case_execution)
        trials += 1
        print(f"{case['name']}: {json.dumps(metrics(path, risk_free.loc[:is_end]), allow_nan=False)}")

    daily_results = run_model(opens[assets], closes[assets], rates, start, end, model, execution)
    trials += 1
    benchmark_weights = pd.Series(config["benchmark_weights"], dtype=float)
    if (benchmark_weights < 0).any() or not np.isclose(benchmark_weights.sum(), 1, rtol=0, atol=1e-12):
        raise ValueError("Benchmark weights must be nonnegative and sum to one")
    schedule = monthly_schedule(closes.index, start, end, execution["lag_sessions"])
    benchmark_targets = {closes.index[fill]: benchmark_weights.to_numpy() for fill in schedule}
    benchmark = backtest(
        opens.loc[start:end, benchmark_weights.index], closes.loc[start:end, benchmark_weights.index],
        benchmark_targets, execution,
    )
    output = {
        "strategy": config["strategy"],
        "data_range": {
            "start": daily_results.index[0].date().isoformat(),
            "end": daily_results.index[-1].date().isoformat(),
        },
    }
    periods = {"is": slice(None, is_end), "oos": slice(split, None), "full": slice(None)}
    for name, period in periods.items():
        output[name] = metrics(daily_results.loc[period], risk_free)
        benchmark_metrics = metrics(benchmark.loc[period], risk_free)
        print(f"{name.upper()} strategy: {json.dumps(output[name], allow_nan=False)}")
        print(f"{name.upper()} benchmark: {json.dumps(benchmark_metrics, allow_nan=False)}")
        if name == "full":
            output["benchmark"] = benchmark_metrics
    if any(output[period]["n_trades"] == 0 for period in ("is", "oos")):
        raise RuntimeError("The official strategy must have executions in both periods")
    print(f"BENCHMARK_WEIGHTS: {json.dumps(config['benchmark_weights'])}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(840)
    main()

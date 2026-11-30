"""Monthly ETF allocation using a fourth-order tail covariance slice.

Paper: A Tale of Tail Covariances (and Diversified Tails), Jan Rosenzweig
(2023), CC BY 4.0, https://arxiv.org/abs/2302.13646
https://arxiv.org/html/2302.13646v1
https://creativecommons.org/licenses/by/4.0/

Research references (ideas only):
Riskfolio-Lib Tutorial 37, BSD-3-Clause
https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2037%20-%20Mean%20Kurtosis%20Optimization.ipynb
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
highOrderPortfolios MVSK.R, GPL-3.0
https://github.com/dppalomar/highOrderPortfolios/blob/master/R/MVSK.R
https://cran.r-project.org/web/packages/highOrderPortfolios/index.html

Data source: Yahoo Finance daily prices and distributions via yfinance.
https://finance.yahoo.com/
https://help.yahoo.com/kb/SLN28256.html
yfinance (Apache-2.0), https://github.com/ranaroussi/yfinance
"""

from datetime import UTC, datetime
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize
import yaml


# --- DATA FETCH (network) ---
def fetch_raw_data(tickers, start, end):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    first = start.date().isoformat()
    stop = (end + pd.Timedelta(days=1)).date().isoformat()
    paths = {ticker: cache_dir / f"yahoo_{ticker}_{first}_{stop}.csv" for ticker in tickers}
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]

    if missing:
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as working_cache:
            # Keep the library's transient Yahoo session files local and out of the snapshots.
            yf.set_tz_cache_location(working_cache)
            for ticker in missing:
                history = yf.Ticker(ticker).history(
                    start=first, end=stop, interval="1d", auto_adjust=False,
                    actions=True, repair=False, timeout=12,
                )
                if history.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily history for {ticker}")
                stamp = datetime.now(UTC).isoformat()
                payload = history.to_csv(lineterminator="\n").encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                    temporary.write(f"# fetched_at={stamp}\n".encode("ascii") + payload)
                temporary_path.replace(paths[ticker])

    raw_tables = {}
    timestamps = []
    for ticker, path in paths.items():
        header, _, payload = path.read_bytes().partition(b"\n")
        prefix = b"# fetched_at="
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {path.name}")
        timestamps.append(datetime.fromisoformat(header[len(prefix):].decode("ascii")))
        raw_tables[ticker] = pd.read_csv(BytesIO(payload))
    return raw_tables, max(timestamps)
# --- END DATA FETCH ---


def prepare_prices(raw_tables, start, end):
    opens = {}
    closes = {}
    distributions = {}
    calendar = None
    for ticker, raw in raw_tables.items():
        if raw.empty or not {"Date", "Open", "Close", "Dividends", "Stock Splits"} <= set(raw.columns):
            raise ValueError(f"Missing Yahoo history fields for {ticker}")
        dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str[:10], format="%Y-%m-%d"))
        values = raw.set_index(dates)
        if not dates.is_monotonic_increasing or not dates.is_unique or dates.hasnans:
            raise ValueError(f"Invalid dates for {ticker}")
        if calendar is None:
            calendar = dates
        if not dates.equals(calendar):
            raise ValueError(f"Trading dates for {ticker} differ from the first ETF")
        opens[ticker] = values["Open"]
        closes[ticker] = values["Close"]
        distributions[ticker] = values["Dividends"] + values.get("Capital Gains", 0.0)

    if not (start <= calendar[0] <= start + pd.Timedelta(days=7)
            and end - pd.Timedelta(days=7) <= calendar[-1] <= end):
        raise ValueError("Yahoo history does not cover the requested date range")
    opens = pd.DataFrame(opens)
    closes = pd.DataFrame(closes)
    distributions = pd.DataFrame(distributions)
    previous_ex_price = closes.shift(1) - distributions
    for table in (opens, closes, distributions, previous_ex_price.iloc[1:]):
        if not np.isfinite(table.to_numpy()).all():
            raise ValueError("Nonfinite price or distribution in Yahoo history")
    if ((opens <= 0).any().any() or (closes <= 0).any().any()
            or (distributions < 0).any().any() or (previous_ex_price.iloc[1:] <= 0).any().any()):
        raise ValueError("Prices and ex-distribution references must be positive")

    # All prices are in Yahoo's split-adjusted units. The overnight ratio uses
    # today's open and distribution and the previous close.
    return opens / previous_ex_price, closes / opens


def target_weights(window, model):
    count = window.shape[1]
    centered = window - window.mean(axis=0)
    if model["risk_measure"] == "variance":
        risk = centered.T @ centered / len(centered)
    else:
        powered = centered ** (2 * model["tail_order"] - 1)
        scales = powered.std(axis=0, ddof=1)
        if np.any(scales <= 0):
            raise ValueError("Tail proxy has zero variation in the estimation window")
        tail_covariance = centered.T @ powered / len(centered)
        exposure = tail_covariance / scales
        risk = exposure @ exposure.T

    mean_diagonal = np.trace(risk) / count
    if not np.isfinite(mean_diagonal) or mean_diagonal <= 0:
        raise ValueError("Risk matrix has invalid scale")
    risk = risk / mean_diagonal + model["ridge"] * np.eye(count)
    cap = model["max_weight"]
    weights = np.full(count, 1.0 / count)
    if cap == 1.0 / count:
        return weights
    result = minimize(
        lambda w: 0.5 * w @ risk @ w,
        weights,
        jac=lambda w: risk @ w,
        method="SLSQP",
        bounds=[(0.0, cap)] * count,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0,
                     "jac": lambda w: np.ones_like(w)},
        options={"ftol": 1e-12, "maxiter": 100},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-9:
        raise RuntimeError(f"Target optimization failed: {result.message}")
    weights = np.clip(result.x, 0, cap)
    return weights / weights.sum()


def monthly_targets(returns, evaluation_start, model, lag_sessions):
    months = returns.index.to_period("M")
    month_end_rows = np.flatnonzero(months[:-1] != months[1:])
    windows = returns.to_numpy()
    lookback = model["lookback_sessions"]
    targets = {}
    equal_weight = np.full(windows.shape[1], 1.0 / windows.shape[1])
    for signal_row in month_end_rows:
        fill_row = signal_row + lag_sessions
        if fill_row >= len(returns) or returns.index[fill_row] < evaluation_start:
            continue
        first_row = signal_row + 1 - lookback
        if first_row < 1:
            raise ValueError("Insufficient history before the first monthly signal")
        window = windows[first_row:signal_row + 1]
        if model["risk_measure"] == "equal_weight":
            weights = equal_weight
        else:
            weights = target_weights(window, model)
        targets[returns.index[fill_row]] = weights
    if not targets:
        raise ValueError("No executable monthly targets in this period")
    return targets


def execute_at_open(open_positions, cash, weights, friction):
    value_at_open = open_positions.sum() + cash

    # The post-cost portfolio value determines the target dollars and hence the costs.
    def funding_gap(after_costs):
        traded = np.abs(weights * after_costs - open_positions).sum()
        return after_costs + friction * traded - value_at_open

    after_costs = brentq(funding_gap, 0.0, value_at_open, xtol=1e-14)
    changes = weights * after_costs - open_positions
    sales = np.maximum(-changes, 0.0)
    buys = np.maximum(changes, 0.0)
    cash += sales.sum() * (1.0 - friction)
    buy_cost = buys.sum() * (1.0 + friction)
    if buy_cost > cash:
        buys *= cash / buy_cost
    cash = max(0.0, cash - buys.sum() * (1.0 + friction))
    traded = buys + sales
    return (open_positions - sales + buys, cash, traded.sum() / value_at_open,
            int(np.count_nonzero(traded > 1e-10 * value_at_open)))


def backtest(overnight, intraday, assets, evaluation_start, model, execution):
    gross_open = overnight[assets]
    gross_intraday = intraday[assets]
    returns = gross_open * gross_intraday - 1.0
    targets = monthly_targets(returns, evaluation_start, model, execution["lag_sessions"])
    friction = (execution["commission_bps"] + execution["slippage_bps"]) * 1e-4
    positions = np.zeros(len(assets))
    cash = 1.0
    previous_value = cash
    records = []
    daily_open = gross_open.loc[evaluation_start:]
    daily_intraday = gross_intraday.loc[evaluation_start:]
    moves = zip(daily_open.index, daily_open.to_numpy(), daily_intraday.to_numpy(), strict=True)
    for day, open_move, intraday_move in moves:
        open_positions = positions * open_move
        turnover, trades = 0.0, 0
        if day in targets:
            open_positions, cash, turnover, trades = execute_at_open(open_positions, cash, targets[day], friction)
        positions = open_positions * intraday_move
        value = positions.sum() + cash
        records.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value
    return pd.DataFrame(records, index=daily_open.index, columns=["return", "turnover", "trades", "cash"])


def metrics(daily, risk_free):
    returns = daily["return"]
    differences = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    volatility = returns.std()
    excess_volatility = differences.std()
    return {
        "cagr": float(growth[-1] ** (252 / len(returns)) - 1.0),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(returns.mean() * np.sqrt(252) / volatility) if volatility > 0 else None,
        "sharpe_excess": float(differences.mean() * np.sqrt(252) / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily["turnover"].mean() * 252),
        "n_trades": int(daily["trades"].sum()),
    }


def tail_means(daily):
    ordered = np.sort(daily["return"].to_numpy())
    count = int(np.ceil(0.05 * len(ordered)))
    return {"bottom_5pct_mean": float(ordered[:count].mean()),
            "top_5pct_mean": float(ordered[-count:].mean())}


def validate_spec(model, execution, asset_count):
    if (model["risk_measure"] not in {"tail_covariance", "variance"}
            or not isinstance(model["tail_order"], int) or model["tail_order"] < 2
            or not isinstance(model["lookback_sessions"], int) or model["lookback_sessions"] < 2
            or not 1.0 / asset_count <= model["max_weight"] <= 1.0
            or not np.isfinite(model["ridge"]) or model["ridge"] <= 0):
        raise ValueError("Invalid risk model settings")
    commission, slippage = execution["commission_bps"], execution["slippage_bps"]
    if (not isinstance(execution["lag_sessions"], int) or execution["lag_sessions"] < 1
            or not (commission >= 0 and slippage >= 0 and commission + slippage < 10_000)):
        raise ValueError("Invalid execution settings")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = {name: pd.Timestamp(value) for name, value in config["dates"].items()}
    start = dates["data_start"]
    evaluation_start = dates["evaluation_start"]
    oos_start = dates["oos_start"]
    end = dates["end"]
    if not start < evaluation_start < oos_start < end:
        raise ValueError("Dates must be ordered as data start, evaluation start, OOS start, end")
    assets = config["universe"]["assets"]
    bill_ticker = config["universe"]["risk_free"]
    tickers = [*assets, bill_ticker]
    if (len(assets) < 2 or len(set(tickers)) != len(tickers)
            or any(re.fullmatch(r"[A-Z]{1,5}", ticker) is None for ticker in tickers)):
        raise ValueError("Expected distinct plain ETF symbols and a separate cash proxy")
    model, execution = config["model"], config["execution"]
    validate_spec(model, execution, len(assets))
    raw_tables, fetched_at = fetch_raw_data(tickers, start, end)
    overnight, intraday = prepare_prices(raw_tables, start, end)
    risk_free = overnight[bill_ticker] * intraday[bill_ticker] - 1.0
    first_day = risk_free.index[risk_free.index.searchsorted(evaluation_start)]
    risk_free.at[first_day] = intraday.at[first_day, bill_ticker] - 1.0
    split = overnight.index.searchsorted(oos_start)

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (auto_adjust=False); ex-date distributions in total-return ratios")
    print("ROBUSTNESS (IS only)")
    trials = 0
    for variant in config["robustness"]:
        alternative_model = model | variant.get("model", {})
        alternative_execution = execution | variant.get("execution", {})
        validate_spec(alternative_model, alternative_execution, len(assets))
        daily = backtest(overnight.iloc[:split], intraday.iloc[:split], assets, evaluation_start,
                         alternative_model, alternative_execution)
        trials += 1
        print(f"{variant['label']}: " + json.dumps(metrics(daily, risk_free) | tail_means(daily), allow_nan=False))

    daily = backtest(overnight, intraday, assets, evaluation_start, model, execution)
    trials += 1
    benchmark = backtest(overnight, intraday, assets, evaluation_start,
                         model | {"risk_measure": "equal_weight"}, execution)
    periods = {"is": daily.loc[daily.index < oos_start], "oos": daily.loc[oos_start:], "full": daily}
    if any(period["trades"].sum() <= 0 for period in periods.values()) or not (daily["cash"] >= 0).all():
        raise RuntimeError("Expected simulated trades in both periods and nonnegative cash")
    results = {
        "strategy": config["strategy"],
        "data_range": {"start": first_day.date().isoformat(), "end": daily.index[-1].date().isoformat()},
        **{label: metrics(period, risk_free) for label, period in periods.items()},
        "benchmark": {"name": "monthly_equal_weight", **metrics(benchmark, risk_free)},
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: " + json.dumps(results[label], allow_nan=False))
    for label, period in (periods | {"benchmark": benchmark}).items():
        print(f"TAIL {label.upper()}: " + json.dumps(tail_means(period), allow_nan=False))
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

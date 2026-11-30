"""C494 adaptation using forward forecasts of downside risk for ETFs.

Source (CC BY-NC-SA 4.0): https://arxiv.org/abs/2411.19649
Full paper: https://arxiv.org/html/2411.19649v1
Data statement link (no license located, no data used):
https://github.com/GeminiLn/EarningsCall_Dataset
Data source: Yahoo Finance (finance.yahoo.com), through yfinance.

Research references, no borrowed code:
PyPortfolioOpt (MIT):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
https://pypi.org/project/pyportfolioopt/
Autoformer (MIT): https://github.com/thuml/Autoformer/blob/main/models/Autoformer.py
https://github.com/thuml/Autoformer/blob/main/LICENSE
CovRegpy (CC BY-NC 4.0 per PyPI):
https://github.com/Cole-vJ/CovRegpy/blob/main/CovRegpy_DCC.py
https://pypi.org/project/CovRegpy/
QuantConnect tutorial overview (no notebook license shown, read only):
https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml
from scipy.linalg import solve
from scipy.optimize import brentq, minimize


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return unadjusted yfinance tables and their capture timestamps."""
    import re
    import tempfile
    from io import BytesIO
    from pathlib import Path

    from yfinance import config as yahoo_config
    from yfinance._http import new_session
    from yfinance.scrapers.history import PriceHistory

    class YahooChartTransport:
        def __init__(self, session):
            self.session = session

        def get(self, url, params, timeout):
            # Daily public chart calls need no Yahoo cookie or consent endpoints.
            prefix = "https://query2.finance.yahoo.com/v8/finance/chart/"
            if not url.startswith(prefix):
                raise ValueError(f"Unexpected Yahoo chart URL {url}")
            endpoints = (url, url.replace("query2.", "query1.", 1))
            for endpoint in endpoints:
                try:
                    response = self.session.get(
                        endpoint, params=params, timeout=timeout, allow_redirects=False
                    )
                    if response.status_code != 200:
                        raise RuntimeError(f"HTTP {response.status_code} from {endpoint}")
                except (OSError, RuntimeError) as error:
                    last_error = error
                else:
                    return response
            raise RuntimeError(f"Yahoo chart download failed for {url}") from last_error

        cache_get = get

    root = Path("data_cache")
    root.mkdir(exist_ok=True)
    tables, fetched_at = {}, {}
    yahoo_config.debug.hide_exceptions = False
    with new_session() as session:
        chart = YahooChartTransport(session)
        for symbol in symbols:
            if not re.fullmatch(r"[A-Z]{1,6}", symbol):
                raise ValueError(f"Unsupported ETF ticker {symbol}")
            path = root / f"{symbol}_{start.date()}_{end.date()}.csv"
            if not path.exists():
                quotes = PriceHistory(chart, symbol, "America/New_York", session=session).history(
                    start=str(start.date()),
                    end=str(end.date()),
                    interval="1d",
                    actions=True,
                    auto_adjust=False,
                    repair=False,
                    timeout=10,
                )
                if quotes.empty:
                    raise ValueError(f"Yahoo returned no bars for {symbol}")
                timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                # The chart endpoint sends JSON. Preserve the full yfinance table as CSV.
                raw_csv = quotes.to_csv(lineterminator="\n").encode("utf-8")
                with tempfile.NamedTemporaryFile(dir=root, delete=False) as staging:
                    temporary = Path(staging.name)
                    try:
                        staging.write(f"# fetched_at={timestamp}\n".encode() + raw_csv)
                        staging.close()
                        temporary.replace(path)
                    finally:
                        temporary.unlink(missing_ok=True)
            header, raw_csv = path.read_bytes().split(b"\n", 1)
            prefix = b"# fetched_at="
            if not header.startswith(prefix):
                raise ValueError(f"Missing capture time in {path}")
            fetched_at[symbol] = datetime.fromisoformat(header[len(prefix):].decode())
            tables[symbol] = pd.read_csv(BytesIO(raw_csv), index_col=0)
    return tables, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class MarketMoves:
    overnight: pd.DataFrame
    intraday: pd.DataFrame
    close_returns: pd.DataFrame


def market_moves(raw_tables, symbols, warmup_start, end):
    tables = {}
    for symbol in symbols:
        table = raw_tables[symbol].copy()
        table.index = pd.to_datetime(table.index, utc=True).tz_convert("America/New_York")
        table.index = table.index.tz_localize(None).normalize()
        table = table.loc[warmup_start:end]
        if table.empty or not table.index.is_unique or not table.index.is_monotonic_increasing:
            raise ValueError(f"Missing or unordered daily bars for {symbol}")
        tables[symbol] = table

    sessions = tables[symbols[0]].index
    if sessions[0] - warmup_start > pd.Timedelta(days=7) or end - sessions[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo bars do not cover the configured date range")
    distributions = {}
    for symbol, table in tables.items():
        if not table.index.equals(sessions):
            raise ValueError(f"Session dates for {symbol} differ from {symbols[0]}")
        distributions[symbol] = table["Dividends"] + table.get("Capital Gains", 0.0)

    opens = pd.DataFrame({symbol: table["Open"] for symbol, table in tables.items()})
    closes = pd.DataFrame({symbol: table["Close"] for symbol, table in tables.items()})
    dividends = pd.DataFrame(distributions)
    for field in (opens, closes, dividends):
        if not np.isfinite(field.to_numpy()).all():
            raise ValueError("Nonfinite price or distribution in the daily bars")
    if (opens <= 0).any().any() or (closes <= 0).any().any() or (dividends < 0).any().any():
        raise ValueError("Invalid price or distribution in the daily bars")

    overnight = (opens + dividends) / closes.shift(1)
    intraday = closes / opens
    return MarketMoves(overnight, intraday, overnight * intraday - 1.0)


def downside_statistics(daily_returns, windows):
    """Rolling lower-triangular downside moments published as of each close."""
    lower = np.tril_indices(daily_returns.shape[1])
    downside = daily_returns.clip(upper=0).to_numpy() * 100.0
    pairs = downside[:, lower[0]] * downside[:, lower[1]]
    observations = pd.DataFrame(pairs, index=daily_returns.index)
    moments = {length: observations.rolling(length).mean().to_numpy() for length in windows}
    return moments, lower


@dataclass(frozen=True)
class RiskForecast:
    center: np.ndarray
    scale: np.ndarray
    coefficients: np.ndarray
    mean_risk: np.ndarray

    def predict(self, current):
        return self.mean_risk + ((current - self.center) / self.scale) @ self.coefficients


def fit_risk_forecast(features, realized, cutoff, model, penalty):
    horizon = model["forecast_sessions"]
    last_origin = cutoff - horizon
    first_origin = max(model["feature_windows"][-1], cutoff - model["training_sessions"] + 1)
    origins = np.arange(last_origin, first_origin - 1, -model["sample_stride"])[::-1]
    if len(origins) < 40:
        raise ValueError("Too little warmup for the forward risk model")

    # The label for origin i is the moment of returns i+1 through i+horizon.
    predictor_rows = features[origins]
    target_rows = realized[origins + horizon]
    center = predictor_rows.mean(axis=0)
    scale = predictor_rows.std(axis=0)
    scale = np.where(scale > 1e-12, scale, 1.0)
    mean_risk = target_rows.mean(axis=0)
    design = (predictor_rows - center) / scale
    labels = target_rows - mean_risk

    # Use the dual ridge system when there are fewer observations than predictors.
    gram = design @ design.T
    gram.flat[:: len(origins) + 1] += len(origins) * penalty
    coefficients = design.T @ solve(gram, labels, assume_a="pos")
    return RiskForecast(center, scale, coefficients, mean_risk)


def optimize_weights(prediction, lower, size, model):
    matrix = np.zeros((size, size))
    matrix[lower] = prediction
    matrix[(lower[1], lower[0])] = prediction
    eigenvalues, eigenvectors = np.linalg.eigh(matrix)
    matrix = (eigenvectors * np.maximum(eigenvalues, 0.0)) @ eigenvectors.T
    shrinkage = model["diagonal_shrinkage"]
    matrix = (1.0 - shrinkage) * matrix + shrinkage * np.diag(np.diag(matrix))
    average_risk = np.trace(matrix) / size
    equal_weight = np.full(size, 1.0 / size)
    if average_risk <= 1e-12:
        return equal_weight
    matrix /= average_risk
    result = minimize(
        lambda weights: 0.5 * weights @ matrix @ weights,
        equal_weight,
        jac=lambda weights: matrix @ weights,
        bounds=[(0.0, model["max_weight"])] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        method="SLSQP",
        options={"ftol": 1e-11, "maxiter": 100},
    )
    if not result.success:
        raise RuntimeError(f"Downside optimization failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    return weights / weights.sum()


def scheduled_sessions(sessions, start):
    month = sessions.to_period("M")
    return np.flatnonzero((sessions >= start) & ~month.duplicated())


def risk_targets(daily_returns, first_session, is_end, lag, model, penalty):
    sessions = daily_returns.index
    size = daily_returns.shape[1]
    windows = model["feature_windows"]
    horizon = model["forecast_sessions"]
    moments, lower = downside_statistics(daily_returns, set(windows) | {horizon})
    features = np.concatenate([moments[length] for length in windows], axis=1)
    is_cutoff = sessions.searchsorted(is_end, side="right") - 1
    fitted_cutoff = None
    targets = {}
    for fill_idx in scheduled_sessions(sessions, first_session):
        signal_idx = fill_idx - lag
        if signal_idx < max(windows):
            raise ValueError("Too little warmup to compute the first downside signal")
        prediction = moments[windows[-1]][signal_idx]
        if penalty is not None:
            cutoff = min(signal_idx, is_cutoff)
            if cutoff != fitted_cutoff:
                forecast = fit_risk_forecast(features, moments[horizon], cutoff, model, penalty)
                fitted_cutoff = cutoff
            prediction = forecast.predict(features[signal_idx])
        targets[sessions[fill_idx]] = optimize_weights(prediction, lower, size, model)
    return targets


def rebalance(positions, cash, target, friction):
    opening_value = positions.sum() + cash
    marked_weights = positions / opening_value

    # Solve for the invested fraction after funding both sides' costs at the open.
    def budget_gap(invested):
        traded = np.abs(invested * target - marked_weights).sum()
        return 1.0 - invested - friction * traded

    invested = brentq(budget_gap, 0.0, 1.0, xtol=1e-14)
    target_positions = opening_value * invested * target
    orders = np.abs(target_positions - positions)
    traded_value = orders.sum()
    remaining_cash = opening_value - target_positions.sum() - friction * traded_value
    if remaining_cash < -1e-12 * opening_value:
        raise RuntimeError("Rebalance exceeded cash available at the open")
    trade_count = int(np.count_nonzero(orders > opening_value * 1e-10))
    return target_positions, max(remaining_cash, 0.0), traded_value / opening_value, trade_count


def backtest(overnight, intraday, targets, friction):
    positions = np.zeros(overnight.shape[1])
    cash, prior_value = 1.0, 1.0
    values = []
    for date, overnight_move, intraday_move in zip(
        overnight.index, overnight.to_numpy(), intraday.to_numpy(), strict=True
    ):
        positions *= overnight_move
        turnover, trades = 0.0, 0
        if date in targets:
            positions, cash, turnover, trades = rebalance(positions, cash, targets[date], friction)
        positions *= intraday_move
        closing_value = positions.sum() + cash
        values.append((closing_value / prior_value - 1.0, turnover, trades))
        prior_value = closing_value
    return pd.DataFrame(values, index=overnight.index, columns=["return", "turnover", "n_trades"])


def metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    if len(returns) < 2:
        raise ValueError("A report period must have at least two sessions")
    excess = returns - risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    years = len(returns) / 252.0
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(252)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(252)) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, is_end):
    return {
        "is": metrics(daily_results.loc[:is_end], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index > is_end], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def validate_config(cfg):
    model = cfg["model"]
    execution = cfg["execution"]
    tickers = cfg["universe"] + [cfg["risk_free_proxy"]]
    windows = model["feature_windows"]
    if len(tickers) != len(set(tickers)) or len(cfg["universe"]) < 2:
        raise ValueError("Use distinct investment ETFs and a distinct risk-free proxy")
    if windows != sorted(set(windows)) or not windows or windows[0] < 1:
        raise ValueError("Feature windows must be distinct, increasing positive session counts")
    if min(model["forecast_sessions"], model["training_sessions"], model["sample_stride"]) < 1:
        raise ValueError("Model session counts must be positive")
    if model["ridge_penalty"] <= 0 or not 0 <= model["diagonal_shrinkage"] <= 1:
        raise ValueError("Invalid ridge penalty or diagonal shrinkage")
    if not 1 / len(cfg["universe"]) <= model["max_weight"] <= 1:
        raise ValueError("Weight cap makes full investment infeasible")
    if execution["lag_sessions"] < 1 or min(execution["cost_bps"], execution["slippage_bps"]) < 0:
        raise ValueError("Invalid execution lag, cost or slippage")
    if execution["cost_bps"] + execution["slippage_bps"] >= 10000:
        raise ValueError("Combined friction must be below the trade's full value")
    multipliers = cfg["robustness"]["ridge_multipliers"]
    if len(set(multipliers)) < 2 or any(x <= 0 or x == 1 for x in multipliers):
        raise ValueError("Use at least two non-default positive ridge multipliers")


def main():
    with open("config.yaml", encoding="utf-8") as source:
        config = yaml.safe_load(source)
    validate_config(config)
    names = config["universe"]
    proxy = config["risk_free_proxy"]
    dates = config["dates"]
    warmup_start, start, is_end, end = (pd.Timestamp(dates[key]) for key in (
        "warmup_start", "start", "is_end", "end"
    ))
    if not warmup_start < start < is_end < end:
        raise ValueError("Dates must increase from warmup through the final session")
    execution = config["execution"]
    model = config["model"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000.0
    lag = execution["lag_sessions"]

    raw_tables, fetched_at = fetch_data(names + [proxy], warmup_start, end + pd.Timedelta(days=1))
    moves = market_moves(raw_tables, names + [proxy], warmup_start, end)
    print(f"DATA_FETCHED_AT: {max(fetched_at.values()).isoformat(timespec='seconds')}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized open/close with ex-date distribution reinvestment")

    close_returns = moves.close_returns[names]
    overnight, intraday = moves.overnight.loc[start:, names], moves.intraday.loc[start:, names]
    risk_free = moves.close_returns[proxy]
    is_overnight, is_intraday = overnight.loc[:is_end], intraday.loc[:is_end]
    is_returns = close_returns.loc[:is_end]
    penalty = model["ridge_penalty"]
    base_targets = risk_targets(is_returns, start, is_end, lag, model, penalty)
    base_is = backtest(is_overnight, is_intraday, base_targets, friction)

    print("ROBUSTNESS (IS only)")
    print("Default: " + json.dumps(metrics(base_is, risk_free), allow_nan=False))
    trials = 1
    variants = [(f"Ridge penalty {multiplier:g}x", penalty * multiplier)
                for multiplier in dict.fromkeys(config["robustness"]["ridge_multipliers"])]
    variants.append((f"Trailing {model['feature_windows'][-1]}-session downside moment", None))
    for label, variant_penalty in variants:
        targets = risk_targets(is_returns, start, is_end, lag, model, variant_penalty)
        daily = backtest(is_overnight, is_intraday, targets, friction)
        trials += 1
        print(f"{label}: " + json.dumps(metrics(daily, risk_free), allow_nan=False))

    official_targets = risk_targets(close_returns, start, is_end, lag, model, penalty)
    official = backtest(overnight, intraday, official_targets, friction)
    pd.testing.assert_frame_equal(official.loc[:is_end], base_is)
    periods = period_metrics(official, risk_free, is_end)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) == 0:
        raise RuntimeError("No simulated fills in at least one official period")

    equal_weight = np.full(len(names), 1.0 / len(names))
    benchmark_targets = {date: equal_weight for date in official_targets}
    benchmark = backtest(overnight, intraday, benchmark_targets, friction)
    benchmark_periods = period_metrics(benchmark, risk_free, is_end)
    for name, summary in periods.items():
        print(f"{name.upper()}: " + json.dumps(summary, allow_nan=False))
        print(f"BENCHMARK equal-weight {name.upper()}: " + json.dumps(benchmark_periods[name], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    output = {
        "strategy": config["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        **periods,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(output, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

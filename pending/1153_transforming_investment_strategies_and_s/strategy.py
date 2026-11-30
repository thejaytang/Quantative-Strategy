"""Sector ETF allocation using hierarchical risk parity and a ridge forecast.

Paper: Tian Tian, Ricky Cooper, Jiahao Deng, and Qingquan Zhang (2024),
Transforming Investment Strategies and Strategic Decision-Making: Unveiling a
Novel Methodology for Enhanced Performance and Risk Management in Financial Markets.
https://arxiv.org/abs/2405.01892 (arXiv perpetual non-exclusive license).

Research references (no source code copied):
https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/hierarchical_portfolio.py
    PyPortfolioOpt `HRPOpt`, MIT, correlation distance and recursive bisection.
https://pypi.org/project/pyportfolioopt/ (same package, MIT).
https://github.com/stefan-jansen/machine-learning-for-trading/blob/second-edition/05_strategy_evaluation/02_backtest_with_pf_optimization.ipynb
    Stefan Jansen, second-edition Zipline notebook, license unspecified in that
    snapshot, consulted for historical windows and explicit execution frictions.
https://www.sec.gov/Archives/edgar/data/1064641/000095013507007332/b67232a1nvcsr.txt
    Historical reference for the nine original Select Sector SPDR funds (SEC filing,
    no code license).

Data source: Yahoo Finance daily bars and cash distributions via yfinance
(finance.yahoo.com). All performance is calculated locally.
"""

import json
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return the untouched yfinance table and its original fetch time."""
    cache_dir = Path("data_cache")
    last = pd.Timestamp(end)
    stop = (last + pd.Timedelta(days=1)).date()
    identity = ("yfinance-daily-ohlc-actions-v1", symbols, str(start), str(stop))
    key = sha256(repr(identity).encode()).hexdigest()[:16]
    snapshot = cache_dir / f"yahoo_{key}.csv"
    if not snapshot.exists():
        download_snapshot(snapshot, symbols, start, stop, last)

    with snapshot.open("rb") as source:
        metadata = source.readline().decode("utf-8").strip()
        if not metadata.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch time in {snapshot}")
        fetched_at = metadata.removeprefix("# fetched_at=")
        datetime.fromisoformat(fetched_at)
        table = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at


def download_snapshot(snapshot, symbols, start, stop, last):
    import yfinance as yf

    snapshot.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=snapshot.parent, prefix="yfinance-") as temp_dir:
        yf.set_tz_cache_location(temp_dir)
        table = yf.download(
            symbols, start=str(start), end=str(stop), interval="1d",
            auto_adjust=False, actions=True, repair=False, ignore_tz=True,
            group_by="column", multi_level_index=True, threads=5,
            progress=False, timeout=12,
        )
        if table is None or table.empty:
            raise RuntimeError("Yahoo Finance returned no daily data.")
        if any(field not in table.columns.get_level_values(0)
               for field in ("Open", "Close", "Dividends")):
            raise RuntimeError("Yahoo Finance response is missing daily bars or actions.")
        closes = table["Close"].reindex(columns=symbols)
        if closes.isna().any().any():
            incomplete = closes.columns[closes.isna().any()].tolist()
            raise RuntimeError(f"Incomplete Yahoo Finance history for {incomplete}.")
        if (table.index[0] > pd.Timestamp(start) + pd.Timedelta(days=5)
                or table.index[-1] < last - pd.Timedelta(days=5)):
            raise RuntimeError("Yahoo Finance response does not cover the requested dates.")

        fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
        serialized = table.to_csv(lineterminator="\n").encode("utf-8")
        temp_snapshot = Path(temp_dir) / "snapshot.csv"
        temp_snapshot.write_bytes(f"# fetched_at={fetched_at}\n".encode() + serialized)
        temp_snapshot.replace(snapshot)
# --- END DATA FETCH ---


def market_arrays(table, symbols):
    if not table.index.is_monotonic_increasing or not table.index.is_unique:
        raise ValueError("Market data sessions must be sorted and unique.")
    opens = table["Open"].loc[:, symbols]
    closes = table["Close"].loc[:, symbols]
    distributions = table["Dividends"].loc[:, symbols]
    if "Capital Gains" in table.columns.get_level_values(0):
        distributions += table["Capital Gains"].reindex(columns=symbols).fillna(0)
    for prices in (opens, closes):
        values = prices.to_numpy()
        if not np.isfinite(values).all() or (values <= 0).any():
            raise ValueError("Opening and closing prices must be finite and positive.")
    if not np.isfinite(distributions.to_numpy()).all() or distributions.lt(0).any().any():
        raise ValueError("Missing cash distribution observations.")
    previous_close = closes.shift(1)
    # The first bar can start a new portfolio at its open with no overnight exposure.
    previous_close.iloc[0] = opens.iloc[0]
    return {
        "gap": opens / previous_close,
        "intraday": closes / opens,
        "distribution": distributions / previous_close,
        "total_gross": (closes + distributions) / previous_close,
    }


def hierarchical_weights(returns, method):
    covariance = np.cov(returns, rowvar=False, ddof=1)
    volatility = np.sqrt(np.diag(covariance))
    if (volatility <= 0).any():
        raise ValueError("HRP requires nonzero trailing variance.")
    correlation = covariance / np.outer(volatility, volatility)
    distances = np.sqrt(np.clip((1 - correlation) / 2, 0, 1))
    np.fill_diagonal(distances, 0)
    tree = linkage(squareform(distances, checks=False), method=method)
    weights = np.zeros(returns.shape[1])

    def cluster_variance(members):
        block = covariance[np.ix_(members, members)]
        local_weights = 1 / np.diag(block)
        local_weights /= local_weights.sum()
        return float(local_weights @ block @ local_weights)

    def allocate(members, allocation):
        if len(members) == 1:
            weights[members[0]] = allocation
            return
        midpoint = len(members) // 2
        left, right = members[:midpoint], members[midpoint:]
        left_risk, right_risk = cluster_variance(left), cluster_variance(right)
        left_share = right_risk / (left_risk + right_risk)
        allocate(left, allocation * left_share)
        allocate(right, allocation * (1 - left_share))

    allocate(leaves_list(tree), 1.0)
    return weights


def monthly_risk_signals(daily_returns, lookback, method):
    dates = daily_returns.index
    signals = pd.DataFrame(np.nan, index=dates, columns=daily_returns.columns)
    first_sessions = np.flatnonzero(~dates.to_period("M").duplicated())
    for row in first_sessions[first_sessions >= lookback]:
        history = daily_returns.iloc[row - lookback + 1 : row + 1].to_numpy()
        signals.iloc[row] = hierarchical_weights(history, method)
    return signals


def rebalance_at_open(positions, cash, weights, friction):
    value = float(positions.sum() + cash)
    # Solve the self-financing target using only opening values. The lower
    # bracket stays affordable when buy and sell costs are both charged.
    low, high = value * (1 - friction) / (1 + friction), value
    for _ in range(48):
        midpoint = (low + high) / 2
        spent = midpoint + friction * np.abs(midpoint * weights - positions).sum()
        if spent <= value:
            low = midpoint
        else:
            high = midpoint
    targets = low * weights
    changes = np.abs(targets - positions)
    notional = float(changes.sum())
    residual = value - float(targets.sum()) - notional * friction
    if residual < -1e-12 * value:
        raise ArithmeticError("Opening trade exceeded the cash budget.")
    return targets, max(0.0, residual), notional / value, int(
        np.count_nonzero(changes > 1e-10 * value)
    )


def simulate(market, targets, friction):
    """Simulate fractional fills, accruing distributions to prior-close positions."""
    dates, symbols = targets.index, targets.columns
    gaps, session_moves, distributions = (
        market[field].loc[dates, symbols].to_numpy()
        for field in ("gap", "intraday", "distribution")
    )
    positions = np.zeros(len(symbols))
    cash, previous_value = 1.0, 1.0
    daily_rows = []
    for weights, gap, move, distribution in zip(
        targets.to_numpy(), gaps, session_moves, distributions, strict=True
    ):
        distribution_cash = float(positions @ distribution)
        positions *= gap
        turnover, n_trades = 0.0, 0
        if np.isfinite(weights).all():
            positions, cash, turnover, n_trades = rebalance_at_open(
                positions, cash, weights, friction
            )
        positions *= move
        cash += distribution_cash
        value = float(positions.sum() + cash)
        daily_rows.append((value / previous_value - 1, turnover, n_trades, cash))
        previous_value = value
    return pd.DataFrame(
        daily_rows, index=dates, columns=["return", "turnover", "n_trades", "cash"]
    )


def factor_features(total_gross, reference_return, config, lookbacks):
    factors = {}
    for symbol in config["market_factors"]:
        factors[symbol] = total_gross[symbol]
    for symbol in config["style_factors"]:
        factors[f"{symbol}_relative"] = total_gross[symbol] / total_gross[config["benchmark"]]
    factors["hrp_reference"] = 1 + reference_return
    levels = pd.DataFrame(factors).cumprod()
    return pd.concat(
        [levels.pct_change(days).add_suffix(f"_{days}d") for days in lookbacks],
        axis=1,
    )


def allocation_targets(market, config, model, use_forecast):
    universe = config["universe"]
    defensive = config["defensive_etf"]
    lag = config["execution"]["lag_sessions"]
    start = pd.Timestamp(config["start"])
    gross = market["total_gross"]
    risk_signals = monthly_risk_signals(
        gross[universe] - 1, model["risk_lookback"], model["linkage"]
    )
    targets = risk_signals.copy()
    targets[defensive] = np.where(risk_signals.notna().all(axis=1), 0.0, np.nan)
    if not use_forecast:
        return targets.shift(lag).loc[start:]

    reference_targets = risk_signals.shift(lag)
    first_reference_day = reference_targets.first_valid_index()
    if first_reference_day is None:
        raise ValueError("Insufficient market history to build the HRP reference.")
    reference = simulate(market, reference_targets, friction=0)["return"]
    reference = reference.mask(reference.index < first_reference_day)
    features = factor_features(gross, reference, config, model["momentum_lookbacks"])
    horizon = model["forecast_horizon"]
    relative = ((1 + reference) / gross[defensive]).cumprod()
    # Forecast from execution-day close to the close horizon sessions later.
    label_span = lag + horizon
    labels = relative.shift(-label_span) / relative.shift(-lag) - 1
    horizon_vol = reference.rolling(model["risk_lookback"]).std() * np.sqrt(horizon)
    dates = gross.index
    first_test_row = dates.searchsorted(start)
    last_is_row = dates.searchsorted(pd.Timestamp(config["is_end"]), side="right") - 1
    signal_rows = np.flatnonzero(risk_signals.notna().all(axis=1).to_numpy())
    targets.iloc[:, :] = np.nan
    fitted_cutoff = None
    for row in signal_rows:
        if not first_test_row <= row + lag < len(dates):
            continue
        cutoff = min(row, last_is_row)
        if fitted_cutoff != cutoff:
            # The latest possible training label ends on the fit cutoff session.
            stop = cutoff - label_span + 1
            train = features.iloc[:stop].join(labels.rename("target")).dropna()
            train = train.tail(model["training_window"])
            if len(train) < model["training_window"]:
                raise ValueError(f"Insufficient matured labels at {dates[cutoff].date()}.")
            predictor = make_pipeline(StandardScaler(), Ridge(alpha=model["ridge_alpha"]))
            predictor.fit(train[features.columns], train["target"])
            fitted_cutoff = cutoff
        forecast = float(predictor.predict(features.iloc[[row]])[0])
        exposure = np.clip(
            model["neutral_exposure"] + forecast / horizon_vol.iloc[row],
            model["min_exposure"], model["max_exposure"],
        )
        targets.loc[dates[row], universe] = exposure * risk_signals.iloc[row]
        targets.loc[dates[row], defensive] = 1 - exposure
    return targets.shift(lag).loc[start:]


def metrics(daily, risk_free):
    returns = daily["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions.")
    excess = returns - risk_free.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility, excess_volatility = returns.std(), excess.std()
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(returns.mean() * scale / volatility) if volatility else None,
        "sharpe_excess": float(excess.mean() * scale / excess_volatility)
        if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily["n_trades"].sum()),
    }


def report_periods(daily, risk_free, is_end):
    return {
        "is": metrics(daily.loc[daily.index <= is_end], risk_free),
        "oos": metrics(daily.loc[daily.index > is_end], risk_free),
        "full": metrics(daily, risk_free),
    }


def run_robustness(is_market, config, risk_free, friction):
    model = config["model"]
    grid = config["robustness"]
    cases = [
        (f"risk_lookback={days}", {**model, "risk_lookback": days}, True)
        for days in grid["risk_lookbacks"]
    ]
    cases.extend(
        (f"ridge_alpha={alpha}", {**model, "ridge_alpha": alpha}, True)
        for alpha in grid["ridge_alphas"]
    )
    if grid["include_hrp_without_forecast"]:
        cases.append(("hrp_without_forecast", model, False))
    print("ROBUSTNESS (IS only)")
    for name, variant, use_forecast in cases:
        targets = allocation_targets(is_market, config, variant, use_forecast)
        daily = simulate(is_market, targets, friction)
        print(f"{name} {json.dumps(metrics(daily, risk_free), allow_nan=False)}")
    return len(cases)


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    symbols = list(dict.fromkeys(
        config["universe"] + config["market_factors"] + config["style_factors"]
        + [config["benchmark"], config["defensive_etf"]]
    ))
    execution = config["execution"]
    model = config["model"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    if (
        execution["lag_sessions"] < 1
        or min(execution["cost_bps"], execution["slippage_bps"]) < 0
        or friction >= 1
        or not config["data_start"] < config["start"] <= config["is_end"] < config["end"]
        or not 0 <= model["min_exposure"] <= model["neutral_exposure"] <= model["max_exposure"] <= 1
        or config["defensive_etf"] in config["universe"]
    ):
        raise ValueError("Check configured lag, costs, dates, and long-only allocation limits.")
    table, fetched_at = fetch_data(symbols, config["data_start"], config["end"])
    market = market_arrays(table, symbols)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-normalized OHLC plus explicit cash distributions")

    is_end = pd.Timestamp(config["is_end"])
    start = pd.Timestamp(config["start"])
    risk_free = market["total_gross"][config["defensive_etf"]].loc[start:] - 1
    risk_free.iloc[0] = market["intraday"].loc[risk_free.index[0], config["defensive_etf"]] - 1
    is_market = {name: frame.loc[:is_end] for name, frame in market.items()}
    trials = 1 + run_robustness(is_market, config, risk_free.loc[:is_end], friction)

    targets = allocation_targets(market, config, config["model"], use_forecast=True)
    daily = simulate(market, targets, friction)
    first_trade_day = targets.dropna().index[0]
    benchmark_targets = pd.DataFrame(np.nan, index=targets.index, columns=[config["benchmark"]])
    benchmark_targets.loc[first_trade_day] = 1.0
    benchmark_daily = simulate(market, benchmark_targets, friction)
    periods = report_periods(daily, risk_free, is_end)
    benchmark = report_periods(benchmark_daily, risk_free, is_end)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("Expected fills in both the IS and OOS periods.")

    print(f"PARAM_COMBOS_TRIED: {trials}")
    for period in ("is", "oos", "full"):
        print(period.upper(), json.dumps(periods[period], allow_nan=False))
        print(f"BENCHMARK {config['benchmark']} {period.upper()}",
              json.dumps(benchmark[period], allow_nan=False))
    result = {
        "strategy": config["strategy"],
        "data_range": [str(daily.index[0].date()), str(daily.index[-1].date())],
        **periods,
        "benchmark": {"ticker": config["benchmark"], **benchmark},
    }
    print("RESULTS_JSON: " + json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()

"""Monthly sector ETF rotation with hedged random-forest forecasts.

Data source: Yahoo Finance daily prices and corporate actions via yfinance.
https://finance.yahoo.com/quote/SPY/history/
Paper: Hedging Forecast Combinations With an Application to the Random Forest,
Elliot Beck, Damian Kozbur, Michael Wolf (2023), CC BY 4.0.
https://arxiv.org/abs/2308.15384
https://arxiv.org/pdf/2308.15384

Open-source references:
https://github.com/cran/hedgedrf (Elliot Beck, GPL-3; method reference)
https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/model_selection/_split.py
https://github.com/scikit-learn/scikit-learn/blob/main/COPYING (BSD-3-Clause)
https://pypi.org/project/yfinance/ (Apache-2.0; data client)
The forecast combination and time-based backtest are independently implemented.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
from sklearn.ensemble import RandomForestRegressor


SESSIONS_PER_YEAR = 252
FILL_TOLERANCE = 1e-12


# --- DATA FETCH (network) ---
def fetch_prices(symbols, start, end_exclusive, last_session):
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    request_key = "|".join(("yahoo-daily-actions-v1", start, end_exclusive, *symbols))
    cache_path = cache_dir / f"yahoo_{hashlib.sha256(request_key.encode()).hexdigest()[:16]}.csv"
    if not cache_path.is_file():
        import yfinance as yf
        from curl_cffi.requests import Session

        class YahooFinanceSession(Session):
            def request(self, method, url, *args, **kwargs):
                allowed = ("https://query1.finance.yahoo.com/",
                           "https://query2.finance.yahoo.com/",
                           "https://finance.yahoo.com/")
                if not url.startswith(allowed):
                    raise ConnectionError(f"URL outside Yahoo Finance: {url}")
                kwargs["allow_redirects"] = False
                return super().request(method, url, *args, **kwargs)

        yf.set_tz_cache_location(str(cache_dir))
        with YahooFinanceSession(impersonate="chrome") as session:
            raw = yf.download(
                symbols, start=start, end=end_exclusive, interval="1d",
                auto_adjust=False, actions=True, repair=False, keepna=True,
                ignore_tz=True, group_by="column", multi_level_index=True,
                threads=False, progress=False, timeout=8, session=session,
            )
        required = pd.MultiIndex.from_product([["Open", "Close", "Dividends"], symbols])
        if (raw is None or raw.empty or raw.index.max() < pd.Timestamp(last_session)
                or raw.reindex(columns=required).isna().any().any()):
            raise RuntimeError("Yahoo Finance did not return a complete daily panel")

        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Yahoo returns JSON through yfinance. Preserve the entire downloaded table as CSV.
        with NamedTemporaryFile(mode="wb", dir=cache_dir, delete=False) as snapshot:
            snapshot.write(f"# fetched_at={fetched_at}\n".encode())
            snapshot.write(raw.to_csv().encode())
        Path(snapshot.name).replace(cache_path)

    with cache_path.open("rb") as snapshot:
        prefix = b"# fetched_at="
        header = snapshot.readline()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch timestamp in {cache_path}")
        fetched_at = header[len(prefix):].decode().strip()
        datetime.fromisoformat(fetched_at)
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_prices(raw, symbols):
    if not raw.index.is_unique or not raw.index.is_monotonic_increasing:
        raise ValueError("Expected unique, increasing session dates")
    open_px = raw["Open"].reindex(columns=symbols)
    close_px = raw["Close"].reindex(columns=symbols)
    cash_distributions = raw["Dividends"].reindex(columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        cash_distributions += raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)
    for prices in (open_px, close_px):
        if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
            raise ValueError("Expected positive open and close prices for every ETF and session")
    if not np.isfinite(cash_distributions.to_numpy()).all() or (cash_distributions < 0).any().any():
        raise ValueError("Expected finite, nonnegative cash distributions")
    return open_px, close_px, cash_distributions


def total_return_levels(open_px, close_px, cash_distributions):
    # Reinvest a distribution at its ex-date open in positions carried overnight.
    open_growth = (open_px + cash_distributions) / open_px.shift()
    open_growth.iloc[0] = 1.0
    total_open = open_growth.cumprod()
    total_close = total_open * (close_px / open_px)
    return total_open, total_close


def sector_features(total_close, universe, benchmark, treasury):
    sector = total_close[universe]
    market = total_close[benchmark]
    market_return = market.pct_change()
    sector_returns = sector.pct_change()
    momentum = {window: sector.pct_change(window) for window in (63, 126, 252)}
    feature_frames = {f"momentum_{window}": values for window, values in momentum.items()}
    for window in (63, 126):
        feature_frames[f"relative_{window}"] = momentum[window].sub(
            market.pct_change(window), axis=0
        )
    feature_frames["volatility_63"] = sector_returns.rolling(63).std()
    feature_frames["beta_63"] = sector_returns.rolling(63).cov(market_return).div(
        market_return.rolling(63).var(), axis=0
    )
    feature_frames["drawdown_126"] = sector / sector.rolling(126).max() - 1
    for feature, returns in {"market_126": market.pct_change(126),
                             "treasury_126": total_close[treasury].pct_change(126)}.items():
        feature_frames[feature] = pd.DataFrame({symbol: returns for symbol in universe})
    return feature_frames


def forecast_path(total_open, total_close, config):
    universe = config["universe"]
    benchmark = config["benchmark"]
    sessions = total_close.index
    lag = config["execution_lag_sessions"]
    if not isinstance(lag, int) or lag < 1:
        raise ValueError("A signal requires at least one session of execution lag")
    month_ends = np.flatnonzero(~sessions.to_period("M").duplicated(keep="last"))
    month_ends = month_ends[month_ends + lag < len(sessions)]
    signals = sessions[month_ends]
    fill_dates = sessions[month_ends + lag]
    fill_levels = total_open.loc[fill_dates]
    forward_returns = fill_levels.shift(-1) / fill_levels - 1
    targets = forward_returns[universe].sub(forward_returns[benchmark], axis=0).to_numpy()
    features = sector_features(total_close, universe, benchmark, config["treasury_feature"])
    feature_groups = [
        np.stack([features[name].loc[signals].to_numpy() for name in spec["features"]], axis=-1)
        for spec in config["forests"]
    ]
    ready = np.logical_and.reduce([np.isfinite(values).all(axis=(1, 2)) for values in feature_groups])
    forecasts = {}
    for i, signal in enumerate(signals):
        # Label j becomes usable at fill j+1, after the forecast's entire interval.
        mature = np.flatnonzero((fill_dates[1:] <= signal) & ready[:-1])
        train = mature[-config["training_months"]:]
        if not ready[i] or len(train) < config["min_training_months"]:
            continue
        predictions = []
        for j, (spec, values) in enumerate(zip(config["forests"], feature_groups, strict=True)):
            forest = RandomForestRegressor(
                n_estimators=config["trees_per_forest"], max_depth=spec["max_depth"],
                min_samples_leaf=spec["min_samples_leaf"], max_features=config["forest_max_features"],
                random_state=config["random_seed"] + j, n_jobs=1,
            )
            forest.fit(values[train].reshape(-1, values.shape[2]), targets[train].ravel())
            predictions.append(forest.predict(values[i]))
        forecasts[i] = np.column_stack(predictions)
        calibration = [j for j in mature if j in forecasts][-config["calibration_months"]:]
        if len(calibration) >= config["min_calibration_months"]:
            errors = np.concatenate([targets[j, :, None] - forecasts[j] for j in calibration])
            yield fill_dates[i], forecasts[i], errors


def combine_forecasts(errors, exposure_limit):
    # The objective is the squared combined bias plus combined error variance.
    bias = errors.mean(axis=0)
    covariance = LedoitWolf().fit(errors).covariance_
    objective = covariance + np.outer(bias, bias)
    scale = np.trace(objective)
    count = len(bias)
    equal = np.full(count, 1 / count)
    if scale == 0:
        return equal
    objective /= scale

    # Split positive and negative weights to keep both constraints linear and smooth.
    identity = np.eye(count)
    difference = np.concatenate((identity, -identity), axis=1)
    net = difference.sum(axis=0)
    quadratic = difference.T @ objective @ difference
    solution = minimize(
        lambda parts: float(parts @ quadratic @ parts),
        np.r_[equal, np.zeros(count)],
        jac=lambda parts: 2 * quadratic @ parts,
        method="SLSQP",
        bounds=[(0.0, None)] * (2 * count),
        constraints=[
            {"type": "eq", "fun": lambda parts: net @ parts - 1, "jac": lambda _: net},
            {"type": "ineq", "fun": lambda parts: exposure_limit - parts.sum(),
             "jac": lambda _: -np.ones(2 * count)},
        ],
        options={"ftol": 1e-12, "maxiter": 100},
    )
    weights = difference @ solution.x
    if (not solution.success or abs(weights.sum() - 1) > 1e-8
            or np.abs(weights).sum() > exposure_limit + 1e-8):
        raise RuntimeError(f"Forecast weight optimization failed: {solution.message}")
    return weights


def target_weights(path, config, exposure_limit):
    top_k = config["top_k"]
    universe = config["universe"]
    start = pd.Timestamp(config["backtest_start"])
    targets = {}
    for fill_date, predictions, errors in path:
        if fill_date < start:
            continue
        if exposure_limit is None:
            score = predictions.mean(axis=1)
        else:
            score = predictions @ combine_forecasts(errors, exposure_limit)
        choice = np.argsort(-score, kind="stable")[:top_k]
        weights = np.zeros(len(universe))
        weights[choice] = 1 / top_k
        targets[fill_date] = weights
    return targets


def simulate(open_px, close_px, distributions, targets, start, end, fee_bps, slippage_bps):
    combined_cost = (fee_bps + slippage_bps) / 10_000
    if not 0 <= combined_cost < 1 or min(fee_bps, slippage_bps) < 0:
        raise ValueError("Invalid fee or slippage")
    dates = open_px.loc[start:end].index
    if dates.empty or dates[0] != pd.Timestamp(start) or dates[-1] != pd.Timestamp(end):
        raise ValueError(f"Missing first or last evaluation session in {start} to {end}")
    positions = np.zeros(open_px.shape[1])
    cash = 1.0
    prev_value = cash
    daily_results = []
    rows = zip(dates, open_px.loc[dates].to_numpy(), close_px.loc[dates].to_numpy(),
               distributions.loc[dates].to_numpy(), strict=True)
    for date, today_open, today_close, today_distributions in rows:
        positions *= 1 + today_distributions / today_open
        turnover, trades = 0.0, 0
        if date in targets:
            current = positions * today_open
            available_value = current.sum() + cash
            changes = targets[date] * available_value - current
            tolerance = FILL_TOLERANCE * available_value
            changes[np.abs(changes) < tolerance] = 0.0
            sold = np.maximum(-changes, 0.0)
            bought = np.maximum(changes, 0.0)
            cash += sold.sum() * (1 - combined_cost)
            required = bought.sum() * (1 + combined_cost)
            if required > cash:
                bought *= cash / required
            cash -= bought.sum() * (1 + combined_cost)
            if cash < -tolerance:
                raise RuntimeError(f"Negative cash at {date.date()}")
            cash = max(cash, 0.0)
            positions = (current - sold + bought) / today_open
            turnover = (sold.sum() + bought.sum()) / available_value
            trades = int(np.count_nonzero(sold + bought))
        value = cash + positions @ today_close
        daily_results.append((value / prev_value - 1, turnover, trades))
        prev_value = value
    return pd.DataFrame(daily_results, index=dates, columns=["return", "turnover", "trades"])


def summarize(daily, reference):
    returns = daily["return"].to_numpy()
    excess = returns - reference.loc[daily.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    annualize_vol = np.sqrt(SESSIONS_PER_YEAR)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(vol * annualize_vol),
        "sharpe": float(returns.mean() / vol * annualize_vol) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * annualize_vol) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1).min()),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily["turnover"].sum() / years),
        "n_trades": int(daily["trades"].sum()),
    }


def run_strategy(prices, path, config, exposure_limit, end, cost_multiplier=1):
    weights = target_weights(path, config, exposure_limit)
    if not weights:
        raise ValueError("No allocation signals after the training and calibration warm-up")
    if min(weights) != pd.Timestamp(config["backtest_start"]):
        raise ValueError("Choose a first evaluation session with a complete pre-start signal")
    universe = config["universe"]
    sector_prices = [table[universe] for table in prices]
    return simulate(
        *sector_prices, weights, config["backtest_start"], end,
        config["fee_bps"] * cost_multiplier, config["slippage_bps"] * cost_multiplier,
    )


def main():
    with Path("config.yaml").open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    start, is_end, end = (config[key] for key in ("backtest_start", "is_end", "backtest_end"))
    universe = config["universe"]
    benchmark = config["benchmark"]
    risk_free = config["risk_free_proxy"]
    symbols = [*universe, benchmark, config["treasury_feature"], risk_free]
    limit = config["gross_exposure_limit"]
    if (not config["data_start"] < start < is_end < end < config["data_end_exclusive"]
            or not 1 <= config["top_k"] <= len(universe)
            or len(set(symbols)) != len(symbols)
            or config["min_training_months"] < 2
            or config["training_months"] < config["min_training_months"]
            or config["min_calibration_months"] < 2
            or config["calibration_months"] < config["min_calibration_months"]
            or min([limit, *config["robustness"]["gross_exposure_limits"]]) < 1):
        raise ValueError("Invalid date, universe, or rolling model settings")

    raw, fetched_at = fetch_prices(symbols, config["data_start"], config["data_end_exclusive"], end)
    prices = prepare_prices(raw.loc[config["data_start"]:end], symbols)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date opening reinvestment")

    is_prices = tuple(table.loc[:is_end] for table in prices)
    is_open, is_close = total_return_levels(*is_prices)
    is_reference = is_close[risk_free].pct_change()
    is_path = list(forecast_path(is_open, is_close, config))
    is_default = run_strategy(is_prices, is_path, config, limit, is_end)
    trials = 1
    alternatives = [(f"gross_exposure_limit={value}", value, 1)
                    for value in config["robustness"]["gross_exposure_limits"]]
    alternatives.extend([
        ("equal_forecast_weights", None, 1),
        ("higher_fee_and_slippage", limit, config["robustness"]["cost_multiplier"]),
    ])
    print("ROBUSTNESS (IS only)", flush=True)
    for label, exposure, multiplier in alternatives:
        alternative = run_strategy(is_prices, is_path, config, exposure, is_end, multiplier)
        print(f"  {label}: {json.dumps(summarize(alternative, is_reference), allow_nan=False)}")
        trials += 1

    total_open, total_close = total_return_levels(*prices)
    reference = total_close[risk_free].pct_change()
    full_path = list(forecast_path(total_open, total_close, config))
    full_prefix = [forecast for forecast in full_path if forecast[0] <= pd.Timestamp(is_end)]
    for (date, prediction, errors), (prefix_date, prefix_prediction, prefix_errors) in zip(
        is_path, full_prefix, strict=True
    ):
        if (date != prefix_date or not np.array_equal(prediction, prefix_prediction)
                or not np.array_equal(errors, prefix_errors)):
            raise RuntimeError("IS forecasts or calibration errors changed with OOS data")
    daily = run_strategy(prices, full_path, config, limit, end)
    if not daily.loc[:is_end].equals(is_default):
        raise RuntimeError("IS fills or returns changed with OOS data")
    oos = daily.loc[daily.index > is_end]
    if min(int(is_default["trades"].sum()), int(oos["trades"].sum())) <= 0:
        raise RuntimeError("The default simulation needs fills in both evaluation periods")

    benchmark_prices = [table[[benchmark]] for table in prices]
    buy_and_hold = simulate(
        *benchmark_prices, {pd.Timestamp(start): np.ones(1)}, start, end,
        config["fee_bps"], config["slippage_bps"],
    )
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        "is": summarize(is_default, reference),
        "oos": summarize(oos, reference),
        "full": summarize(daily, reference),
        "benchmark": summarize(buy_and_hold, reference),
    }
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: IS predictions, mature errors and fills match with OOS bars removed")
    for period in ("is", "oos", "full", "benchmark"):
        label = f"BENCHMARK {benchmark}" if period == "benchmark" else period.upper()
        print(f"{label}: {json.dumps(results[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

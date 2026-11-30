"""Research backtest for C579 using an SV-LSTM volatility forecast.

Paper: Anna Perekhodko and Robert Ślepaczuk (2025), Stochastic Volatility
Modelling with LSTM Networks: A Hybrid Approach for S&P 500 Index Volatility
Forecasting. CC BY-NC-ND 4.0, https://arxiv.org/abs/2512.12250
Authors' replication notebooks (no code license found):
https://github.com/aperekhodko/sv_lstm_hybrid_model
Volatility targeting example by Kelson Lam (MIT):
https://github.com/KelsonLam/volatility-targeting
Both repositories were read for methodology. This is an independent implementation.
Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance, SPY and ^IRX.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view
from scipy.special import expit, ndtr


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(config):
    import yfinance as yf
    from curl_cffi.requests import Session

    class YahooFinanceSession(Session):
        def request(self, method, url, **kwargs):
            allowed = (
                "https://finance.yahoo.com/",
                "https://query1.finance.yahoo.com/",
                "https://query2.finance.yahoo.com/",
            )
            if not url.startswith(allowed):
                raise OSError("Request outside the Yahoo Finance host list")
            kwargs["allow_redirects"] = False
            return super().request(method, url, **kwargs)

    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    start = config["dates"]["download_start"]
    end = config["dates"]["end_exclusive"]
    paths = {
        symbol: cache_dir / f"{symbol}_{start}_{end}.csv"
        for symbol in config["universe"].values()
    }
    missing = [symbol for symbol, path in paths.items() if not path.is_file()]
    if missing:
        with (
            TemporaryDirectory(dir=cache_dir) as service_cache,
            YahooFinanceSession(impersonate="chrome") as session,
        ):
            yf.set_tz_cache_location(service_cache)
            for symbol in missing:
                raw = yf.download(
                    symbol, start=start, end=end, auto_adjust=False, actions=True,
                    repair=False, keepna=True, ignore_tz=True, threads=False,
                    progress=False, timeout=10, multi_level_index=False, session=session,
                )
                if raw is None or raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no bars for {symbol}")
                fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                payload = raw.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
                    temp.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                    temp.write(payload)
                Path(temp.name).replace(paths[symbol])

    tables = {}
    timestamps = {}
    for symbol, path in paths.items():
        with path.open("rb") as source:
            header = source.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch timestamp in {path}")
            timestamps[symbol] = datetime.fromisoformat(header.removeprefix("# fetched_at="))
            tables[symbol] = pd.read_csv(source, index_col=0, parse_dates=True)
    return tables, timestamps
# --- END DATA FETCH ---


def load_config():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if config["universe"] != {"equity": "SPY", "risk_free": "^IRX"}:
        raise ValueError("This research design uses SPY and ^IRX")
    dates = config["dates"]
    parsed = [datetime.strptime(dates[key], "%Y-%m-%d") for key in (
        "download_start", "start", "oos_start", "end_exclusive",
    )]
    if any(left >= right for left, right in zip(parsed, parsed[1:])):
        raise ValueError("Dates must increase from download start to exclusive end")
    execution = config["execution"]
    if type(execution["lag_sessions"]) is not int or execution["lag_sessions"] < 1:
        raise ValueError("Close-based signals need at least one session of execution lag")
    if execution["target_annual_vol"] <= 0:
        raise ValueError("The target volatility must be positive")
    costs = (execution["commission_bps"], execution["slippage_bps"])
    multiplier = config["robustness"]["cost_multiplier"]
    if min(costs) < 0 or multiplier <= 1 or sum(costs) * multiplier >= 10_000:
        raise ValueError("Invalid execution costs or cost multiplier")
    model = config["model"]
    if not 0 < model["sv_persistence"] < 1 or model["sv_innovation_sd"] <= 0:
        raise ValueError("Invalid AR(1) parameters")
    sequence_lengths = [model["sequence_length"], *config["robustness"]["sequence_lengths"]]
    if min(sequence_lengths) < 2 or len(set(sequence_lengths)) != len(sequence_lengths):
        raise ValueError("Sequence lengths must be distinct and at least two")
    return config


def build_market(tables, config):
    equity = tables[config["universe"]["equity"]].sort_index()
    rate = tables[config["universe"]["risk_free"]]["Close"].dropna().sort_index()
    for series in (equity, rate):
        if series.empty or not series.index.is_unique or series.index.hasnans:
            raise ValueError("Missing or duplicate Yahoo Finance session dates")

    dates = config["dates"]
    start = pd.Timestamp(dates["download_start"])
    end = pd.Timestamp(dates["end_exclusive"])
    if equity.index[0] - start > pd.Timedelta(days=7) or end - equity.index[-1] > pd.Timedelta(days=7):
        raise ValueError("Yahoo Finance returned incomplete SPY date coverage")
    equity = equity.loc[(equity.index >= start) & (equity.index < end)]
    opening, closing = equity["Open"], equity["Close"]
    # This SPY sample has a consistent share unit. Stop on an unmodeled split.
    if equity["Stock Splits"].ne(0).any():
        raise ValueError("A split changes the share basis expected by this SPY study")
    distribution = equity["Dividends"] + equity.get("Capital Gains", 0.0)
    base_close = closing.shift(1) - distribution
    if (not np.isfinite(equity[["Open", "Close"]]).all().all()
            or (equity[["Open", "Close"]] <= 0).any().any()
            or not np.isfinite(distribution).all()
            or (base_close.iloc[1:] <= 0).any()):
        raise ValueError("Invalid SPY prices or distributions")

    # Strictly earlier rate data, used only for the excess-return statistic.
    prior_rates = pd.merge_asof(
        pd.DataFrame(index=equity.index), rate.rename("prior_rate"),
        left_index=True, right_index=True, allow_exact_matches=False,
        tolerance=pd.Timedelta(days=10),
    )["prior_rate"]
    market = pd.DataFrame({
        "log_return": np.log(closing / base_close),
        "overnight_gross": opening / base_close,
        "intraday_gross": closing / opening,
        "rf_return": prior_rates / (100 * SESSIONS_PER_YEAR),
    })
    if not np.isfinite(market.loc[dates["start"]:, "rf_return"]).all():
        raise ValueError("Missing prior ^IRX data during the simulation")
    return market


def stochastic_volatility(log_returns, model):
    """Filter h[t] = center[t] + state[t] using a discretized Gaussian AR(1)."""
    phi = model["sv_persistence"]
    innovation_sd = model["sv_innovation_sd"]
    stationary_sd = innovation_sd / np.sqrt(1 - phi**2)
    states = np.linspace(-4 * stationary_sd, 4 * stationary_sd, model["sv_grid_points"])
    boundaries = np.r_[-np.inf, (states[:-1] + states[1:]) / 2, np.inf]
    transition = np.diff(ndtr((boundaries - phi * states[:, None]) / innovation_sd), axis=1)
    predictive = np.diff(ndtr(boundaries / stationary_sd))

    squared_returns = log_returns**2
    # Match the rolling variance level to E[exp(h)] under the stationary state law.
    rolling_mean = squared_returns.rolling(model["sv_window"]).mean()
    next_center = np.log(rolling_mean.clip(lower=1e-12)) - stationary_sd**2 / 2
    centers = next_center.shift(1).to_numpy()
    next_centers = next_center.to_numpy()
    forecast = np.full(len(log_returns), np.nan)
    for row in np.flatnonzero(np.isfinite(centers)):
        log_variance = centers[row] + states
        log_likelihood = -0.5 * (log_variance + squared_returns.iat[row] * np.exp(-log_variance))
        posterior = predictive * np.exp(log_likelihood - log_likelihood.max())
        posterior /= posterior.sum()
        predictive = posterior @ transition
        probability_midpoints = np.cumsum(predictive) - predictive / 2
        median_state = np.interp(0.5, probability_midpoints, states)
        forecast[row] = (next_centers[row] + median_state) / 2
    return forecast  # log median daily volatility for t+1, timestamped at t


def lstm_forward(sequences, parameters):
    kernel, bias, readout = parameters
    width = len(readout) - 1
    hidden = np.zeros((len(sequences), width))
    cell = np.zeros_like(hidden)
    steps = []
    for features in sequences.transpose(1, 0, 2):
        inputs = np.concatenate((features, hidden), axis=1)
        gates = inputs @ kernel + bias
        write, forget, expose = np.split(expit(gates[:, :3 * width]), 3, axis=1)
        candidate = np.tanh(gates[:, 3 * width:])
        previous_cell = cell
        cell = forget * previous_cell + write * candidate
        activated_cell = np.tanh(cell)
        hidden = expose * activated_cell
        steps.append((inputs, previous_cell, write, forget, expose, candidate, activated_cell))
    final = np.column_stack((hidden, np.ones(len(hidden))))
    return final @ readout, final, steps


def lstm_gradients(sequences, targets, parameters):
    kernel, bias, readout = parameters
    prediction, final, steps = lstm_forward(sequences, parameters)
    output_gradient = 2 * (prediction - targets) / len(targets)
    hidden_gradient = output_gradient[:, None] * readout[:-1]
    cell_gradient = np.zeros_like(hidden_gradient)
    kernel_gradient = np.zeros_like(kernel)
    bias_gradient = np.zeros_like(bias)
    recurrent_kernel = kernel[sequences.shape[2]:]
    for inputs, previous_cell, write, forget, expose, candidate, activated_cell in reversed(steps):
        cell_gradient += hidden_gradient * expose * (1 - activated_cell**2)
        gate_gradient = np.concatenate((
            cell_gradient * candidate * write * (1 - write),
            cell_gradient * previous_cell * forget * (1 - forget),
            hidden_gradient * activated_cell * expose * (1 - expose),
            cell_gradient * write * (1 - candidate**2),
        ), axis=1)
        kernel_gradient += inputs.T @ gate_gradient
        bias_gradient += gate_gradient.sum(axis=0)
        hidden_gradient = gate_gradient @ recurrent_kernel.T
        cell_gradient = cell_gradient * forget
    return kernel_gradient, bias_gradient, final.T @ output_gradient


def fit_predict(training, targets, upcoming, model):
    mean = training.mean(axis=(0, 1))
    std = training.std(axis=(0, 1)).clip(min=1e-8)
    training = (training - mean) / std
    target_mean = targets.mean()
    target_std = max(targets.std(), 1e-8)
    targets = (targets - target_mean) / target_std

    rng = np.random.default_rng(model["seed"])
    feature_count = training.shape[2]
    width = model["hidden_units"]
    kernel = rng.normal(0, 1 / np.sqrt(feature_count + width), (feature_count + width, 4 * width))
    bias = np.zeros(4 * width)
    bias[width:2 * width] = 1  # start with a positive forget-gate bias
    readout = np.zeros(width + 1)
    parameters = (kernel, bias, readout)
    first_moments = [np.zeros_like(parameter) for parameter in parameters]
    second_moments = [np.zeros_like(parameter) for parameter in parameters]
    step = 0
    batch_size = model["batch_size"]
    for _ in range(model["epochs"]):
        order = rng.permutation(len(targets))
        for start in range(0, len(targets), batch_size):
            rows = order[start:start + batch_size]
            gradients = lstm_gradients(training[rows], targets[rows], parameters)
            step += 1
            for parameter, gradient, first, second in zip(
                parameters, gradients, first_moments, second_moments,
            ):
                first[:] = 0.9 * first + 0.1 * gradient
                second[:] = 0.999 * second + 0.001 * gradient**2
                corrected_first = first / (1 - 0.9**step)
                corrected_second = second / (1 - 0.999**step)
                parameter -= model["learning_rate"] * corrected_first / (np.sqrt(corrected_second) + 1e-8)

    predictions, _, _ = lstm_forward((upcoming - mean) / std, parameters)
    return predictions * target_std + target_mean


def hybrid_forecast(market, log_volatility, latent_forecast, fill_rows, config, sequence_length, oos):
    model = config["model"]
    signal_rows = fill_rows - config["execution"]["lag_sessions"]
    features = np.column_stack((market["log_return"], log_volatility, latent_forecast))
    windows = sliding_window_view(features, sequence_length, axis=0).swapaxes(1, 2)
    oldest = sequence_length - 1
    first_valid = np.flatnonzero(np.isfinite(features).all(axis=1))[0] + oldest
    split_row = market.index.searchsorted(pd.Timestamp(config["dates"]["oos_start"]))
    groups = np.zeros(len(fill_rows), dtype=int) if oos else market.index[fill_rows].year.to_numpy()
    forecasts = np.empty(len(fill_rows))
    for group in np.unique(groups):
        selection = groups == group
        origins = signal_rows[selection]
        # Even the final training label is observable before this block's first signal.
        last_label = min(origins[0] - 1, split_row - 1)
        train_origins = np.arange(last_label - model["training_sessions"], last_label)
        if train_origins[0] < first_valid:
            raise ValueError("Insufficient feature and label history for the configured training span")
        targets = log_volatility[train_origins + 1] - log_volatility[train_origins]
        forecast_change = fit_predict(
            windows[train_origins - oldest], targets, windows[origins - oldest], model,
        )
        forecasts[selection] = log_volatility[origins] + forecast_change
    if not np.isfinite(forecasts).all():
        raise ValueError("The hybrid model produced an invalid forecast")
    return forecasts


def annual_volatility(log_daily_vol):
    return np.sqrt(SESSIONS_PER_YEAR) * np.exp(log_daily_vol)


def make_targets(market, fill_rows, forecast, config):
    weights = (config["execution"]["target_annual_vol"] / annual_volatility(forecast)).clip(0, 1)
    return pd.Series(weights, index=market.index[fill_rows])


def simulate(market, targets, rate):
    """Trade a single risky asset in opening dollars, with a zero-interest cash sleeve."""
    risky_value, cash = 0.0, 1.0
    returns = np.empty(len(market))
    turnover = np.zeros(len(market))
    opening_targets = targets.reindex(market.index).to_numpy()
    bars = market[["overnight_gross", "intraday_gross"]].itertuples(index=False, name=None)
    for row, (overnight, intraday) in enumerate(bars):
        previous_value = cash + risky_value
        risky_value *= overnight
        opening_value = cash + risky_value
        target = opening_targets[row]
        if np.isfinite(target):
            gap = target * opening_value - risky_value
            if abs(gap) > 1e-12 * opening_value:
                # Solve for the opening trade that hits the post-cost weight.
                change = gap / (1 + np.sign(gap) * target * rate)
                cost = abs(change) * rate
                risky_value += change
                cash -= change + cost
                if cash < -1e-12 * opening_value or risky_value < -1e-12 * opening_value:
                    raise ArithmeticError("Execution exceeded available cash or exposure")
                cash = max(cash, 0.0)  # remove floating-point dust
                turnover[row] = abs(change) / opening_value
        risky_value *= intraday
        returns[row] = (cash + risky_value) / previous_value - 1
    return pd.DataFrame({"return": returns, "turnover": turnover}, index=market.index)


def metrics(daily_results, rf_return):
    returns = daily_results["return"].to_numpy()
    excess = returns - rf_return.loc[daily_results.index].to_numpy()
    value = np.r_[1.0, np.cumprod(1 + returns)]
    daily_sd = returns.std(ddof=1)
    excess_sd = excess.std(ddof=1)
    turnover = daily_results["turnover"]
    return {
        "cagr": float(value[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(daily_sd * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / daily_sd) if daily_sd > 0 else None,
        "sharpe_excess": float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_sd) if excess_sd > 0 else None,
        "max_drawdown": float(np.min(value / np.maximum.accumulate(value) - 1)),
        "total_return": float(value[-1] - 1),
        "turnover": float(turnover.mean() * SESSIONS_PER_YEAR),
        "n_trades": int(turnover.gt(0).sum()),
    }


def period_metrics(daily_results, market, split):
    partitions = {
        "is": daily_results.loc[daily_results.index < split],
        "oos": daily_results.loc[daily_results.index >= split],
        "full": daily_results,
    }
    return {period: metrics(frame, market["rf_return"]) for period, frame in partitions.items()}


def main():
    config = load_config()
    tables, timestamps = fetch_data(config)
    market = build_market(tables, config)
    print(f"DATA_FETCHED_AT: {max(timestamps.values()).isoformat()}", flush=True)
    for symbol, timestamp in timestamps.items():
        print(f"DATA_SNAPSHOT {symbol}: {timestamp.isoformat()}")
    print("PRICE_ADJUSTMENT: Yahoo split-basis OHLC, causal ex-date total-return ratios")

    dates = config["dates"]
    split = pd.Timestamp(dates["oos_start"])
    evaluation = market.loc[dates["start"]:]
    is_market = evaluation.loc[evaluation.index < split]
    if min(len(is_market), len(evaluation) - len(is_market)) < 2:
        raise ValueError("Both evaluation periods need at least two sessions")
    week = evaluation.index.to_period("W-SUN")
    fill_rows = market.index.get_indexer(evaluation.index[~week.duplicated()])
    is_fills = fill_rows[market.index[fill_rows] < split]
    oos_fills = fill_rows[market.index[fill_rows] >= split]
    lag = config["execution"]["lag_sessions"]
    if not len(is_fills) or not len(oos_fills) or is_fills[0] < lag:
        raise ValueError("Both periods need fill sessions with enough signal history")

    model = config["model"]
    rolling_volatility = market["log_return"].rolling(model["vol_window"]).std()
    log_volatility = np.log(rolling_volatility.clip(lower=1e-8)).to_numpy()
    latent_forecast = stochastic_volatility(market["log_return"], model)
    execution = config["execution"]
    rate = (execution["commission_bps"] + execution["slippage_bps"]) / 10_000
    sequence_length = model["sequence_length"]
    official_is = hybrid_forecast(
        market, log_volatility, latent_forecast, is_fills, config, sequence_length, oos=False,
    )
    variants = [("default", official_is, rate)]
    for length in config["robustness"]["sequence_lengths"]:
        forecast = hybrid_forecast(
            market, log_volatility, latent_forecast, is_fills, config, length, oos=False,
        )
        variants.append((f"sequence_{length}", forecast, rate))
    variants.append(("rolling_vol_persistence", log_volatility[is_fills - lag], rate))
    multiplier = config["robustness"]["cost_multiplier"]
    variants.append((f"cost_{multiplier}x", official_is, rate * multiplier))

    print("ROBUSTNESS: IS only, default specification retained", flush=True)
    realized = annual_volatility(log_volatility[is_fills - lag + 1])
    for name, forecast, variant_rate in variants:
        targets = make_targets(market, is_fills, forecast, config)
        daily_results = simulate(is_market, targets, variant_rate)
        summary = metrics(daily_results, market["rf_return"])
        summary["forecast_mae_annual_vol"] = float(np.abs(realized - annual_volatility(forecast)).mean())
        print(f"ROBUSTNESS {name}: {json.dumps(summary, allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {len(variants)}", flush=True)

    official_oos = hybrid_forecast(
        market, log_volatility, latent_forecast, oos_fills, config, sequence_length, oos=True,
    )
    forecast = np.r_[official_is, official_oos]
    targets = make_targets(market, fill_rows, forecast, config)
    daily_results = simulate(evaluation, targets, rate)
    benchmark = simulate(evaluation, pd.Series(1.0, index=evaluation.index[:1]), rate)
    results = period_metrics(daily_results, market, split)
    benchmark_results = period_metrics(benchmark, market, split)
    if results["full"]["n_trades"] == 0 or results["oos"]["n_trades"] == 0:
        raise RuntimeError("The official strategy requires simulated fills in the full and OOS periods")
    for period, summary in results.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
        print(f"BENCHMARK {period.upper()}: {json.dumps(benchmark_results[period], allow_nan=False)}")
    output = {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation.index[0].date()), "end": str(evaluation.index[-1].date())},
        **results,
        "benchmark": {"ticker": config["universe"]["equity"], **benchmark_results},
    }
    print("RESULTS_JSON: " + json.dumps(output, allow_nan=False))


if __name__ == "__main__":
    main()

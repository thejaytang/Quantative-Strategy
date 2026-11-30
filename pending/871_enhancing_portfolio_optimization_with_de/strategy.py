"""Research backtest for C542 using a compact temporal attention allocator.

Paper (CC BY 4.0): Brandon Luo and Jim Skufca, Enhancing Portfolio Optimization
with Deep Learning Insights (2026), https://arxiv.org/abs/2601.07942
Full text: https://arxiv.org/pdf/2601.07942v1
Data source: Yahoo Finance public daily quotes and distributions via yfinance.
Implementation references (ideas only):
  https://github.com/hskad/Deep-Learning-Based-Portfolio-Optimization (no license found)
  https://github.com/jankrepl/deepdow (Apache-2.0)
  https://github.com/jankrepl/deepdow/blob/master/deepdow/losses.py (Apache-2.0)
  https://pypi.org/project/deepdow/ (Apache-2.0)
  https://deepdow.readthedocs.io/en/latest/auto_examples/end_to_end/getting_started.html
  (deepdow tutorial, Apache-2.0)
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import softmax
import yaml


PRICE_ADJUSTMENT = "Yahoo split-normalized Open/Close (auto_adjust=False), explicit ex-date distributions"
SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_data(config):
    symbols = [*config["universe"], config["volatility_index"], config["yield_index"], config["risk_free_proxy"]]
    end = (pd.Timestamp(config["backtest_end"]) + pd.Timedelta(days=1)).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    fingerprint = hashlib.sha256(repr((symbols, config["data_start"], end)).encode()).hexdigest()[:16]
    cache_path = cache_dir / f"yahoo_daily_{fingerprint}.csv"
    if not cache_path.exists():
        import yfinance as yf

        with TemporaryDirectory(dir=cache_dir) as client_cache:
            yf.set_tz_cache_location(client_cache)
            table = yf.download(
                symbols, start=config["data_start"], end=end, interval="1d",
                auto_adjust=False, actions=True, repair=False, threads=False,
                keepna=True, progress=False, timeout=12, multi_level_index=True,
            )
        if table.empty or not table["Close"].reindex(columns=symbols).notna().any().all():
            raise RuntimeError("Yahoo did not return data for every configured symbol.")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # yfinance exposes a DataFrame. Preserve its complete returned table as CSV.
        payload = table.to_csv().encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as temp:
            temp_path = Path(temp.name)
            try:
                temp.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
                temp.write(payload)
                temp.close()
                temp_path.replace(cache_path)
            finally:
                temp_path.unlink(missing_ok=True)

    header, separator, payload = cache_path.read_bytes().partition(b"\n")
    if not separator or not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {cache_path}")
    fetched_at = header.removeprefix(b"# fetched_at=").decode("utf-8")
    datetime.fromisoformat(fetched_at)
    table = pd.read_csv(BytesIO(payload), header=[0, 1], index_col=0, parse_dates=True)
    return table, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame
    state: pd.DataFrame
    cash_proxy_returns: pd.Series


def prepare_market(raw, config, end):
    funds = config["universe"]
    proxy = config["risk_free_proxy"]
    states = [config["volatility_index"], config["yield_index"]]
    raw = raw.sort_index().loc[config["data_start"]:end]
    fund_closes = raw["Close"][funds]
    fund_opens = raw["Open"][funds]
    dates = raw.index[fund_closes.notna().any(axis=1) | fund_opens.notna().any(axis=1)]
    if (dates.empty or dates.has_duplicates
            or dates[0] > pd.Timestamp(config["data_start"]) + pd.Timedelta(days=7)
            or dates[-1] < pd.Timestamp(end) - pd.Timedelta(days=7)):
        raise ValueError("The Yahoo snapshot has duplicate dates or does not cover the requested sample.")
    opens, closes = fund_opens.loc[dates], fund_closes.loc[dates]
    for quotes in (opens, closes):
        if not (np.isfinite(quotes) & (quotes > 0)).all().all():
            raise ValueError("Missing or nonpositive ETF opening/closing quote on an ETF session.")

    dividends = raw["Dividends"].loc[dates, [*funds, proxy]].fillna(0.0)
    capital_gains = raw.get("Capital Gains", pd.DataFrame(index=raw.index))
    distributions = dividends + capital_gains.reindex(index=dates, columns=dividends.columns).fillna(0.0)
    if not (np.isfinite(distributions) & (distributions >= 0)).all().all():
        raise ValueError("Invalid Yahoo cash distribution.")
    proxy_close = raw.loc[dates, ("Close", proxy)]
    proxy_returns = (proxy_close + distributions[proxy]) / proxy_close.shift() - 1.0
    if not np.isfinite(proxy_returns.loc[config["backtest_start"]:]).all():
        raise ValueError("Missing BIL return during the simulation.")

    state_quotes = raw["Close"].loc[dates, states].where(lambda quotes: quotes > 0)
    state = state_quotes.ffill(limit=5).shift(config["state_lag_sessions"])
    state[states[0]] = np.log(state[states[0]])
    return Market(opens, closes, distributions[funds], state, proxy_returns)


def market_tokens(market, token_days):
    daily = (market.closes + market.distributions) / market.closes.shift() - 1.0
    compound = np.expm1(np.log1p(daily).rolling(token_days).sum().to_numpy())
    volatility = daily.rolling(token_days).std().to_numpy()
    return np.column_stack((compound, volatility, market.state.to_numpy()))


def attention_outputs(parameters, sequences, attention_prior, fund_count):
    feature_count = sequences.shape[-1]
    attention_coefficients = parameters[:2 * feature_count].reshape(feature_count, 2)
    projection = parameters[2 * feature_count:].reshape(3 * feature_count + 1, fund_count)
    attention = softmax(np.einsum("ntf,fh->nth", sequences, attention_coefficients) + attention_prior, axis=1)
    pooled = np.einsum("nth,ntf->nhf", attention, sequences).reshape(len(sequences), -1)
    design = np.column_stack((sequences[:, -1], pooled, np.ones(len(sequences))))
    probabilities = softmax(np.einsum("nf,fa->na", design, projection), axis=1)
    return probabilities, attention, design, projection


def allocation_loss(parameters, sequences, labels, attention_prior, active_fraction, l2):
    fund_count = labels.shape[1]
    probabilities, attention, design, projection = attention_outputs(
        parameters, sequences, attention_prior, fund_count,
    )
    weights = (1.0 - active_fraction) / fund_count + active_fraction * probabilities
    realized = (weights * labels).sum(axis=1)
    average = realized.mean()
    centered = realized - average
    volatility = np.sqrt(np.mean(centered ** 2) + 1e-12)
    loss = -average / volatility + 0.5 * l2 * np.dot(parameters, parameters)

    # Differentiate the time-series Sharpe ratio and both softmax layers.
    return_gradient = (-1.0 / volatility + average * centered / volatility ** 3) / len(realized)
    weight_gradient = active_fraction * return_gradient[:, None] * labels
    logit_gradient = probabilities * (weight_gradient - (weight_gradient * probabilities).sum(axis=1, keepdims=True))
    projection_gradient = np.einsum("nf,na->fa", design, logit_gradient)
    feature_count = sequences.shape[-1]
    pool_gradient = np.einsum("na,fa->nf", logit_gradient, projection[feature_count:-1])
    attention_gradient = np.einsum("nhf,ntf->nth", pool_gradient.reshape(len(sequences), 2, feature_count), sequences)
    score_gradient = attention * (attention_gradient - (attention_gradient * attention).sum(axis=1, keepdims=True))
    head_gradient = np.einsum("ntf,nth->fh", sequences, score_gradient)
    gradient = np.concatenate((head_gradient.ravel(), projection_gradient.ravel()))
    return loss, gradient + l2 * parameters


def fit_allocator(sequences, labels, attention_prior, model):
    location = sequences.mean(axis=(0, 1))
    scale = sequences.std(axis=(0, 1))
    scale = np.where(scale > 1e-12, scale, 1.0)
    standardized = np.clip((sequences - location) / scale, -6.0, 6.0)
    feature_count = sequences.shape[-1]
    initial = np.zeros(2 * feature_count + (3 * feature_count + 1) * labels.shape[1])
    result = minimize(
        allocation_loss, initial, method="L-BFGS-B", jac=True,
        args=(standardized, labels, attention_prior, model["active_fraction"], model["l2"]),
        options={"maxiter": model["max_iterations"], "ftol": 1e-9},
    )
    if (not result.success and result.status != 1) or not np.isfinite(result.x).all():
        raise RuntimeError(f"Allocation optimization failed: {result.message}")
    return result.x, location, scale


def allocation_targets(market, config, model):
    lookback = model["lookback_sessions"]
    token_days = model["token_sessions"]
    lag = config["signal_lag_sessions"]
    if lookback < 2 * token_days or lookback % token_days:
        raise ValueError("The lookback must contain at least two complete tokens.")
    tokens = market_tokens(market, token_days)
    offsets = np.arange(token_days - lookback, 1, token_days)
    attention_prior = np.column_stack((np.zeros(len(offsets)), np.linspace(-2.0, 0.0, len(offsets))))

    dates = market.opens.index
    opens = market.opens.to_numpy()
    distributions = market.distributions.to_numpy()
    # A signal's label starts at its lagged opening fill. The exit day's
    # distribution is known for training only after that session's close.
    open_returns = (opens[1:] + distributions[1:]) / opens[:-1] - 1.0
    first_fill = dates.searchsorted(pd.Timestamp(config["backtest_start"]))
    is_cutoff = dates.searchsorted(pd.Timestamp(config["is_end"]), side="right") - 1
    active_fraction = model["active_fraction"]
    fund_count = opens.shape[1]
    refit_key = None
    targets = []
    for fill in range(first_fill, len(dates)):
        signal = fill - lag
        if signal < lookback:
            raise ValueError("Insufficient history before the first signal.")
        if fill <= is_cutoff:
            key = (dates[fill].year - dates[first_fill].year) // model["refit_years"]
            cutoff = signal
        else:
            key = "oos"
            cutoff = min(signal, is_cutoff)

        if key != refit_key:
            # signal + lag + 1 <= cutoff for every included training row.
            training_signals = np.arange(lookback, cutoff - lag)
            sequences = tokens[training_signals[:, None] + offsets]
            complete = np.isfinite(sequences).all(axis=(1, 2))
            if complete.sum() < model["min_training_samples"]:
                raise ValueError(f"Too few completed training samples at {dates[cutoff].date()}.")
            labels = open_returns[training_signals[complete] + lag]
            parameters, location, scale = fit_allocator(sequences[complete], labels, attention_prior, model)
            refit_key = key

        sequence = tokens[signal + offsets]
        if not np.isfinite(sequence).all():
            raise ValueError(f"Incomplete attention inputs at {dates[signal].date()}.")
        standardized = np.clip((sequence[None, :, :] - location) / scale, -6.0, 6.0)
        probabilities, _, _, _ = attention_outputs(parameters, standardized, attention_prior, fund_count)
        targets.append((1.0 - active_fraction) / fund_count + active_fraction * probabilities[0])
    return pd.DataFrame(targets, columns=market.opens.columns, index=dates[first_fill:])


def rebalance_at_open(positions, cash, opening, weights, friction):
    values = positions * opening
    start_value = cash + values.sum()
    wanted = start_value * weights - values
    sells = np.maximum(-wanted, 0.0)
    buys = np.maximum(wanted, 0.0)
    available_cash = cash + sells.sum() * (1.0 - friction)
    requested_cash = buys.sum() * (1.0 + friction)
    if requested_cash > available_cash:
        buys *= available_cash / requested_cash
    cash = available_cash - buys.sum() * (1.0 + friction)
    if cash < -1e-12 * start_value:
        raise RuntimeError("Opening rebalance exceeded available cash.")
    sizes = buys + sells
    positions = (np.maximum(values - sells, 0.0) + buys) / opening
    return positions, max(cash, 0.0), sizes.sum() / start_value, int((sizes > 1e-10 * start_value).sum())


def simulate(market, targets, costs_bps, slippage_bps):
    friction = (costs_bps + slippage_bps) / 10_000.0
    positions = np.zeros(targets.shape[1])
    cash = previous_value = 1.0
    daily_results = []
    opens = market.opens.loc[targets.index].to_numpy()
    closes = market.closes.loc[targets.index].to_numpy()
    distributions = market.distributions.loc[targets.index].to_numpy()
    for opening, closing, distribution, weights in zip(opens, closes, distributions, targets.to_numpy(), strict=True):
        previous_positions = positions
        positions, cash, turnover, trades = rebalance_at_open(positions, cash, opening, weights, friction)
        cash += previous_positions @ distribution
        closing_value = cash + positions @ closing
        daily_results.append((closing_value / previous_value - 1.0, turnover, trades))
        previous_value = closing_value
    return pd.DataFrame(daily_results, index=targets.index, columns=["return", "turnover", "trades"])


def metrics(daily, proxy_returns):
    returns = daily["return"]
    wealth = np.concatenate(([1.0], np.cumprod(1.0 + returns.to_numpy())))
    excess = returns - proxy_returns.loc[returns.index]
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(daily)) - 1.0),
        "ann_vol": float(annualizer * volatility),
        "sharpe": float(annualizer * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(annualizer * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(SESSIONS_PER_YEAR * daily["turnover"].mean()),
        "n_trades": int(daily["trades"].sum()),
    }


def period_metrics(daily, proxy_returns, is_end):
    before_split = daily.index <= pd.Timestamp(is_end)
    if before_split.sum() < 2 or (~before_split).sum() < 2:
        raise ValueError("Both report periods need at least two sessions.")
    return {
        "is": metrics(daily.loc[before_split], proxy_returns),
        "oos": metrics(daily.loc[~before_split], proxy_returns),
        "full": metrics(daily, proxy_returns),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if not config["data_start"] < config["backtest_start"] <= config["is_end"] < config["backtest_end"]:
        raise ValueError("Dates must be chronological and leave an OOS period.")
    if min(config["signal_lag_sessions"], config["state_lag_sessions"]) < 1:
        raise ValueError("Signal and state lags must each be at least one session.")
    slippage = config["slippage_bps"]
    costs = config["costs_bps"]
    high_slippage = config["robustness"]["high_slippage_bps"]
    if min(costs, slippage) < 0 or not slippage < high_slippage < 10_000 - costs:
        raise ValueError("Invalid base and stress trading friction.")
    model = config["model"]
    if not 0.0 < model["active_fraction"] <= 1.0 or model["l2"] <= 0:
        raise ValueError("Invalid allocation mixture or regularization.")

    raw, fetched_at = fetch_data(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    is_end = config["is_end"]
    is_market = prepare_market(raw, config, is_end)
    is_targets = allocation_targets(is_market, config, model)
    base_is = simulate(is_market, is_targets, costs, slippage)
    trials = 1
    for lookback in config["robustness"]["lookback_sessions"]:
        alternative = {**model, "lookback_sessions": lookback}
        targets = allocation_targets(is_market, config, alternative)
        daily = simulate(is_market, targets, costs, slippage)
        trials += 1
        print(f"ROBUSTNESS IS lookback_sessions={lookback}: {json.dumps(metrics(daily, is_market.cash_proxy_returns), allow_nan=False)}")
    high_cost = simulate(is_market, is_targets, costs, high_slippage)
    trials += 1
    print(f"ROBUSTNESS IS slippage_bps={high_slippage}: {json.dumps(metrics(high_cost, is_market.cash_proxy_returns), allow_nan=False)}")

    market = prepare_market(raw, config, config["backtest_end"])
    targets = allocation_targets(market, config, model)
    daily = simulate(market, targets, costs, slippage)
    pd.testing.assert_frame_equal(base_is, daily.loc[:is_end], check_exact=True)
    periods = period_metrics(daily, market.cash_proxy_returns, is_end)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) <= 0:
        raise RuntimeError("Both official periods must contain simulated transactions.")

    equal_targets = pd.DataFrame(1 / targets.shape[1], index=targets.index, columns=targets.columns)
    benchmark = simulate(market, equal_targets, costs, slippage)
    benchmark_periods = period_metrics(benchmark, market.cash_proxy_returns, is_end)
    for period, summary in periods.items():
        print(f"{period.upper()}: {json.dumps(summary, allow_nan=False)}")
        print(f"BENCHMARK equal-weight {period.upper()}: {json.dumps(benchmark_periods[period], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    results = {
        "strategy": config["strategy"],
        "data_range": [daily.index[0].date().isoformat(), daily.index[-1].date().isoformat()],
        **periods,
        "benchmark": benchmark_periods["full"],
    }
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

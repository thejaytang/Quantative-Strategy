"""C470 research adaptation of MiM-StocR.

Paper (CC BY 4.0): https://arxiv.org/abs/2509.10461
Full versions: https://arxiv.org/html/2509.10461v1
               https://arxiv.org/html/2509.10461v2
Author code link (access denied, license unknown):
https://anonymous.4open.science/r/MiM-StocR-E6BA
Qlib references (MIT, https://github.com/microsoft/qlib/blob/main/LICENSE):
https://github.com/microsoft/qlib/blob/main/qlib/contrib/data/loader.py
https://github.com/microsoft/qlib/blob/main/qlib/contrib/strategy/signal_strategy.py
https://pypi.org/project/pyqlib/
HIST model (no license found): https://github.com/Wentao-Xu/HIST/blob/main/model.py
Tutorial and notebook references (licensing unclear, reading only):
https://cdn.quantconnect.com/docs/i/Quantconnect-Writing-Algorithms-Python.pdf
https://github.com/quantopian/research_public/blob/master/template_algorithms/long_short_equity_template.py
Data source: Yahoo Finance via yfinance, public daily bars and distribution amounts.
Benchmark: https://finance.yahoo.com/quote/510300.SS/
Price definitions: https://ca.finance.yahoo.com/quote/510300.SS/history/
"""

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp
import yaml


# --- DATA FETCH (network) ---
def fetch_daily(tickers, start, end):
    from concurrent.futures import ThreadPoolExecutor
    from datetime import UTC, datetime
    from tempfile import NamedTemporaryFile, TemporaryDirectory

    import yfinance as yf
    from curl_cffi.requests.exceptions import HTTPError
    from yfinance.exceptions import YFTickerMissingError

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    stop = str((pd.Timestamp(end) + pd.Timedelta(days=1)).date())
    paths = {ticker: cache / f"{ticker}_{start}_{stop}.csv" for ticker in tickers}

    def download(ticker):
        try:
            raw = yf.Ticker(ticker).history(
                start=str(start), end=stop, interval="1d", auto_adjust=False,
                actions=True, keepna=True, repair=False, timeout=8,
            )
        except YFTickerMissingError:
            # Some codes are unassigned or absent at Yahoo. Preserve the empty result.
            raw = pd.DataFrame(index=pd.Index([], name="Date"))
        except HTTPError as error:
            if error.response is None or error.response.status_code != 404:
                raise
            raw = pd.DataFrame(index=pd.Index([], name="Date"))
        stamp = datetime.now(UTC).isoformat(timespec="seconds")
        with NamedTemporaryFile(mode="wb", dir=cache, delete=False) as output:
            output.write(f"# fetched_at={stamp}\n".encode("utf-8"))
            output.write(raw.to_csv().encode("utf-8"))
        Path(output.name).replace(paths[ticker])

    missing = [ticker for ticker, path in paths.items() if not path.exists()]
    if missing:
        yf.config.debug.hide_exceptions = False
        with TemporaryDirectory(dir=cache) as temporary:
            yf.set_tz_cache_location(temporary)
            with ThreadPoolExecutor(max_workers=4) as workers:
                list(workers.map(download, missing))

    raw_tables = {}
    stamps = []
    for ticker, path in paths.items():
        with path.open(encoding="utf-8", newline="") as snapshot:
            header = snapshot.readline().rstrip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing retrieval timestamp: {path}")
            stamps.append(datetime.fromisoformat(header.split("=", 1)[1]))
            raw_tables[ticker] = pd.read_csv(snapshot, index_col=0)
    return raw_tables, max(stamps).isoformat(timespec="seconds")
# --- END DATA FETCH ---


def daily_dates(raw):
    return raw.set_axis(pd.to_datetime(raw.index.astype(str).str[:10])).sort_index()


def total_return_bars(raw, dates, require_print=True):
    if raw.empty:
        return pd.DataFrame(index=dates, columns=["Open", "High", "Low", "Close"], dtype=float)
    bars = daily_dates(raw).reindex(dates)
    prices = bars[["Open", "High", "Low", "Close"]].where(lambda values: values > 0)
    if require_print:
        # Yahoo sometimes repeats a price on a zero-volume day. There was no opening
        # print on such a row. Volume magnitude never enters ranking or sizing.
        prices = prices.where(bars["Volume"].gt(0), axis=0)
    cash_distribution = bars["Dividends"].fillna(0)
    if "Capital Gains" in bars:
        cash_distribution += bars["Capital Gains"].fillna(0)
    # Split-adjusted raw open and ex-date distribution are available at the opening print.
    open_reference = prices["Open"].fillna(prices["Close"].ffill().shift())
    reinvested = cash_distribution.div(open_reference).where(cash_distribution.ne(0), 0.0)
    if not np.isfinite(reinvested).all() or reinvested.le(-1).any():
        raise ValueError("Distribution without a usable price or with an invalid amount")
    factor = (1 + reinvested).cumprod()
    return prices.mul(factor, axis=0)


def market_data(raw, universe, benchmark):
    reference = daily_dates(raw[benchmark])
    dates = reference.index[reference["Open"].gt(0)]
    reference_bars = total_return_bars(raw[benchmark], dates, require_print=False)
    if reference_bars[["Open", "Close"]].isna().any().any():
        raise ValueError("Benchmark is missing a quote on its session calendar")
    markets = {ticker: total_return_bars(raw[ticker], dates) for ticker in universe}
    panel = {
        field: pd.DataFrame({ticker: markets[ticker][field] for ticker in universe}, index=dates)
        for field in ("Open", "High", "Low", "Close")
    }
    return panel, reference_bars


def training_panel(panel, settings):
    close = panel["Close"]
    opening = panel["Open"]
    gap = settings["momentum_gap"]
    length = settings["momentum_line_length"]
    maturity = settings["lag_sessions"] + 1

    momentum = close.div(close.shift(gap)) - 1
    features = [close.div(close.shift(days)) - 1 for days in settings["lookbacks"]]
    features.extend([
        opening.div(close.shift()) - 1,
        panel["High"].div(close) - 1,
        panel["Low"].div(close) - 1,
        momentum,
        momentum - momentum.shift(length - 1),
    ])
    # Require the latest close before forming ranks. No fill-date eligibility enters here.
    features = [feature.where(close.notna()) for feature in features]
    ranks = [feature.rank(axis=1, pct=True) - 0.5 for feature in features]
    values = np.stack([f.to_numpy() for f in [*features, *ranks]], axis=-1)

    # The auxiliary target ends at t+maturity, including its close. The return target
    # measures a one-session move starting at the next executable open.
    observable_open = opening.where(close.notna())
    future_return = observable_open.shift(-maturity).div(
        observable_open.shift(-settings["lag_sessions"])
    ) - 1
    last = momentum.shift(-maturity)
    first = momentum.shift(length - 1 - maturity)
    low = momentum.rolling(length).min().shift(-maturity)
    high = momentum.rolling(length).max().shift(-maturity)
    trend = np.select(
        [(first < 0) & (last > 0), low > 0, high < 0, (first > 0) & (last < 0)],
        [4, 3, 1, 0], default=2,
    )
    trend = np.where(low.notna() & high.notna(), trend, -1)
    return values, future_return.to_numpy(), trend


def list_targets(groups, classes, fraction, day_count):
    counts = np.stack([
        np.bincount(groups, weights=classes >= level, minlength=day_count)
        for level in range(5)
    ])
    cutoff = (counts >= np.ceil(fraction * counts[0])).sum(axis=0) - 1
    gains = (2.0 ** classes) * (classes >= cutoff[groups])
    return gains / np.bincount(groups, weights=gains, minlength=day_count)[groups]


@dataclass
class ReturnModel:
    center: np.ndarray
    scale: np.ndarray
    shared: np.ndarray
    heads: np.ndarray

    def predict(self, features):
        design = np.column_stack(((features - self.center) / self.scale, np.ones(len(features))))
        hidden = np.tanh(design @ self.shared)
        return hidden @ self.heads[:-1, 0] + self.heads[-1, 0]


def fit_model(training, stop, settings):
    features, future_return, trend = (values[:stop] for values in training)
    aux_weight = settings["aux_weight"]
    list_weight = settings["list_weight"]
    valid = np.isfinite(features).all(axis=-1) & np.isfinite(future_return) & (trend >= 0)
    groups, names = np.nonzero(valid)
    if len(groups) < 500:
        raise ValueError("Fewer than 500 mature training observations")

    inputs = features[groups, names]
    center = inputs.mean(axis=0)
    scale = inputs.std(axis=0).clip(1e-8)
    design = np.column_stack(((inputs - center) / scale, np.ones(len(inputs))))
    return_targets = (future_return[groups, names] * 50).clip(-5, 5)
    width = settings["hidden_width"]
    split = design.shape[1] * width
    utility = np.arange(5.0)
    penalty = settings["l2_penalty"]
    if aux_weight:
        classes = trend[groups, names]
        indicator = np.eye(5)[classes]
        targets = list_targets(groups, classes, settings["top_fraction"], stop)
        active_days = len(np.unique(groups))

    def unpack(weights):
        return weights[:split].reshape(design.shape[1], width), weights[split:].reshape(width + 1, 6)

    def loss_gradient(weights):
        shared, heads = unpack(weights)
        hidden = np.tanh(np.einsum("ij,jk->ik", design, shared))
        with_bias = np.column_stack((hidden, np.ones(len(hidden))))
        logits = np.einsum("ij,jk->ik", with_bias, heads)
        errors = logits[:, 0] - return_targets
        loss = 0.5 * np.mean(errors ** 2) + 0.5 * penalty * (weights @ weights)
        output_gradient = np.zeros_like(logits)
        output_gradient[:, 0] = errors / len(errors)

        if aux_weight:
            log_classes = logits[:, 1:] - logsumexp(logits[:, 1:], axis=1, keepdims=True)
            probabilities = np.exp(log_classes)
            expected = np.einsum("ij,j->i", probabilities, utility)
            # Expected class is bounded between 0 and 4, so exponentiation is safe.
            gain = np.exp(expected)
            group_totals = np.bincount(groups, weights=gain, minlength=stop)[groups]
            cls_loss = -np.sum(indicator * log_classes) / len(errors)
            rank_loss = -np.sum(targets * (expected - np.log(group_totals))) / active_days
            loss += aux_weight * ((1 - list_weight) * cls_loss + list_weight * rank_loss)

            cls_gradient = (probabilities - indicator) / len(errors)
            rank_gradient = (gain / group_totals - targets) / active_days
            expected_gradient = probabilities * (utility - expected[:, None])
            output_gradient[:, 1:] = aux_weight * (
                (1 - list_weight) * cls_gradient
                + list_weight * rank_gradient[:, None] * expected_gradient
            )

        hidden_gradient = np.einsum("ij,kj->ik", output_gradient, heads[:-1]) * (1 - hidden ** 2)
        shared_gradient = np.einsum("ij,ik->jk", design, hidden_gradient)
        heads_gradient = np.einsum("ij,ik->jk", with_bias, output_gradient)
        gradient = np.concatenate((shared_gradient.ravel(), heads_gradient.ravel()))
        return loss, gradient + penalty * weights

    rng = np.random.default_rng(settings["seed"])
    initial = rng.normal(0, 0.15, split + (width + 1) * 6)
    solved = minimize(loss_gradient, initial, jac=True, method="L-BFGS-B",
                      options={"maxiter": settings["max_iterations"]})
    if solved.status not in (0, 1) or not np.isfinite(solved.fun):
        raise RuntimeError(f"Model fit failed: {solved.message}")
    return ReturnModel(center, scale, *unpack(solved.x))


def rebalance_targets(panel, settings):
    training = training_panel(panel, settings)
    values = training[0]
    dates = panel["Close"].index
    months = dates.to_period("M")
    first_of_month = np.flatnonzero(months[1:] != months[:-1]) + 1
    is_cutoff = dates.searchsorted(pd.Timestamp(settings["is_end"]), side="right") - 1
    lag = settings["lag_sessions"]
    models = {}
    targets = {}
    fit_dates = {}
    for fill in first_of_month[dates[first_of_month] >= pd.Timestamp(settings["start"])]:
        signal = fill - lag
        if signal < 0:
            raise ValueError("The calendar does not cover the required signal lag")
        selected_features = values[signal]
        eligible = np.flatnonzero(np.isfinite(selected_features).all(axis=1))
        if len(eligible) < settings["min_names"]:
            continue
        key = dates[fill].to_period("Q") if fill <= is_cutoff else "oos"
        if key not in models:
            available = min(signal, is_cutoff)
            # The last usable training feature date is available - (lag + 1).
            stop = available - lag
            models[key] = fit_model(training, stop, settings)
            fit_dates[str(key)] = dates[available].date().isoformat()
        scores = models[key].predict(selected_features[eligible])
        count = math.ceil(len(eligible) * settings["top_fraction"])
        winners = eligible[np.argsort(-scores, kind="stable")[:count]]
        weight = np.zeros(values.shape[1])
        weight[winners] = 1 / count
        targets[dates[fill]] = weight
    return targets, fit_dates


def execution_rates(settings):
    buy = (settings["commission_bps"] + settings["slippage_bps"]) / 10_000
    sell = buy + settings["sell_tax_bps"] / 10_000
    return buy, sell


def fill_at_open(positions, cash, weight, opening, previous_mark, opening_gap, rates, limit):
    buy_rate, sell_rate = rates
    quoted = np.isfinite(opening)
    indicative = np.where(quoted, opening, 0.0)
    market_value = np.dot(positions, np.where(quoted, opening, previous_mark)) + cash
    desired = np.divide(weight * market_value, indicative,
                        out=positions.copy(), where=quoted)
    change = desired - positions
    sell = np.where(quoted & ~(opening_gap <= -limit), (-change).clip(0), 0.0)
    sell_value = sell @ indicative
    cash += sell_value * (1 - sell_rate)
    positions -= sell

    buy = np.where(quoted & ~(opening_gap >= limit), change.clip(0), 0.0)
    needed = (buy @ indicative) * (1 + buy_rate)
    if needed > cash:
        buy *= cash / needed
    buy_value = buy @ indicative
    cash -= buy_value * (1 + buy_rate)
    if cash < -1e-12:
        raise RuntimeError("Negative cash after fill")
    positions += buy
    legs = np.count_nonzero(sell * indicative > 1e-12) + np.count_nonzero(buy * indicative > 1e-12)
    return max(cash, 0.0), (sell_value + buy_value) / market_value, legs


def simulate(panel, targets, settings):
    close = panel["Close"]
    opening = panel["Open"]
    marks = close.ffill(limit=settings["stale_mark_sessions"]).fillna(0.0)
    previous_marks = marks.shift(fill_value=0.0)
    opening_gaps = opening.div(close.ffill().shift()) - 1
    positions = np.zeros(close.shape[1])
    cash = prior_value = 1.0
    rates = execution_rates(settings)
    limit = settings["opening_limit"]
    rows = []
    first = close.index.searchsorted(pd.Timestamp(settings["start"]))
    for date, open_row, marks_row, old_marks, gaps in zip(
        close.index[first:], opening.to_numpy()[first:], marks.to_numpy()[first:],
        previous_marks.to_numpy()[first:], opening_gaps.to_numpy()[first:],
    ):
        traded, legs = 0.0, 0
        if date in targets:
            cash, traded, legs = fill_at_open(positions, cash, targets[date], open_row, old_marks,
                                              gaps, rates, limit)
        value = float(positions @ marks_row + cash)
        if value <= 0:
            raise RuntimeError("Valuation reached zero")
        rows.append((date, value / prior_value - 1, traded, legs))
        prior_value = value
    return pd.DataFrame(rows, columns=["date", "return", "turnover", "n_trades"]).set_index("date")


def benchmark_results(bars, dates, settings):
    selected = bars.loc[dates]
    buy_rate, _ = execution_rates(settings)
    entry_cost = selected["Open"].iloc[0] * (1 + buy_rate)
    performance = selected["Close"].pct_change()
    performance.iloc[0] = selected["Close"].iloc[0] / entry_cost - 1
    result = pd.DataFrame({"return": performance, "turnover": 0.0, "n_trades": 0})
    result.iloc[0, 1:] = (1 / (1 + buy_rate), 1)
    return result


def prior_us_rate(raw, dates):
    observed = daily_dates(raw)["Close"].dropna()
    # A US close on the same calendar date is later than the entire Shanghai session.
    previous = observed.index.searchsorted(dates, side="left") - 1
    if (previous < 0).any():
        raise ValueError("Missing a prior US Treasury rate for the excess Sharpe calculation")
    return pd.Series(observed.to_numpy()[previous] / (100 * 252), index=dates)


def metrics(daily_results, daily_risk_free):
    if len(daily_results) < 2:
        raise ValueError("Metrics require at least two sessions")
    returns = daily_results["return"].to_numpy()
    excess = returns - daily_risk_free.loc[daily_results.index].to_numpy()
    growth = np.r_[1.0, np.cumprod(1 + returns)]
    years = len(returns) / 252
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(volatility * np.sqrt(252)),
        "sharpe": float(returns.mean() / volatility * np.sqrt(252)) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * np.sqrt(252)) if excess_volatility else None,
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(results, daily_risk_free, is_end):
    in_sample = results.index <= pd.Timestamp(is_end)
    return {
        "is": metrics(results.loc[in_sample], daily_risk_free),
        "oos": metrics(results.loc[~in_sample], daily_risk_free),
        "full": metrics(results, daily_risk_free),
    }


def main():
    settings = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if settings["lag_sessions"] < 1:
        raise ValueError("A close-based signal requires at least one session of lag")
    if not 0 < settings["top_fraction"] <= 1 or settings["momentum_line_length"] < 2:
        raise ValueError("Invalid basket fraction or momentum line length")
    if any(settings[key] < 0 for key in ("commission_bps", "slippage_bps", "sell_tax_bps")):
        raise ValueError("Execution charges must be nonnegative")
    universe = [f"{code:06d}.{block['exchange']}" for block in settings["universe"]
                for code in range(block["first"], block["last"] + 1)]
    benchmark = settings["benchmark"]
    risk_free = settings["risk_free"]
    raw, fetched_at = fetch_daily([*universe, benchmark, risk_free], settings["data_start"], settings["end"])
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print("PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus forward ex-date cash reinvestment at the open")
    if raw[benchmark].empty or raw[risk_free].empty:
        raise RuntimeError("Missing benchmark or Treasury rate data")
    print(f"YAHOO_COVERAGE: {sum(not raw[ticker].empty for ticker in universe)}/{len(universe)} symbols")
    print("YAHOO_NO_BARS: " + ", ".join(ticker for ticker in universe if raw[ticker].empty))
    panel, benchmark_bars = market_data(raw, universe, benchmark)
    dates = panel["Close"].index
    if dates[-1] < pd.Timestamp(settings["end"]) - pd.Timedelta(days=7):
        raise ValueError("Benchmark history ends before the requested sample")
    daily_risk_free = prior_us_rate(raw[risk_free], dates[dates >= pd.Timestamp(settings["start"])])

    is_panel = {field: table.loc[:str(settings["is_end"])] for field, table in panel.items()}
    print("ROBUSTNESS (IS ONLY)")
    trials = 0
    for variant in settings["robustness"]:
        overrides = {key: value for key, value in variant.items() if key != "name"}
        variant_settings = {**settings, **overrides}
        targets, _ = rebalance_targets(is_panel, variant_settings)
        daily_results = simulate(is_panel, targets, variant_settings)
        print(f"ROBUSTNESS_IS {variant['name']}: " + json.dumps(metrics(daily_results, daily_risk_free)))
        trials += 1

    targets, fit_dates = rebalance_targets(panel, settings)
    daily_results = simulate(panel, targets, settings)
    periods = period_metrics(daily_results, daily_risk_free, settings["is_end"])
    if periods["is"]["n_trades"] <= 0 or periods["oos"]["n_trades"] <= 0:
        raise RuntimeError("Official sample did not produce fills in both periods")
    reference = benchmark_results(benchmark_bars, daily_results.index, settings)
    comparison = period_metrics(reference, daily_risk_free, settings["is_end"])
    print("FIT_CUTOFF_CLOSES: " + json.dumps(fit_dates, sort_keys=True))
    for name, result in periods.items():
        print(f"{name.upper()}: " + json.dumps(result))
        print(f"BENCHMARK_{name.upper()}: " + json.dumps(comparison[name]))
    print(f"PARAM_COMBOS_TRIED: {trials + 1}")
    print("RUN_STATUS: 已回测 (pending review)")
    payload = {
        "strategy": settings["strategy"],
        "data_range": {"start": str(daily_results.index[0].date()), "end": str(daily_results.index[-1].date())},
        **periods,
        "benchmark": {"name": benchmark, **comparison},
    }
    print("RESULTS_JSON: " + json.dumps(payload, allow_nan=False))


if __name__ == "__main__":
    main()

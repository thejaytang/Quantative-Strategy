"""Cross-asset drawdown budgeting with historical path signatures.

Paper: Generating drawdown-realistic financial price paths using path signatures,
Emiel Lemahieu, Kris Boudt, Maarten Wyns (2023), CC BY 4.0,
https://arxiv.org/abs/2309.04507.
Data source: Yahoo Finance via yfinance, https://finance.yahoo.com/.

References read for comparison, with independently written strategy code:
https://github.com/patrick-kidger/signatory (Apache-2.0)
https://pypi.org/project/signatory/ (Apache-2.0)
https://github.com/bottler/iisignature (MIT)
https://github.com/SigCGANs/Conditional-Sig-Wasserstein-GANs (no license located)
https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.py
(Apache-2.0, read-only comparison)
https://github.com/ranaroussi/yfinance (Apache-2.0, runtime data client)
https://emiellemahieu.github.io/blog/generating-drawdown-realistic-markets-using-path-signatures
(author's project page, all rights reserved)
https://help.yahoo.com/kb/SLN28256.html (price-adjustment convention, no code license)
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = "Yahoo split-normalized OHLC, causal ex-date distribution adjustment"


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    overnight: np.ndarray
    intraday: np.ndarray
    total_return_close: np.ndarray
    risk_free: np.ndarray

    def through(self, stop):
        return Market(self.dates[:stop], self.overnight[:stop], self.intraday[:stop],
                      self.total_return_close[:stop], self.risk_free[:stop])


# --- DATA FETCH (network) ---
def download_yahoo(tickers, start, end, directory):
    import yfinance as yf
    from yfinance._http import new_session

    finance_hosts = {"finance.yahoo.com", "query1.finance.yahoo.com", "query2.finance.yahoo.com"}
    deadline = monotonic() + 90
    with TemporaryDirectory(dir=directory) as client_directory, new_session() as session:
        yf.set_tz_cache_location(client_directory)
        send = session.request

        def finance_request(method, url, *args, **kwargs):
            scheme, _, address = url.partition("://")
            if scheme != "https" or address.partition("/")[0] not in finance_hosts:
                raise PermissionError("The data client may use Yahoo Finance hosts only")
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError("Yahoo Finance download exceeded its time limit")
            kwargs.update(allow_redirects=False, timeout=min(remaining, 8))
            return send(method, url, *args, **kwargs)

        session.request = finance_request
        return yf.download(
            tickers, start=start, end=end, interval="1d", auto_adjust=False,
            actions=True, repair=False, keepna=True, ignore_tz=True, threads=False,
            multi_level_index=True, progress=False, timeout=8, session=session,
        )


def load_raw_data(tickers, start, end):
    directory = ROOT / "data_cache"
    directory.mkdir(exist_ok=True)
    ticker_key = sha256(",".join(sorted(tickers)).encode()).hexdigest()[:12]
    snapshot = directory / f"yahoo_{start}_{end}_{ticker_key}.csv"
    marker = b"# fetched_at="
    if not snapshot.is_file():
        raw = download_yahoo(tickers, start, end, directory)
        if raw is None or raw.empty or "Close" not in raw.columns.get_level_values(0):
            raise RuntimeError("Yahoo Finance returned no daily table")
        if not raw["Close"].reindex(columns=tickers).notna().any().all():
            raise RuntimeError("Yahoo Finance did not return every requested ticker")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Preserve the entire yfinance table as CSV before any model transformation.
        payload = marker + fetched_at.encode() + b"\n" + raw.to_csv().encode()
        with NamedTemporaryFile(dir=directory, suffix=".part", delete=False) as pending:
            path = Path(pending.name)
            try:
                pending.write(payload)
                pending.close()
                path.replace(snapshot)
            finally:
                path.unlink(missing_ok=True)

    with snapshot.open("rb") as source:
        header = source.readline()
        if not header.startswith(marker):
            raise ValueError("Missing snapshot fetch timestamp")
        fetched_at = header[len(marker):].decode().strip()
        if datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError("Snapshot fetch timestamp must include a timezone")
        raw = pd.read_csv(BytesIO(source.read()), header=[0, 1], index_col=0, parse_dates=[0])
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, assets, risk_free_proxy, dates):
    if not isinstance(raw.index, pd.DatetimeIndex) or raw.index.hasnans or not raw.index.is_unique:
        raise ValueError("The data table must have distinct trading dates")
    start, end = pd.Timestamp(dates["data_start"]), pd.Timestamp(dates["end_exclusive"])
    raw = raw.sort_index().loc[lambda table: (table.index >= start) & (table.index < end)]
    tickers = [*assets, risk_free_proxy]
    opens, closes = raw["Open"][tickers], raw["Close"][tickers]
    if raw.empty or raw.index[0] > start + pd.Timedelta(days=7) or raw.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError("The Yahoo Finance table does not span the configured dates")
    # BIL may begin during warmup, but every reported return needs its previous close.
    first_test = raw.index.searchsorted(pd.Timestamp(dates["backtest_start"]))
    if not 0 < first_test < len(raw):
        raise ValueError("Both warmup data and backtest data are required")
    for quotes in (opens, closes):
        prices = np.r_[quotes[assets].to_numpy().ravel(), quotes[risk_free_proxy].iloc[first_test - 1:]]
        if not (np.isfinite(prices) & (prices > 0)).all():
            raise ValueError("Missing or nonpositive daily open/close price")

    payouts = raw["Dividends"][tickers].copy()
    if "Capital Gains" in raw.columns.get_level_values(0):
        payouts += raw["Capital Gains"].reindex(columns=tickers).fillna(0.0)
    distributions = np.r_[payouts[assets].to_numpy().ravel(), payouts[risk_free_proxy].iloc[first_test:]]
    if not (np.isfinite(distributions) & (distributions >= 0)).all():
        raise ValueError("Missing or negative ex-date distribution")

    # The ex-date adjustment uses the prior close and the published distribution.
    # Yahoo's Open, Close and payout events already use split-normalized units.
    previous_close = closes.shift(1)
    ex_date_factor = 1.0 - payouts / previous_close
    factors = np.r_[ex_date_factor[assets].iloc[1:].to_numpy().ravel(),
                    ex_date_factor[risk_free_proxy].iloc[first_test:]]
    if not (np.isfinite(factors) & (factors > 0)).all():
        raise ValueError("Invalid ex-date adjustment factor")
    overnight = opens / previous_close / ex_date_factor
    intraday = closes / opens
    daily_growth = overnight * intraday
    return Market(raw.index, overnight[assets].to_numpy(), intraday[assets].to_numpy(),
                  daily_growth[assets].fillna(1.0).cumprod().to_numpy(),
                  daily_growth[risk_free_proxy].to_numpy() - 1.0)


def signature_features(total_return_close, feature_sessions, scale):
    """Degree-one increments and degree-two log-signature areas of each window."""
    returns = np.diff(np.log(total_return_close), axis=0) / scale
    windows = np.lib.stride_tricks.sliding_window_view(returns, feature_sessions, axis=0)
    windows = windows.swapaxes(1, 2)
    time_steps = np.full((*windows.shape[:2], 1), 1.0 / feature_sessions)
    increments = np.concatenate((time_steps, windows), axis=2)
    points_before = increments.cumsum(axis=1) - increments
    cross_terms = np.einsum("nti,ntj->nij", points_before, increments)
    areas = (cross_terms - cross_terms.swapaxes(1, 2)) / 2
    left, right = np.triu_indices(increments.shape[2], k=1)
    return np.column_stack((windows.sum(axis=1), areas[:, left, right]))


def select_scenarios(features, signal, archive_end, model, lag):
    lookback, horizon = model["feature_sessions"], model["forecast_sessions"]
    # A candidate outcome must be fully observed before the query window begins.
    final_endpoint = min(signal - lookback, archive_end) - lag - horizon + 1
    if final_endpoint < lookback:
        raise ValueError("The configured warmup leaves no mature historical scenarios")
    eligible = features[:final_endpoint - lookback + 1]
    delta = eligible - features[signal - lookback]
    nearest_first = np.argsort(np.einsum("ij,ij->i", delta, delta), kind="stable") + lookback
    selected = []
    for endpoint in nearest_first:
        if all(abs(endpoint - other) >= horizon for other in selected):
            selected.append(endpoint)
            if len(selected) == model["neighbors"]:
                return np.asarray(selected)
    raise ValueError("The configured warmup leaves too few non-overlapping scenarios")


def drawdown_weights(market, signal, endpoints, grid, model, lag):
    entries = endpoints + lag
    if np.any(entries + model["forecast_sessions"] - 1 > signal - model["feature_sessions"]):
        raise ValueError("A historical scenario overlaps the current feature window")
    entry_units = market.total_return_close[entries - 1] * market.overnight[entries]
    steps = entries[:, None] + np.arange(model["forecast_sessions"])
    paths = market.total_return_close[steps] / entry_units[:, None, :]
    risky_paths, defensive_paths = paths[:, :, :-1].mean(axis=2), paths[:, :, -1]
    fractions = grid[:, None, None]
    mixed = fractions * risky_paths + (1.0 - fractions) * defensive_paths
    peaks = np.maximum(1.0, np.maximum.accumulate(mixed, axis=2))
    drawdowns = (1.0 - mixed / peaks).mean(axis=2)
    tail_count = int(np.ceil(model["tail_fraction"] * len(endpoints)))
    tail_risk = np.sort(drawdowns, axis=1)[:, -tail_count:].mean(axis=1)
    acceptable = grid[tail_risk <= model["average_drawdown_budget"]]
    risky_weight = acceptable[-1] if len(acceptable) else 0.0
    return basket_weights(risky_weight, paths.shape[2] - 1)


def basket_weights(risky_weight, count):
    return np.r_[np.full(count, risky_weight / count), 1.0 - risky_weight]


def target_weights(market, first, archive_end, model, lag):
    lookback = model["feature_sessions"]
    for key in ("feature_sessions", "forecast_sessions", "neighbors", "risky_weight_steps"):
        if type(model[key]) is not int or model[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    if not 0 < model["tail_fraction"] <= 1 or not 0 <= model["average_drawdown_budget"] < 1:
        raise ValueError("Tail fraction or drawdown budget is out of range")
    if not np.isfinite(model["log_price_scale"]) or model["log_price_scale"] <= 0:
        raise ValueError("Log-price scale must be finite and positive")
    if lookback > first:
        raise ValueError("Price history does not cover the signature lookback")
    features = signature_features(market.total_return_close[:, :-1], lookback, model["log_price_scale"])
    grid = np.linspace(0, 1, model["risky_weight_steps"] + 1)
    # The first observed session of month can be recognized at its own close.
    months = market.dates.to_period("M").asi8
    signals = np.flatnonzero(months[1:] != months[:-1]) + 1
    fills = {}
    for signal in signals[(signals >= first) & (signals + lag < len(months))]:
        endpoints = select_scenarios(features, signal, archive_end, model, lag)
        fills[signal + lag] = drawdown_weights(market, signal, endpoints, grid, model, lag)
    return fills


def rebalance(before, cash, weights, rate):
    """Sell at the open, then proportionally limit buys to cash after fees."""
    desired = (before.sum() + cash) * weights
    change = desired - before
    sells, planned_buys = np.maximum(-change, 0.0), np.maximum(change, 0.0)
    funding = cash + sells.sum() * (1.0 - rate)
    planned_cost = planned_buys.sum() * (1.0 + rate)
    debit = min(funding, planned_cost)
    buys = planned_buys * (debit / planned_cost) if planned_cost else planned_buys
    return before - sells + buys, funding - debit, sells + buys


def simulate(market, first, fills, execution):
    costs, slippage = execution["costs_bps"], execution["slippage_bps"]
    if not (costs >= 0 and slippage >= 0 and costs + slippage < 10_000):
        raise ValueError("Costs and slippage must be nonnegative and total less than 10,000 bps")
    rate = (costs + slippage) / 10_000
    positions = np.zeros(market.intraday.shape[1])
    cash = previous_value = 1.0
    rows = []
    for day in range(first, len(market.dates)):
        positions *= market.overnight[day]
        traded_fraction = 0.0
        n_trades = 0
        if day in fills:
            opening_value = positions.sum() + cash
            positions, cash, traded = rebalance(positions, cash, fills[day], rate)
            traded_fraction = traded.sum() / opening_value
            n_trades = np.count_nonzero(traded > 1e-10 * opening_value)
        positions *= market.intraday[day]
        value = positions.sum() + cash
        rows.append((value / previous_value - 1.0, market.risk_free[day], traded_fraction, n_trades))
        previous_value = value
    return pd.DataFrame(rows, index=market.dates[first:], columns=["return", "risk_free", "turnover", "n_trades"])


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    value = np.r_[1.0, np.cumprod(1.0 + returns)]
    excess = returns - daily_results["risk_free"].to_numpy()
    volatility, excess_volatility = returns.std(ddof=1), excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": value[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0,
        "ann_vol": volatility * annualizer,
        "sharpe": returns.mean() / volatility * annualizer if volatility > 0 else None,
        "sharpe_excess": excess.mean() / excess_volatility * annualizer if excess_volatility > 0 else None,
        "max_drawdown": np.min(value / np.maximum.accumulate(value) - 1.0),
        "total_return": value[-1] - 1.0,
        "turnover": daily_results["turnover"].mean() * SESSIONS_PER_YEAR,
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def robustness(config, market, first, stop, default_results):
    print("ROBUSTNESS (IS only)")
    print("Default IS " + json.dumps(metrics(default_results.iloc[:stop - first]), allow_nan=False))
    is_market = market.through(stop)
    model, execution = config["model"], config["execution"]
    trials = 0
    for key in ("neighbors", "average_drawdown_budget"):
        for alternative in config["robustness"][key]:
            fills = target_weights(is_market, first, stop - 1, {**model, key: alternative}, execution["lag_sessions"])
            result = simulate(is_market, first, fills, execution)
            print(f"{key}={alternative} " + json.dumps(metrics(result), allow_nan=False))
            trials += 1
    cost_multiplier = config["robustness"]["cost_multiplier"]
    higher_costs = {**execution, "costs_bps": execution["costs_bps"] * cost_multiplier,
                    "slippage_bps": execution["slippage_bps"] * cost_multiplier}
    fills = target_weights(is_market, first, stop - 1, model, execution["lag_sessions"])
    result = simulate(is_market, first, fills, higher_costs)
    print(f"cost_multiplier={cost_multiplier} " + json.dumps(metrics(result), allow_nan=False))
    return trials + 1


def main():
    config = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    dates, model, execution = config["dates"], config["model"], config["execution"]
    assets = [*config["risky_assets"], config["defensive_asset"]]
    tickers = [*assets, config["risk_free_proxy"]]
    if len(assets) < 2 or len(set(tickers)) != len(tickers) or not all(ticker.isalpha() for ticker in tickers):
        raise ValueError("Provide distinct ETF symbols for the model and the risk-free proxy")
    lag = execution["lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("Execution lag must be a positive integer number of sessions")
    raw, fetched_at = load_raw_data(tickers, dates["data_start"], dates["end_exclusive"])
    market = prepare_market(raw, assets, config["risk_free_proxy"], dates)
    first = market.dates.searchsorted(pd.Timestamp(dates["backtest_start"]))
    stop = market.dates.searchsorted(pd.Timestamp(dates["oos_start"]))
    if first < model["feature_sessions"] or stop - first < 2 or len(market.dates) - stop < 2:
        raise ValueError("The configured dates need warmup and distinct IS and OOS periods")

    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    fills = target_weights(market, first, stop - 1, model, lag)
    daily_results = simulate(market, first, fills, execution)
    benchmark_weights = basket_weights(1.0, len(assets) - 1)
    benchmark_results = simulate(market, first, dict.fromkeys(fills, benchmark_weights), execution)
    split = stop - first
    result = {
        "strategy": config["strategy"],
        "data_range": {"start": str(market.dates[first].date()), "end": str(market.dates[-1].date())},
        "is": metrics(daily_results.iloc[:split]),
        "oos": metrics(daily_results.iloc[split:]),
        "full": metrics(daily_results),
        "benchmark": metrics(benchmark_results),
    }
    if any(result[period]["n_trades"] == 0 for period in ("is", "oos", "full")):
        raise RuntimeError("The default strategy must generate fills in both periods")
    trials = 1 + robustness(config, market, first, stop, daily_results)
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()}: " + json.dumps(result[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

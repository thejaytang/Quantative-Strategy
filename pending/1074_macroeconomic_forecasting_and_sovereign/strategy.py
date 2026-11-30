"""Monthly U.S. macro risk allocation between SPY and IEF.

Paper (CC BY 4.0): https://arxiv.org/abs/2301.09856
https://arxiv.org/pdf/2301.09856
Research references (ideas only):
- Recession Probability Model notebook (MIT):
  https://github.com/SecondOrderEdge/Recession_Probability_Model/blob/main/Recession_Probability_Model.ipynb
  https://github.com/SecondOrderEdge/Recession_Probability_Model/blob/main/LICENSE
- statsmodels dynamic factors notebook (BSD-3-Clause):
  https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_dfm_coincident.html
  https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
- BMS, the paper's baseline package (BSD-3-Clause):
  https://cran.r-project.org/package=BMS
- NowcastBox (MIT): https://pypi.org/project/nowcastbox/0.1.2/
- QuantConnect Research example (documentation, code license unspecified):
  https://www.quantconnect.com/docs/v1/research/alternative-data
Data source: finance.yahoo.com via yfinance (Apache-2.0) and fred.stlouisfed.org CSV.
https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
https://github.com/ranaroussi/yfinance
"""

import io
import json
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


TRADING_DAYS = 252
PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC with causal ex-date reinvestment from prior close"


# --- DATA FETCH (network) ---
class YahooChart:
    """Keyless daily chart transport for yfinance's PriceHistory parser."""

    def __init__(self, session):
        self.session = session

    def get(self, url, *, params, timeout):
        if not url.startswith("https://query2.finance.yahoo.com/v8/finance/chart/"):
            raise ValueError(f"Unexpected Yahoo chart URL {url}")
        response = self.session.get(url, params=params, timeout=timeout, allow_redirects=False)
        response.raise_for_status()
        return response

    cache_get = get


def cached_csv(cache, name, read_source):
    path = cache / f"{name}.csv"
    if path.is_file():
        stamp, payload = path.read_bytes().split(b"\n", 1)
        if not stamp.startswith(b"# fetched_at=") or not payload:
            raise ValueError(f"Invalid snapshot {path}")
        return payload, datetime.fromisoformat(stamp[len(b"# fetched_at="):].decode())

    payload = read_source()
    stamp = datetime.now(timezone.utc)
    with tempfile.NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(f"# fetched_at={stamp.isoformat()}\n".encode() + payload)
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return payload, stamp


def fetch_yahoo(session, symbol, start, end, exchange_timezone):
    import yfinance as yf
    from yfinance.scrapers.history import PriceHistory

    yf.config.debug.hide_exceptions = False
    history = PriceHistory(YahooChart(session), symbol, exchange_timezone, session=session)
    raw = history.history(
        start=start, end=end, interval="1d", auto_adjust=False, actions=True,
        repair=False, keepna=True, timeout=20,
    )
    if raw.empty or not {"Open", "Close", "Dividends", "Stock Splits"}.issubset(raw.columns):
        raise ValueError(f"Incomplete Yahoo history for {symbol}")
    return raw.to_csv().encode("utf-8")


def fetch_fred(session, series_id, start, end):
    response = session.get(
        "https://fred.stlouisfed.org/graph/fredgraph.csv",
        params={"id": series_id, "cosd": start, "coed": end},
        timeout=20, allow_redirects=False,
    )
    response.raise_for_status()
    header = response.content.splitlines()[0].decode("utf-8-sig")
    if header.split(",")[-1] != series_id:
        raise ValueError(f"Unexpected FRED CSV header for {series_id}")
    return response.content


def fetch_data(config):
    from curl_cffi import requests

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    dates = config["dates"]
    universe = config["universe"]
    symbols = dict.fromkeys(universe[key] for key in ("risk_on", "risk_off", "benchmark", "risk_free"))
    series_ids = dict.fromkeys(item["id"] for item in config["fred"].values())
    if any(not re.fullmatch(r"[A-Z0-9]+", key) for key in (*symbols, *series_ids)):
        raise ValueError("Expected U.S. ETF symbols and FRED series identifiers")

    price_start = pd.Timestamp(dates["price_start"]).date().isoformat()
    macro_start = pd.Timestamp(dates["macro_start"]).date().isoformat()
    end = pd.Timestamp(dates["evaluation_end"])
    end_inclusive = end.date().isoformat()
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()

    prices, macro, timestamps = {}, {}, []
    with requests.Session(impersonate="chrome") as session:
        for symbol in symbols:
            payload, stamp = cached_csv(cache, f"yahoo_{symbol}_{price_start}_{end_exclusive}", lambda: (
                fetch_yahoo(session, symbol, price_start, end_exclusive, universe["exchange_timezone"])
            ))
            prices[symbol] = pd.read_csv(io.BytesIO(payload))
            timestamps.append(stamp)
        for identifier in series_ids:
            payload, stamp = cached_csv(cache, f"fred_{identifier}_{macro_start}_{end_inclusive}", lambda: (
                fetch_fred(session, identifier, macro_start, end_inclusive)
            ))
            macro[identifier] = pd.read_csv(io.BytesIO(payload), na_values=["."])
            timestamps.append(stamp)
    return prices, macro, max(timestamps)
# --- END DATA FETCH ---


def adjusted_prices(raw_prices):
    openings, closings = {}, {}
    for symbol, raw in raw_prices.items():
        dates = pd.DatetimeIndex(pd.to_datetime(raw["Date"].str.slice(0, 10), format="%Y-%m-%d"))
        if not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(f"Invalid price calendar for {symbol}")
        opening = raw["Open"].to_numpy(dtype=float)
        closing = raw["Close"].to_numpy(dtype=float)
        if not (np.isfinite(opening).all() and np.isfinite(closing).all()
                and (opening > 0).all() and (closing > 0).all()):
            raise ValueError(f"Missing or nonpositive prices for {symbol}")

        distribution = raw["Dividends"].to_numpy(dtype=float)
        if "Capital Gains" in raw:
            distribution = distribution + raw["Capital Gains"].to_numpy(dtype=float)
        previous_close = closing[:-1]
        ex_price = previous_close - distribution[1:]
        if not np.isfinite(distribution).all() or (distribution < 0).any() or (ex_price <= 0).any():
            raise ValueError(f"Invalid distributions for {symbol}")
        # Yahoo's OHLC already reflects splits. This factor uses the distribution
        # on its ex-date and the prior close, so it is available at the open.
        scale = np.r_[1.0, np.cumprod(previous_close / ex_price)]
        openings[symbol] = pd.Series(opening * scale, index=dates)
        closings[symbol] = pd.Series(closing * scale, index=dates)

    calendar = next(iter(openings.values())).index
    if any(not series.index.equals(calendar) for series in openings.values()):
        raise ValueError("ETF price calendars do not match")
    return pd.DataFrame(openings), pd.DataFrame(closings)


def month_end(months):
    return months.to_timestamp(how="end").normalize()


def macro_panel(raw_macro, config):
    fred = config["fred"]
    settings = config["model"]
    dates = config["dates"]
    months = pd.period_range(dates["macro_start"], dates["evaluation_end"], freq="M")
    cutoff = month_end(months) - pd.Timedelta(days=settings["feature_buffer_days"])
    families = {}
    for name, info in fred.items():
        raw = raw_macro[info["id"]]
        observed = pd.DatetimeIndex(pd.to_datetime(raw.iloc[:, 0], format="%Y-%m-%d"))
        if not observed.is_unique or not observed.is_monotonic_increasing:
            raise ValueError(f"Invalid FRED calendar for {name}")
        series = pd.Series(raw[info["id"]].to_numpy(dtype=float), index=observed.to_period("M"))
        if name == "yield_spread":
            series = series.groupby(level=0).mean()
        families[name] = series.reindex(months)

    labor = families["labor"]
    inflation = 100 * (families["inflation"] / families["inflation"].shift(12) - 1)
    spread = families["yield_spread"]
    changes = settings["feature_change_months"]
    features = []
    for name, values in {"labor": labor, "inflation": inflation, "yield_spread": spread}.items():
        columns = pd.DataFrame({name: values, f"{name}_change": values.diff(changes)}).dropna()
        columns.index = month_end(columns.index) + pd.Timedelta(days=fred[name]["release_lag_days"])
        columns = columns.reindex(
            cutoff, method="ffill", tolerance=pd.Timedelta(days=settings["feature_max_age_days"]),
        )
        columns.index = months
        features.append(columns)

    horizon = settings["horizon_months"]
    future_labor = pd.concat([labor.shift(-offset) for offset in range(1, horizon + 1)], axis=1)
    worst_labor = future_labor.max(axis=1, skipna=False)
    label = (worst_labor >= settings["labor_threshold_pp"]).where(worst_labor.notna())
    available = month_end(months + horizon) + pd.Timedelta(days=fred["labor"]["release_lag_days"])
    return pd.concat(features, axis=1), label, available


def decision_schedule(calendar, evaluation, config):
    settings = config["model"]
    lag = config["execution"]["signal_lag_sessions"]
    month_ends = calendar.to_series().groupby(calendar.to_period("M")).last()
    fill_indices = calendar.get_indexer(month_ends) + lag
    schedule = month_ends.loc[fill_indices < len(calendar)].to_frame("signal")
    schedule["fill"] = calendar[fill_indices[fill_indices < len(calendar)]]
    schedule["feature_cutoff"] = month_end(schedule.index) - pd.Timedelta(days=settings["feature_buffer_days"])
    schedule = schedule.loc[schedule["fill"].isin(evaluation)]
    if schedule.empty or (schedule["feature_cutoff"] > schedule["signal"]).any():
        raise ValueError("Macro cutoff must precede the signal close")
    if (schedule["signal"] >= schedule["fill"]).any() or not schedule["fill"].is_unique:
        raise ValueError("Execution requires a unique later session")
    return schedule


def allocations(panel, schedule, config, components):
    features, labels, available = panel
    settings = config["model"]
    universe = config["universe"]
    split = pd.Timestamp(config["dates"]["is_end"])
    fit_cutoff = None
    targets = {}
    for row in schedule.itertuples():
        cutoff = min(row.signal, split)
        if cutoff != fit_cutoff:
            eligible = (available <= cutoff) & labels.notna() & features.notna().all(axis=1)
            training = features.loc[eligible]
            target = labels.loc[eligible].astype(int)
            if len(training) < settings["min_train_months"] or target.nunique() != 2:
                raise ValueError(f"Insufficient matured training sample on {cutoff.date()}")
            model = make_pipeline(
                StandardScaler(), PCA(n_components=components, svd_solver="full"),
                LogisticRegression(C=settings["logit_c"], class_weight="balanced", max_iter=500),
            )
            model.fit(training, target)
            fit_cutoff = cutoff

        current = features.loc[[row.Index]]
        if current.isna().any(axis=None):
            raise ValueError(f"Missing or stale macro input for {row.Index}")
        risk_score = model.predict_proba(current)[0, 1]
        targets[row.fill] = universe["risk_off"] if risk_score >= settings["defensive_score"] else universe["risk_on"]
    return targets


def simulate(openings, closings, targets, friction):
    cash, units, previous_value = 1.0, 0.0, 1.0
    position = None
    rows = []
    for date in openings.index:
        target = targets.get(date, position)
        turnover, trades = 0.0, 0
        if target != position:
            sale = 0.0 if position is None else units * openings.at[date, position]
            before_fill = cash + sale
            cash += sale * (1 - friction)
            purchase = cash / (1 + friction)
            units = purchase / openings.at[date, target]
            cash = 0.0  # Purchase plus its charges consumes exactly the available cash.
            turnover = (sale + purchase) / before_fill
            trades = 1 if position is None else 2
            position = target

        value = cash if position is None else cash + units * closings.at[date, position]
        rows.append((value / previous_value - 1, turnover, trades))
        previous_value = value
    return pd.DataFrame(rows, index=openings.index, columns=["return", "turnover", "n_trades"])


def sharpe(returns):
    vol = returns.std(ddof=1)
    return float(np.sqrt(TRADING_DAYS) * returns.mean() / vol) if vol > 0 else None


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    years = len(returns) / TRADING_DAYS
    return {
        "cagr": float(growth[-1] ** (1 / years) - 1),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[returns.index]),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        "total_return": float(growth[-1] - 1),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def period_metrics(daily_results, risk_free, split):
    early = daily_results.index <= split
    return {
        "is": metrics(daily_results.loc[early], risk_free),
        "oos": metrics(daily_results.loc[~early], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def print_metrics(label, result):
    print(f"{label}: {json.dumps(result, allow_nan=False)}")


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    dates = config["dates"]
    universe = config["universe"]
    start, split, end = (pd.Timestamp(dates[key]) for key in ("evaluation_start", "is_end", "evaluation_end"))
    execution = config["execution"]
    friction = (execution["cost_bps"] + execution["slippage_bps"]) / 10_000
    higher_friction = friction + config["robustness"]["extra_cost_bps"] / 10_000
    if not start < split < end or execution["signal_lag_sessions"] < 1:
        raise ValueError("Invalid evaluation dates or execution lag")
    if min(execution["cost_bps"], execution["slippage_bps"]) < 0 or not 0 <= friction < higher_friction < 1:
        raise ValueError("Invalid base or stressed transaction friction")
    if config["model"]["horizon_months"] < 1 or config["model"]["feature_buffer_days"] < 0:
        raise ValueError("Invalid macro horizon or feature cutoff")

    prices, macro, fetched_at = fetch_data(config)
    openings, closings = adjusted_prices(prices)
    evaluation = openings.loc[start:end].index
    if (len(evaluation[evaluation <= split]) < 2 or len(evaluation[evaluation > split]) < 2
            or evaluation[0] == openings.index[0]
            or evaluation[0] - start > pd.Timedelta(days=7)
            or end - evaluation[-1] > pd.Timedelta(days=7)):
        raise ValueError("Prices do not cover the evaluation dates and prior close")

    schedule = decision_schedule(openings.index, evaluation, config)
    panel = macro_panel(macro, config)
    risk_free = closings[universe["risk_free"]].pct_change()
    openings, closings = openings.loc[evaluation], closings.loc[evaluation]
    components = config["model"]["pca_components"]

    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print("ROBUSTNESS (IS only)")
    early_schedule = schedule.loc[schedule["fill"] <= split]
    early_targets = allocations(panel, early_schedule, config, components)
    trials = 1
    for alternative in config["robustness"]["pca_components"]:
        targets = allocations(panel, early_schedule, config, alternative)
        daily = simulate(openings.loc[:split], closings.loc[:split], targets, friction)
        print_metrics(f"IS PCA={alternative}", metrics(daily, risk_free))
        trials += 1
    daily = simulate(openings.loc[:split], closings.loc[:split], early_targets, higher_friction)
    print_metrics(f"IS friction={higher_friction * 10_000:g} bps", metrics(daily, risk_free))
    trials += 1

    later_schedule = schedule.loc[schedule["fill"] > split]
    targets = early_targets | allocations(panel, later_schedule, config, components)
    daily_results = simulate(openings, closings, targets, friction)
    benchmark = simulate(openings, closings, {evaluation[0]: universe["benchmark"]}, friction)
    strategy_periods = period_metrics(daily_results, risk_free, split)
    benchmark_periods = period_metrics(benchmark, risk_free, split)
    if strategy_periods["full"]["n_trades"] < 3:
        raise ValueError("The default specification did not rotate between ETFs")
    for period in ("is", "oos", "full"):
        print_metrics(period.upper(), strategy_periods[period])
        print_metrics(f"BENCHMARK {period.upper()}", benchmark_periods[period])

    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("LOOK_AHEAD_CHECK: later-session open; prior-close ex-date adjustment; "
          "lagged macro snapshots and matured labels; fixed model through OOS")
    print_metrics("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": str(evaluation[0].date()), "end": str(evaluation[-1].date())},
        **strategy_periods,
        "benchmark": {"name": f"{universe['benchmark']} buy and hold", **benchmark_periods},
    })


if __name__ == "__main__":
    main()

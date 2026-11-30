"""Research-only backtest for 1104_copula_based_deviation_measure_of_cointe.

Paper: Alexander Shulzhenko (2023), Copula-based deviation measure of
cointegrated financial assets, CC BY 4.0.
https://arxiv.org/abs/2312.02081
https://arxiv.org/html/2312.02081

Open-source references (methodology only, independent implementation):
graysonsking/copula-pairs-trading, MIT.
https://github.com/graysonsking/copula-pairs-trading
https://github.com/graysonsking/copula-pairs-trading/blob/main/LICENSE
Hudson & Thames ArbitrageLab Basic Copula strategy, BSD-3-Clause.
https://github.com/hudson-and-thames/arbitragelab/blob/master/docs/source/trading/basic_copula.rst
https://github.com/hudson-and-thames/arbitragelab/blob/master/LICENSE.txt
https://pypi.org/project/arbitragelab/
QuantConnect research notebook, code license unspecified, read-only.
https://www.quantconnect.com/research/15298/pairs-trading-copula-vs-cointegration/

Data source: Yahoo Finance daily ETF history via yfinance.
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize_scalar
from scipy.special import ndtr, ndtri
from scipy.stats import rankdata
from statsmodels.tsa.stattools import coint


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "Yahoo split-adjusted Open/Close (auto_adjust=False); "
    "cash distributions at ex-date close; causal total-return signals"
)


# --- DATA FETCH (network) ---
def fetch_raw(tickers, start, end):
    """Return untouched yfinance tables and their latest UTC capture time."""
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    paths = {
        ticker: cache / f"yfinance_{ticker}_{start.date()}_{end.date()}.csv"
        for ticker in tickers
    }
    missing = [ticker for ticker, path in paths.items() if not path.is_file()]
    if missing:
        with TemporaryDirectory(prefix="yfinance-", dir=cache) as session_cache:
            yf.set_tz_cache_location(session_cache)
            for ticker in missing:
                raw = yf.Ticker(ticker).history(
                    start=start.strftime("%Y-%m-%d"),
                    end=(end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                    interval="1d",
                    actions=True,
                    auto_adjust=False,
                    keepna=True,
                    timeout=12,
                )
                if raw.empty:
                    raise RuntimeError(f"Yahoo Finance returned no daily rows for {ticker}")
                stamp = datetime.now(timezone.utc).isoformat()
                payload = raw.to_csv().encode("utf-8")
                with NamedTemporaryFile(dir=cache, delete=False) as tmp:
                    tmp.write(f"# fetched_at={stamp}\n".encode("utf-8"))
                    tmp.write(payload)
                Path(tmp.name).replace(paths[ticker])

    tables, timestamps = {}, []
    for ticker, path in paths.items():
        with path.open("rb") as snapshot:
            header = snapshot.readline().decode("utf-8").strip()
            if not header.startswith("# fetched_at="):
                raise ValueError(f"Missing fetch time in {path}")
            timestamps.append(datetime.fromisoformat(header.removeprefix("# fetched_at=")))
            tables[ticker] = pd.read_csv(snapshot, index_col=0)
    return tables, max(timestamps).isoformat()


# --- END DATA FETCH ---


@dataclass
class MarketData:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def before(self, cut):
        earlier = self.closes.index < cut
        return MarketData(
            self.opens.loc[earlier], self.closes.loc[earlier], self.distributions.loc[earlier]
        )

    def total_returns(self):
        return (self.closes + self.distributions).div(self.closes.shift()) - 1.0


def prepare_market(raw_tables, base, start, end):
    tables = {}
    for ticker, table in raw_tables.items():
        frame = table.copy()
        frame.index = pd.to_datetime(frame.index.str.slice(0, 10), format="%Y-%m-%d")
        if frame.index.has_duplicates:
            raise ValueError(f"Duplicate daily dates for {ticker}")
        tables[ticker] = frame.sort_index().loc[start:end]
    sessions = tables[base].index
    if not len(sessions) or (end - sessions[-1]).days > 4:
        raise ValueError("Yahoo Finance history does not reach the configured end")

    opens, closes, distributions = {}, {}, {}
    for ticker, table in tables.items():
        if not table.index.equals(sessions):
            raise ValueError(f"Mismatched or missing daily sessions for {ticker}")
        for field in ("Open", "Close", "Dividends"):
            if field not in table.columns or not np.isfinite(table[field]).all():
                raise ValueError(f"Missing {field} observations for {ticker}")
        opens[ticker], closes[ticker] = table["Open"], table["Close"]
        gains = table["Capital Gains"] if "Capital Gains" in table.columns else 0.0
        distributions[ticker] = table["Dividends"] + gains
    market = MarketData(pd.DataFrame(opens), pd.DataFrame(closes), pd.DataFrame(distributions))
    if (market.opens <= 0).any().any() or (market.closes <= 0).any().any():
        raise ValueError("Opening and closing prices must be positive")
    if not np.isfinite(market.distributions).all().all() or (market.distributions < 0).any().any():
        raise ValueError("Invalid ETF cash distributions")
    return market


def copula_log_density(family, theta, u, v):
    if family == "gaussian":
        x, y = ndtri(u), ndtri(v)
        variance = 1.0 - theta**2
        return -0.5 * np.log(variance) + (
            2.0 * theta * x * y - theta**2 * (x**2 + y**2)
        ) / (2.0 * variance)

    log_u, log_v = np.log(u), np.log(v)
    if family == "clayton":
        log_sum = np.log(np.exp(-theta * log_u) + np.exp(-theta * log_v) - 1.0)
        return np.log1p(theta) - (1.0 + theta) * (log_u + log_v) - (
            2.0 + 1.0 / theta
        ) * log_sum

    log_x, log_y = np.log(-log_u), np.log(-log_v)
    log_sum = np.logaddexp(theta * log_x, theta * log_y)
    radius = np.exp(log_sum / theta)
    return (
        -radius - log_u - log_v
        + (theta - 1.0) * (log_x + log_y)
        + (2.0 / theta - 2.0) * log_sum
        + np.log1p((theta - 1.0) / radius)
    )


def fit_copula(spreads):
    n = len(spreads)
    u, v = (rankdata(spreads, axis=0) / (n + 1.0)).T
    best_family, best_theta, best_bic = "independent", 0.0, 0.0
    for family, bounds in (
        ("gaussian", (-0.98, 0.98)),
        ("clayton", (0.001, 16.0)),
        ("gumbel", (1.001, 16.0)),
    ):
        fit = minimize_scalar(
            lambda theta: -copula_log_density(family, theta, u, v).sum(),
            bounds=bounds,
            method="bounded",
        )
        bic = 2.0 * fit.fun + np.log(n)
        if fit.success and bic < best_bic:
            best_family, best_theta, best_bic = family, float(fit.x), bic
    return best_family, best_theta


def conditional_percentiles(family, theta, margins):
    """Return P(U <= u | V = v) and its counterpart in the other direction."""
    if family == "independent":
        return margins
    if family == "gaussian":
        z = ndtri(margins)
        return ndtr((z - theta * z[::-1]) / np.sqrt(1.0 - theta**2))

    log_u = np.log(margins)
    if family == "clayton":
        log_sum = np.log(np.exp(-theta * log_u).sum() - 1.0)
        return np.exp((-1.0 - 1.0 / theta) * log_sum - (theta + 1.0) * log_u[::-1])

    log_x = np.log(-log_u)
    log_sum = np.logaddexp.reduce(theta * log_x)
    return np.exp(
        -np.exp(log_sum / theta) + (1.0 / theta - 1.0) * log_sum
        + (theta - 1.0) * log_x[::-1] - log_u[::-1]
    )


@dataclass
class PairModel:
    betas: np.ndarray
    sorted_spreads: np.ndarray
    family: str
    theta: float

    def score(self, asset_returns, base_return):
        spreads = base_return - self.betas * asset_returns
        margins = []
        for observed, history in zip(spreads, self.sorted_spreads.T):
            left = np.searchsorted(history, observed, side="left")
            right = np.searchsorted(history, observed, side="right")
            margins.append((left + right + 1.0) / (2.0 * (len(history) + 1.0)))
        return conditional_percentiles(self.family, self.theta, np.array(margins))


def fit_pair(asset_levels, asset_returns, base_returns, cfg):
    _, p_value, _ = coint(
        asset_levels[:, 0], asset_levels[:, 1],
        trend="c", maxlag=cfg["cointegration_lags"], autolag=None,
    )
    if not np.isfinite(p_value) or p_value > cfg["cointegration_p"]:
        return None

    centered = asset_returns - asset_returns.mean(axis=0)
    variance = (centered**2).sum(axis=0)
    if (variance == 0.0).any():
        return None
    betas = centered.T @ (base_returns - base_returns.mean()) / variance
    if (betas <= 0.0).any():
        return None

    spreads = base_returns[:, None] - asset_returns * betas
    family, theta = fit_copula(spreads)
    return PairModel(betas, np.sort(spreads, axis=0), family, theta)


def rolling_scores(market, cfg, pairs):
    log_returns = np.log1p(market.total_returns())
    log_levels = log_returns.fillna(0.0).cumsum()
    sessions = market.closes.index
    first = sessions.searchsorted(pd.Timestamp(cfg["start"]))
    window_size = cfg["formation_sessions"]
    if first <= window_size or first == len(sessions):
        raise ValueError("Insufficient history before the evaluation start")
    base = log_returns[cfg["base"]].to_numpy()
    scores = {}
    for pair in pairs:
        levels = log_levels.loc[:, list(pair)].to_numpy()
        returns = log_returns.loc[:, list(pair)].to_numpy()
        percentiles = np.full((len(sessions) - first, 2), np.nan)
        model = None
        for day in range(first, len(sessions)):
            if (day - first) % cfg["refit_sessions"] == 0:
                past = slice(day - window_size, day)
                model = fit_pair(levels[past], returns[past], base[past], cfg)
            if model is not None:
                percentiles[day - first] = model.score(returns[day], base[day])
        scores[pair] = pd.DataFrame(percentiles, index=sessions[first:], columns=list(pair))
    return scores


def target_weights(scores, entry_tail, cfg):
    dates = next(iter(scores.values())).index
    weights = pd.DataFrame(0.0, index=dates, columns=[leg for pair in scores for leg in pair])
    sleeve_weight = 1.0 / len(scores)
    exit_percentile = cfg["exit_percentile"]
    for pair, pair_scores in scores.items():
        pair_weights = np.zeros((len(dates), 2))
        active_leg, entry_day = None, 0
        for day, percentiles in enumerate(pair_scores.to_numpy()):
            if not np.isfinite(percentiles).all():
                active_leg = None
            elif active_leg is not None:
                returned = (
                    percentiles[active_leg] <= exit_percentile
                    or percentiles[1 - active_leg] >= 1.0 - exit_percentile
                )
                if returned or day - entry_day >= cfg["max_hold_sessions"]:
                    active_leg = None
            else:
                weaker_leg = int(np.argmax(percentiles))
                if (percentiles[weaker_leg] > 1.0 - entry_tail
                        and percentiles[1 - weaker_leg] < entry_tail):
                    active_leg, entry_day = weaker_leg, day
            if active_leg is not None:
                pair_weights[day, active_leg] = sleeve_weight
        weights.loc[:, list(pair)] = pair_weights
    return weights


def rebalance_open(positions, cash, prices, weights, rate):
    current = positions * prices
    open_value = current.sum() + cash
    delta = weights * open_value - current
    delta[np.abs(delta) < 1e-12 * open_value] = 0.0

    sales = np.maximum(-delta, 0.0)
    cash += sales.sum() * (1.0 - rate)
    purchases = np.maximum(delta, 0.0)
    requested = purchases.sum()
    if requested > 0.0:
        spend = min(cash, requested * (1.0 + rate))
        purchases *= spend / ((1.0 + rate) * requested)
        cash -= spend

    positions = (current - sales + purchases) / prices
    turnover = (sales.sum() + purchases.sum()) / open_value
    trades = np.count_nonzero(sales) + np.count_nonzero(purchases)
    return positions, cash, turnover, trades


def simulate(market, open_targets, rate):
    dates, assets = open_targets.index, open_targets.columns
    opens = market.opens.loc[dates, assets].to_numpy()
    closes = market.closes.loc[dates, assets].to_numpy()
    distributions = market.distributions.loc[dates, assets].to_numpy()
    cash, prior_value = 1.0, 1.0
    positions = np.zeros(len(assets))
    last_target = np.zeros(len(assets))
    daily = []
    for day, target in enumerate(open_targets.to_numpy()):
        distribution = positions @ distributions[day]
        turnover, trades = 0.0, 0
        if not np.array_equal(target, last_target):
            positions, cash, turnover, trades = rebalance_open(
                positions, cash, opens[day], target, rate
            )
            last_target = target
        cash += distribution
        value = cash + positions @ closes[day]
        if cash < 0.0 or (positions < 0.0).any() or not np.isfinite(value) or value <= 0.0:
            raise RuntimeError(f"Invalid cash, positions or valuation on {dates[day].date()}")
        daily.append((value / prior_value - 1.0, turnover, trades))
        prior_value = value
    return pd.DataFrame(daily, index=dates, columns=["return", "turnover", "trades"])


def execute_strategy(market, close_targets, cfg, rate):
    open_targets = close_targets.shift(cfg["lag_sessions"], fill_value=0.0)
    return simulate(market, open_targets, rate)


def sharpe(returns):
    vol = returns.std()
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / vol) if vol > 0 else 0.0


def metrics(daily_results, risk_free):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("At least two daily observations are needed in each period")
    growth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std() * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - risk_free.loc[returns.index]),
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, cut):
    return {
        "is": metrics(daily_results.loc[daily_results.index < cut], risk_free),
        "oos": metrics(daily_results.loc[daily_results.index >= cut], risk_free),
        "full": metrics(daily_results, risk_free),
    }


def print_metrics(label, values):
    print(f"{label}: {json.dumps(values, allow_nan=False)}")


def main():
    cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    pairs = [tuple(pair) for pair in cfg["pairs"]]
    legs = [leg for pair in pairs for leg in pair]
    if not pairs or any(len(pair) != 2 for pair in pairs) or len(legs) != len(set(legs)):
        raise ValueError("Configure disjoint pairs of two tickers")
    if cfg["lag_sessions"] < 1:
        raise ValueError("Execution lag must be at least one session")
    data_start, start, cut, end = (
        pd.Timestamp(cfg[key]) for key in ("data_start", "start", "oos_start", "end")
    )
    if not data_start < start < cut <= end:
        raise ValueError("Inconsistent data, sample or split dates")
    rate = (cfg["cost_bps"] + cfg["slippage_bps"]) / 10_000.0
    multipliers = cfg["robustness"]["cost_multipliers"]
    if min(cfg["cost_bps"], cfg["slippage_bps"]) < 0.0 or any(
        not 0.0 <= rate * multiplier < 1.0 for multiplier in [1.0, *multipliers]
    ):
        raise ValueError("Invalid transaction cost")

    tickers = list(dict.fromkeys([*legs, cfg["base"], cfg["benchmark"], cfg["risk_free"]]))
    raw, stamp = fetch_raw(tickers, data_start, end)
    market = prepare_market(raw, cfg["base"], data_start, end)
    print(f"DATA_FETCHED_AT: {stamp}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    risk_free = market.total_returns()[cfg["risk_free"]]

    # The robustness loop receives an IS-only market and risk-free series.
    is_market = market.before(cut)
    is_risk_free = is_market.total_returns()[cfg["risk_free"]]
    is_scores = rolling_scores(is_market, cfg, pairs)
    is_targets = target_weights(is_scores, cfg["entry_tail"], cfg)
    is_default = execute_strategy(is_market, is_targets, cfg, rate)
    tried = 1
    print("ROBUSTNESS (IS ONLY)")
    print_metrics(f"IS default entry_tail={cfg['entry_tail']}", metrics(is_default, is_risk_free))
    for tail in dict.fromkeys(cfg["robustness"]["entry_tails"]):
        if tail == cfg["entry_tail"]:
            continue
        targets = target_weights(is_scores, tail, cfg)
        alternative = execute_strategy(is_market, targets, cfg, rate)
        print_metrics(f"IS entry_tail={tail}", metrics(alternative, is_risk_free))
        tried += 1
    for multiplier in dict.fromkeys(multipliers):
        if rate * multiplier == rate:
            continue
        alternative = execute_strategy(is_market, is_targets, cfg, rate * multiplier)
        print_metrics(f"IS cost_and_slippage_multiplier={multiplier}", metrics(alternative, is_risk_free))
        tried += 1

    scores = rolling_scores(market, cfg, pairs)
    close_targets = target_weights(scores, cfg["entry_tail"], cfg)
    daily_results = execute_strategy(market, close_targets, cfg, rate)
    pd.testing.assert_frame_equal(close_targets.loc[is_targets.index], is_targets, check_exact=True)
    pd.testing.assert_frame_equal(daily_results.loc[is_default.index], is_default, check_exact=True)
    print("LOOK_AHEAD_CHECK: IS targets and daily results equal their independently truncated runs")

    benchmark_open_targets = pd.DataFrame(1.0, index=close_targets.index, columns=[cfg["benchmark"]])
    benchmark = simulate(market, benchmark_open_targets, rate)
    official = period_metrics(daily_results, risk_free, cut)
    benchmark_metrics = period_metrics(benchmark, risk_free, cut)
    if official["full"]["n_trades"] == 0:
        raise RuntimeError("The official configuration generated no trades")
    for period in ("is", "oos", "full"):
        print_metrics(period.upper(), official[period])
        print_metrics(f"BENCHMARK {cfg['benchmark']} {period.upper()}", benchmark_metrics[period])

    result = {
        "strategy": cfg["strategy"],
        "data_range": {
            "start": str(daily_results.index[0].date()),
            "end": str(daily_results.index[-1].date()),
        },
        **official,
        "benchmark": benchmark_metrics["full"],
    }
    print(f"PARAM_COMBOS_TRIED: {tried}")
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

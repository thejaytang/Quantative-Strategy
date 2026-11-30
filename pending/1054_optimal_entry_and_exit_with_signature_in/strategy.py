"""Daily equity pairs with sequential signature stopping.

Paper: Boming Ning, Prakash Chakraborty, Kiseop Lee (2023, revised 2024),
Optimal Entry and Exit with Signature in Statistical Arbitrage.
https://arxiv.org/abs/2309.16008 (arXiv non-exclusive distribution license)
https://arxiv.org/html/2309.16008v4 (full text)
Data source: public Yahoo Finance daily prices and distributions via yfinance.
https://pypi.org/project/yfinance/ (Apache-2.0)

Implementation references, consulted for ideas:
https://github.com/lucapelizzari/Optimal_Stopping_with_signatures (no license declared)
https://github.com/iamvibhorsingh/path_signature_trading (MIT)
https://pypi.org/project/iisignature/ (MIT)
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
import yaml


SESSIONS_PER_YEAR = 252
BPS = 10_000
PRICE_ADJUSTMENT = (
    "Yahoo Adj Close total return for signals/BIL; Yahoo split-adjusted Open/Close "
    "for fills/marks with separate ex-date distributions"
)


# --- DATA FETCH (network) ---
def download_yahoo(symbols, start, end, cache_dir):
    import yfinance as yf
    from yfinance._http import new_session

    # yfinance also tries Yahoo's cookie and consent hosts. Keep the daily chart
    # retrieval on the Finance subdomains and disallow redirects off them.
    with new_session() as session, TemporaryDirectory(dir=cache_dir) as client_cache:
        send = session.request

        def finance_request(method, url, **kwargs):
            if not url.startswith(("https://query1.finance.yahoo.com/", "https://query2.finance.yahoo.com/")):
                raise OSError("Only Yahoo Finance hosts are permitted")
            kwargs["allow_redirects"] = False
            return send(method, url, **kwargs)

        session.request = finance_request
        yf.set_tz_cache_location(client_cache)
        return yf.download(
            tickers=list(symbols), start=start, end=end, interval="1d", actions=True,
            auto_adjust=False, repair=False, rounding=False, keepna=True, ignore_tz=True,
            group_by="column", progress=False, threads=False, timeout=10, session=session,
        )


def load_raw_bars(data, symbols):
    start, end = pd.Timestamp(data["start"]), pd.Timestamp(data["end"])
    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    cache_key = ",".join([start.date().isoformat(), end_exclusive, *symbols])
    cache_file = cache_dir / f"yahoo_daily_{sha256(cache_key.encode()).hexdigest()[:16]}.csv"
    if not cache_file.exists():
        raw = download_yahoo(symbols, start.date().isoformat(), end_exclusive, cache_dir)
        if raw is None or raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")
        for field in ("Open", "Close", "Adj Close"):
            if field not in raw or raw[field].reindex(columns=list(symbols)).isna().all().any():
                raise RuntimeError(f"Yahoo Finance returned an incomplete universe for {field}")
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, delete=False) as pending:
            pending.write(f"# fetched_at={fetched_at}\n".encode("utf-8"))
            pending.write(csv_bytes)
        Path(pending.name).replace(cache_file)

    stamp, csv_bytes = cache_file.read_bytes().split(b"\n", 1)
    prefix = b"# fetched_at="
    if not stamp.startswith(prefix):
        raise ValueError(f"Missing fetch timestamp in {cache_file}")
    fetched_at = stamp[len(prefix):].decode("utf-8")
    datetime.fromisoformat(fetched_at)
    raw = pd.read_csv(BytesIO(csv_bytes), header=[0, 1], index_col=0)
    return raw, fetched_at
# --- END DATA FETCH ---


@dataclass(frozen=True)
class DailyBars:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    adjusted: np.ndarray
    distributions: np.ndarray

    def before(self, date):
        stop = self.dates.searchsorted(date)
        return DailyBars(self.dates[:stop], self.opens[:stop], self.closes[:stop],
                         self.adjusted[:stop], self.distributions[:stop])


def prepare_bars(raw, data, symbols):
    dates = pd.DatetimeIndex(pd.to_datetime(raw.index, format="%Y-%m-%d"))
    start, end = (pd.Timestamp(data[key]) for key in ("start", "end"))
    if (dates.empty or not dates.is_monotonic_increasing or dates.has_duplicates
            or not start <= dates[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= dates[-1] <= end):
        raise ValueError("Yahoo Finance returned an incomplete or unordered date range")

    prices = []
    for field in ("Open", "Close", "Adj Close"):
        values = raw[field].reindex(columns=list(symbols)).to_numpy(dtype=float)
        invalid = np.argwhere(~np.isfinite(values) | (values <= 0))
        if invalid.size:
            day, column = invalid[0]
            raise ValueError(f"Missing or invalid {field} for {symbols[column]} on {dates[day].date()}")
        prices.append(values)

    distributions = raw["Dividends"].reindex(columns=list(symbols)).to_numpy(dtype=float)
    if "Capital Gains" in raw:
        distributions = distributions + raw["Capital Gains"].reindex(columns=list(symbols)).fillna(0).to_numpy()
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Invalid distribution data")
    return DailyBars(dates, *prices, distributions)


@dataclass(frozen=True)
class Spread:
    anchor: np.ndarray
    hedge: np.ndarray
    center: float
    scale: float

    def standardized(self, prices):
        return ((prices / self.anchor) @ self.hedge - self.center) / self.scale

    def share_ratio(self, adjusted_close, close):
        # Translate normalized signal units to the split-adjusted quote basis
        # using only the two prices observed at the signal close.
        return self.hedge * (adjusted_close / self.anchor) / close


@dataclass(frozen=True)
class Policy:
    spread: Spread
    entry: np.ndarray | None = None
    exit: np.ndarray | None = None


def fit_spread(prices):
    anchor = prices[-1]
    left, right = (prices / anchor).T
    right_centered = right - right.mean()
    ss_right = right_centered @ right_centered
    if ss_right <= 1e-12:
        return None
    beta = (right_centered @ (left - left.mean())) / ss_right
    if beta <= 0:
        return None
    hedge = np.array([1.0, -beta])
    spread = left - beta * right
    scale = spread.std(ddof=1)
    if scale <= 1e-8:
        return None
    return Spread(anchor, hedge, spread.mean(), scale)


def prefix_signatures(paths, horizon):
    """Level 0, 1 and 2 of piecewise-linear (elapsed time, spread) prefixes."""
    steps = paths.shape[1]
    time = np.broadcast_to(np.arange(steps) / horizon, paths.shape)
    points = np.stack((time, paths), axis=-1)
    # Prepend the origin so signatures retain the phase's initial spread level.
    previous = np.concatenate((np.zeros_like(points[:, :1]), points[:, :-1]), axis=1)
    increments = points - previous
    midpoint = previous + 0.5 * increments
    second_level = np.cumsum(midpoint[..., :, None] * increments[..., None, :], axis=1)
    return np.concatenate((np.ones((*paths.shape, 1)), points,
                           second_level.reshape(*paths.shape, 4)), axis=-1)


def simulate_spreads(z, model, lag, seed):
    old, new = z[:-1], z[1:]
    centered = old - old.mean()
    variance_sum = centered @ centered
    if variance_sum <= 1e-12:
        return None
    phi = (centered @ (new - new.mean())) / variance_sum
    if not 0 < phi < 1:
        return None
    intercept = new.mean() - phi * old.mean()
    innovation = (new - intercept - phi * old).std(ddof=1)
    if innovation <= 1e-8:
        return None

    rng = np.random.default_rng(seed)
    count, horizon = model["simulation_paths"], model["horizon_sessions"]
    paths = np.empty((count, horizon + lag + 1))
    paths[:, 0] = rng.choice(z, size=count)
    shocks = rng.standard_normal((horizon + lag, count))
    for step, shock in enumerate(shocks):
        paths[:, step + 1] = intercept + phi * paths[:, step] + innovation * shock
    return paths


def fit_stopping_rule(features, payoffs, model, direction):
    """Optimize the smoothed survival-weighted stopping payoff (paper Eq. 19)."""
    changes = np.diff(payoffs, axis=1)
    threshold, steepness = model["threshold"], model["sigmoid_steepness"]
    ridge = model["ridge"]

    def objective(coefficients):
        scores = np.einsum("ptf,f->pt", features, coefficients)
        survival = expit(steepness * (threshold - np.cumsum(scores ** 2, axis=1)))
        loss = -(survival * changes).sum(axis=1).mean() + ridge * (coefficients @ coefficients)
        cumulative_grad = steepness * survival * (1.0 - survival) * changes
        score_grad = 2.0 * scores * np.cumsum(cumulative_grad[:, ::-1], axis=1)[:, ::-1]
        gradient = np.einsum("pt,ptf->f", score_grad, features) / len(features)
        return loss, gradient + 2.0 * ridge * coefficients

    initial = np.zeros(features.shape[-1])
    initial[[0, 2]] = np.sqrt(threshold) * np.array([0.5, direction * 0.25])
    result = minimize(objective, initial, jac=True, method="L-BFGS-B",
                      options={"maxiter": 80, "ftol": 1e-8})
    if not np.isfinite(result.fun) or not np.isfinite(result.x).all():
        raise RuntimeError("Signature policy optimization produced a nonfinite result")
    return result.x


def fit_policy(prices, model, execution, seed, use_benchmark):
    spread = fit_spread(prices)
    if spread is None or use_benchmark:
        return Policy(spread) if spread is not None else None

    lag, horizon = execution["lag_sessions"], model["horizon_sessions"]
    paths = simulate_spreads(spread.standardized(prices), model, lag, seed)
    if paths is None:
        return None
    features = prefix_signatures(paths[:, :horizon], horizon)
    discount = np.exp(-model["discount_annual"] * np.arange(lag, lag + horizon + 1) / SESSIONS_PER_YEAR)
    fee = (execution["cost_bps"] + execution["slippage_bps"]) / BPS
    spread_fee = np.abs(spread.hedge).sum() * fee / spread.scale
    entry_payoffs = (-paths[:, lag:] - spread_fee) * discount
    entry_payoffs[:, -1] = 0.0  # Waiting to expiry permits staying flat.
    exit_payoffs = (paths[:, lag:] - spread_fee) * discount
    return Policy(spread, fit_stopping_rule(features, entry_payoffs, model, -1),
                  fit_stopping_rule(features, exit_payoffs, model, 1))


def walk_forward_policies(dates, prices, config, pair_number, use_benchmark):
    data, model, execution = (config[key] for key in ("data", "model", "execution"))
    first = dates.searchsorted(data["sample_start"])
    split = dates.searchsorted(data["oos_start"])
    window = model["fit_sessions"]
    if first < max(window, config["benchmark"]["lookback_sessions"]) or first >= split:
        raise ValueError("Insufficient prior sessions or empty IS period")

    refits = list(range(first, split, model["is_refit_sessions"]))
    if split < len(dates):
        refits.append(split)  # Fit through the final IS close and freeze for all OOS dates.
    return {
        day: fit_policy(prices[day-window:day], model, execution,
                        np.random.SeedSequence([model["seed"], pair_number, day]), use_benchmark)
        for day in refits
    }


@dataclass(frozen=True)
class FillInstruction:
    day: int
    policy: Policy
    ratio: np.ndarray | None  # None closes the two existing legs.


def simulate_pair(bars, columns, config, pair_number, use_benchmark):
    data, model, execution, benchmark = (config[key] for key in ("data", "model", "execution", "benchmark"))
    opens, closes, adjusted, distributions = (
        table[:, columns] for table in (bars.opens, bars.closes, bars.adjusted, bars.distributions)
    )
    policies = walk_forward_policies(bars.dates, adjusted, config, pair_number, use_benchmark)
    first = bars.dates.searchsorted(data["sample_start"])
    calendar_days = np.diff(bars.dates.to_numpy(dtype="datetime64[D]")).astype(int)
    horizon, lag = model["horizon_sessions"], execution["lag_sessions"]
    fee = (execution["cost_bps"] + execution["slippage_bps"]) / BPS
    borrow_per_day = execution["borrow_bps_annual"] / (BPS * 365)
    initial_value = 1 / len(data["pairs"])
    daily_results = np.zeros((len(bars.dates) - first, 4))
    cash, collateral = initial_value, 0.0
    positions = np.zeros(2)
    active_policy, latest_policy, pending = None, None, None
    phase_path, hazard = [], 0.0

    for day in range(first, len(bars.dates)):
        traded, leg_fills, exits = 0.0, 0, 0
        if active_policy is not None:
            cash += positions @ distributions[day]
            short_notional = -positions[1] * closes[day - 1, 1]
            cash -= short_notional * borrow_per_day * calendar_days[day - 1]
        if cash < 0:
            raise RuntimeError(f"Pair {pair_number + 1} depleted free cash on {bars.dates[day].date()}")
        if pending is not None and day == pending.day:
            if pending.ratio is None:
                gross_legs = opens[day] * positions
                traded = np.abs(gross_legs).sum()
                cash += collateral + gross_legs.sum() - fee * traded
                collateral = 0.0
                positions = np.zeros(2)
                active_policy = None
                exits = 1
            else:
                # Size against free cash and observed opening quotes only.
                gross_target = cash * execution["gross_fraction"]
                units = gross_target / np.abs(opens[day] * pending.ratio).sum()
                positions = units * pending.ratio
                gross_legs = opens[day] * positions
                traded = np.abs(gross_legs).sum()
                cash -= gross_legs[0] + fee * traded
                collateral = -gross_legs[1]
                active_policy = pending.policy
            leg_fills = 2
            pending = None
            phase_path, hazard = [], 0.0
        if cash < 0:
            raise RuntimeError(f"Pair {pair_number + 1} depleted free cash on {bars.dates[day].date()}")

        if day in policies:
            latest_policy = policies[day]
            if active_policy is None and pending is None:
                phase_path, hazard = [], 0.0
        in_position = active_policy is not None
        policy = active_policy if in_position else latest_policy
        if pending is None and policy is not None:
            z = policy.spread.standardized(adjusted[day])
            if use_benchmark:
                past = policy.spread.standardized(adjusted[day - benchmark["lookback_sessions"]:day])
                band = benchmark["band"] * past.std(ddof=1)
                delta = z - past.mean()
                stop = delta >= band if in_position else delta <= -band
            else:
                phase_path.append(z)
                expired = len(phase_path) > horizon
                if expired:
                    stop = in_position
                    phase_path, hazard = [], 0.0
                else:
                    features = prefix_signatures(np.asarray([phase_path]), horizon)[0, -1]
                    coefficients = policy.exit if in_position else policy.entry
                    hazard += (coefficients @ features) ** 2
                    stop = hazard >= model["threshold"]
            if stop:
                ratio = None if in_position else policy.spread.share_ratio(adjusted[day], closes[day])
                pending = FillInstruction(day + lag, policy, ratio)

        value = cash + collateral + closes[day] @ positions
        if not np.isfinite(value) or value <= 0:
            raise RuntimeError(f"Pair {pair_number + 1} lost its positive value on {bars.dates[day].date()}")
        daily_results[day - first] = (value, traded, leg_fills, exits)
    return daily_results


def backtest(bars, config, use_benchmark=False):
    pairs = config["data"]["pairs"]
    first = bars.dates.searchsorted(config["data"]["sample_start"])
    columns = ("value", "traded_notional", "leg_fills", "pair_exits")
    combined = np.zeros((len(bars.dates) - first, len(columns)))
    for number in range(len(pairs)):
        combined += simulate_pair(bars, slice(2 * number, 2 * number + 2), config, number, use_benchmark)
    daily_results = pd.DataFrame(combined, index=bars.dates[first:], columns=columns)
    previous_value = daily_results["value"].shift(fill_value=1.0)
    daily_results["return"] = daily_results["value"] / previous_value - 1
    daily_results["turnover"] = daily_results["traded_notional"] / previous_value
    daily_results["bil_return"] = bars.adjusted[first:, -1] / bars.adjusted[first-1:-1, -1] - 1
    return daily_results


def metrics(daily_results):
    returns = daily_results["return"].to_numpy()
    if returns.size < 2:
        raise ValueError("At least two sessions are required for each report period")
    excess = returns - daily_results["bil_return"].to_numpy()
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    vol, excess_vol = returns.std(ddof=1), excess.std(ddof=1)
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / vol * np.sqrt(SESSIONS_PER_YEAR)) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * np.sqrt(SESSIONS_PER_YEAR)) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["leg_fills"].sum()),
    }


def read_config():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    data, model, execution, benchmark, robustness = (
        config[key] for key in ("data", "model", "execution", "benchmark", "robustness")
    )
    dates = [pd.Timestamp(data[key]) for key in ("start", "sample_start", "oos_start", "end")]
    if sorted(set(dates)) != dates:
        raise ValueError("Expected start < sample_start < oos_start < end")
    pair_symbols = tuple(symbol for pair in data["pairs"] for symbol in pair)
    if not data["pairs"] or any(len(pair) != 2 for pair in data["pairs"]):
        raise ValueError("Use a nonempty list of two-leg stock pairs")
    symbols = (*pair_symbols, data["risk_free_ticker"])
    if len(symbols) != len(set(symbols)) or symbols[-1] != "BIL":
        raise ValueError("Each stock must occur once and the cash comparison must be BIL")
    positive_integers = (model["fit_sessions"], model["is_refit_sessions"], model["horizon_sessions"],
                         model["simulation_paths"], execution["lag_sessions"], benchmark["lookback_sessions"],
                         *robustness["horizons"])
    if any(type(value) is not int or value < 1 for value in positive_integers) or model["fit_sessions"] < 5:
        raise ValueError("Invalid session or simulation count")
    positive_values = (model["threshold"], model["sigmoid_steepness"], model["ridge"], benchmark["band"],
                       *robustness["thresholds"])
    if any(not 0 < value < np.inf for value in positive_values) or benchmark["lookback_sessions"] < 2:
        raise ValueError("Invalid threshold, regularization or benchmark lookback")
    for name in ("cost_bps", "slippage_bps", "borrow_bps_annual"):
        if not 0 <= execution[name] < np.inf:
            raise ValueError(f"Invalid {name}")
    fee = (execution["cost_bps"] + execution["slippage_bps"]) / BPS
    shock = robustness["friction_multiplier"]
    if not 1 < shock < np.inf or not 0 < execution["gross_fraction"] < 1 / (1 + fee * shock):
        raise ValueError("Gross allocation must leave room for the stressed execution cost")
    return config, symbols


def run_robustness(bars, config):
    print("ROBUSTNESS (IS only)")
    plan, model, execution = (config[key] for key in ("robustness", "model", "execution"))
    for name, values in (("horizon_sessions", plan["horizons"]), ("threshold", plan["thresholds"])):
        for value in values:
            scenario = {**config, "model": {**model, name: value}}
            result = metrics(backtest(bars, scenario))
            print(f"  {name}={value}: {json.dumps(result, allow_nan=False)}")
    multiplier = plan["friction_multiplier"]
    higher_costs = {**execution, "cost_bps": execution["cost_bps"] * multiplier,
                    "slippage_bps": execution["slippage_bps"] * multiplier}
    result = metrics(backtest(bars, {**config, "execution": higher_costs}))
    print(f"  commission and slippage x{multiplier:g}: {json.dumps(result, allow_nan=False)}")
    return len(plan["horizons"]) + len(plan["thresholds"]) + 1


def main():
    config, symbols = read_config()
    data = config["data"]
    raw, fetched_at = load_raw_bars(data, symbols)
    bars = prepare_bars(raw, data, symbols)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    split = pd.Timestamp(data["oos_start"])
    n_robustness = run_robustness(bars.before(split), config)
    official = backtest(bars, config)
    benchmark = backtest(bars, config, use_benchmark=True)
    is_results, oos_results = official[official.index < split], official[official.index >= split]
    is_exits, oos_exits = (int(period["pair_exits"].sum()) for period in (is_results, oos_results))
    if min(is_exits, oos_exits) == 0:
        raise RuntimeError("The default strategy must complete pair trades in both evaluation periods")

    results = {
        "strategy": config["strategy"],
        "data_range": {"start": str(official.index[0].date()), "end": str(official.index[-1].date()),
                       "oos_start": str(oos_results.index[0].date())},
        "is": metrics(is_results),
        "oos": metrics(oos_results),
        "full": metrics(official),
        "benchmark": metrics(benchmark),
    }
    print(f"IS completed pair round trips: {is_exits}; OOS: {oos_exits}")
    baseline = config["benchmark"]
    print(f"Benchmark: {baseline['lookback_sessions']}-session rolling spread bands, "
          f"{baseline['band']:g} standard deviations (full period)")
    for label in ("is", "oos", "full", "benchmark"):
        print(f"{label.upper()}: {json.dumps(results[label], allow_nan=False)}")
    print(f"PARAM_COMBOS_TRIED: {n_robustness + 2}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()
    signal.alarm(0)

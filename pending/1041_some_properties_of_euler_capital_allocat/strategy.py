"""1041. Rolling Euler expected-shortfall budgeting over a commitment period.

Paper: Lars Holden (2024), Some properties of Euler capital allocation (CC BY 4.0).
https://arxiv.org/abs/2405.00606
https://arxiv.org/pdf/2405.00606
https://creativecommons.org/licenses/by/4.0/

Research references, with independent implementation:
skfolio (BSD-3-Clause)
https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py
https://skfolio.org/user_guide/optimization.html
https://pypi.org/project/skfolio/
https://github.com/skfolio/skfolio/blob/main/LICENSE
Riskfolio-Lib (BSD-3-Clause)
https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py
https://pypi.org/project/riskfolio-lib/
https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt

Data source: https://finance.yahoo.com/ via yfinance (Apache-2.0).
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
"""

import json
import re
import signal
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import LinearConstraint, minimize


SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-adjusted open and close, "
    "explicit ex-date cash distributions for total returns"
)


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    confidence: float
    conditional: bool
    volatility_sessions: int
    volatility_median_sessions: int
    commitment_sessions: int
    transition_prior: float
    scenario_prior: float
    cost_bps: float
    slippage_bps: float

    def __post_init__(self):
        windows = (
            self.lookback_sessions, self.volatility_sessions,
            self.volatility_median_sessions, self.commitment_sessions,
        )
        if any(type(window) is not int or window < 2 for window in windows):
            raise ValueError("Model windows must be integers of at least two sessions")
        if not 0.0 < self.confidence < 1.0:
            raise ValueError("ES confidence must be between zero and one")
        if not (self.transition_prior > 0 and self.scenario_prior > 0
                and np.isfinite([self.transition_prior, self.scenario_prior]).all()):
            raise ValueError("State priors must be finite and positive")
        if not (self.cost_bps >= 0 and self.slippage_bps >= 0 and self.friction < 1):
            raise ValueError("Invalid cost or slippage")

    @property
    def friction(self):
        return (self.cost_bps + self.slippage_bps) / 10_000


# --- DATA FETCH (network) ---
def fetch_data(symbols, start, end):
    """Return the raw daily table and the UTC timestamp stored with it."""
    cache_dir = Path("data_cache")
    key = "-".join(sorted(symbols))
    path = cache_dir / f"yahoo_{key}_{start.date()}_{end.date()}.csv"
    prefix = "# fetched_at="
    if not path.exists():
        import yfinance as yf
        from curl_cffi.requests import Session

        deadline = monotonic() + 75

        class FinanceSession(Session):
            def request(self, method, url, **kwargs):
                allowed = (
                    "https://finance.yahoo.com/",
                    "https://query1.finance.yahoo.com/",
                    "https://query2.finance.yahoo.com/",
                )
                if not url.startswith(allowed):
                    raise PermissionError("Only Yahoo Finance hosts are permitted")
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError("Yahoo Finance fetch time limit exceeded")
                kwargs["timeout"] = min(kwargs.get("timeout") or 8, remaining, 8)
                kwargs["allow_redirects"] = False
                return super().request(method, url, **kwargs)

        cache_dir.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=cache_dir) as temp, FinanceSession(impersonate="chrome") as session:
            yf.set_tz_cache_location(temp)
            raw = yf.download(
                sorted(symbols), start=str(start.date()),
                end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=False, actions=True, repair=False,
                keepna=True, rounding=False, ignore_tz=True, threads=False,
                progress=False, timeout=8, multi_level_index=True, session=session,
            )
            required = pd.MultiIndex.from_product(
                [["Open", "Close", "Dividends", "Stock Splits"], sorted(symbols)]
            )
            if (raw is None or raw.empty or raw.index[0] != start or raw.index[-1] != end
                    or raw.reindex(columns=required).isna().any().any()):
                raise RuntimeError("Yahoo Finance returned incomplete daily data")
            fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
            # yfinance returns a table from Yahoo's JSON. Serialize it before any processing.
            staged = Path(temp) / "raw.csv"
            staged.write_bytes(f"{prefix}{fetched_at}\n".encode() + raw.to_csv().encode())
            staged.replace(path)

    with path.open(encoding="utf-8") as snapshot:
        header = snapshot.readline().strip()
        if not header.startswith(prefix):
            raise ValueError(f"Missing fetch time in {path}")
        fetched_at = header.removeprefix(prefix)
        if datetime.fromisoformat(fetched_at).utcoffset() is None:
            raise ValueError(f"Missing fetch timezone in {path}")
        raw = pd.read_csv(snapshot, header=[0, 1], index_col=0)
    raw.index = pd.to_datetime(raw.index, errors="raise")
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, symbols, start, end):
    dates = raw.index
    if (dates.empty or dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing
            or dates[0] != start or dates[-1] != end or raw.columns.has_duplicates):
        raise ValueError("Unexpected daily data index or sample endpoints")

    fields = {
        field: raw[field].reindex(columns=symbols)
        for field in ("Open", "Close", "Dividends", "Stock Splits")
    }
    for field, prices in fields.items():
        values = prices.to_numpy(dtype=float)
        if (not np.isfinite(values).all() or (values < 0).any()
                or (field in ("Open", "Close") and (values == 0).any())):
            raise ValueError(f"Missing or invalid {field} observations")
    distributions = fields["Dividends"]
    if "Capital Gains" in raw.columns.get_level_values(0):
        gains = raw["Capital Gains"].reindex(columns=symbols, fill_value=0.0)
        if not np.isfinite(gains.to_numpy()).all() or (gains < 0).any().any():
            raise ValueError("Missing or invalid capital gains observations")
        distributions = distributions + gains

    closes = fields["Close"]
    returns = (closes + distributions).div(closes.shift(1)) - 1.0
    return pd.concat({"open": fields["Open"], "close": closes,
                      "distribution": distributions, "return": returns}, axis=1)


def market_states(returns, model):
    volatility = returns.rolling(model.volatility_sessions).std()
    threshold = volatility.rolling(model.volatility_median_sessions).median()
    return (volatility > threshold).where(threshold.notna()).to_numpy(dtype=float)


def scenario_distribution(number_of_returns, states, model, lag):
    if not model.conditional:
        return np.full((1, number_of_returns), 1.0 / number_of_returns), np.ones(1)
    if len(states) != number_of_returns + 1 or not np.isfinite(states).all():
        raise ValueError("Insufficient prior-close states to estimate tail scenarios")

    prior_states = states[:-1].astype(int)
    next_states = states[1:].astype(int)
    counts = np.bincount(2 * prior_states + next_states, minlength=4).reshape(2, 2)
    transition = counts + model.transition_prior
    transition /= transition.sum(axis=1, keepdims=True)

    membership = np.arange(2)[:, None] == prior_states
    probabilities = (membership + model.scenario_prior / number_of_returns) / (
        membership.sum(axis=1, keepdims=True) + model.scenario_prior
    )
    future_state = np.linalg.matrix_power(transition, lag - 1)[next_states[-1]]
    expected_occupancy = np.zeros(2)
    for _ in range(model.commitment_sessions):
        expected_occupancy += future_state
        future_state = future_state @ transition
    return probabilities, expected_occupancy / model.commitment_sessions


def tail_gradient(exposures, losses, probabilities, occupancy, tail_mass):
    """Return a supporting vector of the mixture of conditional empirical ES."""
    order = np.argsort(-(losses @ exposures), kind="stable")
    ordered_mass = probabilities[:, order]
    mass_before = np.cumsum(ordered_mass, axis=1) - ordered_mass
    tail = np.minimum(ordered_mass, np.maximum(tail_mass - mass_before, 0.0))
    return (occupancy @ tail) @ losses[order] / tail_mass


def risk_budget_weights(returns, states, model, lag):
    losses = -100.0 * returns  # percentage points improve numerical conditioning
    asset_count = losses.shape[1]
    budgets = np.full(asset_count, 1.0 / asset_count)
    probabilities, occupancy = scenario_distribution(len(losses), states, model, lag)
    tail_mass = 1.0 - model.confidence

    def objective(point):
        return point[-1] - budgets @ np.log(point[:-1])

    def objective_gradient(point):
        return np.r_[-budgets / point[:-1], 1.0]

    exposures = budgets.copy()
    cuts = [tail_gradient(exposures, losses, probabilities, occupancy, tail_mass)]
    for _ in range(80):
        support = np.asarray(cuts)
        constraints = LinearConstraint(np.column_stack((-support, np.ones(len(cuts)))), 0, np.inf)
        result = minimize(
            objective, np.r_[exposures, np.max(support @ exposures)],
            jac=objective_gradient, bounds=[(1e-7, 100.0)] * asset_count + [(None, None)],
            constraints=constraints, method="SLSQP", options={"ftol": 1e-12, "maxiter": 150},
        )
        exposures = result.x[:-1]
        gradient = tail_gradient(exposures, losses, probabilities, occupancy, tail_mass)
        expected_shortfall = gradient @ exposures

        # A convex combination of cuts gives a global lower bound. Its Euler
        # contributions handle ties where more than one tail gradient is valid.
        multipliers = np.maximum(result.multipliers, 0)
        if multipliers.sum() > 0 and expected_shortfall > 0:
            marginal = (multipliers / multipliers.sum()) @ support
            if np.all(marginal > 0):
                lower_bound = budgets @ (1.0 + np.log(marginal / budgets))
                gap = objective(np.r_[exposures, expected_shortfall]) - lower_bound
                budget_error = np.max(np.abs(exposures * marginal / expected_shortfall - budgets))
                if -1e-10 <= gap <= 2e-7 and budget_error <= 2e-4:
                    return exposures / exposures.sum(), float(budget_error)
        cuts.append(gradient)

    raise RuntimeError(f"ES risk budget did not converge: {result.message}")


def rebalance(positions, cash, opens, weights, friction):
    current_values = positions * opens
    liquid_value = cash + current_values.sum()
    # Solve for the fully invested value after paying for both sides of the rebalance.
    low, high = 0.0, liquid_value
    for _ in range(50):
        target_value = (low + high) / 2
        cost = friction * np.abs(target_value * weights - current_values).sum()
        if target_value + cost <= liquid_value:
            low = target_value
        else:
            high = target_value

    desired = low * weights - current_values
    sold = np.maximum(-desired, 0.0)
    bought = np.maximum(desired, 0.0)
    cash += sold.sum() * (1.0 - friction)
    buy_cost = bought.sum() * (1.0 + friction)
    if buy_cost > cash:
        bought *= cash / buy_cost
    cash = max(0.0, cash - bought.sum() * (1.0 + friction))
    positions = (current_values - sold + bought) / opens
    turnover_value = sold + bought
    return positions, cash, turnover_value


def simulate(market, universe, regime_proxy, start, lag, distribution_delay, model, equal_weight=False):
    dates = market.index
    first = dates.searchsorted(start)
    if first < 1 or first >= len(dates):
        raise ValueError("The simulation needs both warm-up and evaluation dates")
    opens = market["open"][universe].to_numpy()
    closes = market["close"][universe].to_numpy()
    distributions = market["distribution"][universe].to_numpy()
    returns = market["return"][universe].to_numpy()
    states = market_states(market["return"][regime_proxy], model)
    months = dates.to_period("M")

    positions = np.zeros(len(universe))
    cash, receivables, prior_value = 1.0, 0.0, 1.0
    prior_distributions = np.zeros(len(dates) + distribution_delay)
    rows = []
    for day in range(first, len(dates)):
        cash += prior_distributions[day]
        receivables -= prior_distributions[day]
        carried_positions = positions
        turnover, n_trades, budget_error = 0.0, 0, 0.0
        if months[day] != months[day - 1]:
            if equal_weight:
                weights = np.full(len(universe), 1.0 / len(universe))
            else:
                stop = day - lag + 1
                left = stop - model.lookback_sessions
                if left < 1 or not np.isfinite(returns[left:stop]).all():
                    raise ValueError(f"Insufficient lagged prices for {dates[day].date()}")
                try:
                    weights, budget_error = risk_budget_weights(
                        returns[left:stop], states[left - 1:stop], model, lag,
                    )
                except (RuntimeError, ValueError) as error:
                    raise RuntimeError(f"Risk budget on {dates[day].date()}: {error}") from error

            opening_value = cash + receivables + positions @ opens[day]
            positions, cash, traded = rebalance(positions, cash, opens[day], weights, model.friction)
            turnover = traded.sum() / opening_value
            n_trades = np.count_nonzero(traded > 1e-10 * opening_value)

        # Only shares carried into the ex-date earn the distribution.
        new_distribution = carried_positions @ distributions[day]
        receivables += new_distribution
        prior_distributions[day + distribution_delay] += new_distribution
        closing_value = cash + receivables + positions @ closes[day]
        rows.append((closing_value / prior_value - 1.0, turnover, n_trades, budget_error))
        prior_value = closing_value

    return pd.DataFrame(rows, index=dates[first:], columns=["return", "turnover", "n_trades", "budget_error"])


def sharpe(returns):
    deviation = returns.std(ddof=1)
    return float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / deviation) if deviation > 0 else None


def metrics(daily_results, reference):
    returns = daily_results["return"]
    growth = np.r_[1.0, np.cumprod(1.0 + returns.to_numpy())]
    return {
        "cagr": float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": sharpe(returns),
        "sharpe_excess": sharpe(returns - reference.loc[returns.index]),
        "max_drawdown": float(np.min(growth / np.maximum.accumulate(growth) - 1.0)),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def by_period(daily_results, reference, is_end):
    in_sample = daily_results.index <= is_end
    return {
        "is": metrics(daily_results.loc[in_sample], reference),
        "oos": metrics(daily_results.loc[~in_sample], reference),
        "full": metrics(daily_results, reference),
    }


def main():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    universe = config["universe"]
    regime_proxy = config["regime_proxy"]
    risk_free_proxy = config["risk_free_proxy"]
    symbols = sorted(set(universe) | {regime_proxy, risk_free_proxy})
    if (len(set(universe)) != len(universe) or len(universe) < 2 or risk_free_proxy in universe
            or any(not re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols)):
        raise ValueError("Use distinct US ETF symbols and a separate risk-free proxy")

    data_start, start, is_end, end = (
        pd.Timestamp(config[name]) for name in ("data_start", "start", "is_end", "end")
    )
    lag = config["signal_lag_sessions"]
    distribution_delay = config["distribution_delay_sessions"]
    if (not data_start < start <= is_end < end or type(lag) is not int or lag < 1
            or type(distribution_delay) is not int or distribution_delay < 1):
        raise ValueError("Invalid date boundaries, signal lag or distribution delay")

    official = Model(**config["model"])
    variants = {name: replace(official, **changes) for name, changes in config["robustness"].items()}
    raw, fetched_at = fetch_data(symbols, data_start, end)
    market = prepare_market(raw, symbols, data_start, end)
    reference = market["return"][risk_free_proxy]
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)

    print("ROBUSTNESS (IS only)", flush=True)
    in_sample_market = market.loc[:is_end]
    in_sample_reference = reference.loc[:is_end]
    trials = 0
    for name, model in variants.items():
        in_sample = simulate(in_sample_market, universe, regime_proxy, start, lag, distribution_delay, model)
        print(f"  {name} {json.dumps(metrics(in_sample, in_sample_reference), allow_nan=False)}", flush=True)
        trials += 1

    daily_results = simulate(market, universe, regime_proxy, start, lag, distribution_delay, official)
    trials += 1
    performance = by_period(daily_results, reference, is_end)
    if min(performance["is"]["n_trades"], performance["oos"]["n_trades"]) == 0:
        raise RuntimeError("The official simulation must have trades in both periods")

    benchmark_results = simulate(
        market, universe, regime_proxy, start, lag, distribution_delay, official, equal_weight=True,
    )
    benchmark = {"name": "Same ETFs, monthly equal weight", **by_period(benchmark_results, reference, is_end)}
    for name, period in performance.items():
        print(f"{name.upper()}: {json.dumps(period, allow_nan=False)}")
    print(f"BENCHMARK: {json.dumps(benchmark, allow_nan=False)}")
    print(f"MAX_ES_BUDGET_ERROR: {daily_results['budget_error'].max():.8f}")
    print(f"PARAM_COMBOS_TRIED: {trials}")
    result = {
        "strategy": config["strategy"],
        "data_range": f"{daily_results.index[0].date()} to {daily_results.index[-1].date()}",
        **performance,
        "benchmark": benchmark,
    }
    print("RESULTS_JSON: " + json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    signal.alarm(14 * 60)
    main()

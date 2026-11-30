"""C304 research backtest for a Bayesian regime-detection overlay.

Paper: https://arxiv.org/abs/2610.20366
Research references (methods and public APIs, no copied source):
https://github.com/mehmetoaltekin/hmm-regime-detection (MIT, causal rolling fits)
https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_autoregression.html
https://pypi.org/project/hmmlearn/
"""

import sys

sys.dont_write_bytecode = True

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data_cache"
SESSIONS_PER_YEAR = 252
EQUITY, BILLS = 0, 1


@dataclass
class RegimeEstimate:
    transition: np.ndarray  # from-state rows, to-state columns
    means: np.ndarray
    deviations: np.ndarray
    stress_probability: float


def load_prices(symbols, start, end):
    CACHE_DIR.mkdir(exist_ok=True)
    cache_key = sha256(repr((symbols, start, end)).encode()).hexdigest()[:16]
    path = CACHE_DIR / f"yfinance_actions_{cache_key}.csv"
    if path.exists():
        with path.open() as cached:
            fetched_at = cached.readline().removeprefix("# fetched_at=").strip()
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True)
        return raw, fetched_at

    # Keep yfinance's temporary transport state separate from the price snapshot.
    with TemporaryDirectory(dir=CACHE_DIR) as temporary:
        yf.set_tz_cache_location(temporary)
        raw = yf.download(
            symbols, start=start, end=end, interval="1d", auto_adjust=False,
            actions=True, threads=False, progress=False, timeout=15,
        )
    if raw.empty or raw["Close"].reindex(columns=symbols).isna().all().any():
        raise RuntimeError("yfinance returned an incomplete symbol download")
    if raw.index[0] > pd.Timestamp(start) + pd.Timedelta(days=7) or (
        raw.index[-1] < pd.Timestamp(end) - pd.Timedelta(days=7)
    ):
        raise RuntimeError("yfinance returned an incomplete date range")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with NamedTemporaryFile(dir=CACHE_DIR, mode="w", delete=False) as temporary:
        temporary.write(f"# fetched_at={fetched_at}\n")
        raw.to_csv(temporary)
    Path(temporary.name).replace(path)
    return raw, fetched_at


def prepare_market(raw, config):
    universe = config["universe"]
    etfs = [universe["equity"], universe["bills"]]
    raw = raw.sort_index()
    raw.index = pd.DatetimeIndex(raw.index).tz_localize(None)
    if not raw.index.is_unique:
        raise ValueError("Duplicate daily timestamps in prices")
    raw_open = raw["Open"][etfs].dropna(how="all")
    raw_close = raw["Close"][etfs].dropna(how="all")
    if not raw_open.index.equals(raw_close.index):
        raise ValueError("Opening and closing dates differ for the ETF universe")
    for quotes in (raw_open, raw_close):
        if not np.isfinite(quotes).all().all() or (quotes <= 0).any().any():
            raise ValueError("Every ETF session needs positive opening and closing quotes")

    # Yahoo already puts the ETF bars and actions on a split-adjusted basis.
    # Reinvest each ex-date distribution at that open, in forward-adjusted units.
    distributions = raw["Dividends"].loc[raw_open.index, etfs].fillna(0.0)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions += raw["Capital Gains"].reindex_like(distributions).fillna(0.0)
    factors = (1.0 + distributions / raw_open).cumprod()
    opens, closes = raw_open * factors, raw_close * factors

    rates = raw["Close"][[universe["long_yield"], universe["short_yield"]]]
    paired_rates = rates.dropna().reindex(closes.index, method="ffill")
    curve = (paired_rates.iloc[:, 0] - paired_rates.iloc[:, 1]).shift(
        config["execution"]["yield_lag_sessions"]
    )
    features = pd.DataFrame({
        "equity_return": np.log(closes[etfs[EQUITY]]).diff() * 100.0,
        "yield_spread": curve,
    })
    return opens, closes, features


def fit_regime(window, settings):
    returns, spread = window.T
    scale = spread.std()
    if not np.isfinite(window).all() or scale < 1e-10:
        return None
    spread = (spread - spread.mean()) / scale
    average = returns.mean()
    slope = (spread @ returns) / len(returns)
    variance = max(1e-6, np.var(returns - slope * spread))
    model = MarkovRegression(
        returns, k_regimes=2, trend="c", exog=spread,
        switching_exog=False, switching_variance=True,
    )
    for calm_stay, stress_exit in ((0.97, 0.07), (0.90, 0.15)):
        initial = [calm_stay, stress_exit, average, average, slope, 0.4 * variance, 2 * variance]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", RuntimeWarning)
            try:
                fit = model.fit(
                    start_params=initial, em_iter=0, maxiter=settings["max_fit_iterations"],
                    cov_type="none", disp=False,
                )
            except (ValueError, FloatingPointError, np.linalg.LinAlgError):
                continue
        variances = fit.params[-2:]
        probabilities = np.asarray(fit.filtered_marginal_probabilities)
        if (
            not fit.mle_retvals["converged"]
            or not np.isfinite(fit.params).all()
            or variances.min() < 1e-6
            or not np.isfinite(probabilities).all()
            or probabilities.sum(axis=0).min() < settings["min_expected_state_sessions"]
        ):
            continue
        order = np.argsort(variances)
        return RegimeEstimate(
            transition=fit.regime_transition[:, :, 0].T[np.ix_(order, order)],
            means=fit.params[[2, 3]][order],
            deviations=np.sqrt(variances[order]),
            stress_probability=float(probabilities[-1, order[1]]),
        )
    return None


def rolling_estimates(features, signal_dates, model, lookback):
    estimates = {}
    values = features.to_numpy()
    for date, i in zip(signal_dates, features.index.get_indexer(signal_dates)):
        left = i + 1 - lookback
        if left < 0:
            raise ValueError(f"Insufficient warmup for {lookback} sessions at {date.date()}")
        estimates[date] = fit_regime(values[left:i + 1], model)
    return estimates


def belief_kernel(prior, regime, grid, nodes, weights):
    """Integrate tomorrow's filtered belief over the two Gaussian emissions."""
    # The shared spread coefficient shifts both emissions equally, so integrate residuals.
    observations = regime.means[:, None] + np.sqrt(2.0) * regime.deviations[:, None] * nodes
    standardized = (observations.ravel()[None, :] - regime.means[:, None]) / regime.deviations[:, None]
    log_likelihood = -0.5 * standardized**2 - np.log(regime.deviations[:, None])
    odds = logit(np.clip(prior, 1e-12, 1.0 - 1e-12))[:, None]
    updated = expit(odds + log_likelihood[1] - log_likelihood[0])
    mass = np.concatenate(((1.0 - prior[:, None]) * weights, prior[:, None] * weights), axis=1)

    coordinate = updated * (len(grid) - 1)
    lower = np.minimum(coordinate.astype(int), len(grid) - 2)
    upper_weight = coordinate - lower
    rows = np.arange(len(grid))[:, None]
    kernel = np.zeros((len(grid), len(grid)))
    np.add.at(kernel, (rows, lower), mass * (1.0 - upper_weight))
    np.add.at(kernel, (rows, lower + 1), mass * upper_weight)
    return kernel


def decision_costs(regime, decision, grid, nodes, weights):
    """Expected loss by current position (rows) and next position (columns)."""
    transition = regime.transition
    beliefs = np.column_stack((1.0 - grid, grid))
    prior = (beliefs @ transition)[:, 1]
    daily_kernel = belief_kernel(prior, regime, grid, nodes, weights)
    days = decision["sessions_per_week"]
    weekly_kernel = np.linalg.matrix_power(daily_kernel, days)

    forecast = beliefs.copy()
    stress_sum = np.zeros(len(grid))
    for _ in range(days):
        forecast = forecast @ transition
        stress_sum += forecast[:, 1]
    stress_fraction = stress_sum / days
    running_loss = np.column_stack((
        decision["delay_loss"] * stress_fraction,
        decision["false_alarm_loss"] * (1.0 - stress_fraction),
    ))
    switching = decision["switch_loss"] * (1.0 - np.eye(2))
    value = np.zeros_like(running_loss)
    for _ in range(decision["horizon_weeks"]):
        action_cost = (running_loss + weekly_kernel @ value)[:, None, :] + switching
        value = action_cost.min(axis=2)
    return np.array([
        np.interp(regime.stress_probability, grid, action_cost[:, current, target])
        for current in (EQUITY, BILLS) for target in (EQUITY, BILLS)
    ]).reshape(2, 2)


def make_decisions(estimates, decision):
    grid = np.linspace(0.0, 1.0, decision["belief_grid_points"])
    nodes, weights = np.polynomial.hermite.hermgauss(decision["quadrature_nodes"])
    weights /= np.sqrt(np.pi)
    return {
        date: decision_costs(regime, decision, grid, nodes, weights)
        for date, regime in estimates.items() if regime is not None
    }


def simulate(opens, closes, decisions, execution, initial_target):
    commission = execution["commission_bps"] / 10_000.0
    slippage = execution["slippage_bps"] / 10_000.0
    lag = execution["signal_lag_sessions"]
    pending = {0: initial_target}
    position, quantity, cash, previous_value = None, 0.0, 1.0, 1.0
    daily_results = []
    for i, (date, open_row, close_row) in enumerate(zip(opens.index, opens.to_numpy(), closes.to_numpy())):
        target = pending.pop(i, position)
        trade_count, turnover = 0, 0.0
        if target != position:
            sale = quantity * open_row[position] if position is not None else 0.0
            opening_value = cash + sale
            if position is not None:
                cash += sale * (1.0 - slippage) * (1.0 - commission)
                trade_count += 1
            buy_price = open_row[target] * (1.0 + slippage)
            quantity = cash / (buy_price * (1.0 + commission))
            turnover = (sale + quantity * open_row[target]) / opening_value
            cash = 0.0  # The buy quantity spends exactly the cash available after fees.
            trade_count += 1
            position = target

        close_value = cash + quantity * close_row[position]
        daily_results.append((close_value / previous_value - 1.0, turnover, trade_count))
        previous_value = close_value

        if date in decisions:
            loss = decisions[date][position]
            other = 1 - position
            pending[i + lag] = other if loss[other] < loss[position] else position
    return pd.DataFrame(daily_results, index=opens.index, columns=["return", "turnover", "n_trades"])


def compute_metrics(daily_results, risk_free):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.reindex(daily_results.index).to_numpy()
    wealth = np.r_[1.0, np.cumprod(1.0 + returns)]
    raw_std = returns.std(ddof=1)
    excess_std = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(raw_std * np.sqrt(SESSIONS_PER_YEAR)),
        "sharpe": float(returns.mean() / raw_std * np.sqrt(SESSIONS_PER_YEAR)) if raw_std > 0 else None,
        "sharpe_excess": (float(excess.mean() / excess_std * np.sqrt(SESSIONS_PER_YEAR))
                          if excess_std > 0 else None),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def print_row(label, result):
    specs = [".2%", ".2%", ".3f", ".3f", ".2%", ".2%", ".2f", "d"]
    rendered = [format(number, spec) if number is not None else "n/a"
                for number, spec in zip(result.values(), specs)]
    print(f"{label:28}" + "".join(f"  {cell:>12}" for cell in rendered), flush=True)


def main():
    with (ROOT / "config.yaml").open() as file:
        config = yaml.safe_load(file)
    universe, dates, execution = config["universe"], config["dates"], config["execution"]
    model, decision, robustness = config["model"], config["decision"], config["robustness"]
    if not (dates["download_start"] < dates["backtest_start"] < dates["in_sample_end"] < dates["backtest_end"]):
        raise ValueError("Download start, backtest start, split and end must be in order")
    if min(execution["signal_lag_sessions"], execution["yield_lag_sessions"]) < 1:
        raise ValueError("Signals and yield quotes each require at least one session of lag")
    multiplier = robustness["friction_multiplier"]
    frictions = [execution["commission_bps"], execution["slippage_bps"]]
    if not all(0 <= rate < 10_000 and 0 <= rate * multiplier < 10_000 for rate in frictions):
        raise ValueError("Execution frictions must be nonnegative and less than 100%")

    end_exclusive = (pd.Timestamp(dates["backtest_end"]) + pd.Timedelta(days=1)).date().isoformat()
    raw, fetched_at = load_prices(list(universe.values()), dates["download_start"], end_exclusive)
    opens, closes, features = prepare_market(raw, config)
    dates_slice = slice(dates["backtest_start"], dates["backtest_end"])
    opens, closes = opens.loc[dates_slice], closes.loc[dates_slice]
    split = pd.Timestamp(dates["in_sample_end"])
    is_sessions = opens.index[opens.index <= split]
    oos_sessions = opens.index[opens.index > split]
    if min(len(is_sessions), len(oos_sessions)) < 2:
        raise ValueError("Both reporting periods need at least two sessions")
    signal_weekday = execution["signal_weekday"]
    is_signals = is_sessions[is_sessions.day_of_week == signal_weekday]
    oos_signals = oos_sessions[oos_sessions.day_of_week == signal_weekday]
    risk_free = closes.iloc[:, BILLS].pct_change()
    risk_free.iloc[0] = closes.iloc[0, BILLS] / opens.iloc[0, BILLS] - 1.0

    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted bars; forward total-return adjustment at ex-date open", flush=True)
    print(config["strategy"])
    print(f"IS {is_sessions[0].date()} to {is_sessions[-1].date()} | "
          f"OOS {oos_sessions[0].date()} to {oos_sessions[-1].date()}")
    headers = ("CAGR", "Ann. vol", "Sharpe", "Sharpe BIL", "Max drawdown", "Total return", "Turnover", "Trade legs")
    header = f"{'Run / period':28}" + "".join(f"  {label:>12}" for label in headers)
    print("ROBUSTNESS | IS only | specifications fixed in config", flush=True)
    print(header)
    is_features = features.loc[:split]
    is_opens, is_closes = opens.loc[is_sessions], closes.loc[is_sessions]
    lookback = model["lookback_sessions"]
    is_estimates = rolling_estimates(is_features, is_signals, model, lookback)
    is_decisions = make_decisions(is_estimates, decision)
    base_is = simulate(is_opens, is_closes, is_decisions, execution, BILLS)
    print_row("Default / IS", compute_metrics(base_is, risk_free))
    trials = 1

    for alternative in robustness["lookback_sessions"]:
        estimates = rolling_estimates(is_features, is_signals, model, alternative)
        alternative_decisions = make_decisions(estimates, decision)
        daily = simulate(is_opens, is_closes, alternative_decisions, execution, BILLS)
        print_row(f"Lookback {alternative} / IS", compute_metrics(daily, risk_free))
        trials += 1
    for penalty in robustness["false_alarm_loss"]:
        alternative_decisions = make_decisions(is_estimates, {**decision, "false_alarm_loss": penalty})
        daily = simulate(is_opens, is_closes, alternative_decisions, execution, BILLS)
        print_row(f"False-alarm {penalty:g} / IS", compute_metrics(daily, risk_free))
        trials += 1
    higher_friction = {**execution, "commission_bps": execution["commission_bps"] * multiplier,
                       "slippage_bps": execution["slippage_bps"] * multiplier}
    daily = simulate(is_opens, is_closes, is_decisions, higher_friction, BILLS)
    print_row(f"{multiplier:g}x frictions / IS", compute_metrics(daily, risk_free))
    trials += 1

    oos_estimates = rolling_estimates(features, oos_signals, model, lookback)
    all_decisions = is_decisions | make_decisions(oos_estimates, decision)
    official = simulate(opens, closes, all_decisions, execution, BILLS)
    pd.testing.assert_frame_equal(base_is, official.loc[is_sessions])
    benchmark = simulate(opens, closes, {}, execution, EQUITY)
    periods = {"is": is_sessions, "oos": oos_sessions, "full": opens.index}
    results = {
        "strategy": config["strategy"],
        "data_range": f"{opens.index[0].date()} / {opens.index[-1].date()}",
        **{name: compute_metrics(official.loc[sessions], risk_free) for name, sessions in periods.items()},
        "benchmark": {
            "name": f"{universe['equity']} buy and hold",
            **{name: compute_metrics(benchmark.loc[sessions], risk_free) for name, sessions in periods.items()},
        },
    }
    print("OFFICIAL | default configuration | 已回测 | pending review / new")
    print(f"MODEL_FITS: IS {len(is_decisions)}/{len(is_signals)}, "
          f"OOS {len(all_decisions) - len(is_decisions)}/{len(oos_signals)}")
    print(header)
    for name in periods:
        print_row(f"Strategy / {name.upper()}", results[name])
        print_row(f"Benchmark / {name.upper()}", results["benchmark"][name])
    print(f"PARAM_COMBOS_TRIED: {trials}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()

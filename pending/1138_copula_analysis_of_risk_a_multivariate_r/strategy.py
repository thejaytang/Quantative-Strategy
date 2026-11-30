"""Weekly US sector allocation based on Student-t copula CoVaR.

Data source: Yahoo Finance (https://finance.yahoo.com/) via yfinance
(Apache-2.0, https://github.com/ranaroussi/yfinance).
Paper: Aryan Singh, Paul O Reilly, Daim Sharif, Patrick Haughey,
Eoghan McCarthy, Sathvika Thorali Suresh, Aakhil Anvar, Adarsh Sajeev Kumar,
Copula Analysis of Risk: A Multivariate Risk Analysis for VaR and CoVaR
using Copulas and DCC-GARCH (2025), https://arxiv.org/abs/2505.06950
and https://arxiv.org/html/2505.06950v1 (arXiv perpetual non-exclusive license).
Research references, with an independent implementation here:
- https://github.com/aryansingh920/copulas-in-time-series-financial-modelling (Apache-2.0)
- https://github.com/alexiosg/rmgarch (GPL-3)
- https://pypi.org/project/multiarch/ (MIT)
Yahoo field documentation: https://help.yahoo.com/kb/SLN28256.html.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, t as student_t
import yaml


SESSIONS_PER_YEAR = 252
TRADE_TOLERANCE = 1e-12
PRICE_ADJUSTMENT = "Yahoo split-adjusted Open/Close; explicit ex-date distributions"


@dataclass(frozen=True)
class Prices:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def before(self, date):
        earlier = self.closes.index < date
        return Prices(self.opens.loc[earlier], self.closes.loc[earlier],
                      self.distributions.loc[earlier])

    def total_returns(self):
        return (self.closes + self.distributions).div(self.closes.shift(1)) - 1


def symbols_in(config):
    return [*config["universe"], config["market"], config["risk_free_proxy"]]


def prepare_prices(raw, config):
    symbols = symbols_in(config)
    dates = config["dates"]
    start = pd.Timestamp(dates["data_start"])
    end = pd.Timestamp(dates["end_exclusive"])
    if (raw.empty or not isinstance(raw.index, pd.DatetimeIndex)
            or not raw.index.is_monotonic_increasing or not raw.index.is_unique):
        raise ValueError("Yahoo table needs unique, increasing session dates")
    if (not start <= raw.index[0] <= start + pd.Timedelta(days=7)
            or not end - pd.Timedelta(days=7) <= raw.index[-1] < end):
        raise ValueError("Yahoo table does not cover the configured date range")

    def required_field(field):
        data = raw.get(field, pd.DataFrame(index=raw.index)).reindex(columns=symbols)
        if not np.isfinite(data.to_numpy()).all():
            missing = data.columns[~np.isfinite(data).all(axis=0)].tolist()
            raise ValueError(f"Incomplete Yahoo {field} for {', '.join(missing)}")
        return data

    opens = required_field("Open")
    closes = required_field("Close")
    dividends = required_field("Dividends")
    splits = required_field("Stock Splits")
    capital_gains = raw.get("Capital Gains", pd.DataFrame(index=raw.index))
    distributions = dividends + capital_gains.reindex(columns=symbols).fillna(0)
    if (opens.le(0).any().any() or closes.le(0).any().any()
            or splits.lt(0).any().any() or distributions.lt(0).any().any()
            or not np.isfinite(distributions.to_numpy()).all()):
        raise ValueError("Invalid price or corporate action in Yahoo table")
    return Prices(opens, closes, distributions)


# --- DATA FETCH (network) ---
def fetch_market_data(config):
    symbols = sorted(symbols_in(config))
    start = str(config["dates"]["data_start"])
    end = str(config["dates"]["end_exclusive"])
    request_id = sha256(f"yahoo-daily-actions-v1|{start}|{end}|{','.join(symbols)}".encode())
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    path = cache_dir / f"yahoo_{start}_{end}_{request_id.hexdigest()[:12]}.csv"
    if path.is_file():
        with path.open("rb") as cached:
            prefix = b"# fetched_at="
            header = cached.readline().rstrip(b"\r\n")
            if not header.startswith(prefix):
                raise ValueError(f"Missing fetch timestamp in {path}")
            fetched_at = header[len(prefix):].decode("ascii")
            datetime.fromisoformat(fetched_at)
            raw = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=[0])
        return raw, fetched_at

    import yfinance as yf

    with TemporaryDirectory(prefix="yfinance_", dir=cache_dir) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        raw = yf.download(symbols, start=start, end=end, interval="1d", actions=True,
                          auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
                          threads=False, progress=False, timeout=10, multi_level_index=True)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if raw is None:
        raise RuntimeError("Yahoo Finance returned no table")
    prepare_prices(raw, config)
    csv_bytes = raw.to_csv(lineterminator="\n").encode("utf-8")
    with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
        temporary.write(f"# fetched_at={fetched_at}\n".encode("ascii"))
        temporary.write(csv_bytes)
        temporary_path = Path(temporary.name)
    temporary_path.replace(path)
    return raw, fetched_at
# --- END DATA FETCH ---


def first_sessions_of_week(index):
    # A session can be identified as the week's first using only dates seen so far.
    weeks = index.to_period("W-SUN")
    return index[~weeks.duplicated()]


def conditional_losses(history, next_volatility, tail_probability, degrees):
    """Estimate sector loss under point conditioning on SPY's tail and median ranks."""
    market = history[:, 0]
    sectors = history[:, 1:]
    rank_correlations = np.array([kendalltau(market, sector).statistic for sector in sectors.T])
    rho = np.sin(np.pi * rank_correlations / 2).clip(-0.999, 0.999)[:, None]
    market_scores = student_t.ppf([tail_probability, 0.5], df=degrees)

    # The t conditional distribution has one extra degree of freedom.
    scale = np.sqrt((degrees + market_scores**2) * (1 - rho**2) / (degrees + 1))
    conditional_scores = (rho * market_scores
                          + scale * student_t.ppf(tail_probability, df=degrees + 1))
    conditional_ranks = student_t.cdf(conditional_scores, df=degrees)

    ordered_residuals = np.sort(sectors, axis=0)
    rank_grid = np.arange(1, len(history) + 1) / (len(history) + 1)
    innovations = np.array([np.interp(ranks, rank_grid, residuals)
                            for ranks, residuals in zip(conditional_ranks, ordered_residuals.T)])
    if not np.isfinite(innovations).all():
        raise ValueError("Degenerate copula fit in rolling history")
    return -np.expm1(next_volatility[:, None] * innovations)


def strategy_targets(prices, config, model):
    sectors = config["universe"]
    log_returns = np.log1p(prices.total_returns().loc[:, [config["market"], *sectors]])
    next_volatility = np.sqrt(log_returns.pow(2).ewm(
        alpha=1 - model["ewma_decay"], adjust=False,
        min_periods=model["ewma_min_observations"],
    ).mean())
    residuals = log_returns.div(next_volatility.shift(1)).to_numpy()
    forecasts = next_volatility.loc[:, sectors].to_numpy()
    sessions = log_returns.index
    decisions = first_sessions_of_week(sessions)
    lookback = model["copula_lookback_sessions"]

    stressed_losses = []
    stress_changes = []
    ready_dates = []
    for day in sessions.get_indexer(decisions):
        first = day - lookback + 1
        if first < 0 or not np.isfinite(residuals[first:day + 1]).all():
            continue
        losses = conditional_losses(residuals[first:day + 1], forecasts[day],
                                    model["tail_probability"], model["copula_degrees_of_freedom"])
        stressed_losses.append(losses[:, 0])
        stress_changes.append(np.mean(losses[:, 0] - losses[:, 1]))
        ready_dates.append(sessions[day])

    stress = pd.Series(stress_changes, index=ready_dates, dtype=float)
    threshold = stress.shift(1).rolling(model["stress_history_weeks"]).quantile(
        model["stress_percentile"])
    inverse_loss = 1 / pd.DataFrame(stressed_losses, index=ready_dates, columns=sectors).clip(
        lower=model["loss_floor"])
    sector_weights = inverse_loss.div(inverse_loss.sum(axis=1), axis=0)
    exposure = pd.Series(np.where(stress > threshold, model["stressed_equity_weight"], 1.0),
                         index=stress.index).where(threshold.notna())
    targets = sector_weights.mul(exposure, axis=0)
    required_decisions = decisions[decisions >= pd.Timestamp(config["dates"]["evaluation_start"])]
    if targets.reindex(required_decisions).isna().any().any():
        raise ValueError("Insufficient prehistory for the configured evaluation start")
    return targets.reindex(sessions)


def benchmark_targets(index, sectors):
    targets = pd.DataFrame(np.nan, index=index, columns=sectors)
    targets.loc[first_sessions_of_week(index)] = 1 / len(sectors)
    return targets


def rebalance(positions, cash, opening_prices, weights, cost_rate, slippage_rate):
    opening_values = positions * opening_prices
    opening_total = float(opening_values.sum() + cash)
    friction_rate = cost_rate + slippage_rate
    # Solve for total asset value after friction so fully invested targets can be funded.
    lower, upper = 0.0, opening_total
    for _ in range(48):
        estimate = (lower + upper) / 2
        gross = np.abs(weights * estimate - opening_values).sum()
        if estimate + friction_rate * gross <= opening_total:
            lower = estimate
        else:
            upper = estimate

    delta = weights * lower - opening_values
    trades = np.abs(delta) > opening_total * TRADE_TOLERANCE
    delta = np.where(trades, delta, 0.0)
    sold = -delta[delta < 0].sum()
    bought = delta[delta > 0].sum()
    gross = sold + bought
    remaining_cash = cash + sold - bought - cost_rate * gross - slippage_rate * gross
    if remaining_cash < -opening_total * TRADE_TOLERANCE:
        raise RuntimeError("Rebalance exceeded available cash")
    next_positions = (opening_values + delta) / opening_prices
    return next_positions, max(0.0, remaining_cash), gross / opening_total, int(trades.sum())


def simulate(prices, targets, config, execution):
    start = pd.Timestamp(config["dates"]["evaluation_start"])
    evaluation = prices.closes.index >= start
    sectors = config["universe"]
    dates = prices.closes.index[evaluation]
    opens = prices.opens.loc[dates, sectors].to_numpy()
    closes = prices.closes.loc[dates, sectors].to_numpy()
    distributions = prices.distributions.loc[dates, sectors].to_numpy()
    fill_weights = targets.shift(execution["lag_sessions"]).loc[dates].to_numpy()
    cost_rate = execution["cost_bps"] / 10_000
    slippage_rate = execution["slippage_bps"] / 10_000

    positions = np.zeros(len(sectors))
    cash = 1.0
    previous_value = 1.0
    rows = []
    for open_prices, close_prices, distribution, weights in zip(opens, closes, distributions, fill_weights):
        # Only positions carried into the session collect its distributions.
        distributed_cash = float(positions @ distribution)
        turnover, trades = 0.0, 0
        if np.isfinite(weights).all():
            if np.any(weights < 0) or weights.sum() > 1 + TRADE_TOLERANCE:
                raise ValueError("Target weights must be long-only and unlevered")
            positions, cash, turnover, trades = rebalance(
                positions, cash, open_prices, weights, cost_rate, slippage_rate)
        cash += distributed_cash
        closing_value = float(positions @ close_prices + cash)
        rows.append((closing_value / previous_value - 1, turnover, trades))
        previous_value = closing_value

    return pd.DataFrame(rows, index=dates, columns=["return", "turnover", "trades"])


def period_metrics(daily_results, risk_free):
    if len(daily_results) < 2:
        raise ValueError("Metrics require at least two sessions per period")
    daily_returns = daily_results["return"]
    excess = daily_returns - risk_free.loc[daily_returns.index]
    curve = np.r_[1.0, (1 + daily_returns).cumprod().to_numpy()]
    scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = daily_returns.std()
    excess_volatility = excess.std()
    return {
        "cagr": float(curve[-1] ** (SESSIONS_PER_YEAR / len(daily_returns)) - 1),
        "ann_vol": float(volatility * scale),
        "sharpe": float(daily_returns.mean() / volatility * scale) if volatility else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * scale) if excess_volatility else None,
        "max_drawdown": float(np.min(curve / np.maximum.accumulate(curve) - 1)),
        "total_return": float(curve[-1] - 1),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["trades"].sum()),
    }


def all_periods(daily_results, risk_free, split):
    in_sample = daily_results.index < split
    return {
        "is": period_metrics(daily_results.loc[in_sample], risk_free),
        "oos": period_metrics(daily_results.loc[~in_sample], risk_free),
        "full": period_metrics(daily_results, risk_free),
    }


def robustness_checks(prices, config):
    model = config["model"]
    execution = config["execution"]
    cases = []
    for lookback in config["robustness"]["copula_lookbacks"]:
        alternate = {**model, "copula_lookback_sessions": lookback}
        cases.append((f"lookback_{lookback}", alternate, execution))
    multiplier = config["robustness"]["friction_multiplier"]
    higher_friction = {**execution, "cost_bps": execution["cost_bps"] * multiplier,
                       "slippage_bps": execution["slippage_bps"] * multiplier}
    cases.append((f"friction_{multiplier}x", model, higher_friction))

    print("ROBUSTNESS (IS only)")
    risk_free = prices.total_returns()[config["risk_free_proxy"]]
    for label, case_model, case_execution in cases:
        targets = strategy_targets(prices, config, case_model)
        daily_results = simulate(prices, targets, config, case_execution)
        print(f"  {label}: {json.dumps(period_metrics(daily_results, risk_free), allow_nan=False)}")
    return len(cases)


def check_config(config):
    dates = config["dates"]
    start, evaluation, split, end = (pd.Timestamp(dates[key]) for key in
                                     ("data_start", "evaluation_start", "oos_start", "end_exclusive"))
    if not start < evaluation < split < end:
        raise ValueError("Data, evaluation, split and end dates must be in chronological order")
    symbols = symbols_in(config)
    if (not config["universe"] or len(set(symbols)) != len(symbols)
            or not all(re.fullmatch(r"[A-Z]{1,5}", symbol) for symbol in symbols)):
        raise ValueError("Use distinct US-listed ETF symbols for the universe and proxies")
    execution = config["execution"]
    if not isinstance(execution["lag_sessions"], int) or execution["lag_sessions"] < 1:
        raise ValueError("Execution lag must be at least one trading session")
    charges = [execution["cost_bps"], execution["slippage_bps"]]
    multiplier = config["robustness"]["friction_multiplier"]
    if not (min(charges) >= 0 and 0 < sum(charges) * multiplier < 10_000 and multiplier > 1):
        raise ValueError("Execution and sensitivity costs must be within the supported range")
    model = config["model"]
    lookbacks = [model["copula_lookback_sessions"], *config["robustness"]["copula_lookbacks"]]
    if not (0 < model["ewma_decay"] < 1 and 0 < model["tail_probability"] < 0.5
            and 0 < model["stress_percentile"] < 1 and 0 <= model["stressed_equity_weight"] <= 1
            and model["copula_degrees_of_freedom"] > 2 and model["loss_floor"] > 0
            and model["ewma_min_observations"] > 0 and model["stress_history_weeks"] > 0
            and len(lookbacks) >= 3 and len(set(lookbacks)) == len(lookbacks)
            and all(isinstance(lookback, int) and lookback >= 30 for lookback in lookbacks)):
        raise ValueError("Invalid model or sensitivity parameters")


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    check_config(config)
    raw, fetched_at = fetch_market_data(config)
    prices = prepare_prices(raw, config)
    print(f"DATA_FETCHED_AT: {fetched_at}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")
    print(f"PRICE_DATA_RANGE: {prices.closes.index[0].date()} to {prices.closes.index[-1].date()}")
    split = pd.Timestamp(config["dates"]["oos_start"])
    alternatives = robustness_checks(prices.before(split), config)

    targets = strategy_targets(prices, config, config["model"])
    strategy_results = simulate(prices, targets, config, config["execution"])
    equal_weights = benchmark_targets(prices.closes.index, config["universe"])
    baseline_results = simulate(prices, equal_weights, config, config["execution"])
    risk_free = prices.total_returns()[config["risk_free_proxy"]]
    strategy_periods = all_periods(strategy_results, risk_free, split)
    baseline_periods = all_periods(baseline_results, risk_free, split)
    if min(strategy_periods["is"]["n_trades"], strategy_periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("The configured model produced no fills in at least one evaluation period")

    print("已回测 | pending review")
    for period in ("is", "oos", "full"):
        print(f"{period.upper()}: {json.dumps(strategy_periods[period], allow_nan=False)}")
        print(f"BENCHMARK (weekly equal weight) {period.upper()}: "
              f"{json.dumps(baseline_periods[period], allow_nan=False)}")
    print("LOOK_AHEAD_CHECK: weekly close signal, later open sizing and fills; session-date distributions; "
          "split-only quotes and same-date distribution returns; IS-only sensitivity and causal rolling fits")
    print(f"PARAM_COMBOS_TRIED: {1 + alternatives}")
    result = {
        "strategy": config["strategy"],
        "data_range": [strategy_results.index[0].date().isoformat(),
                       strategy_results.index[-1].date().isoformat()],
        **strategy_periods,
        "benchmark": baseline_periods["full"],
    }
    print(f"RESULTS_JSON: {json.dumps(result, allow_nan=False)}")


if __name__ == "__main__":
    main()

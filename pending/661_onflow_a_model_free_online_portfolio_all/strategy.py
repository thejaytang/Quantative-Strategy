"""C238 Onflow research backtest, equations (9)–(12) and Algorithm A1.

Paper: https://arxiv.org/abs/2312.05169
Original preprint: https://arxiv.org/abs/2312.05169v1
Author materials: https://turinici.com/reinforcement-learning-in-finance-online-portfolio-allocation-and-policy-gradient-approaches-nanmath-conference-nov-2023
Related implementations read for comparison, with independent code here:
https://github.com/Marigold/universal-portfolios (Feedback MIT)
https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/eg.py (Feedback MIT)
https://github.com/Marigold/universal-portfolios/blob/master/universal/algo.py (Feedback MIT)
https://pypi.org/project/universal-portfolios/ (same Python project)
https://github.com/OLPS/OLPS (Apache-2.0)
https://github.com/OLPS/OLPS/blob/master/Strategy/eg_run.m (Apache-2.0)
https://github.com/OLPS/OLPS/blob/master/Strategy/ucrp_run.m (Apache-2.0)
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep
from warnings import catch_warnings, simplefilter

import numpy as np
import pandas as pd
import yaml
import yfinance as yf
from scipy.integrate import ODEintWarning, odeint
from scipy.special import softmax


STRATEGY = "661_onflow_a_model_free_online_portfolio_all"
ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


def check_prices(prices, tickers, start, is_end, end, lag):
    if not prices.index.is_monotonic_increasing or not prices.index.is_unique:
        raise ValueError("Yahoo daily dates must be sorted and unique.")
    if not {start, is_end, end}.issubset(prices.index):
        raise ValueError("Yahoo data is missing a configured sample boundary.")
    if (prices.index < start).sum() < lag or prices.index[-1] != end:
        raise ValueError("Yahoo data is missing history or extends past the sample.")
    market_columns = [(field, ticker) for field in ("Open", "Close") for ticker in tickers]
    values = prices.loc[:, market_columns].to_numpy()
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Yahoo data has missing or invalid open/close observations.")
    distributions = prices["Distribution"].loc[:, tickers].to_numpy()
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError("Yahoo data has invalid per-share distributions.")


def load_prices(config):
    universe = config["universe"]
    if len(universe) < 2 or len(universe) != len(set(universe)):
        raise ValueError("Set at least two distinct ETF symbols in universe.")
    tickers = list(dict.fromkeys(universe + [config["risk_free"]]))
    history_start, start, is_end, end = (
        pd.Timestamp(config[key]) for key in ("history_start", "start", "is_end", "end")
    )
    if not history_start < start < is_end < end:
        raise ValueError("Expected history_start < start < is_end < end.")
    lag = config["lag_sessions"]
    if type(lag) is not int or lag < 1:
        raise ValueError("lag_sessions must be a positive integer.")

    cache_dir = ROOT / "data_cache"
    cache_dir.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(str((tickers, str(history_start), str(end))).encode())
    cache_file = cache_dir / f"yahoo_daily_actions_{cache_key.hexdigest()[:16]}.csv"
    if cache_file.exists():
        with cache_file.open(encoding="utf-8") as source:
            fetched_at = source.readline().strip()
            prices = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=[0])
        datetime.fromisoformat(fetched_at)
        check_prices(prices, tickers, start, is_end, end, lag)
        return prices, fetched_at

    end_exclusive = (end + pd.Timedelta(days=1)).date().isoformat()
    with TemporaryDirectory(dir=cache_dir, prefix=".yfinance-") as transport_cache:
        yf.set_tz_cache_location(transport_cache)
        for attempt in range(3):
            downloaded = yf.download(
                tickers, start=history_start.date().isoformat(), end=end_exclusive,
                interval="1d", auto_adjust=False, actions=True, keepna=True,
                ignore_tz=True, progress=False, timeout=15,
            )
            try:
                opening = downloaded["Open"].loc[:, tickers]
                closing = downloaded["Close"].loc[:, tickers]
                dividends = downloaded["Dividends"].loc[:, tickers]
                gains = downloaded.get("Capital Gains", pd.DataFrame(index=closing.index))
                distributions = dividends + gains.reindex(columns=tickers, fill_value=0.0)
                prices = pd.concat(
                    {"Open": opening, "Close": closing, "Distribution": distributions}, axis=1
                )
                check_prices(prices, tickers, start, is_end, end, lag)
            except (KeyError, TypeError, ValueError) as error:
                if attempt == 2:
                    raise RuntimeError("Could not obtain a complete Yahoo daily panel.") from error
                sleep(2 ** attempt)
            else:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=cache_dir, delete=False
        ) as destination:
            temp_path = Path(destination.name)
            destination.write(fetched_at + "\n")
            prices.to_csv(destination)
        temp_path.replace(cache_file)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
    return prices, fetched_at


def price_relatives(prices):
    opening, closing = prices["Open"], prices["Close"]
    # Yahoo's open/close and per-share distributions use the same split basis.
    # On the ex-date, only the prior positions receive the distribution at open.
    overnight = (opening + prices["Distribution"]) / closing.shift(1)
    intraday = closing / opening
    return overnight.iloc[1:], intraday.iloc[1:]


def flow_gradient(logits, _time, close_relative, drifted, fee_rate, smoothing):
    weights = softmax(logits)
    difference = weights - drifted
    penalty_gradient = difference / np.hypot(difference, smoothing)
    gradient = close_relative / (weights @ close_relative) - fee_rate * penalty_gradient
    # Multiplication by the softmax Jacobian, diag(weights) - outer(weights, weights).
    return weights * (gradient - weights @ gradient)


def fill_at_open(positions, cash, target, fee_rate, slippage_rate):
    opening_value = positions.sum() + cash
    # Find the largest funded target value. All quantities are open-price notionals.
    # Sells fund buys net of both proportional charges.
    low, high = 0.0, opening_value
    for _ in range(44):
        candidate = (low + high) / 2
        candidate_positions = candidate * target
        gross = np.abs(candidate_positions - positions).sum()
        needed = candidate_positions.sum() + gross * fee_rate + gross * slippage_rate
        if needed <= opening_value:
            low = candidate
        else:
            high = candidate
    new_positions = low * target
    crossed = np.abs(new_positions - positions)
    gross = crossed.sum()
    needed = new_positions.sum() + gross * fee_rate + gross * slippage_rate
    cash = opening_value - needed
    if cash < 0:
        raise ArithmeticError("Opening rebalance exceeded the available funds.")
    trades = int(np.count_nonzero(crossed > opening_value * 1e-10))
    return new_positions, cash, gross / opening_value, trades


def simulate(overnight, intraday, lag, tau, smoothing, cost_bps, slippage_bps):
    """Simulate Onflow, or the static-target benchmark when tau is None."""
    fee_rate, slippage_rate = cost_bps / 10_000, slippage_bps / 10_000
    if not (0 <= fee_rate and 0 <= slippage_rate and fee_rate + slippage_rate < 1):
        raise ValueError("Each cost must be nonnegative and their sum below 10,000 bps.")
    if tau is not None and not (0 < tau < np.inf and 0 < smoothing < np.inf):
        raise ValueError("Onflow tau and smoothing must be finite and positive.")

    asset_count = len(overnight.columns)
    logits = np.zeros(asset_count)
    positions = np.zeros(asset_count)
    cash = previous_value = 1.0
    # The fixed starting allocation can be committed before the first sample open.
    pending = {0: (-lag, softmax(logits))}
    days = []
    with catch_warnings():
        simplefilter("error", ODEintWarning)
        bars = zip(overnight.to_numpy(), intraday.to_numpy(), strict=True)
        for session, (overnight_relative, intraday_relative) in enumerate(bars):
            positions *= overnight_relative
            turnover, trades = 0.0, 0
            if session in pending:
                signal_session, target = pending.pop(session)
                if session - signal_session != lag:
                    raise ArithmeticError("Signal and opening fill are incorrectly aligned.")
                positions, cash, turnover, trades = fill_at_open(
                    positions, cash, target, fee_rate, slippage_rate
                )

            positions *= intraday_relative
            closing_value = positions.sum() + cash
            days.append((closing_value / previous_value - 1.0, turnover, trades))
            previous_value = closing_value

            if tau is not None:
                close_relative = overnight_relative * intraday_relative
                drifted = positions / positions.sum()
                logits = odeint(
                    flow_gradient, logits, [0.0, tau],
                    args=(close_relative, drifted, fee_rate + slippage_rate, smoothing),
                )[-1]
            pending[session + lag] = (session, softmax(logits))

    return pd.DataFrame(days, index=overnight.index, columns=["returns", "turnover", "n_trades"])


def metrics(daily_results, risk_free_returns):
    returns = daily_results["returns"]
    excess = returns - risk_free_returns.loc[returns.index]
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Each evaluation period needs at least two aligned daily returns.")
    wealth = np.r_[1.0, (1.0 + returns).cumprod().to_numpy()]
    ann_scale = np.sqrt(SESSIONS_PER_YEAR)
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    return {
        "cagr": float(wealth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1.0),
        "ann_vol": float(volatility * ann_scale),
        "sharpe": float(returns.mean() / volatility * ann_scale) if volatility > 0 else None,
        "sharpe_excess": (
            float(excess.mean() / excess_volatility * ann_scale) if excess_volatility > 0 else None
        ),
        "max_drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min()),
        "total_return": float(wealth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily_results["n_trades"].sum()),
    }


def main():
    with (ROOT / "config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    prices, fetched_at = load_prices(config)
    print(f"DATA_FETCHED_AT: {fetched_at}", flush=True)
    print("PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distribution reinvestment at open",
          flush=True)

    overnight, intraday = price_relatives(prices)
    start, is_end = pd.Timestamp(config["start"]), pd.Timestamp(config["is_end"])
    universe, risk_free = config["universe"], config["risk_free"]
    risk_free_returns = overnight[risk_free] * intraday[risk_free] - 1.0
    overnight, intraday = overnight.loc[start:, universe], intraday.loc[start:, universe]
    lag, smoothing = config["lag_sessions"], config["smoothing"]
    tau, cost, slippage = config["tau"], config["cost_bps"], config["slippage_bps"]
    default = (tau, cost, slippage)
    robustness = config["robustness"]
    variants = [(other_tau, cost, slippage) for other_tau in robustness["tau_values"]]
    variants.append((tau, robustness["stress_cost_bps"], robustness["stress_slippage_bps"]))
    variants = list(dict.fromkeys(variant for variant in variants if variant != default))

    print("ROBUSTNESS: in-sample observations only", flush=True)
    risk_free_is = risk_free_returns.loc[:is_end]
    for trial_tau, trial_cost, trial_slippage in variants:
        trial = simulate(
            overnight.loc[:is_end], intraday.loc[:is_end], lag, trial_tau, smoothing,
            trial_cost, trial_slippage,
        )
        print(f"  tau={trial_tau:g}, cost_bps={trial_cost:g}, slippage_bps={trial_slippage:g} "
              f"{json.dumps(metrics(trial, risk_free_is), allow_nan=False)}", flush=True)

    daily_results = simulate(overnight, intraday, lag, tau, smoothing, cost, slippage)
    benchmark_results = simulate(overnight, intraday, lag, None, smoothing, cost, slippage)
    in_sample = daily_results.index <= is_end
    results = {
        "strategy": STRATEGY,
        "data_range": [daily_results.index[0].date().isoformat(),
                       daily_results.index[-1].date().isoformat()],
        "is": metrics(daily_results.loc[in_sample], risk_free_returns),
        "oos": metrics(daily_results.loc[~in_sample], risk_free_returns),
        "full": metrics(daily_results, risk_free_returns),
        "benchmark": metrics(benchmark_results, risk_free_returns),
    }
    if min(results[name]["n_trades"] for name in ("is", "oos", "full")) <= 0:
        raise RuntimeError("Official backtest requires strategy fills in both periods.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(variants)}")
    for label, key in (("IS", "is"), ("OOS", "oos"), ("FULL", "full"),
                       ("BENCHMARK (equal-weight daily, full)", "benchmark")):
        print(f"{label}: {json.dumps(results[key], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

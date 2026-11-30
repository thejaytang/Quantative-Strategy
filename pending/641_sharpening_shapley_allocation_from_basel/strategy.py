"""C223 ETF research backtest using exact Shapley expected-shortfall attribution.

Paper: https://arxiv.org/abs/2511.12391
Research references (independent implementation):
Double Quant (GPL-3.0)
https://github.com/11D-Beyonder/double-quant/blob/main/src/double_quant/application/risk.py
https://github.com/11D-Beyonder/double-quant/blob/main/src/double_quant/common/metric.py
pyDVL (LGPL-3.0)
https://github.com/aai-institute/pyDVL/blob/v0.7.0/src/pydvl/value/shapley/naive.py
https://pypi.org/project/pyDVL/
"""

import hashlib
import json
from datetime import datetime, timezone
from math import comb
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data_cache"
PRICE_FIELDS = ["Open", "Close", "Dividends", "Capital Gains"]
SESSIONS_PER_YEAR = 252
PRICE_ADJUSTMENT = (
    "yfinance auto_adjust=False, split-adjusted Open/Close with explicit "
    "ex-date distributions and delayed cash release"
)


def read_prices(symbols, start, end):
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256(repr((symbols, str(start.date()), str(end.date()))).encode())
    path = CACHE / f"yfinance_ohlc_actions_{key.hexdigest()[:16]}.csv"
    columns = pd.MultiIndex.from_product([PRICE_FIELDS, symbols])

    if path.exists():
        with path.open(encoding="utf-8") as source:
            fetched_at = datetime.fromisoformat(source.readline().strip())
            prices = pd.read_csv(source, header=[0, 1], index_col=0)
    else:
        with TemporaryDirectory(prefix="yf_", dir=CACHE) as provider_cache:
            yf.set_tz_cache_location(provider_cache)
            downloaded = yf.download(
                symbols, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                interval="1d", auto_adjust=False, actions=True, ignore_tz=True,
                multi_level_index=True, threads=False, progress=False, timeout=12,
            )
        prices = downloaded.reindex(columns=columns)
        fetched_at = datetime.now(timezone.utc)

    prices.index = pd.DatetimeIndex(prices.index, name="Date")
    prices = prices.reindex(columns=columns).sort_index()
    if (prices.empty or not prices.index.is_unique or prices.index[0] < start
            or prices.index[-1] > end or prices.index[0] > start + pd.Timedelta(days=7)
            or prices.index[-1] < end - pd.Timedelta(days=7)):
        raise RuntimeError("Yahoo data are empty or do not cover the configured dates.")
    if not np.isfinite(prices.to_numpy()).all():
        missing = [f"{field}/{symbol}" for field, symbol in prices if prices[(field, symbol)].isna().any()]
        raise RuntimeError(f"Incomplete Yahoo data: {', '.join(missing)}")
    if (prices[["Open", "Close"]] <= 0).any().any() or (prices[PRICE_FIELDS[2:]] < 0).any().any():
        raise RuntimeError("Yahoo data contain a nonpositive price or negative distribution.")

    if not path.exists():
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(fetched_at.isoformat() + "\n")
                prices.to_csv(output)
                output.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
    return prices, fetched_at


def make_coalition_game(n_assets):
    bits = 1 << np.arange(n_assets)
    masks = np.arange(1 << n_assets)
    membership = (masks[:, None] & bits) != 0
    weights = np.zeros((len(masks), n_assets))
    sizes = membership.sum(axis=1)
    multipliers = np.array([1.0 / (n_assets * comb(n_assets - 1, size)) for size in range(n_assets)])
    for asset, bit in enumerate(bits):
        without = masks[~membership[:, asset]]
        weights[without, asset] = -multipliers[sizes[without]]
        weights[without | bit, asset] = multipliers[sizes[without]]
    return membership.astype(float) / n_assets, weights


def expected_shortfall(losses, confidence):
    """Empirical upper tail with fractional weight on the boundary observation."""
    tail_mass = losses.shape[-1] * (1.0 - confidence)
    tail_count = int(np.ceil(tail_mass))
    start = losses.shape[-1] - tail_count
    tail = np.partition(losses, start, axis=-1)[..., start:]
    return (tail[..., 1:].sum(axis=-1) + (tail_mass - tail_count + 1) * tail[..., 0]) / tail_mass


def capped_weights(scores, cap):
    weights = np.zeros_like(scores)
    active = np.ones(scores.size, dtype=bool)
    while active.any():
        proportional = (1.0 - weights.sum()) * scores[active] / scores[active].sum()
        over_cap = proportional > cap
        if not over_cap.any():
            weights[active] = proportional
            break
        capped = np.flatnonzero(active)[over_cap]
        weights[capped] = cap
        active[capped] = False
    return weights


def rebalance_targets(returns, start, cfg, game, method):
    daily_returns = returns.to_numpy()
    n_assets = returns.shape[1]
    coefficients, shapley_kernel = game
    lag = cfg["lag_sessions"]
    lookback = cfg["lookback_sessions"]
    dates = returns.index
    targets = {}
    signal_rows = np.flatnonzero(dates[1:].month != dates[:-1].month)
    for signal in signal_rows:
        fill = signal + lag
        if fill >= len(returns) or dates[fill] < start:
            continue
        if signal < lookback:
            raise ValueError("Insufficient history before the first signal.")
        window = daily_returns[signal + 1 - lookback:signal + 1].T
        if method == "equal_weight":
            targets[fill] = np.full(n_assets, 1.0 / n_assets)
            continue
        if method == "standalone_es":
            contributions = expected_shortfall(-window / n_assets, cfg["es_confidence"])
        else:
            losses = -np.einsum("sa,at->st", coefficients, window, optimize=False)
            risk = expected_shortfall(losses, cfg["es_confidence"])
            contributions = np.einsum("s,sa->a", risk, shapley_kernel)
            if not np.isclose(contributions.sum(), risk[-1], rtol=1e-10, atol=1e-12):
                raise ArithmeticError("Shapley contributions do not sum to the full-coalition ES.")
        magnitude = np.abs(contributions)
        floor = max(cfg["risk_floor_fraction"] * float(magnitude.mean()), np.finfo(float).eps)
        targets[fill] = capped_weights(1.0 / np.maximum(magnitude, floor), cfg["max_weight"])
    return targets


def fill_at_open(open_positions, cash, target, cost_rate):
    """Solve for invested value after charging both sides of the opening rebalance."""
    liquid_value = cash + open_positions.sum()
    low, high = 0.0, liquid_value
    for _ in range(52):
        value = (low + high) / 2.0
        traded = np.abs(value * target - open_positions).sum()
        if value + cost_rate * traded > liquid_value:
            high = value
        else:
            low = value
    positions = low * target
    changes = np.abs(positions - open_positions)
    residual = liquid_value - positions.sum() - changes.sum() * cost_rate
    if residual < -1e-12 * liquid_value:
        raise ArithmeticError("Opening trades overspent available cash.")
    return positions, max(0.0, residual), changes


def simulate(opens, closes, distributions, targets, start, cfg):
    dates = closes.index
    begin = int(dates.searchsorted(start))
    if not 0 < begin < len(dates):
        raise ValueError("The strategy needs a previous close and a nonempty evaluation period.")
    open_price = opens.to_numpy()
    close_price = closes.to_numpy()
    distribution = distributions.to_numpy()
    cost_rate = (cfg["cost_bps"] + cfg["slippage_bps"]) / 10_000.0
    cash_lag = cfg["distribution_cash_lag_sessions"]
    cash_due = np.zeros(len(dates) + cash_lag)
    positions = np.zeros(closes.shape[1])
    cash, receivable, previous_value = 1.0, 0.0, 1.0
    rows = []

    for row in range(begin, len(dates)):
        cash += cash_due[row]
        receivable = max(0.0, receivable - cash_due[row])
        overnight_units = positions / close_price[row - 1]
        positions = overnight_units * open_price[row]
        turnover, trades = 0.0, 0

        if row in targets:
            opening_value = positions.sum() + cash + receivable
            positions, cash, changes = fill_at_open(positions, cash, targets[row], cost_rate)
            turnover = changes.sum() / opening_value
            trades = int(np.count_nonzero(changes > 1e-12 * opening_value))

        # Current close and current distributions are first used after opening fills.
        positions *= close_price[row] / open_price[row]
        due = float(overnight_units @ distribution[row])
        cash_due[row + cash_lag] += due
        receivable += due
        value = positions.sum() + cash + receivable
        rows.append((value / previous_value - 1.0, turnover, trades, cash))
        previous_value = value

    return pd.DataFrame(rows, index=dates[begin:], columns=["return", "turnover", "trades", "cash"])


def metrics(daily_results, cash_proxy):
    returns = daily_results["return"]
    if len(returns) < 2:
        raise ValueError("Each evaluation period needs at least two sessions.")
    excess = returns - cash_proxy.loc[returns.index]
    growth = np.r_[1.0, (1.0 + returns.to_numpy()).cumprod()]
    vol = float(returns.std(ddof=1))
    excess_vol = float(excess.std(ddof=1))
    scaling = SESSIONS_PER_YEAR ** 0.5
    years = len(returns) / SESSIONS_PER_YEAR
    return {
        "cagr": float(growth[-1] ** (1.0 / years) - 1.0),
        "ann_vol": vol * scaling,
        "sharpe": float(returns.mean() / vol * scaling) if vol > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_vol * scaling) if excess_vol > 0 else None,
        "max_drawdown": float((growth / np.maximum.accumulate(growth) - 1.0).min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum() / years),
        "n_trades": int(daily_results["trades"].sum()),
    }


def run_backtest(prices, start, end, cfg, game, method):
    sample = prices.loc[:end]
    universe = cfg["universe"]
    closes = sample["Close"][universe]
    opens = sample["Open"][universe]
    distributions = (sample["Dividends"] + sample["Capital Gains"])[universe]
    returns = (closes + distributions).div(closes.shift()) - 1.0
    targets = rebalance_targets(returns, start, cfg, game, method)
    return simulate(opens, closes, distributions, targets, start, cfg)


def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    data_start, start, split, end = (pd.Timestamp(cfg[field]) for field in ("data_start", "start", "is_end", "end"))
    symbols = [*cfg["universe"], cfg["risk_free"]]
    n_assets = len(cfg["universe"])
    variants = cfg["robustness"]
    if not data_start < start <= split < end:
        raise ValueError("Expected data_start < start <= is_end < end.")
    if len(set(symbols)) != len(symbols) or not 2 <= n_assets <= 10:
        raise ValueError("Use 2 to 10 unique ETFs and a distinct cash proxy.")
    if cfg["rebalance"] != "monthly" or any(
        type(cfg[key]) is not int or cfg[key] < 1
        for key in ("lag_sessions", "lookback_sessions", "distribution_cash_lag_sessions")
    ):
        raise ValueError("Use monthly rebalancing and positive whole-session settings.")
    if not 1.0 / n_assets <= cfg["max_weight"] <= 1 or not 0 < cfg["risk_floor_fraction"] <= 1:
        raise ValueError("Invalid weight cap or risk floor.")
    if not all(0 < value < 1 for value in [cfg["es_confidence"], *variants["es_confidence"]]):
        raise ValueError("ES confidence must lie strictly between zero and one.")
    if any(type(value) is not int or value < 1 for value in variants["lookback_sessions"]):
        raise ValueError("Alternative lookbacks must be positive whole sessions.")
    if not 0 <= cfg["cost_bps"] + variants["higher_slippage_bps"] < 10_000 or not (
        cfg["cost_bps"] >= 0 and 0 <= cfg["slippage_bps"] < variants["higher_slippage_bps"]
    ):
        raise ValueError("Use nonnegative friction and a larger alternative slippage below 100% total cost.")

    prices, fetched_at = read_prices(symbols, data_start, end)
    proxy = cfg["risk_free"]
    proxy_close = prices["Close"][proxy]
    proxy_payout = prices["Dividends"][proxy] + prices["Capital Gains"][proxy]
    cash_proxy = (proxy_close + proxy_payout) / proxy_close.shift() - 1.0
    game = make_coalition_game(n_assets)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}")
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}")

    trials = [(f"lookback_{value}", {"lookback_sessions": value}, "shapley")
              for value in variants["lookback_sessions"]]
    trials += [(f"es_confidence_{value:g}", {"es_confidence": value}, "shapley")
               for value in variants["es_confidence"]]
    trials += [("higher_slippage", {"slippage_bps": variants["higher_slippage_bps"]}, "shapley"),
               ("inverse_standalone_es", {}, "standalone_es")]
    print("ROBUSTNESS (IS only, one change per trial)")
    for label, changes, method in trials:
        trial = run_backtest(prices, start, split, cfg | changes, game, method)
        print(f"{label}: {json.dumps(metrics(trial, cash_proxy.loc[:split]), allow_nan=False)}")

    official = run_backtest(prices, start, end, cfg, game, "shapley")
    benchmark = run_backtest(prices, start, end, cfg, game, "equal_weight")
    results = {
        "strategy": cfg["strategy"],
        "data_range": [str(official.index[0].date()), str(official.index[-1].date())],
        "is": metrics(official.loc[:split], cash_proxy),
        "oos": metrics(official.loc[official.index > split], cash_proxy),
        "full": metrics(official, cash_proxy),
        "benchmark": metrics(benchmark, cash_proxy),
    }
    if min(results["is"]["n_trades"], results["oos"]["n_trades"]) <= 0:
        raise RuntimeError("The official strategy needs fills in both periods.")
    print(f"PARAM_COMBOS_TRIED: {1 + len(trials)}")
    print("BENCHMARK: Monthly equal-weight ETF portfolio with the same opening fills and costs")
    for period in ("is", "oos", "full", "benchmark"):
        print(f"{period.upper()} {json.dumps(results[period], allow_nan=False)}")
    print("RESULTS_JSON: " + json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()

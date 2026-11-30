"""Progressive recurrent neuroevolution for long-only ETF research.

Paper: Li-Chun Huang (2024), NEAT Algorithm-based Stock Trading Strategy with
Multiple Technical Indicators Resonance, https://arxiv.org/abs/2501.14736 (CC BY 4.0).
Full text: https://arxiv.org/html/2501.14736v1 (CC BY 4.0).
Author's replication package: https://github.com/libao3128/neat_trader (MIT).
NEAT-Python: https://github.com/CodeReclaimers/neat-python (BSD-3-Clause),
https://pypi.org/project/neat-python/ (BSD-3-Clause), and its tutorial
https://neat-python.readthedocs.io/en/latest/xor_example.html (BSD-3-Clause project).
Related projects: https://github.com/Kacper-Pietkun/Stock-Trading-With-Neat-Algorithm
(no license found), https://github.com/daniloaleixo/NeuroEvolutionMarketTrader
(no license found), and https://github.com/sach98/stock-index-signal-backtesting (MIT).
These references informed the design. The strategy uses original code.
Data source: Yahoo Finance (yfinance), daily ETF prices, volume and distributions.
Data provider terms: https://help.yahoo.com/kb/SLN2310.html.
"""

import hashlib
import io
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from numba import njit


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def fetch_raw_table(symbols, start, end):
    """Return the original yfinance table, preserving its CSV representation."""
    cache_dir = Path("data_cache")
    cache_dir.mkdir(exist_ok=True)
    key = json.dumps(["yahoo-daily-actions-v1", symbols, start, end])
    snapshot = cache_dir / f"yahoo_{hashlib.sha256(key.encode()).hexdigest()[:16]}.csv"
    if not snapshot.is_file():
        import yfinance as yf
        from curl_cffi.requests import Session

        class YahooFinanceSession(Session):
            def request(self, method, url, *args, **kwargs):
                if not url.startswith(("https://finance.yahoo.com/",
                                       "https://query1.finance.yahoo.com/",
                                       "https://query2.finance.yahoo.com/")):
                    raise ConnectionError("Only Yahoo Finance endpoints are permitted")
                kwargs["allow_redirects"] = False
                return super().request(method, url, *args, **kwargs)

        with TemporaryDirectory(dir=cache_dir) as vendor_cache:
            yf.set_tz_cache_location(vendor_cache)
            yf.config.network.retries = 0
            with YahooFinanceSession(impersonate="chrome") as session:
                raw = yf.download(
                    symbols, start=start, end=end, interval="1d", actions=True,
                    auto_adjust=False, repair=False, keepna=True, ignore_tz=True,
                    group_by="column", multi_level_index=True,
                    threads=len(symbols), progress=False, timeout=10, session=session,
                )
        if raw.empty:
            raise RuntimeError("Yahoo Finance returned no daily bars")
        for field in ("Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"):
            if field not in raw or raw[field].reindex(columns=symbols).isna().any().any():
                raise RuntimeError(f"Yahoo Finance returned incomplete {field} data")
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = raw.to_csv(lineterminator="\n").encode("utf-8")
        with NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temporary:
            temporary.write(f"# fetched_at={stamp}\n".encode("ascii"))
            temporary.write(payload)
        Path(temporary.name).replace(snapshot)

    header, payload = snapshot.read_bytes().split(b"\n", maxsplit=1)
    if not header.startswith(b"# fetched_at="):
        raise ValueError(f"Missing fetch timestamp in {snapshot}")
    stamp = header.decode("ascii").split("=", 1)[1]
    datetime.fromisoformat(stamp)
    raw = pd.read_csv(io.BytesIO(payload), header=[0, 1], index_col=0)
    return raw, stamp
# --- END DATA FETCH ---


@dataclass(frozen=True)
class Market:
    dates: pd.DatetimeIndex
    opens: np.ndarray
    closes: np.ndarray
    features: np.ndarray
    bill_returns: np.ndarray


def total_return_bars(raw, symbol):
    """Build forward price units from split-adjusted quotes and ex-date distributions."""
    bars = raw.xs(symbol, axis=1, level=1)
    quotes = bars[["Open", "High", "Low", "Close"]].astype(float)
    fields = ["Volume", "Dividends", "Stock Splits"]
    if "Capital Gains" in bars:
        fields.append("Capital Gains")
    other = bars[fields].to_numpy(dtype=float)
    if (not np.isfinite(quotes).all().all() or (quotes <= 0).any().any()
            or not np.isfinite(other).all() or (other < 0).any()):
        raise ValueError(f"Incomplete or invalid Yahoo Finance bars for {symbol}")

    distributions = bars["Dividends"] + bars.get("Capital Gains", 0.0)
    opening, closing = quotes["Open"], quotes["Close"]
    # Yahoo quotes already reflect splits. The forward scale uses ratios only.
    overnight = ((opening + distributions) / closing.shift(1)).fillna(1.0)
    growth = overnight * (closing / opening)
    previous_close_level = growth.cumprod().shift(1, fill_value=1.0)
    total_return_open = previous_close_level * overnight
    adjusted = quotes.mul(total_return_open / opening, axis=0)
    adjusted["Open"] = total_return_open
    return adjusted, bars["Volume"].astype(float)


def indicators(bars, volume):
    high, low, close = (bars[name] for name in ("High", "Low", "Close"))
    highest = high.rolling(14).max()
    lowest = low.rolling(14).min()
    range_14 = (highest - lowest).replace(0.0, np.nan)
    slow_k = ((close - lowest) / range_14).rolling(3).mean()
    slow_d = slow_k.rolling(3).mean()
    williams = (close - highest) / range_14

    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    histogram = macd - macd.ewm(span=9, adjust=False).mean()
    typical = (high + low + close) / 3.0
    mad = typical.rolling(14).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    cci = (typical - typical.rolling(14).mean()) / (0.015 * mad.replace(0.0, np.nan))

    change = close.diff()
    gains = change.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    losses = (-change.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = gains / (gains + losses).replace(0.0, np.nan)
    volume_scale = volume.rolling(20).mean().replace(0.0, np.nan)
    close_location = (2 * close - high - low) / (high - low).replace(0.0, np.nan)
    flow = (close_location * volume / volume_scale).fillna(0.0).cumsum()
    chaikin = flow.ewm(span=3, adjust=False).mean() - flow.ewm(span=10, adjust=False).mean()

    return pd.DataFrame({
        "sma_5": 20 * (close / close.rolling(5).mean() - 1),
        "sma_10": 20 * (close / close.rolling(10).mean() - 1),
        "slow_k": 2 * slow_k - 1,
        "slow_d": 2 * slow_d - 1,
        "macd_change": 250 * histogram.diff() / close,
        "cci": cci / 100,
        "williams": 2 * williams + 1,
        "rsi": 2 * rsi - 1,
        "chaikin": chaikin / 2,
    }).clip(-4, 4).fillna(0.0).to_numpy()


def prepare_market(raw, symbols, bill_ticker):
    dates = pd.DatetimeIndex(pd.to_datetime(raw.index))
    if dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Yahoo Finance session dates must be unique and increasing")
    bars_and_volume = [total_return_bars(raw, symbol) for symbol in symbols]
    bill, _ = total_return_bars(raw, bill_ticker)
    return Market(
        dates,
        np.column_stack([bars["Open"] for bars, _ in bars_and_volume]),
        np.column_stack([bars["Close"] for bars, _ in bars_and_volume]),
        np.stack([indicators(bars, volume) for bars, volume in bars_and_volume], axis=1),
        bill["Close"].pct_change().to_numpy(),
    )


@dataclass(frozen=True)
class Execution:
    signal_lag_sessions: int
    commission_bps: float
    slippage_bps: float
    minimum_trade_fraction: float

    def parameters(self):
        commission = self.commission_bps / 10_000
        slippage = self.slippage_bps / 10_000
        if (self.signal_lag_sessions < 1 or not 0 <= commission < 1
                or not 0 <= slippage < 1 or not 0 <= self.minimum_trade_fraction < 1):
            raise ValueError("Execution needs a positive lag and valid costs and fill minimum")
        return (self.signal_lag_sessions, (1 + commission) * (1 + slippage),
                (1 - commission) * (1 - slippage), self.minimum_trade_fraction)


@njit
def simulate(opens, closes, features, weights, hidden_counts, refits, execution, passive):
    """Use the same next-open execution in training, evaluation and the benchmark."""
    lag, buy_factor, sell_factor, minimum_fraction = execution
    days, assets = opens.shape
    output_count = 3
    feature_count = features.shape[2]
    hidden_limit = weights.shape[1] - output_count
    cash = np.full(assets, 1.0 / assets)
    units = np.zeros(assets)
    state = np.zeros((assets, hidden_limit))
    next_state = np.zeros_like(state)
    pending = np.zeros((lag, assets))
    daily_results = np.zeros((days, 3))
    model = 0
    exposure_days = 0
    exposure_runs = 0
    exposed = np.zeros(assets, dtype=np.bool_)

    for day in range(days):
        if model + 1 < len(refits) and day == refits[model + 1]:
            model += 1
            state[:] = 0.0
        hidden_count = hidden_counts[model]
        slot = day % lag
        open_value = 0.0
        turnover = 0.0
        for asset in range(assets):
            opening = opens[day, asset]
            sleeve_value = cash[asset] + units[asset] * opening
            open_value += sleeve_value
            order = pending[slot, asset]
            pending[slot, asset] = 0.0
            if passive and day == 0:
                order = 1.0
            # Quantity and affordability use the open. The close is marked after the fill.
            traded = 0.0
            if order > 0:
                spend = min(cash[asset], order * sleeve_value * buy_factor)
                if spend / buy_factor > minimum_fraction * sleeve_value:
                    cash[asset] -= spend
                    traded = spend / buy_factor
                    units[asset] += traded / opening
            elif order < 0:
                sold = min(units[asset], -order * sleeve_value / opening)
                traded = sold * opening
                if traded > minimum_fraction * sleeve_value:
                    cash[asset] += traded * sell_factor
                    units[asset] -= sold
                else:
                    traded = 0.0
            turnover += traded
            daily_results[day, 2] += traded > 0.0

        daily_results[day, 1] = turnover / open_value
        for asset in range(assets):
            invested = units[asset] * closes[day, asset]
            sleeve_value = cash[asset] + invested
            daily_results[day, 0] += sleeve_value
            fraction = invested / sleeve_value
            active = fraction > minimum_fraction
            exposure_days += active
            exposure_runs += active and not exposed[asset]
            exposed[asset] = active
            if passive:
                continue

            outputs = np.empty(output_count)
            for node in range(output_count + hidden_count):
                incoming = weights[model, node]
                activation = incoming[-1] + incoming[feature_count] * fraction
                for feature in range(feature_count):
                    activation += incoming[feature] * features[day, asset, feature]
                for hidden in range(hidden_count):
                    activation += incoming[feature_count + 1 + hidden] * state[asset, hidden]
                activation = np.tanh(activation)
                if node < output_count:
                    outputs[node] = activation
                else:
                    next_state[asset, node - output_count] = activation
            state[asset, :hidden_count] = next_state[asset, :hidden_count]
            buy, sell, size = outputs
            # Zero in tanh output space corresponds to a threshold of 0.5 on a [0, 1] score.
            if max(buy, sell) > 0:
                fraction_to_trade = (size + 1) / 2
                pending[slot, asset] = fraction_to_trade if buy > sell else -fraction_to_trade
    return daily_results, exposure_days / max(1, exposure_runs)


@dataclass(frozen=True)
class Evolution:
    seed: int
    training_sessions: int
    validation_sessions: int
    population: int
    max_hidden: int
    episodes_per_generation: int
    episode_sessions: list[int]
    stage_generations: list[int]
    relative_return_weight: float
    drawdown_weight: float
    trade_reward: float
    trade_reward_cap: float
    duration_weight: float

    def check(self):
        if (self.population < 8 or self.max_hidden < 1 or self.episodes_per_generation < 1
                or self.validation_sessions < 2 or not self.episode_sessions
                or len(self.episode_sessions) != len(self.stage_generations)
                or any(length < 2 for length in self.episode_sessions)
                or any(generations < 1 for generations in self.stage_generations)
                or max(self.episode_sessions) > self.training_sessions - self.validation_sessions):
            raise ValueError("Invalid progressive training or validation configuration")


def new_policy(rng, shape):
    weights = rng.normal(0, 0.45, size=shape)
    weights[rng.random(shape) < 0.25] = 0.0
    return weights, 1


def mutate(parent, rng, hidden_limit):
    weights, hidden = parent
    child = weights.copy()
    perturb = (rng.random(child.shape) < 0.20) & (child != 0)
    child[perturb] += rng.normal(0, 0.22, size=perturb.sum())
    replace = rng.random(child.shape) < 0.025
    child[replace] = rng.normal(0, 0.45, size=replace.sum())
    child[rng.random(child.shape) < 0.015] = 0.0

    topology_change = rng.random()
    recurrent_start = child.shape[1] - hidden_limit - 1
    if topology_change < 0.20 and hidden < hidden_limit:
        child[3 + hidden] = rng.normal(0, 0.30, size=child.shape[1])
        child[:, recurrent_start + hidden] = rng.normal(0, 0.20, size=child.shape[0])
        hidden += 1
    elif topology_change > 0.90 and hidden > 0:
        hidden -= 1
    return child, hidden


def fit_policy(market, stop, spec, execution):
    start = stop - spec.training_sessions
    if start < 65:
        raise ValueError("Insufficient price warm-up and training history before a refit")
    opens, closes, features = (array[start:stop] for array in
                               (market.opens, market.closes, market.features))
    validation_start = len(opens) - spec.validation_sessions
    mutation_rng, episode_rng = map(np.random.default_rng, np.random.SeedSequence(spec.seed).spawn(2))
    shape = (3 + spec.max_hidden, features.shape[2] + 2 + spec.max_hidden)
    refits = np.array([0])

    def episode_score(candidate, window):
        weights, hidden = candidate
        daily, average_duration = simulate(
            opens[window], closes[window], features[window],
            weights[None], np.array([hidden]), refits, execution, False,
        )
        values = np.r_[1.0, daily[:, 0]]
        total_return = values[-1] - 1.0
        benchmark = np.mean(closes[window.stop - 1] / opens[window.start]) / execution[1] - 1
        drawdown = np.max(1 - values / np.maximum.accumulate(values))
        trade_bonus = min(spec.trade_reward_cap, spec.trade_reward * daily[:, 2].sum())
        return (total_return + spec.relative_return_weight * (total_return - benchmark)
                - spec.drawdown_weight * drawdown + trade_bonus
                - spec.duration_weight * average_duration / SESSIONS_PER_YEAR)

    population = [new_policy(mutation_rng, shape) for _ in range(spec.population)]
    finalists = []
    for stage, (length, generations) in enumerate(zip(spec.episode_sessions, spec.stage_generations)):
        for _ in range(generations):
            starts = episode_rng.integers(0, validation_start - length + 1,
                                          size=spec.episodes_per_generation)
            windows = [slice(int(first), int(first) + length) for first in starts]
            ranked = sorted(population, reverse=True,
                            key=lambda candidate: sum(episode_score(candidate, w) for w in windows))
            if stage == len(spec.episode_sessions) - 1:
                finalists.extend(ranked[:2])
            parents = ranked[:spec.population // 4]
            population = parents[:2] + [new_policy(mutation_rng, shape)]
            while len(population) < spec.population:
                parent = parents[mutation_rng.integers(len(parents))]
                population.append(mutate(parent, mutation_rng, spec.max_hidden))
    validation = slice(validation_start, len(opens))
    return max(finalists, key=lambda candidate: episode_score(candidate, validation))


def run_policy(market, start, stop, cutoff, spec, execution):
    spec.check()
    days = market.dates[start:stop]
    year_changes = np.flatnonzero(days.year[1:] != days.year[:-1]) + 1 + start
    fit_dates = [start, *(int(day) for day in year_changes if day < cutoff)]
    if cutoff < stop:
        fit_dates.append(cutoff)

    policies = [fit_policy(market, day, spec, execution) for day in fit_dates]
    weights, hidden = zip(*policies)
    daily, _ = simulate(
        market.opens[start:stop], market.closes[start:stop], market.features[start:stop],
        np.stack(weights), np.array(hidden), np.array(fit_dates) - start, execution, False,
    )
    return daily, [str(market.dates[day - 1].date()) for day in fit_dates]


def metrics(daily, risk_free, previous_value):
    values = np.r_[previous_value, daily[:, 0]]
    returns = values[1:] / values[:-1] - 1
    excess = returns - risk_free
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    growth = values[-1] / previous_value
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        "cagr": float(growth ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        "ann_vol": float(volatility * annualizer),
        "sharpe": float(returns.mean() / volatility * annualizer) if volatility > 0 else None,
        "sharpe_excess": float(excess.mean() / excess_volatility * annualizer)
        if excess_volatility > 0 else None,
        "max_drawdown": float(np.min(values / np.maximum.accumulate(values) - 1)),
        "total_return": float(growth - 1),
        "turnover": float(daily[:, 1].mean() * SESSIONS_PER_YEAR),
        "n_trades": int(daily[:, 2].sum()),
    }


def period_metrics(daily, risk_free, split):
    return {
        "is": metrics(daily[:split], risk_free[:split], 1.0),
        "oos": metrics(daily[split:], risk_free[split:], daily[split - 1, 0]),
        "full": metrics(daily, risk_free, 1.0),
    }


def main():
    with Path("config.yaml").open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    symbols = config["universe"]
    bill_ticker = config["risk_free_ticker"]
    if not symbols or len(set([*symbols, bill_ticker])) != len(symbols) + 1:
        raise ValueError("Use distinct ETF symbols and a separate cash proxy")
    download_start, end = config["download_start"], config["end_exclusive"]
    raw, stamp = fetch_raw_table([*symbols, bill_ticker], download_start, end)
    market = prepare_market(raw, symbols, bill_ticker)
    start = int(market.dates.searchsorted(pd.Timestamp(config["backtest_start"])))
    cutoff = int(market.dates.searchsorted(pd.Timestamp(config["oos_start"])))
    if (not 0 < start < cutoff - 1 < len(market.dates) - 2
            or not pd.Timestamp(download_start) <= market.dates[0] <= pd.Timestamp(download_start) + pd.Timedelta(days=7)
            or not pd.Timestamp(end) - pd.Timedelta(days=7) <= market.dates[-1] < pd.Timestamp(end)):
        raise ValueError("Yahoo Finance history does not cover the configured evaluation dates")

    print(f"DATA_FETCHED_AT: {stamp}")
    print("PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, forward total-return units using ex-date distributions")
    risk_free = market.bill_returns[start:]
    split = cutoff - start
    for name, changes in config["robustness"].items():
        variant_model = Evolution(**(config["model"] | changes.get("model", {})))
        variant_execution = Execution(**(config["execution"] | changes.get("execution", {}))).parameters()
        daily, _ = run_policy(market, start, cutoff, cutoff, variant_model, variant_execution)
        print(f"ROBUSTNESS IS {name}: " + json.dumps(metrics(daily, risk_free[:split], 1.0), allow_nan=False),
              flush=True)

    spec = Evolution(**config["model"])
    execution = Execution(**config["execution"]).parameters()
    daily_results, training_cutoffs = run_policy(market, start, len(market.dates), cutoff, spec, execution)
    periods = period_metrics(daily_results, risk_free, split)
    if min(periods["is"]["n_trades"], periods["oos"]["n_trades"]) < 1:
        raise RuntimeError("The official run must include actual fills in both periods")
    benchmark_daily, _ = simulate(
        market.opens[start:], market.closes[start:], market.features[start:],
        np.zeros((1, 3, market.features.shape[2] + 2)), np.array([0]), np.array([0]), execution, True,
    )
    benchmark = period_metrics(benchmark_daily, risk_free, split)
    print("OFFICIAL_PARAMETERS: " + json.dumps({"model": config["model"], "execution": config["execution"]}))
    print("TRAINING_LAST_SESSIONS: " + ", ".join(training_cutoffs))
    for period in ("is", "oos", "full"):
        print(f"STRATEGY {period.upper()}: " + json.dumps(periods[period], allow_nan=False))
        print(f"BENCHMARK {period.upper()}: " + json.dumps(benchmark[period], allow_nan=False))
    print(f"PARAM_COMBOS_TRIED: {1 + len(config['robustness'])}")
    print("已回测 | 研究用途 | 待审查")
    print("RESULTS_JSON: " + json.dumps({
        "strategy": config["strategy"],
        "data_range": [str(market.dates[start].date()), str(market.dates[-1].date())],
        **periods,
        "benchmark": {"name": config["benchmark"], **benchmark},
    }, allow_nan=False))


if __name__ == "__main__":
    main()

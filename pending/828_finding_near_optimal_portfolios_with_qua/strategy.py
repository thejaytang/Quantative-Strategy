"""Rolling ETF allocation with a CVT-MAP-Elites portfolio archive.

Finding Near-Optimal Portfolios With Quality-Diversity (2024), Bruno Gašperov,
Marko Đurasević and Domagoj Jakobovic. arXiv non-exclusive distribution license 1.0.
https://arxiv.org/abs/2402.16118
https://arxiv.org/pdf/2402.16118
https://arxiv.org/licenses/nonexclusive-distrib/1.0/

Algorithm references only, independently implemented here.
pymap_elites (CeCILL-2.1): https://github.com/resibots/pymap_elites
https://raw.githubusercontent.com/resibots/pymap_elites/master/map_elites/cvt.py
https://raw.githubusercontent.com/resibots/pymap_elites/master/map_elites/common.py
pyribs (MIT): https://github.com/icaros-usc/pyribs
https://docs.pyribs.org/en/stable/_modules/ribs/archives/_cvt_archive.html
https://docs.pyribs.org/en/latest/tutorials/cvt_centroids.html
https://pypi.org/project/ribs/

Data source: Yahoo Finance (finance.yahoo.com) through yfinance.
"""

import json
from collections import deque
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml
from scipy.cluster.vq import kmeans2
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from sklearn.covariance import ledoit_wolf


PRICE_ADJUSTMENT = "Yahoo split-adjusted OHLC (auto_adjust=False), cash distributions modeled separately"


@dataclass(frozen=True)
class Model:
    lookback_sessions: int
    risk_aversion: float
    tolerance: float
    commission_bps: float
    slippage_bps: float
    use_archive: bool

    def __post_init__(self):
        if not (self.lookback_sessions >= 2 and 0 < self.risk_aversion < np.inf
                and 0 < self.tolerance < 1 and 0 <= self.commission_bps < 10_000
                and 0 <= self.slippage_bps < 10_000):
            raise ValueError("Invalid model window, risk aversion, tolerance or trading frictions")


@dataclass(frozen=True)
class ArchiveSettings:
    seed: int
    niches: int
    centroid_samples: int
    initial_samples: int
    generations: int
    batch_size: int
    mutation: float

    def __post_init__(self):
        if not (self.seed >= 0 and 2 <= self.niches <= self.centroid_samples
                and min(self.initial_samples, self.generations, self.batch_size) >= 1
                and 0 < self.mutation <= 1):
            raise ValueError("Invalid CVT-MAP-Elites settings")


@dataclass(frozen=True)
class Market:
    opens: pd.DataFrame
    closes: pd.DataFrame
    distributions: pd.DataFrame

    def through(self, end):
        return Market(self.opens.loc[:end], self.closes.loc[:end], self.distributions.loc[:end])


# --- DATA FETCH (network) ---
def fetch_raw_prices(symbols, start, end):
    import yfinance as yf

    cache = Path("data_cache")
    cache.mkdir(exist_ok=True)
    exclusive_end = end + pd.Timedelta(days=1)
    identity = json.dumps(["yfinance-daily-raw-actions-v1", symbols, str(start), str(exclusive_end)])
    path = cache / f"yahoo-{sha256(identity.encode()).hexdigest()[:16]}.csv"
    if not path.exists():
        with TemporaryDirectory(dir=cache, prefix="yfinance-") as scratch:
            yf.set_tz_cache_location(scratch)
            raw = yf.download(
                symbols, start=start.date().isoformat(), end=exclusive_end.date().isoformat(),
                interval="1d", auto_adjust=False, actions=True, repair=False, keepna=True,
                group_by="column", ignore_tz=True, threads=False, progress=False, timeout=10,
            )
        if (raw is None or raw.empty or not {"Open", "Close", "Dividends"}.issubset(raw.columns.levels[0])
                or raw["Open"].reindex(columns=symbols).isna().any().any()):
            raise RuntimeError("Yahoo Finance did not return complete daily data for the configured symbols")

        fetched_at = datetime.now(UTC)
        raw_csv = raw.to_csv().encode("utf-8")
        scratch_path = None
        try:
            with NamedTemporaryFile(dir=cache, suffix=".csv", delete=False) as stream:
                scratch_path = Path(stream.name)
                stream.write(f"# fetched_at={fetched_at.isoformat()}\n".encode("utf-8"))
                stream.write(raw_csv)
            scratch_path.replace(path)
        finally:
            if scratch_path is not None:
                scratch_path.unlink(missing_ok=True)

    with path.open(encoding="utf-8", newline="") as stream:
        header = stream.readline().strip()
        if not header.startswith("# fetched_at="):
            raise ValueError(f"Missing fetch timestamp in {path}")
        fetched_at = datetime.fromisoformat(header.removeprefix("# fetched_at="))
        raw = pd.read_csv(stream, header=[0, 1], index_col=0, parse_dates=True)
    return raw, fetched_at
# --- END DATA FETCH ---


def prepare_market(raw, symbols, warmup, end):
    dates = raw.index
    if (raw.empty or not isinstance(dates, pd.DatetimeIndex) or not dates.is_unique
            or not dates.is_monotonic_increasing or dates[0] < warmup or dates[-1] > end
            or dates[0] > warmup + pd.Timedelta(days=7) or dates[-1] < end - pd.Timedelta(days=7)):
        raise ValueError("Yahoo Finance did not cover the requested daily date range")

    opens = raw["Open"].reindex(columns=symbols)
    closes = raw["Close"].reindex(columns=symbols)
    distributions = raw["Dividends"].reindex(columns=symbols)
    if "Capital Gains" in raw.columns.get_level_values(0):
        distributions = distributions + raw["Capital Gains"].reindex(columns=symbols).fillna(0.0)

    prices = np.stack([opens.to_numpy(), closes.to_numpy()])
    payouts = distributions.to_numpy()
    if (not np.isfinite(prices).all() or (prices <= 0).any()
            or not np.isfinite(payouts).all() or (payouts < 0).any()):
        raise ValueError("Missing or invalid quotes or cash distributions")
    return Market(opens, closes, distributions)


def monthly_schedule(dates, start, lag):
    months = dates.to_period("M")
    month_ends = np.flatnonzero(months[:-1] != months[1:])
    return {
        dates[signal_row + lag]: signal_row for signal_row in month_ends
        if signal_row + lag < len(dates) and dates[signal_row + lag] >= start
    }


def mean_variance_reference(expected, covariance, risk_aversion):
    size = len(expected)

    def loss(weights):
        risk_gradient = risk_aversion * (covariance @ weights)
        return 0.5 * (weights @ risk_gradient) - weights @ expected, risk_gradient - expected

    result = minimize(
        loss, np.full(size, 1.0 / size), jac=True, method="SLSQP",
        bounds=[(0.0, 1.0)] * size,
        constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0,
                     "jac": lambda weights: np.ones_like(weights)},
        options={"ftol": 1e-11, "maxiter": 200},
    )
    if not result.success or abs(result.x.sum() - 1.0) > 1e-8:
        raise RuntimeError(f"Mean-variance reference failed: {result.message}")
    weights = np.maximum(result.x, 0.0)
    return weights / weights.sum()


def build_niches(size, settings):
    rng = np.random.default_rng(settings.seed)
    samples = rng.dirichlet(np.ones(size), size=settings.centroid_samples)
    centroids, _ = kmeans2(samples, settings.niches, iter=35, minit="++", missing="raise", rng=rng)
    return cKDTree(centroids)


def archive_average(expected, covariance, reference, tolerance, niches, settings, rng):
    ref_mean = reference @ expected
    ref_vol = np.sqrt(reference @ covariance @ reference)
    mean_floor = ref_mean - tolerance * abs(ref_mean)
    vol_ceiling = ref_vol * (1 + tolerance)
    elite_weights = np.zeros((settings.niches, len(reference)))
    elite_scores = np.full(settings.niches, -np.inf)

    def profile(weights):
        means = weights @ expected
        vol = np.sqrt(np.maximum(np.sum((weights @ covariance) * weights, axis=1), 0.0))
        return means, vol

    def qualifying(means, vol):
        return (means >= mean_floor - 1e-12) & (vol <= vol_ceiling + 1e-12)

    def consider(candidates):
        means, vol = profile(candidates)
        scores = np.where(
            qualifying(means, vol), np.linalg.norm(candidates - reference, axis=1),
            -np.hypot(means - ref_mean, vol - ref_vol),
        )
        _, cells = niches.query(candidates)
        # Group by cell and take its highest-scoring candidate from this batch.
        ranking = np.lexsort((-scores, cells))
        _, first = np.unique(cells[ranking], return_index=True)
        best = ranking[first]
        improved = best[scores[best] > elite_scores[cells[best]]]
        elite_weights[cells[improved]] = candidates[improved]
        elite_scores[cells[improved]] = scores[improved]

    random_weights = rng.dirichlet(np.ones(len(reference)), size=settings.initial_samples)
    mixture = rng.random((settings.initial_samples, 1))
    near_reference = mixture * random_weights + (1 - mixture) * reference
    consider(np.vstack([reference, np.eye(len(reference)), random_weights, near_reference]))
    for _ in range(settings.generations):
        populated = elite_weights[np.isfinite(elite_scores)]
        first, second = populated[rng.integers(len(populated), size=(2, settings.batch_size))]
        share = rng.random((settings.batch_size, 1))
        mutation = rng.uniform(-settings.mutation, settings.mutation, size=first.shape)
        children = np.clip(share * first + (1 - share) * second + mutation, 0.0, 1.0)
        empty = children.sum(axis=1) == 0.0
        children[empty] = first[empty]
        consider(children / children.sum(axis=1, keepdims=True))

    selected = elite_weights[elite_scores >= 0.0]
    if not selected.size:
        raise RuntimeError("The reference portfolio did not qualify for its own region")
    target = selected.mean(axis=0)
    if not qualifying(*profile(target[None, :])).item():
        raise RuntimeError("The archive average is outside the near-optimal region")
    return target, len(selected)


def monthly_targets(returns, schedule, model, annualization, niches, settings):
    targets = {}
    counts = []
    for fill_date, signal_row in schedule.items():
        window = returns.iloc[max(0, signal_row + 1 - model.lookback_sessions):signal_row + 1]
        if len(window) != model.lookback_sessions or not np.isfinite(window.to_numpy()).all():
            raise ValueError(f"Insufficient history at signal close for {fill_date.date()}")
        observations = window.to_numpy()
        expected = observations.mean(axis=0) * annualization
        covariance, _ = ledoit_wolf(observations)
        covariance *= annualization
        reference = mean_variance_reference(expected, covariance, model.risk_aversion)
        if model.use_archive:
            signal_seed = [settings.seed, window.index[-1].toordinal()]
            rng = np.random.default_rng(np.random.SeedSequence(signal_seed))
            weights, count = archive_average(expected, covariance, reference, model.tolerance, niches, settings, rng)
            counts.append(count)
        else:
            weights = reference
        targets[fill_date] = weights
    return targets, counts


def rebalance(positions, cash, opening, target, model):
    marked = positions * opening
    investable = cash + marked.sum()
    change = investable * target - marked
    change[np.abs(change) <= 1e-10 * investable] = 0.0
    sells = np.maximum(-change, 0.0)
    buys = np.maximum(change, 0.0)
    commission = model.commission_bps * 1e-4
    slippage = model.slippage_bps * 1e-4
    cash += sells.sum() * (1.0 - slippage) * (1.0 - commission)
    required = buys.sum() * (1.0 + slippage) * (1.0 + commission)
    if required > cash:
        buys *= cash / required
        required = cash
    cash -= required
    positions = (marked - sells + buys) / opening
    traded = sells + buys
    return positions, cash, traded.sum(), int(np.count_nonzero(traded))


def simulate(market, targets, start, model, payment_delay):
    opens = market.opens.loc[start:]
    positions = np.zeros(opens.shape[1])
    cash = previous_value = 1.0
    receivables = deque()
    daily_rows = []
    for date, opening, closing, distributions in zip(
        opens.index, opens.to_numpy(), market.closes.loc[start:].to_numpy(),
        market.distributions.loc[start:].to_numpy(), strict=True,
    ):
        while receivables and receivables[0][0] <= date:
            cash += receivables.popleft()[1]
        entitlement = positions @ distributions
        if entitlement > 0:
            receivables.append((date + payment_delay, entitlement))
        pending = sum(amount for _, amount in receivables)
        target = targets.get(date)
        turnover, trades = 0.0, 0
        if target is not None:
            opening_value = cash + pending + positions @ opening
            positions, cash, gross, trades = rebalance(positions, cash, opening, target, model)
            turnover = gross / opening_value
        value = cash + pending + positions @ closing
        if cash < 0 or (positions < 0).any() or not (0 < value < np.inf):
            raise RuntimeError(f"Invalid simulated position or cash on {date.date()}")
        daily_rows.append((value / previous_value - 1.0, turnover, trades))
        previous_value = value
    return pd.DataFrame(daily_rows, index=opens.index, columns=["return", "turnover", "trades"])


def metrics(daily_results, risk_free, annualization):
    returns = daily_results["return"].to_numpy()
    excess = returns - risk_free.reindex(daily_results.index).to_numpy()
    if len(returns) < 2 or not np.isfinite(excess).all():
        raise ValueError("Metrics require two or more sessions with a complete risk-free proxy")
    growth = np.r_[1.0, np.cumprod(1.0 + returns)]
    drawdowns = growth / np.maximum.accumulate(growth) - 1.0
    volatility = returns.std(ddof=1)
    excess_volatility = excess.std(ddof=1)
    scale = np.sqrt(annualization)
    return {
        "cagr": float(growth[-1] ** (annualization / len(returns)) - 1.0),
        "ann_vol": float(volatility * scale),
        "sharpe": float(scale * returns.mean() / volatility) if volatility > 0 else None,
        "sharpe_excess": float(scale * excess.mean() / excess_volatility) if excess_volatility > 0 else None,
        "max_drawdown": float(drawdowns.min()),
        "total_return": float(growth[-1] - 1.0),
        "turnover": float(daily_results["turnover"].sum()),
        "n_trades": int(daily_results["trades"].sum()),
    }


def period_metrics(daily_results, risk_free, split, annualization):
    in_sample = daily_results.index <= split
    return {
        "is": metrics(daily_results.loc[in_sample], risk_free, annualization),
        "oos": metrics(daily_results.loc[~in_sample], risk_free, annualization),
        "full": metrics(daily_results, risk_free, annualization),
    }


def print_json(label, value):
    print(f"{label}: {json.dumps(value, allow_nan=False)}", flush=True)


def main():
    with Path("config.yaml").open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    symbols = config["universe"]
    proxy = config["risk_free_proxy"]
    warmup, start, split, end = (pd.Timestamp(config["dates"][name])
                                 for name in ("warmup_start", "start", "is_end", "end"))
    annualization = config["annualization_sessions"]
    lag = config["execution"]["lag_sessions"]
    delay = pd.Timedelta(days=config["execution"]["distribution_cash_delay_days"])
    if (not warmup < start <= split < end or lag < 1 or delay < pd.Timedelta(days=1)
            or annualization <= 0 or proxy not in symbols or len(set(symbols)) != len(symbols) or len(symbols) < 2):
        raise ValueError("Invalid dates, lag, payment delay, annualization, universe, or BIL proxy")

    official = Model(**config["model"])
    settings = ArchiveSettings(**config["archive"])
    variants = {
        variant["name"]: replace(official, **{key: value for key, value in variant.items() if key != "name"})
        for variant in config["robustness"]
    }
    trial_count = len(variants) + 1
    if len({official, *variants.values()}) != trial_count or len(variants) != len(config["robustness"]):
        raise ValueError("Each robustness case must have a unique name and parameter set")

    raw, fetched_at = fetch_raw_prices(symbols, warmup, end)
    market = prepare_market(raw, symbols, warmup, end)
    print(f"DATA_FETCHED_AT: {fetched_at.isoformat()}", flush=True)
    print(f"PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}", flush=True)
    returns = (market.closes + market.distributions) / market.closes.shift(1) - 1.0
    risk_free = returns[proxy]
    niches = build_niches(len(symbols), settings)

    print("ROBUSTNESS (IS only, fixed variants)", flush=True)
    is_market = market.through(split)
    is_returns = returns.loc[:split]
    is_schedule = monthly_schedule(is_returns.index, start, lag)
    for label, model in variants.items():
        targets, _ = monthly_targets(is_returns, is_schedule, model, annualization, niches, settings)
        daily_results = simulate(is_market, targets, start, model, delay)
        print_json(label, metrics(daily_results, risk_free.loc[:split], annualization))

    schedule = monthly_schedule(returns.index, start, lag)
    targets, counts = monthly_targets(returns, schedule, official, annualization, niches, settings)
    daily_results = simulate(market, targets, start, official, delay)
    equal = np.full(len(symbols), 1.0 / len(symbols))
    benchmark = simulate(market, dict.fromkeys(schedule, equal), start, official, delay)
    official_periods = period_metrics(daily_results, risk_free, split, annualization)
    benchmark_periods = period_metrics(benchmark, risk_free, split, annualization)
    if min(period["n_trades"] for period in official_periods.values()) == 0:
        raise RuntimeError("Official simulation requires actual fills in both IS and OOS")
    if counts:
        print_json("QD_DIAGNOSTICS", {"rebalance_count": len(counts), "niches": settings.niches,
                                      "median_qualifying_niches": float(np.median(counts)),
                                      "months_with_multiple_qualifying_niches": sum(count > 1 for count in counts)})
    for period, result in official_periods.items():
        print_json(f"STRATEGY {period.upper()}", result)
        print_json(f"BENCHMARK {period.upper()}", benchmark_periods[period])
    print(f"PARAM_COMBOS_TRIED: {trial_count}")
    print("已回测（待审）")
    print_json("RESULTS_JSON", {
        "strategy": config["strategy"],
        "data_range": {"start": daily_results.index[0].date().isoformat(),
                       "end": daily_results.index[-1].date().isoformat()},
        **official_periods,
        "benchmark": {"name": "same_universe_equal_weight_monthly", **benchmark_periods["full"]},
    })


if __name__ == "__main__":
    main()

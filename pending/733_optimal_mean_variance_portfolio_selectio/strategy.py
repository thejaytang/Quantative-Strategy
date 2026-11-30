#!/usr/bin/env python3
"""Research backtest for Shi and Xu (2025).

Paper: https://arxiv.org/abs/2507.19824

Research references, with independently written strategy and simulation code:
https://github.com/gcosta151/RS-Portfolio-Opt-Python (Giorgio Costa, Apache-2.0)
https://github.com/cookfishbro/regime-switching-allocation (ideas only)
https://github.com/MaximusAnax/portfolio_optimizer
https://github.com/SighFTW/regime-switching-fi-allocation
https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models
https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html
https://pypi.org/project/statsmodels/
https://pypi.org/project/pyportfolioopt/
https://pypi.org/project/hmm-regime/
"""

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
from threadpoolctl import threadpool_limits
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252


@dataclass(frozen=True)
class Model:
    lookback: int
    horizon: int
    risk_aversion: float
    prior_days: float
    mean_shrinkage: float
    covariance_shrinkage: float
    max_risky_weight: float
    transition_shocks: bool = True


@dataclass(frozen=True)
class Rebalance:
    fill: pd.Timestamp
    signal: pd.Timestamp
    weights: np.ndarray
    pooled_fallback: bool = False


def validate_prices(prices, tickers, start, end):
    columns = pd.MultiIndex.from_product([['Open', 'Close'], tickers])
    prices = prices.reindex(columns=columns)
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).normalize()
    prices = prices.sort_index().loc[start:end]
    if len(prices) == 0 or not prices.index.is_unique:
        raise ValueError('Missing or duplicate sessions in ETF data')
    if prices.index[0] - start > pd.Timedelta(days=7) or end - prices.index[-1] > pd.Timedelta(days=7):
        raise ValueError('ETF data do not cover the requested endpoints')
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise ValueError('Missing or invalid ETF prices within the requested range')
    return prices


def load_prices(tickers, start, end):
    cache_dir = ROOT / 'data_cache'
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"adjusted_{'_'.join(tickers)}_{start.date()}_{end.date()}.csv"
    if cache_file.exists():
        with cache_file.open(encoding='utf-8') as cached:
            fetched_at = datetime.fromisoformat(cached.readline().strip()).isoformat()
            prices = pd.read_csv(cached, header=[0, 1], index_col=0)
        return validate_prices(prices, tickers, start, end), fetched_at

    with TemporaryDirectory(dir=cache_dir) as session_dir:
        yf.set_tz_cache_location(session_dir)
        for attempt in range(3):
            downloaded = yf.download(
                tickers, start=str(start.date()), end=str((end + pd.Timedelta(days=1)).date()),
                auto_adjust=True, actions=False, progress=False, threads=False, timeout=15,
            )
            try:
                prices = validate_prices(downloaded, tickers, start, end)
            except ValueError:
                if attempt == 2:
                    raise
            else:
                break

    fetched_at = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=cache_dir, delete=False) as cached:
        temporary_path = Path(cached.name)
        try:
            cached.write(f'{fetched_at}\n')
            prices.to_csv(cached)
            cached.close()
            temporary_path.replace(cache_file)
        finally:
            temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def fit_states(equity_returns):
    model = MarkovRegression(100 * equity_returns, k_regimes=2, switching_variance=True)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        # Both solvers use the same likelihood and deterministic starting procedure.
        for method in ('bfgs', 'powell'):
            try:
                fit = model.fit(method=method, maxiter=150, em_iter=10, disp=False, cov_type='none')
                if not fit.mle_retvals['converged']:
                    continue
                transition = fit.regime_transition[:, :, 0].T
                filtered = fit.filtered_marginal_probabilities[-1]
                # Statsmodels stores [destination, origin, time]. The first pair
                # starts before the estimation window and has no matching return here.
                pairs = fit.smoothed_joint_probabilities[:, :, 1:].transpose(2, 1, 0)
                probabilities = (transition, filtered, pairs)
                if all(np.isfinite(p).all() and (p >= 0).all() for p in probabilities) and (
                    np.allclose(transition.sum(axis=1), 1) and np.isclose(filtered.sum(), 1)
                    and np.allclose(pairs.sum(axis=(1, 2)), 1)
                ):
                    return probabilities
            except (ValueError, RuntimeError, np.linalg.LinAlgError, FloatingPointError):
                continue
    return None


def regularized_moments(returns, probability, prior_mean, prior_covariance, prior_days):
    mass = probability.sum() + prior_days
    mean = (probability @ returns + prior_days * prior_mean) / mass
    centered = returns - mean
    prior_centered = prior_mean - mean
    covariance = (
        (centered.T * probability) @ centered
        + prior_days * (prior_covariance + np.outer(prior_centered, prior_centered))
    ) / mass
    return mean, covariance


def horizon_moments(transition, state, pair_mean, pair_covariance, horizon):
    """Moments of the sum of daily returns, conditioned on Markov paths."""
    ahead_mean = np.zeros_like(pair_mean[:, 0])
    ahead_covariance = np.zeros_like(pair_covariance[:, 0])
    for _ in range(horizon):
        scenario_mean = pair_mean + ahead_mean[None, :, :]
        ahead_mean = np.einsum('ij,ijk->ik', transition, scenario_mean)
        centered = scenario_mean - ahead_mean[:, None, :]
        ahead_covariance = np.einsum('ij,ijab->iab', transition, pair_covariance + ahead_covariance[None, :, :])
        ahead_covariance += np.einsum('ij,ija,ijb->iab', transition, centered, centered)
    mean = state @ ahead_mean
    centered = ahead_mean - mean
    covariance = np.einsum('i,iab->ab', state, ahead_covariance) + (centered.T * state) @ centered
    return mean, covariance


def forecast(window, state_fit, cash_proxy, settings, lag):
    risky = window.drop(columns=cash_proxy)
    excess = risky.sub(window[cash_proxy], axis=0).to_numpy()
    pooled_mean = excess.mean(axis=0)
    centered = excess - pooled_mean
    pooled_covariance = centered.T @ centered / len(excess)
    if state_fit is None:
        return pooled_mean * settings.horizon, pooled_covariance * settings.horizon, True

    transition, state, pairs = state_fit
    stay = [
        regularized_moments(excess[1:], pairs[:, i, i], pooled_mean, pooled_covariance, settings.prior_days)
        for i in range(2)
    ]
    pair_mean = np.empty((2, 2, excess.shape[1]))
    pair_covariance = np.empty((2, 2, excess.shape[1], excess.shape[1]))
    for origin, destination in np.ndindex(2, 2):
        mean, covariance = stay[destination]
        if origin != destination and settings.transition_shocks:
            mean, covariance = regularized_moments(
                excess[1:], pairs[:, origin, destination], mean, covariance, settings.prior_days,
            )
        pair_mean[origin, destination] = mean
        pair_covariance[origin, destination] = covariance

    state = state @ np.linalg.matrix_power(transition, lag - 1)
    mean, covariance = horizon_moments(transition, state, pair_mean, pair_covariance, settings.horizon)
    return mean, covariance, False


def optimize_weights(mean, covariance, settings):
    mean = mean * (1.0 - settings.mean_shrinkage)
    shrink = settings.covariance_shrinkage
    covariance = (1.0 - shrink) * covariance + shrink * np.diag(np.diag(covariance))
    covariance += 1e-10 * np.eye(len(mean))
    scale = 100.0
    risk = settings.risk_aversion * covariance

    def objective(weights):
        return scale * (0.5 * weights @ risk @ weights - weights @ mean)

    result = minimize(
        objective, np.zeros(len(mean)), jac=lambda w: scale * (risk @ w - mean), method='SLSQP',
        bounds=[(0, settings.max_risky_weight)] * len(mean),
        constraints={'type': 'ineq', 'fun': lambda w: 1.0 - w.sum(), 'jac': lambda w: -np.ones_like(w)},
        options={'ftol': 1e-12, 'maxiter': 100},
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.sum() > 1.0 + 1e-8:
        raise RuntimeError(f'Mean-variance optimization failed: {result.message}')
    risky_weights = np.clip(result.x, 0, settings.max_risky_weight)
    risky_weights[risky_weights < 1e-10] = 0.0
    risky_weights /= max(1.0, risky_weights.sum())
    return np.append(risky_weights, max(0.0, 1.0 - risky_weights.sum()))


def monthly_plan(index, start, end, lag):
    active = index[(index >= start) & (index <= end)]
    first_sessions = active[~active.to_period('M').duplicated()]
    return [(fill, index.get_loc(fill) - lag) for fill in first_sessions]


def build_targets(returns, plan, model, cfg, state_fits):
    targets = []
    lag = cfg['execution']['lag_sessions']
    for fill, signal_index in plan:
        signal_start = signal_index + 1 - model.lookback
        if signal_start < 1 or signal_index >= returns.index.get_loc(fill):
            raise ValueError(f'Insufficient warmup or invalid signal lag for {fill.date()}')
        window_end = signal_index + 1
        window = returns.iloc[signal_start:window_end]
        window_key = signal_start, window_end
        if window_key not in state_fits:
            state_fits[window_key] = fit_states(window[cfg['state_ticker']].to_numpy())
        mean, covariance, fallback = forecast(window, state_fits[window_key], cfg['cash_proxy'], model, lag)
        targets.append(Rebalance(fill, window.index[-1], optimize_weights(mean, covariance, model), fallback))
    return targets


def execute_at_open(open_values, cash, weights, friction):
    """Solve for the investable total after one-way costs on each fill."""
    open_total = open_values.sum() + cash
    lower, upper = 0.0, open_total
    for _ in range(48):
        midpoint = (lower + upper) / 2.0
        delta = midpoint * weights - open_values
        required = delta.sum() + friction * np.abs(delta).sum()
        if required <= cash:
            lower = midpoint
        else:
            upper = midpoint
    target_values = lower * weights
    delta = target_values - open_values
    traded = np.abs(delta)
    remaining = cash - (delta.sum() + friction * traded.sum())
    if remaining < 0 or (target_values < 0).any():
        raise RuntimeError('Opening allocation exceeds available capital')
    return target_values, remaining, traded.sum() / open_total, int((traded > 1e-10 * open_total).sum())


def simulate(prices, targets, friction):
    # Reinvestment units suffice: no adjusted level enters a position size.
    at_open = prices['Open'].div(prices['Close'].shift()).loc[targets[0].fill:]
    after_open = prices['Close'].div(prices['Open']).loc[targets[0].fill:]
    by_fill = {target.fill: target for target in targets}
    values = np.zeros(at_open.shape[1])
    cash = 1.0
    last_total = 1.0
    daily_rows = []
    for date, gap, intraday in zip(at_open.index, at_open.to_numpy(), after_open.to_numpy(), strict=True):
        values *= gap
        turnover, trades = 0.0, 0
        if date in by_fill:
            values, cash, turnover, trades = execute_at_open(values, cash, by_fill[date].weights, friction)
        values *= intraday
        close_total = values.sum() + cash
        daily_rows.append((close_total / last_total - 1.0, turnover, trades))
        last_total = close_total
    return pd.DataFrame(daily_rows, index=at_open.index, columns=['return', 'turnover', 'n_trades'])


def metrics(daily_results, bill_returns):
    returns = daily_results['return']
    count = len(returns)
    if count < 2:
        raise ValueError('Each reporting period needs at least two sessions')
    path = np.concatenate(([1.0], np.cumprod(1.0 + returns.to_numpy())))
    excess = returns - bill_returns.reindex(returns.index)
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        'cagr': path[-1] ** (SESSIONS_PER_YEAR / count) - 1.0,
        'ann_vol': vol * annualizer,
        'sharpe': returns.mean() / vol * annualizer if vol > 0 else None,
        'sharpe_excess': excess.mean() / excess_vol * annualizer if excess_vol > 0 else None,
        'max_drawdown': (path / np.maximum.accumulate(path) - 1.0).min(),
        'total_return': path[-1] - 1.0,
        'turnover': daily_results['turnover'].sum() * SESSIONS_PER_YEAR / count,
        'n_trades': int(daily_results['n_trades'].sum()),
    }


def period_metrics(results, bill_returns, split):
    return {
        'is': metrics(results.loc[results.index < split], bill_returns),
        'oos': metrics(results.loc[results.index >= split], bill_returns),
        'full': metrics(results, bill_returns),
    }


def robustness_trials(prices, returns, bill_returns, default, cfg, plan, friction, split):
    before_split = prices.index < split
    sample_prices = prices.loc[before_split]
    sample_returns = returns.loc[before_split]
    sample_bill_returns = bill_returns.loc[before_split]
    sample_plan = [(fill, row) for fill, row in plan if fill < split]
    settings = cfg['robustness']
    cases = [
        (f'lookback_{days}', replace(default, lookback=days)) for days in settings['lookbacks']
    ] + [
        (f'risk_aversion_{gamma:g}', replace(default, risk_aversion=gamma)) for gamma in settings['risk_aversions']
    ] + [('no_transition_shocks', replace(default, transition_shocks=False))]
    multiple = settings['friction_multiple']
    if default in [model for _, model in cases] or len(set(model for _, model in cases)) != len(cases):
        raise ValueError('Robustness must use distinct model settings')
    print('ROBUSTNESS: in-sample only, one input change per run', flush=True)
    state_fits = {}
    for label, model in cases:
        targets = build_targets(sample_returns, sample_plan, model, cfg, state_fits)
        summary = metrics(simulate(sample_prices, targets, friction), sample_bill_returns)
        print(f'  {label}: {json.dumps(summary, allow_nan=False)}', flush=True)

    targets = build_targets(sample_returns, sample_plan, default, cfg, state_fits)
    summary = metrics(simulate(sample_prices, targets, friction * multiple), sample_bill_returns)
    print(f'  friction_{multiple:g}x: {json.dumps(summary, allow_nan=False)}', flush=True)
    return len(cases) + 1, targets


def main():
    cfg = yaml.safe_load((ROOT / 'config.yaml').read_text(encoding='utf-8'))
    start_data, start, split, end = (pd.Timestamp(cfg['dates'][key]) for key in ('data_start', 'start', 'oos_start', 'end'))
    tickers = cfg['universe'] + [cfg['cash_proxy']]
    model = Model(**cfg['model'])
    execution = cfg['execution']
    lag = execution['lag_sessions']
    friction = (execution['cost_bps'] + execution['slippage_bps']) / 10000.0
    multiple = cfg['robustness']['friction_multiple']
    benchmark_weights = pd.Series(cfg['benchmark_weights'], dtype=float).reindex(tickers, fill_value=0.0)
    if (not start_data < start < split <= end or not isinstance(lag, int) or lag < 1
            or len(set(tickers)) != len(tickers) or cfg['state_ticker'] not in cfg['universe']
            or not model.transition_shocks or model.lookback < 30 or model.horizon < 1
            or model.risk_aversion <= 0 or model.prior_days <= 0 or not 0 < model.max_risky_weight <= 1
            or not 0 <= model.mean_shrinkage <= 1 or not 0 <= model.covariance_shrinkage <= 1
            or min(execution['cost_bps'], execution['slippage_bps']) < 0
            or not 0 < friction < friction * multiple < 1
            or set(cfg['benchmark_weights']) - set(tickers) or (benchmark_weights < 0).any()
            or not np.isclose(benchmark_weights.sum(), 1.0, rtol=0, atol=1e-12)):
        raise ValueError('Check dates, universe, model, benchmark weights and execution settings')

    prices, fetched_at = load_prices(tickers, start_data, end)
    print(f'DATA_FETCHED_AT: {fetched_at}')
    print('PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted Open/Close ratios')
    returns = prices['Close'].pct_change(fill_method=None)
    plan = monthly_plan(prices.index, start, end, lag)
    if not any(fill < split for fill, _ in plan) or not any(fill >= split for fill, _ in plan):
        raise ValueError('The split must leave monthly rebalances in both periods')

    cash_proxy = cfg['cash_proxy']
    first_fill = plan[0][0]
    bill_returns = returns[cash_proxy].copy()
    bill_returns.at[first_fill] = prices.at[first_fill, ('Close', cash_proxy)] / prices.at[first_fill, ('Open', cash_proxy)] - 1
    n_alternatives, is_targets = robustness_trials(prices, returns, bill_returns, model, cfg, plan, friction, split)
    # Reuse the pre-split fits and advance rolling windows using information available at each close.
    targets = is_targets + build_targets(returns, [(fill, row) for fill, row in plan if fill >= split], model, cfg, {})
    for target in targets:
        if prices.index.get_loc(target.fill) - prices.index.get_loc(target.signal) != lag:
            raise RuntimeError('Signal and fill do not match the configured session lag')
    official = simulate(prices, targets, friction)
    benchmark_name = ' / '.join(f'{weight:.0%} {ticker}' for ticker, weight in benchmark_weights.items() if weight > 0)
    benchmark_targets = [replace(target, weights=benchmark_weights.to_numpy()) for target in targets]
    benchmark = simulate(prices, benchmark_targets, friction)
    official_periods = period_metrics(official, bill_returns, split)
    benchmark_periods = period_metrics(benchmark, bill_returns, split)
    if min(official_periods['is']['n_trades'], official_periods['oos']['n_trades']) <= 0:
        raise RuntimeError('The official run requires executed fills in both periods')

    print(f"PARAM_COMBOS_TRIED: {n_alternatives + 1}")
    print(f"MODEL_FALLBACKS: {sum(target.pooled_fallback for target in targets)}/{len(targets)} official rebalances")
    print(f'LOOKAHEAD_CHECK signal lag: {lag} session(s); target information ends at signal close, fills use next eligible open')
    print('LOOKAHEAD_CHECK publication: ETF close bars only for forecasts; no macro series or publication vintages')
    print('LOOKAHEAD_CHECK adjustment: adjusted ratios, ex-date actions; fill-day close enters only after execution')
    print('LOOKAHEAD_CHECK IS/OOS: robustness data truncated before split; fixed defaults and trailing-only fits')
    print(f'BENCHMARK: {benchmark_name}, monthly, same fill and cost convention')
    for period in ('is', 'oos', 'full'):
        print(f'{period.upper()}: {json.dumps(official_periods[period], allow_nan=False)}')
        print(f'BENCHMARK_{period.upper()}: {json.dumps(benchmark_periods[period], allow_nan=False)}')
    summary = {
        'strategy': cfg['strategy'],
        'data_range': {'start': str(official.index[0].date()), 'end': str(official.index[-1].date())},
        **official_periods,
        'benchmark': {'name': benchmark_name, **benchmark_periods['full']},
    }
    print('RESULTS_JSON: ' + json.dumps(summary, allow_nan=False))


if __name__ == '__main__':
    signal.alarm(14 * 60)
    with threadpool_limits(limits=1, user_api='blas'):
        main()

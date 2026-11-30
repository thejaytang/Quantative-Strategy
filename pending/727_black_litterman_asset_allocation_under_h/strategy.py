"""727: rolling cross-asset Black-Litterman with a hidden truncation factor.

Paper: Park and Nguyen (2023), https://arxiv.org/abs/2310.12333
Method references (independent implementation):
PyPortfolioOpt (MIT):
  https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py
  https://pyportfolioopt.readthedocs.io/en/latest/BlackLitterman.html
  https://pypi.org/project/pyportfolioopt/
  https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE
Riskfolio-Lib (BSD-3-Clause):
  https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb
  https://pypi.org/project/riskfolio-lib/
  https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt
QuantConnect documentation:
  https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import signal
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import brentq, minimize
import yaml
import yfinance as yf


ROOT = Path(__file__).resolve().parent
SESSIONS_PER_YEAR = 252
HALF_NORMAL_MEAN = np.sqrt(2 / np.pi)
HALF_NORMAL_VAR = 1 - 2 / np.pi
HALF_NORMAL_THIRD = HALF_NORMAL_MEAN * (4 / np.pi - 1)
PRICE_ADJUSTMENT = 'yfinance split-adjusted Open/Close, ex-date cash distributions reinvested at open'


def read_config():
    config = yaml.safe_load((ROOT / 'config.yaml').read_text(encoding='utf-8'))
    dates = [pd.Timestamp(config[name]) for name in ('data_start', 'start', 'oos_start', 'end')]
    if any(first >= second for first, second in zip(dates, dates[1:])):
        raise ValueError('Expected data_start < start < oos_start < end')
    if config['rebalance'] != 'monthly_first_open' or config['signal_lag_sessions'] < 1:
        raise ValueError('Monthly opening rebalances require a positive session lag')
    reference = np.array(list(config['universe'].values()), dtype=float)
    cap = config['model']['max_weight']
    if (reference <= 0).any() or not np.isclose(reference.sum(), 1) or not 1 / len(reference) <= cap <= 1:
        raise ValueError('Invalid reference weights or portfolio cap')
    if config['risk_free_proxy'] in config['universe'] or config['risk_free_proxy'] == config['benchmark']:
        raise ValueError('The cash proxy must be separate from the universe and benchmark')
    return config


def load_prices(config):
    tickers = list(dict.fromkeys([*config['universe'], config['benchmark'], config['risk_free_proxy']]))
    start = pd.Timestamp(config['data_start'])
    end = pd.Timestamp(config['end'])
    cache_dir = ROOT / 'data_cache'
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha256(json.dumps([tickers, str(start), str(end)]).encode()).hexdigest()[:16]
    path = cache_dir / f'yahoo_daily_actions_v1_{key}.csv'
    from_cache = path.is_file()
    if from_cache:
        with path.open(encoding='utf-8') as file:
            fetched_at = file.readline().strip()
            datetime.fromisoformat(fetched_at)
            prices = pd.read_csv(file, header=[0, 1], index_col=0, parse_dates=True)
    else:
        # Keep yfinance's temporary transport state out of the persistent CSV cache.
        with TemporaryDirectory(dir=cache_dir) as transport_dir:
            yf.set_tz_cache_location(transport_dir)
            prices = yf.download(
                tickers, start=start, end=end + pd.Timedelta(days=1), interval='1d',
                auto_adjust=False, actions=True, repair=False, keepna=True,
                group_by='column', threads=False, progress=False, timeout=10,
            )
        fetched_at = datetime.now(timezone.utc).isoformat(timespec='seconds')
        if prices is None or prices.empty:
            raise RuntimeError('Yahoo Finance returned no observations')
        extra = pd.MultiIndex.from_product([['Capital Gains'], tickers])
        prices = prices.reindex(columns=prices.columns.union(extra), fill_value=0.0)
        fields = ['Open', 'Close', 'Dividends', 'Capital Gains', 'Stock Splits']
        prices = prices.reindex(columns=pd.MultiIndex.from_product([fields, tickers]))

    prices = prices.loc[start:end]
    if (prices.empty or not prices.index.is_unique or not prices.index.is_monotonic_increasing
            or not np.isfinite(prices.to_numpy()).all()
            or (prices[['Open', 'Close']] <= 0).any().any()
            or (prices[['Dividends', 'Capital Gains', 'Stock Splits']] < 0).any().any()
            or not all(pd.Timestamp(config[name]) in prices.index for name in ('start', 'oos_start', 'end'))):
        raise RuntimeError('Incomplete common calendar or invalid Yahoo Finance prices/actions')
    if not from_cache:
        with NamedTemporaryFile(mode='w', dir=cache_dir, encoding='utf-8', delete=False) as file:
            temporary_path = Path(file.name)
            try:
                file.write(f'{fetched_at}\n')
                prices.to_csv(file)
                file.flush()
                temporary_path.replace(path)
            finally:
                temporary_path.unlink(missing_ok=True)
    return prices, fetched_at


def price_factors(prices):
    opening, closing = prices['Open'], prices['Close']
    distributions = prices['Dividends'] + prices['Capital Gains']
    return (opening + distributions) / closing.shift(), closing / opening


def posterior_moments(excess_returns, views, reference, model):
    centered = excess_returns - excess_returns.mean(axis=0)
    sample_cov = centered.T @ centered / (len(centered) - 1)
    shrink = model['covariance_shrinkage']
    covariance = (1 - shrink) * sample_cov + shrink * np.diag(sample_cov.diagonal())
    chol = np.linalg.cholesky(covariance)

    # The third central moment tensor of a single half-normal factor has rank one.
    # Find its leading whitened direction and shrink the projected sample moment.
    factor_load = np.zeros(len(reference))
    if model['skew_moment_shrinkage'] > 0:
        whitened = solve_triangular(chol, centered.T, lower=True).T
        tensor = np.einsum('ti,tj,tk->ijk', whitened, whitened, whitened, optimize=True)
        directions, _, _ = np.linalg.svd(tensor.reshape(len(reference), -1), full_matrices=False)
        direction = directions[:, 0]
        moment = np.mean((whitened @ direction) ** 3) * model['skew_moment_shrinkage']
        limit = np.sqrt(model['max_skew_variance_share'] / HALF_NORMAL_VAR)
        amplitude = np.clip(np.cbrt(moment / HALF_NORMAL_THIRD), -limit, limit)
        factor_load = amplitude * (chol @ direction)

    # R | M = M + b (|Z| - E|Z|) + Gaussian residual. Its dispersion matrix
    # is the residual covariance plus bb'. Its actual covariance is covariance above.
    dispersion = covariance + (1 - HALF_NORMAL_VAR) * np.outer(factor_load, factor_load)
    prior_mean = model['equilibrium_risk_aversion'] * dispersion @ reference
    prior_uncertainty = model['tau'] * dispersion
    view_uncertainty = model['view_variance_multiplier'] * np.diag(prior_uncertainty.diagonal())
    # The view matrix is the identity, one independent absolute view per ETF.
    gain = cho_solve(cho_factor(prior_uncertainty + view_uncertainty), prior_uncertainty).T
    posterior_mean = prior_mean + gain @ (views - prior_mean)
    mean_uncertainty = prior_uncertainty - gain @ prior_uncertainty
    predictive_covariance = covariance + (mean_uncertainty + mean_uncertainty.T) / 2
    return posterior_mean, predictive_covariance, factor_load


def target_weights(excess_returns, views, reference, model):
    mean, covariance, factor_load = posterior_moments(excess_returns, views, reference, model)
    annual_mean = SESSIONS_PER_YEAR * mean
    risk = SESSIONS_PER_YEAR * model['portfolio_risk_aversion'] * covariance
    reference_vol = np.sqrt(reference @ covariance @ reference)
    # The normalized downside third moment is convex on the long-only simplex.
    negative_load = -(HALF_NORMAL_THIRD ** (1 / 3)) * factor_load / reference_vol
    penalty = model['downside_skew_penalty']

    def loss(weights):
        risk_gradient = risk @ weights
        downside = max(0.0, negative_load @ weights)
        value = 0.5 * (weights @ risk_gradient) - annual_mean @ weights + penalty * downside**3
        gradient = risk_gradient - annual_mean + 3 * penalty * downside**2 * negative_load
        return value, gradient

    uniform = np.full(len(reference), 1 / len(reference))
    total_weight = {'type': 'eq', 'fun': lambda w: w.sum() - 1, 'jac': lambda w: np.ones_like(w)}
    result = minimize(
        loss, uniform, jac=True, method='SLSQP', bounds=[(0, model['max_weight'])] * len(reference),
        constraints=total_weight, options={'ftol': 1e-12, 'maxiter': 100},
    )
    if not result.success or abs(result.x.sum() - 1) > 1e-8:
        raise RuntimeError(f'Weight optimization failed: {result.message}')
    return result.x


def make_targets(daily_returns, config, model):
    tickers = list(config['universe'])
    reference = np.array(list(config['universe'].values()))
    cash_proxy = daily_returns[config['risk_free_proxy']]
    asset_returns = daily_returns[tickers]
    excess = asset_returns.sub(cash_proxy, axis=0)
    log_relative = np.log1p(asset_returns).sub(np.log1p(cash_proxy), axis=0)
    views = np.expm1(log_relative.rolling(model['momentum_lookback_sessions']).mean())
    index = daily_returns.index
    months = index.to_period('M')
    first_sessions = np.flatnonzero(np.r_[False, months[1:] != months[:-1]])
    targets = {}
    risk_window = model['risk_lookback_sessions']
    lag = config['signal_lag_sessions']
    for fill_at in first_sessions:
        fill_day = index[fill_at]
        if fill_day < pd.Timestamp(config['start']):
            continue
        signal_at = fill_at - lag
        if signal_at < max(risk_window, model['momentum_lookback_sessions']):
            raise RuntimeError('Insufficient warmup before the opening rebalance')
        history = excess.iloc[signal_at - risk_window + 1:signal_at + 1].to_numpy()
        targets[fill_day] = target_weights(history, views.iloc[signal_at].to_numpy(), reference, model)
    return targets


def rebalance(positions, cash, weights, friction):
    opening_value = positions.sum() + cash

    def outlay(scale):
        traded = np.abs(scale * weights - positions).sum()
        return scale * weights.sum() + friction * traded - opening_value

    # The equation is strictly increasing for friction below 100%.
    scale = brentq(outlay, 0, 2 * opening_value, xtol=opening_value * 1e-14)
    new_positions = scale * (1 - 1e-12) * weights
    amounts = np.abs(new_positions - positions)
    gross = amounts.sum()
    remainder = opening_value - new_positions.sum() - friction * gross
    if remainder < 0 or (new_positions < 0).any():
        raise RuntimeError('Opening rebalance violated cash or long-only constraints')
    return new_positions, remainder, gross / opening_value, int((amounts > opening_value * 1e-10).sum())


def simulate(overnight, intraday, targets, friction):
    if not 0 <= friction < 1:
        raise ValueError('Invalid combined costs and slippage')
    positions = np.zeros(overnight.shape[1])
    cash = previous_value = 1.0
    history = []
    for day, opening_factor, intraday_factor in zip(overnight.index, overnight.to_numpy(), intraday.to_numpy()):
        positions *= opening_factor
        turnover = trade_count = 0
        if day in targets:
            positions, cash, turnover, trade_count = rebalance(positions, cash, targets[day], friction)
        positions *= intraday_factor
        closing_value = cash + positions.sum()
        history.append((closing_value / previous_value - 1, turnover, trade_count, cash))
        previous_value = closing_value
    return pd.DataFrame(history, index=overnight.index, columns=['return', 'turnover', 'n_trades', 'cash'])


def metrics(daily_results, cash_reference):
    returns = daily_results['return']
    excess = returns - cash_reference.loc[returns.index]
    growth = np.r_[1.0, (1 + returns).cumprod().to_numpy()]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    return {
        'cagr': float(growth[-1] ** (SESSIONS_PER_YEAR / len(returns)) - 1),
        'ann_vol': float(vol * np.sqrt(SESSIONS_PER_YEAR)),
        'sharpe': float(np.sqrt(SESSIONS_PER_YEAR) * returns.mean() / vol) if vol else 0.0,
        'sharpe_excess': float(np.sqrt(SESSIONS_PER_YEAR) * excess.mean() / excess_vol) if excess_vol else 0.0,
        'max_drawdown': float(np.min(growth / np.maximum.accumulate(growth) - 1)),
        'total_return': float(growth[-1] - 1),
        'turnover': float(daily_results['turnover'].mean() * SESSIONS_PER_YEAR),
        'n_trades': int(daily_results['n_trades'].sum()),
    }


def run_strategy(overnight, intraday, config, model, friction):
    targets = make_targets(overnight * intraday - 1, config, model)
    tickers = list(config['universe'])
    start = config['start']
    daily = simulate(overnight.loc[start:, tickers], intraday.loc[start:, tickers], targets, friction)
    return daily, targets


def check_look_ahead(prices, overnight, intraday, config, friction, daily, targets, is_daily):
    pd.testing.assert_frame_equal(daily.loc[is_daily.index], is_daily)
    # Change only one fill day's closing quotes. Test the targets and the opening trade.
    probe_day = next(day for day in list(targets)[1:] if day in is_daily.index)
    changed_prices = prices.loc[:probe_day].copy()
    changed_prices.loc[probe_day, 'Close'] *= 1.5
    altered_open, altered_intraday = price_factors(changed_prices)
    altered, altered_targets = run_strategy(altered_open, altered_intraday, config, config['model'], friction)
    np.testing.assert_array_equal(altered_open.loc[probe_day], overnight.loc[probe_day])
    np.testing.assert_array_equal(altered_targets[probe_day], targets[probe_day])
    pd.testing.assert_series_equal(altered.loc[probe_day].drop('return'), daily.loc[probe_day].drop('return'))
    # A later split rescales prices and per-unit distributions equally before its effective date.
    scaled_prices = prices.loc[:probe_day].copy()
    for index, ticker in enumerate(prices['Close'].columns, start=2):
        for field in ('Open', 'Close', 'Dividends', 'Capital Gains'):
            scaled_prices.loc[:, (field, ticker)] *= index
    scaled_open, scaled_intraday = price_factors(scaled_prices)
    np.testing.assert_allclose(scaled_open, overnight.loc[:probe_day], rtol=1e-12)
    np.testing.assert_allclose(scaled_intraday, intraday.loc[:probe_day], rtol=1e-12)
    ratios = prices['Open'] / prices['Close'].shift()
    splits = prices['Stock Splits']
    if ((ratios.gt(1.5) | ratios.lt(2 / 3)) & splits.ne(0)).any().any():
        raise RuntimeError('Discontinuous quotes around a reported split')
    print('LOOK_AHEAD_CHECK: lag and fill-day close perturbation passed; close data enters after the session; '
          'ex-date distributions credit pre-open exposure; split scaling and IS prefix checks passed')


def main():
    config = read_config()
    model = config['model']
    friction = (config['cost_bps'] + config['slippage_bps']) / 10_000
    prices, fetched_at = load_prices(config)
    print(f'DATA_FETCHED_AT: {fetched_at}')
    print(f'PRICE_ADJUSTMENT: {PRICE_ADJUSTMENT}')
    overnight, intraday = price_factors(prices)
    start, cutoff = pd.Timestamp(config['start']), pd.Timestamp(config['oos_start'])
    cash_proxy = config['risk_free_proxy']
    cash_reference = (overnight[cash_proxy] * intraday[cash_proxy] - 1).loc[start:].copy()
    cash_reference.loc[start] = intraday.loc[start, cash_proxy] - 1
    is_open, is_intraday = price_factors(prices.loc[prices.index < cutoff])
    is_daily, is_targets = run_strategy(is_open, is_intraday, config, model, friction)
    if not is_targets or not is_daily['n_trades'].any():
        raise RuntimeError('The default in-sample run generated no trades')

    robust = config['robustness']
    variants = [
        (f'{name}={value:g}', {**model, name: value}, friction)
        for name, values in (('view_variance_multiplier', robust['view_variance_multipliers']),
                             ('downside_skew_penalty', robust['downside_skew_penalties']))
        for value in values if value != model[name]
    ]
    if robust['gaussian_instead'] and model['skew_moment_shrinkage'] > 0:
        variants.append(('gaussian_instead', {**model, 'skew_moment_shrinkage': 0.0}, friction))
    multiplier = robust['friction_multiplier']
    if multiplier != 1 and friction != 0:
        variants.append((f'friction_x{multiplier:g}', model, friction * multiplier))
    print('ROBUSTNESS (IS only; fixed default): ' + json.dumps(metrics(is_daily, cash_reference), allow_nan=False))
    tried = {json.dumps([model, friction], sort_keys=True)}
    for name, variant, variant_friction in variants:
        signature = json.dumps([variant, variant_friction], sort_keys=True)
        if signature in tried:
            continue
        variant_daily, _ = run_strategy(is_open, is_intraday, config, variant, variant_friction)
        tried.add(signature)
        print(f'ROBUSTNESS ({name}): ' + json.dumps(metrics(variant_daily, cash_reference), allow_nan=False))

    daily, targets = run_strategy(overnight, intraday, config, model, friction)
    check_look_ahead(prices, overnight, intraday, config, friction, daily, targets, is_daily)
    if not daily.loc[cutoff:, 'n_trades'].any():
        raise RuntimeError('The default out-of-sample run generated no trades')
    benchmark = config['benchmark']
    benchmark_daily = simulate(overnight.loc[start:, [benchmark]], intraday.loc[start:, [benchmark]],
                               {start: np.ones(1)}, friction)

    def periods(results):
        return {
            'is': metrics(results.loc[results.index < cutoff], cash_reference),
            'oos': metrics(results.loc[cutoff:], cash_reference),
            'full': metrics(results, cash_reference),
        }

    performance = periods(daily)
    benchmark_performance = periods(benchmark_daily)
    for period in ('is', 'oos', 'full'):
        print(f'{period.upper()}: ' + json.dumps(performance[period], allow_nan=False))
        print(f'BENCHMARK {benchmark} {period.upper()}: ' + json.dumps(benchmark_performance[period], allow_nan=False))
    print(f'PARAM_COMBOS_TRIED: {len(tried)}')
    results = {
        'strategy': config['strategy'],
        'data_range': [str(daily.index[0].date()), str(daily.index[-1].date())],
        **performance,
        'benchmark': {'ticker': benchmark, **benchmark_performance['full'], **benchmark_performance},
    }
    print('RESULTS_JSON: ' + json.dumps(results, allow_nan=False))


if __name__ == '__main__':
    signal.alarm(14 * 60)
    main()

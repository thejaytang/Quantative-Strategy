"""Two-parameter SPY trend allocation with an AR(1) innovation and hysteresis.

Paper: Optimal two-parameter portfolio management strategy with transaction costs
(Chutian Ma and Paul Smith, 2024), arXiv perpetual non-exclusive license.
https://arxiv.org/abs/2411.07949
https://arxiv.org/html/2411.07949v2

Research references, used for ideas only:
pysystemtrade's position buffer, GPL-3.0.
https://github.com/pst-group/pysystemtrade/blob/develop/systems/accounts/account_buffering_subsystem.py
https://github.com/pst-group/pysystemtrade/blob/develop/systems/buffering.py
statsmodels AutoReg, BSD-3-Clause.
https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/ar_model.py
https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html
https://pypi.org/project/statsmodels/

Data source: Yahoo Finance (finance.yahoo.com via yfinance, Apache-2.0).
https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt
Distribution adjustment convention: Yahoo Finance Help.
https://help.yahoo.com/kb/finance-for-web/adjusted-close-sln28256.html
"""

import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np
import pandas as pd
import yaml


SESSIONS_PER_YEAR = 252


# --- DATA FETCH (network) ---
def download_missing(paths, cache_dir, start, end):
    import yfinance as yf

    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()
    # Keep yfinance's temporary session and timezone state out of the CSV snapshots.
    with TemporaryDirectory(dir=cache_dir) as yf_cache:
        yf.set_tz_cache_location(yf_cache)
        yf.config.debug.hide_exceptions = False
        for symbol, path in paths.items():
            raw = yf.Ticker(symbol).history(
                start=start, end=end_exclusive, interval='1d', auto_adjust=False,
                actions=True, repair=False, keepna=True, timeout=20,
            )
            if raw.empty:
                raise RuntimeError(f'Yahoo Finance returned no daily bars for {symbol}')
            fetched_at = datetime.now(timezone.utc).isoformat(timespec='seconds')
            payload = raw.to_csv(lineterminator='\n').encode('utf-8')
            with NamedTemporaryFile(dir=cache_dir, suffix='.tmp', delete=False) as pending:
                temporary = Path(pending.name)
                try:
                    pending.write(f'# fetched_at={fetched_at}\n'.encode('ascii') + payload)
                    pending.close()
                    temporary.replace(path)
                finally:
                    temporary.unlink(missing_ok=True)


def fetch_data(universe, start, end):
    """Return the untouched yfinance tables and the date of the oldest snapshot."""
    cache_dir = Path('data_cache')
    cache_dir.mkdir(exist_ok=True)
    paths = {}
    for symbol in universe.values():
        if not symbol.isascii() or not symbol.isalpha() or not symbol.isupper():
            raise ValueError(f'Expected an uppercase US ETF symbol: {symbol!r}')
        paths[symbol] = cache_dir / f'{symbol}_{start}_{end}_daily_raw.csv'
    missing = {symbol: path for symbol, path in paths.items() if not path.exists()}
    if missing:
        download_missing(missing, cache_dir, start, end)

    tables = {}
    timestamps = []
    for role, symbol in universe.items():
        path = paths[symbol]
        header, separator, payload = path.read_bytes().partition(b'\n')
        if not separator or not header.startswith(b'# fetched_at='):
            raise ValueError(f'Missing fetch timestamp in {path}')
        timestamps.append(datetime.fromisoformat(header.removeprefix(b'# fetched_at=').decode('ascii')))
        tables[role] = pd.read_csv(BytesIO(payload), index_col='Date')

    return tables, min(timestamps).isoformat(timespec='seconds')
# --- END DATA FETCH ---


def adjusted_bars(raw):
    # The CSV retains New York timestamps. Use the market's calendar labels.
    dates = pd.to_datetime(raw.index.astype(str).str.slice(stop=10), format='%Y-%m-%d')
    if not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError('Daily bars must have unique and increasing market dates')
    prices = raw[['Open', 'Close']].astype(float)
    if prices.empty or not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise ValueError('Daily prices must be present, finite and positive')
    # Yahoo's unadjusted OHLC is split-adjusted. Chain the distribution multiplier
    # forward using the known ex-date amount and the preceding session's close.
    distributions = raw['Dividends'] + raw.get('Capital Gains', 0.0)
    if not np.isfinite(distributions).all() or (distributions < 0).any():
        raise ValueError('Distribution amounts must be finite and nonnegative')
    multiplier = 1 - distributions / prices['Close'].shift(1)
    multiplier.iloc[0] = 1.0
    if (multiplier <= 0).any():
        raise ValueError('Distribution must be less than the preceding close')
    factor = multiplier.cumprod().rdiv(1.0)
    return pd.DataFrame({
        'open': (prices['Open'] * factor).to_numpy(),
        'close': (prices['Close'] * factor).to_numpy(),
    }, index=dates)


def trend_score(close, horizons, volatility_sessions):
    log_close = np.log(close)
    volatility = log_close.diff().rolling(volatility_sessions).std().shift(1)
    volatility = volatility.where(volatility > 0)
    scaled_trends = [log_close.diff(sessions) / (volatility * np.sqrt(sessions))
                     for sessions in horizons]
    # Arithmetic on aligned series leaves the warm-up incomplete until all horizons exist.
    return sum(scaled_trends) / len(scaled_trends)


def calibrated_scores(trend, calibration_end):
    """Fit the AR(1) and both scales using only the pre-backtest window."""
    lagged_trend = trend.shift(1)
    fit = pd.DataFrame({'trend': trend, 'lagged': lagged_trend}).loc[:calibration_end].dropna()
    if len(fit) < SESSIONS_PER_YEAR:
        raise ValueError('AR(1) calibration needs at least 252 complete pairs')
    predictors = np.column_stack([np.ones(len(fit)), fit['lagged'].to_numpy()])
    intercept, coefficient = np.linalg.lstsq(predictors, fit['trend'].to_numpy(), rcond=None)[0]
    residual_scale = (fit['trend'] - intercept - coefficient * fit['lagged']).std()
    trend_scale = fit['trend'].std()
    if min(residual_scale, trend_scale) <= 0:
        raise ValueError('Calibration scores need positive dispersion')

    innovation = (trend - intercept - coefficient * lagged_trend) / residual_scale
    raw_trend = (trend - fit['trend'].mean()) / trend_scale
    return innovation, raw_trend


def desired_positions(score, alpha, threshold, lag):
    if not 0 <= alpha < 1 or not threshold > 0:
        raise ValueError('Expected 0 <= alpha < 1 and a strictly positive band')
    # Equation (3) with zero initial state. The input starts before the first scored fill.
    scale = np.sqrt(1 - alpha**2)
    filtered = 0.0
    position = 0
    positions = []
    for value in score:
        filtered = alpha * filtered + scale * value
        if filtered >= threshold:
            position = 1
        elif filtered <= -threshold:
            position = 0
        positions.append(position)

    return pd.Series(positions, index=score.index).shift(lag, fill_value=0)


def simulate(bars, positions, costs_bps, slippage_bps):
    fee = costs_bps / 10_000
    slip = slippage_bps / 10_000
    if not 0 <= fee < 1 or not 0 <= slip < 1:
        raise ValueError('Each cost must be nonnegative and below 10,000 bps')

    cash = 1.0
    units = 0.0
    previous_close_value = cash
    records = []
    for open_price, close_price, desired in zip(bars['open'], bars['close'], positions, strict=True):
        traded = 0.0
        open_value = cash + units * open_price
        if desired == 1 and units == 0:
            fill_price = open_price * (1 + slip)
            units = cash / (fill_price * (1 + fee))
            cash = 0.0
            traded = units * open_price
        elif desired == 0 and units > 0:
            fill_price = open_price * (1 - slip)
            cash = units * fill_price * (1 - fee)
            traded = units * open_price
            units = 0.0

        close_value = cash + units * close_price
        records.append((close_value / previous_close_value - 1, traded / open_value, traded > 0))
        previous_close_value = close_value

    return pd.DataFrame(records, index=bars.index, columns=['return', 'turnover', 'trade'])


def metrics(daily_results, cash_proxy_return):
    daily_return = daily_results['return']
    excess = daily_return - cash_proxy_return.loc[daily_return.index]
    path = (1 + daily_return).cumprod()
    peak = path.cummax().clip(lower=1.0)
    ending_value = float(path.iloc[-1])
    volatility = float(daily_return.std())
    excess_volatility = float(excess.std())
    annualizer = np.sqrt(SESSIONS_PER_YEAR)
    return {
        'cagr': ending_value ** (SESSIONS_PER_YEAR / len(path)) - 1,
        'ann_vol': volatility * annualizer,
        'sharpe': float(daily_return.mean()) / volatility * annualizer if volatility else None,
        'sharpe_excess': float(excess.mean()) / excess_volatility * annualizer if excess_volatility else None,
        'max_drawdown': float((path / peak - 1).min()),
        'total_return': ending_value - 1,
        'turnover': float(daily_results['turnover'].mean()) * SESSIONS_PER_YEAR,
        'n_trades': int(daily_results['trade'].sum()),
    }


def period_metrics(daily_results, cash_proxy_return, is_end):
    is_day = daily_results.index <= is_end
    return {
        'is': metrics(daily_results.loc[is_day], cash_proxy_return),
        'oos': metrics(daily_results.loc[~is_day], cash_proxy_return),
        'full': metrics(daily_results, cash_proxy_return),
    }


def run_robustness(bars, score, raw_trend, cash_proxy_return, config):
    """Evaluate the prescribed variants using data through the IS boundary only."""
    alpha = config['signal']['alpha']
    threshold = config['signal']['threshold']
    lag = config['execution']['lag_sessions']
    costs = config['execution']['costs_bps']
    slip = config['execution']['slippage_bps']
    checks = config['robustness']
    variants = [
        (f'threshold={value:g}', score, alpha, value, costs, slip)
        for value in checks['thresholds']
    ] + [
        (f'alpha={value:g}', score, value, threshold, costs, slip)
        for value in checks['alphas']
    ]
    multiplier = checks['higher_cost_multiplier']
    variants.extend([
        (f'costs_and_slippage_x{multiplier:g}', score, alpha, threshold, costs * multiplier, slip * multiplier),
        ('unwhitened_trend', raw_trend, alpha, threshold, costs, slip),
    ])

    print('ROBUSTNESS (IS ONLY)')
    for label, variant_score, weight, band, variant_costs, variant_slip in variants:
        positions = desired_positions(variant_score, weight, band, lag).reindex(bars.index)
        daily_results = simulate(bars, positions, variant_costs, variant_slip)
        print(f'{label} {json.dumps(metrics(daily_results, cash_proxy_return), allow_nan=False)}')
    return len(variants)


def main():
    with Path('config.yaml').open(encoding='utf-8') as config_file:
        config = yaml.safe_load(config_file)

    dates = config['dates']
    data_start, calibration_end, start, is_end, end = (
        pd.Timestamp(dates[key]) for key in ('data_start', 'calibration_end', 'start', 'is_end', 'end')
    )
    lag = config['execution']['lag_sessions']
    if type(lag) is not int or lag < 1:
        raise ValueError('Execution lag must be a positive number of trading sessions')
    if not data_start < calibration_end < start < is_end < end:
        raise ValueError('Expected disjoint calibration and evaluation windows with an interior IS split')

    tables, fetched_at = fetch_data(config['universe'], data_start.date().isoformat(), end.date().isoformat())
    spy = adjusted_bars(tables['risk_asset'])
    proxy = adjusted_bars(tables['cash_proxy'])
    bars = spy.loc[start:end]
    for window in (bars.loc[:is_end], bars.loc[bars.index > is_end]):
        if len(window) < 2:
            raise ValueError('Each evaluation interval needs at least two sessions')
    if bars.index[0] > start + pd.Timedelta(days=7) or bars.index[-1] < end - pd.Timedelta(days=7):
        raise ValueError('Yahoo Finance returned incomplete SPY coverage at the evaluation endpoints')
    first_row = spy.index.get_loc(bars.index[0])
    if first_row == 0:
        raise ValueError('The evaluation window needs a preceding SPY session')
    preceding_session = spy.index[first_row - 1]
    proxy_close = proxy['close'].loc[preceding_session:bars.index[-1]]
    if not proxy_close.index.equals(bars.index.insert(0, preceding_session)):
        raise ValueError('SPY and BIL must have matching sessions across the evaluation window')
    proxy_return = proxy_close.pct_change(fill_method=None).iloc[1:]

    signal = config['signal']
    trend = trend_score(spy['close'], signal['momentum_sessions'], signal['volatility_sessions'])
    score, raw_trend = calibrated_scores(trend, calibration_end)
    # Begin forming signals after calibration. A longer lag still starts in cash.
    score = score.loc[score.index > calibration_end]
    raw_trend = raw_trend.reindex(score.index)
    if not np.isfinite(score.to_numpy()).all() or not np.isfinite(raw_trend.to_numpy()).all():
        raise ValueError('Trend features must be complete and finite after calibration')

    print(f'DATA_FETCHED_AT: {fetched_at}')
    print('PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward total-return factor from ex-date payouts and prior close')
    trials = run_robustness(bars.loc[:is_end], score.loc[:is_end], raw_trend.loc[:is_end],
                            proxy_return.loc[:is_end], config)

    positions = desired_positions(score, signal['alpha'], signal['threshold'], lag).reindex(bars.index)
    costs = config['execution']['costs_bps']
    slip = config['execution']['slippage_bps']
    daily_results = simulate(bars, positions, costs, slip)
    if not daily_results['trade'].any():
        raise RuntimeError('The configured strategy made no simulated fills')
    strategy_metrics = period_metrics(daily_results, proxy_return, is_end)
    benchmark_results = simulate(bars, pd.Series(1, index=bars.index), costs, slip)
    benchmark_metrics = period_metrics(benchmark_results, proxy_return, is_end)
    benchmark_name = f"{config['universe']['risk_asset']} buy & hold"
    data_range = f'{bars.index[0].date()} to {bars.index[-1].date()}'

    print(f'PARAM_COMBOS_TRIED: {trials + 1}')
    for label, periods in (('Strategy', strategy_metrics), (benchmark_name, benchmark_metrics)):
        for period, row in periods.items():
            print(f'{label} {period.upper()} {json.dumps(row, allow_nan=False)}')
    results = {
        'strategy': config['strategy'],
        'data_range': data_range,
        **strategy_metrics,
        'benchmark': {'name': benchmark_name, **benchmark_metrics['full'], **benchmark_metrics},
    }
    print('RESULTS_JSON: ' + json.dumps(results, allow_nan=False))


if __name__ == '__main__':
    main()

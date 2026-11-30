"""Monthly crude oil forecast using APT-inspired factors and quantile regression.

Paper (CC BY-SA 4.0): Econometric Model Using Arbitrage Pricing Theory and
Quantile Regression to Estimate the Risk Factors Driving Crude Oil Returns.
Sarit Maitra, Vivek Mishra, Sukanya Kundu, Manav Chopra (2023).
https://arxiv.org/abs/2309.13096
https://arxiv.org/pdf/2309.13096

Open-source references, consulted without copying source:
statsmodels quantile regression notebook (BSD-3-Clause)
https://www.statsmodels.org/stable/examples/notebooks/generated/quantile_regression.html
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt
scikit-learn quantile regression example and estimator (BSD-3-Clause)
https://scikit-learn.org/stable/auto_examples/linear_model/plot_quantile_regression.html
https://github.com/scikit-learn/scikit-learn/blob/main/COPYING

Data source: Yahoo Finance via yfinance and https://fred.stlouisfed.org/graph/fredgraph.csv
"""

import json
import signal
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import QuantileRegressor
from sklearn.preprocessing import StandardScaler


# --- DATA FETCH (network) ---
def download_yahoo(ticker, start, end, cache_dir):
    from urllib.parse import urlsplit

    import yfinance as yf
    from curl_cffi.requests import Session
    from curl_cffi.requests.exceptions import ConnectionError

    class YahooFinanceSession(Session):
        def request(self, method, url, **kwargs):
            destination = urlsplit(url)
            if destination.scheme != 'https' or destination.hostname not in {
                'finance.yahoo.com', 'query1.finance.yahoo.com', 'query2.finance.yahoo.com',
            }:
                raise ConnectionError(f'Yahoo Finance host restriction blocked {destination.hostname}')
            kwargs['allow_redirects'] = False
            return super().request(method, url, **kwargs)

    yf.set_tz_cache_location(str(cache_dir / 'yfinance'))
    with YahooFinanceSession(impersonate='chrome') as session:
        table = yf.download(
            ticker, start=start, end=end, auto_adjust=True, actions=True,
            multi_level_index=False, progress=False, threads=False, timeout=12, session=session,
        )
    if table is None or table.empty or 'Close' not in table or table['Close'].isna().all():
        raise RuntimeError(f'Yahoo Finance returned no prices for {ticker}')
    # The raw yfinance return value is a DataFrame. Preserve its first CSV serialization.
    return table.to_csv(lineterminator='\n').encode('utf-8')


def download_fred(series, start, end):
    import requests

    response = requests.get(
        'https://fred.stlouisfed.org/graph/fredgraph.csv',
        params={'id': series, 'cosd': start, 'coed': end},
        timeout=(8, 20), allow_redirects=False,
    )
    response.raise_for_status()
    if response.status_code != 200 or series.encode('ascii') not in response.content.split(b'\n', 1)[0]:
        raise RuntimeError(f'FRED returned a non-CSV response for {series}')
    return response.content


def load_data(config):
    """Return raw source tables, keyed by symbol, plus their latest fetch time."""
    from tempfile import NamedTemporaryFile

    cache_dir = Path('data_cache')
    cache_dir.mkdir(exist_ok=True)
    start = pd.Timestamp(config['dates']['warmup_start']).date().isoformat()
    end = pd.Timestamp(config['dates']['end'])
    yahoo_end = (end + pd.Timedelta(days=1)).date().isoformat()
    fred_end = end.date().isoformat()
    universe = config['universe']
    sources = [(symbol, 'yahoo') for role, symbol in universe.items() if role != 'fred']
    sources += [(series, 'fred') for series in universe['fred'].values()]
    tables = {}
    fetch_times = []
    for symbol, source in dict.fromkeys(sources):
        if not symbol.lstrip('^').isascii() or not symbol.lstrip('^').isalnum():
            raise ValueError(f'Unsupported source symbol: {symbol}')
        path = cache_dir / f'{source}_{symbol}_{start}_{fred_end}.csv'
        if path.exists():
            metadata, raw = path.read_bytes().split(b'\n', 1)
            if not metadata.startswith(b'# fetched_at='):
                raise ValueError(f'Missing fetch timestamp in {path}')
            fetched_at = datetime.fromisoformat(metadata.removeprefix(b'# fetched_at=').decode('ascii'))
        else:
            if source == 'yahoo':
                raw = download_yahoo(symbol, start, yahoo_end, cache_dir)
            else:
                raw = download_fred(symbol, start, fred_end)
            fetched_at = datetime.now(timezone.utc)
            with NamedTemporaryFile(dir=cache_dir, suffix='.tmp', delete=False) as pending:
                pending.write(f'# fetched_at={fetched_at.isoformat()}\n'.encode('ascii') + raw)
            Path(pending.name).replace(path)
        tables[symbol] = pd.read_csv(
            BytesIO(raw), index_col=0, parse_dates=[0], na_values='.',
        )
        fetch_times.append(fetched_at)
    return tables, max(fetch_times).isoformat()
# --- END DATA FETCH ---


def market_inputs(tables, config, end):
    universe = config['universe']
    bars = {role: tables[ticker].loc[:end] for role, ticker in universe.items() if role != 'fred'}
    sessions = bars['oil'].index
    if len(sessions) == 0 or not sessions.equals(bars['market'].index):
        raise ValueError('Missing USO sessions or mismatch with the SPY calendar')

    prices = pd.concat({role: table['Close'].reindex(sessions) for role, table in bars.items()}, axis=1)
    for role in ('oil', 'risk_free'):
        prices[f'{role}_open'] = bars[role]['Open'].reindex(sessions)
    if not np.isfinite(prices).to_numpy().all() or not prices.gt(0).to_numpy().all():
        raise ValueError('Missing, non-finite, or non-positive market data in the price sample')

    # Daily VIX can close after ETFs. Only past session closes enter its factor.
    signal_prices = prices.copy()
    signal_prices['volatility'] = prices['volatility'].shift(
        config['availability']['volatility_lag_sessions'],
    )
    return prices, signal_prices


def treasury_inputs(tables, config, signal_dates, end):
    roles = config['universe']['fred']
    values = pd.concat({role: tables[series].loc[:end, series] for role, series in roles.items()}, axis=1)
    spread = values['long_yield'] - values['short_yield']
    availability = config['availability']
    delay = pd.Timedelta(days=availability['fred_lag_days'])
    tolerance = pd.Timedelta(days=availability['fred_max_age_days']) - delay
    factors = {}
    for name, series in {'curve': spread, 'inflation': values['breakeven']}.items():
        known = series.dropna()
        known.index = known.index + delay
        factors[name] = known.reindex(signal_dates, method='ffill', tolerance=tolerance)
    return pd.DataFrame(factors, index=signal_dates)


def research_inputs(tables, config, end):
    """Build forward labels and their maturity dates separately from predictors."""
    prices, signal_prices = market_inputs(tables, config, end)
    sessions = prices.index
    months = sessions.to_period('M')
    signal_dates = sessions[~months.duplicated()]
    monthly_prices = np.log(signal_prices.loc[signal_dates])
    monthly_changes = monthly_prices.diff()
    rates = treasury_inputs(tables, config, signal_dates, end).diff()
    features = pd.DataFrame({
        'equity_excess': monthly_changes['market'] - monthly_changes['risk_free'],
        'industrial_relative': monthly_changes['industrials'] - monthly_changes['market'],
        'volatility': monthly_changes['volatility'],
        'curve': rates['curve'],
        'inflation': rates['inflation'],
        'oil_momentum': monthly_prices['oil'].diff(config['model']['momentum_months']),
    })

    lag = config['execution']['signal_lag_sessions']
    fill_dates = sessions.to_series().shift(-lag).loc[signal_dates]
    open_ratio = np.log(prices['oil_open'] / prices['risk_free_open'])
    entry_values = fill_dates.map(open_ratio)
    targets = pd.DataFrame({
        'excess': entry_values.shift(-1) - entry_values,
        'matures': fill_dates.shift(-1),
    })
    return prices, features, targets, fill_dates


def predict_targets(features, targets, fill_dates, start, lookback, quantile):
    """Return desired long or cash positions indexed by the scheduled fill session."""
    completed = features.join(targets).dropna()
    desired = {}
    for when, fill_on in fill_dates.dropna().items():
        if fill_on < start:
            continue
        if fill_on <= when:
            raise ValueError('A fill is scheduled before or at the signal close')
        current = features.loc[[when]]
        window = completed.loc[completed['matures'].le(when)].tail(lookback)
        if len(window) < lookback or current.isna().to_numpy().any():
            raise ValueError(f'Insufficient known inputs or settled labels for the {when.date()} signal')
        training = window[features.columns]
        scale = StandardScaler().fit(training)
        model = QuantileRegressor(quantile=quantile, alpha=0.0, solver='highs')
        model.fit(scale.transform(training), window['excess'])
        prediction = model.predict(scale.transform(current))[0]
        desired[fill_on] = bool(prediction > 0)
    return pd.Series(desired, dtype=bool)


def simulate(prices, desired, commission_bps, slippage_bps):
    commission = commission_bps / 10_000
    slippage = slippage_bps / 10_000
    cash, units, previous_value = 1.0, 0.0, 1.0
    rows = []
    for day, open_price, close_price in prices[['oil_open', 'oil']].itertuples():
        value_before_fill = cash + units * open_price
        traded_units = 0.0
        if day in desired.index:
            if desired.at[day] and units == 0.0:
                fill_price = open_price * (1 + slippage)
                units = cash / (fill_price * (1 + commission))
                cash = 0.0
                traded_units = units
            elif not desired.at[day] and units > 0.0:
                fill_price = open_price * (1 - slippage)
                cash += units * fill_price * (1 - commission)
                traded_units, units = units, 0.0
        value = cash + units * close_price
        if cash < 0 or value <= 0:
            raise ArithmeticError('Non-positive portfolio value or negative cash')
        rows.append((value / previous_value - 1, traded_units * open_price / value_before_fill,
                     int(traded_units > 0)))
        previous_value = value
    return pd.DataFrame(rows, index=prices.index, columns=['return', 'turnover', 'trades'])


def metrics(daily_results, bill_returns):
    sessions_per_year = 252
    annualization = sessions_per_year / len(daily_results)
    returns = daily_results['return']
    excess = returns - bill_returns.loc[returns.index]
    vol = returns.std(ddof=1)
    excess_vol = excess.std(ddof=1)
    growth = (1 + returns).cumprod()
    drawdowns = growth / growth.cummax().clip(lower=1) - 1
    return {
        'cagr': float(growth.iloc[-1] ** annualization - 1),
        'ann_vol': float(vol * np.sqrt(sessions_per_year)),
        'sharpe': float(returns.mean() / vol * np.sqrt(sessions_per_year)) if vol > 0 else None,
        'sharpe_excess': float(excess.mean() / excess_vol * np.sqrt(sessions_per_year)) if excess_vol > 0 else None,
        'max_drawdown': float(drawdowns.min()),
        'total_return': float(growth.iloc[-1] - 1),
        'turnover': float(daily_results['turnover'].sum() * annualization),
        'n_trades': int(daily_results['trades'].sum()),
    }


def audit_inputs(full, in_sample, tables, config, is_end):
    _, full_features, full_targets, full_fills = full
    _, is_features, is_targets, is_fills = in_sample
    pd.testing.assert_frame_equal(is_features, full_features.loc[is_features.index])
    pd.testing.assert_series_equal(is_fills.dropna(), full_fills.loc[is_fills.dropna().index])
    known = full_targets['matures'].le(is_end)
    pd.testing.assert_frame_equal(is_targets.dropna(), full_targets.loc[known])

    oil = tables[config['universe']['oil']]
    if config['universe']['oil'] == 'USO' and pd.Timestamp('2020-04-28') in oil.index:
        before, split_day = pd.Timestamp('2020-04-28'), pd.Timestamp('2020-04-29')
        if split_day in oil.index:
            overnight = oil.at[split_day, 'Open'] / oil.at[before, 'Close']
            if not np.isclose(oil.at[split_day, 'Stock Splits'], 0.125) or not 0.5 < overnight < 2:
                raise ValueError('USO 2020 reverse split is inconsistent with the adjusted price series')


def main():
    with Path('config.yaml').open(encoding='utf-8') as settings:
        config = yaml.safe_load(settings)
    dates = config['dates']
    start, is_end, end = (pd.Timestamp(dates[key]) for key in ('evaluation_start', 'is_end', 'end'))
    if not pd.Timestamp(dates['warmup_start']) < start < is_end < end:
        raise ValueError('Expected warmup_start < evaluation_start < is_end < end')
    execution, availability = config['execution'], config['availability']
    if execution['signal_lag_sessions'] < 1 or availability['volatility_lag_sessions'] < 1:
        raise ValueError('Execution and VIX lags must be at least one session')
    if not 1 <= availability['fred_lag_days'] <= availability['fred_max_age_days']:
        raise ValueError('FRED delay must be positive and at most the maximum observation age')
    commission, slippage = execution['commission_bps'], execution['slippage_bps']
    sensitivity = config['robustness']
    multiplier = sensitivity['execution_cost_multiplier']
    if multiplier <= 1:
        raise ValueError('The robustness cost multiplier must exceed one')
    if min(commission, slippage) < 0 or max(commission, slippage) * multiplier >= 10_000:
        raise ValueError('Execution costs must be non-negative and below 10,000 bps')

    tables, fetched_at = load_data(config)
    print(f'DATA_FETCHED_AT: {fetched_at}', flush=True)
    print('PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC', flush=True)
    in_sample = research_inputs(tables, config, is_end)
    full = research_inputs(tables, config, end)
    audit_inputs(full, in_sample, tables, config, is_end)

    prices, features, targets, fills = full
    eval_prices = prices.loc[start:]
    is_prices, is_features, is_targets, is_fills = in_sample
    eval_is_prices = is_prices.loc[start:]
    bill_returns = prices['risk_free'].pct_change().loc[eval_prices.index].copy()
    first_session, last_session = eval_prices.index[[0, -1]]
    if first_session - start > pd.Timedelta(days=7) or end - last_session > pd.Timedelta(days=7):
        raise ValueError('Market data does not cover the requested evaluation dates')
    bill_returns.loc[first_session] = prices.at[first_session, 'risk_free'] / prices.at[first_session, 'risk_free_open'] - 1

    lookback, quantile = config['model']['lookback_months'], config['model']['quantile']
    official_is = predict_targets(is_features, is_targets, is_fills, start, lookback, quantile)
    baseline = simulate(eval_is_prices, official_is, commission, slippage)
    print('ROBUSTNESS (IS only)', flush=True)
    print('  Default', json.dumps(metrics(baseline, bill_returns), allow_nan=False))
    trials = 1
    variants = [(length, quantile) for length in sensitivity['lookback_months']]
    variants += [(lookback, level) for level in sensitivity['quantiles']]
    for length, level in dict.fromkeys(variants):
        if (length, level) == (lookback, quantile):
            continue
        alternate = predict_targets(is_features, is_targets, is_fills, start, length, level)
        daily = simulate(eval_is_prices, alternate, commission, slippage)
        trials += 1
        print(f'  Lookback={length}, quantile={level}', json.dumps(metrics(daily, bill_returns), allow_nan=False))
    stressed = simulate(eval_is_prices, official_is, commission * multiplier, slippage * multiplier)
    trials += 1
    print(f'  Costs x{multiplier:g}', json.dumps(metrics(stressed, bill_returns), allow_nan=False))

    desired = predict_targets(features, targets, fills, start, lookback, quantile)
    pd.testing.assert_series_equal(official_is, desired.loc[:is_end])
    daily_results = simulate(eval_prices, desired, commission, slippage)
    if daily_results['trades'].sum() == 0:
        raise ValueError('The default run generated no fills')
    in_period = daily_results.index <= is_end
    pd.testing.assert_frame_equal(baseline, daily_results.loc[in_period])
    benchmark = simulate(eval_prices, pd.Series(True, index=[first_session]), commission, slippage)
    result = {
        'strategy': config['strategy'],
        'data_range': {'start': first_session.date().isoformat(), 'end': last_session.date().isoformat()},
        'is': metrics(daily_results.loc[in_period], bill_returns),
        'oos': metrics(daily_results.loc[~in_period], bill_returns),
        'full': metrics(daily_results, bill_returns),
        'benchmark': metrics(benchmark, bill_returns),
    }
    print(f'PARAM_COMBOS_TRIED: {trials}')
    print('LOOKAHEAD_CHECK: later open fills; delayed FRED and VIX; adjusted splits; IS prefix replay')
    for period in ('is', 'oos', 'full', 'benchmark'):
        print(f'{period.upper()}: {json.dumps(result[period], allow_nan=False)}')
    print('RESULTS_JSON: ' + json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    signal.alarm(14 * 60)
    main()

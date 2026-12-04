"""Monthly target weights for the two registered variants (no look-ahead: a fill on day t only sees closes
strictly before t; fills happen on the first trading day of each month at the open).

SIMPLE  (variant S, primary): minimum-variance portfolio of SPY/TLT/GLD/VNQ, cap 60% per asset, long-only, fully
         invested; covariance = sample covariance (ddof=1) of the last 252 daily total returns ending at the
         previous close. With a zero mean forecast this is exactly the minimiser of an elliptical (Student-t)
         CVaR, i.e. the common core of 587 ('mean set to zero' ablation) and 1016 (min CVaR, 60% cap, 252 days).
FULL    (variant F, secondary): strategy 587 as published by its author: BPS forecaster on monthly total
         returns since data_start + Student-t(7) 95% CVaR with mean, cap 60% (see bps.py)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import bps, optim

DATA_START = pd.Timestamp("2007-12-01")   # fixed in the prereg: the BPS filter state depends on its start
COV_LOOKBACK = 252
CAP = 0.60


def first_trading_days(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    per = dates.to_period("M")
    m = np.r_[True, per[1:] != per[:-1]]
    return dates[m]


def monthly_total_returns(adjclose: pd.DataFrame, data_start=DATA_START) -> pd.DataFrame:
    px = adjclose.loc[adjclose.index >= data_start]
    me = px.groupby(px.index.to_period("M")).last()
    # the first month is only a partial month (its opening close is before data_start): drop it,
    # exactly as 587 does (``monthly.iloc[1:]``)
    return (me / me.shift(1) - 1).iloc[1:]


def simple_weights(adjclose: pd.DataFrame, fill_day: pd.Timestamp, lookback: int = COV_LOOKBACK, cap: float = CAP):
    hist = adjclose.loc[adjclose.index < fill_day]
    if len(hist) < lookback + 1:
        raise ValueError(f"need {lookback + 1} closes before {fill_day.date()}, have {len(hist)}")
    px = hist.iloc[-(lookback + 1):].to_numpy(float)
    if not np.isfinite(px).all():
        raise ValueError(f"missing prices in the {lookback}-day window before {fill_day.date()}")
    r = px[1:] / px[:-1] - 1
    return optim.min_variance_exact(np.cov(r, rowvar=False, ddof=1), cap)


def full_weights_table(adjclose: pd.DataFrame, fill_days: pd.DatetimeIndex, p: bps.BPSParams = bps.BPSParams(),
                       data_start=DATA_START, factor: float | None = None) -> dict:
    """Return {fill_day: weights} for 587's full model. Uses only months that ended before each fill day."""
    mon = monthly_total_returns(adjclose, data_start)
    if mon.isna().any().any():
        raise ValueError("missing monthly returns")
    fac = bps.tail_factor(p) if factor is None else factor
    res = bps.run_filter(mon.to_numpy(float), p)
    by_period = {mon.index[row]: (mean, cov, ready) for row, mean, cov, ready in res}
    out = {}
    for d in fill_days:
        prev = d.to_period("M") - 1
        if prev not in by_period:
            raise ValueError(f"no BPS forecast for month {prev} (fill {d.date()})")
        mean, cov, ready = by_period[prev]
        if not ready:
            raise ValueError(f"BPS filter not warmed up for fill {d.date()}")
        out[d] = optim.tail_weights(mean, cov, fac, p.max_weight)
    return out


def bps_forecasts(adjclose: pd.DataFrame, p: bps.BPSParams = bps.BPSParams(), data_start=DATA_START):
    mon = monthly_total_returns(adjclose, data_start)
    return mon, bps.run_filter(mon.to_numpy(float), p)

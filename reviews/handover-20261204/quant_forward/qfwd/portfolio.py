"""Daily paper returns of the two variants and the registered benchmarks, using the qredo engine
(../quant_redo/qredo/engine.py: decide on closes before day t, trade at day t open, cost on traded notional,
uninvested weight earns RF). Pure computation: no orders, no accounts, nothing leaves this process."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import POOL, signals
from qredo import engine as E

COST_BPS = 10.0                         # 1x cost, bps per side on traded notional (587/1016 author default 5+5)
STATIC_587_MEAN = {"SPY": 0.433, "TLT": 0.342, "GLD": 0.216, "VNQ": 0.009}   # 587 mean weights 2013-2025 (R5)
BENCHMARKS = ["EW", "SPY", "SPY60_IEF40", "STATIC587", "INVVOL60"]
VARIANTS = ["S", "F"]


def _run(close, open_, rf, reb, W, cost):
    r, to = E.run_batch(close, open_, rf, reb, W[None, :, :], cost)
    return r[0], to[0]


def compute(adjclose: pd.DataFrame, adjopen: pd.DataFrame, rf: pd.Series, start, end=None,
            cost_bps: float = COST_BPS, with_full: bool = True) -> dict:
    """adjclose/adjopen: total-return-adjusted daily prices incl. POOL + IEF (index = sessions).
    start must be the first trading day of a month (rebalance on day 0 = first fill).
    Returns dict(daily=DataFrame, weights={name: DataFrame}, fills=DatetimeIndex)."""
    start = pd.Timestamp(start)
    # sessions = days on which the pool traded (merged snapshots contain all-NaN rows on US holidays)
    keep = adjclose[POOL].notna().any(axis=1)
    adjclose, adjopen = adjclose.loc[keep], adjopen.reindex(adjclose.index[keep])
    idx = adjclose.index[(adjclose.index >= start) & ((adjclose.index <= pd.Timestamp(end)) if end is not None else True)]
    if len(idx) == 0 or idx[0] != start:
        raise ValueError(f"start {start.date()} is not a session in the data")
    if start not in signals.first_trading_days(adjclose.index):
        raise ValueError("start must be the first trading day of a month")
    reb = E.rebalance_mask(idx, "M")
    fills = idx[reb]
    C = adjclose.loc[idx, POOL].to_numpy(float)
    O = adjopen.loc[idx, POOL].to_numpy(float)
    if not (np.isfinite(C).all() and np.isfinite(O).all()):
        raise ValueError("missing pool prices inside the tracking window")
    rfa = rf.reindex(idx).ffill().fillna(0.0).to_numpy(float)
    W = {}
    W["S"] = np.array([signals.simple_weights(adjclose[POOL], d) for d in fills])
    if with_full:
        tab = signals.full_weights_table(adjclose[POOL], fills)
        W["F"] = np.array([tab[d] for d in fills])
    W["EW"] = np.full((len(fills), 4), 0.25)
    W["STATIC587"] = np.tile([STATIC_587_MEAN[t] for t in POOL], (len(fills), 1))
    inv = E.inverse_vol(60)
    hist_close = adjclose.loc[:, POOL]
    W["INVVOL60"] = np.array([inv(hist_close.loc[hist_close.index < d].to_numpy(float)) for d in fills])
    out = {}
    for name, w in W.items():
        r, to = _run(C, O, rfa, reb, w, cost_bps)
        out[f"ret_{name}"], out[f"to_{name}"] = r, to
    # SPY buy and hold, 60/40 monthly
    c_spy = adjclose.loc[idx, ["SPY"]].to_numpy(float); o_spy = adjopen.loc[idx, ["SPY"]].to_numpy(float)
    m0 = np.zeros(len(idx), bool); m0[0] = True
    r, to = E.run_batch(c_spy, o_spy, rfa, m0, np.ones((1, 1, 1)), cost_bps)
    out["ret_SPY"], out["to_SPY"] = r[0], to[0]
    c64 = adjclose.loc[idx, ["SPY", "IEF"]].to_numpy(float); o64 = adjopen.loc[idx, ["SPY", "IEF"]].to_numpy(float)
    r, to = E.run_batch(c64, o64, rfa, reb, np.tile([0.6, 0.4], (1, len(fills), 1)), cost_bps)
    out["ret_SPY60_IEF40"], out["to_SPY60_IEF40"] = r[0], to[0]
    daily = pd.DataFrame(out, index=idx)
    daily.insert(0, "rf", rfa)
    weights = {k: pd.DataFrame(v, index=fills, columns=POOL) for k, v in W.items() if k in ("S", "F")}
    return dict(daily=daily, weights=weights, fills=fills)

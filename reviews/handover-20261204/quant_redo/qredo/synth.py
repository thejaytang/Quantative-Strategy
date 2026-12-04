"""Synthetic markets and strategies with KNOWN skill, for validating the evaluator (tests + calibration).

Market: K pool assets whose expected daily return changes every month (μ_{k,m} ~ N(base, sd_mu)), fat-tailed
(Student-t, df=5) shocks, a common factor, plus 'SPY' (market-like) and 'IEF' (bond-like) for passive layers and a
constant RF. A strategy with skill sees a noisy copy of next month's μ at the rebalance (the definition of
predictive information); a zero-skill strategy sees pure noise. Both trade top-k equal weight, monthly, long-only,
through the same engine that builds the benchmarks, so costs and timing are identical."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .data import MarketData
from . import engine as E


def make_market(seed: int = 0, years: float = 30, K: int = 5, base: float = 0.0003, sd_mu: float = 0.0008,
                vol: float = 0.012, rf_daily: float = 0.00008, start: str = "1995-01-02") -> tuple[MarketData, dict]:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, periods=int(years * 252))
    T = len(dates)
    month = np.asarray(dates.to_period("M").astype(str))
    mids, inv = np.unique(month, return_inverse=True)
    mu = base + sd_mu * rng.standard_normal((len(mids), K))
    tdraw = lambda *sh: rng.standard_t(5, size=sh) / np.sqrt(5 / 3)  # unit variance
    common = tdraw(T)
    eps = 0.6 * common[:, None] + 0.8 * tdraw(T, K)
    g = mu[inv] + vol * eps
    spy_g = 0.00035 + 0.011 * (0.5 * common + np.sqrt(0.75) * tdraw(T))
    ief_g = 0.00015 + 0.004 * (-0.2 * common + np.sqrt(0.96) * tdraw(T))
    G = np.column_stack([g, spy_g, ief_g])
    on = 0.3 * G + 0.002 * rng.standard_normal(G.shape) * 0.1  # overnight part
    idr = (1 + G) / (1 + on) - 1
    close = np.empty_like(G); open_ = np.empty_like(G)
    prev = np.full(G.shape[1], 100.0)
    for t in range(T):
        open_[t] = prev * (1 + on[t]); close[t] = open_[t] * (1 + idr[t]); prev = close[t]
    cols = [f"A{k}" for k in range(K)] + ["SPY", "IEF"]
    md = MarketData(close=pd.DataFrame(close, index=dates, columns=cols), open=pd.DataFrame(open_, index=dates, columns=cols),
                    rf=pd.Series(rf_daily, index=dates), snapshot_sha256=f"synthetic-seed{seed}")
    return md, dict(mu=mu, month_index=inv, pool=cols[:K])


def make_strategy(md: MarketData, truth: dict, skill: float, seed: int = 1, top: int = 2, cost_bps: float = 5.0,
                  freq: str = "M") -> tuple[pd.DataFrame, pd.DataFrame]:
    """skill in [0,1]: correlation-like weight of the true next-month drift in the signal (0 = pure noise)."""
    rng = np.random.default_rng(seed)
    pool = truth["pool"]
    dates = md.close.index
    reb = E.rebalance_mask(dates, freq)
    mu, inv = truth["mu"], truth["month_index"]
    ridx = np.flatnonzero(reb)
    sd = mu.std()
    W = np.zeros((len(ridx), len(pool)))
    for j, t in enumerate(ridx):
        z_true = (mu[inv[t]] - mu.mean()) / sd
        sig = skill * z_true + np.sqrt(max(1 - skill ** 2, 0)) * rng.standard_normal(len(pool))
        W[j, np.argsort(sig)[-top:]] = 1.0 / top
    C = md.close[pool].to_numpy(); O = md.open[pool].to_numpy(); rf = md.rf.reindex(dates).to_numpy()
    r, to = E.run_batch(C, O, rf, reb, W[None], cost_bps)
    df = pd.DataFrame({"ret": r[0], "turnover": to[0]}, index=dates)
    wdf = pd.DataFrame(W, index=dates[ridx], columns=pool)
    return df, wdf

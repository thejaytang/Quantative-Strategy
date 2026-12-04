"""Batched long-only portfolio engine for benchmarks and placebos (numpy only).

Timing (no look-ahead by construction): on each rebalance day d the weight provider sees closes up to and
including d-1 only; trades fill at d's open; cost is ``bps`` per side on traded notional; daily return is
close-to-close of portfolio value. Uninvested weight (1 - sum w) sits in cash and accrues RF.
Runs P portfolios at once: weights array shape (P, n_rebalances, K).
"""
from __future__ import annotations
import numpy as np
import pandas as pd


def rebalance_mask(dates: pd.DatetimeIndex, freq: str) -> np.ndarray:
    """True on the first trading day of each period (D, W, M, Q, A) and always on day 0."""
    freq = freq.upper()
    if freq == "D":
        return np.ones(len(dates), bool)
    if freq == "W":
        key = dates.to_period("W-SUN")
    elif freq == "M":
        key = dates.to_period("M")
    elif freq == "Q":
        key = dates.to_period("Q")
    elif freq in ("A", "Y"):
        key = dates.to_period("Y")
    else:
        raise ValueError(freq)
    k = np.asarray(key.astype(str))
    m = np.r_[True, k[1:] != k[:-1]]
    return m


def run_batch(close: np.ndarray, open_: np.ndarray, rf: np.ndarray, reb: np.ndarray, W: np.ndarray,
              cost_bps: float) -> tuple[np.ndarray, np.ndarray]:
    """close/open: T x K; rf: T; reb: T bool; W: P x R x K (R = reb.sum()).
    Returns (returns P x T, turnover P x T) where turnover = traded notional / pre-trade value."""
    T, K = close.shape
    P, R, K2 = W.shape
    assert K2 == K and R == int(reb.sum()), (W.shape, K, int(reb.sum()))
    cost = cost_bps / 1e4
    units = np.zeros((P, K))
    cash = np.ones(P)
    prev = np.ones(P)
    rets = np.empty((P, T))
    tos = np.zeros((P, T))
    j = 0
    for t in range(T):
        if t > 0:
            cash = cash * (1.0 + rf[t])
        if reb[t]:
            o = open_[t]
            val = units @ o + cash
            w = W[:, j, :]
            j += 1
            cur = units * o
            tgt = val[:, None] * w
            traded = np.abs(tgt - cur).sum(1)
            val2 = val - traded * cost
            units = val2[:, None] * w / o
            cash = val2 * (1.0 - w.sum(1))
            tos[:, t] = traded / val
        v = units @ close[t] + cash
        rets[:, t] = v / prev - 1.0
        prev = v
    return rets, tos


def weights_from_provider(provider, close_hist: np.ndarray, reb: np.ndarray) -> np.ndarray:
    """Call provider(hist) on each rebalance day; hist = closes strictly before that day (no look-ahead)."""
    idx = np.flatnonzero(reb)
    out = []
    for t in idx:
        w = np.asarray(provider(close_hist[:t]), float)
        if np.any(w < -1e-12) or w.sum() > 1 + 1e-9:
            raise ValueError("benchmark/placebo engine is long-only, sum(w) <= 1")
        out.append(w)
    return np.array(out)[None, :, :]


# ------------------------------------------------------------ standard providers
def equal_weight(K):
    w = np.full(K, 1.0 / K)
    return lambda hist: w


def fixed(w):
    w = np.asarray(w, float)
    return lambda hist: w


def inverse_vol(lookback: int = 60):
    def f(hist):
        K = hist.shape[1]
        if len(hist) < lookback + 1:
            return np.full(K, 1.0 / K)
        r = hist[-lookback - 1:][1:] / hist[-lookback - 1:][:-1] - 1
        v = np.maximum(r.std(0, ddof=1), 1e-8)
        w = 1 / v
        return w / w.sum()
    return f


def dirichlet_placebo(P: int, R: int, K: int, alpha: float, p_keep: float, rng: np.random.Generator) -> np.ndarray:
    """Random long-only weights: Dirichlet(alpha) draws; at each rebalance keep the previous target with prob p_keep
    (controls turnover). Signal-free by construction."""
    W = rng.dirichlet(np.full(K, alpha), size=(P, R))
    keep = rng.random((P, R)) < p_keep
    keep[:, 0] = False
    for j in range(1, R):
        W[keep[:, j], j] = W[keep[:, j], j - 1]
    return W


def shuffled_weights_placebo(Wstrat: np.ndarray, P: int, rng: np.random.Generator, block: int = 1) -> np.ndarray:
    """Placebo from the strategy's own target weights (R x K): permute the rebalance dates (in blocks), so the
    placebo has the same weight distribution/concentration/exposure as the strategy but no timing information."""
    R, K = Wstrat.shape
    nb = int(np.ceil(R / block))
    out = np.empty((P, R, K))
    for p in range(P):
        order = rng.permutation(nb)
        idx = np.concatenate([np.arange(b * block, min((b + 1) * block, R)) for b in order])
        out[p] = Wstrat[idx]
    return out

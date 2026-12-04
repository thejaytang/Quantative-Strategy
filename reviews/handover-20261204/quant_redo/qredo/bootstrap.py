"""Dependence-preserving resampling: circular block bootstrap (fixed block) and stationary bootstrap
(Politis & Romano 1994, geometric blocks), Sharpe CIs / differences, White's Reality Check and Hansen's SPA.

All functions take *excess* daily returns (already minus RF) as numpy arrays, aligned and NaN-free.
Batches of 250 draws keep memory < ~50 MB for T ~ 5000.
"""
from __future__ import annotations
import math
import numpy as np
from .stats import ANN


def circular_block_idx(T: int, n: int, rng: np.random.Generator, block: int = 21) -> np.ndarray:
    nb = math.ceil(T / block)
    starts = rng.integers(0, T, size=(n, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % T
    return idx.reshape(n, -1)[:, :T]


def stationary_idx(T: int, n: int, rng: np.random.Generator, mean_block: float = 21.0) -> np.ndarray:
    p = 1.0 / mean_block
    idx = np.empty((n, T), dtype=np.int64)
    idx[:, 0] = rng.integers(0, T, size=n)
    new = rng.random((n, T)) < p
    jumps = rng.integers(0, T, size=(n, T))
    for t in range(1, T):
        idx[:, t] = np.where(new[:, t], jumps[:, t], (idx[:, t - 1] + 1) % T)
    return idx


def _idx(kind, T, n, rng, block):
    return circular_block_idx(T, n, rng, block) if kind == "circular" else stationary_idx(T, n, rng, block)


def _sr(A: np.ndarray) -> np.ndarray:
    s = A.std(axis=-1, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return A.mean(axis=-1) / s * math.sqrt(ANN)


def sharpe_ci(ex: np.ndarray, B: int = 4000, block: int = 21, seed: int = 11, kind: str = "circular",
              level: float = 0.95) -> dict:
    ex = np.asarray(ex, float)
    T = len(ex)
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    done = 0
    while done < B:
        n = min(250, B - done)
        out[done:done + n] = _sr(ex[_idx(kind, T, n, rng, block)])
        done += n
    lo, hi = (1 - level) / 2 * 100, (1 + level) / 2 * 100
    obs = float(_sr(ex[None, :])[0])
    return dict(sharpe=obs, ci=[float(np.percentile(out, lo)), float(np.percentile(out, hi))],
                p_le0=float(((out - out.mean()) >= obs).mean()), B=B, block=block, kind=kind)


def sharpe_diff(ex_a: np.ndarray, ex_b: np.ndarray, B: int = 4000, block: int = 21, seed: int = 7,
                kind: str = "circular", level: float = 0.95) -> dict:
    """Paired block bootstrap of SR(a) - SR(b) (both annualised excess Sharpe). The same resampled days are used
    for both legs, so the cross-correlation between strategy and benchmark is preserved.

    p_one_sided is P(diff* - mean(diff*) >= observed) — the test of H0: diff <= 0 by centring the bootstrap
    distribution (Ledoit & Wolf 2008 style, unstudentised)."""
    a = np.asarray(ex_a, float)
    b = np.asarray(ex_b, float)
    assert a.shape == b.shape, "series must be aligned"
    T = len(a)
    rng = np.random.default_rng(seed)
    d = np.empty(B)
    done = 0
    while done < B:
        n = min(250, B - done)
        I = _idx(kind, T, n, rng, block)
        d[done:done + n] = _sr(a[I]) - _sr(b[I])
        done += n
    obs = float(_sr(a[None, :])[0] - _sr(b[None, :])[0])
    lo, hi = (1 - level) / 2 * 100, (1 + level) / 2 * 100
    return dict(diff=obs, ci=[float(np.percentile(d, lo)), float(np.percentile(d, hi))],
                p_one_sided=float(((d - d.mean()) >= obs).mean()), se=float(d.std(ddof=1)), B=B, block=block,
                kind=kind, T=T)


def reality_check(diffs: np.ndarray, B: int = 2000, mean_block: float = 21.0, seed: int = 3) -> dict:
    """White (2000) Reality Check and Hansen (2005) SPA (consistent, studentised) for a family of M strategies.

    diffs: T x M matrix of daily performance differentials d_k = r_k - r_benchmark (excess returns or raw;
    the benchmark cancels RF). H0: max_k E[d_k] <= 0 (no strategy beats the benchmark).
    Returns p-values for RC (unstudentised) and SPA with consistent (c), liberal (l) and conservative (u) recentring."""
    D = np.asarray(diffs, float)
    if D.ndim == 1:
        D = D[:, None]
    T, M = D.shape
    rng = np.random.default_rng(seed)
    dbar = D.mean(0)
    means = np.empty((B, M))
    done = 0
    while done < B:
        n = min(50, B - done)
        I = stationary_idx(T, n, rng, mean_block)
        for j in range(n):
            means[done + j] = D[I[j]].mean(0)
        done += n
    sqT = math.sqrt(T)
    # omega: bootstrap std of sqrt(T)*mean
    omega = np.maximum((sqT * (means - dbar)).std(0, ddof=1), 1e-12)
    # Reality Check (unstudentised, recentred at sample mean = least favourable to H0 boundary)
    V = float(np.max(sqT * dbar))
    Vstar = np.max(sqT * (means - dbar), axis=1)
    p_rc = float((Vstar >= V).mean())
    # SPA
    t_spa = max(float(np.max(sqT * dbar / omega)), 0.0)
    thr = -math.sqrt(2 * math.log(math.log(T)))
    # null-mean estimates (Hansen 2005): keep clearly-bad means, set the rest to the boundary 0
    mu_c = np.where(sqT * dbar / omega <= thr, dbar, 0.0)   # consistent
    mu_l = np.minimum(dbar, 0.0)                             # liberal (lower p bound)
    mu_u = np.zeros(M)                                       # conservative (upper p bound, LFC)
    def pv(mu):
        Z = sqT * (means - dbar + mu) / omega
        Ts = np.maximum(Z.max(1), 0.0)
        return float((Ts >= t_spa).mean())
    return dict(M=M, T=T, B=B, best=int(np.argmax(dbar)), best_mean_ann=float(dbar.max() * ANN),
                p_spa_l=pv(mu_l), p_spa_u=pv(mu_u),
                p_reality_check=p_rc, p_spa_c=pv(mu_c))

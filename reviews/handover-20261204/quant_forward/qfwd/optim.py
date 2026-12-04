"""Long-only, capped, fully-invested portfolio optimisers (numpy only).

Feasible set C = {w : 0 <= w_i <= cap, sum w = 1} (needs cap * K >= 1).
- ``min_variance_exact``: exact minimiser of w' S w over C by active-set enumeration (3^K candidate sets;
  fine for K <= 8). Used by the SIMPLE variant.
- ``tail_weights``: minimiser of -w'mu + c * sqrt(w' S w) over C (Student-t CVaR of strategy 587) by
  accelerated projected gradient with backtracking. Strictly convex on the simplex when S is positive definite,
  so the optimum is unique and any convergent method finds it (587 used SciPy SLSQP; tests compare)."""
from __future__ import annotations
import itertools
import numpy as np


def project_capped_simplex(v: np.ndarray, cap: float) -> np.ndarray:
    """Exact Euclidean projection onto {0 <= w <= cap, sum w = 1}: s(tau) = sum clip(v - tau, 0, cap) is
    piecewise linear and non-increasing in tau with breakpoints v_i and v_i - cap; find the segment where s = 1."""
    v = np.asarray(v, float)
    K = v.size
    if cap * K < 1 - 1e-12:
        raise ValueError("infeasible cap")
    bps_ = np.unique(np.r_[v, v - cap])
    s = lambda tau: np.clip(v - tau, 0.0, cap).sum()
    vals = np.array([s(t) for t in bps_])          # non-increasing in tau
    # s(-inf) = K*cap >= 1, s(+inf) = 0 < 1
    j = np.searchsorted(-vals, -1.0, side="left")  # first breakpoint with s <= 1
    if j < len(bps_) and abs(vals[j] - 1.0) < 1e-15:
        tau = bps_[j]
    else:
        hi_t, lo_t = bps_[j], bps_[j - 1]           # s(lo_t) > 1 >= s(hi_t), linear in between
        s_lo, s_hi = vals[j - 1], vals[j]
        tau = lo_t + (s_lo - 1.0) * (hi_t - lo_t) / (s_lo - s_hi)
    w = np.clip(v - tau, 0.0, cap)
    free = (w > 1e-15) & (w < cap - 1e-15)
    if free.any():
        w[free] += (1 - w.sum()) / free.sum()
    return w


def min_variance_exact(S: np.ndarray, cap: float) -> np.ndarray:
    S = np.asarray(S, float)
    K = S.shape[0]
    if cap * K < 1 - 1e-12:
        raise ValueError("infeasible cap")
    best, best_val = None, np.inf
    for status in itertools.product((0, 1, 2), repeat=K):   # 0: at 0, 1: free, 2: at cap
        st = np.array(status)
        F = np.flatnonzero(st == 1)
        U = np.flatnonzero(st == 2)
        w = np.zeros(K)
        w[U] = cap
        rest = 1 - cap * len(U)
        if len(F) == 0:
            if abs(rest) > 1e-12:
                continue
        else:
            # minimise over free coords: 2 S_FF w_F + 2 S_FU w_U = lam * 1
            A = np.zeros((len(F) + 1, len(F) + 1))
            A[:-1, :-1] = 2 * S[np.ix_(F, F)]
            A[:-1, -1] = -1
            A[-1, :-1] = 1
            b = np.r_[-2 * S[np.ix_(F, U)] @ w[U] if len(U) else np.zeros(len(F)), rest]
            try:
                sol = np.linalg.solve(A, b)
            except np.linalg.LinAlgError:
                continue
            w[F] = sol[:-1]
            if np.any(w[F] < -1e-12) or np.any(w[F] > cap + 1e-12):
                continue
        val = float(w @ S @ w)
        if val < best_val - 1e-18:
            best, best_val = w.copy(), val
    if best is None:
        raise RuntimeError("min-variance: no feasible KKT point")
    best = np.clip(best, 0, cap)
    return best / best.sum()


def tail_weights(mu: np.ndarray, S: np.ndarray, factor: float, cap: float) -> np.ndarray:
    """Exact minimiser of f(w) = -w'mu + factor * sqrt(w'Sw) over C (S positive definite).

    At the optimum w*, KKT of f equals KKT of the QP  min (g/2) w'Sw - w'mu  with g = factor / sigma(w*).
    For a fixed active set (each asset at 0, free, or at the cap) the QP solution is affine in t = 1/g:
    w(t) = w0 + t * w1, so the consistency condition sigma(w(t)) = factor * t is a quadratic in t.
    Enumerating all 3^K active sets and both roots gives a finite candidate list that contains w*; the feasible
    candidate with the smallest f is the optimum (every feasible point has f >= f(w*))."""
    mu, S = np.asarray(mu, float), np.asarray(S, float)
    K = mu.size
    if cap * K < 1 - 1e-12:
        raise ValueError("infeasible cap")
    f = lambda w: float(-w @ mu + factor * np.sqrt(max(w @ S @ w, 0.0)))
    best, best_val = None, np.inf
    for status in itertools.product((0, 1, 2), repeat=K):
        st = np.array(status)
        F = np.flatnonzero(st == 1)
        U = np.flatnonzero(st == 2)
        base = np.zeros(K)
        base[U] = cap
        rest = 1 - cap * len(U)
        cands = []
        if len(F) == 0:
            if abs(rest) < 1e-12:
                cands.append(base)
        elif len(F) == 1:
            w = base.copy(); w[F] = rest
            cands.append(w)
        else:
            A = np.zeros((len(F) + 1, len(F) + 1))
            A[:-1, :-1] = S[np.ix_(F, F)]
            A[:-1, -1] = -1
            A[-1, :-1] = 1
            r0 = np.r_[-(S[np.ix_(F, U)] @ base[U]) if len(U) else np.zeros(len(F)), rest]
            r1 = np.r_[mu[F], 0.0]
            try:
                s0 = np.linalg.solve(A, r0); s1 = np.linalg.solve(A, r1)
            except np.linalg.LinAlgError:
                continue
            w0 = base.copy(); w0[F] = s0[:-1]
            w1 = np.zeros(K); w1[F] = s1[:-1]
            a = w1 @ S @ w1 - factor ** 2
            b = 2 * (w0 @ S @ w1)
            c = w0 @ S @ w0
            if abs(a) < 1e-300:
                roots = [-c / b] if b != 0 else []
            else:
                disc = b * b - 4 * a * c
                if disc < 0:
                    disc = 0.0 if disc > -1e-18 else None
                roots = [] if disc is None else [(-b + s * np.sqrt(disc)) / (2 * a) for s in (1, -1)]
            for t in roots:
                if np.isfinite(t) and t > 0:
                    cands.append(w0 + t * w1)
        for w in cands:
            if np.any(w < -1e-10) or np.any(w > cap + 1e-10) or abs(w.sum() - 1) > 1e-9:
                continue
            v = f(w)
            if v < best_val - 1e-15:
                best, best_val = w.copy(), v
    if best is None:
        raise RuntimeError("tail_weights: no feasible candidate")
    best = np.clip(best, 0, cap)
    best[best < 1e-12] = 0
    return best / best.sum()


def tail_weights_pg(mu, S, factor, cap, iters: int = 20000) -> np.ndarray:
    """Slow reference solver (plain projected gradient, step 1/L with L = factor*lambda_max/sigma_min) used only
    in tests to cross-check ``tail_weights``."""
    mu, S = np.asarray(mu, float), np.asarray(S, float)
    smin = np.sqrt(min_variance_exact(S, cap) @ S @ min_variance_exact(S, cap))
    L = factor * np.linalg.eigvalsh(S).max() / smin
    w = project_capped_simplex(np.full(mu.size, 1 / mu.size), cap)
    for _ in range(iters):
        m = S @ w
        w = project_capped_simplex(w - (-mu + factor * m / np.sqrt(w @ m)) / L, cap)
    return w

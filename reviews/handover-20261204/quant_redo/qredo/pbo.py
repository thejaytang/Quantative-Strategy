"""Probability of Backtest Overfitting via Combinatorially Symmetric Cross-Validation
(Bailey, Borwein, Lopez de Prado & Zhu 2017)."""
from __future__ import annotations
import itertools, math
import numpy as np
from .stats import ANN


def pbo_cscv(R: np.ndarray, S: int = 16, max_combos: int = 5000, seed: int = 0) -> dict:
    """R: T x N matrix of daily (excess) returns for N parameter configurations of ONE hypothesis.
    Splits rows into S contiguous blocks; for each choice of S/2 blocks as in-sample, the IS-best configuration's
    out-of-sample relative rank w is recorded; logit = ln(w/(1-w)). PBO = P(logit <= 0).
    Also returns the slope of OOS vs IS Sharpe (performance degradation) and P(OOS SR of the IS-best < 0)."""
    R = np.asarray(R, float)
    T, N = R.shape
    if N < 2:
        raise ValueError("need >= 2 configurations")
    if S % 2 or S < 4:
        raise ValueError("S must be even and >= 4")
    blocks = np.array_split(np.arange(T), S)
    # per-block sufficient statistics so each combination is O(N)
    n_b = np.array([len(b) for b in blocks], float)
    s1 = np.array([R[b].sum(0) for b in blocks])          # S x N
    s2 = np.array([(R[b] ** 2).sum(0) for b in blocks])   # S x N
    combos = list(itertools.combinations(range(S), S // 2))
    if len(combos) > max_combos:
        rng = np.random.default_rng(seed)
        combos = [combos[i] for i in rng.choice(len(combos), max_combos, replace=False)]
    def sr(mask):
        n = n_b[mask].sum(); m = s1[mask].sum(0) / n
        v = (s2[mask].sum(0) - n * m * m) / (n - 1)
        return m / np.sqrt(np.maximum(v, 1e-30)) * math.sqrt(ANN)
    logits, is_best, oos_best, neg = [], [], [], 0
    for c in combos:
        mask = np.zeros(S, bool); mask[list(c)] = True
        sis, soos = sr(mask), sr(~mask)
        k = int(np.argmax(sis))
        rank = (soos < soos[k]).sum() + 0.5 * ((soos == soos[k]).sum() - 1) + 0.5   # mid-rank in 1..N
        w = rank / (N + 1)
        logits.append(math.log(w / (1 - w)))
        is_best.append(sis[k]); oos_best.append(soos[k]); neg += soos[k] < 0
    logits = np.array(logits); x = np.array(is_best); y = np.array(oos_best)
    slope = float(np.polyfit(x, y, 1)[0]) if np.ptp(x) > 0 else float("nan")
    return dict(pbo=float((logits <= 0).mean()), n_combos=len(combos), S=S, N=N,
                median_logit=float(np.median(logits)), degradation_slope=slope,
                p_oos_loss=float(neg / len(combos)), mean_is_best_sr=float(x.mean()), mean_oos_best_sr=float(y.mean()))

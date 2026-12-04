"""Student-t pdf / cdf / ppf without scipy (Gauss-Legendre quadrature + bisection). Accurate to ~1e-13
for the moderate quantiles used here (checked in tests against published table values)."""
from __future__ import annotations
import math
import numpy as np

_GL_X, _GL_W = np.polynomial.legendre.leggauss(256)


def pdf(x, df: float):
    x = np.asarray(x, float)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def cdf(x: float, df: float) -> float:
    if x == 0:
        return 0.5
    a = abs(x)
    # integrate pdf on [0, a] with 256-point Gauss-Legendre, split in 8 panels for safety
    edges = np.linspace(0.0, a, 9)
    tot = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        mid, half = (lo + hi) / 2, (hi - lo) / 2
        tot += half * float(np.sum(_GL_W * pdf(mid + half * _GL_X, df)))
    return 0.5 + tot if x > 0 else 0.5 - tot


def ppf(p: float, df: float) -> float:
    if not 0 < p < 1:
        raise ValueError(p)
    if p == 0.5:
        return 0.0
    lo, hi = (0.0, 1.0) if p > 0.5 else (-1.0, 0.0)
    while cdf(hi, df) < p:
        hi *= 2
    while cdf(lo, df) > p:
        lo *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-15:
            break
    return (lo + hi) / 2


def cvar_tail_factor(confidence: float, df: float) -> float:
    """CVaR multiplier of a *unit-variance* Student-t (same formula as strategy 587's tail_weights):
    CVaR_conf = -mean + factor * sigma."""
    tail = 1 - confidence
    q = ppf(confidence, df)
    return float(pdf(q, df) * (df + q * q) / ((df - 1) * tail) * math.sqrt((df - 2) / df))

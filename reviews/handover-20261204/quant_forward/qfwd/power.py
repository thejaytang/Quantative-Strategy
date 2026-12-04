"""Power, sample-size and group-sequential boundaries for the forward test (numpy only, seeded Monte Carlo).

Effect = difference of annualised excess Sharpe ratios (variant minus benchmark). Its standard error after Y years
is se1y / sqrt(Y), where se1y is the paired block-bootstrap SE on the historical sample scaled to one year.
Annual looks k = 1..K (K = 10, end 2036): one-sided O'Brien-Fleming-type efficacy boundary c_k = C * sqrt(K/k)
with C chosen so that P(any Z_k >= c_k | no effect) = alpha. Futility is non-binding (does not inflate alpha)."""
from __future__ import annotations
import math
import numpy as np
from qredo import stats as S

ALPHA = 0.05
K_LOOKS = 10


def years_needed(delta: float, se1y: float, alpha: float = ALPHA, power: float = 0.8) -> float:
    if delta <= 0:
        return math.inf
    z = S.norm_ppf(1 - alpha) + S.norm_ppf(power)
    return (z * se1y / delta) ** 2


def fixed_power(delta: float, se1y: float, years: float, alpha: float = ALPHA) -> float:
    return 1 - S.norm_cdf(S.norm_ppf(1 - alpha) - delta / se1y * math.sqrt(years))


def _paths(n: int, K: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.cumsum(rng.standard_normal((n, K)), axis=1)      # W(k), k = 1..K (unit-variance increments)


def obf_constant(K: int = K_LOOKS, alpha: float = ALPHA, n: int = 400_000, seed: int = 7) -> float:
    W = _paths(n, K, seed)
    Z = W / np.sqrt(np.arange(1, K + 1))
    scale = np.sqrt(K / np.arange(1, K + 1))
    m = (Z / scale).max(axis=1)                 # crossing iff max_k Z_k / scale_k >= C
    return float(np.quantile(m, 1 - alpha))


_BCACHE: dict = {}


def boundaries(K: int = K_LOOKS, alpha: float = ALPHA) -> list[float]:
    if (K, alpha) not in _BCACHE:
        C = obf_constant(K, alpha)
        _BCACHE[(K, alpha)] = [C * math.sqrt(K / k) for k in range(1, K + 1)]
    return _BCACHE[(K, alpha)]


def sequential_power(delta: float, se1y: float, K: int = K_LOOKS, alpha: float = ALPHA, n: int = 200_000,
                     seed: int = 11) -> dict:
    """P(cross efficacy boundary by look k) and expected stopping year when the true effect is ``delta``."""
    b = np.array(boundaries(K, alpha))
    theta = delta / se1y                        # drift per sqrt(year)
    W = _paths(n, K, seed) + theta * np.arange(1, K + 1)
    Z = W / np.sqrt(np.arange(1, K + 1))
    cross = Z >= b
    first = np.where(cross.any(axis=1), cross.argmax(axis=1) + 1, K + 1)
    by = {int(k): float((first <= k).mean()) for k in (1, 3, 5, 10) if k <= K}
    return dict(delta=delta, se1y=se1y, power_by_year=by, expected_years_if_stop_or_K=float(np.minimum(first, K).mean()))


def power_block(boot: dict) -> dict:
    """Power table for the registered comparisons, from the historical bootstrap (``design_summary.json``)."""
    out = dict(alpha_one_sided=ALPHA, looks=K_LOOKS, obf_boundaries=[round(x, 3) for x in boundaries()], comparisons={})
    for key in ("S-EW", "F-S", "F-EW", "S-SPY", "S-SPY60_IEF40", "S-STATIC587"):
        if key not in boot:
            continue
        x = boot[key]
        se1y = x["se_one_year"]
        rows = {}
        for lab, delta in (("historical estimate", x["diff"]), ("half of historical (typical post-publication decay)", x["diff"] / 2),
                           ("design effect 0.20", 0.20)):
            rows[lab] = dict(delta=delta,
                             years_50pct=years_needed(delta, se1y, power=0.5), years_80pct=years_needed(delta, se1y, power=0.8),
                             fixed_power_at={str(y): fixed_power(delta, se1y, y) if delta > 0 else 0.0 for y in (1, 3, 5, 10)},
                             sequential=sequential_power(delta, se1y) if delta > 0 else None)
        out["comparisons"][key] = dict(se_one_year=se1y, rows=rows)
    return out


def conditional_power(z_k: float, k: int, delta: float, se1y: float, K: int = K_LOOKS, alpha: float = ALPHA) -> float:
    """P(final Z_K >= c_K | Z_k) if the true effect from now on is ``delta`` (B-value method, ignores the
    remaining interim boundaries, so it is slightly conservative)."""
    c_K = boundaries(K, alpha)[-1]
    t = k / K
    if t >= 1:
        return float(z_k >= c_K)
    B = z_k * math.sqrt(t)
    theta_total = delta / se1y * math.sqrt(K)
    return 1 - S.norm_cdf((c_K - B - theta_total * (1 - t)) / math.sqrt(1 - t))


def futility_z(k: int, delta: float, se1y: float, cp_min: float = 0.10, K: int = K_LOOKS, alpha: float = ALPHA) -> float:
    """Z threshold at look k below which conditional power (under ``delta``) is < cp_min."""
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if conditional_power(mid, k, delta, se1y, K, alpha) < cp_min:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

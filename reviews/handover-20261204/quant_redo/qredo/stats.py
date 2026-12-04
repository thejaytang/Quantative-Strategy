"""Core statistics (numpy + math only; no scipy).

Conventions
- Returns are simple daily returns; ANN = 252 periods per year.
- "Excess" always means minus the daily risk-free rate (Ken French RF, BIL after French ends).
- Sharpe ratios are annualised unless a name ends in ``_pp`` (per period).
- Kurtosis is the raw (non-excess) fourth standardised moment: 3 for a normal distribution.
"""
from __future__ import annotations
import math
import numpy as np

ANN = 252
EULER = 0.5772156649015329


# ---------------------------------------------------------------- normal distribution
def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF (Acklam rational approximation + 2 Newton/Halley steps; |err| < 1e-12)."""
    if not 0.0 < p < 1.0:
        if p == 0.0:
            return -math.inf
        if p == 1.0:
            return math.inf
        raise ValueError(f"p must be in [0,1], got {p}")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        x = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    elif p > 1 - pl:
        q = math.sqrt(-2 * math.log(1 - p))
        x = -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    else:
        q = p - 0.5
        r = q * q
        x = (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
    for _ in range(2):
        e = norm_cdf(x) - p
        u = e * math.sqrt(2 * math.pi) * math.exp(x * x / 2)
        x = x - u / (1 + x * u / 2)
    return x


# ---------------------------------------------------------------- moments and Sharpe
def _arr(r) -> np.ndarray:
    a = np.asarray(r, dtype=float)
    a = a[~np.isnan(a)]
    return a


def sharpe_pp(r) -> float:
    a = _arr(r)
    if len(a) < 3:
        return float("nan")
    s = a.std(ddof=1)
    return float(a.mean() / s) if s > 0 else float("nan")


def sharpe(r) -> float:
    """Annualised Sharpe of a return (or excess-return) series."""
    return sharpe_pp(r) * math.sqrt(ANN)


def skew_kurt(r) -> tuple[float, float]:
    """Sample skewness and raw kurtosis (normal = 3), population-moment estimator as in Bailey & Lopez de Prado."""
    a = _arr(r)
    m = a.mean()
    s = a.std(ddof=0)
    if s == 0:
        return 0.0, 3.0
    z = (a - m) / s
    return float((z ** 3).mean()), float((z ** 4).mean())


def sharpe_se_pp(sr_pp: float, T: int, skew: float = 0.0, kurt: float = 3.0) -> float:
    """Std. error of a per-period Sharpe estimate under non-normal iid returns (Mertens 2002; Bailey & LdP 2012)."""
    v = 1.0 - skew * sr_pp + (kurt - 1.0) / 4.0 * sr_pp ** 2
    return math.sqrt(max(v, 1e-12) / max(T - 1, 1))


def sharpe_z(r) -> dict:
    """Test statistic for H0: Sharpe <= 0, naive (sqrt(T)*SR) and non-normality-adjusted."""
    a = _arr(r)
    T = len(a)
    sr = sharpe_pp(a)
    sk, ku = skew_kurt(a)
    return dict(T=T, sr_pp=sr, sr_ann=sr * math.sqrt(ANN), skew=sk, kurt=ku,
                z_naive=sr * math.sqrt(T), z_adj=sr / sharpe_se_pp(sr, T, sk, ku))


def psr(sr_pp: float, T: int, sr_star_pp: float = 0.0, skew: float = 0.0, kurt: float = 3.0) -> float:
    """Probabilistic Sharpe Ratio: P(true SR > sr_star) (Bailey & Lopez de Prado 2012)."""
    return norm_cdf((sr_pp - sr_star_pp) / sharpe_se_pp(sr_pp, T, skew, kurt))


def expected_max_sr_pp(N: float, var_sr_pp: float) -> float:
    """E[max of N iid zero-skill Sharpe estimates] (per period), Bailey & LdP (2014) false-strategy theorem."""
    if N <= 1:
        return 0.0
    return math.sqrt(var_sr_pp) * ((1 - EULER) * norm_ppf(1 - 1.0 / N) + EULER * norm_ppf(1 - 1.0 / (N * math.e)))


def dsr(r=None, N: float = 1, *, sr_pp: float | None = None, T: int | None = None, skew: float | None = None,
        kurt: float | None = None, var_sr_ann: float | None = None) -> dict:
    """Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014).

    Pass a daily excess-return series ``r`` (preferred) or (sr_pp, T, skew, kurt).
    ``N``: number of trials from the ledger (all of them, including failed/discarded).
    ``var_sr_ann``: cross-trial variance of *annualised* Sharpe estimates (from the ledger). If None, the
    zero-skill sampling variance 1/(T-1) per period is used (the conservative-by-construction null).
    """
    if r is not None:
        a = _arr(r)
        T = len(a)
        sr_pp = sharpe_pp(a)
        skew, kurt = skew_kurt(a)
    skew = 0.0 if skew is None else skew
    kurt = 3.0 if kurt is None else kurt
    v_pp = 1.0 / (T - 1) if var_sr_ann is None else var_sr_ann / ANN
    sr0 = expected_max_sr_pp(N, v_pp)
    z = (sr_pp - sr0) / sharpe_se_pp(sr_pp, T, skew, kurt)
    return dict(N=N, T=T, sr_ann=sr_pp * math.sqrt(ANN), sr0_ann=sr0 * math.sqrt(ANN), z=z, dsr=norm_cdf(z),
                var_source="ledger" if var_sr_ann is not None else "null 1/(T-1)")


def min_track_record_years(sr_ann: float, sr_star_ann: float = 0.0, alpha: float = 0.05, skew: float = 0.0,
                           kurt: float = 3.0) -> float:
    """Minimum track record length (Bailey & LdP 2012) in years for PSR(sr_star) >= 1-alpha."""
    sr, s0 = sr_ann / math.sqrt(ANN), sr_star_ann / math.sqrt(ANN)
    if sr <= s0:
        return math.inf
    z = norm_ppf(1 - alpha)
    T = 1 + (1 - skew * sr + (kurt - 1) / 4 * sr * sr) * (z / (sr - s0)) ** 2
    return T / ANN


def required_years(sr_ann: float, N: int = 1, alpha: float = 0.05, power: float = 0.5) -> float:
    """Years of daily data needed for a one-sided Bonferroni test at level alpha/N to detect a true annual
    Sharpe ``sr_ann`` with the given power (power=0.5 reproduces the (z/SR)^2 rule in redo_plan.md §0)."""
    z = norm_ppf(1 - alpha / N) + (norm_ppf(power) if power != 0.5 else 0.0)
    return (z / sr_ann) ** 2


# ---------------------------------------------------------------- multiple testing
def bonferroni_z(N: int, alpha: float = 0.05) -> float:
    """One-sided critical z for family-wise level alpha over N trials."""
    return norm_ppf(1 - alpha / max(N, 1))


def holm(pvals, alpha: float = 0.05) -> np.ndarray:
    """Holm step-down; returns boolean reject array in the input order."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    rej = np.zeros(m, bool)
    for i, k in enumerate(order):
        if p[k] <= alpha / (m - i):
            rej[k] = True
        else:
            break
    return rej


def bh(pvals, q: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Benjamini–Hochberg. Returns (reject mask, BH-adjusted q-values), both in input order."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order] * m / np.arange(1, m + 1)
    qv = np.minimum.accumulate(ranked[::-1])[::-1]
    qv = np.minimum(qv, 1.0)
    out_q = np.empty(m)
    out_q[order] = qv
    return out_q <= q, out_q


# ---------------------------------------------------------------- simple performance block
def perf(r, rf=None) -> dict:
    """Headline metrics for a daily simple-return series; rf aligned (same length) or None."""
    a = np.asarray(r, float)
    eq = np.r_[1.0, np.cumprod(1 + a)]
    out = dict(n=int(len(a)), years=len(a) / ANN, sharpe_raw=sharpe(a),
               cagr=float(eq[-1] ** (ANN / len(a)) - 1) if len(a) else float("nan"),
               vol=float(a.std(ddof=1) * math.sqrt(ANN)),
               mdd=float((eq / np.maximum.accumulate(eq) - 1).min()))
    if rf is not None:
        ex = a - np.asarray(rf, float)
        out["sharpe_ex"] = sharpe(ex)
    return out

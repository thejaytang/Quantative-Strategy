"""Shared stats helpers (numpy only + math.erf; no scipy needed)."""
import math, numpy as np, pandas as pd
ANN = 252
SQ = math.sqrt
def Phi(x): return 0.5 * (1 + math.erf(x / SQ(2)))
def Phi_inv(p):
    # Acklam-style rational approximation refined by Newton steps
    if p <= 0: return -math.inf
    if p >= 1: return math.inf
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = SQ(-2 * math.log(p)); x = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    elif p > 1 - pl:
        q = SQ(-2 * math.log(1 - p)); x = -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    else:
        q = p - 0.5; r = q * q
        x = (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
    for _ in range(2):
        e = Phi(x) - p; u = e * SQ(2 * math.pi) * math.exp(x * x / 2); x = x - u / (1 + x * u / 2)
    return x

def sharpe(r):
    r = np.asarray(r, float); s = r.std(ddof=1)
    return float(r.mean() / s * SQ(ANN)) if s > 0 else float("nan")

def metrics(r, rf=None):
    """r, rf: pd.Series of daily simple returns on the same index."""
    r = r.dropna(); eq = np.r_[1.0, (1 + r).cumprod().to_numpy()]
    out = dict(n=int(len(r)), years=round(len(r) / ANN, 2), sharpe=sharpe(r), cagr=float(eq[-1] ** (ANN / len(r)) - 1),
               vol=float(r.std(ddof=1) * SQ(ANN)), mdd=float((eq / np.maximum.accumulate(eq) - 1).min()))
    if rf is not None:
        ex = r - rf.reindex(r.index).fillna(0.0); out["sharpe_ex"] = sharpe(ex)
        out["t_ex"] = float(ex.mean() / ex.std(ddof=1) * SQ(len(ex)))
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}

def block_idx(T, B, rng, block=21):
    nb = math.ceil(T / block)
    starts = rng.integers(0, T, size=(B, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % T
    return idx.reshape(B, -1)[:, :T]

def boot_sharpe_diff(a, b, rf, B=4000, block=21, seed=7):
    """Circular block bootstrap of excess-Sharpe difference (a - b); a,b,rf aligned daily Series."""
    df = pd.concat([a, b, rf], axis=1).dropna(); X = df.to_numpy(); ea, eb = X[:, 0] - X[:, 2], X[:, 1] - X[:, 2]
    T = len(X); rng = np.random.default_rng(seed); d = np.empty(B); done = 0
    obs = float(ea.mean() / ea.std(ddof=1) * SQ(ANN) - eb.mean() / eb.std(ddof=1) * SQ(ANN))
    while done < B:
        n = min(250, B - done); I = block_idx(T, n, rng, block)
        A, Bb = ea[I], eb[I]
        d[done:done + n] = A.mean(1) / A.std(1, ddof=1) * SQ(ANN) - Bb.mean(1) / Bb.std(1, ddof=1) * SQ(ANN); done += n
    centered = d - d.mean()
    return dict(diff=round(obs, 4), ci95=[round(float(np.percentile(d, 2.5)), 3), round(float(np.percentile(d, 97.5)), 3)],
                p_one_sided=round(float((centered >= obs).mean()), 4), n=T)

def boot_sharpe_ci(a, rf, B=4000, block=21, seed=11):
    df = pd.concat([a, rf], axis=1).dropna(); e = (df.iloc[:, 0] - df.iloc[:, 1]).to_numpy(); T = len(e)
    rng = np.random.default_rng(seed); out = np.empty(B); done = 0
    while done < B:
        n = min(250, B - done); I = block_idx(T, n, rng, block); A = e[I]
        out[done:done + n] = A.mean(1) / A.std(1, ddof=1) * SQ(ANN); done += n
    return [round(float(np.percentile(out, 2.5)), 3), round(float(np.percentile(out, 97.5)), 3)]

EULER = 0.5772156649015329
def sr0_threshold(N, var_sr):
    """Expected max Sharpe (per-period units) under N independent zero-skill trials (Bailey & Lopez de Prado 2014)."""
    return SQ(var_sr) * ((1 - EULER) * Phi_inv(1 - 1 / N) + EULER * Phi_inv(1 - 1 / (N * math.e)))

def dsr(sr_ann, years, N, skew=0.0, kurt=3.0, var_ann=None):
    """Deflated Sharpe Ratio. sr_ann annualised; T = years*252 obs; var_ann = variance of annualised Sharpe estimates across trials.
    Default null: var of a Sharpe estimate from T obs = 1/T per-period -> annualised 252/T... implemented in per-period units."""
    T = max(years * ANN, 3.0); sr = sr_ann / SQ(ANN)
    v = (1.0 / (T - 1)) if var_ann is None else var_ann / ANN
    s0 = sr0_threshold(N, v)
    den = SQ(max(1 - skew * sr + (kurt - 1) / 4 * sr * sr, 1e-9))
    z = (sr - s0) * SQ(T - 1) / den
    return dict(sr0_ann=round(s0 * SQ(ANN), 3), z=round(z, 3), dsr=round(Phi(z), 4))

"""Independent spot-check of 148 (start-to-high momentum, US24) and 543 (25 fixed mega-caps).
Public free Yahoo data via yfinance only; read-only; no broker/order code.
Question: how much of the headline is explained by the retrospectively selected (survivor) universe?
Method: (a) re-implement 148 headline rule independently; (b) equal-weight monthly-rebalanced
portfolio of the same universe; (c) Monte Carlo of random top-N picks from same universe;
(d) for 543, equal-weight of its 25 names vs SPY over its 2015-2024 window.
"""
import sys, json, numpy as np, pandas as pd, yfinance as yf
from pathlib import Path
OUT = Path(__file__).resolve().parent
CACHE = OUT / "prices_cache.csv.gz"
US24 = "AAPL MSFT AMZN GOOGL META NVDA JPM BAC GS MS XOM CVX COP SLB WMT COST PG KO PEP JNJ PFE MRK HD LOW".split()
U543 = "AAPL NVDA MSFT AVGO ORCL JNJ ABBV LLY UNH ABT BRK-B JPM V BAC MA AMZN TSLA HD MCD BKNG WMT COST KO PG PM".split()
EXTRA = ["SPY", "BIL"]
ALL = sorted(set(US24) | set(U543) | set(EXTRA))
if CACHE.exists():
    px = pd.read_csv(CACHE, header=[0, 1], index_col=0, parse_dates=True)
else:
    raw = yf.download(ALL, start="2005-12-01", end="2026-01-01", auto_adjust=True, progress=False, threads=4)
    px = raw[["Open", "Close"]]
    px.to_csv(CACHE, compression="gzip")
O, C = px["Open"], px["Close"]
cal = C["SPY"].dropna().index
O, C = O.loc[cal], C.loc[cal]
ANN = 252

def met(r):
    r = r.dropna(); eq = (1 + r).cumprod(); vol = r.std(ddof=1)
    return dict(cagr=round(eq.iloc[-1] ** (ANN / len(r)) - 1, 4), sharpe=round(r.mean() / vol * np.sqrt(ANN), 3),
                mdd=round((eq / eq.cummax() - 1).min(), 4), n=len(r))

def sim(targets, dates, fee_bps=5.0):
    """targets: dict fill_date -> list of tickers (equal weight). Fill at open, mark at close."""
    fee = fee_bps / 1e4; cols = list(C.columns); idx = {t: i for i, t in enumerate(cols)}
    units = np.zeros(len(cols)); cash = 1.0; prev = 1.0; out = []
    marks = C.combine_first(O).ffill()
    earlier = [d for d in targets if d < dates[0]]; pend = targets[max(earlier)] if earlier else None
    for d in dates:
        pend = targets.get(d, pend)
        if pend is not None:
            op = O.loc[d].to_numpy(); w = np.zeros(len(cols))
            if pend: w[[idx[t] for t in pend]] = 1 / len(pend)
            rel = (units > 0) | (w > 0)
            if np.isfinite(op[rel]).all():
                sop = np.where(rel, op, 1.0); vals = units * sop; cap = cash + vals.sum(); ow = vals / cap
                frac = 1 - fee * np.abs(w - ow).sum()  # first-order cost
                units = cap * frac * w / sop; cash = 0.0 if pend else cap; pend = None
        held = units > 0; nav = cash + units[held] @ marks.loc[d].to_numpy()[held]
        out.append(nav / prev - 1); prev = nav
    return pd.Series(out, index=dates)

def month_ends(index):
    m = index.to_period("M"); return np.flatnonzero(m[:-1] != m[1:])

def s2h_targets(universe, top_n=6, form=231, skip=21, min_elig=16, rng=None, ew=False):
    st = C[sorted(universe)]; T = {}
    for row in month_ends(C.index):
        end = row - skip; start = end - form + 1; fill = C.index[row + 1]
        if start < 0: T[fill] = ["BIL"]; continue
        win = st.iloc[start:end + 1].dropna(axis=1)
        if win.shape[1] < min_elig: T[fill] = ["BIL"]; continue
        if ew: T[fill] = list(win.columns); continue
        if rng is not None: T[fill] = list(rng.choice(win.columns, top_n, replace=False)); continue
        score = np.log(win.max() / win.iloc[0])
        T[fill] = list(score.rank(method="average", ascending=False).sort_values(kind="stable").index[:top_n])
    return T

res = {}
d148 = cal[(cal >= "2007-01-01") & (cal <= "2025-12-31")]
periods = {"is": ("2007-01-01", "2016-12-31"), "oos": ("2017-01-01", "2025-12-31"), "full": ("2007-01-01", "2025-12-31")}
s2h = sim(s2h_targets(US24), d148)
ew24 = sim(s2h_targets(US24, ew=True), d148)
spy = sim({d148[0]: ["SPY"]}, d148)
res["148"] = {k: {p: met(v.loc[a:b]) for p, (a, b) in periods.items()} for k, v in
              {"start_to_high_top6": s2h, "equal_weight_eligible_US24": ew24, "SPY_bh": spy}.items()}
rng = np.random.default_rng(20261204); rs = []
for i in range(200):
    rs.append(met(sim(s2h_targets(US24, rng=rng), d148))["sharpe"])
rs = np.array(rs); res["148"]["random_top6_200draws_full_sharpe"] = dict(
    mean=round(rs.mean(), 3), p5=round(np.percentile(rs, 5), 3), p50=round(np.median(rs), 3), p95=round(np.percentile(rs, 95), 3),
    share_ge_headline=float((rs >= res["148"]["start_to_high_top6"]["full"]["sharpe"]).mean()))
# 543: equal-weight of its 25 names, monthly rebalance, 2015-2024
d543 = cal[(cal >= "2015-01-01") & (cal <= "2024-12-31")]
T = {}
for row in month_ends(C.index):
    fill = C.index[row + 1] if row + 1 < len(C.index) else None
    if fill is None: continue
    T[fill] = [t for t in U543 if np.isfinite(C[t].iloc[row])]
ew25 = sim(T, d543)
spy2 = sim({d543[0]: ["SPY"]}, d543)
p2 = {"is": ("2015-01-01", "2019-12-31"), "oos": ("2020-01-01", "2024-12-31"), "full": ("2015-01-01", "2024-12-31")}
res["543"] = {k: {p: met(v.loc[a:b]) for p, (a, b) in p2.items()} for k, v in {"equal_weight_25": ew25, "SPY_bh": spy2}.items()}
res["543"]["claimed_full"] = dict(cagr=0.2392, sharpe=1.268, mdd=-0.3044)
print(json.dumps(res, indent=1))
(OUT / "repro_results.json").write_text(json.dumps(res, indent=1))

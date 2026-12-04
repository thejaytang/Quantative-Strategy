"""Historical (already-seen) replay of both registered variants on the frozen qredo snapshot, to calibrate the
forward test's power. This is NOT evidence: 2013-2025 was seen by the authors and the reviewers (R3/R5).
Run: python3 scripts/design_backtest.py   (system python, numpy+pandas; ~1 min; < 300 MB)
Writes results/design_*.{csv,json,md}."""
import sys, os, json, math, time
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import qfwd
from qfwd import portfolio, POOL
from qfwd import power as PW
from qredo.data import load_snapshot
from qredo import stats as S, bootstrap as BS

t0 = time.time()
md = load_snapshot(os.path.join(qfwd.QREDO_DIR, "data"))
START, END = "2013-01-02", "2026-11-30"
res = portfolio.compute(md.close, md.open, md.rf, START, END)
d = res["daily"]
rf = d["rf"].to_numpy()
os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
d.to_csv(os.path.join(ROOT, "results", "design_daily.csv"), float_format="%.10g")
for k, w in res["weights"].items():
    w.to_csv(os.path.join(ROOT, "results", f"design_weights_{k}.csv"), float_format="%.6f")
for k in ("S", "F"):   # qredo evaluate input format
    pd.DataFrame({"ret": d[f"ret_{k}"], "turnover": d[f"to_{k}"]}).to_csv(os.path.join(ROOT, "results", f"series_{k}.csv"), float_format="%.12g")
names = ["S", "F", "EW", "SPY", "SPY60_IEF40", "STATIC587", "INVVOL60"]
summ = {n: S.perf(d[f"ret_{n}"].to_numpy(), rf) | {"turnover_ann": float(d[f"to_{n}"].mean() * 252)} for n in names}
# segment table
seg = {}
for lab, lo, hi in [("2013-2018 (587 IS)", "2013-01-01", "2018-12-31"), ("2019-2025 (587 OOS)", "2019-01-01", "2025-12-31"),
                    ("2024-05..2026-11 (after 1016 paper)", "2024-05-01", END), ("2025-10..2026-11 (after 587 paper)", "2025-10-01", END),
                    ("2026-01..2026-11 (after both authors' samples)", "2026-01-01", END)]:
    m = (d.index >= lo) & (d.index <= hi)
    seg[lab] = {"years": float(m.sum() / 252), **{n: S.sharpe(d.loc[m, f"ret_{n}"].to_numpy() - rf[m]) for n in names}}
# paired bootstraps
pairs = [("S", "EW"), ("F", "EW"), ("F", "S"), ("S", "SPY"), ("F", "SPY"), ("S", "SPY60_IEF40"), ("F", "SPY60_IEF40"),
         ("S", "STATIC587"), ("F", "STATIC587"), ("S", "INVVOL60"), ("F", "INVVOL60")]
boot = {}
for a, b in pairs:
    x = BS.sharpe_diff(d[f"ret_{a}"].to_numpy() - rf, d[f"ret_{b}"].to_numpy() - rf, B=4000, block=21, seed=20261204)
    act = d[f"ret_{a}"].to_numpy() - d[f"ret_{b}"].to_numpy()
    x["active_ann_mean"] = float(act.mean() * 252); x["tracking_error_ann"] = float(act.std(ddof=1) * math.sqrt(252))
    x["information_ratio"] = x["active_ann_mean"] / x["tracking_error_ann"]
    x["se_one_year"] = x["se"] * math.sqrt(x["T"] / 252)
    x["corr_daily"] = float(np.corrcoef(d[f"ret_{a}"], d[f"ret_{b}"])[0, 1])
    boot[f"{a}-{b}"] = x
# similarity to the two source strategies (author series, already extracted in quant_redo/examples/series)
sim = {}
s1016 = pd.read_csv(os.path.join(qfwd.QREDO_DIR, "examples", "series", "1016_daily.csv"), index_col=0, parse_dates=True)
ci = d.index.intersection(s1016.index)
for k in ("S", "F", "EW"):
    sim[f"corr_{k}_vs_1016_author"] = float(np.corrcoef(d.loc[ci, f"ret_{k}"], s1016.loc[ci, "ret"])[0, 1])
sim["n_days_1016_overlap"] = len(ci)
sim["sharpe_ex_1016_author_same_window"] = S.sharpe(s1016.loc[ci, "ret"].to_numpy() - md.rf_on(ci).to_numpy())
sim["sharpe_ex_S_same_window"] = S.sharpe(d.loc[ci, "ret_S"].to_numpy() - md.rf_on(ci).to_numpy())
sim["sharpe_ex_F_same_window"] = S.sharpe(d.loc[ci, "ret_F"].to_numpy() - md.rf_on(ci).to_numpy())
sim["corr_S_F"] = float(np.corrcoef(d["ret_S"], d["ret_F"])[0, 1])
wS, wF = res["weights"]["S"], res["weights"]["F"]
sim["mean_weights_S"] = wS.mean().round(4).to_dict(); sim["mean_weights_F"] = wF.mean().round(4).to_dict()
sim["mean_abs_weight_gap_S_F"] = float((wS - wF).abs().sum(axis=1).mean() / 2)
sim["share_months_any_asset_at_cap_S"] = float((wS >= 0.6 - 1e-9).any(axis=1).mean())
sim["share_months_any_asset_at_cap_F"] = float((wF >= 0.6 - 1e-9).any(axis=1).mean())
# cost tiers (first-order, as qredo)
tiers = {}
for mlt in (0, 1, 2, 4):
    row = {}
    for n in names:
        r = d[f"ret_{n}"].to_numpy() + d[f"to_{n}"].to_numpy() * (portfolio.COST_BPS - mlt * portfolio.COST_BPS) / 1e4
        row[n] = S.sharpe(r - rf)
    tiers[f"{mlt}x ({mlt * portfolio.COST_BPS:g} bp)"] = row
# power
pw = PW.power_block(boot)
out = dict(window=[str(d.index[0].date()), str(d.index[-1].date())], years=len(d) / 252, snapshot_sha256=md.snapshot_sha256,
           summary=summ, segments=seg, bootstrap=boot, similarity=sim, cost_tiers=tiers, power=pw, seconds=time.time() - t0)
json.dump(out, open(os.path.join(ROOT, "results", "design_summary.json"), "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("window", "years", "seconds")}, indent=1))
for n in names:
    print(f"{n:12s} exSR {summ[n]['sharpe_ex']:.3f} cagr {summ[n]['cagr']:.3%} vol {summ[n]['vol']:.3%} mdd {summ[n]['mdd']:.1%} to {summ[n]['turnover_ann']:.2f}")
for k, x in boot.items():
    print(f"{k:16s} diff {x['diff']:+.3f} CI [{x['ci'][0]:+.3f},{x['ci'][1]:+.3f}] p {x['p_one_sided']:.3f} se1y {x['se_one_year']:.3f} IR {x['information_ratio']:+.3f} TE {x['tracking_error_ann']:.3%} corr {x['corr_daily']:.3f}")
print(json.dumps(seg, indent=1)); print(json.dumps(sim, indent=1)); print(json.dumps(tiers, indent=1)); print(json.dumps(pw, indent=1))

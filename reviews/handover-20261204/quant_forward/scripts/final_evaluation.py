"""Prepare the qredo inputs for an annual look or the final decision (read-only w.r.t. the ledger: it only PRINTS
the qredo commands; opening the lockbox is a deliberate, once-only human step).

  python3 scripts/final_evaluation.py --panel data/snapshots/panel_YYYY-MM-DD.csv.gz --out results/final_YYYY [--no-french]

Writes into --out:
  snapshot/  qredo-format frozen snapshot (yahoo_adjclose.csv.gz, yahoo_adjopen.csv.gz, french_daily.csv,
             SNAPSHOT.sha256) built from the qfwd panel (own total-return series) + Ken French daily RF (public zip);
  series_S.csv, series_F.csv          ret, turnover from 2013-01-02 (qredo evaluate --returns)
  weights_S.csv, weights_F.csv        monthly target weights (qredo evaluate --weights)
  COMMANDS.txt                        the exact qredo commands for this look"""
import argparse, gzip, hashlib, io, os, sys, urllib.request, zipfile
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import qfwd
from qfwd import data as D, portfolio as P, POOL

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"


def french_rf() -> pd.DataFrame:
    with urllib.request.urlopen(urllib.request.Request(FRENCH, headers=D.UA), timeout=60) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    txt = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    rows = []
    for line in txt:
        p = [x.strip() for x in line.split(",")]
        if len(p) == 5 and p[0].isdigit() and len(p[0]) == 8:
            rows.append((pd.Timestamp(p[0]), *[float(x) / 100 for x in p[1:]]))
    df = pd.DataFrame(rows, columns=["date", "MktRF", "SMB", "HML", "RF"]).set_index("date")
    return df


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--no-french", action="store_true", help="reuse ../quant_redo/data/french_daily.csv (offline)")
    a = ap.parse_args()
    pan = D.load_snapshot(a.panel)
    snap = os.path.join(a.out, "snapshot"); os.makedirs(snap, exist_ok=True)
    for k in ("adjclose", "adjopen"):
        df = pan[k].copy(); df.index.name = "date"
        df.to_csv(os.path.join(snap, f"yahoo_{k}.csv.gz"), float_format="%.10g", compression={"method": "gzip", "mtime": 0})
    ff = pd.read_csv(os.path.join(qfwd.QREDO_DIR, "data", "french_daily.csv"), index_col=0, parse_dates=True) if a.no_french else french_rf()
    ff.index.name = "date"; ff.to_csv(os.path.join(snap, "french_daily.csv"))
    with open(os.path.join(snap, "SNAPSHOT.sha256"), "w") as f:
        for n in ("yahoo_adjclose.csv.gz", "yahoo_adjopen.csv.gz", "french_daily.csv"):
            f.write(f"{sha(os.path.join(snap, n))}  {n}\n")
    from qredo.data import load_snapshot
    md = load_snapshot(snap)                       # verifies hashes, builds RF (French, then BIL)
    sess = md.close.index[md.close[POOL].notna().all(axis=1)]
    res = P.compute(md.close.loc[sess], md.open.loc[sess], md.rf, "2013-01-02")
    d = res["daily"]
    for v in ("S", "F"):
        pd.DataFrame({"ret": d[f"ret_{v}"], "turnover": d[f"to_{v}"]}).to_csv(os.path.join(a.out, f"series_{v}.csv"), float_format="%.12g")
        res["weights"][v].to_csv(os.path.join(a.out, f"weights_{v}.csv"), float_format="%.8f")
    rel = os.path.relpath(a.out, ROOT)
    cmd = f"""# run from {ROOT}
# Q = python3 -c "import sys; sys.path.insert(0, '.'); import qfwd; from qredo.cli import main; main(sys.argv[1:])"
# snapshot sha (qredo combined): {md.snapshot_sha256}; data through {sess[-1].date()}
#
# Annual look (no lockbox): the decision is the qfwd report (python3 -m qfwd report --panel {a.panel}), not qredo.
#
# FINAL decision only (efficacy crossing, futility/catastrophe stop, or 2036-12-31). ONCE per family, S only:
$Q open-lockbox --prereg prereg_587_1016.md --ledger trials.csv --trial LB-H-2026-587-1016-S --snapshot {rel}/snapshot
$Q evaluate --prereg prereg_587_1016.md --ledger trials.csv --trial LB-H-2026-587-1016-S --lockbox \\
   --returns {rel}/series_S.csv --weights {rel}/weights_S.csv --snapshot {rel}/snapshot --out {rel}/qredo_final
# F is reported by the qfwd report (H2, fixed sequence); do NOT open a second lockbox for it (that would mark the family contaminated).
"""
    open(os.path.join(a.out, "COMMANDS.txt"), "w").write(cmd)
    print(cmd)


if __name__ == "__main__":
    main()

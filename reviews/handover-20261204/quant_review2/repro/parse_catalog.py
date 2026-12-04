"""Parse the 197-strategy catalog (from quant_review) + sample dates from the strategy file headers (read-only)."""
import re, glob, json
from pathlib import Path
CAT = Path("/workspace/handover/quant_review/catalog_all_197.md")
STRAT = Path("/workspace/quant_repo_staging/Quantative-Strategy/strategies")
D = r"(\d{4}-\d\d-\d\d)"
def num(x):
    x = x.strip()
    try: return float(x)
    except: return None
def parse():
    rows = {}
    for line in CAT.read_text(encoding="utf8").splitlines():
        if not re.match(r"\| \d{3} \|", line): continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        rows[c[0]] = dict(id=c[0], file=c[1], status=c[2], risk=c[3].replace("*", ""), sharpe=num(c[4]), sharpe_ex=num(c[5]),
                          bench_sharpe=num(c[6]), cagr=num(c[7]), bench_cagr=num(c[8]), oos_sharpe=num(c[9]),
                          params=int(c[10]) if c[10].isdigit() else None, flags=c[11].replace("*", ""))
    for f in sorted(STRAT.glob("[0-9]*.py")):
        i = f.name[:3]
        if i not in rows: continue
        h = f.read_text(encoding="utf8").split("# === CODE START")[0]
        k = h.find("data_range")
        seg = h[k:k + 400]
        j = seg.find("IS/OOS"); seg = seg[:j] if j > 0 else seg
        ds = re.findall(D, seg)
        if len(ds) >= 2: rows[i]["start"], rows[i]["end"] = ds[0], ds[-1]
        m = re.search(r"IS/OOS split:(.{0,500})", h, re.S)
        if m and "end" in rows[i]:
            ds2 = re.findall(D, m.group(1).split("Costs and slippage")[0])
            if ds2 and max(ds2) > rows[i]["end"] and max(ds2) <= "2026-12-04": rows[i]["end"] = max(ds2)
        if m:
            m2 = re.search(r"(?:OOS|样本外)[^0-9]{0,40}" + D, m.group(1))
            if m2: rows[i]["oos_start"] = m2.group(1)
        mm = re.search(r"\n\s+full: .*?ann_vol=([-\d.eE]+)", h)
        if mm: rows[i]["ann_vol"] = float(mm.group(1))
    return rows
if __name__ == "__main__":
    r = parse(); acc = [v for v in r.values() if v["status"] == "ACCEPTED"]
    print(len(r), len(acc), sum(1 for v in acc if v["sharpe"] is not None), sum(1 for v in acc if "start" in v),
          sum(1 for v in acc if "oos_start" in v), sum(1 for v in acc if "ann_vol" in v))
    for v in acc:
        if "start" not in v or v["sharpe"] is None: print(v["id"], v["file"], v.get("start"), v["sharpe"])

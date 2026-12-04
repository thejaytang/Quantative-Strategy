"""Numbers quoted in prereg_587_1016.md §4 (computed from results/design_summary.json; deterministic seeds).
Run: python3 scripts/power_for_prereg.py  -> results/power_prereg.json"""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import qfwd
from qfwd import power as PW
D = json.load(open(os.path.join(ROOT, "results", "design_summary.json")))
b = D["bootstrap"]
out = {"obf_boundaries_by_year": {str(2026 + k): round(c, 4) for k, c in enumerate(PW.boundaries(), start=1)}}
for key in ("S-EW", "F-S", "S-SPY60_IEF40", "S-STATIC587"):
    x = b[key]; se = x["se_one_year"]; dl = x["diff"]
    row = dict(hist_diff=dl, hist_ci=x["ci"], se_one_year=se, equivalent_target_sharpe=dl / se if dl > 0 else None)
    for lab, d in (("hist", dl), ("half", dl / 2), ("d0.10", 0.10), ("d0.20", 0.20), ("d0.30", 0.30)):
        if d <= 0:
            continue
        row[lab] = dict(delta=d, years_50=PW.years_needed(d, se, power=0.5), years_80=PW.years_needed(d, se, power=0.8),
                        seq_power_by_2036=PW.sequential_power(d, se)["power_by_year"][10])
    if dl > 0:
        row["futility_z_cp10_under_hist"] = {str(2026 + k): round(PW.futility_z(k, dl, se), 3) for k in range(2, 10)}
    out[key] = row
# type-I check of the sequential design: probability of ever crossing under delta = 0
out["type1_check_delta0"] = PW.sequential_power(1e-12, 1.0, n=400_000, seed=99)["power_by_year"]
json.dump(out, open(os.path.join(ROOT, "results", "power_prereg.json"), "w"), indent=1)
print(json.dumps(out, indent=1))

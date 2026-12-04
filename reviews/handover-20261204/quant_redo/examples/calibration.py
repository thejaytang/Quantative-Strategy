"""Operating characteristics of the gate set on synthetic data with known skill (size and power).

For several synthetic markets (seeds) and skill levels, run the full evaluate() with an opened, clean lockbox
(design 50% / validation 25% / lockbox 25% of 30 years) and a small ledger (N = 3), and tabulate how often each
gate passes and how often the final status is EVIDENCE. Skill 0 = zero-skill (must essentially never pass).
Single process; ~5–8 minutes; writes examples/calibration/calibration.{json,md}.
"""
import json, os, sys, time, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
from qredo import synth, prereg as PR, workflow as WF
from qredo.evaluate import evaluate
from qredo.ledger import Ledger
from conftest import make_spec_dict

OUT = os.path.join(ROOT, "examples", "calibration")
os.makedirs(OUT, exist_ok=True)
QUICK = dict(n_boot=1000, n_placebo=300)
plan = [(0.0, 10), (0.3, 6), (0.6, 6), (0.9, 6)]  # (skill, strategy seeds per market)
markets = [11, 12, 13, 14]
rows = []
t0 = time.time()
for ms in markets:
    md, truth = synth.make_market(seed=ms, years=30)
    for skill, nseeds in plan:
        for s in range(nseeds):
            with tempfile.TemporaryDirectory() as td:
                spec_d = make_spec_dict(md, truth["pool"], target=1.0)
                pre = os.path.join(td, "p.md")
                open(pre, "w").write("```json\n" + json.dumps(spec_d) + "\n```\n")
                L = Ledger(os.path.join(td, "t.csv"))
                L.append(trial_id="BF", family_id="legacy", hypothesis_id="legacy", kind="backfill", status="reported", n_trials=2)
                WF.register(pre, L)
                WF.log_trial(pre, L, "t", "full", {"skill": skill}, md.snapshot_sha256)
                WF.open_lockbox(pre, L, "LB", md.snapshot_sha256, {})
                strat, _ = synth.make_strategy(md, truth, skill, seed=1000 + s)
                rep = evaluate(PR.load(pre), strat, md, L, "LB", open_lockbox=True, quick=QUICK, seed=ms * 100 + s)
                rows.append(dict(market=ms, skill=skill, seed=s, status=rep["status"], gates=rep["gates"],
                                 sr_ex=rep["layer1_cash"]["sharpe_ex"], ew_diff=rep["bootstrap_vs_benchmarks"]["EW@1x"]["diff"],
                                 placebo_pct=rep["placebo"]["1x"]["pct"], dsr=rep["multiple_testing"]["dsr"]["dsr"]))
        print(ms, skill, f"{time.time()-t0:.0f}s", flush=True)
json.dump(rows, open(os.path.join(OUT, "calibration.json"), "w"), indent=1, default=float)
gates = list(rows[0]["gates"].keys())
L_ = ["# Gate operating characteristics on synthetic data (30y, monthly top-2 of 5, 5 bp, N=3, target SR 1.0)\n",
      "| skill | runs | mean excess SR | mean diff vs EW | " + " | ".join(gates) + " | EVIDENCE |",
      "|---|---|---|---|" + "---|" * (len(gates) + 1)]
for skill, _ in plan:
    rs = [r for r in rows if r["skill"] == skill]
    rate = lambda k: np.mean([bool(r["gates"][k]) for r in rs if r["gates"][k] is not None]) if any(r["gates"][k] is not None for r in rs) else float("nan")
    L_.append(f"| {skill} | {len(rs)} | {np.mean([r['sr_ex'] for r in rs]):.2f} | {np.mean([r['ew_diff'] for r in rs]):.2f} | "
              + " | ".join(f"{rate(k):.2f}" for k in gates) + f" | {np.mean([r['status']=='EVIDENCE' for r in rs]):.2f} |")
L_.append(f"\nruntime {time.time()-t0:.0f}s. Pass rate = share of runs where the gate passed (G7 n/a: no grid supplied).")
open(os.path.join(OUT, "calibration.md"), "w").write("\n".join(L_) + "\n")
print("\n".join(L_))

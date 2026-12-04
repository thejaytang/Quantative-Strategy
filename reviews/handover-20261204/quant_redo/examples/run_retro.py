"""End-to-end example: replay the three strategies that quant_review3/4 flagged as the only ones worth a forward
test (1130, 924, 1016) through the redo framework, as RETRO trials.

- Strategy daily returns/turnover: series/<id>_daily.csv (exported by extract_series.py from byte-identical
  author-code reruns on 2026-12-04 Yahoo data; author headline Sharpe reproduced to 1e-15).
- Ledger: rebuilt from scratch on every run (this is an example artefact). It starts with one backfill row of
  N=3140 (197 strategies + 2943 self-reported pending parameter sets, quant_review3/defects_ranking.md), then a
  registration row and one trial row per strategy -> N = 3143.
- Splits: design = author's in-sample, validation = author OOS up to the paper's arXiv month, lockbox = after
  the arXiv month (the closest thing to unseen data). retro=true, so the best possible status is
  RETRO_PASS_NEEDS_FORWARD.
Run:  cd quant_redo && .venv/bin/python examples/run_retro.py   (single process, ~1–2 min, < 300 MB)
"""
import json, os, sys, time, resource
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from qredo import prereg as PR, workflow as WF, stats as S, bootstrap as BS
from qredo.data import load_snapshot
from qredo.ledger import Ledger
from qredo.evaluate import evaluate, _Ctx
from qredo.report import to_markdown, summary_table, dump_json

EX = os.path.join(ROOT, "examples")
OUT = os.path.join(EX, "retro")
SPECS = {
    "1130": dict(title="Comparing deep learning models for volatility prediction (arXiv 2306.12446) — vol-targeted 5-ETF",
                 pool=["SPY", "QQQ", "GLD", "SLV", "USO"], freq="W", cost=5, start="2012-01-03", design_end="2018-12-31",
                 validation_end="2023-06-30", pub="2023-07-01", ivlb=22),
    "924": dict(title="A robust stochastic control problem with applications to mean-variance (arXiv 2408.08595)",
                pool=["SPY", "TLT", "GLD", "DBC", "BIL"], freq="M", cost=7, start="2009-01-02", design_end="2018-12-31",
                validation_end="2024-08-30", pub="2024-09-01", ivlb=60),
    "1016": dict(title="An asymptotic CVaR measure of risk for Markov chains (published 2024-05) — SPY/TLT/GLD/VNQ",
                 pool=["SPY", "TLT", "GLD", "VNQ"], freq="M", cost=10, start="2010-01-04", design_end="2017-12-31",
                 validation_end="2024-04-30", pub="2024-05-01", ivlb=60),
}
# Reference numbers from the earlier independent reviews, for a consistency check of this implementation.
REF = {"1130": dict(src="quant_review4/repro/results_1130.json", sr_ex=0.7432, ew_diff=0.2138, ew_ci=[0.057, 0.379], spy_diff=-0.0714),
       "924": dict(src="quant_review4/repro/results_924.json", sr_ex=0.7774, ew_diff=0.1214, ew_ci=[-0.287, 0.536], spy_diff=-0.0072),
       "1016": dict(src="quant_review3/repro/results_1016.json", sr_ex=0.9645, ew_diff=0.2001, ew_ci=[-0.066, 0.462], spy_diff=0.1976)}


def write_prereg(id, sp):
    d = {
        "id": f"RETRO-{id}", "family": f"retro-{id}", "registered_at": "2026-12-04T18:45:00+01:00", "author": "Grok Bot (retro replay)",
        "retro": True,
        "hypothesis": {"mechanism": f"as claimed by the paper: {sp['title']}", "direction": "beat same-pool equal weight",
                       "signal": "author strategy.py (byte-identical copy), default config", "params": {"config": "author default"},
                       "falsified_if": "no significant edge vs EW and SPY after N=3143 trials"},
        "universe": {"tickers": sp["pool"], "rule": "author's ex-post ETF list (NOT a point-in-time rule; flagged)", "point_in_time": True},
        "rebalance": sp["freq"],
        "costs": {"bps_per_side": sp["cost"], "series_cost_bps": sp["cost"], "stress_multipliers": [2, 4]},
        "benchmarks": {"pool_ew": True, "passive": ["SPY", "SPY60_IEF40", "SPY_VOLMATCH"],
                       "simple_alternatives": [{"name": f"InvVol{sp['ivlb']}", "type": "invvol", "lookback": sp["ivlb"]}],
                       "gating": ["EW", "SPY", "SPY60_IEF40"]},
        "sample": {"start": sp["start"], "design_end": sp["design_end"], "validation_end": sp["validation_end"], "end": "2025-12-31",
                   "lockbox_min_years": 5, "post_publication_start": sp["pub"]},
        "target_sharpe_ann": 0.5,
        "gates": {"n_boot": 4000, "n_placebo": 1000, "power": 0.5},
        "stopping_rule": "retro replay: one evaluation, no parameter changes", "trial_budget": 1,
    }
    txt = f"""# RETRO-{id} — 回放登记（不是真正的事前登记）

{sp['title']}

- 这是对已经存在、作者和审阅者都看过全部数据的策略的**回放**。`retro: true` 让评估器最多只能给出
  `RETRO_PASS_NEEDS_FORWARD`，锁箱（论文 arXiv 月份之后的数据）视为已污染。
- 资产池是作者的事后名单，`point_in_time` 填 true 只是为了让回放能跑；真正重做时必须换成机械规则。
- 收益序列：`../series/{id}_daily.csv`（作者代码逐字节副本在 2026-12-04 Yahoo 数据上重跑，Sharpe 与文件头一致）。
- 发表日期按 arXiv 编号月份取近似值（{sp['pub']}）。

```json
{json.dumps(d, indent=1, ensure_ascii=False)}
```
"""
    p = os.path.join(OUT, f"prereg_RETRO-{id}.md")
    open(p, "w", encoding="utf-8").write(txt)
    return p


def main():
    t0 = time.time()
    md = load_snapshot(os.path.join(ROOT, "data"))
    led_path = os.path.join(OUT, "trials_retro.csv")
    if os.path.exists(led_path):
        os.remove(led_path)  # example artefact: rebuilt each run (a real ledger is never deleted)
    L = Ledger(led_path)
    L.append(trial_id="BACKFILL-QS-3140", family_id="legacy-Quantative-Strategy", hypothesis_id="legacy", kind="backfill",
             status="reported", n_trials=3140, notes="197 strategies + 2943 self-reported pending parameter sets (quant_review3)")
    reps, series = {}, {}
    for id, sp in SPECS.items():
        pre = write_prereg(id, sp)
        WF.register(pre, L)
        s = pd.read_csv(os.path.join(EX, "series", f"{id}_daily.csv"), index_col=0, parse_dates=True)
        series[id] = s
        rf = md.rf_on(s.index).to_numpy()
        z = S.sharpe_z(s["ret"].to_numpy() - rf)
        WF.log_trial(pre, L, f"RETRO-{id}-full", "full", {"config": "author default"}, md.snapshot_sha256,
                     z["sr_ann"], len(s) / 252, 1 - S.norm_cdf(z["z_adj"]), status="reported", notes="retro replay of author series")
    for id, sp in SPECS.items():
        spec = PR.load(os.path.join(OUT, f"prereg_RETRO-{id}.md"))
        rep = evaluate(spec, series[id], md, L, f"RETRO-{id}-full", open_lockbox=True)
        reps[id] = rep
        dump_json(rep, os.path.join(OUT, f"report_{id}.json"))
        open(os.path.join(OUT, f"report_{id}.md"), "w", encoding="utf-8").write(to_markdown(rep))
        print(id, rep["status"], rep["failed_gates"], f"{time.time()-t0:.0f}s", flush=True)
    # family-level Reality Check / SPA: each strategy vs its own pool EW, common dates
    common = None
    D = {}
    for id, sp in SPECS.items():
        s = series[id]
        s = s.loc[(s.index >= pd.Timestamp(sp["start"])) & (s.index <= pd.Timestamp("2025-12-31"))]
        ctx = _Ctx(md, s.index, sp["pool"], sp["freq"], PR.load(os.path.join(OUT, f"prereg_RETRO-{id}.md")))
        ew, _ = ctx.bench("EW", sp["cost"])
        D[id] = pd.Series(s["ret"].to_numpy() - ew, index=s.index)
        common = D[id].index if common is None else common.intersection(D[id].index)
    M = np.column_stack([D[i].reindex(common).to_numpy() for i in SPECS])
    rc = BS.reality_check(M, B=2000)
    rc["members"] = list(SPECS)
    rc["common_window"] = [str(common[0].date()), str(common[-1].date())]
    # consistency vs earlier reviews
    cons = {}
    for id, ref in REF.items():
        r = reps[id]
        cons[id] = dict(ref_src=ref["src"], excess_sharpe_now=r["layer1_cash"]["sharpe_ex"], excess_sharpe_ref=ref["sr_ex"],
                        ew_diff_now=r["bootstrap_vs_benchmarks"]["EW@1x"]["diff"], ew_diff_ref=ref["ew_diff"],
                        ew_ci_now=r["bootstrap_vs_benchmarks"]["EW@1x"]["ci"], ew_ci_ref=ref["ew_ci"],
                        spy_diff_now=r["bootstrap_vs_benchmarks"]["SPY@1x"]["diff"], spy_diff_ref=ref["spy_diff"])
    summ = dict(family_reality_check_vs_own_EW=rc, consistency_with_quant_review=cons,
                runtime_s=round(time.time() - t0, 1), peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
                ledger_N=L.n_trials(), snapshot_sha256=md.snapshot_sha256)
    json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)
    md_txt = "# Retro replay summary (sorted by DSR)\n\n" + summary_table(list(reps.values()))
    md_txt += (f"\nFamily Reality Check / SPA (each vs own pool EW, {rc['common_window'][0]}–{rc['common_window'][1]}): "
               f"RC p={rc['p_reality_check']:.3f}, SPA_c p={rc['p_spa_c']:.3f}, best={list(SPECS)[rc['best']]} "
               f"({rc['best_mean_ann']*100:.2f}%/yr mean active return)\n")
    open(os.path.join(OUT, "SUMMARY.md"), "w", encoding="utf-8").write(md_txt)
    print(md_txt)
    print(json.dumps(summ, indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()

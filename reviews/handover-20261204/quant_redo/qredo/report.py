"""One-page Markdown rendering of an evaluate() report (首页按 DSR 排序的汇总表 lives in summary_table)."""
from __future__ import annotations
import json, math


def _f(x, nd=3):
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "PASS" if x else "FAIL"
    if isinstance(x, float):
        if math.isnan(x):
            return "nan"
        if math.isinf(x):
            return "∞"
        return f"{x:.{nd}f}"
    return str(x)


def to_markdown(rep: dict) -> str:
    L = []
    L.append(f"# {rep['prereg_id']} · trial {rep['trial_id']} · **{rep['status']}**\n")
    w = rep["window"]
    L.append(f"- window {w['start']} → {w['end']} ({w['years']:.1f}y); lockbox {w['lockbox']}"
             f"{' (contaminated/retro)' if w['lockbox_contaminated'] else ''}; segments "
             + ", ".join(f"{k} {v:.1f}y" for k, v in w["segment_years"].items()))
    L.append(f"- prereg sha256 `{rep['prereg_sha256'][:16]}…`, snapshot `{rep['snapshot_sha256'][:16]}…`, ledger N={rep['ledger']['N_total']}"
             f" (family {rep['ledger']['N_family']}), cross-trial Var(SR)={_f(rep['ledger']['var_sharpe_ann'])}")
    if rep["integrity_errors"]:
        L.append("- **integrity errors:** " + "; ".join(rep["integrity_errors"]))
    for fl in rep["flags"]:
        L.append(f"- flag: {fl}")
    L.append("\n## Gates\n")
    L.append("| gate | result |\n|---|---|")
    for k, v in rep["gates"].items():
        L.append(f"| {k} | {_f(v) if v is not None else 'n/a'} |")
    c = rep["layer1_cash"]
    mt = rep["multiple_testing"]
    L.append("\n## Layer 1 — cash (excess Sharpe, 1× cost)\n")
    L.append(f"excess Sharpe {_f(c['sharpe_ex'])} (block-bootstrap 95% CI {_f(c['sharpe_ci'][0])}…{_f(c['sharpe_ci'][1])}), raw Sharpe {_f(c['sharpe_raw'])}, "
             f"CAGR {_f(c['cagr'])}, vol {_f(c['vol'])}, MDD {_f(c['mdd'])}, skew {_f(c['skew'],2)}, kurt {_f(c['kurt'],1)}")
    L.append(f"\nz (non-normal adj) {_f(c['z_adj'],2)} vs Bonferroni z* {_f(mt['bonferroni_z_crit'],2)} at N={mt['N']}; one-sided p {mt['p_one_sided']:.2e}; "
             f"Holm {'reject' if mt['holm_reject'] else 'keep'}; BH q {_f(mt['bh_q'])}; "
             f"DSR {_f(mt['dsr']['dsr'])} (SR0 {_f(mt['dsr']['sr0_ann'])}, var from {mt['dsr']['var_source']}); "
             f"DSR at N=1/68/540/3140: " + "/".join(_f(v) for v in mt["dsr_sensitivity"].values()))
    L.append("\n## Layers 2–3 — paired circular block bootstrap of excess-Sharpe difference\n")
    L.append("| vs | diff | 95% CI | p (H0: ≤0) |\n|---|---|---|---|")
    for k, b in rep["bootstrap_vs_benchmarks"].items():
        L.append(f"| {k} | {_f(b['diff'])} | [{_f(b['ci'][0])}, {_f(b['ci'][1])}] | {_f(b['p_one_sided'])} |")
    L.append("\n## Layer 4 — random placebo\n")
    for k, p in rep["placebo"].items():
        L.append(f"- {k} cost: strategy at the **{p['pct']*100:.1f}th** percentile of {p['n']} {p['kind']} placebos "
                 f"(placebo median {_f(p['placebo_median'])}, 95th {_f(p['placebo_p95'])})")
    L.append("\n## Cost tiers (excess Sharpe)\n")
    ct = rep["cost_table_excess_sharpe"]
    cols = [k for k in ct[0] if k not in ("multiplier",)]
    L.append("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols))
    for row in ct:
        L.append("| " + " | ".join(_f(row[k]) for k in cols) + " |")
    L.append(f"\nturnover {_f(rep['turnover_ann'],2)}×/yr; breakeven cost vs EW {_f(rep['breakeven_bps_vs_EW'],1)} bps/side")
    L.append("\n## Segments (excess Sharpe, 1× cost)\n")
    segs = rep["segments_excess_sharpe"]
    if segs:
        cols = list(next(iter(segs.values())).keys())
        L.append("| segment | " + " | ".join(cols) + " |\n|---|" + "---|" * len(cols))
        for k, v in segs.items():
            L.append(f"| {k} | " + " | ".join(_f(v[c]) for c in cols) + " |")
    p = rep["power"]
    L.append(f"\n## Power\n\ntarget Sharpe {p['target_sharpe_ann']}: lockbox needs {_f(p['required_lockbox_years'],1)}y "
             f"({_f(p['required_lockbox_years_80pct_power'],1)}y at 80% power), has {_f(p['lockbox_years'],1)}y; "
             f"full sample at N={rep['ledger']['N_total']} would need {_f(p['required_years_full_sample_at_N'],1)}y.")
    if rep.get("pbo"):
        L.append(f"\nPBO (CSCV) {_f(rep['pbo']['pbo'])} over {rep['pbo']['N']} configs")
    return "\n".join(L) + "\n"


def summary_table(reps: list[dict]) -> str:
    """Front-page table, sorted by DSR (redo_plan §7), not by raw Sharpe."""
    reps = sorted(reps, key=lambda r: -r["multiple_testing"]["dsr"]["dsr"])
    L = ["| trial | status | excess SR | vs EW [CI] | vs SPY [CI] | DSR(N) | placebo pct | 2× cost SR | breakeven bps | lockbox SR (yrs) | failed gates |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in reps:
        b = r["bootstrap_vs_benchmarks"]
        ew, spy = b.get("EW@1x"), b.get("SPY@1x")
        lb = r["segments_excess_sharpe"].get("lockbox")
        L.append(f"| {r['trial_id']} | {r['status']} | {_f(r['layer1_cash']['sharpe_ex'])} | "
                 f"{_f(ew['diff'])} [{_f(ew['ci'][0])}, {_f(ew['ci'][1])}] | "
                 + (f"{_f(spy['diff'])} [{_f(spy['ci'][0])}, {_f(spy['ci'][1])}]" if spy else "—")
                 + f" | {_f(r['multiple_testing']['dsr']['dsr'])} ({r['ledger']['N_total']}) | {r['placebo']['1x']['pct']*100:.0f} | "
                 f"{_f(r['cost_table_excess_sharpe'][2]['strategy'])} | {_f(r['breakeven_bps_vs_EW'],0)} | "
                 + (f"{_f(lb['strategy'])} ({lb['years']:.1f})" if lb else "sealed")
                 + f" | {', '.join(r['failed_gates']) or '—'} |")
    return "\n".join(L) + "\n"


def dump_json(rep: dict, path: str):
    def conv(o):
        if hasattr(o, "item"):
            return o.item()
        return str(o)
    json.dump(rep, open(path, "w"), indent=1, default=conv, ensure_ascii=False)

"""End-to-end checks on synthetic data with known skill:
zero-skill strategies must not pass; a genuinely skilled strategy must pass; integrity rules must bite."""
import numpy as np
import pandas as pd
import pytest
from qredo import synth, prereg as PR, workflow as WF, stats as S
from qredo.evaluate import evaluate
from qredo.ledger import Ledger
from qredo.report import to_markdown, summary_table
from conftest import make_spec_dict, write_spec, QUICK


def _setup(tmp_path, md, truth, skill, *, target=1.0, n_backfill=0, open_lb=True, retro=False, seed=1, name="p.md",
           ledger_name="trials.csv", **over):
    spec_d = make_spec_dict(md, truth["pool"], target=target, retro=retro, **over)
    pre = write_spec(tmp_path, spec_d, name)
    L = Ledger(str(tmp_path / ledger_name))
    if n_backfill and not L.rows:
        L.append(trial_id="BF", family_id="legacy", hypothesis_id="legacy", kind="backfill", status="reported", n_trials=n_backfill)
    if not any(r["kind"] == "registration" and r["hypothesis_id"] == spec_d["id"] for r in L.rows):
        WF.register(pre, L)
    tid = f"{spec_d['id']}-s{seed}"
    WF.log_trial(pre, L, tid, "full", {"skill": skill}, md.snapshot_sha256)
    if open_lb and not retro:
        WF.open_lockbox(pre, L, f"LB-{tid}", md.snapshot_sha256, {})
    strat, w = synth.make_strategy(md, truth, skill, seed=seed)
    return PR.load(pre), strat, w, L, tid, pre


def _eval(spec, strat, md, L, tid, open_lb=True, **kw):
    # the lockbox evaluation is identified by its lockbox_open row id ("LB-<tid>")
    return evaluate(spec, strat, md, L, tid, open_lockbox=open_lb, quick=QUICK, **kw)


@pytest.fixture
def skilled(tmp_path, market30):
    md, truth = market30
    return _setup(tmp_path, md, truth, skill=0.9, n_backfill=2)


def test_skilled_strategy_passes_all_gates(skilled, market30):
    spec, strat, w, L, tid, _ = skilled
    md, _ = market30
    rep = _eval(spec, strat, md, L, f"LB-{tid}")
    assert rep["integrity_errors"] == []
    assert rep["status"] == "EVIDENCE", (rep["failed_gates"], rep["gates"])
    assert rep["placebo"]["1x"]["pct"] >= 0.95
    assert rep["bootstrap_vs_benchmarks"]["EW@1x"]["ci"][0] > 0
    assert rep["breakeven_bps_vs_EW"] is None or rep["breakeven_bps_vs_EW"] > 20
    md_txt = to_markdown(rep)
    assert "EVIDENCE" in md_txt and "Layer 4" in md_txt
    assert "| LB-" in summary_table([rep])


def test_same_skill_but_low_target_is_not_evaluable(tmp_path, market30):
    md, truth = market30
    spec, strat, w, L, tid, _ = _setup(tmp_path, md, truth, skill=0.9, target=0.5)
    rep = _eval(spec, strat, md, L, f"LB-{tid}")
    assert rep["status"] == "NOT_EVALUABLE_LOW_POWER", rep["failed_gates"]
    assert rep["power"]["required_lockbox_years"] > rep["power"]["lockbox_years"]


def test_zero_skill_strategy_fails(tmp_path, market30):
    md, truth = market30
    spec, strat, w, L, tid, _ = _setup(tmp_path, md, truth, skill=0.0)
    rep = _eval(spec, strat, md, L, f"LB-{tid}")
    assert rep["status"] == "NO_EVIDENCE"
    assert not rep["gates"]["G3_bootstrap_vs_gating"]
    assert rep["placebo"]["1x"]["pct"] < 0.95


def test_zero_skill_monte_carlo_never_passes(tmp_path, market30):
    """12 independent zero-skill strategies on the same market: none may reach EVIDENCE; record gate pass rates."""
    md, truth = market30
    n_pass_any = {}
    statuses = []
    for seed in range(100, 112):
        sub = tmp_path / f"z{seed}"; sub.mkdir()
        spec, strat, w, L, tid, _ = _setup(sub, md, truth, skill=0.0, seed=seed)
        rep = evaluate(spec, strat, md, L, f"LB-{tid}", open_lockbox=True, quick=dict(n_boot=400, n_placebo=200))
        statuses.append(rep["status"])
        for k, v in rep["gates"].items():
            n_pass_any[k] = n_pass_any.get(k, 0) + bool(v)
    assert "EVIDENCE" not in statuses
    assert n_pass_any["G3_bootstrap_vs_gating"] <= 1
    assert n_pass_any["G4_placebo"] <= 2


def test_ledger_N_drives_bonferroni_and_dsr(tmp_path, market15):
    md, truth = market15
    a = tmp_path / "a"; a.mkdir(); b = tmp_path / "b"; b.mkdir()
    spec, strat, w, L, tid, _ = _setup(a, md, truth, skill=0.3, n_backfill=2)
    small = evaluate(spec, strat, md, L, f"LB-{tid}", open_lockbox=True, quick=QUICK)
    spec2, strat2, w2, L2, tid2, _ = _setup(b, md, truth, skill=0.3, n_backfill=3140)
    big = evaluate(spec2, strat2, md, L2, f"LB-{tid2}", open_lockbox=True, quick=QUICK)
    assert small["multiple_testing"]["N"] < 10 and big["multiple_testing"]["N"] > 3140
    assert small["multiple_testing"]["dsr"]["dsr"] > big["multiple_testing"]["dsr"]["dsr"]
    assert small["multiple_testing"]["bonferroni_z_crit"] < big["multiple_testing"]["bonferroni_z_crit"]
    assert small["gates"]["G1_bonferroni"] and not big["gates"]["G1_bonferroni"]
    assert big["multiple_testing"]["bh_q"] > small["multiple_testing"]["bh_q"]


def test_modified_prereg_voids_evaluation(skilled, market30):
    spec, strat, w, L, tid, pre = skilled
    md, _ = market30
    with open(pre, "a") as f:
        f.write("\n<!-- quietly edited after seeing results -->\n")
    rep = _eval(PR.load(pre), strat, md, L, f"LB-{tid}")
    assert rep["status"] == "VOID"
    assert any("sha256" in e or "registered version" in e for e in rep["integrity_errors"])


def test_sealed_lockbox_gives_interim_and_hides_lockbox(skilled, market30):
    spec, strat, w, L, tid, _ = skilled
    md, _ = market30
    rep = evaluate(spec, strat, md, L, tid, open_lockbox=False, quick=QUICK)
    assert rep["status"] in ("INTERIM", "NO_EVIDENCE")
    assert "lockbox" not in rep["segments_excess_sharpe"]
    assert pd.Timestamp(rep["window"]["end"]) <= pd.Timestamp(spec["sample"]["validation_end"])


def test_second_lockbox_opening_cannot_give_evidence(skilled, market30):
    spec, strat, w, L, tid, pre = skilled
    md, _ = market30
    WF.open_lockbox(pre, L, f"LB2-{tid}", md.snapshot_sha256, {"tweak": 1})
    rep = _eval(spec, strat, md, L, f"LB2-{tid}")
    assert rep["status"] != "EVIDENCE"
    assert rep["window"]["lockbox_contaminated"]


def test_retro_replay_is_capped(tmp_path, market30):
    md, truth = market30
    spec, strat, w, L, tid, _ = _setup(tmp_path, md, truth, skill=0.9, retro=True)
    rep = evaluate(spec, strat, md, L, tid, open_lockbox=True, quick=QUICK)
    assert rep["status"] == "RETRO_PASS_NEEDS_FORWARD", rep["failed_gates"]


def test_missing_turnover_fails_cost_gate(skilled, market30):
    spec, strat, w, L, tid, _ = skilled
    md, _ = market30
    rep = _eval(spec, strat[["ret"]], md, L, f"LB-{tid}")
    assert rep["gates"]["G5_all_at_2x_cost"] is False and rep["status"] == "NO_EVIDENCE"


def test_cost_tiers_monotone_and_shuffled_weight_placebo(skilled, market30):
    spec, strat, w, L, tid, _ = skilled
    md, _ = market30
    rep = _eval(spec, strat, md, L, f"LB-{tid}", weights=w)
    srs = [r["strategy"] for r in rep["cost_table_excess_sharpe"]]
    assert all(a > b for a, b in zip(srs, srs[1:]))
    assert rep["placebo"]["1x"]["kind"] == "shuffled_strategy_weights"
    assert rep["placebo"]["1x"]["pct"] >= 0.95


def test_pbo_gate_with_overfit_grid(skilled, market30):
    spec, strat, w, L, tid, _ = skilled
    md, truth = market30
    rng = np.random.default_rng(9)
    grid = pd.DataFrame(0.0002 + 0.01 * rng.standard_normal((len(md.close), 24)), index=md.close.index)
    rep = _eval(spec, strat, md, L, f"LB-{tid}", param_grid=grid)
    assert rep["pbo"]["pbo"] > 0.2 and rep["gates"]["G7_pbo"] is False and rep["status"] == "NO_EVIDENCE"

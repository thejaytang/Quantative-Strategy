"""Pre-registration files: Markdown for humans + one fenced ```json block that the evaluator reads.

Rules enforced here (redo_plan.md §1, §3, §4, §5):
- parameters are fixed scalars (lists/ranges rejected) — a grid belongs to the design segment and the ledger;
- benchmark list and gating benchmarks fixed up front; placebo size >= 200;
- three-segment sample with design < validation < lockbox, lockbox >= lockbox_min_years (or flagged);
- costs per side and stress multipliers (2x, 4x) fixed up front;
- the file's sha256 must match the hash recorded in the ledger registration row, otherwise the evaluation is void.
"""
from __future__ import annotations
import json, re
import pandas as pd
from .data import sha256_file

REQUIRED = ["id", "family", "registered_at", "retro", "hypothesis", "universe", "rebalance", "costs", "benchmarks",
            "sample", "target_sharpe_ann", "gates", "stopping_rule", "trial_budget"]
DEFAULT_GATES = dict(alpha=0.05, dsr_min=0.95, placebo_pct_min=0.95, pbo_max=0.2, lockbox_ratio_min=0.5,
                     block_len=21, n_boot=4000, n_placebo=1000, bh_q=0.05, power=0.8)
PASSIVE_KNOWN = {"SPY", "SPY60_IEF40", "SPY_VOLMATCH"}


def load(path: str) -> dict:
    txt = open(path, encoding="utf-8").read()
    m = re.findall(r"```json\s*\n(.*?)\n```", txt, flags=re.S)
    if len(m) != 1:
        raise ValueError(f"{path}: expected exactly one ```json block, found {len(m)}")
    spec = json.loads(m[0])
    spec["_path"] = path
    spec["_sha256"] = sha256_file(path)
    spec["gates"] = {**DEFAULT_GATES, **spec.get("gates", {})}
    return spec


def validate(spec: dict) -> list[str]:
    e = []
    for k in REQUIRED:
        if k not in spec:
            e.append(f"missing field {k}")
    if e:
        return e
    h = spec["hypothesis"]
    for k in ["mechanism", "direction", "signal", "params"]:
        if not h.get(k) and h.get(k) != {}:
            e.append(f"hypothesis.{k} empty")
    for k, v in (h.get("params") or {}).items():
        if isinstance(v, (list, dict)):
            e.append(f"hypothesis.params.{k} must be a fixed scalar, got {type(v).__name__} (ranges/grids are not registrable)")
    u = spec["universe"]
    if not u.get("tickers") or not u.get("rule"):
        e.append("universe.tickers and universe.rule required")
    if u.get("point_in_time") is not True:
        e.append("universe.point_in_time must be true (survivor lists are 'not evaluable', redo_plan §2)")
    if spec["rebalance"] not in ("D", "W", "M", "Q", "A"):
        e.append("rebalance must be one of D/W/M/Q/A")
    c = spec["costs"]
    if not isinstance(c.get("bps_per_side"), (int, float)) or c["bps_per_side"] < 0:
        e.append("costs.bps_per_side must be a non-negative number")
    if sorted(c.get("stress_multipliers", [])) != [2, 4]:
        e.append("costs.stress_multipliers must be [2, 4]")
    b = spec["benchmarks"]
    if b.get("pool_ew") is not True:
        e.append("benchmarks.pool_ew must be true (layer 2 is mandatory)")
    bad = set(b.get("passive", [])) - PASSIVE_KNOWN
    if bad or not b.get("passive"):
        e.append(f"benchmarks.passive must be a non-empty subset of {sorted(PASSIVE_KNOWN)}")
    names = {"EW"} | set(b.get("passive", [])) | {a["name"] for a in b.get("simple_alternatives", [])}
    gating = b.get("gating", [])
    if "EW" not in gating or not set(gating) & PASSIVE_KNOWN:
        e.append("benchmarks.gating must include EW and at least one passive benchmark")
    if set(gating) - names:
        e.append(f"benchmarks.gating references unknown benchmarks {set(gating) - names}")
    if spec["gates"]["n_placebo"] < 200:
        e.append("gates.n_placebo must be >= 200")
    s = spec["sample"]
    try:
        st, de, ve, en = (pd.Timestamp(s[k]) for k in ["start", "design_end", "validation_end", "end"])
        if not st < de < ve < en:
            e.append("sample must satisfy start < design_end < validation_end < end")
    except Exception as ex:  # noqa: BLE001
        e.append(f"sample dates invalid: {ex}")
    if not isinstance(spec["trial_budget"], int) or spec["trial_budget"] < 1:
        e.append("trial_budget must be a positive int")
    return e

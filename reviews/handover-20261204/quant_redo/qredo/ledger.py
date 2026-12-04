"""Trial ledger (trials.csv): one row per backtest run, *including* failed, discarded and re-parameterised runs.

N for DSR / Bonferroni / BH = sum(n_trials) over all rows in scope. Backfilled history may be one aggregate row
with n_trials > 1 (e.g. the 3140 parameter sets already tried in Quantative-Strategy). Registration rows carry
n_trials = 0. The ledger is append-only: ``append`` never rewrites existing rows, and ``check`` flags edits that
break the hash chain (each row stores sha256 of the previous row's text)."""
from __future__ import annotations
import csv, hashlib, io, json, math, os, datetime as dt
import numpy as np

COLUMNS = ["trial_id", "timestamp", "family_id", "hypothesis_id", "prereg_sha256", "kind", "segment", "status",
           "n_trials", "params_json", "universe", "data_snapshot_sha256", "sharpe_ex_ann", "years", "p_one_sided",
           "notes", "prev_row_sha256"]
KINDS = {"registration", "backtest", "backfill", "lockbox_open", "forward"}
SEGMENTS = {"", "design", "validation", "lockbox", "full", "forward"}
STATUSES = {"registered", "run", "failed", "discarded", "selected", "reported"}


def _row_text(row: dict) -> str:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow([row.get(c, "") for c in COLUMNS])
    return buf.getvalue()


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


class Ledger:
    def __init__(self, path: str):
        self.path = path
        self.rows: list[dict] = []
        if os.path.exists(path):
            with open(path, newline="") as f:
                rd = csv.DictReader(f)
                missing = [c for c in COLUMNS if c not in (rd.fieldnames or [])]
                if missing:
                    raise ValueError(f"ledger {path} missing columns {missing}")
                self.rows = [dict(r) for r in rd]

    # ------------------------------------------------------------------ writing
    def append(self, **kw) -> dict:
        row = {c: "" for c in COLUMNS}
        row.update({k: ("" if v is None else v) for k, v in kw.items() if k in COLUMNS})
        unknown = set(kw) - set(COLUMNS)
        if unknown:
            raise KeyError(f"unknown ledger fields {unknown}")
        if not row["timestamp"]:
            row["timestamp"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        if not row["n_trials"]:
            row["n_trials"] = "0" if row["kind"] == "registration" else "1"
        if isinstance(row["params_json"], dict):
            row["params_json"] = json.dumps(row["params_json"], sort_keys=True)
        row["prev_row_sha256"] = _sha(_row_text(self.rows[-1])) if self.rows else "GENESIS"
        if any(r["trial_id"] == str(row["trial_id"]) for r in self.rows):
            raise ValueError(f"duplicate trial_id {row['trial_id']}")
        row = {k: str(v) for k, v in row.items()}
        errs = self._row_errors(row)
        if errs:
            raise ValueError("; ".join(errs))
        new = not os.path.exists(self.path) or os.path.getsize(self.path) == 0
        with open(self.path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow(row)
        self.rows.append(row)
        return row

    # ------------------------------------------------------------------ reading / checks
    @staticmethod
    def _row_errors(r: dict) -> list[str]:
        e = []
        if not r["trial_id"]:
            e.append("empty trial_id")
        if r["kind"] not in KINDS:
            e.append(f"{r['trial_id']}: kind {r['kind']!r} not in {sorted(KINDS)}")
        if r["segment"] not in SEGMENTS:
            e.append(f"{r['trial_id']}: segment {r['segment']!r} not in {sorted(SEGMENTS)}")
        if r["status"] not in STATUSES:
            e.append(f"{r['trial_id']}: status {r['status']!r} not in {sorted(STATUSES)}")
        try:
            n = int(r["n_trials"])
            if n < 0 or (n == 0 and r["kind"] != "registration") or (n > 1 and r["kind"] != "backfill"):
                e.append(f"{r['trial_id']}: n_trials={n} invalid for kind {r['kind']}")
        except ValueError:
            e.append(f"{r['trial_id']}: n_trials not an int")
        if r["kind"] in ("backtest", "lockbox_open", "forward") and not r["prereg_sha256"]:
            e.append(f"{r['trial_id']}: backtests must reference a prereg hash")
        return e

    def check(self) -> list[str]:
        errs = []
        seen = set()
        prev = "GENESIS"
        for r in self.rows:
            errs += self._row_errors(r)
            if r["trial_id"] in seen:
                errs.append(f"duplicate trial_id {r['trial_id']}")
            seen.add(r["trial_id"])
            if r["prev_row_sha256"] != prev:
                errs.append(f"hash chain broken at {r['trial_id']} (a previous row was edited or deleted)")
            prev = _sha(_row_text(r))
        fam_open = {}
        for r in self.rows:
            if r["kind"] == "lockbox_open":
                fam_open.setdefault(r["family_id"], []).append(r["trial_id"])
        for f, ids in fam_open.items():
            if len(ids) > 1:
                errs.append(f"family {f}: lockbox opened {len(ids)} times ({ids}) -> lockbox contaminated")
        return errs

    def n_trials(self, family: str | None = None) -> int:
        rows = self.rows if family is None else [r for r in self.rows if r["family_id"] == family]
        return int(sum(int(r["n_trials"] or 0) for r in rows))

    def find(self, trial_id: str) -> dict | None:
        for r in self.rows:
            if r["trial_id"] == trial_id:
                return r
        return None

    def sharpe_values(self) -> np.ndarray:
        v = [float(r["sharpe_ex_ann"]) for r in self.rows
             if r["kind"] in ("backtest", "forward") and r["sharpe_ex_ann"] not in ("", "nan")]
        return np.array(v, float)

    def var_sharpe_ann(self, min_count: int = 20) -> float | None:
        """Cross-trial variance of annualised Sharpe (needs >= min_count recorded trials; else None -> null var)."""
        v = self.sharpe_values()
        return float(v.var(ddof=1)) if len(v) >= min_count else None

    def pvalues(self, exclude: str | None = None) -> tuple[np.ndarray, int]:
        """Known one-sided p-values of all counted trials (excluding ``exclude``) and the number of counted trials
        whose p-value is unknown (backfill rows count n_trials unknowns). Unknown p-values are later set to 1,
        which makes BH/Holm strictly *more* conservative than knowing them."""
        known, unknown = [], 0
        for r in self.rows:
            if r["trial_id"] == exclude:
                continue
            n = int(r["n_trials"] or 0)
            if n == 0:
                continue
            if n == 1 and r["p_one_sided"] not in ("", "nan"):
                known.append(float(r["p_one_sided"]))
            else:
                unknown += n
        return np.array(known, float), unknown

    def lockbox_opened(self, family: str) -> list[dict]:
        return [r for r in self.rows if r["kind"] == "lockbox_open" and r["family_id"] == family]

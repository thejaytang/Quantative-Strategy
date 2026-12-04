"""Thin, auditable workflow helpers used by the CLI and tests: register -> log trials -> (once) open lockbox -> evaluate."""
from __future__ import annotations
import pandas as pd
from . import prereg as PR
from .ledger import Ledger


def register(prereg_path: str, ledger: Ledger, trial_id: str | None = None) -> dict:
    spec = PR.load(prereg_path)
    errs = PR.validate(spec)
    if errs:
        raise ValueError("prereg invalid: " + "; ".join(errs))
    if any(r["kind"] == "registration" and r["hypothesis_id"] == spec["id"] for r in ledger.rows):
        raise ValueError(f"{spec['id']} already registered; edits require a new id + deviation note")
    return ledger.append(trial_id=trial_id or f"REG-{spec['id']}", family_id=spec["family"], hypothesis_id=spec["id"],
                         prereg_sha256=spec["_sha256"], kind="registration", status="registered",
                         universe=",".join(spec["universe"]["tickers"]), notes=f"registered {spec['registered_at']}")


def log_trial(prereg_path: str, ledger: Ledger, trial_id: str, segment: str, params: dict, snapshot_sha256: str,
              sharpe_ex_ann: float | None = None, years: float | None = None, p_one_sided: float | None = None,
              status: str = "run", notes: str = "") -> dict:
    spec = PR.load(prereg_path)
    if segment == "lockbox":
        raise ValueError("use open_lockbox() for the lockbox segment")
    return ledger.append(trial_id=trial_id, family_id=spec["family"], hypothesis_id=spec["id"], prereg_sha256=spec["_sha256"],
                         kind="backtest", segment=segment, status=status, params_json=params,
                         universe=",".join(spec["universe"]["tickers"]), data_snapshot_sha256=snapshot_sha256,
                         sharpe_ex_ann="" if sharpe_ex_ann is None else f"{sharpe_ex_ann:.6f}",
                         years="" if years is None else f"{years:.3f}",
                         p_one_sided="" if p_one_sided is None else f"{p_one_sided:.6g}", notes=notes)


def open_lockbox(prereg_path: str, ledger: Ledger, trial_id: str, snapshot_sha256: str, params: dict) -> dict:
    """Record the single permitted lockbox opening for the family. A second opening is still recorded (append-only)
    but makes the family's lockbox contaminated; evaluate() will then refuse EVIDENCE."""
    spec = PR.load(prereg_path)
    prior = ledger.lockbox_opened(spec["family"])
    row = ledger.append(trial_id=trial_id, family_id=spec["family"], hypothesis_id=spec["id"], prereg_sha256=spec["_sha256"],
                        kind="lockbox_open", segment="lockbox", status="reported", params_json=params,
                        universe=",".join(spec["universe"]["tickers"]), data_snapshot_sha256=snapshot_sha256,
                        notes="CONTAMINATED: family lockbox already opened by " + ",".join(r["trial_id"] for r in prior) if prior else "first opening")
    return row


def read_strategy_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    if "ret" not in df.columns:
        raise ValueError("strategy CSV needs a 'ret' column (daily simple return, net of series_cost_bps)")
    return df

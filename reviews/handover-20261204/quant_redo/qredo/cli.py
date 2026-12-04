"""Command line: python -m qredo <command> ...

  register   --prereg P --ledger L                         append the registration row (hash of P)
  log        --prereg P --ledger L --trial ID --segment design|validation [--sharpe x --years y --p p] [--params JSON]
  open-lockbox --prereg P --ledger L --trial ID --snapshot DIR  (once per family; a 2nd time contaminates)
  evaluate   --prereg P --ledger L --trial ID --returns CSV --snapshot DIR [--weights CSV] [--grid CSV]
             [--lockbox] --out DIR                         writes <trial>.json and <trial>.md
  power      --sharpe 0.5 [--N 540] [--power 0.8]          years needed
  ledger-check --ledger L
"""
from __future__ import annotations
import argparse, json, os, sys
import pandas as pd
from . import prereg as PR, stats as S
from .ledger import Ledger
from .data import load_snapshot
from .evaluate import evaluate
from .report import to_markdown, dump_json
from . import workflow as WF


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qredo")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("register"); a.add_argument("--prereg", required=True); a.add_argument("--ledger", required=True)
    a = sub.add_parser("log")
    for k in ("--prereg", "--ledger", "--trial", "--segment"):
        a.add_argument(k, required=True)
    a.add_argument("--sharpe", type=float); a.add_argument("--years", type=float); a.add_argument("--p", type=float)
    a.add_argument("--params", default="{}"); a.add_argument("--snapshot-sha", default=""); a.add_argument("--status", default="run")
    a.add_argument("--notes", default="")
    a = sub.add_parser("open-lockbox")
    for k in ("--prereg", "--ledger", "--trial", "--snapshot"):
        a.add_argument(k, required=True)
    a.add_argument("--params", default="{}")
    a = sub.add_parser("evaluate")
    for k in ("--prereg", "--ledger", "--trial", "--returns", "--snapshot", "--out"):
        a.add_argument(k, required=True)
    a.add_argument("--weights"); a.add_argument("--grid"); a.add_argument("--lockbox", action="store_true")
    a.add_argument("--seed", type=int, default=20261204)
    a = sub.add_parser("power"); a.add_argument("--sharpe", type=float, required=True); a.add_argument("--N", type=int, default=1)
    a.add_argument("--power", type=float, default=0.5); a.add_argument("--alpha", type=float, default=0.05)
    a = sub.add_parser("ledger-check"); a.add_argument("--ledger", required=True)
    x = ap.parse_args(argv)
    if x.cmd == "register":
        print(WF.register(x.prereg, Ledger(x.ledger)))
    elif x.cmd == "log":
        print(WF.log_trial(x.prereg, Ledger(x.ledger), x.trial, x.segment, json.loads(x.params), x.snapshot_sha,
                           x.sharpe, x.years, x.p, x.status, x.notes))
    elif x.cmd == "open-lockbox":
        md = load_snapshot(x.snapshot)
        print(WF.open_lockbox(x.prereg, Ledger(x.ledger), x.trial, md.snapshot_sha256, json.loads(x.params)))
    elif x.cmd == "evaluate":
        spec = PR.load(x.prereg)
        md = load_snapshot(x.snapshot)
        strat = WF.read_strategy_csv(x.returns)
        w = pd.read_csv(x.weights, index_col=0, parse_dates=True) if x.weights else None
        grid = pd.read_csv(x.grid, index_col=0, parse_dates=True) if x.grid else None
        rep = evaluate(spec, strat, md, Ledger(x.ledger), x.trial, open_lockbox=x.lockbox, weights=w, param_grid=grid, seed=x.seed)
        os.makedirs(x.out, exist_ok=True)
        dump_json(rep, os.path.join(x.out, f"{x.trial}.json"))
        open(os.path.join(x.out, f"{x.trial}.md"), "w").write(to_markdown(rep))
        print(rep["status"], rep["failed_gates"])
    elif x.cmd == "power":
        print(json.dumps(dict(sharpe=x.sharpe, N=x.N, power=x.power,
                              years=S.required_years(x.sharpe, x.N, x.alpha, x.power),
                              z_crit=S.bonferroni_z(x.N, x.alpha))))
    elif x.cmd == "ledger-check":
        L = Ledger(x.ledger); errs = L.check()
        print(json.dumps(dict(rows=len(L.rows), N_total=L.n_trials(), errors=errs), ensure_ascii=False, indent=1))
        sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()

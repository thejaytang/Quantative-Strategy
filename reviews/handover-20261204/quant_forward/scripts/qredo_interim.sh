#!/usr/bin/env bash
# qredo evaluation of both variants on design+validation only (lockbox sealed -> status at best INTERIM).
# Inputs: results/series_{S,F}.csv and results/design_weights_{S,F}.csv from scripts/design_backtest.py.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="import sys; sys.path.insert(0, '.'); import qfwd; from qredo.cli import main; main(sys.argv[1:])"
for V in S F; do
  python3 -c "$PY" evaluate --prereg prereg_587_1016.md --ledger trials.csv --trial H-2026-587-1016-$V-hist \
    --returns results/series_$V.csv --weights results/design_weights_$V.csv \
    --snapshot ../quant_redo/data --out results/qredo_interim
done

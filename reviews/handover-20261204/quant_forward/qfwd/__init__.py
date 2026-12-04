"""qfwd — forward paper-tracking for prereg H-2026-587-1016 (587 + 1016 merged, SPY/TLT/GLD/VNQ).

Read-only research code: it downloads free public daily prices, recomputes two paper portfolios and appends
their returns to CSV files. There is no broker, order, account or holdings code anywhere in this package.
Only numpy + pandas (+ the sibling ../quant_redo/qredo package for the engine/statistics)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
QREDO_DIR = os.path.join(os.path.dirname(ROOT), "quant_redo")
if QREDO_DIR not in sys.path:
    sys.path.insert(0, QREDO_DIR)

POOL = ["SPY", "TLT", "GLD", "VNQ"]
EXTRA = ["IEF", "BIL"]          # IEF for the 60/40 benchmark, BIL as cash / RF proxy
ALL_TICKERS = POOL + EXTRA

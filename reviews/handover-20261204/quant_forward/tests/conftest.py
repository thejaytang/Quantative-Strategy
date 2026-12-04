import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import qfwd  # noqa: E402,F401  (adds ../quant_redo to sys.path)

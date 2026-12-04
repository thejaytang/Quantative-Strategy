"""qredo — pre-registered, multiple-testing-aware evaluation of daily strategy returns.

Built for the handover of the Quantative-Strategy redo (see ../README.md). numpy + pandas only, single process.
No broker, order, holdings or credential code lives here, by design: the package only reads return series and
public price/RF snapshots, and writes reports.
"""
__version__ = "0.1.0"

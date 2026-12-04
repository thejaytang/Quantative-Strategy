"""Frozen public-data snapshot: Yahoo adjusted close/open (free), Ken French daily RF (free), BIL to extend RF.

The snapshot is a directory with yahoo_adjclose.csv.gz, yahoo_adjopen.csv.gz, french_daily.csv and SNAPSHOT.sha256.
``load_snapshot`` refuses to run if any hash differs, so every report is tied to one exact data state."""
from __future__ import annotations
import hashlib, os
from dataclasses import dataclass, field
import numpy as np
import pandas as pd


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class MarketData:
    close: pd.DataFrame          # adjusted close, DatetimeIndex x tickers
    open: pd.DataFrame           # adjusted open (same index/columns)
    rf: pd.Series                # daily simple risk-free return
    snapshot_sha256: str = "synthetic"
    notes: dict = field(default_factory=dict)

    def rf_on(self, dates: pd.DatetimeIndex) -> pd.Series:
        r = self.rf.reindex(dates)
        missing = int(r.isna().sum())
        if missing > 5:
            raise ValueError(f"RF missing on {missing} dates")
        return r.ffill().fillna(0.0)

    def require(self, tickers, dates: pd.DatetimeIndex):
        miss = [t for t in tickers if t not in self.close.columns]
        if miss:
            raise KeyError(f"tickers not in snapshot: {miss}")
        c = self.close.reindex(dates)[list(tickers)]
        o = self.open.reindex(dates)[list(tickers)]
        bad = [t for t in tickers if c[t].isna().any() or o[t].isna().any()]
        if bad:
            raise ValueError(f"prices missing inside the evaluation window for {bad} (asset not listed yet? "
                             f"point-in-time universe rule violated?)")
        return c.to_numpy(float), o.to_numpy(float)


def load_snapshot(dirpath: str, verify: bool = True) -> MarketData:
    files = ["yahoo_adjclose.csv.gz", "yahoo_adjopen.csv.gz", "french_daily.csv"]
    manifest = os.path.join(dirpath, "SNAPSHOT.sha256")
    if verify:
        want = {}
        for line in open(manifest):
            if line.strip():
                h, name = line.split()
                want[name.lstrip("*")] = h
        for f in files:
            got = sha256_file(os.path.join(dirpath, f))
            if want.get(f) != got:
                raise RuntimeError(f"snapshot hash mismatch for {f}: manifest {want.get(f)} vs file {got}")
    C = pd.read_csv(os.path.join(dirpath, files[0]), index_col=0, parse_dates=True).sort_index()
    O = pd.read_csv(os.path.join(dirpath, files[1]), index_col=0, parse_dates=True).sort_index()
    ff = pd.read_csv(os.path.join(dirpath, files[2]), index_col=0, parse_dates=True)["RF"].sort_index()
    rf = ff.copy()
    if "BIL" in C.columns:  # extend Ken French RF with BIL total return after French's last date
        bil = C["BIL"].pct_change()
        rf = pd.concat([ff, bil[bil.index > ff.index[-1]]]).sort_index()
        rf = rf[~rf.index.duplicated()]
    combo = hashlib.sha256((sha256_file(os.path.join(dirpath, files[0])) + sha256_file(os.path.join(dirpath, files[1]))
                            + sha256_file(os.path.join(dirpath, files[2]))).encode()).hexdigest()
    return MarketData(close=C, open=O, rf=rf, snapshot_sha256=combo,
                      notes=dict(rf_source="Ken French daily RF to %s, BIL total return after" % ff.index[-1].date()))

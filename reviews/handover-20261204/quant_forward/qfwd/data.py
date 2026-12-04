"""Free public daily prices from Yahoo Finance's public chart endpoint (no key, no login), read-only.

Total return is built here, not taken from Yahoo's adjclose: r_t = (close_t + D_t) / close_{t-1} - 1, where close
is Yahoo's split-adjusted close and D_t the cash distributions with ex-date t (Yahoo events; any distribution in
the last 120 days that Yahoo has not recorded yet is filled from Nasdaq's public dividend history, which usually
lists it on the ex-date). Reason: Yahoo often records an ex-dividend a few days late, so its adjclose shows a fake
loss (e.g. TLT and BIL on 2026-12-01). Adjusted open = open * TR_t / close_t (that day's adjustment factor). Only *completed* sessions are kept: a bar
dated today (exchange time) is dropped until 20 minutes after the regular close.
A panel snapshot (one gzip CSV per run day) is written under data/snapshots/ so every appended row can be traced
to the exact prices it was computed from (sha256 stored in the tracking CSV)."""
from __future__ import annotations
import datetime as dt
import gzip, hashlib, io, json, os, time, urllib.request
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from . import ALL_TICKERS, ROOT

URL = ("https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={p1}&period2={p2}&interval=1d"
       "&events=div%7Csplit&includeAdjustedClose=true")
UA = {"User-Agent": "Mozilla/5.0 (research; read-only daily close download)"}
HIST_START = "2007-11-01"
NY = ZoneInfo("America/New_York")
SNAP_DIR = os.path.join(ROOT, "data", "snapshots")


def _get(url: str, tries: int = 4, timeout: int = 25) -> dict:
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # noqa: BLE001 - network: retry with backoff
            err = e
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"download failed after {tries} tries: {url.split('?')[0]}: {err}")


def parse_chart(js: dict, now_utc: dt.datetime | None = None) -> pd.DataFrame:
    res = js["chart"]["result"][0]
    meta = res["meta"]
    tz = ZoneInfo(meta.get("exchangeTimezoneName", "America/New_York"))
    ts = res.get("timestamp") or []
    q = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
    if adj is None:
        raise ValueError(f"{meta.get('symbol')}: no adjclose in response")
    dates = pd.DatetimeIndex([dt.datetime.fromtimestamp(t, tz).date() for t in ts])
    df = pd.DataFrame({"open": q["open"], "close": q["close"], "adjclose": adj}, index=dates, dtype=float)
    df = df[~df.index.duplicated(keep="last")].dropna()
    div = pd.Series(0.0, index=df.index)
    ev = res.get("events") or {}
    for kind in ("dividends", "capitalGains"):
        for v in (ev.get(kind) or {}).values():
            d = pd.Timestamp(dt.datetime.fromtimestamp(int(v["date"]), tz).date())
            if d in div.index:
                div[d] += float(v["amount"])
    df["div"] = div
    df.attrs["splits_after"] = sorted(pd.Timestamp(dt.datetime.fromtimestamp(int(v["date"]), tz).date())
                                      for v in (ev.get("splits") or {}).values())
    df = df[(df["open"] > 0) & (df["close"] > 0) & (df["adjclose"] > 0)]
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    reg_end = meta.get("currentTradingPeriod", {}).get("regular", {}).get("end")
    today_ex = now_utc.astimezone(tz).date()
    if len(df) and df.index[-1].date() >= today_ex:
        closed = reg_end is not None and now_utc.timestamp() >= reg_end + 20 * 60
        if not closed:
            df = df.iloc[:-1]
    df.index.name = "date"
    return df


NASDAQ = "https://api.nasdaq.com/api/quote/{t}/dividends?assetclass=etf"
FILL_WINDOW_DAYS = 120


def nasdaq_dividends(ticker: str) -> pd.Series | None:
    """Cash distributions by ex-date from Nasdaq's public quote page API; None if unavailable."""
    try:
        js = _get(NASDAQ.format(t=ticker), tries=2, timeout=20)
        rows = js["data"]["dividends"]["rows"] or []
        out = {}
        for r in rows:
            if str(r.get("type", "")).lower() != "cash":
                continue
            d = pd.Timestamp(dt.datetime.strptime(r["exOrEffDate"], "%m/%d/%Y").date())
            out[d] = out.get(d, 0.0) + float(str(r["amount"]).replace("$", "").replace(",", ""))
        return pd.Series(out, dtype=float).sort_index()
    except Exception:  # noqa: BLE001 - optional source
        return None


def fill_missing_dividends(f: pd.DataFrame, nd: pd.Series | None, ticker: str) -> tuple[pd.DataFrame, list]:
    """Add Nasdaq distributions (last FILL_WINDOW_DAYS) that Yahoo has not recorded within +-3 days."""
    notes = []
    if nd is None or not len(f):
        return f, notes
    f = f.copy()
    last = f.index[-1]
    recorded = f.index[f["div"] > 0]
    for d, amt in nd.items():
        if d < last - pd.Timedelta(days=FILL_WINDOW_DAYS) or d > last or d not in f.index:
            continue
        if any(abs((d - r).days) <= 3 for r in recorded):
            continue
        if any(sp >= d for sp in f.attrs.get("splits_after", [])):
            notes.append(f"{ticker} {d.date()} {amt:.6f}: not filled (split after ex-date)")
            continue
        f.loc[d, "div"] += amt
        notes.append(f"{ticker} {d.date()} {amt:.6f}: filled from Nasdaq (missing at Yahoo)")
    return f, notes


def fetch_panel(tickers=ALL_TICKERS, start: str = HIST_START, now_utc: dt.datetime | None = None,
                use_nasdaq: bool = True) -> dict:
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp())
    p2 = int(now_utc.timestamp()) + 86400
    frames, notes = {}, []
    for t in tickers:
        f = parse_chart(_get(URL.format(t=t, p1=p1, p2=p2)), now_utc)
        if use_nasdaq:
            nd = nasdaq_dividends(t)
            if nd is None:
                notes.append(f"{t}: Nasdaq dividends unavailable, Yahoo events only")
            f, n2 = fill_missing_dividends(f, nd, t)
            notes += n2
        frames[t] = f
    pan = frames_to_panel(frames)
    pan["notes"] = notes
    return pan


def frames_to_panel(frames: dict) -> dict:
    """Total-return index from split-adjusted close + distributions (first value = close)."""
    tr, ao, dv = {}, {}, {}
    for t, f in frames.items():
        c = f["close"]
        g = (c + f["div"]) / c.shift(1)
        g.iloc[0] = 1.0
        idx = g.cumprod() * c.iloc[0]
        tr[t] = idx
        ao[t] = f["open"] * idx / c
        dv[t] = f["div"]
    return dict(adjclose=pd.DataFrame(tr).sort_index(), adjopen=pd.DataFrame(ao).sort_index(),
                dividends=pd.DataFrame(dv).sort_index().fillna(0.0))


def rf_from_bil(adjclose: pd.DataFrame) -> pd.Series:
    b = adjclose["BIL"]
    return (b / b.shift(1) - 1).fillna(0.0)


def panel_bytes(panel: dict) -> bytes:
    parts = {"adjclose": panel["adjclose"], "adjopen": panel["adjopen"]}
    if "dividends" in panel:
        parts["dividends"] = panel["dividends"]
    df = pd.concat(parts, axis=1)
    buf = io.StringIO()
    df.to_csv(buf, float_format="%.10g", index_label="date")
    return buf.getvalue().encode()


def panel_sha(panel: dict) -> str:
    return hashlib.sha256(panel_bytes(panel)).hexdigest()


def save_snapshot(panel: dict, day: str, snap_dir: str = SNAP_DIR) -> tuple[str, str]:
    os.makedirs(snap_dir, exist_ok=True)
    raw = panel_bytes(panel)
    path = os.path.join(snap_dir, f"panel_{day}.csv.gz")
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write(raw)
    return path, hashlib.sha256(raw).hexdigest()


def load_snapshot(path: str) -> dict:
    df = pd.read_csv(path, header=[0, 1], index_col=0, parse_dates=True)
    out = dict(adjclose=df["adjclose"].astype(float), adjopen=df["adjopen"].astype(float))
    if "dividends" in df.columns.get_level_values(0):
        out["dividends"] = df["dividends"].astype(float)
    return out

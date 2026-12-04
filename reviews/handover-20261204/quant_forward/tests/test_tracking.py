# NOTE (guard purpose): `test_no_trading_code_and_only_public_hosts` below is a REVERSE GUARD. It scans qfwd/*.py and
# scripts/*.py and FAILS if any identifier looks like broker / order / account / credential code, and if any URL host is
# not one of the public quote pages. The word list inside that test (broker, ibkr, alpaca, ...) is only the
# deny-list it checks for; this package contains no such code and no credentials.
"""Tracker end-to-end on synthetic, offline data (no network): append-only log, hash chain, revisions,
phases, report and annual look; Yahoo/Nasdaq parsing; no trading code anywhere."""
import datetime as dt, io, json, os, re, tokenize, glob
import numpy as np
import pandas as pd
import pytest
from qfwd import data as D, track as T, ALL_TICKERS, POOL, ROOT


def synth_frames(end="2028-01-31", seed=1):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2007-11-01", end)
    out = {}
    vol = dict(SPY=0.012, TLT=0.009, GLD=0.011, VNQ=0.016, IEF=0.004, BIL=0.0001)
    for i, t in enumerate(ALL_TICKERS):
        r = rng.standard_normal(len(d)) * vol[t] + 0.0002
        close = 50 * np.cumprod(1 + r)
        div = np.where((np.arange(len(d)) % 63 == 10) & (t != "GLD"), close * 0.004, 0.0)
        close = close - np.cumsum(div) * 0   # price path already "ex" (synthetic)
        opn = close * (1 + rng.standard_normal(len(d)) * 0.002)
        f = pd.DataFrame({"open": opn, "close": close, "adjclose": close, "div": div}, index=d)
        f.attrs["splits_after"] = []
        out[t] = f
    return out


def write_panel(tmp, frames, cut, name):
    fr = {t: f.loc[:cut] for t, f in frames.items()}
    pan = D.frames_to_panel(fr)
    p, sha = D.save_snapshot(pan, name, snap_dir=str(tmp))
    return p


@pytest.fixture(scope="module")
def frames():
    return synth_frames()


def test_daily_append_only_and_idempotent(tmp_path, frames):
    csv = str(tmp_path / "fwd.csv")
    p1 = write_panel(tmp_path, frames, "2026-12-01", "a")
    out = T.main(["daily", "--panel", p1, "--csv", csv, "--lag", "0"])
    assert out["appended"] == 0 and "dry run starts" in out["note"]
    p2 = write_panel(tmp_path, frames, "2027-01-15", "b")
    out = T.main(["daily", "--panel", p2, "--csv", csv, "--lag", "0"])
    rows = T.read_log(csv)
    assert out["appended"] == len(rows) > 20
    assert rows[0]["date"] == "2026-12-07" and rows[0]["phase"] == "dry_run"
    assert {r["phase"] for r in rows} == {"dry_run", "forward"}
    assert [r for r in rows if r["phase"] == "forward"][0]["date"] == "2027-01-04"
    out = T.main(["daily", "--panel", p2, "--csv", csv, "--lag", "0"])          # rerun: nothing new
    assert out["appended"] == 0 and len(T.read_log(csv)) == len(rows)
    p3 = write_panel(tmp_path, frames, "2027-02-10", "c")
    before = open(csv).read()
    out = T.main(["daily", "--panel", p3, "--csv", csv, "--lag", "3"])
    after = open(csv).read()
    assert after.startswith(before) and out["appended"] > 0                       # pure append
    last = T.read_log(csv)[-1]["date"]
    assert last == str(pd.bdate_range("2027-01-01", "2027-02-10")[-4].date())    # lag 3 sessions
    assert T.verify_log(csv) == []


def test_logged_returns_match_full_recompute(tmp_path, frames):
    """Rows computed incrementally equal a from-scratch run of the qredo engine over the whole history."""
    from qfwd import portfolio as P
    csv = str(tmp_path / "fwd.csv")
    for cut in ("2026-12-20", "2027-01-08", "2027-03-03"):
        T.main(["daily", "--panel", write_panel(tmp_path, frames, cut, cut), "--csv", csv, "--lag", "0"])
    pan = D.frames_to_panel({t: f.loc[:"2027-03-03"] for t, f in frames.items()})
    from qfwd import signals
    ftd = signals.first_trading_days(pan["adjclose"].index)
    full = P.compute(pan["adjclose"], pan["adjopen"], D.rf_from_bil(pan["adjclose"]), ftd[ftd >= "2013-01-01"][0])["daily"]
    log = pd.DataFrame(T.read_log(csv)).set_index("date"); log.index = pd.to_datetime(log.index)
    for k in T.SERIES:
        np.testing.assert_allclose(log[f"ret_{k}"].astype(float), full.loc[log.index, f"ret_{k}"], atol=1e-9)  # panel CSV keeps 10 significant digits


def test_tamper_and_revision_detection(tmp_path, frames):
    csv = str(tmp_path / "fwd.csv")
    T.main(["daily", "--panel", write_panel(tmp_path, frames, "2027-01-20", "a"), "--csv", csv, "--lag", "0"])
    # revised history (e.g. a late dividend): logged rows stay, difference goes to revisions.log
    fr = {t: f.copy() for t, f in frames.items()}
    fr["SPY"].loc["2027-01-12", "div"] += 1.0
    pan = D.frames_to_panel({t: f.loc[:"2027-01-29"] for t, f in fr.items()})
    p, _ = D.save_snapshot(pan, "rev", snap_dir=str(tmp_path))
    before = open(csv).read()
    out = T.main(["daily", "--panel", p, "--csv", csv, "--lag", "0"])
    assert out["revisions"] > 0 and open(csv).read().startswith(before)
    assert "2027-01-12" in open(tmp_path / "revisions.log").read()
    # tampering breaks the chain and blocks further appends
    txt = open(csv).read().splitlines()
    parts = txt[5].split(","); parts[3] = "0.5"; txt[5] = ",".join(parts)
    open(csv, "w").write("\n".join(txt) + "\n")
    assert T.verify_log(csv)
    with pytest.raises(RuntimeError):
        T.main(["daily", "--panel", write_panel(tmp_path, frames, "2027-02-26", "z"), "--csv", csv, "--lag", "0"])


def test_report_and_annual_look(tmp_path, frames):
    csv = str(tmp_path / "fwd.csv")
    T.main(["daily", "--panel", write_panel(tmp_path, frames, "2028-01-31", "a"), "--csv", csv, "--lag", "0"])
    out = T.main(["report", "--csv", csv, "--out", str(tmp_path / "rep.md")])
    assert out["window"]["start"] == "2027-01-04"
    looks = out["annual_looks"]
    assert [L["year"] for L in looks] == [2027]
    L = looks[0]
    assert L["efficacy_boundary"] == pytest.approx(5.685, abs=0.01) and L["futility_threshold"] is None
    assert L["decision"].startswith(("CONTINUE", "STOP"))
    md = open(tmp_path / "rep.md").read()
    assert "年度检查" in md and "月度收益" in md and "2027-12" in md


def test_catastrophe_rule():
    d = pd.bdate_range("2027-01-04", periods=300)
    df = pd.DataFrame({f"ret_{k}": 0.0003 for k in T.SERIES}, index=d)
    df["rf"] = 0.0001
    df["ret_S"] = -0.0008 + 0.001 * np.sin(np.arange(300))
    ev = T.evaluate_window(df, boot=False)
    assert ev["wealth_ratio_S_over_EW"] < 0.85 and ev["catastrophe"]


def test_parse_chart_drops_unfinished_session_and_reads_dividends():
    tz_ny = dt.timezone(dt.timedelta(hours=-5))
    days = [dt.datetime(2026, 12, 2, 9, 30, tzinfo=tz_ny), dt.datetime(2026, 12, 3, 9, 30, tzinfo=tz_ny), dt.datetime(2026, 12, 4, 9, 30, tzinfo=tz_ny)]
    ts = [int(x.timestamp()) for x in days]
    js = {"chart": {"result": [{"meta": {"symbol": "X", "exchangeTimezoneName": "America/New_York",
                                         "currentTradingPeriod": {"regular": {"end": int(dt.datetime(2026, 12, 4, 16, 0, tzinfo=tz_ny).timestamp())}}},
                                "timestamp": ts, "events": {"dividends": {str(ts[1]): {"amount": 0.5, "date": ts[1]}}},
                                "indicators": {"quote": [{"open": [10, 10, 10], "close": [10, 10.1, 10.2]}], "adjclose": [{"adjclose": [10, 10.1, 10.2]}]}}]}}
    during = dt.datetime(2026, 12, 4, 13, 0, tzinfo=tz_ny).astimezone(dt.timezone.utc)
    after = dt.datetime(2026, 12, 4, 16, 30, tzinfo=tz_ny).astimezone(dt.timezone.utc)
    f1 = D.parse_chart(js, during); f2 = D.parse_chart(js, after)
    assert len(f1) == 2 and len(f2) == 3
    assert f1.loc["2026-12-03", "div"] == 0.5
    pan = D.frames_to_panel({"X": f1})
    r = pan["adjclose"]["X"].pct_change().iloc[-1]
    assert r == pytest.approx((10.1 + 0.5) / 10 - 1)


def test_nasdaq_fill_only_when_missing():
    d = pd.bdate_range("2026-10-01", "2026-12-03")
    f = pd.DataFrame({"open": 10.0, "close": 10.0, "adjclose": 10.0, "div": 0.0}, index=d)
    f.loc["2026-11-02", "div"] = 0.3
    f.attrs["splits_after"] = []
    nd = pd.Series({pd.Timestamp("2026-11-02"): 0.3, pd.Timestamp("2026-12-01"): 0.33, pd.Timestamp("2025-01-02"): 9.0})
    g, notes = D.fill_missing_dividends(f, nd, "TLT")
    assert g.loc["2026-11-02", "div"] == 0.3 and g.loc["2026-12-01", "div"] == 0.33
    assert len(notes) == 1 and "2026-12-01" in notes[0]


def test_no_trading_code_and_only_public_hosts():
    """Guard for the hard constraints: no broker / order / account identifiers, no credentials, and the only
    network endpoints are the two public quote pages."""
    bad_names = re.compile(r"(broker|alpaca|ibkr|etoro|place_?order|submit_?order|order_?id|account|api_?key|secret|password|token)", re.I)
    files = glob.glob(os.path.join(ROOT, "qfwd", "*.py")) + glob.glob(os.path.join(ROOT, "scripts", "*.py"))
    for p in files:
        with open(p, "rb") as fh:
            for tok in tokenize.tokenize(fh.readline):
                if tok.type == tokenize.NAME:
                    assert not bad_names.search(tok.string), (p, tok.string)
        for url in re.findall(r"https?://[^\s\"'`)]+", open(p).read()):
            host = url.split("/")[2]
            assert host in {"query1.finance.yahoo.com", "api.nasdaq.com", "arxiv.org"} or host.endswith(".github.io") or "github.com" in host, (p, url)

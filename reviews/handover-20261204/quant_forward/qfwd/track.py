"""Daily / monthly paper tracking for prereg H-2026-587-1016 (read-only; computes returns, never trades).

Commands (python3 -m qfwd <cmd> ...):
  daily   [--panel SNAPSHOT.csv.gz] [--csv tracking/forward_daily.csv] [--lag 5]
          download (or load) prices, recompute all series, append rows for new settled sessions.
  replay  --last 60 [--panel ...] [--csv tracking/replay_last60.csv]
          same pipeline on the most recent N settled sessions, written to a separate CSV (phase=replay).
  report  [--csv ...] [--panel ...] [--out tracking/monthly_report.md] [--all-phases]
          monthly + annual-look report: recomputes the official series from the snapshot and compares with the log.
  verify  [--csv ...]   hash-chain check of a tracking CSV.

Rows are only appended for sessions at least ``lag`` sessions old (default 5): Yahoo sometimes records a
distribution a few days late, which shows up as a fake negative return until the adjusted prices are revised.
Rows already written are never edited; if a later download changes a logged value by more than 1e-6, the
difference is written to tracking/revisions.log, and the annual looks use the recomputed series."""
from __future__ import annotations
import argparse, csv, datetime as dt, glob, hashlib, io, json, math, os, sys
import numpy as np
import pandas as pd
from . import POOL, ROOT, data as D, portfolio as P, signals, power as PW
from qredo import stats as S, bootstrap as BS

FORWARD_START = pd.Timestamp("2027-01-04")
DRY_RUN_START = pd.Timestamp("2026-12-07")
FORWARD_END = pd.Timestamp("2036-12-31")
PREREG = os.path.join(ROOT, "prereg_587_1016.md")
TRACK_DIR = os.path.join(ROOT, "tracking")
DEFAULT_CSV = os.path.join(TRACK_DIR, "forward_daily.csv")
SERIES = ["S", "F", "EW", "SPY", "SPY60_IEF40", "STATIC587", "INVVOL60"]
SE1Y_HIST = 0.438            # prereg §6 (S - EW, one-year SE from the historical paired bootstrap)
DELTA_HIST = 0.206
BOOT_SEED = 20270104
COLUMNS = (["date", "phase", "rf"] + [f"ret_{k}" for k in SERIES] + ["to_S", "to_F", "to_EW"]
           + [f"w_S_{t}" for t in POOL] + [f"w_F_{t}" for t in POOL]
           + ["data_sha256", "code_sha256", "prereg_sha256", "computed_at", "prev_row_sha256"])


# ----------------------------------------------------------------------------- helpers
def _sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def code_sha() -> str:
    h = hashlib.sha256()
    for p in sorted(glob.glob(os.path.join(ROOT, "qfwd", "*.py"))):
        h.update(os.path.basename(p).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()


def _row_text(row: dict) -> str:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow([row.get(c, "") for c in COLUMNS])
    return buf.getvalue()


def read_log(path: str) -> list[dict]:
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return []
    with open(path, newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]


def verify_log(path: str) -> list[str]:
    errs, prev, last = [], "GENESIS", None
    for r in read_log(path):
        if r["prev_row_sha256"] != prev:
            errs.append(f"hash chain broken at {r['date']}")
        if last is not None and r["date"] <= last:
            errs.append(f"dates not increasing at {r['date']}")
        prev, last = hashlib.sha256(_row_text(r).encode()).hexdigest(), r["date"]
    return errs


def phase_of(d: pd.Timestamp) -> str:
    if d >= FORWARD_START:
        return "forward" if d <= FORWARD_END else "after_end"
    return "dry_run" if d >= DRY_RUN_START else "pre"


def suspect_dividends(pan: dict, since: pd.Timestamp) -> list[str]:
    """BIL moves < 0.1% a day except on an ex-dividend date: a larger drop means Yahoo has not recorded the
    distribution yet (RF for that day is then wrong until the data is revised)."""
    ac = pan["adjclose"]
    r = ac["BIL"].pct_change()
    bad = r[(r < -0.001) & (r.index >= since)]
    return [f"BIL {d.date()} {v:+.4%}: probable distribution not yet recorded by Yahoo (RF that day too low until revised)"
            for d, v in bad.items()]


def get_panel(panel_path: str | None, save: bool = True, now_utc=None) -> tuple[dict, str, str]:
    """Returns (panel, sha256 of panel bytes, source description)."""
    if panel_path:
        pan = D.load_snapshot(panel_path)
        return pan, D.panel_sha(pan), os.path.relpath(panel_path, ROOT)
    pan = D.fetch_panel(now_utc=now_utc)
    day = pd.Timestamp(pan["adjclose"].index[-1]).strftime("%Y-%m-%d")
    if save:
        p, sha = D.save_snapshot(pan, day)
        return pan, sha, os.path.relpath(p, ROOT)
    return pan, D.panel_sha(pan), "live (not saved)"


def compute_series(pan: dict, first_output: pd.Timestamp) -> tuple[pd.DataFrame, dict]:
    """Recompute everything from the first trading day of the month two months before ``first_output``."""
    ac, ao = pan["adjclose"], pan["adjopen"]
    sess = ac.index[ac[POOL].notna().all(axis=1)]
    ftd = signals.first_trading_days(sess)
    anchor = (first_output - pd.offsets.MonthBegin(2)).normalize()
    starts = ftd[ftd >= anchor]
    if len(starts) == 0:
        raise ValueError("not enough data before the first output date")
    res = P.compute(ac.loc[sess], ao.loc[sess], D.rf_from_bil(ac).reindex(sess), starts[0])
    return res["daily"], res["weights"]


def _rows_from(daily: pd.DataFrame, weights: dict, dates, phase_override=None) -> list[dict]:
    wS = weights["S"].reindex(daily.index, method="ffill")
    wF = weights["F"].reindex(daily.index, method="ffill")
    out = []
    for d in dates:
        r = {"date": d.strftime("%Y-%m-%d"), "phase": phase_override or phase_of(d), "rf": f"{daily.at[d, 'rf']:.10g}"}
        for k in SERIES:
            r[f"ret_{k}"] = f"{daily.at[d, f'ret_{k}']:.10g}"
        for k in ("S", "F", "EW"):
            r[f"to_{k}"] = f"{daily.at[d, f'to_{k}']:.10g}"
        for t in POOL:
            r[f"w_S_{t}"] = f"{wS.at[d, t]:.6f}"; r[f"w_F_{t}"] = f"{wF.at[d, t]:.6f}"
        out.append(r)
    return out


def append_rows(path: str, rows: list[dict], meta: dict) -> int:
    old = read_log(path)
    errs = verify_log(path)
    if errs:
        raise RuntimeError(f"{path}: refuses to append, log damaged: {errs[:3]}")
    last = old[-1]["date"] if old else ""
    prev = hashlib.sha256(_row_text(old[-1]).encode()).hexdigest() if old else "GENESIS"
    new = [r for r in rows if r["date"] > last]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_header = not old
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        if write_header:
            w.writeheader()
        for r in new:
            r = {**r, **meta, "prev_row_sha256": prev}
            w.writerow({c: r.get(c, "") for c in COLUMNS})
            prev = hashlib.sha256(_row_text(r).encode()).hexdigest()
    return len(new)


def check_revisions(path: str, daily: pd.DataFrame, tol: float = 1e-6) -> list[str]:
    msgs = []
    for r in read_log(path):
        d = pd.Timestamp(r["date"])
        if d not in daily.index:
            continue
        for k in SERIES + ["rf"]:
            col = "rf" if k == "rf" else f"ret_{k}"
            diff = float(daily.at[d, col]) - float(r[col])
            if abs(diff) > tol:
                msgs.append(f"{r['date']} {col}: logged {float(r[col]):.8f} now {float(daily.at[d, col]):.8f} (diff {diff:+.2e})")
    return msgs


# ----------------------------------------------------------------------------- commands
def cmd_daily(a) -> dict:
    pan, sha, src = get_panel(a.panel, save=not a.no_save)
    sess = pan["adjclose"].index[pan["adjclose"][POOL].notna().all(axis=1)]
    settled = sess[: len(sess) - a.lag] if a.lag > 0 else sess
    old = read_log(a.csv)
    start_out = pd.Timestamp(old[0]["date"]) if old else DRY_RUN_START
    after = pd.Timestamp(old[-1]["date"]) if old else start_out - pd.Timedelta(days=1)
    todo = [d for d in settled if d >= start_out and d > after]
    if not todo and not old:
        out = dict(appended=0, last_settled=str(settled[-1].date()), latest_session=str(sess[-1].date()),
                   note=f"nothing to log yet: the dry run starts {DRY_RUN_START.date()} (rows need {a.lag} settled sessions)")
        print(json.dumps(out, indent=1))
        return out
    daily, weights = compute_series(pan, min(start_out, settled[-1]))
    meta = dict(data_sha256=sha, code_sha256=code_sha(), prereg_sha256=_sha_file(PREREG),
                computed_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    rev = check_revisions(a.csv, daily)
    if rev:
        with open(os.path.join(os.path.dirname(a.csv), "revisions.log"), "a") as f:
            f.write(f"# {meta['computed_at']} data {sha[:12]} ({src})\n" + "\n".join(rev) + "\n")
    n = append_rows(a.csv, _rows_from(daily, weights, todo), meta)
    out = dict(appended=n, last_settled=str(settled[-1].date()), latest_session=str(sess[-1].date()),
               lag_sessions=a.lag, revisions=len(rev), source=src, data_sha256=sha, csv=os.path.relpath(a.csv, ROOT),
               data_notes=pan.get("notes", []) + suspect_dividends(pan, start_out))
    print(json.dumps(out, indent=1))
    return out


def cmd_replay(a) -> dict:
    pan, sha, src = get_panel(a.panel, save=not a.no_save)
    sess = pan["adjclose"].index[pan["adjclose"][POOL].notna().all(axis=1)]
    settled = sess[: len(sess) - a.lag] if a.lag > 0 else sess
    dates = settled[-a.last:]
    daily, weights = compute_series(pan, dates[0])
    if os.path.exists(a.csv):
        os.remove(a.csv)          # replay file is a demonstration artefact, rebuilt from scratch each time
    meta = dict(data_sha256=sha, code_sha256=code_sha(), prereg_sha256=_sha_file(PREREG),
                computed_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    n = append_rows(a.csv, _rows_from(daily, weights, dates, phase_override="replay"), meta)
    out = dict(replayed=n, first=str(dates[0].date()), last=str(dates[-1].date()), source=src, data_sha256=sha,
               csv=os.path.relpath(a.csv, ROOT), data_notes=pan.get("notes", []) + suspect_dividends(pan, dates[0]))
    print(json.dumps(out, indent=1))
    return out


# ----------------------------------------------------------------------------- report
def _sr(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(252)) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def _mdd(r):
    eq = np.cumprod(1 + np.asarray(r, float))
    return float((eq / np.maximum.accumulate(eq) - 1).min()) if len(eq) else float("nan")


def evaluate_window(df: pd.DataFrame, boot: bool = True) -> dict:
    """Prereg §6 statistics on a window of daily rows (columns ret_*, rf)."""
    rf = df["rf"].to_numpy(float)
    n = len(df)
    years = n / 252
    out = dict(start=str(df.index[0].date()), end=str(df.index[-1].date()), sessions=n, years=years)
    out["total_return"] = {k: float(np.prod(1 + df[f"ret_{k}"]) - 1) for k in SERIES}
    out["excess_sharpe"] = {k: _sr(df[f"ret_{k}"] - rf) for k in SERIES}
    out["vol_ann"] = {k: float(df[f"ret_{k}"].std(ddof=1) * math.sqrt(252)) if n > 2 else float("nan") for k in SERIES}
    out["max_drawdown"] = {k: _mdd(df[f"ret_{k}"]) for k in SERIES}
    diffs = {}
    for a_, b_ in [("S", "EW"), ("F", "S"), ("F", "EW"), ("S", "SPY60_IEF40"), ("S", "SPY"), ("S", "STATIC587"), ("S", "INVVOL60")]:
        diffs[f"{a_}-{b_}"] = out["excess_sharpe"][a_] - out["excess_sharpe"][b_]
    out["sharpe_diff"] = diffs
    se_hist = SE1Y_HIST / math.sqrt(years) if years > 0 else float("inf")
    se_boot = float("nan")
    if boot and n >= 63:
        bb = BS.sharpe_diff(df["ret_S"].to_numpy() - rf, df["ret_EW"].to_numpy() - rf, B=4000, block=21, seed=BOOT_SEED)
        se_boot = bb["se"]; out["boot_S_EW_ci"] = bb["ci"]
        bf = BS.sharpe_diff(df["ret_F"].to_numpy() - rf, df["ret_S"].to_numpy() - rf, B=4000, block=21, seed=BOOT_SEED)
        out["boot_F_S_ci"] = bf["ci"]; out["se_F_S"] = max(0.380 / math.sqrt(years), bf["se"])
    se = max(se_hist, se_boot) if not math.isnan(se_boot) else se_hist
    out["se_S_EW"] = dict(hist_scaled=se_hist, bootstrap=se_boot, used=se)
    out["Z_S_EW"] = diffs["S-EW"] / se if se > 0 else float("nan")
    if "se_F_S" in out:
        out["Z_F_S"] = diffs["F-S"] / out["se_F_S"]
    wr = float(np.prod(1 + df["ret_S"]) / np.prod(1 + df["ret_EW"]))
    out["wealth_ratio_S_over_EW"] = wr
    out["drawdown_gap_S_minus_EW"] = out["max_drawdown"]["S"] - out["max_drawdown"]["EW"]
    out["catastrophe"] = bool(wr <= 0.85 or out["drawdown_gap_S_minus_EW"] < -0.10)
    return out


def annual_look(df_forward: pd.DataFrame, year: int) -> dict:
    """Decision at the look for calendar ``year`` (needs data through the last session of that year)."""
    k = year - 2026
    w = df_forward.loc[df_forward.index.year <= year]
    ev = evaluate_window(w)
    b = PW.boundaries()[k - 1] if 1 <= k <= 10 else float("nan")
    fut = PW.futility_z(k, DELTA_HIST, SE1Y_HIST) if 2 <= k <= 9 else None
    z = ev["Z_S_EW"]
    if ev["catastrophe"]:
        decision = "STOP: catastrophe rule -> abandon"
    elif z >= b:
        practical = ev["sharpe_diff"]["S-SPY60_IEF40"] >= 0
        h2 = ev.get("Z_F_S", float("nan")) >= b
        decision = ("STOP: H1 efficacy boundary crossed" + ("" if practical else " (beats pool EW only; S - SPY60_IEF40 < 0: no practical value)")
                    + ("; H2 (F > S) also crosses" if h2 else "; H2 not shown"))
    elif fut is not None and z < fut:
        decision = "STOP: futility (conditional power < 10%) -> abandon"
    elif k >= 10:
        decision = "END: no efficacy crossing by 2036 -> NO EVIDENCE"
    else:
        decision = "CONTINUE"
    return dict(year=year, look=k, Z=z, efficacy_boundary=b, futility_threshold=fut, decision=decision, stats=ev)


def cmd_report(a) -> dict:
    rows = read_log(a.csv)
    if not rows:
        raise SystemExit(f"{a.csv} is empty")
    log = pd.DataFrame(rows).set_index("date")
    log.index = pd.to_datetime(log.index)
    num = [c for c in log.columns if c.startswith(("ret_", "rf", "to_", "w_"))]
    log[num] = log[num].astype(float)
    chain = verify_log(a.csv)
    recomputed, cmp_ = None, None
    if a.panel or a.recompute:
        pan, sha, src = get_panel(a.panel, save=False)
        daily, _ = compute_series(pan, log.index[0])
        ci = log.index.intersection(daily.index)
        recomputed = daily.loc[ci]
        cmp_ = dict(source=src, data_sha256=sha, max_abs_diff={k: float((recomputed[f"ret_{k}"] - log.loc[ci, f"ret_{k}"]).abs().max()) for k in SERIES})
    base = recomputed if recomputed is not None else log
    phases = sorted(set(log["phase"]))
    sel = log.index if a.all_phases else log.index[log["phase"] == "forward"]
    lines = [f"# 纸面跟踪报告 — H-2026-587-1016（只算收益，不下单）", "",
             f"- 生成时间：{dt.datetime.now().astimezone().isoformat(timespec='seconds')}（Europe/Oslo）",
             f"- 日志：`{os.path.relpath(a.csv, ROOT)}`，{len(log)} 行，阶段 {phases}，哈希链 {'正常' if not chain else '损坏: ' + '; '.join(chain[:3])}",
             f"- 前向起点 {FORWARD_START.date()}；计入检验的只有 phase=forward 的行" + ("（本报告用 --all-phases，把所有行都当作窗口，仅作演示）" if a.all_phases else ""), ""]
    if cmp_:
        lines += [f"- 用最新行情重算对比（{cmp_['source']}，sha {cmp_['data_sha256'][:12]}）：日志与重算的最大差 "
                  + ", ".join(f"{k} {v:.1e}" for k, v in cmp_["max_abs_diff"].items()), ""]
    out = dict(csv=a.csv, rows=len(log), chain_errors=chain, compare=cmp_)
    if len(sel) < 2:
        lines += ["前向窗口还没有数据（2027-01-04 之前只有试运行行）。"]
    else:
        df = base.loc[base.index.intersection(sel)]
        ev = evaluate_window(df)
        out["window"] = ev
        lines += [f"## 窗口 {ev['start']} – {ev['end']}（{ev['sessions']} 个交易日，{ev['years']:.2f} 年）", "",
                  "| 组合 | 累计收益 | 超额 Sharpe | 年化波动 | 最大回撤 |", "|---|---|---|---|---|"]
        for k in SERIES:
            lines.append(f"| {k} | {ev['total_return'][k]:+.2%} | {ev['excess_sharpe'][k]:+.3f} | {ev['vol_ann'][k]:.2%} | {ev['max_drawdown'][k]:.2%} |")
        lines += ["", "| 差（超额 Sharpe） | 值 |", "|---|---|"] + [f"| {k} | {v:+.3f} |" for k, v in ev["sharpe_diff"].items()]
        lines += ["", f"- 主统计量 Z(S−EW) = {ev['Z_S_EW']:+.2f}（SE 取 max(0.438/√年, 自助法 {'不足 63 天未算' if math.isnan(ev['se_S_EW']['bootstrap']) else format(ev['se_S_EW']['bootstrap'], '.3f')}) = {ev['se_S_EW']['used']:.3f}）",
                  f"- 灾难规则：财富比 S/EW = {ev['wealth_ratio_S_over_EW']:.4f}（≤0.85 触发），回撤差 S−EW = {ev['drawdown_gap_S_minus_EW']:+.2%}（< −10 个百分点触发）→ {'**触发**' if ev['catastrophe'] else '未触发'}",
                  "- 一年以内的数字噪声极大（Sharpe 的一年期标准误约 1），只看规则，不看点估计。", ""]
        # monthly table
        m = (1 + df[[f"ret_{k}" for k in SERIES]]).groupby(df.index.to_period("M")).prod() - 1
        lines += ["## 月度收益", "", "| 月份 | " + " | ".join(SERIES) + " | S−EW |", "|" + "---|" * (len(SERIES) + 2)]
        for per, row in m.iterrows():
            lines.append(f"| {per} | " + " | ".join(f"{row[f'ret_{k}']:+.2%}" for k in SERIES) + f" | {row['ret_S'] - row['ret_EW']:+.2%} |")
        # annual looks (only for complete calendar years inside the forward window)
        if not a.all_phases:
            looks = []
            for y in range(2027, 2037):
                ye = df.loc[df.index.year == y]
                if len(ye) and (ye.index[-1].month == 12 and ye.index[-1].day >= 24):
                    looks.append(annual_look(df, y))
            out["annual_looks"] = looks
            if looks:
                lines += ["", "## 年度检查（事前登记第 6 节）", "", "| 年 | Z | 效力边界 | 无效阈值 | 结论 |", "|---|---|---|---|---|"]
                for L in looks:
                    lines.append(f"| {L['year']} | {L['Z']:+.2f} | {L['efficacy_boundary']:.3f} | {'' if L['futility_threshold'] is None else f'{L['futility_threshold']:.3f}'} | {L['decision']} |")
        # current weights
        last = log.index[-1]
        lines += ["", f"## 当前目标权重（{last.date()} 所在月）", "", "| 变体 | " + " | ".join(POOL) + " |", "|---|" + "---|" * len(POOL)]
        for v in ("S", "F"):
            lines.append(f"| {v} | " + " | ".join(f"{log.at[last, f'w_{v}_{t}']:.1%}" for t in POOL) + " |")
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w").write("\n".join(lines) + "\n")
    json.dump(out, open(os.path.splitext(a.out)[0] + ".json", "w"), indent=1, default=str)
    print("\n".join(lines[:60]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qfwd", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("daily", "replay", "report", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--csv", default=DEFAULT_CSV if name != "replay" else os.path.join(TRACK_DIR, "replay_last60.csv"))
        if name != "verify":
            p.add_argument("--panel", help="load a saved panel snapshot instead of downloading")
            p.add_argument("--no-save", action="store_true", help="do not write the downloaded panel to data/snapshots/")
            p.add_argument("--lag", type=int, default=5, help="only append sessions at least this many sessions old")
        if name == "replay":
            p.add_argument("--last", type=int, default=60)
        if name == "report":
            p.add_argument("--out", default=os.path.join(TRACK_DIR, "monthly_report.md"))
            p.add_argument("--all-phases", action="store_true", help="treat every row as the window (replay demo)")
            p.add_argument("--recompute", action="store_true", help="download fresh prices and compare with the log")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        errs = verify_log(a.csv)
        print(json.dumps(dict(csv=a.csv, rows=len(read_log(a.csv)), errors=errs), indent=1))
        sys.exit(1 if errs else 0)
    return {"daily": cmd_daily, "replay": cmd_replay, "report": cmd_report}[a.cmd](a)

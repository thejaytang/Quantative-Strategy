"""Independent re-implementation of strategies 463, 100, 504, 323 (public free data only; no broker code).
Written from the strategies' README/header spec and a read of their logic; engine and benchmarks are mine.
Exception (declared): 323's weekly ridge-forecast signal is imported from the author's file copy (repo_copy/) -- the signal
code is *not* independent; execution, costs, benchmarks and all statistics are.
Outputs: results_4.json
"""
import json, sys, importlib.util, itertools, numpy as np, pandas as pd, yaml
from pathlib import Path
from qstats import *
HERE = Path(__file__).resolve().parent; D = HERE / "data"; OUT = HERE.parent
oc = pd.read_csv(D / "yahoo_oc.csv.gz", header=[0, 1], index_col=0, parse_dates=True)
O, C = oc["Open"], oc["Close"]
fr = pd.read_csv(D / "french_daily.csv", index_col=0, parse_dates=True)["RF"]
spy_cal = C["SPY"].dropna().index
C, O = C.loc[spy_cal], O.loc[spy_cal]
R = C.pct_change()                       # close-to-close (adjusted, total return)
RON = O / C.shift(1) - 1; RIN = C / O - 1  # overnight and intraday
bil = R["BIL"]
RF = fr.reindex(spy_cal)
RF = RF.where(RF.index <= fr.index[-1], bil)      # Ken French RF to 2026-09-30, BIL afterwards
RF = RF.fillna(0.0)

def month_end_pos(index):
    m = index.to_period("M"); return np.flatnonzero(m[:-1] != m[1:])      # positions of last session of each month
def year_end_pos(index):
    m = index.to_period("Y"); return np.flatnonzero(m[:-1] != m[1:])

def engine(cols, ron, rin, rclose, targets, cost_bps, start, end, fill="close", short_drag_ann=0.0, cash_col=None, extra_cash_rate=None):
    """Weights-based daily simulator. cols: asset columns (last may be cash). targets: {fill_pos: weight vector (sum 1)}.
    fill='close': day return then trade at that close.  fill='open': overnight return, trade at the open, then intraday return.
    Cost = cost_bps/1e4 * sum|trade weights| (one-way, charged on NAV).  Returns daily net return Series over [start,end]."""
    idx = rclose.index; s = idx.searchsorted(pd.Timestamp(start)); e = idx.searchsorted(pd.Timestamp(end), side="right")
    k = len(cols); w = None; out = np.zeros(e - s); nav = 1.0
    ron_v, rin_v, rc_v = ron.to_numpy(), rin.to_numpy(), rclose.to_numpy(); c = cost_bps / 1e4
    first = True
    for t in range(s, e):
        if w is None:  # initial allocation at the first available target at or before start
            prior = [p for p in targets if p <= t]
            if not prior: raise ValueError("no initial target")
            w = np.zeros(k); w[-1] = 1.0
        if fill == "open":
            r = ron_v[t]; g = 1 + w @ r; navn = g; w = w * (1 + r) / g
            if t in targets or first:
                tgt = targets.get(t, targets[max(p for p in targets if p <= t)]) if t in targets else targets[max(p for p in targets if p <= t)]
                tr = np.abs(tgt - w).sum(); navn *= (1 - c * tr); w = tgt.copy()
            r2 = rin_v[t]; g2 = 1 + w @ r2; navn *= g2; w = w * (1 + r2) / g2
            ret = navn - 1
        else:
            r = rc_v[t]; g = 1 + w @ r; navn = g; w = w * (1 + r) / g
            if t in targets or first:
                tgt = targets[t] if t in targets else targets[max(p for p in targets if p <= t)]
                tr = np.abs(tgt - w).sum(); navn *= (1 - c * tr); w = tgt.copy()
            ret = navn - 1
        if short_drag_ann: ret -= np.minimum(w[:-1], 0).sum().__abs__() * short_drag_ann / ANN
        out[t - s] = ret; first = False
    return pd.Series(out, index=idx[s:e])

def eqw_targets(cols_all, pool, positions, lag):
    T = {}; k = len(cols_all)
    for p in positions:
        if p + lag >= len(C.index): continue
        w = np.zeros(k); 
        for a in pool: w[cols_all.index(a)] = 1 / len(pool)
        T[p + lag] = w
    return T

def static_strat(pool, positions, lag, start, end, cost, fill="close", weights=None):
    cols = pool + ["BIL"] if "BIL" not in pool else pool
    k = len(cols); T = {}
    for p in positions:
        if p + lag >= len(C.index): continue
        w = np.zeros(k)
        for a, x in zip(pool, weights or [1 / len(pool)] * len(pool)): w[cols.index(a)] = x
        T[p + lag] = w
    return engine(cols, RON[cols], RIN[cols], R[cols], T, cost, start, end, fill)

def buy_hold(asset, start, end, cost):
    cols = [asset, "BIL"] if asset != "BIL" else ["BIL", "BIL"]
    i0 = C.index.searchsorted(pd.Timestamp(start)); w = np.array([1.0, 0.0])
    return engine(cols, RON[cols], RIN[cols], R[cols], {i0: w}, cost, start, end, "close")

def rep(name, series_by_label, start, end, oos_start, rf_slice=None):
    res = {}
    for lab, s in series_by_label.items():
        s = s.loc[start:end]; r = RF.loc[s.index]
        res[lab] = dict(full=metrics(s, r))
        if oos_start:
            res[lab]["is"] = metrics(s.loc[:pd.Timestamp(oos_start) - pd.Timedelta(days=1)], RF); res[lab]["oos"] = metrics(s.loc[oos_start:], RF)
    return res

def verdict_stats(strat, benches, start, end):
    s = strat.loc[start:end]; r = RF.loc[s.index]; out = {"strategy_excess_sharpe_ci95": boot_sharpe_ci(s, r)}
    for lab, b in benches.items():
        out[f"vs_{lab}"] = boot_sharpe_diff(s, b.loc[s.index], r)
    return out

results = {}
# ----------------------------------------------------------------------------------------- 463
def run463():
    cfg = yaml.safe_load(open(HERE.parent / "repo_copy" / "463_simple_dynamic_stock_bond_gold_portfolio.py").read().split("_CONFIG_YAML = '")[1].split("'\n_orig_open")[0].encode().decode("unicode_escape"))
    rw = cfg["universe"]["risky_weights"]; risky = list(rw); w_r = np.array([rw[a] for a in risky])
    start, end, oos = "2007-07-02", "2025-12-31", "2018-01-02"
    cols = risky + ["BIL"]; basket = (R[risky] @ w_r)
    vol = basket.rolling(cfg["signal"]["lookback_sessions"]).std(ddof=1) * np.sqrt(ANN)
    scale = (cfg["signal"]["target_annual_vol"] / vol).clip(upper=1)      # known at close of its own date
    me = month_end_pos(C.index); s0 = C.index.searchsorted(pd.Timestamp(start)); k = len(cols)
    def targets(lag):
        T = {}
        for p in me:
            if p + lag < len(C.index) and p + lag >= s0 and np.isfinite(scale.iloc[p]):
                sc = scale.iloc[p]; T[p + lag] = np.r_[w_r * sc, 1 - sc]
        T[s0] = T[min(T)] if min(T) > s0 else T[s0]
        # initial allocation: use the latest signal available at start
        pp = max(p for p in range(s0 - 25, s0 + 1) if np.isfinite(scale.iloc[p]))
        T[s0] = np.r_[w_r * scale.iloc[pp], 1 - scale.iloc[pp]]
        return T
    ye = year_end_pos(C.index)
    bench_T = {s0: np.r_[w_r, 0.0]}; 
    for p in ye:
        if p + 1 >= s0 and p + 1 < len(C.index): bench_T[p + 1] = np.r_[w_r, 0.0]
    out_series = {}
    for cost in (0, 3.5, 10, 20):
        for lag in (1, 2):
            out_series[f"strategy_lag{lag}_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], targets(lag), cost, start, end)
        out_series[f"bench_5030_20_annual_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], bench_T, cost, start, end)
        ew = {s0: np.r_[np.ones(3) / 3, 0.0]}
        for p in me:
            if p + 1 < len(C.index) and p + 1 > s0: ew[p + 1] = np.r_[np.ones(3) / 3, 0.0]
        out_series[f"same_pool_EW_monthly_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], ew, cost, start, end)
        out_series[f"SPY_bh_cost{cost}"] = buy_hold("SPY", start, end, cost)
    return out_series, start, end, oos

# ----------------------------------------------------------------------------------------- 100
def run100():
    U = "SPY IWM EFA EEM IYR QQQ LQD IEF TIP GLD USO DBC FXE".split(); cols = U + ["BIL"]
    start, end, oos = "2008-07-01", "2026-11-24", "2023-03-01"
    Cu = C[U].loc["2007-06-01":]; Ru = Cu.pct_change(); k = len(cols)
    sc = sum(Cu.pct_change(w).rank(axis=1, pct=True) for w in (63, 126, 189, 252)) / 4
    iu = np.triu_indices(len(U), 1); me = month_end_pos(Cu.index); pos0 = C.index.get_loc(Cu.index[0])
    s0 = C.index.searchsorted(pd.Timestamp(start))
    def make(hedge=True, long_only=False):
        T = {}
        for j in me:
            if j < 252: continue
            g = pos0 + j + 1
            if g >= len(C.index) or g < s0 - 1: continue
            order = np.argsort(-sc.iloc[j].to_numpy(), kind="stable"); w = np.zeros(k); w[order[:4]] = 0.25 * 0.95
            if hedge:
                fc = Ru.iloc[j - 19:j + 1].corr().to_numpy()[iu].mean(); lc = Ru.iloc[j - 249:j + 1].corr().to_numpy()[iu].mean()
                if fc > lc: w[order[-4:]] = -0.30 / 4
            w[-1] = 1 - w[:-1].sum(); T[max(g, s0)] = w
        return T
    ew = {}
    for j in me:
        g = pos0 + j + 1
        if 0 <= g < len(C.index) and g >= s0: ew[g] = np.r_[np.ones(len(U)) / len(U), 0.0]
    if s0 not in ew: ew[s0] = np.r_[np.ones(len(U)) / len(U), 0.0]
    out = {}
    for cost in (0, 5, 10, 20):
        out[f"strategy_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], make(True), cost, start, end, "open", short_drag_ann=0.0125)
        out[f"strategy_noshort_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], make(False), cost, start, end, "open")
        out[f"same_pool_EW13_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], ew, cost, start, end, "open")
        out[f"SPY_bh_cost{cost}"] = buy_hold("SPY", start, end, cost)
    out["borrow300_strategy_cost5"] = engine(cols, RON[cols], RIN[cols], R[cols], make(True), 5, start, end, "open", short_drag_ann=0.0325)
    return out, start, end, oos

# ----------------------------------------------------------------------------------------- 504
def run504():
    U = ["SPY", "IEF", "SHY"]; start, end = "2005-01-03", "2025-12-31"
    dff = pd.read_csv(D / "fred_DFF.csv", index_col=0, parse_dates=True).iloc[:, 0].dropna() / 100
    dff.index = dff.index + pd.Timedelta(days=7)                    # publication lag, as in the spec
    cash_ann = dff.reindex(C.index, method="ffill")
    cash_ret = (cash_ann.shift(1) * C.index.to_series().diff().dt.days / 365.25).fillna(0.0)
    Rm = R[U].copy(); Rm["CASH"] = cash_ret; cols = U + ["CASH"]
    Ron = pd.DataFrame(0.0, index=C.index, columns=cols); Rin = Ron.copy()
    N, divs = 3, 20
    sep = np.array(list(itertools.combinations(range(divs + N), N))); grid = (np.diff(sep, axis=1, prepend=-1) - 1) / divs
    me = month_end_pos(C.index); s0 = C.index.searchsorted(pd.Timestamp(start))
    def target(p, lookback=252, jump_z=3.0, dj=1.0, lam=5.0, temp=0.01):
        win = R[U].iloc[p - lookback + 1:p + 1].to_numpy(); mu = win.mean(0); cen = win - mu
        cov = cen.T @ cen / (len(win) - 1); cut = jump_z * np.sqrt(np.diag(cov))
        low = np.where(cen < -cut, cen, 0.0); jm = low.T @ low / len(win); risk = ANN * (cov + dj * jm)
        ex = ANN * mu - cash_ann.iloc[p]; util = grid @ ex - 0.5 * lam * ((grid @ risk) * grid).sum(1)
        z = util / temp; z -= z.max(); sm = np.exp(z); sm /= sm.sum(); w = sm @ grid
        tot = w.sum(); lim = 0.90
        if tot > lim: w = w * lim / tot                       # >=10% cash buffer
        return np.r_[w, 1 - w.sum()]
    T = {}
    for p in me:
        if p + 1 >= s0 and p + 1 < len(C.index) and p >= 260: T[p + 1] = target(p)
    pp = max(p for p in me if p + 1 < s0 + 1 and p >= 260 and p + 1 <= s0) if any(p + 1 <= s0 for p in me) else None
    T[s0] = target(pp if pp is not None else s0 - 1)
    ew = {s0: np.r_[np.ones(3) / 3, 0.0]}
    for p in me:
        if p + 1 > s0 and p + 1 < len(C.index): ew[p + 1] = np.r_[np.ones(3) / 3, 0.0]
    out = {}
    for cost in (0, 3, 10, 20):
        out[f"strategy_cost{cost}"] = engine(cols, Ron, Rin, Rm, T, cost, start, end)
        out[f"same_pool_EW3_cost{cost}"] = engine(cols, Ron, Rin, Rm, ew, cost, start, end)
        out[f"SPY_bh_cost{cost}"] = engine(cols, Ron, Rin, Rm, {s0: np.array([1, 0, 0, 0.0])}, cost, start, end)
        out[f"60SPY_40IEF_monthly_cost{cost}"] = engine(cols, Ron, Rin, Rm, {**{s0: np.array([.6, .4, 0, 0.0])}, **{p + 1: np.array([.6, .4, 0, 0.0]) for p in me if p + 1 > s0 and p + 1 < len(C.index)}}, cost, start, end)
    return out, start, end, "2015-01-02"

# ----------------------------------------------------------------------------------------- 323
def run323():
    spec = importlib.util.spec_from_file_location("s323", HERE.parent / "repo_copy" / "323_information_transmission_across_tail.py")
    m = importlib.util.module_from_spec(spec); sys.path.insert(0, str(HERE.parent / "repo_copy")); import os; cwd = os.getcwd(); os.chdir(HERE.parent / "repo_copy"); spec.loader.exec_module(m)
    cfg = yaml.safe_load(m._CONFIG_YAML); data = m.load_market_data(cfg["universe"], pd.Timestamp(cfg["data_start"]), pd.Timestamp(cfg["out_of_sample"]["end"])); os.chdir(cwd)
    weekly = m.weekly_forecasts(data, cfg["model"], cfg["sessions_per_year"]); sig = m.allocation_signals(weekly, cfg["allocation"])
    start, end, oos = "2014-01-02", "2026-11-20", "2020-01-01"
    cols = ["USO", "BIL"]; k = 2; s0 = C.index.searchsorted(pd.Timestamp(start))
    def tg(series, bump=None):
        s = series.dropna(); T = {}
        for d, v in s.items():
            if d in C.index: T[C.index.get_loc(d)] = np.array([v, 1 - v])
        first = s.index[s.index <= C.index[s0]].max() if (s.index <= C.index[s0]).any() else s.index[0]
        T[s0] = np.array([s[first], 1 - s[first]]); return T
    me = month_end_pos(C.index)
    out = {}
    avg_w = {}
    for cost in (0, 10, 20, 40):
        out[f"tail_gate_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], tg(sig["tail"]), cost, start, end, "open")
        out[f"own_market_gate_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], tg(sig["own"]), cost, start, end, "open")
        out[f"USO_bh_cost{cost}"] = buy_hold("USO", start, end, cost)
        w9 = 0.896
        T9 = {s0: np.array([w9, 1 - w9])}; T9.update({p + 1: np.array([w9, 1 - w9]) for p in me if p + 1 > s0 and p + 1 < len(C.index)})
        out[f"static_matched_USO_exposure_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], T9, cost, start, end, "open")
        out[f"USO50_BIL50_monthly_cost{cost}"] = engine(cols, RON[cols], RIN[cols], R[cols], {**{s0: np.array([.5, .5])}, **{p + 1: np.array([.5, .5]) for p in me if p + 1 > s0 and p + 1 < len(C.index)}}, cost, start, end, "open")
        out[f"SPY_bh_cost{cost}"] = buy_hold("SPY", start, end, cost)
    return out, start, end, oos

JOBS = {"463": (run463, "strategy_lag2_cost3.5", "strategy_lag1_cost3.5", ["bench_5030_20_annual_cost3.5", "same_pool_EW_monthly_cost3.5", "SPY_bh_cost3.5"]),
        "100": (run100, "strategy_cost5", None, ["same_pool_EW13_cost5", "SPY_bh_cost5"]),
        "504": (run504, "strategy_cost3", None, ["same_pool_EW3_cost3", "SPY_bh_cost3", "60SPY_40IEF_monthly_cost3"]),
        "323": (run323, "tail_gate_cost10", None, ["USO_bh_cost10", "own_market_gate_cost10", "static_matched_USO_exposure_cost10", "USO50_BIL50_monthly_cost10", "SPY_bh_cost10"])}
if __name__ == "__main__":
    which = sys.argv[1:] or list(JOBS)
    for sid in which:
        fn, main_lab, alt_lab, bench_labs = JOBS[sid]
        series, start, end, oos = fn()
        res = {"window": [start, end], "oos_start": oos, "series": rep(sid, series, start, end, oos)}
        ms = series[main_lab].loc[start:end]
        res["main_series_moments"] = dict(label=main_lab, skew=round(float(ms.skew()), 3), kurt=round(float(ms.kurt() + 3), 3), n=int(len(ms)))
        res["tests_default_cost"] = verdict_stats(series[main_lab], {b: series[b] for b in bench_labs}, start, end)
        cost_key = main_lab.split("_cost")[1]
        # cost sensitivity: edge vs same-pool EW at each cost level (same cost applied to both)
        ewlab = [b for b in bench_labs if "EW" in b or "matched" in b][0].rsplit("_cost", 1)[0]
        res["cost_sensitivity_vs_pool"] = {}
        for c in sorted({l.rsplit("_cost", 1)[1] for l in series if "_cost" in l}, key=float):
            sl = main_lab.rsplit("_cost", 1)[0] + f"_cost{c}"
            if sl in series and f"{ewlab}_cost{c}" in series:
                s, b = series[sl].loc[start:end], series[f"{ewlab}_cost{c}"].loc[start:end]
                res["cost_sensitivity_vs_pool"][c] = dict(strategy_sharpe_ex=metrics(s, RF)["sharpe_ex"], pool_sharpe_ex=metrics(b, RF)["sharpe_ex"],
                                                         diff=round(metrics(s, RF)["sharpe_ex"] - metrics(b, RF)["sharpe_ex"], 3))
        results[sid] = res
        print(sid, json.dumps({k: res["series"][k]["full"] for k in series if k.endswith(("cost" + cost_key)) or k == main_lab}, indent=0)[:1800], flush=True)
        pd.Series({k: v for k, v in []}).to_json  # noqa
        (OUT / f"results_{sid}.json").write_text(json.dumps(res, indent=1))

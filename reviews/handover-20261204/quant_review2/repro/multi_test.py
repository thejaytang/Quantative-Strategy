"""Multiple-testing correction for the 68 ACCEPTED strategies of Quantative-Strategy.
Inputs only: the catalog (headline numbers copied from strategy-file headers by the earlier review) and sample dates parsed from headers.
No strategy code is run here; daily returns are unavailable, so skew/kurtosis are assumed (Gaussian main case, fat-tail sensitivity).
Outputs: ../results_multitest.json, ../table_68.md
"""
import json, math, numpy as np, pandas as pd
from pathlib import Path
from parse_catalog import parse
from qstats import *
HERE = Path(__file__).resolve().parent; OUT = HERE.parent
fr = pd.read_csv(HERE / "data" / "french_daily.csv", index_col=0, parse_dates=True)["RF"]
rows = parse()
NAMES = {k: v["file"].replace(".py", "") for k, v in rows.items()}  # catalog file column has no id prefix
N_MAIN = 540; N_LIST = [68, 197, 540, 1000]; ALPHA = 0.05
def rf_ann(s, e):
    x = fr.loc[s:e]
    return float(x.mean() * ANN) if len(x) > 20 else float(fr.iloc[-250:].mean() * ANN)
acc = [v for v in rows.values() if v["status"] == "ACCEPTED" and v["sharpe"] is not None]
out = []
for v in acc:
    yrs = (pd.Timestamp(v["end"]) - pd.Timestamp(v["start"])).days / 365.25
    vol = v.get("ann_vol")
    ex_est = v["sharpe"] - rf_ann(v["start"], v["end"]) / vol if vol else v["sharpe"]
    ex = v["sharpe_ex"] if v["sharpe_ex"] is not None else ex_est
    yo = (pd.Timestamp(v["end"]) - pd.Timestamp(v["oos_start"])).days / 365.25 if v.get("oos_start") else None
    rec = dict(id=v["id"], name=NAMES[v["id"]], years=round(yrs, 2), sharpe_raw=v["sharpe"], sharpe_ex=round(ex, 3),
               ex_source="reported" if v["sharpe_ex"] is not None else "estimated=raw-rf/vol", bench_sharpe=v["bench_sharpe"],
               edge_vs_bench=round(v["sharpe"] - v["bench_sharpe"], 3) if v["bench_sharpe"] is not None else None,
               oos_sharpe=v["oos_sharpe"], oos_years=round(yo, 2) if yo else None, params=v["params"], flags=v["flags"])
    rec["ex_est_always"] = round(ex_est, 3)
    rec["t_edge_rho90"] = round((v["sharpe"] - v["bench_sharpe"]) / math.sqrt(2 * (1 - 0.9) / yrs), 2) if v["bench_sharpe"] is not None else None
    rec["t_edge_rho50"] = round((v["sharpe"] - v["bench_sharpe"]) / math.sqrt(2 * (1 - 0.5) / yrs), 2) if v["bench_sharpe"] is not None else None
    rec["t_raw"] = round(v["sharpe"] * math.sqrt(yrs), 2); rec["t_ex"] = round(ex * math.sqrt(yrs), 2)
    rec["p_ex"] = 1 - Phi(rec["t_ex"])                    # one-sided, H0: true excess Sharpe <= 0
    rec["p_raw"] = 1 - Phi(rec["t_raw"])
    for N in N_LIST:
        rec[f"dsr_ex_N{N}"] = dsr(ex, yrs, N)["dsr"]; rec[f"sr0_N{N}"] = dsr(ex, yrs, N)["sr0_ann"]
        rec[f"dsr_raw_N{N}"] = dsr(v["sharpe"], yrs, N)["dsr"]
    rec["dsr_ex_N540_fat"] = dsr(ex, yrs, 540, skew=-0.5, kurt=8.0)["dsr"]
    rec["years_needed_bonf540"] = round((Phi_inv(1 - ALPHA / 540) / ex) ** 2, 1) if ex > 0 else None
    rec["t_oos"] = round(v["oos_sharpe"] * math.sqrt(yo), 2) if yo else None
    out.append(rec)
df = pd.DataFrame(out)
# --- Bonferroni t thresholds (one-sided alpha=0.05) and BH step-up --------------------------------------------------
thr = {N: round(Phi_inv(1 - ALPHA / N), 3) for N in N_LIST}
for N in N_LIST: df[f"bonf_N{N}"] = df["t_ex"] > thr[N]
def bh(p, m_total, q=ALPHA):
    p = np.asarray(p); order = np.argsort(p); k = 0
    for rank, i in enumerate(order, 1):
        if p[i] <= rank / m_total * q: k = rank
    rej = np.zeros(len(p), bool); rej[order[:k]] = True; return rej
df["bh_m68"] = bh(df["p_ex"].to_numpy(), 68)
df["bh_m197"] = bh(df["p_ex"].to_numpy(), 197)     # 129 unseen/other tests assumed non-rejections (p=1)
df["bh_m540"] = bh(df["p_ex"].to_numpy(), 540)     # 472 unseen tests assumed non-rejections (p=1)
df["signif_main"] = (df["dsr_ex_N540"] >= 0.95)    # DSR at N=540
df["uncorrected_p05"] = df["p_ex"] < 0.05
# --- reference table: expected max Sharpe under zero skill ---------------------------------------------------------
ref = {f"T{y}y": {f"N{N}": round(sr0_threshold(N, 1 / (y * ANN - 1)) * math.sqrt(ANN), 3) for N in [1, 10, 68, 197, 540, 1000]} for y in (5, 10, 15, 20)}
# --- 4 focus strategies with REPRODUCED series moments ---------------------------------------------------------------
focus = {}
for sid, lab in (("463", "strategy_lag2_cost3.5"), ("100", "strategy_cost5"), ("504", "strategy_cost3"), ("323", "tail_gate_cost10")):
    r = json.load(open(OUT / f"results_{sid}.json")); f = r["series"][lab]["full"]; m = r["main_series_moments"]
    focus[sid] = dict(sharpe_ex=f["sharpe_ex"], years=f["years"], skew=m["skew"], kurt=m["kurt"],
                      **{f"dsr_N{N}": dsr(f["sharpe_ex"], f["years"], N, m["skew"], m["kurt"])["dsr"] for N in (68, 197, 540, 1000)},
                      sr0_N540=dsr(f["sharpe_ex"], f["years"], 540)["sr0_ann"], t_ex=round(f["t_ex"], 2),
                      bonf540_pass=bool(f["t_ex"] > thr[540]))
rep_ = df[df.ex_source == "reported"]
est_err = float((rep_["ex_est_always"] - rep_["sharpe_ex"]).abs().mean()); est_err_med = float((rep_["ex_est_always"] - rep_["sharpe_ex"]).abs().median())
summary = dict(ex_estimator_mean_abs_err_vs_reported=round(est_err, 3), ex_estimator_median_abs_err=round(est_err_med, 3),
               edge_t_ge_threshold_rho90_bonf540=int((df.t_edge_rho90.fillna(-9) > thr[540]).sum()), edge_t_gt_196_rho90=int((df.t_edge_rho90.fillna(-9) > 1.645).sum()),
               n_strategies=len(df), thresholds_bonf_t=thr, uncorrected_p05=int(df.uncorrected_p05.sum()),
               **{f"bonf_N{N}": int(df[f"bonf_N{N}"].sum()) for N in N_LIST},
               bh_m68=int(df.bh_m68.sum()), bh_m197=int(df.bh_m197.sum()), bh_m540=int(df.bh_m540.sum()),
               dsr_N540_ge95=int(df.signif_main.sum()), dsr_N197_ge95=int((df.dsr_ex_N197 >= .95).sum()), dsr_N68_ge95=int((df.dsr_ex_N68 >= .95).sum()),
               dsr_N540_fat_ge95=int((df.dsr_ex_N540_fat >= .95).sum()), dsr_raw_N540_ge95=int((df.dsr_raw_N540 >= .95).sum()),
               n_ex_positive=int((df.sharpe_ex > 0).sum()), n_ex_estimated=int((df.ex_source != "reported").sum()),
               max_sharpe_ex=float(df.sharpe_ex.max()), median_years=float(df.years.median()))
(OUT / "results_multitest.json").write_text(json.dumps(dict(assumptions=dict(
    trials_main=N_MAIN, trials_sensitivity=N_LIST, alpha=ALPHA, test="one-sided, iid-Sharpe t = SR_ann*sqrt(years)", null_var_sr="1/(T-1) per period",
    skew_kurt_main="Gaussian (0,3)", skew_kurt_fat="(-0.5, 8)", T="calendar years between parsed data_range start and end x 252 obs",
    note="DSR is evaluated on the EXCESS Sharpe (reported if present, else raw - mean RF/vol using Ken French RF)."),
    summary=summary, expected_max_sharpe_under_zero_skill=ref, focus_reproduced=focus, table=df.to_dict("records")), indent=1, default=float))
# --- markdown table ---------------------------------------------------------------------------------------------------
d = df.sort_values("sharpe_ex", ascending=False)
def mark(x): return "Y" if x else "-"
L = ["# 68 个已收录策略：多重检验校正表", "",
     f"- 口径：对**超额 Sharpe**（作者给出则用作者值，否则用 原始Sharpe − 样本期平均无风险利率/年化波动 估算，`est`）做单边检验；t = Sharpe × √年数；p 取单边。",
     f"- 试验次数假设：主假设 N = **540**（197 个 strategies/ + 343 个 pending/ 目录；FAILED.md 为空，意味着被丢弃的试验不可见，N 其实是下限）。敏感性 N = 68 / 197 / 1000。",
     f"- DSR（Bailey & López de Prado 2014）：SR0 = 零技能下 N 次试验的期望最大 Sharpe，试验间 Sharpe 方差取零假设 1/(T−1)；偏度/峰度主表取高斯（0, 3），另给肥尾 (−0.5, 8) 敏感性。`DSR ≥ 0.95` 记为显著。",
     f"- 样本长度 T = 文件头 data_range 起止日的日历年数（中位数 {summary['median_years']:.1f} 年，×252 个交易日）。",
     f"- Bonferroni 单边 α=5% 的 t 门槛：N=68 → {thr[68]}，N=197 → {thr[197]}，N=540 → {thr[540]}，N=1000 → {thr[1000]}。",
     f"- 「差的 t(ρ=0.9)」：策略与自带基准的原始 Sharpe 之差除以 √(2(1−ρ)/年数)，ρ=0.9 是对策略最有利的相关性假设；这是**相对基准**的检验，上面的超额 Sharpe 检验只是对现金（零）的检验，任何多头股债组合都容易通过后者。",
     f"- BH（q=5%）：m=68 只含这 68 个；m=540 把另外 472 个未见检验按 p=1 处理（保守，但对头部策略没有实质影响）。", "",
     f"**汇总：** 未校正 p<0.05 的 {summary['uncorrected_p05']} 个；Bonferroni N=540 通过 {summary['bonf_N540']} 个；BH m=540 通过 {summary['bh_m540']} 个；DSR(N=540)≥0.95 的 {summary['dsr_N540_ge95']} 个（N=197：{summary['dsr_N197_ge95']}，N=68：{summary['dsr_N68_ge95']}）。", "",
     "| 策略 | 年数 | 原始 Sharpe | 超额 Sharpe | t(超额) | 领先基准(原始Sharpe差) | 差的 t(ρ=0.9) | 未校正 p | DSR N=540 | DSR N=197 | Bonf 540 | BH m540 | 校正后显著？ |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for _, r in d.iterrows():
    L.append(f"| {r['id']} {r['name'][:34]} | {r['years']:.1f} | {r['sharpe_raw']:.2f} | {r['sharpe_ex']:.2f}{'' if r['ex_source']=='reported' else ' est'} | {r['t_ex']:.2f} | "
             f"{'' if r['edge_vs_bench'] is None else f'{r.edge_vs_bench:+.2f}'} | {'' if r['t_edge_rho90'] is None else r['t_edge_rho90']} | {r['p_ex']:.3f} | {r['dsr_ex_N540']:.2f} | {r['dsr_ex_N197']:.2f} | {mark(r['bonf_N540'])} | {mark(r['bh_m540'])} | **{'是' if r['signif_main'] else '否'}** |")
L += ["", "## 零技能下期望最大年化 Sharpe（SR0，随试验数 N 与样本年数 T）", "", "| T \\ N | 1 | 10 | 68 | 197 | 540 | 1000 |", "|---|---|---|---|---|---|---|"]
for t, v in ref.items(): L.append(f"| {t} | " + " | ".join(f"{v[f'N{n}']:.2f}" for n in [1, 10, 68, 197, 540, 1000]) + " |")
L += ["", "## 4 个“领先基准 ≥0.1”策略（用我复现的日收益序列的真实偏度/峰度）", "", "| 策略 | 超额 Sharpe | 年数 | 偏度 | 峰度 | t | DSR N=68 | N=197 | N=540 | N=1000 | SR0(540) | Bonf540 |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, f in focus.items(): L.append(f"| {k} | {f['sharpe_ex']:.3f} | {f['years']} | {f['skew']} | {f['kurt']} | {f['t_ex']} | {f['dsr_N68']:.2f} | {f['dsr_N197']:.2f} | {f['dsr_N540']:.2f} | {f['dsr_N1000']:.2f} | {f['sr0_N540']:.2f} | {mark(f['bonf540_pass'])} |")
(OUT / "table_68.md").write_text("\n".join(L) + "\n")
print(json.dumps(summary, indent=1)); print(json.dumps(focus, indent=1))
print(d[["id","name","years","sharpe_raw","sharpe_ex","ex_source","t_ex","dsr_ex_N540","dsr_ex_N197","dsr_ex_N68"]].head(14).to_string())
